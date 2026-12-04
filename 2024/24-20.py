# coding=utf-8
# Day 20: Race Condition
# The racetrack is one path. A cheat may cut through walls, then must land
# back on the track. Part 1 allows two picoseconds. Part 2 allows twenty.
# Count cheats that save at least 100 picoseconds.


from collections import Counter, deque


EXAMPLE = """\
###############
#...#...#.....#
#.#.#.#.#.###.#
#S#...#.#.#...#
#######.#.#.###
#######.#.#...#
#######.#.###.#
###..E#...#...#
###.#######.###
#...###...#...#
#.#####.#.###.#
#.#...#.#.#...#
#.#.#.#.#.#.###
#...#...#...###
###############
"""


def distances(grid):
    start = next((row, col) for row, line in enumerate(grid) for col, cell in enumerate(line) if cell == "S")
    end = next((row, col) for row, line in enumerate(grid) for col, cell in enumerate(line) if cell == "E")
    dist = {start: 0}
    queue = deque([start])
    while queue:
        row, col = queue.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (row + dr, col + dc)
            if nxt in dist or grid[nxt[0]][nxt[1]] == "#":
                continue
            dist[nxt] = dist[(row, col)] + 1
            queue.append(nxt)
    return dist, dist[end]


def saved_counts(grid, limit):
    dist, _ = distances(grid)
    counts = Counter()
    for (row, col), start in dist.items():
        for dr in range(-limit, limit + 1):
            remaining = limit - abs(dr)
            for dc in range(-remaining, remaining + 1):
                manhattan = abs(dr) + abs(dc)
                if manhattan == 0 or (row + dr, col + dc) not in dist:
                    continue
                saved = dist[(row + dr, col + dc)] - start - manhattan
                if saved > 0:
                    counts[saved] += 1
    return counts


def cheats(text, limit, minimum):
    grid = text.splitlines()
    return sum(count for saved, count in saved_counts(grid, limit).items() if saved >= minimum)


assert distances(EXAMPLE.splitlines())[1] == 84
assert saved_counts(EXAMPLE.splitlines(), 2) == Counter({
    2: 14,
    4: 14,
    6: 2,
    8: 4,
    10: 2,
    12: 3,
    20: 1,
    36: 1,
    38: 1,
    40: 1,
    64: 1,
})
assert {
    saved: count
    for saved, count in saved_counts(EXAMPLE.splitlines(), 20).items()
    if saved >= 50
} == {
    50: 32,
    52: 31,
    54: 29,
    56: 39,
    58: 25,
    60: 23,
    62: 20,
    64: 19,
    66: 12,
    68: 14,
    70: 12,
    72: 22,
    74: 4,
    76: 3,
}


def part1(text):
    print(cheats(text, 2, 100))


def part2(text):
    print(cheats(text, 20, 100))


if __name__ == "__main__":
    puzzle = open("20-input.txt").read()
    part1(puzzle)
    part2(puzzle)
