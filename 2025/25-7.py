# coding=utf-8
# Day 7: Laboratories
# A tachyon beam falls from S. A splitter (^) stops that beam and sends new
# beams downward from the cells on its immediate left and right.
# Part 1 counts splits, merging beams that share a cell.
# Part 2 counts many-worlds timelines: each splitter sends every arriving
# timeline down both sides, and timelines that meet again stay distinct.


def splits(text):
    grid = [line.strip() for line in text.splitlines() if line.strip()]
    width = len(grid[0])
    start_row, start_col = next(
        (row, line.index("S")) for row, line in enumerate(grid) if "S" in line
    )
    beams = {start_col}
    count = 0
    for row in range(start_row + 1, len(grid)):
        nxt = set()
        for col in beams:
            if grid[row][col] == "^":
                count += 1
                if col > 0:
                    nxt.add(col - 1)
                if col + 1 < width:
                    nxt.add(col + 1)
            else:
                nxt.add(col)
        beams = nxt
    return count


def timelines(text):
    """Timelines still active once every particle has left the manifold."""
    grid = [line.strip() for line in text.splitlines() if line.strip()]
    width = len(grid[0])
    start_row, start_col = next(
        (row, line.index("S")) for row, line in enumerate(grid) if "S" in line
    )
    beams = {start_col: 1}
    finished = 0
    for row in range(start_row + 1, len(grid)):
        nxt = {}
        for col, count in beams.items():
            if grid[row][col] == "^":
                for side in (col - 1, col + 1):
                    if 0 <= side < width:
                        nxt[side] = nxt.get(side, 0) + count
                    else:
                        finished += count
            else:
                nxt[col] = nxt.get(col, 0) + count
        beams = nxt
    return sum(beams.values()) + finished


EXAMPLE = """\
.......S.......
...............
.......^.......
...............
......^.^......
...............
.....^.^.^.....
...............
....^.^...^....
...............
...^.^...^.^...
...............
..^...^.....^..
...............
.^.^.^.^.^...^.
...............
"""


def part1():
    with open("7-input.txt") as f:
        print(splits(f.read()))


def part2():
    with open("7-input.txt") as f:
        print(timelines(f.read()))


if __name__ == "__main__":
    assert splits(EXAMPLE) == 21
    assert timelines(EXAMPLE) == 40
    part1()
    part2()
