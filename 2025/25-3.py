# coding=utf-8
# Day 3: Lobby
# Each line is a bank of batteries. Turn on exactly `count` of them, in order.
# Part 1 uses two batteries; part 2 uses twelve. Sum the maximum joltage of each bank.


def bank_joltage(bank, count=2):
    """Largest number formed by keeping `count` digits in their original order."""
    digits = bank.strip()
    remove = len(digits) - count
    stack = []
    for digit in digits:
        while remove and stack and stack[-1] < digit:
            stack.pop()
            remove -= 1
        stack.append(digit)
    if remove:
        del stack[-remove:]
    return int("".join(stack))


def total_joltage(text, count=2):
    return sum(bank_joltage(line, count) for line in text.splitlines() if line.strip())


EXAMPLE = """\
987654321111111
811111111111119
234234234234278
818181911112111
"""


def part1():
    with open("3-input.txt") as f:
        print(total_joltage(f.read()))


def part2():
    with open("3-input.txt") as f:
        print(total_joltage(f.read(), 12))


if __name__ == "__main__":
    assert bank_joltage("987654321111111") == 98
    assert bank_joltage("811111111111119") == 89
    assert bank_joltage("234234234234278") == 78
    assert bank_joltage("818181911112111") == 92
    assert total_joltage(EXAMPLE) == 357
    assert bank_joltage("987654321111111", 12) == 987654321111
    assert bank_joltage("811111111111119", 12) == 811111111119
    assert bank_joltage("234234234234278", 12) == 434234234278
    assert bank_joltage("818181911112111", 12) == 888911112111
    assert total_joltage(EXAMPLE, 12) == 3121910778619
    part1()
    part2()
