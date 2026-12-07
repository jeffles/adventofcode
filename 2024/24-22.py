# coding=utf-8
# Day 22: Monkey Market
# Each buyer turns a secret into the next by mixing and pruning three times:
# XOR with the secret times 64, then with the secret divided by 32, then with
# the secret times 2048. Prune means modulo 16777216. Part 1 sums the 2000th
# new secret of every buyer. Part 2 sells at the first run of four price
# changes, using the ones digit as the price, and picks the sequence that
# earns the most bananas across every buyer.


MODULO = 16777216

EXAMPLE = """\
1
10
100
2024
"""

FIRST = """\
15887950
16495136
527345
704524
1553684
12683156
11100544
12249484
7753432
5908254
"""


def evolve(secret):
    secret = (secret ^ (secret * 64)) % MODULO
    secret = (secret ^ (secret // 32)) % MODULO
    secret = (secret ^ (secret * 2048)) % MODULO
    return secret


def nth(secret, steps):
    for _ in range(steps):
        secret = evolve(secret)
    return secret


def total(text, steps=2000):
    return sum(nth(int(line), steps) for line in text.split())


def sequence(secret, steps):
    values = []
    for _ in range(steps):
        secret = evolve(secret)
        values.append(secret)
    return values


def bananas(text, steps=2000):
    earned = {}
    for line in text.split():
        secret = int(line)
        price = secret % 10
        seen = set()
        window = ()
        for _ in range(steps):
            secret = evolve(secret)
            nxt = secret % 10
            window = (window + (nxt - price,))[-4:]
            price = nxt
            if len(window) < 4 or window in seen:
                continue
            seen.add(window)
            earned[window] = earned.get(window, 0) + price
    return max(earned.values())


BUYERS = """\
1
2
3
2024
"""


assert sequence(123, 10) == [int(line) for line in FIRST.split()]
assert [nth(int(line), 2000) for line in EXAMPLE.split()] == [8685429, 4700978, 15273692, 8667524]
assert total(EXAMPLE) == 37327623
assert bananas(BUYERS) == 23


if __name__ == "__main__":
    puzzle = open("22-input.txt").read()
    print(total(puzzle))
    print(bananas(puzzle))
