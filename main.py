import os


BINARY_DIGIT_TRANSLATION = bytes.maketrans(b"01", b".#")

LANE_WIDTH = 29
LANE_STATE_MASK = ((1 << 27) - 1) << 1
LANE_REP = []
LANE_FULL = []
LANE_SENTINEL = []
rep = 0
for lane_count in range(27):
    LANE_REP.append(rep)
    LANE_FULL.append(LANE_STATE_MASK * rep)
    LANE_SENTINEL.append((1 << (LANE_WIDTH - 1)) * rep)
    rep |= 1 << (LANE_WIDTH * lane_count)
LANE_BIT = []
LANE_CATEGORY = []
lane_bit = 1
lane_category = LANE_STATE_MASK
for lane in range(26):
    LANE_BIT.append(lane_bit)
    LANE_CATEGORY.append(lane_category)
    lane_bit <<= LANE_WIDTH
    lane_category <<= LANE_WIDTH


def build_machine(clues):
    if not clues:
        return 1, 0, 0, 1

    white_stay = 1
    white_shift = 0
    black_shift = 0
    state = 0
    count = len(clues)
    for run_index, length in enumerate(clues):
        black_shift |= ((1 << length) - 1) << state
        state += length
        if run_index + 1 < count:
            white_shift |= 1 << state
            state += 1
            white_stay |= 1 << state
        else:
            white_stay |= 1 << state
            accept = 1 << state
    return white_stay, white_shift, black_shift, accept


def overlap_seed(size, clues):
    full = (1 << size) - 1
    if not clues:
        return 0, full
    black = 0
    total = sum(clues)
    prefix = 0
    count = len(clues)
    for index, length in enumerate(clues):
        left = prefix + index
        right = size - (total - prefix + count - index - 1)
        end = left + length
        if right < end:
            black |= ((1 << (end - right)) - 1) << right
        prefix += length
    white = 0
    if total + count - 1 == size:
        white = full & ~black
    return black, white


def solve_packed(size, can_black, can_white, machine, active):
    white_stay, white_shift, black_shift, accept = machine
    states = active << 1
    forward_black = [0] * size
    forward_white = [0] * size
    for pos in range(size):
        black_next = (states & black_shift) << 1
        white_next = (states & white_stay) | ((states & white_shift) << 1)
        forward_black[pos] = black_next
        forward_white[pos] = white_next
        states = (black_next & can_black[pos]) | (white_next & can_white[pos])

    sentinel = LANE_SENTINEL[size]
    ones = LANE_REP[size]
    forced_black = 0
    forced_white = 0
    after = accept & (active * LANE_STATE_MASK)
    for pos in range(size - 1, -1, -1):
        black_possible = forward_black[pos] & after
        white_possible = forward_white[pos] & after
        black_zero = (black_possible - ones) & sentinel
        white_zero = (white_possible - ones) & sentinel
        shift = LANE_WIDTH - 1 - pos
        forced_black |= white_zero >> shift
        forced_white |= black_zero >> shift
        down = after >> 1
        after_black = down & black_shift
        after_white = (after & white_stay) | (down & white_shift)
        after = (after_black & can_black[pos]) | (after_white & can_white[pos])
    return forced_black, forced_white


def combine_machines(clues, machines):
    white_stay = 0
    white_shift = 0
    black_shift = 0
    accept = 0
    for lane, clue in enumerate(clues):
        ws, wh, bsh, acc = machines[clue]
        offset = LANE_WIDTH * lane + 1
        white_stay |= ws << offset
        white_shift |= wh << offset
        black_shift |= bsh << offset
        accept |= acc << offset
    return white_stay, white_shift, black_shift, accept


def propagate(active, forced_black, forced_white, own_black, own_white,
              own_can_black, own_can_white, other_black, other_white,
              other_can_black, other_can_white, size, full):
    lane_bits = LANE_BIT
    lane_categories = LANE_CATEGORY
    opposite_active = 0
    for line in range(size):
        if not active & lane_bits[line]:
            continue
        offset = LANE_WIDTH * line
        want_black = (forced_black >> offset) & full
        want_white = (forced_white >> offset) & full
        known = own_black[line] | own_white[line]
        new_black = want_black & ~known
        new_white = want_white & ~known
        bits = new_black | new_white
        if bits:
            own_black[line] |= new_black
            own_white[line] |= new_white
            lane = lane_categories[line]
            line_bit = 1 << line
            while bits:
                cell_bit = bits & -bits
                pos = cell_bit.bit_length() - 1
                bits ^= cell_bit
                pos_lane = lane_categories[pos]
                opposite_active |= lane_bits[pos]
                if new_black & cell_bit:
                    own_can_white[pos] &= ~lane
                    other_black[pos] |= line_bit
                    other_can_white[line] &= ~pos_lane
                else:
                    own_can_black[pos] &= ~lane
                    other_white[pos] |= line_bit
                    other_can_black[line] &= ~pos_lane
    return opposite_active


