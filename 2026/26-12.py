# coding=utf-8
# Day 12: Unfathomable Workshop
# Room T is expanded eight times, then each cell becomes that room's
# mundane floor plan. Every mundane room opens at the middle of each wall.
# The shortest left-to-right walk always uses those center doors, so each
# larger copy is a grid of smaller copies joined by a single doorway step.

import heapq
from collections import deque

EXAMPLE = {
    "T": (
        ["92tt9", "2929t", "TTt2T", "ttt29", "99t9t"],
        ["##.##", "##..#", "..#..", "#...#", "##.##"],
    ),
    "t": (
        ["t9tt9", "9t2tt", "t9t9t", "tt22t", "9tt29"],
        ["##.##", "##..#", "..#..", "#..##", "##.##"],
    ),
    "9": (
        ["92229", "ttt9t", "t2ttt", "t9t29", "9tt9t"],
        ["##.##", "###.#", "..#..", "#.###", "##.##"],
    ),
    "2": (
        ["92299", "222t2", "222t2", "9t222", "29229"],
        ["##.##", "#..##", "..#..", "##..#", "##.##"],
    ),
}

SIDES = "NESW"
SIDE_INDEX = {side: index for index, side in enumerate(SIDES)}
STEP = {1: (0, 1, 3), 3: (0, -1, 1), 0: (-1, 0, 2), 2: (1, 0, 0)}


def load(path):
    lines = open(path).read().splitlines()
    chunks = []
    current = []
    for line in lines + [""]:
        if line.strip():
            current.append(line)
        elif current:
            chunks.append(current)
            current = []
    rooms = {}
    for index in range(0, len(chunks), 3):
        name = chunks[index][0].split('"')[1]
        rooms[name] = (chunks[index + 1], chunks[index + 2])
    return rooms


def door(side, size):
    middle = size // 2
    return {"N": (middle, 0), "S": (middle, size - 1), "W": (0, middle), "E": (size - 1, middle)}[side]


def room_distances(grid):
    """Steps between the four door cells of one mundane room."""
    size = len(grid)
    open_cells = {(x, y) for y, row in enumerate(grid) for x, cell in enumerate(row) if cell == "."}
    ports = {side: door(side, size) for side in SIDES}

    def bfs(start):
        distances = {start: 0}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for nxt in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if nxt in open_cells and nxt not in distances:
                    distances[nxt] = distances[(x, y)] + 1
                    queue.append(nxt)
        return distances

    matrix = {}
    for start_side in SIDES:
        distances = bfs(ports[start_side])
        for end_side in SIDES:
            matrix[(start_side, end_side)] = (
                0 if start_side == end_side else distances.get(ports[end_side])
            )
    return matrix


def cross(pattern, matrices, start_side, end_side):
    """Fewest steps from the center door on one side to the center door on another."""
    if start_side == end_side:
        return 0
    size = len(pattern)
    middle = size // 2
    starts = {
        "W": (middle, 0, 3),
        "E": (middle, size - 1, 1),
        "N": (0, middle, 0),
        "S": (size - 1, middle, 2),
    }
    start = starts[start_side]
    best = {start: 0}
    queue = [(0, *start)]
    while queue:
        steps, row, col, side = heapq.heappop(queue)
        if steps != best.get((row, col, side)):
            continue
        name = SIDES[side]
        on_end = (
            (name == "E" and col == size - 1 and row == middle)
            or (name == "W" and col == 0 and row == middle)
            or (name == "N" and row == 0 and col == middle)
            or (name == "S" and row == size - 1 and col == middle)
        )
        if steps and name == end_side and on_end:
            return steps
        matrix = matrices[pattern[row][col]]
        for next_side, next_name in enumerate(SIDES):
            weight = matrix[(name, next_name)]
            if not weight:
                continue
            nxt = (row, col, next_side)
            if steps + weight < best.get(nxt, 10**30):
                best[nxt] = steps + weight
                heapq.heappush(queue, (steps + weight, *nxt))
        drow, dcol, enter = STEP[side]
        nrow, ncol = row + drow, col + dcol
        if 0 <= nrow < size and 0 <= ncol < size:
            nxt = (nrow, ncol, enter)
            if steps + 1 < best.get(nxt, 10**30):
                best[nxt] = steps + 1
                heapq.heappush(queue, (steps + 1, *nxt))
    return None


def expand(rooms, matrices, levels):
    for _ in range(levels):
        lifted = {}
        for name, (pattern, _floor) in rooms.items():
            lifted[name] = {
                (start, end): cross(pattern, matrices, start, end)
                for start in SIDES
                for end in SIDES
            }
        matrices = lifted
    return matrices


def fewest_steps(rooms, levels=9):
    matrices = {name: room_distances(floor) for name, (_pattern, floor) in rooms.items()}
    matrices = expand(rooms, matrices, levels)
    return matrices["T"][("W", "E")]


def part1():
    print(fewest_steps(load("12-input.txt")))


if __name__ == "__main__":
    assert fewest_steps(EXAMPLE) == 19472200
    part1()
