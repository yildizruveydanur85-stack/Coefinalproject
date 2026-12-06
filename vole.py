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

    # TODO: --start verildiyse parse_start ile çevir, hatalıysa mesaj yazıp çık
    # TODO: Memory() oluştur, load_program çağır
    # TODO: hata listesi doluysa hepsini yazdır ve programı ÇALIŞTIRMA


if __name__ == "__main__":
    main()
