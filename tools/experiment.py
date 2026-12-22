"""Repeat one isolated lab experiment. Invoke from the repository root."""

import argparse
import contextlib
import copy
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "case",
    choices=[
        "suite",
        "identity",
        "rollback",
        "order",
        "cross",
        "bound",
        "trace",
        "delayed",
        "peers",
        "loss",
    ],
)
parser.add_argument("version", choices=["v" + str(i) for i in range(8)])
args = parser.parse_args()
src = ROOT / "project2/src"
target = src if args.version == "v7" else next(ROOT.glob(args.version.upper() + "-*"))
sys.path[:0] = [str(target), str(src), str(ROOT / "project2/tests")]
import messenger
from test_messenger import TestFramework, sign_with_ecdsa

if Path(messenger.__file__).resolve() != target / "messenger.py":
    raise RuntimeError("Wrong snapshot")
if not __debug__:
    raise RuntimeError("These checks require Python assertions enabled")


def suite():
    """Capture unittest outcomes directly. Suppress the test methods' print chatter."""
    group = unittest.defaultTestLoader.loadTestsFromTestCase(TestFramework)
    names = [test.id() for test in group]
    result = unittest.TestResult()
    with contextlib.redirect_stdout(io.StringIO()):
        group.run(result)
    if result.testsRun != 18 or result.skipped or result.unexpectedSuccesses:
        raise RuntimeError("Unexpected test discovery or skips")
    errors = {test.id(): detail for test, detail in result.errors + result.failures}
    passed = [int(t.split("test_")[-1][:2]) for t in names if t not in errors]
    req = sum(i <= 16 for i in passed)
    print(
        f"{args.version.upper()}  required {req}/16  extra {len(passed) - req}/2  total {len(passed)}/18"
    )
    print("Passed IDs:", " ".join(f"{n:02d}" for n in passed) or "none")
    if errors:
        print("First error:", next(iter(errors.values())).strip().splitlines()[-1])
    return int(not result.wasSuccessful())


def pair():
    lab = TestFramework()
    lab.setUp()
    for client, cert in [(lab.alice, lab.bob_cert), (lab.bob, lab.alice_cert)]:
        client.receive_certificate(
            cert, sign_with_ecdsa(lab.ca_key_pair["private"], str(cert))
        )
    return lab.alice, lab.bob


def send(a, text):
    return a.send_message("bob", text)


def read(b, packet):
    return b.receive_message("alice", packet)


def reject(b, pkt):
    try:
        read(b, pkt)
    except ValueError as err:
        return str(err)
    raise AssertionError("Expected a rejected packet")


def altered(packet):
    header, ct = copy.deepcopy(packet)
    iv = header["iv_gov"]
    header["iv_gov"] = bytes([iv[0] ^ 1]) + iv[1:]
    return header, ct


def reply(b, a):
    assert a.receive_message("bob", b.send_message("alice", "reply")) == "reply"


def identity():
    lab = TestFramework()
    lab.setUp()
    assert lab.alice_cert["username"] == "alice"
    assert isinstance(lab.alice_cert["public_key"], bytes)
    assert lab.alice._identity["private"] and "private" not in lab.alice_cert
    print("PASS  alice / public bytes / private key stays local")


def rollback():
    a, b = pair()
    for stage in ["first", "after reply"]:
        pkt = send(a, "hello")
        snapshot = copy.deepcopy(b.conns)
        rejection = reject(b, altered(pkt))
        unchanged = b.conns == snapshot
        original = read(b, pkt)
        assert original == "hello"
        reject(b, pkt)
        print(
            f"{stage}: {rejection}  unchanged={unchanged}  retry={original}  replay rejected"
        )
        assert unchanged == (args.version != "v5")
        if stage == "first":
            reply(b, a)


def order():
    a, b = pair()
    first, second = send(a, "A"), send(a, "B")
    if args.version == "v6":
        print("B before A:", reject(b, second))
        assert read(b, first) == "A"
        print("A still decrypts")
        return
    assert read(b, second) == "B"
    keys = b.conns["alice"]["skipped"]
    assert len(keys) == 1
    assert read(b, first) == "A"
    assert not b.conns["alice"]["skipped"]
    reject(b, first)
    print("Delivered B, A  |  recovered B, A  |  saved keys 1 -> 0  |  replay rejected")


def cross():
    a, b = pair()
    assert read(b, send(a, "A1")) == "A1"
    old = send(a, "A2")
    reply(b, a)
    new0, new1 = send(a, "A3"), send(a, "A4")
    assert old[0]["ratchet_pub"] != new1[0]["ratchet_pub"]
    assert (new1[0]["pn"], new1[0]["n"]) == (2, 1)
    assert read(b, new1) == "A4"
    assert len(b.conns["alice"]["skipped"]) == 2
    assert read(b, old) == "A2" and read(b, new0) == "A3"
    assert not b.conns["alice"]["skipped"]
    reject(b, old)
    reply(b, a)
    print("A1, reply, A4, A2, A3  |  pn=2  n=1  |  saved keys 2 -> 0  |  reply OK")


def delayed():
    a, b = pair()
    late = send(a, "late")
    assert read(b, send(a, "on time")) == "on time"
    saved = copy.deepcopy(b.conns)
    reject(b, altered(late))
    assert saved == b.conns
    assert read(b, late) == "late"
    reject(b, late)
    print(
        "Bad delayed header rejected  |  state unchanged  |  original OK  |  replay rejected"
    )


def bound():
    a, b = pair()
    b.MAX_SKIP = 2
    seq = [send(a, str(i)) for i in range(5)]
    assert read(b, seq[2]) == "2"
    assert len(b.conns["alice"]["skipped"]) == 2
    snap = copy.deepcopy(b.conns)
    assert "Too many" in reject(b, seq[4])
    assert snap == b.conns
    assert [read(b, seq[i]) for i in (0, 4, 1, 3)] == ["0", "4", "1", "3"]
    assert not b.conns["alice"]["skipped"]
    print("Test cap 2  |  third pending key refused  |  state unchanged  |  retry OK")


def trace():
    a, b = pair()
    labels = {}
    for i, (x, y, who, peer) in enumerate(
        [(a, b, "alice", "bob")] * 2
        + [(b, a, "bob", "alice"), (a, b, "alice", "bob"), (b, a, "bob", "alice")],
        1,
    ):
        packet = x.send_message(peer, str(i))
        h = packet[0]
        assert y.receive_message(who, packet) == str(i)
        alias = labels.setdefault(h["ratchet_pub"], len(labels) + 1)
        print(f"{i}  {who:5s} to {peer:5s}  chain {alias}  n={h['n']}  pn={h['pn']}")


def peers():
    a, b = pair()
    x, y = pair()
    # A separate CA/session also provides an independent wrong-recipient check.
    p = send(a, "alice to bob")
    old = copy.deepcopy(y.conns)
    reject(y, p)
    assert old == y.conns
    assert read(b, p) == "alice to bob"
    assert read(y, send(x, "separate session")) == "separate session"
    print("Foreign packet refused  |  state unchanged  |  both sessions still work")


def loss():
    a, b = pair()
    late = send(a, "A")
    for i in range(32):
        assert read(b, send(a, str(i))) == str(i)
        assert len(b.conns["alice"]["skipped"]) == 1
    assert read(b, late) == "A"
    print("32 later packets delivered  |  one outstanding key  |  delayed A recovered")


if __name__ == "__main__":
    raise SystemExit(globals()[args.case]())