def solve(rows, cols, size):
    if size == 1:
        return [1 if rows[0] else 0]

    row_black = [0] * size
    row_white = [0] * size
    col_black = [0] * size
    col_white = [0] * size
    machines = {}
    seeds = {}
    for clue in rows + cols:
        if clue not in machines:
            machines[clue] = build_machine(clue)
            seeds[clue] = overlap_seed(size, clue)

    row_machine = combine_machines(rows, machines)
    col_machine = combine_machines(cols, machines)
    all_categories = LANE_FULL[size]
    row_can_black = [all_categories] * size
    row_can_white = [all_categories] * size
    col_can_black = [all_categories] * size
    col_can_white = [all_categories] * size
    full = (1 << size) - 1
    all_active = LANE_REP[size]
    row_seed_black = 0
    row_seed_white = 0
    col_seed_black = 0
    col_seed_white = 0
    for line in range(size):
        offset = LANE_WIDTH * line
        seed_black, seed_white = seeds[rows[line]]
        row_seed_black |= seed_black << offset
        row_seed_white |= seed_white << offset
        seed_black, seed_white = seeds[cols[line]]
        col_seed_black |= seed_black << offset
        col_seed_white |= seed_white << offset

    col_active = propagate(
        all_active, row_seed_black, row_seed_white,
        row_black, row_white, row_can_black, row_can_white,
        col_black, col_white, col_can_black, col_can_white,
        size, full,
    )
    row_active = propagate(
        all_active, col_seed_black, col_seed_white,
        col_black, col_white, col_can_black, col_can_white,
        row_black, row_white, row_can_black, row_can_white,
        size, full,
    )

    if not row_active and any((row_black[row] | row_white[row]) != full for row in range(size)):
        row_active = all_active
    if not col_active and any((col_black[col] | col_white[col]) != full for col in range(size)):
        col_active = all_active

    while row_active or col_active:
        if row_active:
            active = row_active
            row_active = 0
            forced_black, forced_white = solve_packed(
                size, row_can_black, row_can_white, row_machine, active
            )
            col_active |= propagate(
                active, forced_black, forced_white,
                row_black, row_white, row_can_black, row_can_white,
                col_black, col_white, col_can_black, col_can_white,
                size, full,
            )

        if col_active:
            active = col_active
            col_active = 0
            forced_black, forced_white = solve_packed(
                size, col_can_black, col_can_white, col_machine, active
            )
            row_active |= propagate(
                active, forced_black, forced_white,
                col_black, col_white, col_can_black, col_can_white,
                row_black, row_white, row_can_black, row_can_white,
                size, full,
            )

    for row in range(size):
        if row_black[row] | row_white[row] != full:
            return None
    return row_black


def main():
    input_name = os.listdir("/input")[0]
    with open("/input/" + input_name, "rb") as source:
        lines = source.read().splitlines()
    size = int(lines[0])
    clues = [tuple(map(int, line.split())) if line else () for line in lines[1:]]
    rows = clues[:size]
    cols = clues[size:size * 2]
    solved = solve(rows, cols, size)
    if solved is None:
        raise RuntimeError("puzzle was not solved by line logic")
    if size == 26:
        grid = b"".join(
            format(solved[row], "026b")[::-1].encode("ascii").translate(BINARY_DIGIT_TRANSLATION) + b"\n"
            for row in range(size)
        )
    else:
        grid = b"".join(
            format(solved[row], f"0{size}b")[::-1].encode("ascii").translate(BINARY_DIGIT_TRANSLATION) + b"\n"
            for row in range(size)
        )
    output_name = input_name[:-3] + ".out" if input_name.endswith(".in") else input_name + ".out"
    with open("/output/" + output_name, "wb") as target:
        target.write(grid)


if __name__ == "__main__":
    main()
