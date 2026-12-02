# coding=utf-8
# Day 2: Gift Shop
# Part 1: an invalid ID is a digit sequence repeated exactly twice (55, 123123).
# Part 2: an invalid ID is a digit sequence repeated at least twice
# (12341234, 123123123, 1212121212, 1111111). Each ID is counted once.


def ranges(text):
    for part in text.replace("\n", "").split(","):
        if not part:
            continue
        start, end = part.split("-")
        yield int(start), int(end)


def invalid_sum(text):
    """Sum IDs of the form half repeated twice that lie in any given range."""
    total = 0
    for start, end in ranges(text):
        digits = len(str(end))
        for half_len in range(1, digits // 2 + 1):
            factor = 10**half_len + 1
            half_lo = max(10 ** (half_len - 1), (start + factor - 1) // factor)
            half_hi = min(10**half_len - 1, end // factor)
            if half_lo > half_hi:
                continue
            count = half_hi - half_lo + 1
            total += factor * count * (half_lo + half_hi) // 2
    return total


EXAMPLE = (
    "11-22,95-115,998-1012,1188511880-1188511890,222220-222224,"
    "1698522-1698528,446443-446449,38593856-38593862,565653-565659,"
    "824824821-824824827,2121212118-2121212124"
)


def repeated_sum(text):
    """Sum IDs made of a digit sequence repeated two or more times."""
    total = 0
    for start, end in ranges(text):
        found = set()
        for length in range(2, len(str(end)) + 1):
            for period in range(1, length // 2 + 1):
                if length % period:
                    continue
                factor = (10**length - 1) // (10**period - 1)
                unit_lo = max(10 ** (period - 1), (start + factor - 1) // factor)
                unit_hi = min(10**period - 1, end // factor)
                for unit in range(unit_lo, unit_hi + 1):
                    found.add(unit * factor)
        total += sum(found)
    return total


def part1():
    with open("2-input.txt") as f:
        print(invalid_sum(f.read()))


def part2():
    with open("2-input.txt") as f:
        print(repeated_sum(f.read()))


if __name__ == "__main__":
    assert invalid_sum(EXAMPLE) == 1227775554
    assert repeated_sum(EXAMPLE) == 4174379265
    part1()
    part2()
