# coding=utf-8
# Day 9: Peaceful Parlor
# Each trace connects in exactly two directions and must meet the neighbor
# it points at. A damaged tile is deduced when only one shape still fits.
# Print time is the shape's base time times 1 + row + 1000 * column.
# Part 2 fills every remaining tile so the traces are one closed loop.


EXAMPLE = """\
...#..
......
F...F.
L..7..
......
...#..
"""

TINY = """\
F-7
|#|
L-J
"""

LARGER = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""

EXAMPLE_REPAIRED = """\
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
"""

LARGER_REPAIRED = """\
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
"""

DIRECTIONS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}
SHAPES = {
    "|": frozenset("UD"),
    "-": frozenset("LR"),
    "F": frozenset("DR"),
    "7": frozenset("DL"),
    "L": frozenset("UR"),
    "J": frozenset("UL"),
}
COSTS = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def deduce(text):
    board = [list(line) for line in text.splitlines() if line]
    height, width = len(board), len(board[0])
    possible = [[None] * width for _ in range(height)]
    for row in range(height):
        for col in range(width):
            tile = board[row][col]
            if tile == "#":
                continue
            choices = {tile} if tile != "." else set(SHAPES)
            possible[row][col] = {
                shape
                for shape in choices
                if all(open_at(height, width, board, row, col, direction) for direction in SHAPES[shape])
            }

    changed = True
    while changed:
        changed = False
        for row in range(height):
            for col in range(width):
                shapes = possible[row][col]
                if not shapes:
                    continue
                for direction, (drow, dcol) in DIRECTIONS.items():
                    if not open_at(height, width, board, row, col, direction):
                        continue
                    neighbor = possible[row + drow][col + dcol]
                    back = OPPOSITE[direction]
                    if all(direction in SHAPES[shape] for shape in shapes):
                        kept = {shape for shape in neighbor if back in SHAPES[shape]}
                    elif not any(direction in SHAPES[shape] for shape in shapes):
                        kept = {shape for shape in neighbor if back not in SHAPES[shape]}
                    else:
                        continue
                    if kept != neighbor:
                        possible[row + drow][col + dcol] = kept
                        changed = True
    return possible


def open_at(height, width, board, row, col, direction):
    drow, dcol = DIRECTIONS[direction]
    nrow, ncol = row + drow, col + dcol
    return 0 <= nrow < height and 0 <= ncol < width and board[nrow][ncol] != "#"


def print_time(text):
    possible = deduce(text)
    total = 0
    for row, line in enumerate(possible):
        for col, shapes in enumerate(line):
            if shapes and len(shapes) == 1:
                shape = next(iter(shapes))
                total += COSTS[shape] * (1 + row + 1000 * col)
    return total


def repaired_board(text):
    """Fill every trace so the board is one closed loop."""
    possible = deduce(text)
    height, width = len(possible), len(possible[0])
    fixed, paths, path_count = fixed_paths(possible)
    if path_count == 0:
        return render(possible, {})

    regions = ambiguous_regions(possible)
    repairs = [region_repairs(possible, cells, fixed, paths, path_count) for cells in regions]
    assignment = choose_repairs(repairs, path_count)
    return render(possible, assignment)


def fixed_paths(possible):
    """Group already-deduced traces into paths. Each path is one link in the loop."""
    height, width = len(possible), len(possible[0])
    fixed = {}
    neighbors = {}
    for row in range(height):
        for col in range(width):
            shapes = possible[row][col]
            if not shapes or len(shapes) != 1:
                continue
            shape = next(iter(shapes))
            fixed[(row, col)] = shape
            neighbors[(row, col)] = []
            for direction in SHAPES[shape]:
                drow, dcol = DIRECTIONS[direction]
                other = (row + drow, col + dcol)
                other_shapes = possible[other[0]][other[1]] if on_board(possible, other) else None
                if other_shapes and len(other_shapes) == 1:
                    neighbors[(row, col)].append(other)

    paths = {}
    seen = set()
    path_count = 0
    pure_cycles = 0
    for start in neighbors:
        if start in seen:
            continue
        stack = [start]
        seen.add(start)
        cells = []
        while stack:
            cell = stack.pop()
            cells.append(cell)
            for other in neighbors[cell]:
                if other not in seen:
                    seen.add(other)
                    stack.append(other)
        if all(len(neighbors[cell]) == 2 for cell in cells):
            pure_cycles += 1
            continue
        for cell in cells:
            paths[cell] = path_count
        path_count += 1
    if pure_cycles > 1 or (pure_cycles and path_count):
        raise ValueError("fixed traces already contain an extra loop")
    return fixed, paths, path_count


def ambiguous_regions(possible):
    height, width = len(possible), len(possible[0])
    seen = set()
    regions = []
    for row in range(height):
        for col in range(width):
            if not is_ambiguous(possible, (row, col)) or (row, col) in seen:
                continue
            stack = [(row, col)]
            seen.add((row, col))
            cells = []
            while stack:
                cell = stack.pop()
                cells.append(cell)
                for drow, dcol in DIRECTIONS.values():
                    other = (cell[0] + drow, cell[1] + dcol)
                    if is_ambiguous(possible, other) and other not in seen:
                        seen.add(other)
                        stack.append(other)
            regions.append(cells)
    return regions


