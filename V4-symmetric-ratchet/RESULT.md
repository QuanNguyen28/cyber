# V4 — Symmetric ratchet

## Change

Each message derives a one-use message key and a next chain key; successful send/receive advances the corresponding chain.

## Verification

The supplied repeated-send test and first-message receive test passed: 2 tests (`test-output.txt`).

## Evaluation / next step

The tested one-way stream works. A reply requires deriving new chains from a DH ratchet step. Next add that transition and test two-way conversations.
