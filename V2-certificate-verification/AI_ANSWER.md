# P02 · OpenAI Codex · 2026-12-22

**Fresh answer to the saved prompt. The original AI transcript is unavailable in this repository.**

## Answer

Validate the certificate fields first, then call verify_with_ecdsa with the trusted CA key, str(certificate) and the supplied signature. A failed check raises ValueError with the text “Tampering detected!” to match test 06. Copy the certificate into self.certs only after success. Tests 01, 06 and 11 pass. The missing send and receive paths account for the remaining errors.
