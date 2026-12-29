"""Run two messages with the current project2 client and its supplied helpers."""

import sys
from pathlib import Path

# Tìm thư viện và client trong project2/src.
sys.path.insert(0, str(Path(__file__).resolve().parent / "project2" / "src"))
from lib import generate_ecdsa, generate_eg, sign_with_ecdsa
from messenger import MessengerClient

def main():
    # CA ký chứng chỉ, gov có quyền đọc theo đề.
    ca = generate_ecdsa()
    gov = generate_eg()

    # Tạo Alice và Bob với bộ nhớ riêng.
    alice = MessengerClient(ca["public"], gov["public"])
    bob = MessengerClient(ca["public"], gov["public"])

    # Tạo danh tính và chứng chỉ chứa khóa công khai.
    alice_cert = alice.generate_certificate("alice")
    bob_cert = bob.generate_certificate("bob")

    # CA ký, hai client xác minh chứng chỉ của nhau.
    alice.receive_certificate(bob_cert, sign_with_ecdsa(ca["private"], str(bob_cert)))
    bob.receive_certificate(alice_cert, sign_with_ecdsa(ca["private"], str(alice_cert)))

    # Alice gửi lời chào, Bob trả lời.
    for sender, recipient, plaintext in [
        ("alice", "bob", "Hi Bob - this is Alice."),
        ("bob", "alice", "Hi Alice - I received your encrypted message."),
    ]:
        # Chọn đối tượng gửi và nhận ở lượt hiện tại.
        client = alice if sender == "alice" else bob
        peer = bob if sender == "alice" else alice

        # Mã hóa thành gói gồm header, bản mã và tag.
        packet = client.send_message(recipient, plaintext)

        # Bên nhận xác thực, giải mã rồi in nội dung.
        print(f"{sender} -> {recipient}: {peer.receive_message(sender, packet)}")

# Chạy main khi mở trực tiếp tệp này.
if __name__ == "__main__":
    main()
