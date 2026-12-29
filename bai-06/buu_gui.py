"""Tra số hiệu bưu gửi EMS của Bưu điện Việt Nam (VNPost): list xếp sẵn + tìm kiếm nhị phân và set; đo thời gian, bộ nhớ."""
from bisect import bisect_left
import random
import sys
import timeit


def make_codes():
    """Có sẵn. Dữ liệu mẫu: các số hiệu đang lưu kho, đã xếp tăng dần."""
    return ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN",
            "EE100200457VN", "EE100200493VN", "EE100200520VN"]


def check_code(text):
    """Số hiệu dạng EE + 9 chữ số + VN (không phân biệt hoa thường); trả chuỗi viết hoa.

    Ý tưởng: bỏ khoảng trắng hai đầu, đổi chữ hoa rồi kiểm tra đủ 13 ký tự: bắt đầu bằng EE, kết thúc bằng VN,
    9 ký tự ở giữa toàn chữ số ASCII. Độ phức tạp: O(1).
    """
    clean = str(text).strip().upper()
    middle = clean[2:11]
    if len(clean) != 13 or not clean.startswith("EE") or not clean.endswith("VN") or not (middle.isascii() and middle.isdigit()):
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    return clean


class Tracker:
    """Kho bưu gửi: codes là list luôn xếp tăng dần, code_set là set cùng nội dung (hai cấu trúc luôn khớp)."""

    def __init__(self, codes=()):
        self.codes = sorted(codes)
        self.code_set = set(self.codes)

    def has_list(self, code):
        """Có số hiệu trong list không: tìm vị trí bằng bisect rồi so một phần tử; không dùng in trên list.

        Ý tưởng: bisect_left chỉ cho VỊ TRÍ CHÈN (vị trí mà số hiệu sẽ nằm nếu có), kể cả khi số hiệu không có
        và vị trí đó có thể bằng len(codes). Nên phải kiểm tra vị trí còn trong list rồi so phần tử tại đó:
        "and" dừng sớm nên không đọc ngoài list. Độ phức tạp: O(log n), bộ nhớ phụ O(1).
        """
        position = bisect_left(self.codes, code)
        return position < len(self.codes) and self.codes[position] == code

    def has_set(self, code):
        """Có số hiệu trong set không.

        Ý tưởng: tra băm một lần. Độ phức tạp: O(1) trung bình.
        """
        return code in self.code_set

    def add(self, text):
        """Nhận bưu gửi vào kho; trả (số hiệu, vị trí trong list).

        Ý tưởng: chuẩn hóa và kiểm tra dạng, báo lỗi nếu đã có (tra set O(1)); tìm vị trí chèn bằng bisect_left
        rồi chèn vào list ở đúng vị trí (list vẫn xếp tăng dần) và thêm vào set (hai cấu trúc luôn khớp).
        Chỉ đổi dữ liệu sau khi mọi kiểm tra đã qua, nên lỗi không làm hai cấu trúc lệch nhau.
        Độ phức tạp: O(n) do list.insert dịch phần tử phía sau (tìm vị trí O(log n), set O(1)).
        """
        code = check_code(text)
        if code in self.code_set:
            raise ValueError(f"Số hiệu đã có: {code}")
        position = bisect_left(self.codes, code)
        self.codes.insert(position, code)
        self.code_set.add(code)
        return code, position

    def deliver(self, text):
        """Phát xong: bỏ số hiệu khỏi cả list và set; trả số hiệu.

        Ý tưởng: chuẩn hóa, báo lỗi nếu không có trong kho (tra set O(1)); tìm vị trí bằng bisect_left
        (số hiệu chắc chắn có nên vị trí đó đúng là nó) rồi xóa khỏi list và khỏi set.
        Độ phức tạp: O(n) do xóa khỏi list dịch phần tử phía sau (tìm vị trí O(log n), set O(1)).
        """
        code = check_code(text)
        if code not in self.code_set:
            raise ValueError(f"Không có số hiệu: {code}")
        position = bisect_left(self.codes, code)
        del self.codes[position]
        self.code_set.remove(code)
        return code

    def batch(self, text):
        """Kiểm tra nhiều số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy); trả (list có, list không có) theo thứ tự nhập.

        Ý tưởng: đổi dấu phẩy thành khoảng trắng rồi tách; không có số hiệu nào thì báo lỗi; chuẩn hóa TẤT CẢ
        trước (một số hiệu sai dạng thì cả lượt báo lỗi, không trả kết quả nửa vời); sau đó mỗi số hiệu
        tra bằng has_list và xếp vào danh sách "có" hoặc "không có" giữ thứ tự nhập.
        Độ phức tạp: O(m log n) cho m số hiệu trên kho n số hiệu.
        """
        parts = str(text).replace(",", " ").split()
        if not parts:
            raise ValueError("Chưa nhập số hiệu nào")
        codes = [check_code(part) for part in parts]
        found = []
        missing = []
        for code in codes:
            if self.has_list(code):
                found.append(code)
            else:
                missing.append(code)
        return found, missing


def benchmark(sizes=(100000, 200000, 400000), queries=20000):
    """Mỗi n một dòng (n, ms list nhị phân, ms set, KB list, KB set) cho cùng queries số hiệu ngẫu nhiên; hạt giống 20.

    Ý tưởng: với mỗi n dựng kho n số hiệu ngẫu nhiên (random.Random(20)) và queries số hiệu ngẫu nhiên để tra,
    việc dựng dữ liệu nằm NGOÀI phần tính giờ; timeit bấm giờ một lần chạy cả queries lần tra bằng has_list
    rồi bằng has_set trên đúng cùng danh sách số hiệu. Bộ nhớ lấy bằng sys.getsizeof của hai cấu trúc
    (chỉ tính bản thân list và set; các chuỗi số hiệu dùng chung cho cả hai nên không đưa vào so sánh).
    Độ phức tạp: dựng O(n log n), mỗi lần đo O(queries log n) cho list và O(queries) cho set.
    """
    rows = []
    for n in sizes:
        rng = random.Random(20)
        tracker = Tracker("EE%09dVN" % number for number in rng.sample(range(10 ** 9), n))
        probes = ["EE%09dVN" % rng.randrange(10 ** 9) for _ in range(queries)]
        list_ms = timeit.timeit(lambda: [tracker.has_list(probe) for probe in probes], number=1) * 1000
        set_ms = timeit.timeit(lambda: [tracker.has_set(probe) for probe in probes], number=1) * 1000
        rows.append((n, list_ms, set_ms, round(sys.getsizeof(tracker.codes) / 1024), round(sys.getsizeof(tracker.code_set) / 1024)))
    return rows
