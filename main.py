#!/usr/bin/env python3
"""news-image-20261204 entrypoint: copy the rendered broadsheet to /output.

The grader runs this with Python 3.13, standard library only, no network.
It copies entry.png (sitting next to this file) to /output/entry.png,
sets mode 0644, and verifies the copy is byte-identical to the source.
"""

import hashlib
import os
import sys
from pathlib import Path


def _digest(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1 << 20)
            if not block:
                break
            hasher.update(block)
    return hasher.hexdigest()


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination = out_dir / "entry.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(source.read_bytes())
    destination.chmod(0o644)
    if _digest(source) != _digest(destination):
        print("entry.png copy mismatch", file=sys.stderr)
        return 1
    print("wrote /output/entry.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
