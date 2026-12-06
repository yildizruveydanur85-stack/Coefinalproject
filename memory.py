
# memory.py - Vole memory and program loader (Role A)


class Memory:

    def __init__(self):
        self.reset()

    def reset(self):
        # Initialize 256 memory cells with zero
        self.cells = [0] * 256

    def read(self, addr):
        if not isinstance(addr, int) or not 0 <= addr <= 255:
            raise ValueError("Invalid memory address.")

        return self.cells[addr]

    def write(self, addr, value):
        if not isinstance(addr, int) or not 0 <= addr <= 255:
            raise ValueError("Invalid memory address.")

        if not isinstance(value, int) or not 0 <= value <= 255:
            raise ValueError("Invalid memory value.")

        self.cells[addr] = value

    @staticmethod
    def is_hex(text):
        valid_chars = "0123456789abcdefABCDEF"

        return bool(text) and all(
            char in valid_chars for char in text
        )

    def parse_line(self, line):
        line = line.split(";")[0].strip()

        if not line:
            return None, None, None, None

        if line.count(":") != 1:
            return None, None, None, "Invalid line format."

        address_text, value_text = line.split(":")
        address_text = address_text.strip()
        value_text = value_text.strip()

        if len(address_text) != 2:
            return None, None, None, "Invalid address format."

        if not self.is_hex(address_text):
            return None, None, None, "Invalid hexadecimal address."

        address = int(address_text, 16)

        if len(value_text) not in (2, 4):
            return None, None, None, "Invalid value format."

        if not self.is_hex(value_text):
            return None, None, None, "Invalid hexadecimal value."

        value = int(value_text, 16)

        if len(value_text) == 4 and address == 255:
            return None, None, None, "Memory address overflow."

        return address, value, len(value_text), None

    def load_program(self, filename):
        errors = []

        # Clear old memory before loading a new program
        self.reset()

        try:
            with open(filename, "r", encoding="utf-8-sig") as file:

                for line_number, line in enumerate(file, start=1):

                    address, value, value_length, error = (
                        self.parse_line(line)
                    )

                    if error:
                        errors.append((line_number, error))
                        continue

                    if address is None:
                        continue

                    try:
                        if value_length == 2:
                            self.write(address, value)

                        elif value_length == 4:
                            first_byte = (value >> 8) & 0xFF
                            second_byte = value & 0xFF

                            self.write(address, first_byte)
                            self.write(address + 1, second_byte)

                    except ValueError as err:
                        errors.append((line_number, str(err)))

        except FileNotFoundError:
            errors.append((0, "Program file not found."))

        except UnicodeError:
            errors.append((0, "Invalid file encoding."))

        except OSError:
            errors.append((0, "Program file could not be read."))

        return errors

