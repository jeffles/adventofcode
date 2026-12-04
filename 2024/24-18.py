# coding=utf-8
# Day 18: RAM Run
# Bytes fall in order onto a square grid. After the first kilobyte, the
# shortest path from the top left to the bottom right avoids corrupted cells.
# Part 2 finds the first later byte that leaves no path at all.


from collections import deque


EXAMPLE = """\
5,4
4,2
4,5
3,0
2,1
6,3
2,4
1,5
0,6
3,3
2,6
5,1
1,2
5,5
2,5
6,5
1,4
0,4
6,4
1,1
6,1
1,0
0,5
1,6
2,0
"""


def parse(text):
    return [tuple(int(part) for part in line.split(",")) for line in text.splitlines() if line.strip()]


def shortest(positions, fallen, size):
    corrupted = set(positions[:fallen])
    goal = (size, size)
    queue = deque([(0, 0, 0)])
    seen = {(0, 0)}
    while queue:
        x, y, steps = queue.popleft()
        if (x, y) == goal:
            return steps
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if nx < 0 or ny < 0 or nx > size or ny > size:
                continue
            if (nx, ny) in corrupted or (nx, ny) in seen:
                continue
            seen.add((nx, ny))
            queue.append((nx, ny, steps + 1))
    return None


def first_blocker(positions, size):
    low = 0
    high = len(positions)
    while low < high:
        mid = (low + high) // 2
        if shortest(positions, mid, size) is None:
            high = mid
        else:
            low = mid + 1
    x, y = positions[low - 1]
    return f"{x},{y}"


assert shortest(parse(EXAMPLE), 12, 6) == 22
assert first_blocker(parse(EXAMPLE), 6) == "6,1"


def part1(positions):
    print(shortest(positions, 1024, 70))


def part2(positions):
    print(first_blocker(positions, 70))


if __name__ == "__main__":
    positions = parse(open("18-input.txt").read())
    part1(positions)
    part2(positions)
