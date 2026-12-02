# coding=utf-8
# Day 5: Cafeteria
# Fresh ingredient ranges come first, then a blank line, then available IDs.
# Part 1 counts available IDs that fall inside any inclusive range.
# Part 2 counts every distinct ID covered by the ranges, ignoring the available list.


def parse(text):
    ranges_text, ids_text = text.strip().split("\n\n")
    ranges = []
    for line in ranges_text.splitlines():
        start, end = line.split("-")
        ranges.append((int(start), int(end)))
    ids = [int(line) for line in ids_text.splitlines() if line.strip()]
    return ranges, ids


def fresh_count(text):
    ranges, ids = parse(text)
    return sum(any(start <= ingredient <= end for start, end in ranges) for ingredient in ids)


def fresh_ids(text):
    """How many distinct IDs the ranges cover, after merging overlaps."""
    ranges, _ = parse(text)
    merged = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return sum(end - start + 1 for start, end in merged)


EXAMPLE = """\
3-5
10-14
16-20
12-18

1
5
8
11
17
32
"""


def part1():
    with open("5-input.txt") as f:
        print(fresh_count(f.read()))


def part2():
    with open("5-input.txt") as f:
        print(fresh_ids(f.read()))


if __name__ == "__main__":
    assert fresh_count(EXAMPLE) == 3
    assert fresh_ids(EXAMPLE) == 14
    part1()
    part2()
