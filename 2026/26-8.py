# coding=utf-8
# Day 8: Word Pass
# Each step N copies the N letters starting at the Nth letter, reversed, onto
# the end of the string. The password is a slice of that string once it is
# long enough. Positions are counted from 1. Part 2 adds 100000000000000 to
# the start, so each letter is found by jumping back to the chunk that wrote it.


EXAMPLE_SEED = "abcde"
EXAMPLE_START = 60
EXAMPLE_LENGTH = 8


def extend(seed, needed):
    text = seed
    step = 1
    while len(text) < needed:
        start = step - 1
        text += text[start : start + step][::-1]
        step += 1
    return text


def password(seed, start, length):
    text = extend(seed, start + length - 1)
    return text[start - 1 : start - 1 + length]


SHIFT = 100_000_000_000_000


def isqrt(number):
    root = int(number**0.5)
    while (root + 1) * (root + 1) <= number:
        root += 1
    while root * root > number:
        root -= 1
    return root


def letter(seed, position):
    """The character at a 1-based position, without building the whole string."""
    if position <= len(seed):
        return seed[position - 1]
    remaining = position - len(seed)
    step = max(1, (isqrt(8 * remaining) - 1) // 2)
    while step * (step + 1) // 2 < remaining:
        step += 1
    while step > 1 and (step - 1) * step // 2 >= remaining:
        step -= 1
    before = len(seed) + (step - 1) * step // 2
    offset = position - before - 1
    source = 2 * step - 1 - offset
    return letter(seed, source)


def password_at(seed, start, length):
    return "".join(letter(seed, start + index) for index in range(length))


def parse(text):
    seed = start = length = None
    for line in text.splitlines():
        if line.startswith("Seed:"):
            seed = line.split(":", 1)[1].strip()
        elif line.startswith("Password start:"):
            start = int(line.split(":", 1)[1])
        elif line.startswith("Password length:"):
            length = int(line.split(":", 1)[1])
    return seed, start, length


assert password(EXAMPLE_SEED, EXAMPLE_START, EXAMPLE_LENGTH) == "dceacbed"
assert extend(EXAMPLE_SEED, 71) == "".join(letter(EXAMPLE_SEED, index) for index in range(1, 72))
assert password_at(EXAMPLE_SEED, EXAMPLE_START + SHIFT, EXAMPLE_LENGTH) == "edebcaac"


if __name__ == "__main__":
    seed, start, length = parse(open("8-input.txt").read())
    print(password(seed, start, length))
    print(password_at(seed, start + SHIFT, length))
