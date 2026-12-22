"""Additional functional tests for the local lab client. No external services."""

import copy
import sys
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / "project2/src"), str(root / "project2/tests")]
import test_messenger as original
from lib import sign_with_ecdsa
from messenger import MessengerClient


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.env = original.TestFramework()
        self.env.setUp()
        self.a, self.b = self.env.alice, self.env.bob
        self.trust(self.a, self.env.bob_cert)
        self.trust(self.b, self.env.alice_cert)

    def trust(self, client, cert):
        sig = sign_with_ecdsa(self.env.ca_key_pair["private"], str(cert))
        client.receive_certificate(cert, sig)

    def send(self, text):
        return self.a.send_message("bob", text)

    def read(self, packet):
        return self.b.receive_message("alice", packet)

    def refused(self, packet):
        before = copy.deepcopy(self.b.conns)
        with self.assertRaises(ValueError):
            self.read(packet)
        self.assertEqual(before, self.b.conns)

    def test_tag_failure_on_new_and_pending_messages(self):
        first, second = self.send("one"), self.send("two")
        for p in [second, first]:
            h, (data, tag) = p
            self.refused((h, (data, bytes([tag[0] ^ 1]) + tag[1:])))
            self.assertEqual(self.read(p), "two" if p is second else "one")
            self.refused(p)

    def test_invalid_numbers_and_incomplete_headers(self):
        h, c = self.send("test")
        for name in ("n", "pn"):
            for n in (-1, False, "0", None, 0.0):
                self.refused(({**h, name: n}, c))
        for name in h:
            self.refused(({k: v for k, v in h.items() if k != name}, c))
        self.assertEqual(self.read((h, c)), "test")

    def test_out_of_order_across_reply_and_chain_index_collision(self):
        p, q = self.send("first"), self.send("old n=1")
        self.assertEqual(self.read(p), "first")
        self.assertEqual(
            self.a.receive_message("bob", self.b.send_message("alice", "reply")),
            "reply",
        )
        r, s, t = self.send("new n=0"), self.send("new n=1"), self.send("new n=2")
        self.assertEqual(self.read(t), "new n=2")
        self.assertEqual(len(self.b.conns["alice"]["skipped"]), 3)
        for m, expected in [(q, "old n=1"), (s, "new n=1"), (r, "new n=0")]:
            self.assertEqual(self.read(m), expected)
            self.refused(m)
        self.assertEqual(self.b.conns["alice"]["skipped"], {})

    def test_cache_limit_combines_two_chains(self):
        self.b.MAX_SKIP = 1
        p, q = self.send("first"), self.send("old late")
        self.read(p)
        self.a.receive_message("bob", self.b.send_message("alice", "ok"))
        r, s = self.send("new late"), self.send("new")
        self.refused(s)
        self.read(q)
        self.assertEqual(self.read(s), "new")
        self.assertEqual(self.read(r), "new late")

    def test_delayed_packets_in_independent_sessions(self):
        c = self.env.claire
        self.trust(self.b, c.generate_certificate("claire"))
        self.trust(c, self.env.bob_cert)
        pairs = {
            who: [client.send_message("bob", who + str(i)) for i in range(3)]
            for who, client in [("alice", self.a), ("claire", c)]
        }
        for i in [2, 0, 1]:
            for who in ["claire", "alice"]:
                self.assertEqual(
                    self.b.receive_message(who, pairs[who][i]), who + str(i)
                )

    def test_certificate_refresh_and_replacement(self):
        self.read(self.send("one"))
        before = copy.deepcopy(self.b.conns)
        self.trust(self.b, self.env.alice_cert)
        self.assertEqual(self.b.conns, before)
        new = self.a.generate_certificate("alice")
        self.assertEqual(self.a.conns, {})
        with self.assertRaises(ValueError):
            self.b.receive_certificate(new, b"invalid")
        self.assertEqual(self.b.conns, before)
        self.trust(self.b, new)
        self.assertNotIn("alice", self.b.conns)
        self.assertEqual(self.read(self.send("after rotation")), "after rotation")

    def test_gov_and_recipient_agree_after_reordering(self):
        packets = [self.send(s) for s in ("Chào Vũ", "Chào Quân", "")]
        for packet in reversed(packets):
            text = original.gov_decrypt(self.env.gov_key_pair["private"], packet)
            self.assertEqual(text, self.read(packet))

    def test_unverified_peer(self):
        fresh = MessengerClient(
            self.env.ca_key_pair["public"], self.env.gov_key_pair["public"]
        )
        fresh.generate_certificate("alex")
        with self.assertRaises(ValueError):
            fresh.send_message("bob", "hi")
        self.assertEqual(fresh.conns, {})


if __name__ == "__main__":
    unittest.main()
