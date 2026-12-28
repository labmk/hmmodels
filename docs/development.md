# Development

Needs Python 3 and `pytest`.

## Check a change

1. Edit `models.json`.
2. Run `python3 check.py`. It prints one line per fault and the number of models.
3. Run `python3 -m pytest -q tests`. It tests the checker and the published file.

CI runs both on every pull request and on main.

## Release

Every change moves `VERSION` by one step (`x.yy.z`) and `version` in `models.json` to the same
number. The checker refuses a file where they differ. Add one line to `CHANGELOG.md`.
