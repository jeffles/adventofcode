# coding=utf-8
# Day 1: Secret Entrance
# Dial is 0..99, starts at 50. L moves toward lower numbers, R toward higher.
# Part 1 counts rotations that end on 0.
# Part 2 (method 0x434C49434B) counts every click that lands on 0.


def _rotations(text):
    for line in text.splitlines():
        line = line.strip()
        if line:
            yield line[0], int(line[1:])


def password(rotations, start=50):
    pos = start
    zeros = 0
    for direction, distance in _rotations(rotations):
        if direction == "L":
            pos = (pos - distance) % 100
        else:
            pos = (pos + distance) % 100
        if pos == 0:
            zeros += 1
    return zeros


def password_clicks(rotations, start=50):
    """Count every click that leaves the dial pointing at 0."""
    pos = start
    zeros = 0
    for direction, distance in _rotations(rotations):
        step = -1 if direction == "L" else 1
        for _ in range(distance):
            pos = (pos + step) % 100
            if pos == 0:
                zeros += 1
    return zeros


EXAMPLE = """\
L68
L30
R48
L5
R60
L55
L1
L99
R14
L82
"""


def part1():
    with open("1-input.txt") as f:
        print(password(f.read()))


def part2():
    with open("1-input.txt") as f:
        print(password_clicks(f.read()))


if __name__ == "__main__":
    assert password(EXAMPLE) == 3
    assert password_clicks(EXAMPLE) == 6
    assert password_clicks("R1000\n", start=50) == 10
    part1()
    part2()
