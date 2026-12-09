import os


BINARY_DIGIT_TRANSLATION = bytes.maketrans(b"01", b".#")
FORWARD_BLACK = [0] * 26
FORWARD_WHITE = [0] * 26


def build_machine(clues):
    if not clues:
        return 1, 0, 0, 1
    white_stay = 1
    white_shift = 0
    black_shift = 0
    state = 0
    last = len(clues) - 1
    for run_index, length in enumerate(clues):
        black_shift |= ((1 << length) - 1) << state
        state += length
        if run_index == last:
            white_stay |= 1 << state
            accept = 1 << state
        else:
            white_shift |= 1 << state
            state += 1
            white_stay |= 1 << state
    return white_stay, white_shift, black_shift, accept



def lane_layout(size, clues):
    widest = 3
    for clue in clues:
        if clue:
            widest = max(widest, sum(clue) + len(clue) + 2)
    width = max(widest, size)
    state_mask = ((1 << (width - 2)) - 1) << 1
    bits = [1 << (width * lane) for lane in range(size)]
    categories = [state_mask << (width * lane) for lane in range(size)]
    rep = sum(bits)
    return width, state_mask, rep, state_mask * rep, (1 << (width - 1)) * rep, bits, categories


def combine_machines(clues, machines, width):
    white_stay = 0
    white_shift = 0
    black_shift = 0
    accept = 0
    for lane, clue in enumerate(clues):
        scalar_white_stay, scalar_white_shift, scalar_black_shift, scalar_accept = machines[clue]
        offset = width * lane + 1
        white_stay |= scalar_white_stay << offset
        white_shift |= scalar_white_shift << offset
        black_shift |= scalar_black_shift << offset
        accept |= scalar_accept << offset
    return white_stay, white_shift, black_shift, accept


def solve_packed(size, can_black, can_white, machine, active, layout):
    width, state_mask, ones, _, sentinel, _, _ = layout
    white_stay, white_shift, black_shift, accept = machine
    states = active << 1
    forward_black = FORWARD_BLACK
    forward_white = FORWARD_WHITE
    for pos in range(size):
        black_next = (states & black_shift) << 1
        white_next = (states & white_stay) | ((states & white_shift) << 1)
        forward_black[pos] = black_next
        forward_white[pos] = white_next
        states = (black_next & can_black[pos]) | (white_next & can_white[pos])

    forced_black = 0
    forced_white = 0
    after = accept & (active * state_mask)
    for pos in range(size - 1, -1, -1):
        black_possible = forward_black[pos] & after
        white_possible = forward_white[pos] & after
        black_zero = (black_possible - ones) & sentinel
        white_zero = (white_possible - ones) & sentinel
        shift = width - 1 - pos
        forced_black |= white_zero >> shift
        forced_white |= black_zero >> shift
        down = after >> 1
        after_black = down & black_shift
        after_white = (after & white_stay) | (down & white_shift)
        after = (after_black & can_black[pos]) | (after_white & can_white[pos])
    return forced_black, forced_white


def propagate(active, forced_black, forced_white, own, other, size, full):
    own_black, own_white = own[:2]
    other_black, other_white, other_can_black, other_can_white = other[:4]
    own_width, own_bits = own[4][0], own[4][5]
    other_bits, other_categories = other[4][5], other[4][6]
    opposite_active = 0
    for line in range(size):
        if not active & own_bits[line]:
            continue
        offset = own_width * line
        want_black = (forced_black >> offset) & full
        want_white = (forced_white >> offset) & full
        known = own_black[line] | own_white[line]
        new_black = want_black & ~known
        new_white = want_white & ~known
        bits = new_black | new_white
        if not bits:
            continue
        own_black[line] |= new_black
        own_white[line] |= new_white
        line_bit = 1 << line
        for changed, other_fill, other_impossible in (
            (new_black, other_black, other_can_white),
            (new_white, other_white, other_can_black),
        ):
            bits = changed
            while bits:
                cell_bit = bits & -bits
                pos = cell_bit.bit_length() - 1
                bits ^= cell_bit
                opposite_active |= other_bits[pos]
                other_fill[pos] |= line_bit
                other_impossible[line] &= ~other_categories[pos]
    return opposite_active


def turn(active, own, other, size, full):
    forced_black, forced_white = solve_packed(
        size, own[2], own[3], own[5], active, own[4]
    )
    return propagate(active, forced_black, forced_white, own, other, size, full)


def solve(rows, cols, size):
    if size == 1:
        return [1 if rows[0] else 0]

    machines = {}
    for clue in rows + cols:
        if clue not in machines:
            machines[clue] = build_machine(clue)

    row_layout = lane_layout(size, rows)
    col_layout = lane_layout(size, cols)
    row_width = row_layout[0]
    col_width = col_layout[0]
    row_machine = combine_machines(rows, machines, row_width)
    col_machine = combine_machines(cols, machines, col_width)
    row_black, row_white, col_black, col_white = [[0] * size for _ in range(4)]
    row_side = (
        row_black, row_white,
        [row_layout[3]] * size, [row_layout[3]] * size,
        row_layout, row_machine,
    )
    col_side = (
        col_black, col_white,
        [col_layout[3]] * size, [col_layout[3]] * size,
        col_layout, col_machine,
    )
    full = (1 << size) - 1

    row_active = row_layout[2]
    col_active = col_layout[2]

    while row_active or col_active:
        if row_active:
            active = row_active
            row_active = 0
            col_active |= turn(active, row_side, col_side, size, full)
        if col_active:
            active = col_active
            col_active = 0
            row_active |= turn(active, col_side, row_side, size, full)

    for row in range(size):
        if row_black[row] | row_white[row] != full:
            return None
    return row_black


def main():
    input_name = os.listdir("/input")[0]
    lines = open("/input/" + input_name, "rb").read().splitlines()
    size = int(lines[0])
    clues = [tuple(map(int, line.split())) if line else () for line in lines[1:]]
    solved = solve(clues[:size], clues[size:size * 2], size)
    if solved is None:
        raise RuntimeError("puzzle was not solved by line logic")
    grid = b"".join(
        format(solved[row], f"0{size}b")[::-1].encode("ascii").translate(BINARY_DIGIT_TRANSLATION) + b"\n"
        for row in range(size)
    )
    open("/output/" + input_name[:-3] + ".out", "wb").write(grid)


if __name__ == "__main__":
    main()
