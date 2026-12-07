# coding=utf-8
# Day 6: Obscured Airfield
# Orthogonal wires form a square grid, but the manual never gives coordinates.
# Opposite corners are a graph-diameter apart. Distances from one corner and
# from an adjacent corner fix every light's row and column.


from collections import defaultdict, deque


EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


def parse(text):
    graph = defaultdict(set)
    for line in text.splitlines():
        if not line.strip():
            continue
        left, right = line.split("-")
        light = int(left)
        for other in right.split(","):
            other = int(other)
            graph[light].add(other)
            graph[other].add(light)
    return graph


def distances(graph, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for other in graph[light]:
            if other not in dist:
                dist[other] = dist[light] + 1
                queue.append(other)
    return dist


def layout(graph):
    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    origin = corners[0]
    from_origin = distances(graph, origin)
    opposite = max(from_origin, key=from_origin.get)
    side = from_origin[opposite] // 2
    adjacent = next(
        corner
        for corner in corners
        if corner != origin and from_origin[corner] == side
    )
    from_adjacent = distances(graph, adjacent)
    positions = {}
    for light in graph:
        column = (from_origin[light] - from_adjacent[light] + side) // 2
        row = from_origin[light] - column
        positions[light] = (column, row)
    return side + 1, positions


def center(text):
    size, positions = layout(parse(text))
    middle = size // 2
    return next(light for light, (column, row) in positions.items() if column == middle and row == middle)


def place(text, anchors):
    """Map grid positions onto the plane so lights 1, 2, and 3 land on their coordinates."""
    positions = layout(parse(text))[1]
    lights = list(anchors)
    origin = positions[lights[0]]
    second = positions[lights[1]]
    third = positions[lights[2]]
    # (column step, row step) relative to light 1, in grid cells and in coordinates.
    a, b = second[0] - origin[0], second[1] - origin[1]
    c, d = third[0] - origin[0], third[1] - origin[1]
    base = anchors[lights[0]]
    step2 = (anchors[lights[1]][0] - base[0], anchors[lights[1]][1] - base[1])
    step3 = (anchors[lights[2]][0] - base[0], anchors[lights[2]][1] - base[1])
    det = a * d - b * c
    column_step = ((d * step2[0] - b * step3[0]) / det, (d * step2[1] - b * step3[1]) / det)
    row_step = ((a * step3[0] - c * step2[0]) / det, (a * step3[1] - c * step2[1]) / det)

    def at(light):
        column, row = positions[light]
        return (
            base[0] + (column - origin[0]) * column_step[0] + (row - origin[1]) * row_step[0],
            base[1] + (column - origin[0]) * column_step[1] + (row - origin[1]) * row_step[1],
        )

    return at


EXAMPLE_ANCHORS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
PUZZLE_ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


assert center(EXAMPLE) == 6
assert place(EXAMPLE, EXAMPLE_ANCHORS)(7) == (12, 22)


if __name__ == "__main__":
    puzzle = open("6-input.txt").read()
    print(center(puzzle))
    x, y = place(puzzle, PUZZLE_ANCHORS)(2026)
    print(f"{x:.0f},{y:.0f}")
