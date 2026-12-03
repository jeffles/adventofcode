# coding=utf-8
# Day 3: Foggy Forest
# Part 1 counts trees at the corners of an axis-aligned square.
# Part 2 also counts squares turned at any angle. One side of the square
# runs from one tree to another; turning that side 90 degrees must land on trees.


def squares(text):
    rows = text.splitlines()
    trees = []
    for row in rows:
        trees.append({col for col, cell in enumerate(row) if cell == "#"})
    count = 0
    for row, cols in enumerate(trees):
        ordered = sorted(cols)
        for index, left in enumerate(ordered):
            for right in ordered[index + 1 :]:
                side = right - left
                below = row + side
                if below < len(trees) and left in trees[below] and right in trees[below]:
                    count += 1
    return count


def tree_set(text):
    trees = set()
    for row, line in enumerate(text.splitlines()):
        for col, cell in enumerate(line):
            if cell == "#":
                trees.add((row, col))
    return trees


def rotated_squares(text):
    """Count each square once: its downward side, turned 90 degrees to the right."""
    trees = tree_set(text)
    count = 0
    for row, col in trees:
        for row2, col2 in trees:
            down, right = row2 - row, col2 - col
            if down > 0 and right >= 0:
                if (row - right, col + down) in trees and (row2 - right, col2 + down) in trees:
                    count += 1
    return count


EXAMPLES = {
    "#...#\n.....\n.....\n.....\n#...#": 1,
    ".#..#\n.....\n.....\n.#..#": 1,
    ".....\n.....\n.....\n.##..\n.##..": 1,
    "#.###\n.##.#\n##.##\n.#.#.\n.##.#": 1,
    "#..#\n.##.\n.##.\n#..#": 2,
    "#...#\n.....\n..#.#\n.....\n#.#.#": 2,
    "#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#": 2,
    ".##..\n.##.#\n.....\n#.##.\n..##.": 2,
    "#.#.#\n.....\n#.#.#\n.....\n#.#.#": 5,
    "#####\n#####\n#####\n#####\n#####": 30,
}

ROTATED = {
    "#...#\n.....\n.....\n.....\n#...#": 1,
    ".#...\n....#\n.....\n#....\n...#.": 1,
    "..#..\n.....\n#...#\n.....\n..#..": 1,
    "....#..\n.......\n#......\n.......\n......#\n.......\n..#....": 1,
    "#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#": 6,
    "..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..": 6,
    "#.###\n.##.#\n##.##\n.#.#.\n.##.#": 5,
    "#######\n#######\n#######\n#######\n#######\n#######\n#######": 196,
}


def part1():
    with open("3-input.txt") as f:
        print(squares(f.read()))


def part2():
    with open("3-input.txt") as f:
        print(rotated_squares(f.read()))


if __name__ == "__main__":
    for diagram, expected in EXAMPLES.items():
        assert squares(diagram) == expected, (expected, squares(diagram))
    for diagram, expected in ROTATED.items():
        assert rotated_squares(diagram) == expected, (expected, rotated_squares(diagram))
    part1()
    part2()
