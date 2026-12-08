import os


BITS_BY_SIZE = [tuple(1 << pos for pos in range(size)) for size in range(27)]
REVERSE_BITS_BY_SIZE = [tuple(1 << pos for pos in range(size - 1, -1, -1)) for size in range(27)]
BLACK_NEXT_SCRATCH = [0] * 27
WHITE_NEXT_SCRATCH = [0] * 27
BINARY_DIGIT_TRANSLATION = bytes.maketrans(b"01", b".#")


def build_machine(clues):
    if not clues:
        return 1, 0, 0, 0, 1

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
    return white_stay, white_shift, black_shift, white_shift | black_shift, accept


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


def solve_line(size, known_black, known_white, known, machine):
    white_stay, white_shift, black_shift, shift_mask, accept = machine

    black_next_scratch = BLACK_NEXT_SCRATCH
    white_next_scratch = WHITE_NEXT_SCRATCH
    states = 1
    pos = 0
    for bit in BITS_BY_SIZE[size]:
        if not known & bit:
            black_next = (states & black_shift) << 1
            white_next = (states & white_stay) | ((states & white_shift) << 1)
            states = black_next | white_next
            black_next_scratch[pos] = black_next
            white_next_scratch[pos] = white_next
        elif known_black & bit:
            states = (states & black_shift) << 1
        else:
            states = (states & white_stay) | ((states & white_shift) << 1)
        pos += 1

    forced_black = 0
    forced_white = 0
    after = accept
    pos = size - 1
    for bit in REVERSE_BITS_BY_SIZE[size]:
        if not known & bit:
            can_black = black_next_scratch[pos] & after
            can_white = white_next_scratch[pos] & after
            if can_black:
                if not can_white:
                    forced_black |= bit
            else:
                forced_white |= bit
            after = ((after >> 1) & shift_mask) | (after & white_stay)
        elif known_black & bit:
            after = (after >> 1) & black_shift
        else:
            after = (after & white_stay) | ((after >> 1) & white_shift)
        pos -= 1
    return forced_black, forced_white


def solve(rows, cols, size):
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
    row_machines = [machines[clue] for clue in rows]
    col_machines = [machines[clue] for clue in cols]

    for row in range(size):
        seed_black, seed_white = seeds[rows[row]]
        row_black[row] |= seed_black
        row_white[row] |= seed_white
        bits = seed_black | seed_white
        while bits:
            cell_bit = bits & -bits
            col = cell_bit.bit_length() - 1
            bits ^= cell_bit
            if seed_black & cell_bit:
                col_black[col] |= 1 << row
            else:
                col_white[col] |= 1 << row
    for col in range(size):
        seed_black, seed_white = seeds[cols[col]]
        col_black[col] |= seed_black
        col_white[col] |= seed_white
        bits = seed_black | seed_white
        while bits:
            cell_bit = bits & -bits
            row = cell_bit.bit_length() - 1
            bits ^= cell_bit
            if seed_black & cell_bit:
                row_black[row] |= 1 << col
            else:
                row_white[row] |= 1 << col

    full = (1 << size) - 1
    queue = [size + col for col in range(size)] + list(range(size))
    queued_rows = full
    queued_cols = full
    append = queue.append

    for item in queue:
        if item < size:
            row = item
            rowbit = 1 << row
            queued_rows &= ~rowbit
            black = row_black[row]
            white = row_white[row]
            if black | white == full:
                continue
            forced_black, forced_white = solve_line(
                size, black, white, black | white, row_machines[row]
            )
            new_black = forced_black & ~black
            new_white = forced_white & ~white
            if new_black or new_white:
                row_black[row] = black | new_black
                row_white[row] = white | new_white
                bits = new_black | new_white
                while bits:
                    cell_bit = bits & -bits
                    col = cell_bit.bit_length() - 1
                    bits ^= cell_bit
                    if new_black & cell_bit:
                        col_black[col] |= rowbit
                    else:
                        col_white[col] |= rowbit
                    if not queued_cols & cell_bit:
                        queued_cols |= cell_bit
                        append(size + col)
        else:
            col = item - size
            colbit = 1 << col
            queued_cols &= ~colbit
            black = col_black[col]
            white = col_white[col]
            if black | white == full:
                continue
            forced_black, forced_white = solve_line(
                size, black, white, black | white, col_machines[col]
            )
            new_black = forced_black & ~black
            new_white = forced_white & ~white
            if new_black or new_white:
                col_black[col] = black | new_black
                col_white[col] = white | new_white
                bits = new_black | new_white
                while bits:
                    cell_bit = bits & -bits
                    row = cell_bit.bit_length() - 1
                    bits ^= cell_bit
                    rowbit = 1 << row
                    if new_black & cell_bit:
                        row_black[row] |= colbit
                    else:
                        row_white[row] |= colbit
                    if not queued_rows & rowbit:
                        queued_rows |= rowbit
                        append(row)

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
