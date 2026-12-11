# coding=utf-8
# Day 11: Sprawling Warehouse
# The logistics program starts with the item number in acc and runs
# each instruction once. A conditional skips the update when it fails.
# acc = acc + X adds X. acc = X - acc replaces acc with X - acc.

import re

EXAMPLE = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""

ADD = re.compile(r"acc = acc \+ (-?\d+)(?: if acc ([<>]) (-?\d+))?$")
SUB = re.compile(r"acc = (-?\d+) - acc(?: if acc ([<>]) (-?\d+))?$")


def parse(line):
    match = ADD.match(line)
    if match:
        value, op, bound = match.groups()
        return ("add", int(value), op, None if bound is None else int(bound))
    match = SUB.match(line)
    if match:
        value, op, bound = match.groups()
        return ("sub", int(value), op, None if bound is None else int(bound))
    raise ValueError(line)


def enabled(acc, op, bound):
    if op is None:
        return True
    if op == "<":
        return acc < bound
    return acc > bound


def run(program, acc):
    for kind, value, op, bound in program:
        if not enabled(acc, op, bound):
            continue
        if kind == "add":
            acc += value
        else:
            acc = value - acc
    return acc


def clip(lo, hi, clo, chi):
    if clo is not None:
        lo = max(lo, clo)
    if chi is not None:
        hi = min(hi, chi)
    if lo > hi:
        return []
    return [(lo, hi)]


def merge(intervals):
    intervals = [interval for interval in intervals if interval[0] <= interval[1]]
    intervals.sort()
    merged = []
    for lo, hi in intervals:
        if merged and lo <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return [tuple(interval) for interval in merged]


def preimage(lo, hi, instruction):
    """Values that this instruction maps into the inclusive range [lo, hi]."""
    kind, value, op, bound = instruction
    if kind == "add":
        executed = (lo - value, hi - value)
    else:
        executed = (value - hi, value - lo)
    if op is None:
        return [executed]
    if op == "<":
        skipped = clip(lo, hi, bound, None)
        executed = clip(*executed, None, bound - 1)
    else:
        skipped = clip(lo, hi, None, bound)
        executed = clip(*executed, bound + 1, None)
    return skipped + executed


def locations(program, item):
    """How many starting values end with the accumulator equal to item."""
    intervals = [(item, item)]
    for instruction in reversed(program):
        intervals = merge(
            piece
            for lo, hi in intervals
            for piece in preimage(lo, hi, instruction)
        )
    return sum(hi - lo + 1 for lo, hi in intervals)


def load():
    with open("11-input.txt") as f:
        return [parse(line.strip()) for line in f if line.strip()]


def part1():
    print(run(load(), 2026))


def part2():
    print(locations(load(), 2026))


if __name__ == "__main__":
    example = [parse(line) for line in EXAMPLE.splitlines() if line.strip()]
    assert run(example, 2026) == 3545
    assert locations(example, 2026) == 40
    part1()
    part2()
