# Prompt

When a received header contains a new peer ratchet public key, derive the receiving chain using the current local ratchet private key, then generate a new local ratchet pair and derive a sending chain. Track the current and previous sending-chain lengths in the header as `n` and `pn`. Focus on in-order two-way conversations. Run the conversation and infrequent-response tests.
