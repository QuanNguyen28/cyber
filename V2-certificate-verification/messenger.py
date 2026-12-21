###############################################################################
# CS 255 starter with certificate generation and certificate verification.
###############################################################################
from lib import (
    gen_random_salt,
    generate_eg,
    compute_dh,
    verify_with_ecdsa,
    hmac_to_aes_key,
    hmac_to_hmac_key,
    hkdf,
    encrypt_with_gcm,
    decrypt_with_gcm,
    gov_encryption_data_str,
)

class MessengerClient:
    def __init__(self, cert_authority_public_key: bytes, gov_public_key: bytes):
        self.ca_public_key = cert_authority_public_key
        self.gov_public_key = gov_public_key
        self.conns = {}
        self.certs = {}
        self._identity = None

    def generate_certificate(self, username: str) -> dict:
        if not isinstance(username, str) or not username:
            raise ValueError("username must be a non-empty string")
        self._identity = generate_eg()
        return {"username": username, "public_key": self._identity["public"]}

    def receive_certificate(self, certificate: dict, signature: bytes) -> None:
        if (
            not isinstance(certificate, dict)
            or not isinstance(certificate.get("username"), str)
            or not certificate.get("username")
            or not isinstance(certificate.get("public_key"), bytes)
            or not isinstance(signature, bytes)
        ):
            raise ValueError("Tampering detected!")
        try:
            valid = verify_with_ecdsa(self.ca_public_key, str(certificate), signature)
        except Exception as exc:
            raise ValueError("Tampering detected!") from exc
        if not valid:
            raise ValueError("Tampering detected!")
        self.certs[certificate["username"]] = dict(certificate)

    def send_message(self, name: str, plaintext: str):
        raise NotImplementedError("not implemented!")

    def receive_message(self, name: str, message):
        raise NotImplementedError("not implemented!")
