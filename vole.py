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
        for line_number, message in errors:
            print(f"Line {line_number}: {message}")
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
        for line in state["trace"]:
            print(line)

    print("FINAL STATE:")
    print(state["reason"])
    print(state["formatted_registers"])

    for i in range(256):
        if original[i] != memory.cells[i]:
            print(f"[{i:02X}] = {memory.cells[i]:02X}")


if __name__ == "__main__":
    main()
