# Development

Needs Python 3 and `pytest`.

## Check a change

1. Edit `models.json`.
2. Run `python3 check.py`. It prints one line per fault and the number of models.
3. Run `python3 -m pytest -q tests`. It tests the checker, the model test and the published file.

CI runs both on every pull request and on main.

## Test the models

The `models` workflow runs daily and by **Actions › models › Run workflow**. It needs:

- the repository secrets `OPENAI_API_KEY` and `ANTHROPIC_API_KEY`;
- **Settings › Actions › General › Allow GitHub Actions to create and approve pull requests**.

Without the second one the results wait on the branch `test-results` and the next run uses them.
A provider's list carries no prices, so a new model opens the issue **New models without a price**.
Add the model with its price, and the next run tests it.

`tests` in `models.json` is written by the workflow, never by hand. Locally:
`HMC=<checkout of labmk/HMC> OPENAI_API_KEY=… python3 measure.py`, with HMC's requirements installed.

## Release

Every change moves `VERSION` by one step (`x.yy.z`) and `version` in `models.json` to the same
number. The checker refuses a file where they differ. Add one line to `CHANGELOG.md`.
