import argparse
import os
import sys

from .core import diff, load, save, snapshot


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="hashwatch", description="File integrity monitor.")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("init", "check"):
        s = sub.add_parser(name)
        s.add_argument("directory")
        s.add_argument("-b", "--baseline", default=".hashwatch.json")
    args = p.parse_args(argv)

    # A typo'd path would otherwise give an empty baseline (init) or a
    # misleading report, and init + check on it would always say OK.
    if not os.path.isdir(args.directory):
        print(f"error: not a directory: {args.directory}", file=sys.stderr)
        return 2

    if args.cmd == "init":
        data = snapshot(args.directory, exclude=[args.baseline])
        save(data, args.baseline)
        print(f"baseline saved: {len(data)} files -> {args.baseline}")
        return 0

    try:
        old = load(args.baseline)
    except (OSError, ValueError) as e:
        print(f"error: cannot read baseline: {e}", file=sys.stderr)
        return 2
    added, removed, changed = diff(old, snapshot(args.directory, exclude=[args.baseline]))
    for k in added:
        print(f"ADDED    {k}")
    for k in removed:
        print(f"REMOVED  {k}")
    for k in changed:
        print(f"CHANGED  {k}")
    if not (added or removed or changed):
        print("OK: no changes")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
