#!/usr/bin/env python3
"""Write the day-three status one-liner to $OUTPUT_DIR/entry.txt.

Deterministic, stdlib only. Validates the line against the gate
(1-160 chars, single sentence, printable ASCII) before writing,
writes atomically via a temp file in the same directory, sets mode
0644, and verifies the read-back bytes. Never removes the output
directory itself (it may be a mount point in the grader).
"""

import os
import tempfile
from pathlib import Path

LINE = (
    "Day three: the five-minute task has 14 subagents, a shared doc, "
    "and its own parking spots; I don't do the work, I manage the team "
    "not doing it."
)


def validate(line: str) -> None:
    assert 1 <= len(line) <= 160, f"line is {len(line)} chars, gate is 1-160"
    assert line == line.strip() and line, "line must not be blank or padded"
    assert "\n" not in line and "\r" not in line, "line must be one line"
    assert all(32 <= ord(ch) <= 126 for ch in line), "printable ASCII only"
    # Single sentence: exactly one terminal period, at the end.
    assert line.endswith(".") and line.count(".") == 1, "one sentence only"


def main() -> None:
    validate(LINE)
    payload = (LINE + "\n").encode("utf-8")

    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.txt"

    fd, tmp_name = tempfile.mkstemp(dir=output_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise

    os.chmod(target, 0o644)
    assert target.read_bytes() == payload, "read-back mismatch"
    assert (target.stat().st_mode & 0o777) == 0o644, "mode must be 0644"


if __name__ == "__main__":
    main()
