#!/usr/bin/env python3
"""Summarize disk usage for a directory.

Reports the total size, the largest files, and a breakdown by file
extension so you can quickly see what is taking up space.
"""
import argparse
import os
from collections import defaultdict


def human(size):
    value = float(size)
    for unit in ["B", "KB", "MB", "GB", "TB", "PB"]:
        if value < 1024.0:
            return f"{int(value)} B" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024.0
    return f"{value:.1f} EB"


def scan(root, follow_symlinks=False):
    total = 0
    files = []
    by_ext = defaultdict(lambda: [0, 0])
    for dirpath, _dirs, filenames in os.walk(root, followlinks=follow_symlinks):
        for name in filenames:
            full = os.path.join(dirpath, name)
            if not follow_symlinks and os.path.islink(full):
                continue
            try:
                size = os.path.getsize(full)
            except OSError:
                continue
            total += size
            files.append((size, full))
            ext = os.path.splitext(name)[1].lower() or "(no extension)"
            by_ext[ext][0] += size
            by_ext[ext][1] += 1
    return total, files, by_ext


def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarize disk usage of a directory.")
    parser.add_argument("path", nargs="?", default=".",
                        help="directory to analyze (default: current directory)")
    parser.add_argument("-n", "--top", type=int, default=10,
                        help="how many entries to show in each list")
    parser.add_argument("--follow-symlinks", action="store_true",
                        help="follow symbolic links")
    args = parser.parse_args(argv)

    if not os.path.isdir(args.path):
        parser.error(f"not a directory: {args.path}")

    total, files, by_ext = scan(args.path, args.follow_symlinks)
    print(f"Total: {human(total)} in {len(files)} files under {os.path.abspath(args.path)}")

    print("\nLargest files:")
    for size, path in sorted(files, reverse=True)[: args.top]:
        print(f"  {human(size):>10}  {path}")

    print("\nBy extension:")
    rows = sorted(by_ext.items(), key=lambda item: item[1][0], reverse=True)
    for ext, (size, count) in rows[: args.top]:
        print(f"  {human(size):>10}  {count:>6} files  {ext}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
