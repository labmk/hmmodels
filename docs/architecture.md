# Architecture

- Context: `models.json` is a static file. HMC fetches it by URL (its setting `ai.model_feed`),
  once a day and on save. The repository never calls an HMC; it uses HMC's test code.
- Building blocks: `models.json` (the data), `check.py` (the checker), `measure.py` (the
  model test), `tests/` (tests of both and of the published file).
- Data: schema `hm-models/1`, see [reference.md](reference.md). `version` equals `VERSION`.
- Model test: `.github/workflows/models.yml` runs `measure.py` once a day with the test of HMC's
  `main` (`app/modeltest.py`), on invented jobs. Per provider and function the cheapest model goes
  first, and the next one only when it fails. A run asks only what has no valid result and spends
  at most 2 USD. Extraction has a second test for finance papers, with its own climb and results. A pass is asked again after 90 days.
- Separation: the job that holds the provider keys cannot write to the repository. The job that
  writes holds no key; it opens a pull request, runs the checks on it and merges it.
- Interface: HMC applies a changed file (its checksum differs from the last applied one). It
  never removes a model, never revives one the household removed and never clears a date.
- Quality rule: `check.py` rejects a fault before HMC would. Every replacement is a model of the
  same provider in the file and retires later than the model it replaces.
