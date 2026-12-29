# Account Recovery Kit

An offline checklist for tracking whether accounts have recovery options configured. Standard library only; Python 3.10+. It stores account labels, MFA/recovery setup status, and a non-sensitive backup-location hint—not recovery codes, passwords, keys, or secret answers.

## Safety and privacy

The checklist is **not encrypted**. It is local plaintext JSON; filesystem owner-only permissions are attempted (0600 file, 0700 parent directory where created), but platform behavior can vary. Do not put actual codes, passwords, token values, or detailed secret locations in labels or hints. Use only broad hints such as “locked paper file” or “password manager vault” and protect device backups.

## Use

Run tests with `python -m unittest discover -s tests -v`. Run directly with `PYTHONPATH=src`.

```sh
PYTHONPATH=src python -m recovery_kit init --output recovery.json
PYTHONPATH=src python -m recovery_kit check recovery.json
PYTHONPATH=src python -m recovery_kit export recovery.json --output recovery-summary.md
```

You may provide an existing JSON file conforming to `schema.json`. `check` reports incomplete recovery paths and exits nonzero when gaps exist. Markdown exports redact backup-location hints and show status/labels only. Review before sharing. The included fixture is fictional.
