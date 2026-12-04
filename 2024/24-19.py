# coding=utf-8
# Day 19: Linen Layout
# Towel patterns may be concatenated in any order. A design is possible when
# some sequence of patterns spells it exactly. Part 2 counts every sequence.


EXAMPLE = """\
r, wr, b, g, bwu, rb, gb, br

brwrr
bggr
gbbr
rrbgbr
ubwu
bwurrg
brgr
bbrgwb
"""


def parse(text):
    patterns, designs = text.strip().split("\n\n")
    return patterns.split(", "), [line for line in designs.splitlines() if line]


def ways(design, patterns):
    counts = [1] + [0] * len(design)
    for start in range(len(design)):
        if counts[start] == 0:
            continue
        for pattern in patterns:
            if design.startswith(pattern, start):
                counts[start + len(pattern)] += counts[start]
    return counts[-1]


def possible(text):
    patterns, designs = parse(text)
    return sum(ways(design, patterns) > 0 for design in designs)


def arrangements(text):
    patterns, designs = parse(text)
    return sum(ways(design, patterns) for design in designs)


assert possible(EXAMPLE) == 6
assert arrangements(EXAMPLE) == 16


def part1(text):
    print(possible(text))


def part2(text):
    print(arrangements(text))


if __name__ == "__main__":
    puzzle = open("19-input.txt").read()
    part1(puzzle)
    part2(puzzle)
