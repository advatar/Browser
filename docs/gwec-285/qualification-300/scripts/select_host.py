"""Refuse multiple executable candidates instead of selecting by directory order."""

from pathlib import Path
import os, sys


def unique(root, prefix):
    candidates = [
        f for f in root.rglob(prefix + "-*") if f.is_file() and os.access(f, os.X_OK)
    ]
    if (
        len(candidates) != 1
        or candidates[0].is_symlink()
        or not candidates[0].resolve().is_relative_to(root.resolve())
    ):
        raise ValueError("missing or ambiguous " + prefix)
    return candidates[0]


if __name__ == "__main__":
    print(unique(Path(sys.argv[1]), sys.argv[2]))
