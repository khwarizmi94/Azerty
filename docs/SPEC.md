# Initial specification
Goal: import official personal-media exports, preserve original bytes and available metadata, browse a chronological gallery, and restore independently of any storage provider.
Budget: 0 EUR initially. Durable free large-capacity storage is unresolved; do not promise it. Terebyte excluded. No real data in public repo or cloud development environment.
Phase 0: inspect existing open-source alternatives, licenses and official export format; distinguish verified facts from hypotheses. Check expiring download links.
Phase 1: local-first prototype with synthetic fixtures, SHA-256 inventory and deduplication, chronological gallery, verified export and restore. Handle missing files, duplicate entries, unsafe paths and hostile archives. Automated tests.
Phase 2 only after validation: replaceable storage adapter, authenticated client-side encryption using established libraries, key recovery, migration and integrity checking. Evaluate fragmentation only if useful. No remote upload by default.
Acceptance: bit-identical restoration, unchanged originals, explicit errors, no secret leakage, reproducible tests, documented limitations and verified storage costs/terms.
