# coding=utf-8
# Day 17: Chronospatial Computer
# A 3-bit computer. Most instructions advance two steps. jnz jumps when A is
# not zero. Combo operands 4, 5, and 6 read registers A, B, and C.
# Part 2 finds the smallest A whose output is a copy of the program. Each loop
# prints one digit and drops the lowest three bits of A, so those bits are
# recovered from the last output back to the first.


def combo(operand, registers):
    if operand <= 3:
        return operand
    return registers[operand - 4]


def run(program, a=0, b=0, c=0):
    registers = [a, b, c]
    pointer = 0
    output = []
    while pointer < len(program):
        opcode, operand = program[pointer], program[pointer + 1]
        if opcode == 0:  # adv
            registers[0] //= 2 ** combo(operand, registers)
        elif opcode == 1:  # bxl
            registers[1] ^= operand
        elif opcode == 2:  # bst
            registers[1] = combo(operand, registers) % 8
        elif opcode == 3:  # jnz
            if registers[0] != 0:
                pointer = operand
                continue
        elif opcode == 4:  # bxc
            registers[1] ^= registers[2]
        elif opcode == 5:  # out
            output.append(combo(operand, registers) % 8)
        elif opcode == 6:  # bdv
            registers[1] = registers[0] // 2 ** combo(operand, registers)
        elif opcode == 7:  # cdv
            registers[2] = registers[0] // 2 ** combo(operand, registers)
        pointer += 2
    return output, registers


def parse(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    registers = [int(line.split(": ")[1]) for line in lines[:3]]
    program = [int(number) for number in lines[3].split(": ")[1].split(",")]
    return program, registers


def output_string(text):
    program, registers = parse(text)
    output, _ = run(program, *registers)
    return ",".join(str(value) for value in output)


def lowest_quine(program):
    """Smallest positive A that makes the program print itself."""
    candidates = [0]
    for digit in reversed(program):
        found = []
        for higher in candidates:
            for low in range(8):
                value = higher * 8 + low
                if value == 0:
                    continue
                output, _ = run(program, a=value)
                if output and output[0] == digit:
                    found.append(value)
        candidates = found
    return min(candidates)


EXAMPLE = """\
Register A: 729
Register B: 0
Register C: 0

Program: 0,1,5,4,3,0
"""


def part1():
    with open("17-input.txt") as f:
        print(output_string(f.read()))


def part2():
    with open("17-input.txt") as f:
        program, _ = parse(f.read())
        print(lowest_quine(program))


if __name__ == "__main__":
    assert run([2, 6], c=9)[1][1] == 1
    assert run([5, 0, 5, 1, 5, 4], a=10)[0] == [0, 1, 2]
    output, registers = run([0, 1, 5, 4, 3, 0], a=2024)
    assert output == [4, 2, 5, 6, 7, 7, 7, 7, 3, 1, 0]
    assert registers[0] == 0
    assert run([1, 7], b=29)[1][1] == 26
    assert run([4, 0], b=2024, c=43690)[1][1] == 44354
    assert output_string(EXAMPLE) == "4,6,3,5,6,3,5,2,1,0"
    quine = [0, 3, 5, 4, 3, 0]
    assert lowest_quine(quine) == 117440
    assert run(quine, a=117440)[0] == quine
    part1()
    part2()
