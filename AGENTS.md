# hmmodels: for a coding agent

- Read `README.md`, `docs/reference.md` for the file format and `docs/development.md` for check and release.
- Test with `python3 check.py` and `python3 -m pytest -q tests`. `VERSION` and `version` in `models.json` move together.
- One task is one branch and one pull request. Never push to `main`. Merge on green checks only.
- Every change moves `VERSION` one position (x.yy.z: technology, feature, fix) and adds a line to `CHANGELOG.md`.
- Update the docs in the same change. They say what is true now.
- Invented data only: no real person, address, token or key in code, tests, pictures or docs.
- Plans, notes and local settings do not go into the repository. State lives in GitHub issues.
- Check the licence before adding third-party code, a font, a picture or a model, and name it in the pull request.
