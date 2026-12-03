# coding=utf-8
# Day 10: Factory
# Part 1: buttons toggle indicator lights. Pressing twice cancels, so the
# fewest presses is the smallest set of buttons that matches the diagram.
# Part 2: the same buttons instead add 1 to each listed joltage counter.
# A few press counts determine the rest, so search those and keep the minimum.


def machines(text):
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        diagram = line[line.index("[") + 1 : line.index("]")]
        buttons = []
        rest = line[line.index("]") + 1 : line.index("{")]
        while "(" in rest:
            start = rest.index("(") + 1
            end = rest.index(")")
            buttons.append(tuple(int(part) for part in rest[start:end].split(",")))
            rest = rest[end + 1 :]
        jolts_text = line[line.index("{") + 1 : line.index("}")]
        jolts = tuple(int(part) for part in jolts_text.split(","))
        yield diagram, buttons, jolts


def min_presses(diagram, buttons):
    target = 0
    for index, light in enumerate(diagram):
        if light == "#":
            target |= 1 << index
    best = None
    for mask in range(1 << len(buttons)):
        state = 0
        presses = 0
        for index, lights in enumerate(buttons):
            if mask & (1 << index):
                presses += 1
                for light in lights:
                    state ^= 1 << light
        if state == target and (best is None or presses < best):
            best = presses
    return best


def fewest_presses(text):
    return sum(min_presses(diagram, buttons) for diagram, buttons, _ in machines(text))


def min_joltage(buttons, targets):
    """Fewest presses so each counter ends at its target. Presses only increase."""
    from fractions import Fraction

    count = len(buttons)
    equations = len(targets)
    matrix = [[Fraction(0) for _ in range(count + 1)] for _ in range(equations)]
    for column, lights in enumerate(buttons):
        for light in lights:
            matrix[light][column] = Fraction(1)
    for row, target in enumerate(targets):
        matrix[row][count] = Fraction(target)

    pivot_row = {}
    solved = 0
    for column in range(count):
        pivot = next((row for row in range(solved, equations) if matrix[row][column]), None)
        if pivot is None:
            continue
        matrix[solved], matrix[pivot] = matrix[pivot], matrix[solved]
        scale = matrix[solved][column]
        for col in range(column, count + 1):
            matrix[solved][col] /= scale
        for row in range(equations):
            if row != solved and matrix[row][column]:
                factor = matrix[row][column]
                for col in range(column, count + 1):
                    matrix[row][col] -= factor * matrix[solved][col]
        pivot_row[column] = solved
        solved += 1

    free = [column for column in range(count) if column not in pivot_row]
    limit = [min(targets[light] for light in lights) for lights in buttons]
    presses = [0] * count
    best = None

    def consider(index, used):
        nonlocal best
        if best is not None and used >= best:
            return
        if index == len(free):
            total = used
            for column, row in pivot_row.items():
                value = matrix[row][count]
                for column_free in free:
                    value -= matrix[row][column_free] * presses[column_free]
                if value < 0 or value.denominator != 1:
                    return
                total += int(value)
                if best is not None and total >= best:
                    return
            best = total
            return
        column = free[index]
        for times in range(limit[column] + 1):
            presses[column] = times
            consider(index + 1, used + times)

    consider(0, 0)
    return best


def fewest_jolts(text):
    return sum(min_joltage(buttons, jolts) for _, buttons, jolts in machines(text))


EXAMPLE = """\
[.##.] (3) (1,3) (2) (2,3) (0,2) (0,1) {3,5,4,7}
[...#.] (0,2,3,4) (2,3) (0,4) (0,1,2) (1,2,3,4) {7,5,12,7,2}
[.###.#] (0,1,2,3,4) (0,3,4) (0,1,2,4,5) (1,2) {10,11,11,5,10,5}
"""


def part1():
    with open("10-input.txt") as f:
        print(fewest_presses(f.read()))


def part2():
    with open("10-input.txt") as f:
        print(fewest_jolts(f.read()))


if __name__ == "__main__":
    parsed = list(machines(EXAMPLE))
    assert [min_presses(diagram, buttons) for diagram, buttons, _ in parsed] == [2, 3, 2]
    assert fewest_presses(EXAMPLE) == 7
    assert [min_joltage(buttons, jolts) for _, buttons, jolts in parsed] == [10, 12, 11]
    assert fewest_jolts(EXAMPLE) == 33
    part1()
    part2()
