# Using the model feed

The feed is for the person who runs an HMC. HMC is a control panel for a small home server that
installs, updates and backs up apps. The format of the file is in [reference.md](reference.md).

## Switch the feed on

1. In HMC open **Settings** and find **Model feed**.
2. Enter the address of `models.json` as a raw file, for example
   `https://raw.githubusercontent.com/labmk/hmmodels/main/models.json`.
3. Press save. HMC reads the file at once; the Models page shows the version it read.

HMC then reads the file once a day.

## Switch the feed off

1. Open **Settings**, **Model feed**.
2. Empty the field and save.

## React to a retirement

When a provider ends a model, a **Needs attention** row appears in HMC. Its button moves the apps
to the replacement. Nothing moves before you press it.

## Add or correct a model

Send a pull request. See [CONTRIBUTING.md](../CONTRIBUTING.md).
