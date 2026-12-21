# Prompt

Make receive processing transactional: run DH and symmetric-ratchet changes on a temporary copy, and store the copy only after AES-GCM verifies. Reject a repeated message counter. Test a modified header, confirm state is unchanged, retry the original message, check replay rejection, and run all supplied tests. Record failures and fixes accurately.
