# hashwatch

Tiny file integrity monitor: save SHA-256 baselines and detect changes.

Zero dependencies, Python 3.9+.

## Install

```
pip install .
```

## Usage

```
hashwatch init ./site            # save baseline to .hashwatch.json
hashwatch check ./site           # report ADDED / REMOVED / CHANGED
hashwatch check ./site -b my.json
```

Exit code 1 when anything changed, 2 if the baseline cannot be read or the directory does not exist.

## Development

```
python -m unittest discover -s tests
```

Pull requests are welcome.

## License

MIT
