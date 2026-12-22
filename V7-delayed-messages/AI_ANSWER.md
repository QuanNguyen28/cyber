# P07 · OpenAI Codex · 2026-12-20

**Current answer to a new Codex working brief. This extension belongs to the December 22 session.**

## Answer

I kept V6 intact and implemented delayed delivery in project2/src/messenger.py. Before changing chains the receiver tries a saved key indexed by public key and message number. It saves missing keys through the previous chain length and then up to the new message index. The per-contact cap is 1,000. V7 recovered B before A and recovered A2 after A4. It passed 18 supplied tests and eight additional tests. A permanently missing packet can occupy a cache slot until the session ends.
