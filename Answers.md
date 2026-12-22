# End-to-End Encrypted Chat
## IT4010E · Short answers

**Nguyễn Hoàng Quân and Bùi Nguyên Vũ**<br>
SoICT, Hanoi University of Science and Technology

### 1. What if the DH ratchet advances only every ten messages?

Against a passive observer who never obtains a key, confidentiality can still hold. Each message still needs a distinct key from the symmetric chain and a fresh IV for AES-GCM. Waiting longer to introduce a fresh DH secret can delay recovery after exposure. The ten-message policy is a hypothetical variation. Our client responds to changes in the peer’s ratchet public key.

### 2. What if the DH keys never change?

The symmetric chain can still protect earlier messages after exposure of the current chain key, assuming the client has discarded prior keys. That argument is narrower than full forward secrecy after disclosure of all long-term material. Without fresh independent DH input, a compromised chain cannot heal itself. The lab’s government key is a separate trust assumption.

### 3. What is the longest sending chain for each person?

Alice’s longest chain contains **two messages**. She sends messages 1 and 2 consecutively, then starts a new chain at message 4 after receiving Bob’s reply. Bob’s longest chain has **one message**. He sends messages 3 and 5 on separate chains. E18 records the chain identifiers 1, 1, 2, 3, 4 and zero-based counters 0, 1, 0, 0, 0.

### 4. Why is the locker code protected before message 4?

This is **forward secrecy** under the handout’s assumptions. Alice processed Bob’s message 3 before her device was compromised. The client has already advanced its receiving chain and discarded the consumed message key. The remaining state should not reveal that earlier key. This assumes the plaintext and any other copies have been removed, the government secret remains private, and message 3 was already delivered rather than pending.

### 5. Why is the government-access requirement controversial?

The access mechanism depends on clients complying with a specific protocol, so coverage outside that system is uncertain. A single long-lived government secret centralizes risk for ordinary users. Misuse or compromise could expose recorded conversations even when the participants have rotated their own keys. The additional recipient also creates governance, access-control and audit obligations. This mechanism is specific to the exercise.

### 6. How do ECDSA and RSA compare in the supplied driver?

| Median of five runs | ECDSA P-384 | RSA-PSS 4096 |
|---|---:|---:|
| Key generation | 0.84 ms | 1,452.65 ms |
| Signing | 1.41 ms | 4.28 ms |
| Verification | 1.65 ms | 0.49 ms |
| Signature size | 96 bytes | 512 bytes |

Here ECDSA generated keys and signed faster, and produced shorter signatures. RSA verified faster. E23 executed the unchanged Stanford driver in five fresh Python processes on Darwin arm64 with Python 3.13.13 and PyCryptodome 3.20.0. The ECDSA helper imports encoded keys and uses SHA-384. RSA uses live key objects with SHA-256 and reuses its hash for verification. Timings therefore reflect this driver and machine. These measurements do not establish a universal ranking or equal security levels.

## Sources and disclosure

- IT4010E lab, sections 2–5 and the five-message locker example. See docs/Lab-Double-Ratchet-Chat (1).pdf.
- [Stanford CS255, Assignment 2, Winter 2026](https://securitylab.github.io/cs255-winter26/hw/proj2.pdf), sections 2 and 7.
- [Signal Double Ratchet, revision 4](https://signal.org/docs/specifications/doubleratchet/), sections 2, 3, 8.1 and 8.2.
- [Conversation trace](evidence/A2/run-02/E18.txt) and [benchmark output](evidence/A2/run-02/E23.txt). OpenAI Codex assisted with the implementation, reruns and drafting these explanations.
