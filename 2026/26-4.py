# coding=utf-8
# Day 4: Perilous Pier
# A barcode printer repeats one short color list until the barcode is full.
# Question marks may be any color. The cost of a barcode is the shortest list
# whose repetition matches every known color.
# Part 2 joins every line into one barcode. A period fails when two different
# known colors sit a multiple of that period apart.


EXAMPLE = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""


def instructions(barcode):
    for period in range(1, len(barcode) + 1):
        colors = {}
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            slot = index % period
            if colors.setdefault(slot, color) != color:
                break
        else:
            return period


def total(text):
    return sum(instructions(line) for line in text.splitlines() if line)


LONG = """\
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""


def fewest(barcode):
    positions = {}
    for index, color in enumerate(barcode):
        if color != "?":
            positions.setdefault(color, []).append(index)
    bad = bytearray(len(barcode))
    colors = list(positions)
    for left in range(len(colors)):
        for right in range(left + 1, len(colors)):
            for start in positions[colors[left]]:
                for end in positions[colors[right]]:
                    bad[abs(end - start)] = 1
    for period in range(1, len(barcode) + 1):
        if not any(bad[distance] for distance in range(period, len(barcode), period)):
            return period


assert total(EXAMPLE) == 16
assert "".join(LONG.split()) == "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
assert fewest("".join(LONG.split())) == 16
assert all(instructions(line) == fewest(line) for line in EXAMPLE.splitlines() if line)


def part1(text):
    print(total(text))


def part2(text):
    print(fewest("".join(text.split())))


if __name__ == "__main__":
    puzzle = open("4-input.txt").read()
    part1(puzzle)
    part2(puzzle)
