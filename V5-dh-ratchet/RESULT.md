# V5 — DH ratchet

## Change

Added processing for a new peer ratchet key, new receive/send chains, and `n`/`pn` counters.

## Verification

The supplied conversation and infrequent-response tests passed: 2 tests (`test-output.txt`).

## Evaluation / next step

In-order two-way flows passed those tests. Review showed receive operations could mutate saved state before authentication completed, so a tampered first message could leave altered state. Next move receive work onto a temporary state copy and only save it after successful GCM verification; test rejection, rollback, replay, and the full suite.
