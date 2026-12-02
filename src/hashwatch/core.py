from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}


def hash_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(root, exclude=()) -> dict:
    root = Path(root).resolve()
    exclude = {Path(e).resolve() for e in exclude}
    result = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if p.resolve() in exclude or p.is_symlink():
                continue
            try:
                result[p.relative_to(root).as_posix()] = hash_file(p)
            except OSError:
                continue
    return result


def diff(old: dict, new: dict):
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(k for k in set(old) & set(new) if old[k] != new[k])
    return added, removed, changed


def save(data: dict, path) -> None:
    Path(path).write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")


def load(path) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in data.items()
    ):
        raise ValueError("baseline must be a JSON object mapping paths to hashes")
    return data
