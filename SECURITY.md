# Security Policy

## Secrets

- Store provider credentials in the operating-system keyring.
- Never place credentials in source files, SQLite databases, logs, manifests or export archives.
- `.env` is supported only as an explicitly enabled development fallback and is ignored by Git.
- Revoke any credential disclosed in chat, terminal output, screenshots or commit history before continuing.

## Reporting

Until the repository becomes public, report security issues privately to the repository owner. Do not open public issues containing secrets, unpublished manuscripts or private media.

## Release gate

A release requires passing automated tests, secret scanning, dependency auditing, license inventory generation and an inspection of exported provenance and rights manifests.
