# V7 · Delayed delivery and a bounded receive cache

The canonical source is [project2/src/messenger.py](../project2/src/messenger.py). V0 through V6 remain unchanged. This extension was developed with OpenAI Codex on 22 December 2026. The prompt in this directory is the working brief prepared during that session.

## Decision

E11 showed the V6 receiver rejected B if A was still missing, even though E06 passed both tests labelled extra credit. In test 17 the receiver gets 1, 2, 3. Test 18 delays message 2 across a reply, yet Bob still processes it before message 3. We retained the V6 commit-after-authentication rule and added a bounded map keyed by sender ratchet public key and message number. The client checks for a saved key before changing chains, uses pn to finish the previous chain, then n to advance the current one.

## Evidence

- E07 and E22 passed all 18 Stanford tests. E21 passed eight additional tests.
- E12 recovered B then A. E13 processed A1, a reply, A4, A2 and A3 across a chain boundary. E14 preserved a delayed key after an authentication failure. E19 repeated the first-message and DH transition rollback checks.
- E15 used an instance cap of two to exercise refusal and retry. E16 advanced through 32 newer messages before recovering A. E17 checked session isolation. E18 reproduced the sender order in question 3. E20 ran the classroom demo.
- [Commands and outputs](../evidence/A2/run-02/) are from run 02 at v7-final. The follow-up checked the exact passing IDs for each version. Only import order changed in the client after the first run. [Run 01](../evidence/A2/run-01/) remains available at v7.

## Limits

For each contact the live cache holds at most 1,000 outstanding keys across chains. The receiver refuses an overflow without committing changes. Permanently lost messages can occupy slots until the session ends. A successful late delivery frees its slot. The cost of copying the map depends on the outstanding count. Old used keys leave the active protocol state, but Python provides no guaranteed memory erasure. This lab assumes single-threaded clients, signed certificates and the supplied Python header representation.
