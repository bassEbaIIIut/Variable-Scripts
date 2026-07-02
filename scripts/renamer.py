#!/usr/bin/env python3
"""Rename many files at once, safely.

Supports find/replace on names, case conversion, replacing spaces, and
sequential numbering. It prints a preview by default; add --apply to
actually rename. Target names are checked for collisions first, so a
run either applies cleanly or does nothing.
"""
import argparse
import fnmatch
import os
import sys


def plan_renames(names, args):
    plan = []
    seq = args.start
    for name in names:
        stem, ext = os.path.splitext(name)
        if args.find is not None:
            stem = stem.replace(args.find, args.replace)
        if args.lower:
            stem = stem.lower()
        if args.upper:
            stem = stem.upper()
        if args.spaces_to_underscores:
            stem = stem.replace(" ", "_")
        if args.number:
            stem = f"{args.prefix}{str(seq).zfill(args.width)}"
            seq += 1
        plan.append((name, stem + ext))
    return plan


def main(argv=None):
    parser = argparse.ArgumentParser(description="Preview and apply bulk file renames.")
    parser.add_argument("directory", help="directory containing the files to rename")
    parser.add_argument("--glob", default="*", help="only include names matching this glob pattern")
    parser.add_argument("--find", help="substring to find in each name")
    parser.add_argument("--replace", default="", help="replacement for --find (default: remove it)")
    parser.add_argument("--lower", action="store_true", help="lowercase the name")
    parser.add_argument("--upper", action="store_true", help="uppercase the name")
    parser.add_argument("--spaces-to-underscores", action="store_true",
                        help="replace spaces with underscores")
    parser.add_argument("--number", action="store_true", help="rename to a sequential number")
    parser.add_argument("--prefix", default="", help="prefix used together with --number")
    parser.add_argument("--start", type=int, default=1, help="first value for --number")
    parser.add_argument("--width", type=int, default=3, help="zero-padding width for --number")
    parser.add_argument("--apply", action="store_true",
                        help="perform the renames (otherwise only preview)")
    args = parser.parse_args(argv)

    if not os.path.isdir(args.directory):
        parser.error(f"not a directory: {args.directory}")
    if args.lower and args.upper:
        parser.error("--lower and --upper cannot be combined")

    names = sorted(
        name for name in os.listdir(args.directory)
        if os.path.isfile(os.path.join(args.directory, name))
        and fnmatch.fnmatch(name, args.glob)
    )
    if not names:
        print("No matching files.")
        return 0

    plan = [(old, new) for old, new in plan_renames(names, args) if old != new]
    if not plan:
        print("Nothing to rename.")
        return 0

    targets = [new for _old, new in plan]
    clashes = {name for name in targets if targets.count(name) > 1}
    untouched = set(os.listdir(args.directory)) - {old for old, _new in plan}
    clashes.update(new for _old, new in plan if new in untouched)
    if clashes:
        print("Aborting: these target names collide:", file=sys.stderr)
        for name in sorted(clashes):
            print(f"  {name}", file=sys.stderr)
        return 1

    for old, new in plan:
        print(f"  {old}  ->  {new}")

    if not args.apply:
        print(f"\nPreview only. {len(plan)} files would be renamed. Re-run with --apply.")
        return 0

    for old, new in plan:
        os.rename(os.path.join(args.directory, old), os.path.join(args.directory, new))
    print(f"\nRenamed {len(plan)} files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
