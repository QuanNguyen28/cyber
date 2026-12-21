# V3 — First encrypted message

## Change

Added initial session state, one Alice-to-Bob encrypted message, header authentication, and the per-message government key copy.

## Verification

Supplied test 03 (Bob decrypts Alice's message) and test 05 (government decrypts it) passed: 2 tests (`test-output.txt`).

## Evaluation / next step

The first message and both decrypt paths work in these tests. Next advance the sending and receiving chain keys so multiple consecutive messages use separate message keys.
