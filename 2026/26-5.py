# coding=utf-8
# Day 5: Rhythmic Factory
# A fancy microwave starts at 0. Each button appends a number, multiplies,
# divides (rounding down), rewrites digits, converts to octal digits, or
# backspaces. Part 1 sums every distinct value reachable in at most 3 presses.
# Part 2 allows any number of presses, but a press that would show more than
# four digits does nothing.

import re


EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"


def parse(text):
    buttons = []
    for token in re.findall(r"\[([^\]]+)\]", text):
        if token == "oct":
            buttons.append(("oct",))
        elif token == "bksp":
            buttons.append(("bksp",))
        elif token.startswith("*"):
            buttons.append(("mul", int(token[1:])))
        elif token.startswith("/"):
            buttons.append(("div", int(token[1:])))
        elif "->" in token:
            src, dst = token.split("->")
            buttons.append(("rep", src, dst))
        else:
            buttons.append(("app", token))
    return buttons


def press(value, button):
    kind = button[0]
    if kind == "app":
        if value == 0:
            return int(button[1])
        return int(str(value) + button[1])
    if kind == "mul":
        return value * button[1]
    if kind == "div":
        return value // button[1]
    if kind == "rep":
        return int(str(value).replace(button[1], button[2]))
    if kind == "oct":
        return int(format(value, "o"))
    if kind == "bksp":
        return value // 10
    raise ValueError(button)


def reachable(text, limit=3):
    buttons = parse(text)
    found = {0}
    frontier = [0]
    for _ in range(limit):
        nxt = []
        for value in frontier:
            for button in buttons:
                result = press(value, button)
                found.add(result)
                nxt.append(result)
        frontier = nxt
    return found


def reachable_any(text, max_value=9999):
    buttons = parse(text)
    found = {0}
    frontier = [0]
    while frontier:
        nxt = []
        for value in frontier:
            for button in buttons:
                result = press(value, button)
                if result > max_value or result in found:
                    continue
                found.add(result)
                nxt.append(result)
        frontier = nxt
    return found


def part1(text):
    return sum(reachable(text))


def part2(text):
    return sum(reachable_any(text))


assert part1(EXAMPLE) == 4268
assert part2(EXAMPLE) == 35332647

if __name__ == "__main__":
    puzzle = open("5-input.txt").read()
    print(part1(puzzle))
    print(part2(puzzle))
