#!/usr/bin/env python3
"""Gate for the public slide repo: only approved carousel JPGs may live here.

Allowed: README.md, check.py, .gitignore, .github/workflows/check.yml, .githooks/pre-push and
posts/<sauce id>/<10-hex artifact>/01.jpg..05.jpg (four-slide posts from before 2026-12-18 stay valid), each a real 1080x1350 baseline/progressive
JPEG under 2 MB. Anything else fails. No dependencies, so it runs the same locally and in CI.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIXED = {"README.md", "check.py", ".gitignore", ".github/workflows/check.yml", ".githooks/pre-push"}
SLIDE = re.compile(r"posts/\d{1,6}/[0-9a-f]{10}/0[1-5]\.jpg")
MAX_BYTES = 2_000_000
SIZE = (1080, 1350)


def jpeg_size(data: bytes):
    """Width and height from the SOF marker, or None if this isn't a clean JPEG."""
    if not (data.startswith(b"\xff\xd8\xff") and data.rstrip(b"\x00").endswith(b"\xff\xd9")):
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        length = int.from_bytes(data[i + 2:i + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        i += 2 + length
    return None


def main():
    files = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True,
                           check=True).stdout.split("\0")
    problems = []
    for name in filter(None, files):
        path = ROOT / name
        if name in FIXED:
            continue
        if not SLIDE.fullmatch(name):
            problems.append(f"{name}: not an allowed path")
            continue
        if path.is_symlink() or not path.is_file():
            problems.append(f"{name}: not a regular file")
            continue
        data = path.read_bytes()
        if len(data) > MAX_BYTES:
            problems.append(f"{name}: {len(data)} bytes, over {MAX_BYTES}")
        size = jpeg_size(data)
        if size != SIZE:
            problems.append(f"{name}: not a {SIZE[0]}x{SIZE[1]} JPEG ({size})")
    folders = {}
    for name in filter(SLIDE.fullmatch, files):
        folders.setdefault(name.rsplit("/", 1)[0], set()).add(name[-6:])
    for folder, slides in folders.items():
        four = {"01.jpg", "02.jpg", "03.jpg", "04.jpg"}
        if slides not in (four, four | {"05.jpg"}):
            problems.append(f"{folder}: needs exactly slides 01-05 (or 01-04), has {sorted(slides)}")
    if problems:
        print("Blocked:\n  " + "\n  ".join(problems))
        sys.exit(1)
    print(f"OK: {len(folders)} approved posts, nothing else.")


if __name__ == "__main__":
    main()
