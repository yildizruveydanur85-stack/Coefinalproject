
# memory.py
# Vole Memory and Program Loader
# Role A - Memory and Loader


class Memory:
    """Represents the 256-byte memory of the Vole machine."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Set all 256 memory cells to zero."""
        self.cells = [0] * 256

    def read(self, addr):
        """Read one byte from the given memory address."""
        if type(addr) is not int or not 0 <= addr <= 255:
            raise ValueError("Invalid memory address.")

        return self.cells[addr]

    def write(self, addr, value):
        """Write one byte to the given memory address."""
        if type(addr) is not int or not 0 <= addr <= 255:
            raise ValueError("Invalid memory address.")

        if type(value) is not int or not 0 <= value <= 255:
            raise ValueError("Invalid memory value.")

        self.cells[addr] = value

    @staticmethod
    def is_hex(text):
        """Return True if text contains only hexadecimal characters."""
        if not isinstance(text, str) or not text:
            return False

        return all(char in "0123456789abcdefABCDEF" for char in text)

    def parse_line(self, line):
        """
        Parse one program-file line.

        Returns:
            (address, value, value_length, None) if valid.
            (None, None, None, None) for blank/comment lines.
            (None, None, None, error_message) if invalid.
        """

        # Remove comments and surrounding whitespace.
        content = line.split(";", 1)[0].strip()

        if not content:
            return None, None, None, None

        # A valid record must contain exactly one colon.
        if ":" not in content:
            return None, None, None, f"missing ':' in '{content}'"

        if content.count(":") != 1:
            return None, None, None, f"invalid record '{content}'"

        address_text, value_text = content.split(":", 1)

        address_text = address_text.strip()
        value_text = value_text.strip()

        # Validate the address.
        if len(address_text) != 2 or not self.is_hex(address_text):
            return None, None, None, f"invalid address '{content}'"

        # Validate the value length.
        if len(value_text) not in (2, 4):
            return None, None, None, f"invalid value '{content}'"

        # Validate hexadecimal characters.
        if not self.is_hex(value_text):
            return None, None, None, f"invalid hex value '{content}'"

        address = int(address_text, 16)
        value = int(value_text, 16)
        value_length = len(value_text)

        # A four-digit value occupies two memory cells.
        if value_length == 4 and address == 0xFF:
            return (
                None,
                None,
                None,
                f"instruction exceeds memory at address '{address_text}'"
            )

        return address, value, value_length, None

    def load_program(self, filename):
        """
        Load a program file into memory.

        Two-digit values occupy one memory cell.
        Four-digit values occupy two memory cells.

        All invalid lines are collected before loading.
        If any line is invalid, memory remains empty.
        """

        errors = []
        program_data = []

        # Read and validate the entire file first.
        try:
            with open(filename, "r", encoding="utf-8-sig") as file:
                for line_number, line in enumerate(file, start=1):

                    address, value, value_length, error = self.parse_line(line)

                    # Ignore blank lines and comment-only lines.
                    if address is None and error is None:
                        continue

                    if error is not None:
                        errors.append((line_number, error))
                    else:
                        program_data.append(
                            (address, value, value_length)
                        )

        except FileNotFoundError:
            self.reset()
            return [(0, "Program file not found.")]

        except UnicodeError:
            self.reset()
            return [(0, "Invalid file encoding.")]

        except OSError:
            self.reset()
            return [(0, "Program file could not be read.")]

        # Do not load anything if the file contains invalid lines.
        if errors:
            self.reset()
            return errors

        # Start with an empty memory.
        self.reset()

        # Load validated records into memory.
        for address, value, value_length in program_data:

            if value_length == 2:
                self.write(address, value)

            elif value_length == 4:
                first_byte = (value >> 8) & 0xFF
                second_byte = value & 0xFF

                self.write(address, first_byte)
                self.write(address + 1, second_byte)

        return []
