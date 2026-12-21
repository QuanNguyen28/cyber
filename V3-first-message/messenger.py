###############################################################################
# Double Ratchet lab — certificate support and first-message path.
###############################################################################
from lib import (
    gen_random_salt, generate_eg, compute_dh, verify_with_ecdsa,
    hmac_to_aes_key, hmac_to_hmac_key, hkdf,
    encrypt_with_gcm, decrypt_with_gcm, gov_encryption_data_str,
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

    @staticmethod
    def _kdf_root(root_key: bytes, dh_secret: bytes):
        return hkdf(root_key, dh_secret, "DoubleRatchet")

    @staticmethod
    def _kdf_chain(chain_key: bytes):
        return (
            hmac_to_aes_key(chain_key, "message key"),
            hmac_to_hmac_key(chain_key, "chain key"),
        )

    def _initial_send_state(self, name: str):
        if self._identity is None or name not in self.certs:
            raise ValueError("Own identity and verified peer certificate are required")
        peer_public = self.certs[name]["public_key"]
        root0 = compute_dh(self._identity["private"], peer_public)
        ratchet = generate_eg()
        root, send_ck = self._kdf_root(
            root0, compute_dh(ratchet["private"], peer_public)
        )
        return {
            "rk": root,
            "ratchet_private": ratchet["private"],
            "ratchet_public": ratchet["public"],
            "remote_ratchet_public": peer_public,
            "send_ck": send_ck,
            "recv_ck": None,
            "Ns": 0,
            "Nr": 0,
            "PN": 0,
            "skipped": {},
        }

    def send_message(self, name: str, plaintext: str):
        if name not in self.conns:
            self.conns[name] = self._initial_send_state(name)
        state = self.conns[name]
        mk, next_ck = self._kdf_chain(state["send_ck"])
        receiver_iv = gen_random_salt()

        gov_pair = generate_eg()
        gov_secret = compute_dh(gov_pair["private"], self.gov_public_key)
        gov_key = hmac_to_aes_key(gov_secret, gov_encryption_data_str)
        iv_gov = gen_random_salt()

        header = {
            "ratchet_pub": state["ratchet_public"],
            "receiver_iv": receiver_iv,
            "v_gov": gov_pair["public"],
            "c_gov": encrypt_with_gcm(gov_key, mk, iv_gov),
            "iv_gov": iv_gov,
            "n": state["Ns"],
            "pn": state["PN"],
        }
        ciphertext = encrypt_with_gcm(mk, plaintext, receiver_iv, str(header))
        state["send_ck"] = next_ck
        state["Ns"] += 1
        return header, ciphertext

    def receive_message(self, name: str, message) -> str:
        if self._identity is None or name not in self.certs:
            raise ValueError("Own identity and verified peer certificate are required")
        header, ciphertext = message
        if name not in self.conns:
            peer_public = self.certs[name]["public_key"]
            self.conns[name] = {
                "rk": compute_dh(self._identity["private"], peer_public),
                "ratchet_private": self._identity["private"],
                "ratchet_public": self._identity["public"],
                "remote_ratchet_public": None,
                "send_ck": None,
                "recv_ck": None,
                "Ns": 0,
                "Nr": 0,
                "PN": 0,
                "skipped": {},
            }
        state = self.conns[name]
        remote_public = header["ratchet_pub"]
        state["remote_ratchet_public"] = remote_public
        dh_secret = compute_dh(state["ratchet_private"], remote_public)
        state["rk"], state["recv_ck"] = self._kdf_root(state["rk"], dh_secret)
        mk, next_recv_ck = self._kdf_chain(state["recv_ck"])
        plaintext = decrypt_with_gcm(
            mk, ciphertext, header["receiver_iv"], str(header)
        )
        state["recv_ck"] = next_recv_ck
        state["Nr"] += 1
        return plaintext
