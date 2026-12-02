# coding=utf-8
# Day 8: Playground
# Junction boxes are points in 3D. Connect the shortest pairs by straight-line
# distance. Part 1 multiplies the three largest circuit sizes after 1000
# connections. Part 2 keeps joining separate circuits until one remains, then
# multiplies the X coordinates of that final pair.


def points_of(text):
    points = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            points.append(tuple(int(part) for part in line.split(",")))
    return points


def pairs_by_distance(points):
    pairs = []
    for i, (x1, y1, z1) in enumerate(points):
        for j in range(i + 1, len(points)):
            x2, y2, z2 = points[j]
            dx, dy, dz = x1 - x2, y1 - y2, z1 - z2
            pairs.append((dx * dx + dy * dy + dz * dz, i, j))
    pairs.sort()
    return pairs


class Circuits:
    def __init__(self, count):
        self.parent = list(range(count))
        self.size = [1] * count

    def find(self, box):
        while self.parent[box] != box:
            self.parent[box] = self.parent[self.parent[box]]
            box = self.parent[box]
        return box

    def connect(self, left, right):
        left, right = self.find(left), self.find(right)
        if left == right:
            return False
        if self.size[left] < self.size[right]:
            left, right = right, left
        self.parent[right] = left
        self.size[left] += self.size[right]
        return True

    def largest(self, count):
        sizes = sorted(
            (self.size[box] for box in range(len(self.parent)) if self.find(box) == box),
            reverse=True,
        )
        product = 1
        for size in sizes[:count]:
            product *= size
        return product


def circuit_product(text, connections):
    points = points_of(text)
    circuits = Circuits(len(points))
    for _, left, right in pairs_by_distance(points)[:connections]:
        circuits.connect(left, right)
    return circuits.largest(3)


def final_x_product(text):
    """Product of the X coordinates that join the last two circuits."""
    points = points_of(text)
    circuits = Circuits(len(points))
    separate = len(points)
    for _, left, right in pairs_by_distance(points):
        if not circuits.connect(left, right):
            continue
        separate -= 1
        if separate == 1:
            return points[left][0] * points[right][0]


EXAMPLE = """\
162,817,812
57,618,57
906,360,560
592,479,940
352,342,300
466,668,158
542,29,236
431,825,988
739,650,466
52,470,668
216,146,977
819,987,18
117,168,530
805,96,715
346,949,466
970,615,88
941,993,340
862,61,35
984,92,344
425,690,689
"""


def part1():
    with open("8-input.txt") as f:
        print(circuit_product(f.read(), 1000))


def part2():
    with open("8-input.txt") as f:
        print(final_x_product(f.read()))


if __name__ == "__main__":
    assert circuit_product(EXAMPLE, 10) == 40
    assert final_x_product(EXAMPLE) == 25272
    part1()
    part2()