def region_repairs(possible, cells, fixed, paths, path_count):
    """Ways to fill one damaged region: edges between fixed paths, and the shapes used."""
    cellset = set(cells)
    options = {cell: set(possible[cell[0]][cell[1]]) for cell in cells}
    ports = {}
    required = {cell: set() for cell in cells}
    blocked = {cell: set() for cell in cells}
    for row, col in cells:
        for direction, (drow, dcol) in DIRECTIONS.items():
            other = (row + drow, col + dcol)
            if other in cellset:
                continue
            if other not in fixed:
                blocked[(row, col)].add(direction)
                continue
            if OPPOSITE[direction] in SHAPES[fixed[other]]:
                required[(row, col)].add(direction)
                ports[((row, col), direction)] = paths[other]
            else:
                blocked[(row, col)].add(direction)
    for cell, directions in required.items():
        options[cell] = {
            shape
            for shape in options[cell]
            if directions <= SHAPES[shape] and SHAPES[shape].isdisjoint(blocked[cell])
        }

    found = {}

    def propagate(local):
        changed = True
        while changed:
            changed = False
            for cell, shapes in list(local.items()):
                if len(shapes) != 1:
                    continue
                shape = next(iter(shapes))
                row, col = cell
                for direction, (drow, dcol) in DIRECTIONS.items():
                    other = (row + drow, col + dcol)
                    if other not in local:
                        continue
                    back = OPPOSITE[direction]
                    want = direction in SHAPES[shape]
                    kept = {item for item in local[other] if (back in SHAPES[item]) == want}
                    if kept != local[other]:
                        if not kept:
                            return False
                        local[other] = kept
                        changed = True
        return True

    def record(local):
        assignment = {cell: next(iter(shapes)) for cell, shapes in local.items()}
        inside = {}
        for cell, shape in assignment.items():
            links = []
            for direction in SHAPES[shape]:
                drow, dcol = DIRECTIONS[direction]
                other = (cell[0] + drow, cell[1] + dcol)
                if other in cellset:
                    links.append(other)
                elif (cell, direction) not in ports:
                    return
            inside[cell] = links
        used = set()
        covered = set()
        edges = []
        for (cell, direction), path in ports.items():
            if (cell, direction) in used:
                continue
            previous = None
            current = cell
            used.add((cell, direction))
            chain = [current]
            while True:
                nxt = [item for item in inside[current] if item != previous]
                if len(nxt) != 1:
                    break
                previous, current = current, nxt[0]
                chain.append(current)
                if len(chain) > len(cells):
                    return
            exits = [item for item in SHAPES[assignment[current]] if (current, item) in ports]
            if len(exits) != 1:
                return
            used.add((current, exits[0]))
            other_path = ports[(current, exits[0])]
            edges.append((path, other_path))
            covered.update(chain)
        if covered != cellset or len(used) != len(ports):
            return
        if closes_early(edges, path_count):
            return
        signature = tuple(sorted((a, b) if a <= b else (b, a) for a, b in edges))
        cost = sum(COSTS[shape] * factor(cell) for cell, shape in assignment.items())
        found.setdefault(signature, {})[cost] = assignment

    def search(local):
        choice = None
        fewest = 99
        for cell, shapes in local.items():
            if 1 < len(shapes) < fewest:
                fewest = len(shapes)
                choice = cell
        if choice is None:
            record(local)
            return
        for shape in list(local[choice]):
            nxt = {cell: set(shapes) for cell, shapes in local.items()}
            nxt[choice] = {shape}
            if propagate(nxt):
                search(nxt)

    base = {cell: set(shapes) for cell, shapes in options.items()}
    if propagate(base):
        search(base)
    return [(edges, packs) for edges, packs in found.items()]


def closes_early(edges, path_count):
    """A region's own links may close a loop only when that loop is the whole board."""
    parent = {}
    size = {}

    def find(path):
        parent.setdefault(path, path)
        size.setdefault(path, 1)
        while parent[path] != path:
            parent[path] = parent[parent[path]]
            path = parent[path]
        return path

    closed = False
    for left, right in edges:
        a, b = find(left), find(right)
        if a == b:
            if closed or size[a] != path_count:
                return True
            closed = True
        else:
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a
            size[a] += size[b]
    return False


