# V0 — Starter review

## Result

`generate_certificate()`, `receive_certificate()`, `send_message()`, and `receive_message()` all raise `NotImplementedError` in the supplied starter. Running the starter suite reported 18 setup errors, beginning at `generate_certificate()`.

## Evaluation / next step

The tests cannot reach messaging until identity/certificate setup exists. Next implement only local identity-key generation and the certificate output fields.
