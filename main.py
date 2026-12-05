#!/usr/bin/env python3
"""Entrypoint: copy the finished entry image to the output directory.

Standard library only, no network. Deterministic: running twice produces
byte-identical output, because it copies the same frozen entry.png.

The output directory is taken from MAKEFUN_OUTPUT_DIR, or defaults to an
``output/`` folder next to this repo. The output directory itself is never
deleted (it may be a grader mount point); only its children are cleared.
"""

import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.png"


def main() -> int:
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out:
        out_dir = Path(out)
    else:
        out_dir = HERE.parent / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    for child in list(out_dir.iterdir()):
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()
    if not ENTRY.is_file():
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    shutil.copyfile(ENTRY, out_dir / "entry.png")
    print("copied entry.png -> %s" % (out_dir / "entry.png"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
