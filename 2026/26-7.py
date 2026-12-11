# coding=utf-8
# Day 7: Lava Flows
# Each place is a fixed coordinate, an offset from another place, or the
# midpoint of two places. The shovel depends on only one consistent chain.
# The barrel is at X, which is fixed by the whole set of instructions.


import re
from collections import defaultdict, deque
from fractions import Fraction


EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


def instructions(text):
    rules = defaultdict(list)
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if match := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            rules[match.group(1)].append(("at", int(match.group(2)), int(match.group(3))))
        elif match := re.fullmatch(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)", line):
            rules[match.group(1)].append(("from", int(match.group(2)), int(match.group(3)), match.group(4)))
        elif match := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            rules[match.group(1)].append(("between", match.group(2), match.group(3)))
        else:
            raise ValueError(line)
    return rules


def locate(text, goal="SHOVEL"):
    rules = instructions(text)
    positions = {}

    def place(name):
        if name in positions:
            return positions[name]
        kind, *rest = rules[name][0]
        if kind == "at":
            found = (rest[0], rest[1])
        elif kind == "from":
            base = place(rest[2])
            found = (base[0] + rest[0], base[1] + rest[1])
        else:
            left, right = place(rest[0]), place(rest[1])
            found = ((left[0] + right[0]) // 2, (left[1] + right[1]) // 2)
        positions[name] = found
        return found

    return place(goal), positions, rules


def signed(number):
    return f"{number:+d}"


def steps(text, goal="SHOVEL"):
    """Instructions the goal depends on, in an order that can be followed."""
    _, positions, rules = locate(text, goal)
    ordered = []

    def visit(name, seen):
        if name in seen:
            return
        kind, *rest = rules[name][0]
        if kind == "from":
            visit(rest[2], seen)
        elif kind == "between":
            visit(rest[0], seen)
            visit(rest[1], seen)
        seen.add(name)
        ordered.append(name)

    visit(goal, set())
    lines = []
    for name in ordered:
        x, y = positions[name]
        kind, *rest = rules[name][0]
        if kind == "at":
            lines.append(f"{name} is at {x},{y}.")
        elif kind == "from":
            base = positions[rest[2]]
            lines.append(
                f"{name} is {signed(rest[0])},{signed(rest[1])} from {rest[2]} "
                f"(which is at {base[0]},{base[1]}). So, {name} must be at {x},{y}."
            )
        else:
            left, right = positions[rest[0]], positions[rest[1]]
            lines.append(
                f"{name} is exactly halfway between {rest[0]} (at {left[0]},{left[1]}) "
                f"and {rest[1]} (at {right[0]},{right[1]}). So, {name} must be at {x},{y}."
            )
    return lines


assert locate(EXAMPLE)[0] == (10185, 13797)


def buried(text, goal="X"):
    """Coordinate determined by every instruction, including ones off the shovel's path."""
    rules = instructions(text)
    neighbors = defaultdict(set)

    def link(left, right):
        if left != right:
            neighbors[left].add(right)
            neighbors[right].add(left)

    for name, options in rules.items():
        for rule in options:
            if rule[0] == "from":
                link(name, rule[3])
            elif rule[0] == "between":
                link(name, rule[1])
                link(name, rule[2])

    seen = set()
    queue = deque([goal])
    while queue:
        name = queue.popleft()
        if name in seen:
            continue
        seen.add(name)
        queue.extend(neighbors[name])

    index = {name: number for number, name in enumerate(sorted(seen))}
    axes = []
    for axis in (0, 1):
        rows = []
        for name, options in rules.items():
            for rule in options:
                involved = [name]
                if rule[0] == "from":
                    involved.append(rule[3])
                elif rule[0] == "between":
                    involved.extend(rule[1:])
                if not any(place in index for place in involved):
                    continue
                row = {}
                if rule[0] == "at":
                    row[index[name]] = Fraction(1)
                    row[-1] = Fraction(rule[1 + axis])
                elif rule[0] == "from":
                    row[index[name]] = Fraction(1)
                    row[index[rule[3]]] = Fraction(-1)
                    row[-1] = Fraction(rule[1 + axis])
                else:
                    row[index[name]] = Fraction(2)
                    for other in rule[1:]:
                        row[index[other]] = row.get(index[other], Fraction(0)) - 1
                    row[-1] = Fraction(0)
                rows.append(row)
        columns = defaultdict(set)
        for number, row in enumerate(rows):
            for column, value in row.items():
                if column != -1 and value:
                    columns[column].add(number)
        used = set()
        for column in range(len(index)):
            pivot = next((number for number in columns[column] if number not in used and rows[number].get(column)), None)
            if pivot is None:
                continue
            used.add(pivot)
            scale = rows[pivot][column]
            if scale != 1:
                for key in list(rows[pivot]):
                    rows[pivot][key] = Fraction(rows[pivot][key]) / Fraction(scale)
            for number in list(columns[column]):
                if number == pivot or not rows[number].get(column):
                    continue
                factor = rows[number][column]
                for key, value in list(rows[pivot].items()):
                    updated = Fraction(rows[number].get(key, 0)) - Fraction(factor) * Fraction(value)
                    if key != -1 and updated == 0:
                        rows[number].pop(key, None)
                        columns[key].discard(number)
                    else:
                        rows[number][key] = updated
                        if key != -1:
                            columns[key].add(number)
        goal_index = index[goal]
        values = {
            Fraction(row[-1]) / Fraction(row[goal_index])
            for row in rows
            if [column for column, value in row.items() if column != -1 and value] == [goal_index]
        }
        if len(values) != 1:
            raise ValueError(goal)
        axes.append(next(iter(values)))
    return tuple(int(value) for value in axes)


if __name__ == "__main__":
    puzzle = open("7-input.txt").read()
    shovel, _, _ = locate(puzzle)
    print(f"{shovel[0]},{shovel[1]}")
    barrel = buried(puzzle)
    print(f"{barrel[0]},{barrel[1]}")
