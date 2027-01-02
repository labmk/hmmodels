# Changelog

## 0.04.3

- Model test results of 2027-01-02.

## 0.04.2

- The workflow waits for the checks it started, not for the ones that need an approval.

## 0.04.1

- The workflow waits for the checks of its own pull request and merges it.

## 0.04.0

- Extraction is tested on bank, card and depot statements too, as `text.extract@finance` and `vision.extract@finance`.

## 0.03.1

- Model test results of 2027-01-02.

## 0.03.0

- The models are tested once for every HMC, daily and only when something changed; results are in `tests`.
- The cheapest model is tested first, and a stronger one only when every cheaper one failed.
- OpenAI and Anthropic are tested. Gemini models stay in the feed without results.

## 0.02.5

- Find the JSON feed, schema and instructions for configuring HMC.

## 0.02.4

- `CONTRIBUTING.md` says what anyone can do with the project and how a change gets in.

## 0.02.3

- `AI-DECLARATION.md` says what a human does and what AI does: requirements, development, testing.

## 0.02.2

- `THIRD-PARTY.md` says where the facts in the feed come from.

## 0.02.1

- Documentation for new readers: README, user guide, reference, security, contributing and licence.

## 0.02.0

- Claude opus-5-6 and sonnet-5-6, with haiku-4-5 and sonnet-4-6, prices of 2026-12-22.
- OpenAI gpt-6.3-astra, 6.2-sol, 6.1-terra, 6-luna, 5.5, 5.4-mini, 5.4-nano, prices of 2026-12-22.
- gpt-6.1-sol output price corrected to 10 USD per million tokens.

## 0.01.1

- CI runs on a pull request and on main, no longer twice per branch push.

## 0.01.0

- Claude models: haiku-5-5, sonnet-5-5, opus-5-5, fable-5-2, prices of 2026-12-15.
- Gemini models: 3.1 and 3.5 flash-lite, 3.8 flash, 4 hydrogen, neon, carbon.
- Haiku 5.5 bills prompts over 100k tokens higher; the feed holds the base price.
- Gemini 3.8 flash price rises on 2027-01-01; the feed holds today's.

## 0.00.1

- First feed: OpenAI cloud models from HMC's catalogue, prices as HMC held them.
- gpt-5, gpt-5-mini, gpt-5-nano and o3 retire on 2026-12-11 (OpenAI notice of 2026-11-25).
- `check.py` validates schema `hm-models/1` and replacements; CI runs it.
