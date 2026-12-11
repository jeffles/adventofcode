# coding=utf-8
# Day 24: Crossed Wires
# Each gate is AND, OR, or XOR and waits until both inputs are known.
# There are no loops. Part 1 reads the z wires as a binary number, with z00
# as the least significant bit. Part 2 repairs the adder: four pairs of gate
# outputs were swapped, and the answer is those eight wire names, sorted.


EXAMPLE = """\
x00: 1
x01: 1
x02: 1
y00: 0
y01: 1
y02: 0

x00 AND y00 -> z00
x01 XOR y01 -> z01
x02 OR y02 -> z02
"""

LARGER = """\
x00: 1
x01: 0
x02: 1
x03: 1
x04: 0
y00: 1
y01: 1
y02: 1
y03: 1
y04: 1

ntg XOR fgs -> mjb
y02 OR x01 -> tnw
kwq OR kpj -> z05
x00 OR x03 -> fst
tgd XOR rvg -> z01
vdt OR tnw -> bfw
bfw AND frj -> z10
ffh OR nrd -> bqk
y00 AND y03 -> djm
y03 OR y00 -> psh
bqk OR frj -> z08
tnw OR fst -> frj
gnj AND tgd -> z11
bfw XOR mjb -> z00
x03 OR x00 -> vdt
gnj AND wpb -> z02
x04 AND y00 -> kjc
djm OR pbm -> qhw
nrd AND vdt -> hwm
kjc AND fst -> rvg
y04 OR y02 -> fgs
y01 AND x02 -> pbm
ntg OR kjc -> kwq
psh XOR fgs -> tgd
qhw XOR tgd -> z09
pbm OR djm -> kpj
x03 XOR y03 -> ffh
x00 XOR y04 -> ntg
bfw OR bqk -> z06
nrd XOR fgs -> wpb
frj XOR qhw -> z04
bqk OR frj -> z07
y03 OR x01 -> nrd
hwm AND bqk -> z03
tgd XOR rvg -> z12
tnw OR pbm -> gnj
"""

OPS = {
    "AND": lambda left, right: left & right,
    "OR": lambda left, right: left | right,
    "XOR": lambda left, right: left ^ right,
}


def parse(text):
    values = {}
    gates = []
    for line in text.splitlines():
        if ":" in line:
            wire, bit = line.split(": ")
            values[wire] = int(bit)
        elif "->" in line:
            left, op, right, _, output = line.split()
            gates.append((left, op, right, output))
    return values, gates


def simulate(text):
    values, gates = parse(text)
    pending = list(gates)
    while pending:
        still = []
        for left, op, right, output in pending:
            if left in values and right in values:
                values[output] = OPS[op](values[left], values[right])
            else:
                still.append((left, op, right, output))
        pending = still
    return values


def output(text):
    values = simulate(text)
    bits = [values[wire] for wire in sorted(wire for wire in values if wire.startswith("z"))]
    return sum(bit << index for index, bit in enumerate(bits))


def misplaced(gates):
    """Wires whose gate does not match a ripple-carry adder."""
    final = max(output for *_, output in gates if output.startswith("z"))
    bad = set()
    for left, op, right, output in gates:
        if output.startswith("z") and op != "XOR" and output != final:
            bad.add(output)
        if op == "XOR" and output[0] not in "xyz" and left[0] not in "xyz" and right[0] not in "xyz":
            bad.add(output)
        if op == "AND" and "x00" not in (left, right):
            for nxt_left, nxt_op, nxt_right, _ in gates:
                if output in (nxt_left, nxt_right) and nxt_op != "OR":
                    bad.add(output)
        if op == "XOR":
            for nxt_left, nxt_op, nxt_right, _ in gates:
                if output in (nxt_left, nxt_right) and nxt_op == "OR":
                    bad.add(output)
    return bad


def pairings(wires):
    wires = list(wires)
    if not wires:
        yield []
        return
    first, *rest = wires
    for index, partner in enumerate(rest):
        others = rest[:index] + rest[index + 1 :]
        for tail in pairings(others):
            yield [(first, partner), *tail]


def evaluate(gates, x, y, bits=45):
    values = {f"x{i:02d}": (x >> i) & 1 for i in range(bits)}
    values.update({f"y{i:02d}": (y >> i) & 1 for i in range(bits)})
    pending = list(gates)
    while pending:
        still = []
        progressed = False
        for left, op, right, output in pending:
            if left in values and right in values:
                values[output] = OPS[op](values[left], values[right])
                progressed = True
            else:
                still.append((left, op, right, output))
        if not progressed:
            return None
        pending = still
    z_wires = sorted(wire for wire in values if wire.startswith("z"))
    return sum(values[wire] << index for index, wire in enumerate(z_wires))


def swapped(text):
    _, gates = parse(text)
    suspects = sorted(misplaced(gates))
    checks = [(1 << bit, 0) for bit in range(45)]
    checks += [(0, 1 << bit) for bit in range(45)]
    checks += [(1 << bit, 1 << bit) for bit in range(45)]
    checks.append(((1 << 45) - 1, (1 << 45) - 1))
    for pairs in pairings(suspects):
        rename = {left: right for left, right in pairs}
        rename.update({right: left for left, right in pairs})
        repaired = [(left, op, right, rename.get(output, output)) for left, op, right, output in gates]
        if all(evaluate(repaired, x, y) == x + y for x, y in checks):
            return ",".join(sorted(wire for pair in pairs for wire in pair))
    raise ValueError("no swap restores addition")


assert output(EXAMPLE) == 4
assert output(LARGER) == 2024


if __name__ == "__main__":
    puzzle = open("24-input.txt").read()
    print(output(puzzle))
    print(swapped(puzzle))
