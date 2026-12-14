# Phase 0 — facts and constraints

## Verified in this implementation

- The repository is public and the initial specification explicitly forbids real media,
  credentials and keys in the repository or development environment.
- The prototype uses only Python's standard library. No paid service, upload, login or
  remote storage is used.
- Official exports are treated as user-provided files; this phase does not automate a
  provider login or assume that a download URL remains valid. A URL must be downloaded
  by the user while it is valid, then verified locally.
- ZIP extraction rejects absolute paths, `..` traversal, duplicate targets, encrypted
  entries, excessive entry counts and excessive expansion size.

## Not yet established

Durable free large-capacity storage, provider-specific retention, and any provider's
complete export schema are not claimed here. They require a provider and an export
sample supplied by the user, plus a current terms/license review. Synthetic fixtures
are the only test data in this repository.

## Open-source alternatives reviewed

No external alternative is adopted as a dependency in Phase 0. Avoiding an unverified
license/dependency assumption keeps the zero-euro and privacy constraints enforceable.
