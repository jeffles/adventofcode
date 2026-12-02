# coding=utf-8
# Day 9: Movie Theater
# Red tiles are opposite corners of a rectangle. The area counts every tile
# from corner to corner, including both edges.
# Part 2 also requires every tile in the rectangle to be red or green: the red
# tiles form a closed loop, green tiles fill its edges and interior.


def tiles_of(text):
    tiles = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            x, y = line.split(",")
            tiles.append((int(x), int(y)))
    return tiles


def largest_area(text):
    tiles = tiles_of(text)
    best = 0
    for i, (x1, y1) in enumerate(tiles):
        for x2, y2 in tiles[i + 1 :]:
            area = (abs(x2 - x1) + 1) * (abs(y2 - y1) + 1)
            if area > best:
                best = area
    return best


def _inside_cells(tiles):
    """Whether each open cell between sorted red coordinates is inside the loop."""
    xs = sorted({x for x, _ in tiles})
    ys = sorted({y for _, y in tiles})
    vertical = []
    loop = tiles + [tiles[0]]
    for (x1, y1), (x2, y2) in zip(loop, loop[1:]):
        if x1 == x2:
            y_lo, y_hi = (y1, y2) if y1 < y2 else (y2, y1)
            vertical.append((x1, y_lo, y_hi))

    width, height = len(xs) - 1, len(ys) - 1
    inside = [[False] * height for _ in range(width)]
    for j in range(height):
        y0, y1 = ys[j], ys[j + 1]
        crossings = sorted(
            x for x, y_lo, y_hi in vertical if y_lo <= y0 and y_hi >= y1
        )
        for i in range(width):
            threshold = xs[i + 1]
            lo, hi = 0, len(crossings)
            while lo < hi:
                mid = (lo + hi) // 2
                if crossings[mid] < threshold:
                    lo = mid + 1
                else:
                    hi = mid
            inside[i][j] = (len(crossings) - lo) % 2 == 1
    return xs, ys, inside


def _prefix(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    prefix = [[0] * (cols + 1) for _ in range(rows + 1)]
    for i in range(rows):
        for j in range(cols):
            prefix[i + 1][j + 1] = (
                prefix[i][j + 1] + prefix[i + 1][j] - prefix[i][j] + (1 if grid[i][j] else 0)
            )
    return prefix


def _range_sum(prefix, i0, i1, j0, j1):
    return prefix[i1][j1] - prefix[i0][j1] - prefix[i1][j0] + prefix[i0][j0]


def largest_green_area(text):
    tiles = tiles_of(text)
    xs, ys, inside = _inside_cells(tiles)
    x_index = {x: i for i, x in enumerate(xs)}
    y_index = {y: i for i, y in enumerate(ys)}
    cell_sum = _prefix(inside)

    width, height = len(xs) - 1, len(ys) - 1
    horizontal = [[False] * width for _ in range(len(ys))]
    for b in range(len(ys)):
        for i in range(width):
            above = b < height and inside[i][b]
            below = b > 0 and inside[i][b - 1]
            horizontal[b][i] = above or below
    vertical = [[False] * height for _ in range(len(xs))]
    for a in range(len(xs)):
        for j in range(height):
            right = a < width and inside[a][j]
            left = a > 0 and inside[a - 1][j]
            vertical[a][j] = left or right
    horizontal_sum = _prefix(horizontal)
    vertical_sum = _prefix(vertical)

    best = 0
    for i, (x1, y1) in enumerate(tiles):
        for x2, y2 in tiles[i + 1 :]:
            area = (abs(x2 - x1) + 1) * (abs(y2 - y1) + 1)
            if area <= best:
                continue
            left, right = sorted((x_index[x1], x_index[x2]))
            bottom, top = sorted((y_index[y1], y_index[y2]))
            if left == right:
                covered = top - bottom
                ok = _range_sum(vertical_sum, left, left + 1, bottom, top) == covered
            elif bottom == top:
                covered = right - left
                ok = _range_sum(horizontal_sum, bottom, bottom + 1, left, right) == covered
            else:
                covered = (right - left) * (top - bottom)
                ok = _range_sum(cell_sum, left, right, bottom, top) == covered
            if ok:
                best = area
    return best


EXAMPLE = """\
7,1
11,1
11,7
9,7
9,5
2,5
2,3
7,3
"""


def part1():
    with open("9-input.txt") as f:
        print(largest_area(f.read()))


def part2():
    with open("9-input.txt") as f:
        print(largest_green_area(f.read()))


if __name__ == "__main__":
    assert largest_area(EXAMPLE) == 50
    assert largest_green_area(EXAMPLE) == 24
    part1()
    part2()
