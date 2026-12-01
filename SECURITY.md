# Security

## Data

- This project uses **synthetic data only**. Never add real patient data to it, in
  fixtures, issues, pull requests or anywhere else.
- The parser rejects any bundle without the synthetic-data tag, and the app has no file
  upload: it only reads the bundled synthetic cases.

## What can leave your machine

Nothing, unless you use the experimental AI note. Then, only after you approve it, one
payload goes to the Anthropic API: the policy ID and, per item, the item ID, requirement
sentence, status, reason code and explanation. It contains no patient values, dates,
identifiers or names (tests/test_payload.py).

## API keys

- A key is optional. It is needed only for the experimental AI note and the evaluation
  scripts.
- Keep it in `.env`, which git ignores. `.env.example` holds an empty value.
- tests/test_no_secrets.py fails if any file git would commit contains an Anthropic API
  key, and checks that `.env` is ignored.
- Use a dedicated Claude Console workspace and key with a spend limit.
- If a key is ever exposed (pasted somewhere, committed, or shared), revoke it in the
  Claude Console at once and create a new one.

## Reporting a problem

Please do not open a public issue for a security problem. Contact the maintainer
through their GitHub profile instead. For anything else, open an issue.

## Supported versions

Only the latest release receives fixes.
