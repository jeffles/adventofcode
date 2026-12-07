# coding=utf-8
# Day 21: Keypad Conundrum
# A chain of robots types a door code. You control a directional keypad,
# which controls another, which controls another, which presses the numeric
# keypad. Arms start on A and panic if they cross a gap. Part 1 uses two
# robots; part 2 uses twenty-five. Complexity is the shortest input length
# times the code's number.


from functools import cache


EXAMPLE = """\
029A
980A
179A
456A
379A
"""

NUMERIC = {
    "7": (0, 0), "8": (0, 1), "9": (0, 2),
    "4": (1, 0), "5": (1, 1), "6": (1, 2),
    "1": (2, 0), "2": (2, 1), "3": (2, 2),
    "0": (3, 1), "A": (3, 2),
}
DIRECTIONAL = {
    "^": (0, 1), "A": (0, 2),
    "<": (1, 0), "v": (1, 1), ">": (1, 2),
}
PADS = {"num": NUMERIC, "dir": DIRECTIONAL}
STEPS = {"^": (-1, 0), "v": (1, 0), "<": (0, -1), ">": (0, 1)}


def routes(pad, start, end):
    """Shortest gap-free moves. Identical directions stay together, so at most two paths."""
    positions = set(pad.values())
    row, col = pad[start]
    end_row, end_col = pad[end]
    vertical = ("v" if end_row > row else "^") * abs(end_row - row)
    horizontal = (">" if end_col > col else "<") * abs(end_col - col)

    def clear(path):
        at = (row, col)
        for step in path:
            dr, dc = STEPS[step]
            at = (at[0] + dr, at[1] + dc)
            if at not in positions:
                return False
        return True

    if not vertical and not horizontal:
        return ("",)
    options = []
    if horizontal and clear(horizontal + vertical):
        options.append(horizontal + vertical)
    if vertical and clear(vertical + horizontal) and vertical + horizontal not in options:
        options.append(vertical + horizontal)
    return tuple(options)


@cache
def presses(sequence, depth, pad):
    if depth == 0:
        return len(sequence)
    total = 0
    position = "A"
    for char in sequence:
        total += min(presses(route + "A", depth - 1, "dir") for route in routes(PADS[pad], position, char))
        position = char
    return total


def complexity(text, robots):
    # One directional keypad is yours; `robots` more sit between you and the door.
    return sum(presses(code, robots + 1, "num") * int(code[:-1]) for code in text.split())


assert complexity(EXAMPLE, 2) == 126384
assert [presses(code, 3, "num") for code in EXAMPLE.split()] == [68, 60, 68, 64, 64]
assert complexity(EXAMPLE, 25) == 154115708116294


if __name__ == "__main__":
    puzzle = open("21-input.txt").read()
    print(complexity(puzzle, 2))
    print(complexity(puzzle, 25))
