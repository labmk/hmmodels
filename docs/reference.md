# Reference: models.json

The file has the schema name `hm-models/1`. It holds `schema`, `version` (equal to the number in
`VERSION`) and `models`, a list. Each model has all seven keys:

| Key | Value |
|---|---|
| `provider` | the HMC backend name: `openai`, `anthropic` or `gemini` |
| `id` | the provider's model id, lower case |
| `functions` | HMC functions the model serves, from the list below |
| `price` | `null`, or `{in, out, currency, as_of}` |
| `released` | `null`, or a date `YYYY-MM-DD` |
| `retires_on` | `null`, or the provider's end date `YYYY-MM-DD` |
| `replacement` | `null`, or another model of the same provider in this file that does not retire first |

- **price**: `in` and `out` are per million tokens. `currency` is `USD` or `EUR`. `as_of` is the
  date the price was read.
- **functions**: `text.extract`, `text.label`, `text.ask`, `vision.describe`, `vision.extract`,
  `embed.text`, `embed.image`, `ocr`.
- **null** means "not known". A value is written only from a source (a provider notice or price
  page), never estimated.
- A `replacement` needs a `retires_on`. A model is listed once per provider.

## What HMC does with the file

- It adds models the catalogue lacks, with the feed's functions and price.
- It updates a price only when the feed's `as_of` is newer than the one HMC holds.
- It records each `retires_on` as a pasted notice would.