def choose_repairs(repairs, path_count):
    """Pick the one filling of every region that links the fixed paths into a single loop."""
    forced = []
    choices = []
    for options in repairs:
        if len(options) == 1:
            forced.append(options[0])
        else:
            choices.append(options)

    class Links:
        def __init__(self):
            self.parent = list(range(path_count))
            self.size = [1] * path_count
            self.closed = False

        def find(self, path):
            parent = self.parent
            while parent[path] != path:
                parent[path] = parent[parent[path]]
                path = parent[path]
            return path

        def snapshot(self):
            return self.parent[:], self.size[:], self.closed

        def restore(self, snapshot):
            self.parent, self.size, self.closed = snapshot

        def add(self, edges):
            for left, right in edges:
                a, b = self.find(left), self.find(right)
                if a == b:
                    if self.size[a] != path_count or self.closed:
                        return False
                    self.closed = True
                else:
                    if self.size[a] < self.size[b]:
                        a, b = b, a
                    self.parent[b] = a
                    self.size[a] += self.size[b]
            return True

    links = Links()
    assignment = {}
    for edges, packs in forced:
        if len(packs) != 1 or not links.add(edges):
            raise ValueError("no single-loop repair")
        assignment.update(next(iter(packs.values())))

    solutions = []

    def search(remaining):
        if len(solutions) > 1:
            return
        if not remaining:
            if links.closed:
                solutions.append(dict(assignment))
            return
        chosen = None
        legal = None
        fewest = None
        for index in remaining:
            fitting = []
            for option in choices[index]:
                snapshot = links.snapshot()
                ok = links.add(option[0])
                links.restore(snapshot)
                if ok:
                    fitting.append(option)
            if not fitting:
                return
            if fewest is None or len(fitting) < fewest:
                fewest = len(fitting)
                chosen = index
                legal = fitting
                if fewest == 1:
                    break
        rest = remaining - {chosen}
        for edges, packs in legal:
            for shapes in packs.values():
                snapshot = links.snapshot()
                if links.add(edges):
                    saved = {cell: assignment.get(cell) for cell in shapes}
                    assignment.update(shapes)
                    search(rest)
                    for cell, previous in saved.items():
                        if previous is None:
                            del assignment[cell]
                        else:
                            assignment[cell] = previous
                links.restore(snapshot)

    search(set(range(len(choices))))
    if len(solutions) != 1:
        raise ValueError(f"expected one repair, found {len(solutions)}")
    return solutions[0]


def render(possible, assignment):
    board = []
    for row, line in enumerate(possible):
        rendered = []
        for col, shapes in enumerate(line):
            if shapes is None:
                rendered.append("#")
            elif (row, col) in assignment:
                rendered.append(assignment[(row, col)])
            elif len(shapes) == 1:
                rendered.append(next(iter(shapes)))
            else:
                raise ValueError(f"unresolved trace at {row},{col}")
        board.append("".join(rendered))
    if not single_loop(board):
        raise ValueError("repair is not a single loop")
    return board


def single_loop(board):
    height, width = len(board), len(board[0])
    traces = [
        (row, col)
        for row in range(height)
        for col in range(width)
        if board[row][col] != "#"
    ]
    if not traces:
        return False
    for row, col in traces:
        for direction in SHAPES[board[row][col]]:
            drow, dcol = DIRECTIONS[direction]
            other = (row + drow, col + dcol)
            if not on_board_size(height, width, other):
                return False
            if OPPOSITE[direction] not in SHAPES[board[other[0]][other[1]]]:
                return False
    start = traces[0]
    row, col = start
    direction = next(iter(SHAPES[board[row][col]]))
    drow, dcol = DIRECTIONS[direction]
    previous = start
    current = (row + drow, col + dcol)
    seen = {start}
    while current != start:
        if current in seen:
            return False
        seen.add(current)
        row, col = current
        nxt = []
        for step in SHAPES[board[row][col]]:
            drow, dcol = DIRECTIONS[step]
            other = (row + drow, col + dcol)
            if other != previous:
                nxt.append(other)
        if len(nxt) != 1:
            return False
        previous, current = current, nxt[0]
    return len(seen) == len(traces)


def repair_time(text):
    total = 0
    for row, line in enumerate(repaired_board(text)):
        for col, shape in enumerate(line):
            if shape != "#":
                total += COSTS[shape] * factor((row, col))
    return total


def factor(cell):
    row, col = cell
    return 1 + row + 1000 * col


def is_ambiguous(possible, cell):
    row, col = cell
    if not on_board(possible, cell):
        return False
    shapes = possible[row][col]
    return shapes is not None and len(shapes) > 1


def on_board(possible, cell):
    row, col = cell
    return 0 <= row < len(possible) and 0 <= col < len(possible[0])


def on_board_size(height, width, cell):
    row, col = cell
    return 0 <= row < height and 0 <= col < width


assert print_time(TINY) == 50104
assert print_time(EXAMPLE) == 290521
assert print_time(LARGER) == 1853455
assert "\n".join(repaired_board(EXAMPLE)) == EXAMPLE_REPAIRED.strip()
assert "\n".join(repaired_board(LARGER)) == LARGER_REPAIRED.strip()
assert repair_time(EXAMPLE) == 662985
assert repair_time(LARGER) == 2663193
assert repair_time(TINY) == 50104


if __name__ == "__main__":
    puzzle = open("9-input.txt").read()
    print(print_time(puzzle))
    print(repair_time(puzzle))
