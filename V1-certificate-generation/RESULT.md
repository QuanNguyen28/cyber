# V1 — Certificate generation

## Change

Implemented client identity-key generation and certificate creation; certificate reception and messaging remain unimplemented in this snapshot.

## Verification

A direct check passed: username is `alice`, the public key is bytes, and a private identity key remains on the client (`direct-check.txt`). Supplied test 01 fails later at `receive_certificate()` because V1 intentionally does not implement that next step (`test-output.txt`).

## Evaluation / next step

The supplied test combines certificate creation and reception, so it cannot isolate this V1 change. Next implement CA signature verification and run tests 01 and 06.
