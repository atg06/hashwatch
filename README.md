# hashwatch

Tiny file integrity monitor: save SHA-256 baselines and detect changes.

Zero dependencies, Python 3.10+.

## Install

```sh
pip install git+https://github.com/atg06/hashwatch
```

Or from a clone: `git clone https://github.com/atg06/hashwatch && cd hashwatch && pip install .`

> **Install only from this GitHub repository.** We have no PyPI account, so `hashwatch` is not on PyPI. A package with the same name there is not ours; do not use `pip install hashwatch`.

## Usage

```
hashwatch init ./site            # save baseline to .hashwatch.json
hashwatch check ./site           # report ADDED / REMOVED / CHANGED
hashwatch check ./site -b my.json
hashwatch check ./site --json    # {"added": [...], "removed": [...], "changed": [...]}
```

Example output:

```
ADDED    uploads/shell.php
CHANGED  index.html
```

`.git`, `node_modules`, `__pycache__`, `.venv` and symbolic links are skipped. Exit code 1 when anything changed, 2 if the baseline cannot be read or the directory does not exist.

## Development

```
python -m unittest discover -s tests
```

Pull requests are welcome.

## License

Apache-2.0

Previously released under MIT; since 2026-12-17 licensed under Apache-2.0.
