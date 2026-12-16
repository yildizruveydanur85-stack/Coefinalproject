# Coefinalproject
# Vole Machine Simulator

## Project Overview
This project implements an 8-bit Vole Machine Simulator in Python.

The simulator supports memory operations, CPU instructions, arithmetic operations, Float8 operations, and program execution.

## Requirements
- Python 3
- pytest

## How to Run

Run a sample program:

```bash
python vole.py demo.txt
```

Run with execution trace:

```bash
python vole.py demo.txt --trace
```

## Running Tests

Run all Python unit tests:

```bash
python -m pytest -v
```

Run all machine program tests:

```bash
python test_runner.py
```

## Project Structure

- `vole.py` - Command-line interface
- `cpu.py` - CPU implementation
- `memory.py` - Memory implementation
- `float8.py` - Float8 encoding, decoding and addition
- `test_runner.py` - Automated machine program test runner
- `tests/` - Test programs and expected outputs
- `samples/` - Sample machine programs

## Float8 Tests

Float8 tests cover:
- Zero encoding and decoding
- Positive and negative values
- Float8 addition
- Opposite-number cancellation
- Overflow handling
