# hmmodels

**A machine-readable catalogue of AI models, prices and retirement dates for HMC.**

[Download the JSON feed](https://raw.githubusercontent.com/labmk/hmmodels/main/models.json)
or review the [hm-models/1 file format](docs/reference.md). Each entry lists supported HMC
functions, published token prices, retirement dates and recommended replacements where known, and
the results of a test on invented jobs.
Unknown values are `null`.

## Connect the feed to HMC

1. Open **Settings** in [HMC](https://github.com/labmk/HMC) and find **Model feed**.
2. Enter `https://raw.githubusercontent.com/labmk/hmmodels/main/models.json` and save.
3. Check **Needs attention** for retirement notices. Review the suggested replacement before switching apps.

HMC checks the feed when you save and once a day after that. Clear the field to disable updates.
To contribute a change, [validate the catalogue](docs/development.md) before submitting it.

## Limits

- A function on **Automatic** in HMC follows the test results. Every other choice stays. A retirement raises a **Needs attention** row in HMC, and
  you press its button to move the apps.
- The feed never removes a model, and never clears a date.
- A replacement is a recommendation. HMC keeps your own choice.
- Prices are the base price; surcharges (long prompts, price changes ahead) are not in the file.
- Only three providers: `openai`, `anthropic`, `gemini`. Gemini models have no test results.

## Documentation

- [Using the feed](docs/user.md), [Reference: the file format](docs/reference.md)
- [Architecture](docs/architecture.md)
- [Development: checks and changes](docs/development.md)
- [Contributing](CONTRIBUTING.md), [Security](SECURITY.md), [Changes](CHANGELOG.md)

## Licence

MIT, see [LICENSE](LICENSE). Others' work: [third-party notices](THIRD-PARTY.md).

Made with AI, directed by a human: [AI declaration](AI-DECLARATION.md).
