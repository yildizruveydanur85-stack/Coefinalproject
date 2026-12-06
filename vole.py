# vole.py - Command line and output (Role A)

import argparse
from memory import Memory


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

    print(args.program, args.trace, args.start)

    start = 0
    if args.start is not None:
        start = parse_start(args.start)
        if start is None:
            print("Invalid start address:",args.start)
            return
    print("start =", start)
    
    memory = Memory()
    errors = memory.load_program(args.program)

    if errors:
        for line_number, message in errors:
            print(f"Line {line_number}: {message}")
        return

    print("Program loaded.")
    # TODO: Memory() oluştur, load_program çağır
    # TODO: hata listesi doluysa hepsini yazdır ve programı ÇALIŞTIRMA


if __name__ == "__main__":
    main()
    
