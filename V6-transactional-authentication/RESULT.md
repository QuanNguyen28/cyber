# V6 — Authenticated receive and rollback

## Change

Receive processing now works on a temporary state. Ratchet state is saved only after successful AES-GCM authentication.

## Verification and fix

The first tamper check rejected the modified header but reported state changed. Inspection found that first-receive setup was saved before the temporary copy was created. Moved first-receive initialization into the temporary path and reran the check: tampered header rejected; state unchanged; original message decrypted; replay rejected (`tamper-output.txt`).

Then ran discovery for the supplied suite: 18 tests passed in 1.022 seconds (`full-test-output.txt`).

## Evaluation

The observed tamper/replay cases and supplied tests pass. This is test evidence for this lab implementation, not an independent cryptographic audit.
