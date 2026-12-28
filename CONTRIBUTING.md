# Contributing

A new model, a price or a retirement date is welcome as a pull request.

## What you can do

- **Use it**: run, change, share and sell it under the [MIT licence](LICENSE). Keep the licence text with it.
- **Report a problem or ask for a feature**: open an issue. Remove names, addresses and keys from logs first.
- **Send a change**: fork the repository and open a pull request. For a larger change open an issue first.
- **Report a security problem**: privately, as [SECURITY.md](SECURITY.md) describes, never in an issue.

Only the maintainers merge. The checks of a first pull request start after a maintainer allows them; a pull
request is merged when they are green and the change fits the project, or closed with the reason. What you
send is published under the same licence.

## A change

1. Change `models.json`. Write a value only from a provider's notice or price page. Use `null`
   when you do not know. Never estimate.
2. Run `python3 check.py` and `python3 -m pytest -q tests`. Both must pass.
3. Move `VERSION` by one step (`x.yy.z`) and set `version` in `models.json` to the same number.
4. Add one line to `CHANGELOG.md`.

The file format is in [docs/reference.md](docs/reference.md). Checks and release are in
[docs/development.md](docs/development.md).
