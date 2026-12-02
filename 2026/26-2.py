# coding=utf-8
# Day 2: Fulminating Farmland
# Waypoints repeat roygbv. From the current color, each instruction
# moves forward to the next waypoint of that color (distance 1..6).

COLORS = "roygbv"


def distance(program):
    pos = 0  # start on red
    total = 0
    for ch in program.strip():
        target = COLORS.index(ch)
        step = (target - pos) % 6
        if step == 0:
            step = 6
        total += step
        pos = target
    return total


def step(pos, target):
    dist = (target - pos) % 6
    return 6 if dist == 0 else dist


def rearrange(program):
    """At each step, use the remaining color that travels furthest."""
    counts = [program.count(c) for c in COLORS]
    pos = 0  # start on red
    total = 0
    order = []
    for _ in range(len(program)):
        best = None
        best_dist = 0
        for target, left in enumerate(counts):
            if left == 0:
                continue
            dist = step(pos, target)
            if dist > best_dist:
                best = target
                best_dist = dist
        counts[best] -= 1
        total += best_dist
        pos = best
        order.append(COLORS[best])
    return total, "".join(order)


def part1():
    with open("2-input.txt") as f:
        program = f.read()
    print(distance(program))


def part2():
    with open("2-input.txt") as f:
        program = f.read().strip()
    total, _ = rearrange(program)
    print(total)


if __name__ == "__main__":
    assert distance("obbvb") == 16
    assert distance("roygbv") == 11
    assert distance("vbgyor") == 30
    assert distance("vvvvvv") == 35
    assert rearrange("rybryb") == (32, "rrbbyy")
    assert rearrange("vrvbvg") == (33, "rvvvbg")
    assert rearrange("groovyyoyo")[0] == 55
    assert rearrange("roygbvroygbvroygbv")[0] == 103
    part1()
    part2()
