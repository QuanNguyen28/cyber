# Lab reconstruction — incremental checkpoints

Every version below is a real code snapshot and must be tested before continuing.

- V0: original starter, baseline failure.
- V1: identity key generation and certificate output.
- V2: trusted CA signature verification and storage.
- V3: first session / sender-to-receiver message, including government key copy.
- V4: symmetric chain evolution over multiple sends.
- V5: DH ratchet and two-way conversation.
- V6: tampering/replay rejection and full test suite.

Each version folder stores `messenger.py`, `PROMPT.md`, and `RESULT.md`. Prompts are small task-specific instructions; result files report actual tests and next steps. V6 is the final implementation. `demo_conversation.py` runs a simple two-message Alice/Bob exchange using `V6-transactional-authentication/messenger.py`; `demo-output.txt` is one captured successful run. The supplied tests are still the main verification.
