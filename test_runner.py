
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEST_DIR = ROOT / "tests"
VOLE = ROOT / "vole.py"


def normalize(text):
    return text.replace("\r\n", "\n").strip()


def run_tests():
    test_files = sorted(TEST_DIR.glob("test_*.txt"))

    passed = 0
    failed = 0
    skipped = 0

    for test_file in test_files:
        expected_file = test_file.with_suffix(".expected")

        if not expected_file.exists():
            print(f"SKIP: {test_file.name} - expected file missing")
            skipped += 1
            continue

        result = subprocess.run(
            [sys.executable, str(VOLE), str(test_file)],
            capture_output=True,
            text=True,
            cwd=ROOT
        )

        expected = expected_file.read_text(encoding="utf-8")
        actual = result.stdout

        if result.returncode == 0 and normalize(actual) == normalize(expected):
            print(f"PASS: {test_file.name}")
            passed += 1
        else:
            print(f"FAIL: {test_file.name}")
            failed += 1

            if result.stderr:
                print("ERROR:")
                print(result.stderr)

    print("\nTEST SUMMARY")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Skipped: {skipped}")

    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
