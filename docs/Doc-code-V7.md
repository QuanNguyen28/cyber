# Đọc hiểu mã Python của dự án Double Ratchet V7

Tài liệu tự học tiếng Việt do Codex biên soạn cho IT4010E. Học lần lượt với mã nguồn trong thư mục cyber. Dòng được đếm từ 1, kể cả chú thích và dòng trống. Các ký hiệu X, Y, Z, W và R0…R4 chỉ là tên thay cho giá trị khóa trong ví dụ.

**Lộ trình**  
01–04 làm quen với Python và chứng chỉ. 05–13 đọc toàn bộ V7. 14–16 đọc thư viện. 17–21 nối bài test, các phiên bản và log thí nghiệm. 22 thực hành gỡ lỗi.

Trong repo, mở [bản V7](../V7-delayed-messages/messenger.py) để đối chiếu. Demo dùng bản giống hệt ở `project2/src/messenger.py` lúc biên soạn. Các tệp Stanford trong `project2/` và bản HTML trong `output/` được bỏ qua theo .gitignore. Nếu mới clone, giải nén bộ khung Stanford để có `project2/src/lib.py` và `project2/tests/test_messenger.py`. Trong bộ khung mới, chép bản V7 vào `project2/src/messenger.py` rồi cài thư viện theo [README](../README.md).

## Mục lục

