# coding=utf-8
# Day 23: LAN Party
# Computers form an undirected network. A set of three is a triangle when
# every pair is connected. Part 1 counts triangles that include a computer
# whose name starts with t. Part 2 finds the largest set of computers that
# are all connected, then joins their names in alphabetical order.


from collections import defaultdict


EXAMPLE = """\
kh-tc
qp-kh
de-cg
ka-co
yn-aq
qp-ub
cg-tb
vc-aq
tb-ka
wh-tc
yn-cg
kh-ub
ta-co
de-co
tc-td
tb-wq
wh-td
ta-ka
td-qp
aq-cg
wq-ub
ub-vc
de-ta
wq-aq
wq-vc
wh-yn
ka-de
kh-ta
co-tc
wh-qp
tb-vc
td-yn
"""


def network(text):
    graph = defaultdict(set)
    for line in text.splitlines():
        if not line.strip():
            continue
        left, right = line.split("-")
        graph[left].add(right)
        graph[right].add(left)
    return graph


def triangles(text):
    graph = network(text)
    found = set()
    for left, neighbors in graph.items():
        for right in neighbors:
            if right <= left:
                continue
            for third in neighbors & graph[right]:
                if third <= right:
                    continue
                found.add((left, right, third))
    return found


def with_historian(text):
    return sum(any(name.startswith("t") for name in trio) for trio in triangles(text))


def password(text):
    graph = network(text)
    best = set()

    def search(chosen, candidates, excluded):
        nonlocal best
        if len(chosen) + len(candidates) <= len(best):
            return
        if not candidates and not excluded:
            best = set(chosen)
            return
        pivot = max(candidates | excluded, key=lambda name: len(graph[name] & candidates))
        for name in list(candidates - graph[pivot]):
            search(chosen | {name}, candidates & graph[name], excluded & graph[name])
            candidates.remove(name)
            excluded.add(name)

    search(set(), set(graph), set())
    return ",".join(sorted(best))


assert with_historian(EXAMPLE) == 7
assert len(triangles(EXAMPLE)) == 12
assert password(EXAMPLE) == "co,de,ka,ta"


if __name__ == "__main__":
    puzzle = open("23-input.txt").read()
    print(with_historian(puzzle))
    print(password(puzzle))
