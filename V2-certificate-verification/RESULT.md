# V2 — Certificate verification

## Change

Added certificate field checks, CA-signature verification, and storage of verified certificates only.

## Verification

Supplied tests 01 (valid certificate import) and 06 (invalid signature rejected) passed: 2 tests total (`test-output.txt`).

## Evaluation / next step

The certificate lifecycle now passes its focused supplied tests. Next establish a first Alice-to-Bob encrypted message and the required government copy of its message key.
