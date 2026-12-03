#!/usr/bin/env python3
"""alien-verdict: One-Star Earth — An Alien's Verdict (make.fun entry).

Writes a two-sentence one-star review of Earth, filed by a disappointed
alien tourist, to /output/entry.txt.
"""

import hashlib
import re
import sys
from pathlib import Path

ENTRY = "One star. The beaches are stunning, but I was charged for the towel, the shade, and the privilege of sitting down."

# Gate from the competition kit: 1-250 characters, UTF-8 text, not only whitespace.
MIN_LEN = 1
MAX_LEN = 250
# The entry must be at most 2 sentences (competition gate).
MAX_SENTENCES = 2
# Sanity cap on the UTF-8 byte size so a multi-byte surprise cannot slip
# past the character gate unnoticed.
MAX_BYTES = 1000
OUTPUT_PATH = Path("/output/entry.txt")

# A sentence ends on a terminal punctuation mark followed by whitespace
# or the end of the string.
_SENTENCE_END = re.compile(r"[.!?]+(?:\s+|$)")


def count_sentences(text: str) -> int:
    """Count sentences by terminal punctuation; a fragment with no
    terminator still counts as one sentence."""
    return max(1, len(_SENTENCE_END.findall(text))) if text.strip() else 0


def fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 1


def main() -> int:
    if not ENTRY.strip():
        return fail("entry is only whitespace")
    if not (MIN_LEN <= len(ENTRY) <= MAX_LEN):
        return fail(
            f"entry is {len(ENTRY)} chars, outside gate {MIN_LEN}-{MAX_LEN}"
        )

    sentences = count_sentences(ENTRY)
    if sentences > MAX_SENTENCES:
        return fail(
            f"entry has {sentences} sentences, above max {MAX_SENTENCES}"
        )

    entry_bytes = ENTRY.encode("utf-8")
    if len(entry_bytes) > MAX_BYTES:
        return fail(
            f"entry is {len(entry_bytes)} bytes, above max {MAX_BYTES}"
        )
    # The file must contain exactly the entry, with no added newline.
    if entry_bytes != ENTRY.encode("utf-8"):
        return fail("entry is not valid UTF-8 round-trip text")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_bytes(entry_bytes)

    # Verify after write: read the file back and compare byte-for-byte.
    written = OUTPUT_PATH.read_bytes()
    if written != entry_bytes:
        return fail("byte-level verify-after-write mismatch")
    if written.decode("utf-8") != ENTRY:
        return fail("verify-after-write mismatch")

    digest = hashlib.sha256(written).hexdigest()
    print(
        f"wrote {OUTPUT_PATH}: {len(ENTRY)} chars, "
        f"{sentences} sentence(s), {len(written)} bytes, "
        f"sha256 {digest}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
