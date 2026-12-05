#!/usr/bin/env python3
"""Daily news-image entry: emit the prebuilt poster as /output/entry.png.

The poster itself is baked into the repository as entry.png (built offline
from that day's verified headlines). This program only validates it and
places an exact copy in the output directory, so both runs write the
same bytes.
"""

import hashlib
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
MAX_BYTES = 1_048_576

# Magic bytes for the two image formats the bounty accepts.
SIGNATURES = {
    b"\x89PNG\r\n\x1a\n": "PNG",
    b"\xff\xd8\xff": "JPEG",
}


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def sniff_kind(blob):
    for magic, kind in SIGNATURES.items():
        if blob.startswith(magic):
            return kind
    return None


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        fail("MAKEFUN_OUTPUT_DIR is not set")
    target = Path(out_dir) / "entry.png"

    if not SOURCE.is_file():
        fail(f"missing bundled poster: {SOURCE}")
    data = SOURCE.read_bytes()
    if len(data) > MAX_BYTES:
        fail(f"poster is {len(data)} bytes, over the 1 MiB limit")
    kind = sniff_kind(data)
    if kind is None:
        fail("poster is not a PNG or JPEG image")

    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, target)
    # The copy must be byte-identical to the bundled poster.
    written = target.read_bytes()
    if written != data:
        fail("output copy differs from the bundled poster")
    digest = hashlib.sha256(data).hexdigest()
    os.chmod(target, 0o644)
    print(f"wrote {target} ({kind}, {len(data)} bytes, sha256 {digest})")


if __name__ == "__main__":
    main()
