# Security

## Report a problem

Use GitHub's private form: open the **Security** tab of this repository and choose **Report a
vulnerability**. Do not open a public issue for a security problem.

## Supported version

Only the newest version receives fixes.

## What this repository protects

It holds one data file and a checker. There is no server, no account and no secret.

- HMC downloads `models.json` and applies it. A wrong price or end date would mislead a household,
  so a change is reviewed in a pull request, and `check.py` must pass.
- The feed alone switches nothing: a retirement only raises a notice in HMC.

## Accepted

- The data is only as good as its sources, a provider's notice or price page. A value may be out
  of date until someone changes it.
- Anyone who controls the hosting of the file controls what HMC reads from it.
