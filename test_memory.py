
import unittest
import os
import tempfile

from memory import Memory


class TestMemory(unittest.TestCase):

    def setUp(self):
        self.memory = Memory()

    def create_file(self, content):
        temp = tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            delete=False
        )
        temp.write(content)
        temp.close()
        self.addCleanup(os.unlink, temp.name)
        return temp.name

    def test_memory_size(self):
        self.assertEqual(len(self.memory.cells), 256)

    def test_memory_initialization(self):
        self.assertEqual(self.memory.cells, [0] * 256)

    def test_reset(self):
        self.memory.write(10, 50)
        self.memory.reset()
        self.assertEqual(self.memory.cells, [0] * 256)

    def test_read_write(self):
        self.memory.write(10, 100)
        self.assertEqual(self.memory.read(10), 100)

    def test_invalid_address(self):
        for address in (-1, 256, 1.5, "10", True):
            with self.subTest(address=address):
                with self.assertRaises(ValueError):
                    self.memory.read(address)

    def test_invalid_write_address(self):
        with self.assertRaises(ValueError):
            self.memory.write(256, 10)

    def test_invalid_value(self):
        for value in (-1, 256, 1.5, "10", True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.memory.write(0, value)

    def test_is_hex(self):
        self.assertTrue(Memory.is_hex("A3"))
        self.assertTrue(Memory.is_hex("1F"))
        self.assertTrue(Memory.is_hex("00"))
        self.assertFalse(Memory.is_hex("G1"))
        self.assertFalse(Memory.is_hex(""))

    def test_load_16bit_instruction(self):
        filename = self.create_file("00: 2005\n")

        errors = self.memory.load_program(filename)

        self.assertEqual(errors, [])
        self.assertEqual(self.memory.read(0), 0x20)
        self.assertEqual(self.memory.read(1), 0x05)

    def test_load_8bit_value(self):
        filename = self.create_file("04: 12\n")

        errors = self.memory.load_program(filename)

        self.assertEqual(errors, [])
        self.assertEqual(self.memory.read(4), 0x12)

    def test_load_errors(self):
        filename = self.create_file(
            "00: 2005\n"
            "ZZ: 2107\n"
            "04: 12345\n"
        )

        errors = self.memory.load_program(filename)

        self.assertEqual(len(errors), 2)
        self.assertEqual(errors[0][0], 2)
        self.assertEqual(errors[1][0], 3)

    def test_no_partial_load(self):
        filename = self.create_file(
            "00: 2005\n"
            "ZZ: 2107\n"
        )

        self.memory.load_program(filename)

        self.assertEqual(self.memory.cells, [0] * 256)

    def test_missing_file(self):
        errors = self.memory.load_program("nonexistent_file.txt")

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0][0], 0)
    def test_comments_and_blank_lines(self):
        filename = self.create_file(
            "\n"
            "; This is a comment\n"
            "00: 2005 ; LOAD instruction\n"
        )

        errors = self.memory.load_program(filename)

        self.assertEqual(errors, [])
        self.assertEqual(self.memory.read(0), 0x20)
        self.assertEqual(self.memory.read(1), 0x05)

    def test_instruction_at_last_valid_address(self):
        filename = self.create_file("FD: 2005\n")

        errors = self.memory.load_program(filename)

        self.assertEqual(errors, [])
        self.assertEqual(self.memory.read(253), 0x20)
        self.assertEqual(self.memory.read(254), 0x05)

    def test_instruction_exceeds_memory(self):
        filename = self.create_file("FF: 2005\n")

        errors = self.memory.load_program(filename)

        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0][0], 1)
        self.assertEqual(self.memory.cells, [0] * 256)

    def test_duplicate_address(self):
        filename = self.create_file(
            "00: 12\n"
            "00: 34\n"
        )

        errors = self.memory.load_program(filename)

        self.assertEqual(errors, [])
        self.assertEqual(self.memory.read(0), 0x34)

if __name__ == "__main__":
    unittest.main()
