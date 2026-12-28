# Architecture

- Context: `models.json` is a static file. HMC fetches it by URL (its setting `ai.model_feed`),
  once a day and on save. The repository never calls HMC.
- Building blocks: `models.json` (the data), `check.py` (the checker), `tests/test_check.py`
  (tests of the checker and of the published file).
- Data: schema `hm-models/1`, see [reference.md](reference.md). `version` equals `VERSION`.
- Interface: HMC applies a changed file (its checksum differs from the last applied one). It
  never removes a model, never revives one the household removed and never clears a date.
- Quality rule: `check.py` rejects a fault before HMC would. Every replacement is a model of the
  same provider in the file and retires later than the model it replaces.
