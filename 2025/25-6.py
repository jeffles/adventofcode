# coding=utf-8
# Day 6: Trash Compactor
# Problems sit side by side, separated by a column of spaces, with + or * at
# the bottom. Part 1 reads each row as a number. Part 2 reads cephalopod math:
# each column is a number, most significant digit on top.


def problem_slices(text):
    lines = text.splitlines()
    width = max(len(line) for line in lines)
    lines = [line.ljust(width) for line in lines]
    separators = [all(line[col] == " " for line in lines) for col in range(width)]
    start = None
    for col, is_separator in enumerate(separators + [True]):
        if not is_separator and start is None:
            start = col
        elif is_separator and start is not None:
            yield lines, start, col
            start = None


def apply(operation, numbers):
    if operation == "+":
        return sum(numbers)
    product = 1
    for number in numbers:
        product *= number
    return product


def grand_total(text):
    total = 0
    for lines, start, end in problem_slices(text):
        rows = [line[start:end].strip() for line in lines]
        total += apply(rows[-1], [int(row) for row in rows[:-1]])
    return total


def cephalopod_total(text):
    total = 0
    for lines, start, end in problem_slices(text):
        operation = None
        numbers = []
        for col in range(start, end):
            digits = [line[col] for line in lines[:-1] if line[col] != " "]
            if digits:
                numbers.append(int("".join(digits)))
            if lines[-1][col] != " ":
                operation = lines[-1][col]
        total += apply(operation, numbers)
    return total


EXAMPLE = """\
123 328  51 64 
 45 64  387 23 
  6 98  215 314
*   +   *   +  
"""


def part1():
    with open("6-input.txt") as f:
        print(grand_total(f.read()))


def part2():
    with open("6-input.txt") as f:
        print(cephalopod_total(f.read()))


if __name__ == "__main__":
    assert grand_total(EXAMPLE) == 4277556
    assert cephalopod_total(EXAMPLE) == 3263827
    part1()
    part2()
