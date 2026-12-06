# vole.py - Command line and output (Role A)

import argparse
from memory import Memory


def parse_start(text):
    # TODO: "10" gibi bir hex metni 0-255 arası sayıya çevir
    # geçersizse (harf, 3 basamak, boş) None döndür, çökme
    pass


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("program")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--start")
    args = parser.parse_args()

    print(args.program, args.trace, args.start)
if __name__ == "__main__":
    main()
