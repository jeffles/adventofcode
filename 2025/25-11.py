# coding=utf-8
# Day 11: Reactor
# Devices point at the devices their outputs feed. Data only flows forward.
# Part 1 counts every path from you to out.
# Part 2 counts paths from svr to out that visit both dac and fft.


def graph_of(text):
    graph = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        name, outputs = line.split(": ")
        graph[name] = outputs.split()
    return graph


def path_count(text, start="you", goal="out"):
    graph = graph_of(text)
    memo = {}

    def count(device):
        if device == goal:
            return 1
        if device not in memo:
            memo[device] = sum(count(output) for output in graph.get(device, []))
        return memo[device]

    return count(start)


def paths_through_both(text, start="svr", goal="out", left="dac", right="fft"):
    """Paths from start to goal that visit both devices, in either order."""
    graph = graph_of(text)

    def ways(src, dst):
        memo = {}

        def count(device):
            if device == dst:
                return 1
            if device not in memo:
                memo[device] = sum(count(output) for output in graph.get(device, []))
            return memo[device]

        return count(src)

    return ways(start, left) * ways(left, right) * ways(right, goal) + ways(start, right) * ways(
        right, left
    ) * ways(left, goal)


EXAMPLE = """\
aaa: you hhh
you: bbb ccc
bbb: ddd eee
ccc: ddd eee fff
ddd: ggg
eee: out
fff: out
ggg: out
hhh: ccc fff iii
iii: out
"""

BOTH_EXAMPLE = """\
svr: aaa bbb
aaa: fft
fft: ccc
bbb: tty
tty: ccc
ccc: ddd eee
ddd: hub
hub: fff
eee: dac
dac: fff
fff: ggg hhh
ggg: out
hhh: out
"""


def part1():
    with open("11-input.txt") as f:
        print(path_count(f.read()))


def part2():
    with open("11-input.txt") as f:
        print(paths_through_both(f.read()))


if __name__ == "__main__":
    assert path_count(EXAMPLE) == 5
    assert paths_through_both(BOTH_EXAMPLE) == 2
    part1()
    part2()
