# P03 · OpenAI Codex · 2026-12-20

**Fresh answer to the saved prompt. The original AI transcript is unavailable in this repository.**

## Answer

Start from the shared secret of the certificate keys. Alice generates a fresh ratchet pair and derives a sending chain. Bob starts with his certificate key and derives the matching receiving chain. Use separate HMAC labels for the message and next chain keys. Authenticate the full header with the payload and use separate fresh IVs for the two lab encryptions. Tests 03 and 05 confirm that Bob and the designated lab reader recover the same text. Check repeated sends next.
