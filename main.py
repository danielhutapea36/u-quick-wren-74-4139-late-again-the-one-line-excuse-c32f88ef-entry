#!/usr/bin/env python3
"""Late Again: The One-Line Excuse-Off — make.fun entry.

Writes one funny, believable excuse for arriving late to
/output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).

The line: a GPS ETA that turns out to mean nothing. It twists the stock
traffic excuse — the GPS did say eight minutes, it just never said eight
minutes of what — so the laugh lands on the reframe, and the line is still
something a real person could say out loud while walking in late.
"""

import os
import sys

EXCUSE = "My GPS said eight minutes; it never said eight minutes of what."

GATE_MIN = 1
GATE_MAX = 140


def excuse_text():
    """Return the single excuse line."""
    return EXCUSE


def gate_problems(text):
    """List every way `text` breaks the competition gate, empty if valid."""
    problems = []
    if not isinstance(text, str):
        return ["not text"]
    if not (GATE_MIN <= len(text) <= GATE_MAX):
        problems.append(f"length {len(text)} outside {GATE_MIN}-{GATE_MAX}")
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    if any(ord(ch) < 32 for ch in text):
        problems.append("control character")
    if not any(ch.isalpha() for ch in text):
        problems.append("no letters")
    if not text.strip():
        problems.append("only whitespace")
    return problems


def output_dir():
    """Directory the entry file goes in, honouring the harness variable."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return chosen


def write_entry():
    """Validate the line, write it, and verify the bytes round-trip."""
    line = excuse_text()
    problems = gate_problems(line)
    if problems:
        raise SystemExit("gate failed: " + "; ".join(problems))
    directory = output_dir()
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    with open(path, "rb") as handle:
        stored = handle.read()
    if stored != line.encode("utf-8"):
        raise SystemExit("read-back mismatch: stored bytes differ from the line")
    print(f"wrote {len(line)} chars to {path}")
    return path


def run_self_tests():
    """Check the gate against edge cases; exit non-zero on any surprise."""
    cases = [
        ("", False),
        ("   ", False),
        ("x" * 141, False),
        ("x" * 140, True),
        ("one line\ntwo lines", False),
        ("tab\there", False),
        ("12345", False),
        ("My GPS said eight minutes; it never said eight minutes of what.", True),
        ("  padded line  ", False),
        ("a", True),
    ]
    failures = 0
    for text, expected_ok in cases:
        ok = not gate_problems(text)
        mark = "ok " if ok == expected_ok else "FAIL"
        if ok != expected_ok:
            failures += 1
        print(f"{mark} expected_ok={expected_ok} got_ok={ok} :: {text[:40]!r}")
    if failures:
        raise SystemExit(f"self-test: {failures} failure(s)")
    print(f"self-test: {len(cases)}/{len(cases)} cases as expected")
    return 0


def main(argv):
    if "--self-test" in argv:
        return run_self_tests()
    if "--print" in argv:
        print(excuse_text())
        return 0
    write_entry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
