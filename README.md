# hmmodels

A list of cloud AI models, what they cost, and the day a provider ends each one. It is one file,
`models.json`, that [HMC](https://github.com/labmk/HMC) reads. HMC is a control panel for a small
home server that installs, updates and backs up apps. A new model, a new price or a retirement is
a change to this file, not a new HMC release.

Providers do not publish end dates as a feed or an API. A retirement notice often arrives only by
e-mail. One reviewed file serves every HMC instead of each person pasting notices by hand.

## What you get

- Models of OpenAI, Anthropic and Gemini, each with the HMC functions it can serve.
- Prices per million tokens, with the date each price was read.
- The provider's end date for a model, and a recommended replacement.
- A checker that refuses a file with a fault before HMC ever sees it.
- Unknown values stay `null`: nothing is estimated.

## Use it

You need an HMC. In HMC open **Settings**, find **Model feed** and enter the address of
`models.json` as a raw file, for example
`https://raw.githubusercontent.com/labmk/hmmodels/main/models.json`. Leave the field empty to
switch the feed off. HMC reads the file once a day and when you press save.

## Limits

- Nothing is switched by the feed alone. A retirement raises a **Needs attention** row in HMC, and
  you press its button to move the apps.
- The feed never removes a model, and never clears a date.
- A replacement is a recommendation. HMC keeps your own choice.
- Prices are the base price; surcharges (long prompts, price changes ahead) are not in the file.
- Only three providers: `openai`, `anthropic`, `gemini`.

## Documentation

- [Using the feed](docs/user.md), [Reference: the file format](docs/reference.md)
- [Architecture](docs/architecture.md)
- [Development: checks and changes](docs/development.md)
- [Contributing](CONTRIBUTING.md), [Security](SECURITY.md), [Changes](CHANGELOG.md)

## Licence

MIT, see [LICENSE](LICENSE). Others' work: [third-party notices](THIRD-PARTY.md).

Made with AI, directed by a human: [AI declaration](AI-DECLARATION.md).
