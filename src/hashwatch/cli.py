import argparse
import json
import os
import sys

from . import __version__
from .core import diff, load, save, snapshot


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="hashwatch", description="File integrity monitor.")
    p.add_argument("--version", action="version", version=f"hashwatch {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, help_text in (("init", "save a baseline"), ("check", "compare against the baseline")):
        s = sub.add_parser(name, help=help_text)
        s.add_argument("directory")
        s.add_argument("-b", "--baseline", default=".hashwatch.json")
        if name == "check":
            s.add_argument("--json", action="store_true",
                           help='print {"added": [...], "removed": [...], "changed": [...]} as JSON')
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
    if args.json:
        print(json.dumps({"added": added, "removed": removed, "changed": changed}, indent=2))
        return 1 if (added or removed or changed) else 0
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
