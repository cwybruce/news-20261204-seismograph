#!/usr/bin/env python3
"""news-image-20261204: SEISMOGRAPH entrypoint.

Copies the pre-rendered entry image (drawn by draw.py, committed in this
repository) to the make.fun output directory.

Pure standard library. Deterministic: copying bytes is byte-identical,
so running this twice produces identical outputs.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print("wrote %s" % dst)


if __name__ == "__main__":
    main()
