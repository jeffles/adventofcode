# coding=utf-8
# Day 25: Code Chronicle
# Locks hang down from a filled top row and keys rise from a filled bottom
# row. A column's height is its filled cells minus that end row. A key fits
# a lock when no column's heights add to more than the five spaces between.


EXAMPLE = """\
#####
.####
.####
.####
.#.#.
.#...
.....

#####
##.##
.#.##
...##
...#.
...#.
.....

.....
#....
#....
#...#
#.#.#
#.###
#####

.....
.....
#.#..
###..
###.#
###.#
#####

.....
.....
.....
#....
#.#..
#.#.#
#####
"""

SPACE = 5


def heights(schematic):
    rows = schematic.splitlines()
    return tuple(sum(row[column] == "#" for row in rows) - 1 for column in range(len(rows[0])))


def fits(text):
    locks = []
    keys = []
    for schematic in text.split("\n\n"):
        if not schematic.strip():
            continue
        pins = heights(schematic)
        if schematic.startswith("#"):
            locks.append(pins)
        else:
            keys.append(pins)
    return sum(
        all(lock[column] + key[column] <= SPACE for column in range(len(lock)))
        for lock in locks
        for key in keys
    )


assert heights("#####\n.####\n.####\n.####\n.#.#.\n.#...\n.....") == (0, 5, 3, 4, 3)
assert heights(".....\n#....\n#....\n#...#\n#.#.#\n#.###\n#####") == (5, 0, 2, 1, 3)
assert fits(EXAMPLE) == 3


if __name__ == "__main__":
    print(fits(open("25-input.txt").read()))
