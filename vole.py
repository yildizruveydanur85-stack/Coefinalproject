

# vole.py - Command line and output (Role A)

import argparse
from memory import Memory
from cpu import CPU


def parse_start(text):
    if not Memory.is_hex(text):
        return None

    if len(text) != 2:
        return None

    return int(text, 16)


def format_trace(trace):
    print("  STEP PC IR   INSTRUCTION          EFFECT")

    for line in trace:
        parts = line.split(" ", 3)

        step = int(parts[0].rstrip(":"))
        pc = parts[1].split("=")[1]
        ir = parts[2].split("=")[1]

        instruction_effect = parts[3].split(" | ", 1)
        instruction = instruction_effect[0]
        effect = instruction_effect[1] if len(instruction_effect) > 1 else ""

        if instruction == "OUTPUT R2 (mode 1)":
            instruction = "OUT R2 as signed"

        if " -> " in effect:
            left, right = effect.split(" -> ", 1)
            left = left.split(":")[0]
            effect = left + "=" + right
        elif effect.startswith("OUT: "):
            effect = effect.replace("OUT: ", "output: ", 1)
        elif effect == "HALT":
            effect = "HALT"

        print(f"{step:6} {pc} {ir} {instruction:<21} {effect}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("program")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--start")

    args = parser.parse_args()

    start = 0

    if args.start is not None:
        start = parse_start(args.start)

        if start is None:
            print("Invalid start address:", args.start)
            return

    memory = Memory()
    errors = memory.load_program(args.program)

    if errors:
        print("LOAD ERRORS:")

        for line_number, message in errors:
            print(f"  Line {line_number}: {message}")

        print(f"{len(errors)} error(s) found. Program not run.")
        return

    original = list(memory.cells)

    cpu = CPU(memory, start)
    cpu.run()

    state = cpu.get_final_state()

    print("OUTPUT:")

    for line in state["outputs"]:
        print(line)

    if args.trace:
        print("TRACE:")
        format_trace(state["trace"])

    print("FINAL STATE:")
    print(f"  {state['reason']} after {state['steps']} steps")

    registers = state["registers"]

    for start_index in (0, 8):
        row = " ".join(
            f"R{i:X}={registers[i]:02X}"
            for i in range(start_index, start_index + 8)
        )
        print("  " + row)

    changed = []

    for i in range(256):
        if original[i] != memory.cells[i]:
            changed.append(f"[{i:02X}]={memory.cells[i]:02X}")

    if changed:
        print("  Changed memory: " + " ".join(changed))
    else:
        print("  Changed memory: none")


if __name__ == "__main__":
    main()
