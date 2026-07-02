#!/usr/bin/env python3
"""Find duplicate files by comparing their content hashes.

Files are grouped by identical content and the reclaimable space is
reported. Nothing is deleted unless you pass --delete, which keeps one
file per group and removes the rest.
"""
import argparse
import hashlib
import os
import sys
from collections import defaultdict


def iter_files(paths, follow_symlinks=False):
    for base in paths:
        if os.path.isfile(base):
            yield base
            continue
        for root, _dirs, files in os.walk(base, followlinks=follow_symlinks):
            for name in files:
                full = os.path.join(root, name)
                if not follow_symlinks and os.path.islink(full):
                    continue
                yield full


def hash_file(path, chunk_size=1 << 20):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(paths, min_size=1, follow_symlinks=False):
    by_size = defaultdict(list)
    for path in iter_files(paths, follow_symlinks):
        try:
            size = os.path.getsize(path)
        except OSError:
            continue
        if size >= min_size:
            by_size[size].append(path)

    groups = []
    for size, candidates in by_size.items():
        if len(candidates) < 2:
            continue
        by_hash = defaultdict(list)
        for path in candidates:
            try:
                by_hash[hash_file(path)].append(path)
            except OSError:
                continue
        for matches in by_hash.values():
            if len(matches) > 1:
                groups.append((size, sorted(matches)))
    groups.sort(key=lambda group: group[0] * (len(group[1]) - 1), reverse=True)
    return groups


def human(size):
    value = float(size)
    for unit in ["B", "KB", "MB", "GB", "TB", "PB"]:
        if value < 1024.0:
            return f"{int(value)} B" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024.0
    return f"{value:.1f} EB"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Find and optionally remove duplicate files.")
    parser.add_argument("paths", nargs="+", help="files or directories to scan")
    parser.add_argument("--min-size", type=int, default=1,
                        help="ignore files smaller than this many bytes")
    parser.add_argument("--delete", action="store_true",
                        help="delete extra copies, keeping the first file of each group")
    parser.add_argument("--follow-symlinks", action="store_true",
                        help="follow symbolic links while walking directories")
    args = parser.parse_args(argv)

    groups = find_duplicates(args.paths, args.min_size, args.follow_symlinks)
    if not groups:
        print("No duplicate files found.")
        return 0

    wasted = 0
    for size, matches in groups:
        wasted += size * (len(matches) - 1)
        print(f"\n{len(matches)} copies, {human(size)} each:")
        for path in matches:
            print(f"  {path}")

    print(f"\nReclaimable space: {human(wasted)} across {len(groups)} groups.")

    if args.delete:
        removed = 0
        freed = 0
        for size, matches in groups:
            for path in matches[1:]:
                try:
                    os.remove(path)
                    removed += 1
                    freed += size
                except OSError as exc:
                    print(f"Could not remove {path}: {exc}", file=sys.stderr)
        print(f"Removed {removed} files, freed {human(freed)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
