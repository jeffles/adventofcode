# coding=utf-8
# Day 10: Icy Expanse
# Crystals seal every robot into its own maze with one shelter.
# Part 1 sums the shortest paths in a region, then multiplies regions.
# Part 2 broadcasts one move to every robot: each robot moves if that
# direction is open and otherwise stays. The cost is the shortest
# sequence that puts every robot on its shelter at the same time.

from collections import deque
import heapq

EXAMPLE = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""


def regions(text):
    return [block.splitlines() for block in text.strip().split("\n\n") if block.strip()]


def shortest(grid, start):
    open_cells = {}
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell != "#":
                open_cells[(x, y)] = cell
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        if open_cells[(x, y)] == "S":
            return dist[(x, y)]
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) in open_cells and (nx, ny) not in dist:
                dist[(nx, ny)] = dist[(x, y)] + 1
                queue.append((nx, ny))
    raise ValueError(f"no shelter reachable from {start}")


def region_cost(grid):
    robots = [
        (x, y)
        for y, row in enumerate(grid)
        for x, cell in enumerate(row)
        if cell == "@"
    ]
    return sum(shortest(grid, robot) for robot in robots)


def product(text):
    result = 1
    for grid in regions(text):
        result *= region_cost(grid)
    return result


def components(grid):
    """Each robot's maze, as (transition[pos][move], dist_to_shelter, start, goal)."""
    open_cells = {}
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell != "#":
                open_cells[(x, y)] = cell
    seen = set()
    found = []
    for origin in open_cells:
        if origin in seen:
            continue
        queue = deque([origin])
        seen.add(origin)
        cells = []
        while queue:
            pos = queue.popleft()
            cells.append(pos)
            x, y = pos
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) in open_cells and (nx, ny) not in seen:
                    seen.add((nx, ny))
                    queue.append((nx, ny))
        if any(open_cells[pos] == "@" for pos in cells):
            robot = next(pos for pos in cells if open_cells[pos] == "@")
            shelter = next(pos for pos in cells if open_cells[pos] == "S")
            found.append((cells, robot, shelter))
    found.sort(key=lambda item: item[1])

    mazes = []
    for cells, robot, shelter in found:
        index = {pos: i for i, pos in enumerate(cells)}
        cellset = set(cells)
        size = len(cells)
        transition = [[0] * 4 for _ in range(size)]
        moves = ((1, 0), (-1, 0), (0, 1), (0, -1))
        for pos, (x, y) in enumerate(cells):
            for move, (dx, dy) in enumerate(moves):
                nxt = (x + dx, y + dy)
                transition[pos][move] = index[nxt] if nxt in cellset else pos
        goal = index[shelter]
        dist = [10**6] * size
        dist[goal] = 0
        queue = deque([goal])
        reverse = [[] for _ in range(size)]
        for pos in range(size):
            for move in range(4):
                reverse[transition[pos][move]].append(pos)
        while queue:
            pos = queue.popleft()
            for prev in reverse[pos]:
                if dist[prev] > dist[pos] + 1:
                    dist[prev] = dist[pos] + 1
                    queue.append(prev)
        mazes.append((transition, dist, index[robot], goal, size))
    return mazes


def broadcast(grid):
    """Fewest shared instructions that park every robot on a shelter."""
    mazes = components(grid)
    count = len(mazes)
    dims = [maze[4] for maze in mazes]

    def pack(positions):
        packed = 0
        scale = 1
        for position, dim in zip(positions, dims):
            packed += position * scale
            scale *= dim
        return packed

    def heuristic(packed):
        estimate = 0
        for transition, dist, start, goal, dim in mazes:
            position = packed % dim
            packed //= dim
            if dist[position] > estimate:
                estimate = dist[position]
        return estimate

    start = pack(maze[2] for maze in mazes)
    goal = pack(maze[3] for maze in mazes)
    queue = [(heuristic(start), 0, start)]
    best = {start: 0}
    closed = set()
    while queue:
        estimate, steps, packed = heapq.heappop(queue)
        if packed in closed or steps != best.get(packed):
            continue
        closed.add(packed)
        if packed == goal:
            return steps
        positions = []
        cursor = packed
        for dim in dims:
            positions.append(cursor % dim)
            cursor //= dim
        for move in range(4):
            nxt = 0
            scale = 1
            remaining = 0
            for index, (transition, dist, start, goal_pos, dim) in enumerate(mazes):
                position = transition[positions[index]][move]
                nxt += position * scale
                scale *= dim
                if dist[position] > remaining:
                    remaining = dist[position]
            next_steps = steps + 1
            if next_steps < best.get(nxt, 10**9):
                best[nxt] = next_steps
                heapq.heappush(queue, (next_steps + remaining, next_steps, nxt))
    raise ValueError("no broadcast sequence reaches every shelter")


def product(text):
    result = 1
    for grid in regions(text):
        result *= region_cost(grid)
    return result


def broadcast_product(text):
    result = 1
    for grid in regions(text):
        result *= broadcast(grid)
    return result


def part1():
    with open("10-input.txt") as f:
        print(product(f.read()))


def part2():
    with open("10-input.txt") as f:
        print(broadcast_product(f.read()))


if __name__ == "__main__":
    assert product(EXAMPLE) == 48384
    assert [broadcast(grid) for grid in regions(EXAMPLE)] == [21, 16, 34]
    part1()
    part2()
