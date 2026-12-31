"""Run the Python examples in the chapter Markdown: python3 tests/check_examples.py

Blocks fenced `python` are run in order within a chapter, so a later block may use names
defined by an earlier one. Each must finish without an error (they assert their own results).
The algorithm implementations themselves are tested separately, see README.md.
"""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FENCE = re.compile(r"^```python[ \t]*\n(.*?)^```[ \t]*$", re.M | re.S)


def main():
    count, failures = 0, []
    for path in sorted((ROOT / "chapters").glob("*.md")):
        earlier = ""
        for number, block in enumerate(FENCE.findall(path.read_text(encoding="utf-8")), 1):
            result = subprocess.run([sys.executable, "-I", "-c", earlier + block], timeout=60,
                                    capture_output=True, text=True)
            if result.returncode:
                failures.append(path.name)
                error = result.stderr.strip().splitlines()[-4:]
                print(f"FAIL {path.name} example {number}", *error, sep="\n  ", flush=True)
            else:
                count += 1
                earlier += block + "\n"
    print(f"{count} python run")
    if failures:
        raise SystemExit(f"{len(failures)} failed")


if __name__ == "__main__":
    main()
