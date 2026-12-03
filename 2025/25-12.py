# coding=utf-8
# Day 12: Christmas Tree Farm
# Presents may be rotated or flipped. A dot in a shape does not occupy a cell.
# Each shape fits in a 3 by 3 box, so a region that has one such box per present
# can hold them without overlap. Smaller regions are packed by searching.


def parse(text):
    shapes = []
    regions = []
    for block in text.strip().split("\n\n"):
        lines = block.splitlines()
        header = lines[0]
        if "x" in header:
            for line in lines:
                dimensions, counts = line.split(": ")
                width, height = (int(part) for part in dimensions.split("x"))
                regions.append((width, height, [int(count) for count in counts.split()]))
        else:
            cells = [
                (row, col)
                for row, line in enumerate(lines[1:])
                for col, cell in enumerate(line)
                if cell == "#"
            ]
            shapes.append(cells)
    return shapes, regions


def orientations(cells):
    found = []
    seen = set()
    current = cells
    for _ in range(2):
        for _ in range(4):
            current = [(col, -row) for row, col in current]
            min_row = min(row for row, _ in current)
            min_col = min(col for _, col in current)
            normal = tuple(sorted((row - min_row, col - min_col) for row, col in current))
            if normal not in seen:
                seen.add(normal)
                found.append(normal)
        current = [(row, -col) for row, col in cells]
    return found


def placements(width, height, variants):
    masks = []
    seen = set()
    for variant in variants:
        shape_height = max(row for row, _ in variant) + 1
        shape_width = max(col for _, col in variant) + 1
        for row in range(height - shape_height + 1):
            for col in range(width - shape_width + 1):
                mask = 0
                for d_row, d_col in variant:
                    mask |= 1 << ((row + d_row) * width + (col + d_col))
                if mask not in seen:
                    seen.add(mask)
                    masks.append(mask)
    return masks


def search_fit(width, height, counts, variants):
    pieces = [index for index, count in enumerate(counts) for _ in range(count)]
    options = [placements(width, height, variants[index]) for index in range(len(variants))]
    pieces.sort(key=lambda index: len(options[index]))
    sizes = [len(variants[index][0]) for index in pieces]
    area = width * height

    def place(index, occupied, filled):
        if index == len(pieces):
            return True
        if area - filled < sum(sizes[index:]):
            return False
        size = sizes[index]
        for mask in options[pieces[index]]:
            if occupied & mask == 0 and place(index + 1, occupied | mask, filled + size):
                return True
        return False

    return place(0, 0, 0)


def region_fits(width, height, counts, variants, box):
    needed = sum(count * len(variants[index][0]) for index, count in enumerate(counts))
    if needed > width * height:
        return False
    boxes = (width // box) * (height // box)
    if sum(counts) <= boxes:
        return True
    return search_fit(width, height, counts, variants)


def fitting_regions(text):
    shapes, regions = parse(text)
    variants = [orientations(shape) for shape in shapes]
    box = max(max(row for row, _ in shape) for variants_of in variants for shape in variants_of) + 1
    box = max(
        box,
        max(max(col for _, col in shape) for variants_of in variants for shape in variants_of) + 1,
    )
    return sum(region_fits(width, height, counts, variants, box) for width, height, counts in regions)


EXAMPLE = """\
0:
###
##.
##.

1:
###
##.
.##

2:
.##
###
##.

3:
##.
###
##.

4:
###
#..
###

5:
###
.#.
###

4x4: 0 0 0 0 2 0
12x5: 1 0 1 0 2 2
12x5: 1 0 1 0 3 2
"""


def part1():
    with open("12-input.txt") as f:
        print(fitting_regions(f.read()))


if __name__ == "__main__":
    assert fitting_regions(EXAMPLE) == 2
    part1()
