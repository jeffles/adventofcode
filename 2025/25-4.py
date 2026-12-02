# coding=utf-8
# Day 4: Printing Department
# A forklift can access a roll of paper (@) when fewer than four of the eight
# adjacent positions also hold a roll. Part 1 counts those rolls. Part 2 removes
# them and repeats, since each removal can uncover more rolls.


NEIGHBORS = (
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
)


def grid_of(text):
    return [list(line.strip()) for line in text.splitlines() if line.strip()]


def nearby_rolls(grid, row, col):
    rows, cols = len(grid), len(grid[0])
    return sum(
        1
        for dr, dc in NEIGHBORS
        if 0 <= row + dr < rows
        and 0 <= col + dc < cols
        and grid[row + dr][col + dc] == "@"
    )


def accessible_positions(grid):
    return [
        (row, col)
        for row in range(len(grid))
        for col in range(len(grid[0]))
        if grid[row][col] == "@" and nearby_rolls(grid, row, col) < 4
    ]


def accessible(text):
    return len(accessible_positions(grid_of(text)))


def removable(text):
    """Remove every accessible roll, then repeat until none remain."""
    grid = grid_of(text)
    total = 0
    while True:
        batch = accessible_positions(grid)
        if not batch:
            return total
        for row, col in batch:
            grid[row][col] = "."
        total += len(batch)


EXAMPLE = """\
..@@.@@@@.
@@@.@.@.@@
@@@@@.@.@@
@.@@@@..@.
@@.@@@@.@@
.@@@@@@@.@
.@.@.@.@@@
@.@@@.@@@@
.@@@@@@@@.
@.@.@@@.@.
"""


def part1():
    with open("4-input.txt") as f:
        print(accessible(f.read()))


def part2():
    with open("4-input.txt") as f:
        print(removable(f.read()))


if __name__ == "__main__":
    assert accessible(EXAMPLE) == 13
    assert removable(EXAMPLE) == 43
    part1()
    part2()