1. [Chạy chương trình từ đâu?](#bai-1)
2. [Đọc Python qua cấu trúc một gói tin](#bai-2)
3. [Bộ nhớ của một người dùng](#bai-3)
4. [Chứng chỉ từ lúc tạo đến lúc thay](#bai-4)
5. [Hai loại bước dẫn xuất khóa](#bai-5)
6. [Khởi tạo phiên ở hai đầu](#bai-6)
7. [Hai lượt DH khi Bob nhận X](#bai-7)
8. [Alice tạo gói và tiến một bước](#bai-8)
9. [Bob mở gói theo thứ tự nào?](#bai-9)
10. [_receive_key chọn một trong ba đường](#bai-10)
11. [_skip_until và bài toán lệch một đơn vị](#bai-11)
12. [Tận mắt thấy vì sao phải sao chép hai lớp](#bai-12)
13. [Giải trọn A4 đến trước A2 và A3](#bai-13)
14. [Bên trong lib.py, từ chữ tới chữ ký](#bai-14)
15. [Bên trong lib.py, đường đi của khóa](#bai-15)
16. [GCM và hai người có quyền mở gói](#bai-16)
17. [Đọc 18 test gốc theo hành vi](#bai-17)
18. [Tám test bổ sung đo điều gì?](#bai-18)
19. [Từ V0 đến V7 và cách nạp đúng bản](#bai-19)
20. [Đọc mọi nhánh của experiment.py](#bai-20)
21. [Từ lệnh chạy đến kết quả ghi trong log](#bai-21)
22. [Tự đặt điểm dừng trong VS Code](#bai-22)

<a id="bai-1"></a>

## 01. Chạy chương trình từ đâu?

Một lần gửi tin đi qua nhiều tệp. Bắt đầu ở nơi gọi hàm sẽ giúp bạn biết vì sao hàm nhận những tham số đó. Đọc xong mỗi khối, thử tự nói ba điều. Ai gọi hàm? Hàm tạo ra gì? Cái gì còn tồn tại sau khi hàm trả về?

### Cửa vào của chương trình

[demo_conversation.py · dòng 31–32](../demo_conversation.py#L31-L32)

~~~python
if __name__ == "__main__":
    main()
~~~

Khi bạn gõ python `demo_conversation.py`, Python đọc tệp từ trên xuống. Nó thực hiện các lệnh import, ghi nhớ cách chạy main khi gặp def, rồi mới gọi `main()` ở cuối tệp. Khi tệp này được import từ nơi khác, điều kiện `__name__` thường sẽ sai và demo không tự chạy.

### Python chọn messenger.py nào?

[demo_conversation.py · dòng 1–10](../demo_conversation.py#L1-L10)

`__file__` là đường dẫn của tệp demo. `resolve()` tạo đường dẫn tuyệt đối, parent lấy thư mục chứa tệp. Dấu / của Path ghép các phần của đường dẫn. insert(0, ...) đặt project2/src lên đầu danh sách tìm module. Vì vậy sửa riêng bản trong V7-delayed-messages sẽ chưa làm demo thay đổi.

Hai bản `messenger.py` khớp từng byte khi biên soạn. Thư mục V7 là bản lưu để đọc. project2/src là bản demo và thí nghiệm v7 nạp trên máy này. Có thể kiểm tra bằng cách in `messenger.__file__` sau import messenger.

### Dựng phòng học giả lập

[demo_conversation.py · dòng 11–19](../demo_conversation.py#L11-L19)

~~~python
def main():
    ca = generate_ecdsa()
    gov = generate_eg()
    alice = MessengerClient(ca["public"], gov["public"])
    bob = MessengerClient(ca["public"], gov["public"])
    alice_cert = alice.generate_certificate("alice")
    bob_cert = bob.generate_certificate("bob")
    alice.receive_certificate(bob_cert, sign_with_ecdsa(ca["private"], str(bob_cert)))
    bob.receive_certificate(alice_cert, sign_with_ecdsa(ca["private"], str(alice_cert)))
~~~

ca cầm cặp khóa ký chứng chỉ. gov cầm cặp khóa dùng cho quyền đọc riêng mà đề yêu cầu. alice và bob là hai đối tượng trong cùng một tiến trình Python. Chúng chỉ nhận hai khóa công khai khi được tạo. Khóa riêng của CA và gov nằm trong phần dựng demo.

Dòng 16–17 tạo chứng chỉ chưa ký. Python tính lời gọi `sign_with_ecdsa` bên trong trước, rồi truyền kết quả vào `receive_certificate` ở ngoài. Alice nhận chứng chỉ của Bob và Bob nhận chứng chỉ của Alice.

### Máy chuyển tin chỉ là một biến

[demo_conversation.py · dòng 20–28](../demo_conversation.py#L20-L28)

~~~python
    for sender, recipient, plaintext in [
        ("alice", "bob", "Hi Bob - this is Alice."),
        ("bob", "alice", "Hi Alice - I received your encrypted message."),
    ]:
        client = alice if sender == "alice" else bob
        peer = bob if sender == "alice" else alice
        packet = client.send_message(recipient, plaintext)
        print(f"{sender} -> {recipient}: {peer.receive_message(sender, packet)}")
~~~

Mỗi phần tử của danh sách có ba giá trị. Vòng for gán lần lượt chúng vào sender, recipient, plaintext. Lần đầu client là alice, peer là bob. Ở lượt sau, hai người đổi vai. Biểu thức x if điều_kiện else y chọn đúng một đối tượng.

Dòng 27 tạo packet. Dòng 28 gọi hàm nhận ngay trong dấu ngoặc nhọn của chuỗi f trước khi print in kết quả. Nếu hàm nhận báo lỗi, dòng chào tương ứng sẽ chưa được in. Không có socket, cơ sở dữ liệu hay giao diện chat nào chạy ngầm.

**Tự trả lời**  
Ở lượt Bob trả lời, tên nào đi vào send_message và tên nào đi vào receive_message?

<details>
<summary>Đối chiếu lời giải</summary>

Bob gửi cho "alice". Alice gọi receive_message("bob", packet). Mỗi máy dùng tên đối tác để tra phiên cục bộ của mình.

</details>

<a id="bai-2"></a>

## 02. Đọc Python qua cấu trúc một gói tin

### Dịch một lời gọi ra tiếng Việt

[V7-delayed-messages/messenger.py · dòng 117–120](../V7-delayed-messages/messenger.py#L117-L120)

~~~python
    def send_message(self, name: str, plaintext: str):
        state = self.conns.get(name)
        if state is None:
            state = self._new_state(name, True)
~~~

Khi viết `alice.send_message`("bob", "Chào"), Python gắn self với alice, name với "bob" và plaintext với "Chào". Có ba tên trong định nghĩa dù người dùng chỉ truyền hai đối số. Dấu : str mô tả kiểu mong đợi. Python không tự kiểm tra chú thích kiểu khi gọi hàm.

`self.conns` là một từ điển. Khác với conns[name] vốn báo KeyError khi thiếu, `conns.get`(name) trả về None theo mặc định. None biểu diễn chưa có phiên. Nếu thiếu, chương trình gọi `_new_state` rồi chạy tiếp ngay dưới lời gọi đó.

### Một hàm trả về hai thứ

[V7-delayed-messages/messenger.py · dòng 140–144](../V7-delayed-messages/messenger.py#L140-L144)

~~~python
        ciphertext = encrypt_with_gcm(mk, plaintext, receiver_iv, str(header))
        state["send_ck"] = next_ck
        state["Ns"] += 1
        self.conns[name] = state
        return header, ciphertext
~~~

return header, ciphertext đóng gói hai giá trị thành một tuple. Riêng ciphertext cũng là tuple do hàm thư viện trả về. Cấu trúc thực tế là (header, (`dữ_liệu_mã_hóa`, tag)). header là từ điển có các trường tra theo tên. Gói này tồn tại trong bộ nhớ Python.

### Tháo gói theo đúng hình dạng

[V7-delayed-messages/messenger.py · dòng 178–183](../V7-delayed-messages/messenger.py#L178-L183)

~~~python
    def receive_message(
        self, name: str, message: tuple[dict, tuple[bytes, bytes]]
    ) -> str:
        """Authenticate the full header before committing any state changes."""
        header, ciphertext = message
        required = {"ratchet_pub", "n", "pn", "receiver_iv", "v_gov", "c_gov", "iv_gov"}
~~~

Dòng 179 dùng chú thích tuple[dict, tuple[bytes, bytes]]. Dòng 182 tách đúng hai phần ngoài cùng. Viết tiếp data, tag = ciphertext sẽ tách hai phần bên trong. bytes là dãy byte, còn str là chữ Unicode. Hai kiểu này cần cách xử lý khác nhau.

Nếu gặp dấu ngoặc nhiều lớp, hãy thử đọc packet[0]["n"] là chỉ số của tin, packet[1][0] là phần dữ liệu đã mã hóa và packet[1][1] là tag dùng để kiểm tra. Số 0 trong packet[0] chọn phần tử đầu tiên của tuple. Nó không liên quan đến số thứ tự của tin.

**Tự trả lời**  
Tại sao không thể viết header, data, tag = packet?

<details>
<summary>Đối chiếu lời giải</summary>

Bên ngoài chỉ có hai phần tử. Viết header, (data, tag) = packet để Python tách đúng cả hai lớp.

</details>

<a id="bai-3"></a>

## 03. Bộ nhớ của một người dùng

### Phần việc của thư viện

[V7-delayed-messages/messenger.py · dòng 1–15](../V7-delayed-messages/messenger.py#L1-L15)

~~~python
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
~~~

Các dòng bắt đầu bằng # là chú thích. from lib import (...) đưa các tên hàm vào tệp hiện tại. Khi đọc `compute_dh`(...) hãy tìm định nghĩa ở `lib.py`. V7 chịu trách nhiệm chọn khóa nào, vào thời điểm nào và khi nào được giữ kết quả.

### Một lớp, nhiều người dùng

[V7-delayed-messages/messenger.py · dòng 16–22](../V7-delayed-messages/messenger.py#L16-L22)

~~~python
class MessengerClient:
    """One independent session per verified peer. Single-threaded lab API."""

    MAX_SKIP = 1000  # Total delayed message keys retained per peer across all chains.
~~~

class là bản mô tả cách tạo và vận hành một loại đối tượng. Dòng trong ba dấu nháy là lời mô tả để người đọc tra cứu. Mỗi client có thể nói chuyện với nhiều người. Các thao tác trong lab được gọi lần lượt trên một luồng.

`MAX_SKIP` là thuộc tính của lớp. Mỗi phiên được phép giữ tối đa 1.000 khóa chờ cộng dồn trên các chuỗi của một đối tác. Viết `b.MAX_SKIP` = 2 tạo một giá trị riêng trên đối tượng b để thử nhanh mà không sửa hằng mặc định cho tất cả mọi người.

### __init__ chạy khi khởi tạo

[V7-delayed-messages/messenger.py · dòng 23–28](../V7-delayed-messages/messenger.py#L23-L28)

~~~python
    def __init__(self, cert_authority_public_key: bytes, gov_public_key: bytes):
        self.ca_public_key = cert_authority_public_key
        self.gov_public_key = gov_public_key
        self.conns = {}
        self.certs = {}
        self._identity = None
~~~

Dòng 24–25 giữ hai khóa công khai. Dòng 26 tạo conns dành cho những cuộc trò chuyện có trạng thái. Dòng 27 tạo certs để tra chứng chỉ đã xác minh của từng đối tác. Dòng 28 chưa tạo danh tính riêng. Mỗi lần tạo client, hai dấu {} tạo ra hai từ điển mới cho riêng client ấy.

Trước tin đầu, `bob.certs` có thể đã có "alice" nhưng `bob.conns` vẫn rỗng. Sau khi Bob mở được một gói từ Alice, `bob.conns["alice"]` là một từ điển nữa. Vì thế `bob.conns["alice"]["Nr"]` là hai lần tra liên tiếp.

**Tự trả lời**  
Nếu Bob nói chuyện với Alice và Claire thì cần tạo mấy đối tượng Bob?

<details>
<summary>Đối chiếu lời giải</summary>

Một. Bob có hai mục trong conns, mỗi mục mang bộ đếm và kho khóa chờ riêng.

</details>

<a id="bai-4"></a>

## 04. Chứng chỉ từ lúc tạo đến lúc thay

### generate_certificate

[V7-delayed-messages/messenger.py · dòng 29–36](../V7-delayed-messages/messenger.py#L29-L36)

~~~python
    def generate_certificate(self, username: str) -> dict:
        if not isinstance(username, str) or not username:
            raise ValueError("username must be a non-empty string")
        # A fresh identity starts a new set of sessions.
        self._identity = generate_eg()
        self.conns.clear()
        return {"username": username, "public_key": self._identity["public"]}
~~~

Dòng 31 kiểm tra kiểu và chuỗi rỗng. or dừng ngay khi vế đầu đã đúng. Một chuỗi chỉ chứa khoảng trắng vẫn là chuỗi không rỗng theo phép kiểm tra này. raise kết thúc luồng bình thường bằng ngoại lệ.

`generate_eg` tạo cặp khóa danh tính. `self._identity` giữ cả hai phần. Dấu gạch dưới đầu tên thể hiện ý định dùng nội bộ trong Python. `clear()` xóa mọi phiên hiện có trên máy này vì chúng gắn với danh tính cũ. Bảng certs của đối tác vẫn còn. Hàm trả về tên và khóa công khai để CA ký.

### receive_certificate kiểm tra hình dạng

[V7-delayed-messages/messenger.py · dòng 37–46](../V7-delayed-messages/messenger.py#L37-L46)

~~~python
    def receive_certificate(self, certificate: dict, signature: bytes) -> None:
        if (
            not isinstance(certificate, dict)
            or not isinstance(certificate.get("username"), str)
            or not certificate.get("username")
            or not isinstance(certificate.get("public_key"), bytes)
            or not isinstance(signature, bytes)
        ):
            raise ValueError("Tampering detected!")
~~~

Nếu đối số đầu không phải dict, Python dừng chuỗi or trước khi gọi .get. Nếu đúng là dict, chương trình kiểm tra tên, khóa công khai và chữ ký. Đúng kiểu bytes mới là bước sơ bộ. Để biết CA đã ký hay chưa còn phải kiểm tra chữ ký.

### Phân biệt giá trị False và ngoại lệ

[V7-delayed-messages/messenger.py · dòng 47–52](../V7-delayed-messages/messenger.py#L47-L52)

~~~python
        try:
            valid = verify_with_ecdsa(self.ca_public_key, str(certificate), signature)
        except Exception as exc:
            raise ValueError("Tampering detected!") from exc
        if not valid:
            raise ValueError("Tampering detected!")
~~~

Dòng 48 chuyển chứng chỉ thành chuỗi giống bên ký. Hàm trong lib có thể trả về False nếu chữ ký không hợp lệ. Một số lỗi khác có thể phát sinh ngoại lệ. Nhánh except chuyển lỗi đó thành ValueError và from exc giữ nguyên nhân ban đầu để tra cứu. Cả hai nhánh thất bại đều dừng trước khi sửa bảng.

### Tại sao thay khóa phải bỏ phiên?

[V7-delayed-messages/messenger.py · dòng 53–58](../V7-delayed-messages/messenger.py#L53-L58)

~~~python
        name = certificate["username"]
        prior = self.certs.get(name)
        if prior and prior["public_key"] != certificate["public_key"]:
            self.conns.pop(name, None)
        self.certs[name] = dict(certificate)
~~~

prior là chứng chỉ đang nhớ. Nếu tên đã tồn tại và khóa công khai đổi, pop(name, None) bỏ đúng phiên của người đó. Nếu chưa có phiên, None giúp thao tác này vẫn hợp lệ. Bước cuối chép từ điển chứng chỉ để người gọi đổi trường bên ngoài không làm thay trường đã lưu.

Ví dụ Bob đã đọc A1. Nhận lại chứng chỉ Alice với cùng khóa thì còn nguyên phiên. Alice tạo danh tính mới và gửi chứng chỉ mới có chữ ký hợp lệ thì Bob bỏ phiên cũ. Nếu chữ ký mới sai, Bob vẫn giữ phiên trước.

**Tự trả lời**  
Trong demo, ai giữ khóa riêng để ký chứng chỉ và ai kiểm tra?

<details>
<summary>Đối chiếu lời giải</summary>

Biến ca trong main giữ khóa ký. Mỗi client kiểm tra bằng self.ca_public_key. Bên gov có nhiệm vụ khác.

</details>

<a id="bai-5"></a>

## 05. Hai loại bước dẫn xuất khóa

### _kdf_root tạo một gốc và một chuỗi

[V7-delayed-messages/messenger.py · dòng 59–62](../V7-delayed-messages/messenger.py#L59-L62)

~~~python
    @staticmethod
    def _kdf_root(root_key: bytes, dh_secret: bytes):
        return hkdf(root_key, dh_secret, "DoubleRatchet")
~~~

@staticmethod cho biết Python không tự truyền self vào hàm này. Mọi đầu vào cần thiết đều nằm trong tham số. Hàm nhận khóa gốc RK hiện tại và kết quả trao đổi bí mật DH, rồi gọi hkdf với nhãn DoubleRatchet. Kết quả thứ nhất thay RK, kết quả thứ hai mở một chuỗi gửi hoặc nhận.

### _kdf_chain dùng trên từng tin

[V7-delayed-messages/messenger.py · dòng 63–68](../V7-delayed-messages/messenger.py#L63-L68)

~~~python
    @staticmethod
    def _kdf_chain(chain_key: bytes):
        return hmac_to_aes_key(chain_key, "message key"), hmac_to_hmac_key(
            chain_key, "chain key"
        )
~~~

Từ cùng một khóa chuỗi CK, hai lời gọi HMAC nhận hai nhãn khác nhau. "message key" tạo MK để mã hóa một tin. "chain key" tạo CK kế tiếp. Cả hai đều đọc CK đầu vào. Hàm thứ hai không nhận MK của hàm thứ nhất.

Dòng 65–67 là một lệnh return kéo qua nhiều dòng trong cặp ngoặc. Với mk, `next_ck` = `self._kdf_chain`(ck), Python tính cả vế phải rồi gán lần lượt hai kết quả cho hai tên.

### Vì sao phải giữ next_ck riêng?

[V7-delayed-messages/messenger.py · dòng 121–124](../V7-delayed-messages/messenger.py#L121-L124)

~~~python
        if state["send_ck"] is None:
            raise ValueError("Sending chain not established")
        mk, next_ck = self._kdf_chain(state["send_ck"])
        receiver_iv = gen_random_salt()
~~~

Giả sử bắt đầu ở CK0. Gọi `_kdf_chain` cho ra MK0 và CK1. Alice dùng MK0 cho A và chỉ ghi CK1 vào state sau khi đã tạo bản mã. Lần sau từ CK1 có MK1 và CK2. Bob có thể tự làm cùng phép tính nếu bắt đầu từ cùng khóa chuỗi.

**Tự trả lời**  
Khác nhau giữa thay CK và thay RK trong V7 là gì?

<details>
<summary>Đối chiếu lời giải</summary>

Mỗi vị trí tin đi qua một bước CK. Một giá trị công khai ratchet mới từ đối tác có thể dẫn tới hai lần đổi RK để chuẩn bị chuỗi nhận và chuỗi trả lời.

</details>

<a id="bai-6"></a>

## 06. Khởi tạo phiên ở hai đầu

### _new_state và điểm chung đầu tiên

[V7-delayed-messages/messenger.py · dòng 69–74](../V7-delayed-messages/messenger.py#L69-L74)

~~~python
    def _new_state(self, name: str, sending_first: bool):
        if self._identity is None or name not in self.certs:
            raise ValueError("Own identity and verified peer certificate are required")
        peer_public = self.certs[name]["public_key"]
        root = compute_dh(self._identity["private"], peer_public)
        if sending_first:
~~~

Điều kiện đầu đòi hỏi có danh tính của mình và chứng chỉ đã xác minh của bạn chat. Dòng 73 gọi `compute_dh` với khóa riêng của mình và khóa công khai danh tính của đối tác. Gọi kết quả chung ban đầu là R0. Trong ký hiệu của bài, IA và IB là cặp danh tính của Alice và Bob.

Alice tính bằng phần riêng của IA và phần công khai của IB. Bob dùng phần riêng của IB và phần công khai của IA. Thư viện cho cùng kết quả. Hai máy có thể làm ở hai thời điểm khác nhau.

### Alice là bên mở lời

[V7-delayed-messages/messenger.py · dòng 75–90](../V7-delayed-messages/messenger.py#L75-L90)

~~~python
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
~~~

Alice sinh cặp mới đặt tên X. Alice kết hợp phần riêng X với phần công khai IB. Kết quả DH mới và R0 đi vào `_kdf_root` để ra R1 và `send_ck` đầu tiên. Các chữ X, R1 là bí danh dùng để giảng, chương trình dùng bytes.

Trong từ điển trả về, `ratchet_private` và `ratchet_public` là hai phần của X, `remote_ratchet_public` đang là IB. `recv_ck` vẫn None. Ns đếm vị trí gửi tiếp theo trên chuỗi hiện tại, Nr là vị trí nhận tiếp theo cần dẫn xuất. PN ghi độ dài chuỗi gửi liền trước. skipped là từ điển khóa chờ. Tất cả bộ đếm bắt đầu ở 0.

### Bob là bên nghe đầu tiên

[V7-delayed-messages/messenger.py · dòng 91–103](../V7-delayed-messages/messenger.py#L91-L103)

~~~python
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
~~~

Khi `sending_first` là False, nhánh trên bị bỏ qua. Bob khởi đầu bằng cặp danh tính IB của mình, gốc R0, chưa có khóa ratchet từ Alice và chưa có chuỗi gửi hay nhận. Bob chờ `_receive_key` nhìn thấy X trong gói để tiếp tục.

Bob dùng IB riêng kết hợp X công khai, khớp với phép Alice vừa làm. Bob tạo được R1 và khóa nhận khớp khóa gửi Alice. Mọi việc này diễn ra trên phiên thử cho đến khi xác thực xong.

**Tự trả lời**  
Vì sao không đợi nhận tin xong mới tạo phiên?

<details>
<summary>Đối chiếu lời giải</summary>

Cần một phiên tạm để tính đúng khóa kiểm tra gói đầu tiên. V7 có thể tính thử mà chưa ghi vào conns.

</details>

<a id="bai-7"></a>

## 07. Hai lượt DH khi Bob nhận X

### Cất độ dài cũ rồi bắt đầu lại

[V7-delayed-messages/messenger.py · dòng 104–108](../V7-delayed-messages/messenger.py#L104-L108)

~~~python
    def _dh_ratchet(self, state, remote_public: bytes):
        state["PN"] = state["Ns"]
        state["Ns"] = 0
        state["Nr"] = 0
        state["remote_ratchet_public"] = remote_public
~~~

`_dh_ratchet` được gọi khi khóa công khai của đối tác thay đổi sau bước tìm khóa chờ. state là đối tượng do hàm gọi đưa vào. Gán `state["Ns"]` = 0 sẽ sửa chính đối tượng đó. Hàm không cần return state.

Thứ tự rất quan trọng. Nếu Alice vừa gửi A1 và A2 thì Ns đang là 2. Dòng 105 cất 2 vào PN trước. Sau đó 106 và 107 đặt Ns và Nr về 0 cho chuỗi mới. Dòng 108 ghi nhận khóa công khai mới của đối tác. Các khóa chờ đã giữ vẫn còn.

### Lượt thứ nhất để nghe

[V7-delayed-messages/messenger.py · dòng 109–110](../V7-delayed-messages/messenger.py#L109-L110)

~~~python
        recv_dh = compute_dh(state["ratchet_private"], remote_public)
        state["rk"], state["recv_ck"] = self._kdf_root(state["rk"], recv_dh)
~~~

Ở lần Bob nhận X đầu tiên, khóa riêng hiện tại là phần riêng của IB. Bob tính `recv_dh` với X rồi đưa nó cùng R0 vào `_kdf_root`. Kết quả là R1 và `recv_ck` của X. Đây là chuỗi Bob dùng để mở tin vừa tới.

### Lượt thứ hai để nói

[V7-delayed-messages/messenger.py · dòng 111–116](../V7-delayed-messages/messenger.py#L111-L116)

~~~python
        local = generate_eg()
        send_dh = compute_dh(local["private"], remote_public)
        state["rk"], state["send_ck"] = self._kdf_root(state["rk"], send_dh)
        state["ratchet_private"] = local["private"]
        state["ratchet_public"] = local["public"]
~~~

Bob tạo cặp Y mới. Dùng Y riêng với X công khai rồi dẫn xuất từ R1, Bob thu được R2 và `send_ck` của Y. Hai dòng cuối thay cặp ratchet cục bộ bằng Y. `recv_ck` của X vẫn được giữ riêng.

Khi Alice nhận Y, Alice tính lại R2 bằng X riêng với Y công khai rồi tạo Z và R3. Vì một bên đã chuẩn bị sẵn chiều trả lời, việc Alice đang giữ R1 trong khi Bob đã giữ R2 ngay sau A1 là bình thường.

**Tự trả lời**  
Nếu Alice gửi thêm tin thứ hai trên X trước khi nghe Bob, Bob có chạy hai lượt DH nữa không?

<details>
<summary>Đối chiếu lời giải</summary>

Không. remote vẫn là X. Bob dùng recv_ck đã tiến đến vị trí kế tiếp trên X.

</details>

<a id="bai-8"></a>

## 08. Alice tạo gói và tiến một bước

### Lấy phiên, chọn khóa, tạo IV

[V7-delayed-messages/messenger.py · dòng 117–124](../V7-delayed-messages/messenger.py#L117-L124)

~~~python
    def send_message(self, name: str, plaintext: str):
        state = self.conns.get(name)
        if state is None:
            state = self._new_state(name, True)
        if state["send_ck"] is None:
            raise ValueError("Sending chain not established")
        mk, next_ck = self._kdf_chain(state["send_ck"])
        receiver_iv = gen_random_salt()
~~~

Nếu đã gửi A thì khi gửi B, get(name) tìm được phiên. Dòng 120 được bỏ qua. Dòng 121 ngăn gửi nếu chưa có chuỗi gửi. Dòng 123 tính khóa một tin và khóa chuỗi tiếp theo. `receiver_iv` là giá trị ngẫu nhiên dùng cho lần mã hóa nội dung này. IV xuất hiện công khai trong header.

### Tạo một cách khác để lấy MK theo yêu cầu đề

[V7-delayed-messages/messenger.py · dòng 125–130](../V7-delayed-messages/messenger.py#L125-L130)

~~~python
        gov_pair = generate_eg()
        gov_key = hmac_to_aes_key(
            compute_dh(gov_pair["private"], self.gov_public_key),
            gov_encryption_data_str,
        )
        iv_gov = gen_random_salt()
~~~

`gov_pair` là một cặp mới cho lần bọc khóa này. Alice kết hợp phần riêng của nó với khóa công khai gov, sau đó dùng HMAC với nhãn AES-GENERATION để lấy `gov_key`. `iv_gov` được sinh riêng. Đây là lần mã hóa khác với lần mã hóa câu Alice vừa gõ.

### Bảy trường của header

[V7-delayed-messages/messenger.py · dòng 131–139](../V7-delayed-messages/messenger.py#L131-L139)

~~~python
        header = {
            "ratchet_pub": state["ratchet_public"],
            "receiver_iv": receiver_iv,
            "v_gov": gov_pair["public"],
            "c_gov": encrypt_with_gcm(gov_key, mk, iv_gov),
            "iv_gov": iv_gov,
            "n": state["Ns"],
            "pn": state["PN"],
        }
~~~

`ratchet_pub` cho Bob biết đang dùng chuỗi nào. `receiver_iv` đi kèm nội dung. `v_gov` là phần công khai của cặp tạm bên trên. `c_gov` là tuple gồm bản mã của MK và tag của lần bọc khóa. `iv_gov` là IV của lần bọc ấy.

n là chỉ số tin hiện tại tính từ 0. pn là độ dài chuỗi gửi trước của chính người gửi. Với hai tin đầu cùng chuỗi, các cặp (n, pn) là (0, 0) và (1, 0). Sau khi Alice nhận hồi đáp và đổi chuỗi, cặp cho tin kế tiếp là (0, 2).

### Mã hóa nội dung, cập nhật, trả kết quả

[V7-delayed-messages/messenger.py · dòng 140–145](../V7-delayed-messages/messenger.py#L140-L145)

~~~python
        ciphertext = encrypt_with_gcm(mk, plaintext, receiver_iv, str(header))
        state["send_ck"] = next_ck
        state["Ns"] += 1
        self.conns[name] = state
        return header, ciphertext
~~~

`encrypt_with_gcm` nhận MK, câu gốc, IV và chuỗi mô tả header dưới dạng dữ liệu xác thực bổ sung (AAD). Bob vẫn nhìn thấy header nhưng cần đúng header để xác thực nội dung. Phải hoàn thiện cả `c_gov` trước khi gọi dòng 140.

Dòng 141 ghi CK kế tiếp, 142 tăng Ns, 143 lưu phiên, 144 trả gói. Nếu phiên cũ đã tồn tại, state và `self.conns`[name] cùng trỏ một từ điển. Khi đó hai dòng 141–142 đã sửa đối tượng đang lưu. Phía nhận xử lý khác vì nó đang thử dữ liệu bên ngoài.

**Tự trả lời**  
Alice gửi xong B và Ns hiện là 2. Tại sao n trên B bằng 1?

<details>
<summary>Đối chiếu lời giải</summary>

Gói lấy giá trị số nguyên trước khi Ns tăng. Giá trị đã đặt trong header không tăng theo phép gán mới vào state.

</details>

<a id="bai-9"></a>

## 09. Bob mở gói theo thứ tự nào?

### receive_message đọc dữ liệu chưa được xác thực

[V7-delayed-messages/messenger.py · dòng 178–190](../V7-delayed-messages/messenger.py#L178-L190)

~~~python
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
~~~

Dòng 182 tách gói. required là tập hợp tên trường. issubset(header) kiểm tra mọi tên cần thiết đều xuất hiện trong các khóa của từ điển. Điều này vẫn cho phép có thêm trường. Bước này chưa xác nhận nội dung đáng tin cậy.

Dòng 186 tách remote, n và pn để chọn khóa. Dòng 187 yêu cầu bytes không rỗng. Dòng 189 xét lần lượt hai bộ đếm. any dừng khi gặp một điều kiện sai quy cách. type(value) is not int loại cả False và True, dù trong Python isinstance(False, int) là True. Vế or giúp tránh so sánh chuỗi với số.

### Dựng nơi làm việc

[V7-delayed-messages/messenger.py · dòng 191–198](../V7-delayed-messages/messenger.py#L191-L198)

~~~python
        # Every other value in the state is immutable. Copy the nested key map
        # separately so a failed tag cannot consume a legitimate delayed key.
        old = self.conns.get(name)
        if old is None:
            trial = self._new_state(name, False)
        else:
            trial = {**old, "skipped": old["skipped"].copy()}
~~~

Nếu chưa có phiên, Bob gọi `_new_state`(name, False). Nếu đã có, {**old, ...} sao chép các mục của từ điển ngoài. Giá trị skipped được ghi đè bằng bản sao riêng. Trên phiên thử, Bob có thể tăng bộ đếm, đổi gốc, lấy và thêm khóa chờ.

### Bốn dòng quyết định kết quả

[V7-delayed-messages/messenger.py · dòng 199–202](../V7-delayed-messages/messenger.py#L199-L202)

~~~python
        mk = self._receive_key(trial, remote, n, pn)
        plaintext = decrypt_with_gcm(mk, ciphertext, header["receiver_iv"], str(header))
        self.conns[name] = trial
        return plaintext
~~~

199 tìm khóa trên trial. 200 kiểm tra và giải mã bằng chính header nhận được. Nếu một trong hai lệnh phát sinh ngoại lệ, Python rời hàm trước 201. Nếu cả hai thành công, 201 gán trial vào conns của người gửi. 202 trả về chữ cho chương trình gọi.

Khi đọc mã lần đầu, hãy viết ra giấy thứ tự 182 → 194 → 196 hoặc 198 → 199 → 200 → 201 → 202. Ở dòng 199, tạm dừng để đọc `_receive_key`. Khi gặp return mk, quay về 200.

**Tự trả lời**  
Nếu dòng 200 báo lỗi ở tin đầu tiên thì bob.conns có mục alice không?

<details>
<summary>Đối chiếu lời giải</summary>

Vẫn chưa. Dòng 196 chỉ tạo biến trial cục bộ. Lệnh thêm mục vào conns là 201.

</details>

<a id="bai-10"></a>

## 10. _receive_key chọn một trong ba đường

### Ưu tiên một khóa đã để dành

[V7-delayed-messages/messenger.py · dòng 163–167](../V7-delayed-messages/messenger.py#L163-L167)

~~~python
    def _receive_key(self, state, remote, n, pn):
        # Delayed packets may belong to a retired chain. Try that key first.
        saved = state["skipped"].pop((remote, n), None)
        if saved is not None:
            return saved
~~~

Từ điển skipped dùng cặp (remote, n) làm chỉ mục. remote là phần công khai của chuỗi, n là số thứ tự bên trong chuỗi. X1 và Z1 cùng số 1 nhưng khác chuỗi. pop(..., None) vừa trả về vừa lấy mục ra khỏi bản thử. Nếu không thấy thì trả None.

Tìm được thì return ngay. Đường này không tăng Nr, không đổi chuỗi và không tính lại khóa từ đầu. Với A2 đến từ X khi Bob đang ở Z, vị trí của bước tìm kiếm này quyết định Bob có giữ được chuỗi Z hay không.

### Nếu thấy một chuỗi khác

[V7-delayed-messages/messenger.py · dòng 168–170](../V7-delayed-messages/messenger.py#L168-L170)

~~~python
        if remote != state["remote_ratchet_public"]:
            self._skip_until(state, pn)
            self._dh_ratchet(state, remote)
~~~

Chỉ sau khi không tìm thấy khóa chờ, Bob mới so sánh remote. Nếu khác, dòng 169 dùng pn để hoàn tất những vị trí còn thiếu trên chuỗi nhận cũ. Dòng 170 mới thay chuỗi. Nếu đây là gói đầu tiên thì pn bằng 0 và chưa có vị trí cũ nào cần giữ.

### Cùng chuỗi hoặc sau khi đổi xong

[V7-delayed-messages/messenger.py · dòng 171–177](../V7-delayed-messages/messenger.py#L171-L177)

~~~python
        self._skip_until(state, n)
        if state["recv_ck"] is None:
            raise ValueError("Missing receiving chain")
        mk, state["recv_ck"] = self._kdf_chain(state["recv_ck"])
        state["Nr"] += 1
        return mk
~~~

Dòng 171 dùng n để đi đến đúng vị trí trên chuỗi hiện hành. Nếu không có `recv_ck` thì không thể tiếp tục. Dòng 174 tính khóa cho chính tin đang cần, đồng thời thay `recv_ck`. Dòng 175 đẩy Nr sang vị trí kế tiếp. Dòng 176 trả MK cho 199.

Chú ý cách gán nhiều đích ở 174. Python đọc CK cũ và tính xong cặp kết quả bên phải. Sau đó phần tử thứ nhất đi vào mk và phần tử thứ hai đi vào ô `recv_ck` của state.

**Tự trả lời**  
Tại sao dòng 169 nhận pn nhưng dòng 171 nhận n?

<details>
<summary>Đối chiếu lời giải</summary>

Dòng 169 còn đứng trên chuỗi cũ và cần biết chiều dài cuối của nó. Dòng 171 đã ở chuỗi của gói đến và cần tới đúng chỉ số tin.

</details>

<a id="bai-11"></a>

## 11. _skip_until và bài toán lệch một đơn vị

### Tính khoảng trống

[V7-delayed-messages/messenger.py · dòng 146–152](../V7-delayed-messages/messenger.py#L146-L152)

~~~python
    def _skip_until(self, state, until):
        """Advance a candidate receive chain up to (but excluding) until."""
        gap = until - state["Nr"]
        if gap < 0:
            raise ValueError("Duplicate or stale message")
        if not gap:
            return
~~~

until là mốc dừng, không bao gồm chính nó. Nếu Nr = 0 và until = 2 thì có hai vị trí cần giữ, 0 và 1. Nếu Nr = 2 và until = 2 thì gap bằng 0. Câu if not gap tương đương kiểm tra gap bằng 0 ở đây. return trống kết thúc hàm và trả None.

Nếu gap âm, vị trí đó nằm phía sau con trỏ hiện tại. Hàm gọi đã tra kho chờ trước nên vị trí cũ không có khóa phù hợp sẽ bị từ chối. Đây là lý do lần giao lại A trong cùng chuỗi đi tới dòng 150.

### Kiểm tra trước khi lặp

[V7-delayed-messages/messenger.py · dòng 153–156](../V7-delayed-messages/messenger.py#L153-L156)

~~~python
        if state["recv_ck"] is None:
            raise ValueError("Missing previous receiving chain")
        if gap > self.MAX_SKIP - len(state["skipped"]):
            raise ValueError("Too many outstanding message keys")
~~~

Không cần khóa nhận khi gap bằng 0. Vì vậy 151 đứng trước 153. Điều này cho phép gói mở đầu có pn = 0 dù `recv_ck` chưa được thiết lập. Nếu phải giữ thêm khóa thì bắt buộc phải có chuỗi nhận.

Số chỗ trống là `MAX_SKIP` trừ số mục đã giữ. Giả sử giới hạn thử là 2 và kho có 1 mục. Khoảng trống 1 còn vừa, khoảng trống 2 vượt sức chứa. Dấu > cho phép lấp đúng chỗ trống cuối cùng.

### Thực hiện một lượt bằng tay

[V7-delayed-messages/messenger.py · dòng 157–162](../V7-delayed-messages/messenger.py#L157-L162)

~~~python
        while state["Nr"] < until:
            index = (state["remote_ratchet_public"], state["Nr"])
            key, state["recv_ck"] = self._kdf_chain(state["recv_ck"])
            state["skipped"][index] = key
            state["Nr"] += 1
~~~

Khi Nr = 0 và n = 2, dòng 158 tạo chỉ mục X0, 159 lấy MK0 đồng thời chuyển tới CK1, 160 cất MK0, 161 nâng Nr lên 1. Vòng tiếp theo cất X1 và nâng Nr lên 2. Điều kiện 2 < 2 sai nên thoát.

Sau khi quay lại `_receive_key`, dòng 174 lấy MK2 cho tin hiện tại. Dòng 175 làm Nr = 3. Vậy Bob mới đọc thành công một tin nhưng con trỏ đã là 3 và có hai khóa chờ.

**Tự trả lời**  
Nếu viết điều kiện vòng lặp là Nr <= until, sai ở đâu?

<details>
<summary>Đối chiếu lời giải</summary>

Vòng lặp sẽ cất cả khóa dành cho tin đang cần. Dòng 174 sau đó lấy khóa của vị trí kế tiếp, khiến việc xác thực gói hiện tại thất bại.

</details>

<a id="bai-12"></a>

## 12. Tận mắt thấy vì sao phải sao chép hai lớp

### Đừng nhầm sao chép với đổi tên

[V7-delayed-messages/messenger.py · dòng 192–199](../V7-delayed-messages/messenger.py#L192-L199)

~~~python
        # Every other value in the state is immutable. Copy the nested key map
        # separately so a failed tag cannot consume a legitimate delayed key.
        old = self.conns.get(name)
        if old is None:
            trial = self._new_state(name, False)
        else:
            trial = {**old, "skipped": old["skipped"].copy()}
        mk = self._receive_key(trial, remote, n, pn)
~~~

Hãy hình dung old là {"Nr": 2, "skipped": {"X0": "K"}}. Ví dụ dùng tên ngắn thay cho bytes. trial = old sẽ tạo tên thứ hai cho cùng một từ điển. trial = dict(old) tạo từ điển ngoài mới nhưng trường skipped bên trong vẫn chỉ đến cùng một đối tượng.

Các giá trị int, bytes và None còn lại của phiên không bị sửa trực tiếp tại chỗ. Riêng skipped là từ điển có thể thêm, xóa tại chỗ. Vì thế dòng 198 chép thêm đúng lớp đó. Với cấu trúc V7 hiện tại, các giá trị bên trong skipped đều là bytes.

### Bản A có tag sai vẫn có thể tới dòng pop

[V7-delayed-messages/messenger.py · dòng 163–167](../V7-delayed-messages/messenger.py#L163-L167)

~~~python
    def _receive_key(self, state, remote, n, pn):
        # Delayed packets may belong to a retired chain. Try that key first.
        saved = state["skipped"].pop((remote, n), None)
        if saved is not None:
            return saved
~~~

A mang đúng chỉ mục X0. Bob phải lấy khóa mới biết tag có hợp lệ hay không. Ngay sau pop, trial không còn X0, trong khi old vẫn còn X0. Chọn lượt 04, dừng trước dòng 166 và đối chiếu hai cột.

### Lỗi đi về đâu?

[V7-delayed-messages/messenger.py · dòng 199–202](../V7-delayed-messages/messenger.py#L199-L202)

~~~python
        mk = self._receive_key(trial, remote, n, pn)
        plaintext = decrypt_with_gcm(mk, ciphertext, header["receiver_iv"], str(header))
        self.conns[name] = trial
        return plaintext
~~~

Trong lượt 04, thư viện báo ValueError ở 200. Không có lệnh hoàn tác từng phép gán. Bob chưa thay phiên nên bản cũ vẫn nguyên. Trong lượt 05, A đúng nên 201 chạy và X0 biến mất khỏi phiên đã lưu. Trong lượt 06, A xuất hiện lần nữa nhưng khóa đã dùng xong.

Nếu lưu s = `bob.conns["alice"]` trước lượt 05, s vẫn trỏ tới đối tượng trước khi thay. Sau khi đọc A, muốn xem kho hiện tại thì tra lại `bob.conns["alice"]["skipped"]`. Đây là hệ quả của cách Python quản lý tham chiếu.

**Tự trả lời**  
Tại sao chỉ kiểm tra “gói sai bị từ chối” là chưa đủ?

<details>
<summary>Đối chiếu lời giải</summary>

Một hàm có thể vừa báo lỗi vừa sửa phiên. Cần so sánh bộ nhớ trước và sau, rồi thử giao bản đúng và kiểm tra bản lặp bị từ chối.

</details>

<a id="bai-13"></a>

## 13. Giải trọn A4 đến trước A2 và A3

### Đặt đúng các tin lên hai chuỗi

[tools/experiment.py · dòng 144–158](../tools/experiment.py#L144-L158)

Hàm cross của thí nghiệm E13 dùng hai client. Alice gửi A1 ở X0, Bob đọc được và Nr của Bob bằng 1. Alice gửi A2 ở X1, nhưng biến old giữ gói lại. Bob trả lời B1 trên Y, Alice nhận Y nên chuyển sang Z và ghi độ dài X là 2.

Alice tạo A3 tại Z0 rồi A4 tại Z1. Trong Python, new0, new1 = send(...), send(...) thực hiện lần lượt cả hai lệnh gửi. Dòng gọi read(b, new1) chọn giao A4 trước. A4 mang remote = Z, pn = 2, n = 1.

### Tính từng mốc của Bob

[V7-delayed-messages/messenger.py · dòng 168–176](../V7-delayed-messages/messenger.py#L168-L176)

~~~python
        if remote != state["remote_ratchet_public"]:
            self._skip_until(state, pn)
            self._dh_ratchet(state, remote)
        self._skip_until(state, n)
        if state["recv_ck"] is None:
            raise ValueError("Missing receiving chain")
        mk, state["recv_ck"] = self._kdf_chain(state["recv_ck"])
        state["Nr"] += 1
        return mk
~~~

Bước 1. remote Z khác X. Dòng 169 đòi đi hết chuỗi X đến mốc pn = 2. Nr đang là 1 nên thiếu đúng một vị trí X1 cho A2.

Bước 2. Dòng 170 đặt Nr về 0, thiết lập chuỗi nhận Z và chuẩn bị chuỗi trả lời W. Dòng 171 cần đến n = 1 nên phải cất Z0 cho A3.

Bước 3. Dòng 174 lấy Z1 cho A4, 175 đưa Nr lên 2. Lúc này X1 và Z0 mới nằm trong bản thử. Khi dòng 200 thành công và 201 chạy, cả hai mới thuộc phiên đã lưu.

### Hai tin đến muộn

[V7-delayed-messages/messenger.py · dòng 163–167](../V7-delayed-messages/messenger.py#L163-L167)

~~~python
    def _receive_key(self, state, remote, n, pn):
        # Delayed packets may belong to a retired chain. Try that key first.
        saved = state["skipped"].pop((remote, n), None)
        if saved is not None:
            return saved
~~~

A2 tìm thấy X1, A3 tìm thấy Z0. Cả hai trả về sớm. Sau mỗi lần xác thực thành công, số khóa chờ giảm từ 2 xuống 1 rồi 0. Nr vẫn là 2. Đọc lại A2 bị từ chối. Với gói thuộc chuỗi cũ, đường từ chối có thể khác trường hợp phát lại trên cùng chuỗi.

**Tự trả lời**  
Nếu A3 tới trước A2 sau khi đã đọc A4 thì sao?

<details>
<summary>Đối chiếu lời giải</summary>

Z0 được lấy ra trước, X1 vẫn chờ, sau đó A2 dùng X1. Cả hai tra theo cặp khóa công khai và vị trí, nên không cần sắp kho chờ theo thứ tự đến.

</details>

<a id="bai-14"></a>

## 14. Bên trong lib.py, từ chữ tới chữ ký

### Các lớp thư viện

*project2/src/lib.py · dòng 1–31*

`lib.py` là lớp trợ giúp của đề. Crypto cung cấp các phép toán bên dưới. V7 gọi các hàm nhỏ đã có tên và kiểu dữ liệu thuận tiện. Khi đọc một hàm, nhìn câu lệnh sau phần mô tả để biết phép tính thực tế.

### str_to_bytes

*project2/src/lib.py · dòng 263–273*

Một chuỗi Python có thể chứa chữ Việt. encode("utf-8") biểu diễn chữ bằng byte để hàm mật mã nhận được. Ví dụ len("ũ") bằng 1 còn len("ũ".encode("utf-8")) bằng 2 với ký tự viết sẵn này. Giải mã nội dung xong phải đổi ngược bằng decode.

### generate_eg và gen_random_salt

*project2/src/lib.py · dòng 32–55*

Tên `generate_eg` trong đề dễ gây nhầm. Lệnh thật tạo một cặp khóa đường cong P-384 và xuất ra bytes định dạng DER. `key.public_key()` lấy phần công khai. `key.export_key()` trên đối tượng có khóa riêng xuất phần riêng. Hai phần dùng trong trao đổi khóa của lab.

`gen_random_salt` mặc định trả 16 byte ngẫu nhiên. Trong `send_message`, hai lời gọi tạo hai IV cho hai lần AES-GCM. Tên hàm có chữ salt nhưng cần xem giá trị được truyền vào đâu để xác định vai trò.

### generate_ecdsa và sign_with_ecdsa

*project2/src/lib.py · dòng 234–261*

Một cặp P-384 khác được tạo cho CA. Đưa khóa riêng từ DER về đối tượng ECC. `SHA384.new` nhận byte của chuỗi biểu diễn chứng chỉ rồi tạo đối tượng băm. `DSS.new` chọn cơ chế ký. `signer.sign`(h) trả chữ ký dạng bytes.

### verify_with_ecdsa

*project2/src/lib.py · dòng 57–80*

Bên nhận nạp khóa công khai CA và băm lại đúng chuỗi. Nếu `verifier.verify` không ném ngoại lệ, hàm trả True. Nếu gặp ValueError trong khối try, hàm trả False. Một lỗi ngay tại `ECC.import_key` nằm ngoài try này nên V7 còn có try bên ngoài.

Cả demo và bài test dùng str(dict). Hai từ điển có cùng mục nhưng được tạo theo thứ tự khác nhau có thể cho chuỗi khác nhau. Khi đọc lab, hãy để ý cả cách biểu diễn dữ liệu lẫn nội dung.

**Tự trả lời**  
Vì sao V7 không tự gọi sign_with_ecdsa để ký chứng chỉ Alice?

<details>
<summary>Đối chiếu lời giải</summary>

Quyền ký thuộc CA. Đối tượng MessengerClient chỉ nhận khóa công khai CA để kiểm tra.

</details>

<a id="bai-15"></a>

## 15. Bên trong lib.py, đường đi của khóa

### compute_dh đã làm gì trước khi trả kết quả?

*project2/src/lib.py · dòng 131–150*

`ECC.import_key` chuyển hai dãy byte thành đối tượng khóa. `functools.partial` tạo một hàm đã được điền sẵn vài tham số. Ở đây kdf nhớ độ dài 32 byte, salt b"nonce" và SHA256. `key_agreement` dùng hàm này xử lý kết quả trao đổi khóa trước khi trả về.

Như vậy giá trị mà V7 đặt tên `recv_dh` hoặc `send_dh` đã qua hàm dẫn xuất của thư viện. Chuỗi cố định b"nonce" trong hàm này khác với IV ngẫu nhiên trong GCM. Đừng gộp chúng chỉ vì cùng xuất hiện từ nonce.

### Hai hàm HMAC có gì khác?

*project2/src/lib.py · dòng 151–187*

HMAC nhận một khóa và dữ liệu. new chọn SHA256, update nạp byte của nhãn, digest trả kết quả 32 byte. Đọc kỹ sẽ thấy hai hàm đều làm phép tính đó. Dòng `aes_derived_key` = `hmac_output` chỉ gán một tên mới.

Nếu truyền cùng khóa và cùng nhãn cho cả hai, chúng cho cùng kết quả. Điều phân tách hai mục đích trong `_kdf_chain` là hai nhãn "message key" và "chain key". Vì thế tên biến hay tên hàm riêng không đủ để phân tách khóa.

### hkdf của bộ khung trả hai kết quả

*project2/src/lib.py · dòng 188–223*

Đầu tiên HMAC với `input_key` và dữ liệu b"0" tạo đầu vào chung. Sau đó dùng salt làm khóa HMAC với hai nhãn salt1 và salt2 để tạo hai giá trị riêng. Hai lần gọi HKDF có chung master và context nhưng dùng salt khác nhau.

Trong `_kdf_root`, `input_key` là RK, salt nhận kết quả `compute_dh`, `info_str` là DoubleRatchet. Mỗi đầu ra dài 32 byte. Thứ tự return của lib quyết định cách V7 gán rk trước và khóa chuỗi sau. Đây là cách viết riêng của bộ khung lớp.

**Tự trả lời**  
Gọi một lần _kdf_root thì lib.py gọi HKDF mấy lần bên trong hkdf?

<details>
<summary>Đối chiếu lời giải</summary>

Hai lần trong hkdf. Không cộng phần xử lý bên trong compute_dh vốn xảy ra trước khi truyền kết quả vào _kdf_root.

</details>

<a id="bai-16"></a>

## 16. GCM và hai người có quyền mở gói

### encrypt_with_gcm

*project2/src/lib.py · dòng 81–104*

`AES.new` chọn GCM và IV. `cipher.update` nhận AAD. Phần này được kiểm tra cùng nội dung và vẫn đọc được ở bên ngoài. Nếu plaintext là str thì đổi thành bytes. Nếu V7 đưa vào MK vốn là bytes, hàm dùng trực tiếp. Chú thích kiểu str ở đây hẹp hơn cách hàm được gọi.

`encrypt_and_digest` trả (ciphertext, tag). Ở dòng 135 của V7, dữ liệu là MK và AAD mặc định rỗng. Ở dòng 140, dữ liệu là câu gốc và AAD là str(header), đã chứa bộ bọc khóa. Do đó một gói có hai cặp dữ liệu mã hóa và tag.

### decrypt_with_gcm

*project2/src/lib.py · dòng 105–130*

Dấu * trong `decrypt_and_verify`(*`ciphertext_info`) bung tuple thành hai đối số. Lệnh tương đương `decrypt_and_verify`(data, tag). Nếu việc kiểm tra thất bại, ngoại lệ ngăn chương trình chạy đến phần trả chữ và tới lệnh lưu phiên ở V7.

Nếu `decode_bytes` là True, kết quả phải giải mã UTF-8 được. Khi lấy MK dạng nhị phân, phía đọc được chỉ định dùng False để giữ nguyên bytes.

### Đường đọc do đề quy định

*project2/tests/test_messenger.py · dòng 26–39*

`gov_decrypt` là hàm trong bộ test. Nó lấy `v_gov` công khai của gói, kết hợp với khóa riêng được cấp theo đề, dùng cùng nhãn để có `gov_key`, rồi mở `c_gov` lấy MK. Tên `master_key` tại đây chỉ chính khóa của tin vừa lấy được. Sau đó dùng MK để mở nội dung với cùng AAD.

Bob tìm MK qua trạng thái Double Ratchet. Bên được chỉ định lấy MK từ bản bọc trong header. Họ không cần conns của Bob. Vì có đường đọc bổ sung này, hãy nói rõ ngoại lệ khi mô tả tính riêng tư của lab.

**Tự trả lời**  
Nếu Bob không bao giờ tự mở c_gov, tại sao thay iv_gov vẫn khiến Bob từ chối gói trong thí nghiệm?

<details>
<summary>Đối chiếu lời giải</summary>

Toàn bộ header được truyền làm AAD cho lần mở nội dung. iv_gov là một phần của header.

</details>

<a id="bai-17"></a>

## 17. Đọc 18 test gốc theo hành vi

### setUp và cách unittest làm việc

*project2/tests/test_messenger.py · dòng 40–62*

Trước mỗi phương thức test, unittest gọi setUp để tạo bộ khóa, bốn client và chứng chỉ Alice, Bob mới. Kết quả của test 03 không phụ thuộc phiên từ test 02. Dòng @`timeout_decorator.timeout`(5) đặt giới hạn thời gian cho phương thức. Trên Windows, chạy bộ này trong Ubuntu WSL như hướng dẫn của dự án.

Test 01 chỉ cần lời gọi nhập chứng chỉ hoàn tất. `self.assertTrue`(True) luôn đúng. Test 02 cũng chủ yếu kiểm tra gửi không ném lỗi. Test 03 đi xa hơn khi yêu cầu Bob lấy được đúng chuỗi ban đầu.

### Đọc theo ba phần

*project2/tests/test_messenger.py · dòng 75–88*

Chuẩn bị chứng chỉ hợp lệ, thực hiện gửi và nhận, rồi so sánh đầu ra với thông điệp. `self.assertEqual` kiểm tra bằng nhau. `self.assertRaises` mong đợi một loại ngoại lệ. Nếu đoạn lệnh trong with chạy xong mà không báo lỗi thì chính bài test ấy thất bại.

Đối chiếu tiếp trong tệp. 04 kiểm tra đối thoại có hai tin phản hồi liên tiếp. 05 kiểm tra quyền đọc của gov. 06 thử chữ ký sai và cả thông báo lỗi. 07 giao lại gói đã nhận. 08 đưa cho Alice một gói Bob gửi Claire.

09 gửi liên tiếp, 10 có phản hồi thưa. 11 nhận nhiều chứng chỉ. 12 gửi đến nhiều người, 13 nhận từ nhiều người. 14 mở hai cuộc trò chuyện với hai vai trò khởi đầu khác nhau. 15 xen kẽ nhiều cuộc trò chuyện. 16 kiểm tra quyền đọc của gov giữa các phiên đó.

### Test 17 có đổi thứ tự nhận không?

*project2/tests/test_messenger.py · dòng 412–436*

Nhìn các biến ciphertext1, ciphertext2, ciphertext3 trong ba lệnh `receive_message`. Thứ tự giao là 1, 2, 3. Việc tạo nhiều gói trước khi đọc mô phỏng tồn đọng. Muốn kiểm tra tin sau vượt tin trước thì cần đảo thứ tự gọi nhận.

### Test 18 có tin trễ qua một lượt trả lời

*project2/tests/test_messenger.py · dòng 438–467*

Bob nhận tin 1. Alice nhận phản hồi của Bob rồi tạo tin 3. Bob vẫn nhận tin 2 trước tin 3. Khi Bob nhìn thấy chuỗi mới, tin cũ đã được đọc. Trong cross, Bob nhận A4 của chuỗi mới trong lúc A2 của chuỗi cũ vẫn đang trên đường.

**Tự trả lời**  
Có thể suy ra từ 18/18 rằng mọi trường hợp trễ đều được giải quyết chưa?

<details>
<summary>Đối chiếu lời giải</summary>

Chưa. Hãy đọc các lệnh giao gói và mệnh đề kiểm tra. V5 và V6 đạt đủ điểm bộ này nhưng chưa xử lý trường hợp B tới trước A trong cùng chuỗi.

</details>

<a id="bai-18"></a>

## 18. Tám test bổ sung đo điều gì?

### Những hàm giúp viết test ngắn hơn

[tools/test_client.py · dòng 1–38](../tools/test_client.py#L1-L38)

DeliveryTests dựng lại môi trường từ bộ gốc. trust ký và nhập chứng chỉ. send luôn là Alice gửi cho Bob, read luôn là Bob đọc từ Alice. refused chụp sâu toàn bộ conns bằng deepcopy, đòi ValueError rồi so sánh lại với ảnh trước.

Lý do chép sâu trong test là cần một mốc đối chiếu độc lập ngay cả khi bên trong có từ điển lồng. Phía V7 biết cấu trúc cụ thể của một phiên nên chỉ chép thêm skipped.

### Test 1 và 2

[tools/test_client.py · dòng 39–54](../tools/test_client.py#L39-L54)

Test 1 thử tag không hợp lệ trên cả gói mở đầu nhận trước và gói đang chờ. Với mỗi gói, bản đúng phải đọc được sau lần lỗi, bản lặp phải bị từ chối. Toán tử is so sánh đúng đối tượng trong bộ dữ liệu thử để chọn câu mong đợi.

Test 2 đưa số âm, False, chuỗi, None và số thực vào từng bộ đếm, rồi lần lượt bỏ từng trường. Cuối cùng gói gốc vẫn phải đọc được. {**h, name: n} tạo từ điển mới thay đúng một trường.

### Test 3 và 4

[tools/test_client.py · dòng 56–80](../tools/test_client.py#L56-L80)

Test 3 tạo ba vị trí đang chờ, gồm hai vị trí mang n = 1 thuộc hai chuỗi khác nhau. Nếu chỉ dùng n làm chỉ mục thì một mục có thể ghi đè lên mục kia. Test còn kiểm tra không thể đọc lại từng gói sau khi dùng.

Test 4 đặt sức chứa bằng 1. Gói s đòi giữ hai khóa ở hai chuỗi nên bị từ chối. Giao q của chuỗi cũ trước thì s hợp lệ và r đến sau vẫn đọc được. Đây là giới hạn cộng dồn theo đối tác.

### Test 5 và 6

[tools/test_client.py · dòng 82–108](../tools/test_client.py#L82-L108)

Test 5 dựng Alice và Claire cùng gửi cho Bob rồi xen kẽ thứ tự 2, 0, 1 của mỗi người. Bob phải trả đúng tên kèm số. Test 6 phân biệt cấp lại cùng chứng chỉ, thay chứng chỉ với chữ ký sai và thay hợp lệ. Cuối cùng phiên mới phải hoạt động.

### Test 7 và 8

[tools/test_client.py · dòng 110–127](../tools/test_client.py#L110-L127)

Test 7 gửi hai câu tiếng Việt và một chuỗi rỗng, nhận theo thứ tự ngược và so kết quả gov với Bob. Tên người dùng rỗng bị cấm ở `generate_certificate`, còn nội dung tin rỗng là một tình huống khác. Test 8 tạo Alex có danh tính nhưng chưa xác minh Bob. Gửi thất bại và conns vẫn rỗng.

**Tự trả lời**  
Muốn kiểm tra kho khóa của Alice có lẫn với Claire hay không thì đọc đoạn nào?

<details>
<summary>Đối chiếu lời giải</summary>

Dòng 82–94 trong tools/test_client.py. Để kiểm tra hai chuỗi của cùng Alice trùng chỉ số, xem dòng 56–69.

</details>

<a id="bai-19"></a>

## 19. Từ V0 đến V7 và cách nạp đúng bản

### Đọc python tools/experiment.py order v7

[tools/experiment.py · dòng 1–41](../tools/experiment.py#L1-L41)

argparse đọc hai vị trí, case là order và version là v7. ROOT lấy thư mục cha của tools. target dùng project2/src cho v7. Với các bản trước, glob tìm thư mục bắt đầu bằng V0- đến V6-. `sys.path`[:0] chèn danh sách vào đầu đường tìm module.

Sau import, mã kiểm tra đường dẫn thật của messenger để tránh thử nhầm. `__debug__` phải bật vì nhiều thí nghiệm dùng assert. Không chạy các thí nghiệm với python -O. Mỗi lệnh riêng mở tiến trình mới nên import không dùng lại phiên bản từ lệnh trước.

### Vì sao một phiên bản nhận số điểm đó?

[tools/experiment.py · dòng 42–60](../tools/experiment.py#L42-L60)

suite lấy test từ TestFramework, giữ danh sách ID, chạy và tách errors cùng failures. Nó kiểm tra đã chạy đủ 18, rồi lấy ID không nằm trong danh sách lỗi. Các số 01–16 là phần chính, 17–18 là phần thêm. Giá trị trả về được biến thành mã thoát ở cuối tệp.

V0 là khung còn NotImplementedError. V1 tạo được chứng chỉ nhưng chưa nhập được, vì vậy cả hai cùng 0/18. V2 xác minh chứng chỉ, đạt 3/18. V3 đủ cho tin đầu, đạt 11/18. V4 dùng tiếp chuỗi khi khóa đối tác không đổi, đạt 13/18.

### Từ một kết quả giống nhau tìm ra khác biệt

[tools/experiment.py · dòng 109–124](../tools/experiment.py#L109-L124)

V5 thêm bước đổi chiều DH, đạt 18/18. Khi nhận, nó có thể ghi trạng thái vào conns trước khi xác thực xong. Thí nghiệm rollback so sánh snapshot với phiên thật sau gói lỗi. V5 có unchanged=False dù retry vẫn đọc được hello. Việc thử lại thành công riêng lẻ không chứng minh phiên chưa bị thay đổi.

V6 thực hiện trên bản sao trước khi ghi, đạt 18/18 và unchanged=True. Tuy vậy nó yêu cầu n bằng đúng Nr. V7 thêm kho khóa chờ, tra theo cặp và giới hạn số mục. V7 cũng đạt 18/18. So sánh thêm order và cross mới thấy giá trị của thay đổi này.

**Tự trả lời**  
Hàm rollback có thể kết thúc thành công ở V5 dù unchanged=False không?

<details>
<summary>Đối chiếu lời giải</summary>

Có. Nó kiểm tra hành vi đã biết của từng mốc. Dòng assert so sánh unchanged với kết quả của args.version != "v5".

</details>

<a id="bai-20"></a>

## 20. Đọc mọi nhánh của experiment.py

### Các thao tác dùng chung

[tools/experiment.py · dòng 63–106](../tools/experiment.py#L63-L106)

pair dựng hai client đã tin chứng chỉ nhau. send và read cố định chiều Alice đến Bob. reject trả lời báo lỗi khi nhận ValueError và tự báo AssertionError nếu không có lỗi. altered làm bản sao gói thử với một thay đổi ở `iv_gov`. reply gửi ngược và kiểm tra chữ. identity xác nhận V1 tách được phần công khai khỏi phần riêng.

### order

[tools/experiment.py · dòng 127–143](../tools/experiment.py#L127-L143)

Hai lời gọi send tạo A trước B nhưng read dùng B trước. Nhánh v6 dự kiến gói B bị từ chối rồi vẫn đọc A. Nhánh v7 yêu cầu Bob đọc được B, kiểm tra đúng một khóa chờ, nhận A rồi kiểm tra kho rỗng. Biến keys giữ tham chiếu cũ nên sau khi đọc A, chương trình tra lại conns.

### delayed và bound

[tools/experiment.py · dòng 161–186](../tools/experiment.py#L161-L186)

cross đã được giải ở bài A4. delayed kiểm tra một gói trễ có header sai không làm mất khóa thật. bound hạ giới hạn xuống 2, giao vị trí 2 để giữ 0 và 1. Nhận 4 sẽ cần giữ thêm 3 nên bị từ chối. Nhận 0 giải phóng một chỗ. Sau đó 4, 1, 3 đều thành công.

### trace, peers, loss và lệnh cuối

[tools/experiment.py · dòng 189–228](../tools/experiment.py#L189-L228)

trace chạy năm tin qua hai hướng, dùng setdefault để ánh xạ cùng khóa công khai về cùng số thay vì in bytes. enumerate(..., 1) đánh số sự kiện từ 1. Số n trên header vẫn bắt đầu từ 0.

peers thử gói gửi nhầm giữa hai cặp client độc lập và kiểm tra khả năng dùng tiếp. loss giữ đúng một tin A trong lúc giao 32 tin sau. Mỗi lần kho vẫn có một mục. Giới hạn tính số vị trí thiếu đồng thời.

`globals()`[`args.case`]() lấy hàm có tên trong danh sách hợp lệ rồi gọi hàm đó. raise SystemExit chuyển kết quả của hàm thành trạng thái kết thúc tiến trình. Các hàm trả None bình thường kết thúc với mã 0.

**Tự trả lời**  
Tại sao thí nghiệm loss giao được 32 tin mà chỉ giữ một khóa?

<details>
<summary>Đối chiếu lời giải</summary>

Chỉ A chưa được giao. Các tin sau đến liên tiếp nên mỗi MK tương ứng được dùng ngay.

</details>

<a id="bai-21"></a>

## 21. Từ lệnh chạy đến kết quả ghi trong log

### capture.py lập danh sách

[tools/capture.py · dòng 1–40](../tools/capture.py#L1-L40)

Thư mục đầu ra phải chưa tồn tại vì mkdir dùng `exist_ok`=False. Tám lệnh đầu E00–E07 là suite v0 đến suite v7. E08 là identity. E09–E10 là rollback V5 và V6. E11–E12 là order V6 và V7. E13–E19 là cross, delayed, bound, loss, peers, trace và rollback của V7.

E20 chạy demo, E21 chạy test bổ sung, E22 chạy bộ gốc, E23 lấy số đo câu 6. Có thể tra trực tiếp từng lệnh ở đầu tệp E tương ứng trong evidence/A2/run-02.

### Ghi nhận môi trường

[tools/capture.py · dòng 41–78](../tools/capture.py#L41-L78)

`manifest.txt` ghi thời điểm, nền tảng, Python, phiên bản thư viện và SHA-256 của các tệp được chọn. Một dấu kiểm tra trùng khớp giúp đối chiếu tệp hiện tại với tệp đã dùng khi chạy. Nó không xác nhận một thuật toán an toàn.

Dấu | giữa các tập hợp tạo hợp của chúng. `expected_ids` ghi rõ test nào dự kiến đạt ở từng mốc. Chỉ kiểm tra tổng số có thể bỏ sót trường hợp một test mới đạt nhưng một test trước đó lại hỏng.

### Tạo từng tiến trình

[tools/capture.py · dòng 79–100](../tools/capture.py#L79-L100)

`sys.executable` chọn chính Python đang chạy. `shlex.split` tách chuỗi thành danh sách đối số. `subprocess.run` gom cả đầu ra thường và lỗi, chờ thoát rồi ghi tệp. check=False để mã có thể tự xử lý trạng thái 1 dự kiến ở V0–V4. Nếu kết quả khác dự kiến thì dừng và báo.

### question_6_code.py đo ECDSA

*project2/src/question_6_code.py · dòng 15–42*

Mỗi bước tạo cặp, ký và kiểm tra có thời điểm trước và sau. Lấy hiệu nhân 1.000 để chuyển giây sang mili giây. len(signature) tính số byte. Các lời gọi ECDSA dùng `lib.py`, có cả phần nhập và xuất khóa trong các hàm tương ứng.

### Cùng câu hỏi với RSA-PSS

*project2/src/question_6_code.py · dòng 45–85*

Bộ đo tạo khóa RSA 4096 bit. Phần ký tạo đối tượng băm SHA-256 rồi ký PSS. Phần kiểm tra dùng lại đối tượng băm đã có. Chú ý cách đo này khác với `verify_with_ecdsa` vốn tự băm thông điệp lại. Hai hàm được gọi ngay ở cuối tệp khi tệp được chạy.

### benchmark.py lấy trung vị

[tools/benchmark.py · dòng 1–21](../tools/benchmark.py#L1-L21)

Năm lần gọi `check_output` chạy bộ đo trong năm tiến trình riêng. Biểu thức chính quy tách hai độ dài chữ ký và sáu thời gian. zip(*rows) đổi năm hàng thành sáu nhóm theo cột. median lấy giá trị đứng giữa của mỗi nhóm năm lần đo.

Các khẳng định 96 và 512 là độ dài chữ ký quan sát được với cấu hình của bài. Thời gian phản ánh đúng những thao tác đã đặt trong khung đo, kể cả chi phí thư viện. Không dùng năm lượt đo để khẳng định mọi máy, mọi cấu hình hay độ an toàn tương đối.

**Tự trả lời**  
Muốn so sánh số đo của nhóm với số đo trên máy mình thì mở gì?

<details>
<summary>Đối chiếu lời giải</summary>

Mở evidence/A2/run-02/E23.txt và manifest.txt, rồi chạy python tools/benchmark.py trong đúng môi trường và ghi kết quả riêng.

</details>

<a id="bai-22"></a>

## 22. Tự đặt điểm dừng trong VS Code

Lần đầu tập, mở thư mục cyber trong WSL với Python có các thư viện ở project2/`requirements.txt`. Trong Terminal kiểm tra demo và test trước. Nếu dùng máy khác, xem bài 39 của giáo trình về việc khôi phục project2 từ bộ khung và chép bản V7 vào src.

~~~text
python demo_conversation.py
python -m unittest discover -s project2/tests -v
python tools/test_client.py -v
~~~

### Bài tập 1. Chọn một ca duy nhất

[tools/test_client.py · dòng 39–45](../tools/test_client.py#L39-L45)

Mở đúng project2/src/`messenger.py` và đặt chấm đỏ ở các dòng 165, 166, 198, 200, 201. Mở tools/`test_client.py` trong VS Code. Có thể dùng lựa chọn Debug Test bên cạnh phương thức nếu unittest đã được bật. Hoặc từ thư mục gốc chạy lệnh sau để dùng trình gỡ lỗi pdb có sẵn.

~~~text
python -m pdb tools/test_client.py DeliveryTests.test_tag_failure_on_new_and_pending_messages
~~~

Trong pdb, nhập từng dòng dưới đây. b tạo điểm dừng. c tiếp tục chạy. Lần đầu dừng ở 165 là gói thứ hai có tag sai. Điều kiện trên điểm dừng dưới đây chỉ dừng khi n bằng 0 và kho đang có khóa. Điều này bỏ qua cả bản lặp của tin thứ hai khi kho đã có một khóa đang chờ.

~~~text
b project2/src/messenger.py:165, n == 0 and bool(state["skipped"])
c
p n, state["Nr"], len(state["skipped"])
n
p len(state["skipped"]), len(self.conns["alice"]["skipped"])
disable 1
c
q
~~~

Trước lệnh pop, ba số lần lượt là 0, 2, 1. Lệnh n đứng riêng là next của pdb. Sau khi đi qua 165, hai số là 0 và 1. Lúc này cột thử đã mất X0, cột thật vẫn còn. disable 1 tắt điểm dừng đầu tiên của phiên pdb mới. Gõ c để chạy nốt test cho đến khi báo OK rồi q để thoát khi pdb quay về đầu. Nếu bấm q giữa chừng thì unittest có thể báo BdbQuit. Muốn chạy riêng test mà không dùng pdb, dùng lệnh sau.

~~~text
python tools/test_client.py DeliveryTests.test_tag_failure_on_new_and_pending_messages -v
~~~

### Bài tập 2. Tìm đúng hai lần thêm khóa

[tools/experiment.py · dòng 144–158](../tools/experiment.py#L144-L158)

Chạy cross trong pdb. Đặt điểm dừng ở dòng 160. Tại lần dừng đầu, Nr là 1 trên X. Lần dừng tiếp theo, Nr là 0 trên Z. Lệnh p in chỉ số và số mục hiện có ngay trước khi gán. Mỗi lần bấm c sẽ chạy tới mốc tiếp theo.

~~~text
python -m pdb tools/experiment.py cross v7
b project2/src/messenger.py:160
c
p state["Nr"], until, len(state["skipped"])
c
p state["Nr"], until, len(state["skipped"])
c
q
~~~

Hai bộ số dự kiến là (1, 2, 0) và (0, 1, 1). Khi chương trình kết thúc, pdb có thể quay về đầu để chạy lại. Dùng q để rời. Chỉ theo dõi bộ đếm và kích thước kho, tránh chụp cả state chứa khóa riêng khi làm minh chứng.

**Tự trả lời**  
Nếu bạn đã hiểu, hãy tự kể câu chuyện trong 30 giây mà không nhìn mã.

<details>
<summary>Đối chiếu lời giải</summary>

Alice gắn vị trí và chuỗi vào gói. Bob tính trước những khóa còn thiếu trên một bản thử và giữ chúng theo từng chuỗi. Khi gói đến muộn, Bob lấy đúng khóa đã để dành. Chỉ sau khi xác thực thành công Bob mới lưu thay đổi. Vì thế một bản lỗi tới trước chưa làm mất cơ hội đọc bản đúng.

</details>

## Đối chiếu một lần chạy V7

Mỗi hàng ghi kết quả sau khi một lời gọi kết thúc. 01–06 và 07–12 là hai phiên độc lập. Lượt 07 bắt đầu khi Alice đã gửi A1, A2 và Bob mới đọc A1. Giữa 08 và 09, Alice gửi thêm A3. Ns, Nr, PN và kho chờ thuộc máy đang thao tác.

| Lượt | Gói (chuỗi, n, pn) | Ns | Nr | PN | Kho chờ | Kết quả |
|---|---|---:|---:|---:|---|---|
| 01   Alice gửi A | X, 0, 0 | 1 | 0 | 0 | Trống | Đã trả gói |
| 02   Alice gửi B | X, 1, 0 | 2 | 0 | 0 | Trống | Đã trả gói |
| 03   Bob nhận B trước A | X, 1, 0 | 0 | 2 | 0 | X0 | Đọc được “Đổi sang phòng 305” |
| 04   Bob thử A có tag sai | X, 0, 0 | 0 | 2 | 0 | X0 | Từ chối, phiên giữ nguyên |
| 05   Bob nhận A đúng | X, 0, 0 | 0 | 2 | 0 | Trống | Đọc được “Phòng 302” |
| 06   Bob gặp lại A | X, 0, 0 | 0 | 2 | 0 | Trống | Từ chối, phiên giữ nguyên |
| 07   Bob gửi B1 sau A1 | Y, 0, 0 | 1 | 1 | 0 | Trống | Đã trả gói |
| 08   Alice đọc B1 | Y, 0, 0 | 0 | 1 | 2 | Trống | Đọc được “B1” |
| 09   Alice gửi A4 sau A3 | Z, 1, 2 | 2 | 1 | 2 | Trống | Đã trả gói |
| 10   Bob nhận A4 trước A2, A3 | Z, 1, 2 | 0 | 2 | 1 | X1, Z0 | Đọc được “A4” |
| 11   Bob đọc A2 của X | X, 1, 0 | 0 | 2 | 1 | Z0 | Đọc được “A2” |
| 12   Bob đọc A3 của Z | Z, 0, 2 | 0 | 2 | 1 | Trống | Đọc được “A3” |
