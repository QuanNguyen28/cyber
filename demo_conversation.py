"""Run two messages with the current project2 client and its supplied helpers."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "project2" / "src"))
from lib import generate_ecdsa, generate_eg, sign_with_ecdsa
from messenger import MessengerClient


def main():
    ca = generate_ecdsa()
    gov = generate_eg()
    alice = MessengerClient(ca["public"], gov["public"])
    bob = MessengerClient(ca["public"], gov["public"])
    alice_cert = alice.generate_certificate("alice")
    bob_cert = bob.generate_certificate("bob")
    alice.receive_certificate(bob_cert, sign_with_ecdsa(ca["private"], str(bob_cert)))
    bob.receive_certificate(alice_cert, sign_with_ecdsa(ca["private"], str(alice_cert)))

    for sender, recipient, plaintext in [
        ("alice", "bob", "Hi Bob - this is Alice."),
        ("bob", "alice", "Hi Alice - I received your encrypted message."),
    ]:
        client = alice if sender == "alice" else bob
        peer = bob if sender == "alice" else alice
        packet = client.send_message(recipient, plaintext)
        print(f"{sender} -> {recipient}: {peer.receive_message(sender, packet)}")


if __name__ == "__main__":
    main()
