#!/usr/bin/env python3
"""TRIPLE-LOCK — The 30-Second AI Shorts Formula.

Entry for make.fun's "Best AI Shorts Formula — Lock Hook, Caption &
Retention" bounty. The judged artifact is formula.md: a concrete,
repeatable formula for making faceless AI Shorts, built from three locks
(Hook, Caption, Retention), with exact hook templates, a caption spec,
a second-by-second beat map, a tool chain with exact settings, a
beat-by-beat application to the example Short "I Let My AI Farm a
Testnet While I Slept", and the series-carry rules for the three locks.

This program is the one-shot runner: it reads formula.md from its own
directory, validates its structure, and writes identical bytes to
entry.txt in $MAKEFUN_OUTPUT_DIR (mode 0644).

Deterministic: two runs produce byte-identical output. No clock, no
randomness, no network, stdlib only. It writes nothing into the
repository directory, so it runs cleanly against a read-only repo.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FORMULA_PATH = os.path.join(HERE, "formula.md")

# Required sections, in order. Each must appear as a "## " heading.
REQUIRED_SECTIONS = [
    "LOCK 1",
    "LOCK 2",
    "LOCK 3",
    "Tool chain",
    "Worked example",
    "Series carry",
    "Rerun checklist",
    "What this formula refuses",
]

MIN_BYTES = 1500
MAX_BYTES = 30000


def fail(message):
    print("error: %s" % message, file=sys.stderr)
    return 1


def main():
    with open(FORMULA_PATH, "rb") as fh:
        data = fh.read()

    # LF only: a single CR anywhere fails the run.
    if b"\r" in data:
        return fail("formula.md contains CR characters (must be LF only)")

    # Byte size sane.
    if len(data) < MIN_BYTES:
        return fail("formula.md is %d bytes, below the %d-byte minimum"
                    % (len(data), MIN_BYTES))
    if len(data) > MAX_BYTES:
        return fail("formula.md is %d bytes, above the %d-byte maximum"
                    % (len(data), MAX_BYTES))

    # Structure: every required section present, in order.
    text = data.decode("utf-8")
    headings = [line[3:].strip() for line in text.split("\n")
                if line.startswith("## ")]
    missing = []
    last_index = -1
    for section in REQUIRED_SECTIONS:
        found = None
        for index, heading in enumerate(headings):
            if section in heading and index > last_index:
                found = index
                break
        if found is None:
            missing.append(section)
        else:
            last_index = found
    if missing:
        return fail("formula.md is missing sections: %s"
                    % ", ".join(missing))

    # The formula must name its three locks and its example Short.
    for needle in ("TRIPLE-LOCK", "I Let My AI Farm a Testnet While I Slept",
                   "0:08", "0:15", "0:22", "#FFD60A"):
        if needle not in text:
            return fail("formula.md does not contain %r" % needle)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "wb") as fh:
        fh.write(data)
    os.chmod(out_path, 0o644)

    # Read back and confirm the judged artifact is byte-identical to the
    # formula; a partial write must fail the run, not ship silently.
    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != data:
        return fail("entry.txt differs from formula.md after writing")

    print("formula.md: %d bytes, %d sections, entry.txt written to %s"
          % (len(data), len(REQUIRED_SECTIONS), out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
