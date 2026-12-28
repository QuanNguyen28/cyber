###############################################################################
# IT4010E / CS255 lab. The receiver accepts bounded delayed delivery.
###############################################################################
from lib import (
    compute_dh,
    decrypt_with_gcm,
    encrypt_with_gcm,
    gen_random_salt,
    generate_eg,
    gov_encryption_data_str,
    hkdf,
    hmac_to_aes_key,
    hmac_to_hmac_key,
    verify_with_ecdsa,
)


class MessengerClient:
    """One independent session per verified peer. Single-threaded lab API."""

    MAX_SKIP = 1000  # Total delayed message keys retained per peer across all chains.

    def __init__(self, cert_authority_public_key: bytes, gov_public_key: bytes):
        self.ca_public_key = cert_authority_public_key
        self.gov_public_key = gov_public_key
        self.conns = {}
        self.certs = {}
        self._identity = None

    def generate_certificate(self, username: str) -> dict:
        if not isinstance(username, str) or not username:
            raise ValueError("username must be a non-empty string")
        # A fresh identity starts a new set of sessions.
        self._identity = generate_eg()
        self.conns.clear()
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
        name = certificate["username"]
        prior = self.certs.get(name)
        if prior and prior["public_key"] != certificate["public_key"]:
            self.conns.pop(name, None)
        self.certs[name] = dict(certificate)

    @staticmethod
    def _kdf_root(root_key: bytes, dh_secret: bytes):
        return hkdf(root_key, dh_secret, "DoubleRatchet")

    @staticmethod
    def _kdf_chain(chain_key: bytes):
        return hmac_to_aes_key(chain_key, "message key"), hmac_to_hmac_key(
            chain_key, "chain key"
        )

    def _new_state(self, name: str, sending_first: bool):
        if self._identity is None or name not in self.certs:
            raise ValueError("Own identity and verified peer certificate are required")
        peer_public = self.certs[name]["public_key"]
        root = compute_dh(self._identity["private"], peer_public)
        if sending_first:
            local = generate_eg()
            root, send_ck = self._kdf_root(
                root, compute_dh(local["private"], peer_public)
            )
            return {
                "rk": root,
                "ratchet_private": local["private"],
                "ratchet_public": local["public"],
                "remote_ratchet_public": peer_public,
                "send_ck": send_ck,
                "recv_ck": None,
                "Ns": 0,
                "Nr": 0,
                "PN": 0,
                "skipped": {},
            }
        return {
            "rk": root,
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

    def _dh_ratchet(self, state, remote_public: bytes):
        state["PN"] = state["Ns"]
        state["Ns"] = 0
        state["Nr"] = 0
        state["remote_ratchet_public"] = remote_public
        recv_dh = compute_dh(state["ratchet_private"], remote_public)
        state["rk"], state["recv_ck"] = self._kdf_root(state["rk"], recv_dh)
        local = generate_eg()
        send_dh = compute_dh(local["private"], remote_public)
        state["rk"], state["send_ck"] = self._kdf_root(state["rk"], send_dh)
        state["ratchet_private"] = local["private"]
        state["ratchet_public"] = local["public"]

    def send_message(self, name: str, plaintext: str):
        state = self.conns.get(name)
        if state is None:
            state = self._new_state(name, True)
        if state["send_ck"] is None:
            raise ValueError("Sending chain not established")
        mk, next_ck = self._kdf_chain(state["send_ck"])
        receiver_iv = gen_random_salt()
        gov_pair = generate_eg()
        gov_key = hmac_to_aes_key(
            compute_dh(gov_pair["private"], self.gov_public_key),
            gov_encryption_data_str,
        )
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
        self.conns[name] = state
        return header, ciphertext

    def _skip_until(self, state, until):
        """Advance a candidate receive chain up to (but excluding) until."""
        gap = until - state["Nr"]
        if gap < 0:
            raise ValueError("Duplicate or stale message")
        if not gap:
            return
        if state["recv_ck"] is None:
            raise ValueError("Missing previous receiving chain")
        if gap > self.MAX_SKIP - len(state["skipped"]):
            raise ValueError("Too many outstanding message keys")
        while state["Nr"] < until:
            index = (state["remote_ratchet_public"], state["Nr"])
            key, state["recv_ck"] = self._kdf_chain(state["recv_ck"])
            state["skipped"][index] = key
            state["Nr"] += 1

    def _receive_key(self, state, remote, n, pn):
        # Delayed packets may belong to a retired chain. Try that key first.
        saved = state["skipped"].pop((remote, n), None)
        if saved is not None:
            return saved
        if remote != state["remote_ratchet_public"]:
            self._skip_until(state, pn)
            self._dh_ratchet(state, remote)
        self._skip_until(state, n)
        if state["recv_ck"] is None:
            raise ValueError("Missing receiving chain")
        mk, state["recv_ck"] = self._kdf_chain(state["recv_ck"])
        state["Nr"] += 1
        return mk

    def receive_message(
        self, name: str, message: tuple[dict, tuple[bytes, bytes]]
    ) -> str:
        """Authenticate the full header before committing any state changes."""
        header, ciphertext = message
        required = {"ratchet_pub", "n", "pn", "receiver_iv", "v_gov", "c_gov", "iv_gov"}
        if not isinstance(header, dict) or not required.issubset(header):
            raise ValueError("Incomplete message header")
        remote, n, pn = header["ratchet_pub"], header["n"], header["pn"]
        if not isinstance(remote, bytes) or not remote:
            raise ValueError("Invalid ratchet public key")
        if any(type(value) is not int or value < 0 for value in (n, pn)):
            raise ValueError("Invalid message counter")

        # Every other value in the state is immutable. Copy the nested key map
        # separately so a failed tag cannot consume a legitimate delayed key.
        old = self.conns.get(name)
        if old is None:
            trial = self._new_state(name, False)
        else:
            trial = {**old, "skipped": old["skipped"].copy()}
        mk = self._receive_key(trial, remote, n, pn)
        plaintext = decrypt_with_gcm(mk, ciphertext, header["receiver_iv"], str(header))
        self.conns[name] = trial
        return plaintext
