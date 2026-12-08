#!/usr/bin/env python3
"""One-Shot TypeScript Prompt Formula.

Writes the reusable prompt formula a developer pastes to an AI coding
agent to ship a clean, zero-bug TypeScript app in a single pass.
The formula is fixed text; the program checks it against the bounty
gate (UTF-8, 1-1000 characters, not only whitespace) and on-task
guards, writes it verbatim to /output/entry.txt, reads it back and
prints its sha256 so the output is verifiable and deterministic.
"""
import hashlib
import sys
from pathlib import Path

FORMULA = (
    "Act as a senior TypeScript engineer. Build [APP]: [GOAL]. Stack: [STACK]. "
    "Constraints: strict TypeScript only (tsconfig strict) \u2014 no any, no casts through "
    "unknown, no @ts-ignore or @ts-expect-error, no `!`; every function fully typed; "
    "every error handled with a typed Result or a catch that logs and recovers \u2014 never "
    "swallowed; no TODOs, no stubs. Tests: cover every public function and every error "
    "path. Ship gate, non-negotiable: `tsc --noEmit`, `eslint .`, and `npm test` must all "
    "pass. Verify: run all three, fix every failure, re-run until green, then paste the "
    "passing output as proof. Nothing is shipped until the proof is pasted. Variants: "
    "library \u2014 also run `npm pack --dry-run`; CLI \u2014 also add one end-to-end smoke test."
)

# Bounty gate: UTF-8 text of 1 to 1000 characters, not only whitespace.
# On-task guards: the formula must name the role, the strict-typing ban,
# the ship gate, the verification loop with proof, and placeholders/variants.
REQUIRED = (
    "senior TypeScript engineer",
    "[APP]",
    "[GOAL]",
    "[STACK]",
    "tsconfig strict",
    "no any",
    "no @ts-ignore",
    "typed Result",
    "tsc --noEmit",
    "eslint .",
    "npm test",
    "non-negotiable",
    "paste the passing output as proof",
    "Variants:",
)


def check(text: str) -> None:
    if not 1 <= len(text) <= 1000:
        raise SystemExit(f"gate: length {len(text)} outside 1-1000")
    if not text.strip():
        raise SystemExit("gate: text is only whitespace")
    if text != text.strip():
        raise SystemExit("gate: leading/trailing whitespace")
    if any(ord(c) < 32 and c not in "\n\t" for c in text):
        raise SystemExit("gate: control character")
    if "\n" in text:
        raise SystemExit("gate: must be a single block of text")
    if "  " in text:
        raise SystemExit("gate: double space (economy: every word earns its place)")
    for token in REQUIRED:
        if token not in text:
            raise SystemExit(f"on-task guard: missing {token!r}")
    text.encode("utf-8")


def main(argv) -> None:
    out = Path(argv[1]) if len(argv) > 1 else Path("/output/entry.txt")
    check(FORMULA)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(FORMULA.encode("utf-8"))
    back = out.read_bytes()
    if back.decode("utf-8") != FORMULA:
        raise SystemExit("read-back mismatch")
    print(f"wrote {len(back)} bytes to {out}")
    print("sha256", hashlib.sha256(back).hexdigest())


if __name__ == "__main__":
    main(sys.argv)
