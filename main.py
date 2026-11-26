#!/usr/bin/env python3
"""Entrypoint for news-image-20261126.

Copies the finished front page (entry.png: 1024x1024, 50 checked
stories from Thursday 26 November 2026) into the output folder.
Standard library only, because the grading sandbox installs nothing.
The picture itself is produced by render.py from stories.py; running
render.py again yields the same bytes.

The PNG is sanity-checked first (signature, dimensions, size cap,
closing chunk) so a damaged file fails loudly instead of shipping.
The output is left world-readable (mode 0644): make.fun collects the
outputs as another user than the one the program runs as.
"""

import os
import struct
import sys

SIGNATURE = b"\x89PNG\r\n\x1a\n"
WANT_W, WANT_H = 1024, 1024
LIMIT = 1024 * 1024


def checked_png(path):
    with open(path, "rb") as handle:
        blob = handle.read()
    if len(blob) > LIMIT:
        raise SystemExit(f"entry.png is {len(blob)} bytes, over the 1 MiB cap")
    if not blob.startswith(SIGNATURE):
        raise SystemExit("entry.png: bad PNG signature")
    if len(blob) < 33 or blob[12:16] != b"IHDR":
        raise SystemExit("entry.png: missing IHDR chunk")
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != (WANT_W, WANT_H):
        raise SystemExit(
            f"entry.png is {width}x{height}, expected {WANT_W}x{WANT_H}")
    assert blob[25] == 2, f"entry.png color type is {blob[25]}, not truecolor RGB"
    assert blob[24] == 8, f"entry.png bit depth is {blob[24]}, not 8 for truecolor RGB"
    trimmed = blob.rstrip(b"\x00")
    if len(trimmed) < 8 or trimmed[-8:-4] != b"IEND":
        raise SystemExit("entry.png: missing IEND chunk")
    return blob


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    blob = checked_png(os.path.join(here, "entry.png"))
    destination = os.path.join(out_dir, "entry.png")
    with open(destination, "wb") as handle:
        handle.write(blob)
    os.chmod(destination, 0o644)
    print(f"wrote {destination} ({len(blob)} bytes, {WANT_W}x{WANT_H})")


if __name__ == "__main__":
    sys.exit(main())
