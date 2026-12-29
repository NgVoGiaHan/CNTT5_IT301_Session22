# Phân tích và thiết kế: tra bưu gửi VNPost

## 1. Input / Output

Quy ước: mọi dữ liệu nhập là chuỗi `str`; số hiệu dạng `EE` + 9 chữ số + `VN`, không phân biệt hoa thường (`ee100200400vn` -> `EE100200400VN`). `Tracker` giữ `codes` (list luôn xếp tăng dần) và `code_set` (set cùng nội dung). Hàm nghiệp vụ (`buu_gui.py`) không `input()`/`print()`; khi dữ liệu sai chúng `raise ValueError(thông báo)`, `main.py` bắt lại và in `Lỗi: <thông báo>` nên chương trình không dừng vì lỗi.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem bưu gửi trong kho | không | mỗi số hiệu một dòng `<vị trí>. <số hiệu>`, vị trí từ 0 (`0. EE100200301VN` ... `7. EE100200520VN`) | không có lỗi nhập |
| 2. Nhận bưu gửi (`Tracker.add`) | số hiệu (`str`) | `Đã nhận EE100200400VN ở vị trí 4`; số hiệu được chèn đúng chỗ để list vẫn xếp tăng dần và được thêm vào set | Số hiệu đã có (kể cả viết khác kiểu hoa thường) -> `Lỗi: Số hiệu đã có: EE100200315VN`; sai dạng (`EE10020031VN`, `EA...`, `...US`, có chữ cái, rỗng) -> `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. Bẫy 2: nhỏ hơn mọi số hiệu vào vị trí 0, lớn hơn mọi số hiệu vào vị trí cuối (`len`), không lỗi chỉ số. Bẫy 3: mọi lỗi không đổi dữ liệu |
| 3. Phát xong bưu gửi (`Tracker.deliver`) | số hiệu (`str`) | `Đã phát EE100200301VN`; bỏ khỏi cả list và set | Không có trong kho (kể cả số hiệu đã phát rồi) -> `Lỗi: Không có số hiệu: EE100200301VN`; sai dạng -> `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. Bẫy 3: list và set luôn khớp |
| 4. Kiểm tra hàng loạt (`Tracker.batch`) | các số hiệu cách nhau bởi khoảng trắng hoặc dấu phẩy (`str`) | `Có 2/3 số hiệu trong kho` và, nếu thiếu, `Không có: EE100200301VN` (các số hiệu thiếu cách nhau bằng dấu phẩy, theo thứ tự nhập) | Bẫy 4: danh sách rỗng (`" ,"`) -> `Lỗi: Chưa nhập số hiệu nào`; một số hiệu sai dạng làm cả lượt báo `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`, không in kết quả nào |
| 5. Đo so sánh (`benchmark`) | không; n = 100.000, 200.000, 400.000, 20.000 lần tra | bảng `n \| list nhị phân (ms) \| set (ms) \| list (KB) \| set (KB)`, mỗi n một dòng | Bẫy 5: dữ liệu dựng ngoài phần tính giờ; cùng danh sách số hiệu tra cho cả hai cách |
| 6. Thoát | không | `Kho còn 8 bưu gửi. Tạm biệt!` (số bưu gửi còn trong kho lúc thoát) | Lựa chọn menu sai (chữ, rỗng, số khác): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` và hiện lại menu |

Bẫy 1 và 5 nằm ở `has_list`: `has_list("EE100200400VN")` trên kho mẫu trả `False` dù `bisect_left` trả vị trí 4 (chỉ là vị trí chèn); `has_list` không dùng `in` và không vòng lặp; 60.000 lần tra trên 300.000 số hiệu xong trong 2 giây.

## 2. Luồng chương trình

```
main():
    tracker <- Tracker(make_codes())             # list đã xếp + set cùng nội dung
    lặp:
        in menu; đọc lựa chọn
        "6": in "Kho còn <len(codes)> bưu gửi. Tạm biệt!"; dừng
        thử:
            "1": với vị trí i, số hiệu c trong codes: in "<i>. <c>"
            "2": code, i <- tracker.add(đọc số hiệu); in "Đã nhận <code> ở vị trí <i>"
            "3": in "Đã phát <tracker.deliver(đọc số hiệu)>"
            "4": found, missing <- tracker.batch(đọc các số hiệu)
                 in "Có <len(found)>/<tổng> số hiệu trong kho"; nếu missing: in "Không có: <các số hiệu>"
            "5": in tiêu đề bảng; với mỗi dòng của benchmark(): in n, ms list, ms set, KB list, KB set
            khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
        nếu ValueError: in "Lỗi: <thông báo>"      # chương trình KHÔNG dừng

add(text):     code <- check_code(text); nếu code trong code_set: lỗi "Số hiệu đã có"
               i <- bisect_left(codes, code); codes.insert(i, code); code_set.add(code); trả (code, i)
deliver(text): code <- check_code(text); nếu code không trong code_set: lỗi "Không có số hiệu"
               i <- bisect_left(codes, code); xóa codes[i]; code_set.remove(code); trả code
```

Hai cấu trúc chỉ được sửa **sau khi** mọi kiểm tra đã qua, và sửa cả hai trong cùng một hàm, nên chúng luôn khớp (`codes == sorted(code_set)`), kể cả sau các lần báo lỗi.

## 3. has_list và deliver: giải thuật, chạy tay

**`has_list(code)` từng bước:**
- B1: `position = bisect_left(self.codes, code)`: vị trí **chèn** `code` để list vẫn xếp tăng dần (vị trí đầu tiên mà `codes[position] >= code`).
- B2: Nếu `position >= len(self.codes)` thì `code` lớn hơn mọi số hiệu: trả `False` (không đọc `codes[position]` vì sẽ vượt list).
- B3: Nếu không, so đúng **một** phần tử: trả `codes[position] == code`.

Hai điều kiện nối bằng `and` (`position < len(self.codes) and self.codes[position] == code`), nên khi B2 đã sai thì B3 không được tính. Vị trí chèn không có nghĩa là "có": cần B3 mới biết số hiệu đang tìm có nằm tại đó hay không (bẫy 1).

Kho mẫu 8 số hiệu (vị trí 0 đến 7): `EE100200301VN, ...315, ...342, ...388, ...410, ...457, ...493, ...520`.

**Chạy tay 1: số hiệu có, `EE100200388VN`.** `bisect_left` chạy với `lo = 0`, `hi = 8`:

| lo | hi | mid | codes[mid] | `codes[mid] < code`? | Quyết định |
|---|---|---|---|---|---|
| 0 | 8 | 4 | ...410 | không (410 > 388) | `hi = 4` |
| 0 | 4 | 2 | ...342 | có | `lo = 3` |
| 3 | 4 | 3 | ...388 | không (bằng) | `hi = 3` |

`lo = hi = 3` nên `position = 3`. B2: `3 < 8` đúng. B3: `codes[3] == "EE100200388VN"` đúng. Trả `True`.

**Chạy tay 2: số hiệu lớn hơn mọi số hiệu, `EE100200999VN`.**

| lo | hi | mid | codes[mid] | `codes[mid] < code`? | Quyết định |
|---|---|---|---|---|---|
| 0 | 8 | 4 | ...410 | có | `lo = 5` |
| 5 | 8 | 6 | ...493 | có | `lo = 7` |
| 7 | 8 | 7 | ...520 | có | `lo = 8` |

`position = 8 = len(codes)`. B2: `8 < 8` sai, `and` dừng, trả `False` mà **không** đọc `codes[8]` (nếu bỏ kiểm tra vị trí sẽ có `IndexError`). Một ví dụ khác, `EE100200400VN` (nằm giữa kho và không có trong kho): `bisect_left` cho `position = 4`, B2: `4 < 8` đúng, B3: `codes[4] = ...410` khác `...400` nên trả `False` (đúng, không có), dù vị trí 4 hợp lệ: đây là bẫy 1, vị trí chèn không phải là "có".

**`deliver(text)` từng bước, ví dụ `deliver("ee100200342vn")`:**
- B1: `code = check_code(text)` = `EE100200342VN` (bỏ khoảng trắng, chữ hoa, kiểm tra dạng).
- B2: Nếu `code` không có trong `code_set` thì báo `Không có số hiệu: <code>` (tra set O(1)).
- B3: `position = bisect_left(codes, code)`: ở đây `...342` có trong kho nên vị trí này đúng là vị trí của nó. Tìm: `lo = 0`, `hi = 8`: `mid = 4` (410 không nhỏ hơn 342) `hi = 4`; `mid = 2` (342 không nhỏ hơn 342) `hi = 2`; `mid = 1` (315 nhỏ hơn 342) `lo = 2`; `position = 2`.
- B4: `del codes[2]` (các phần tử phía sau dịch lên) và `code_set.remove(code)`; trả `code`. Kho còn 7: `...301, ...315, ...388, ...410, ...457, ...493, ...520`.

## 4. Số đo và Big-O

Phiên bản Python, máy đo: Python 3.12.3, Linux x86_64 (sandbox). Chức năng 5 (n số hiệu ngẫu nhiên, 20.000 lần tra, hạt giống 20, các số tra gần như đều **không có** trong kho; thời gian là một lần chạy cả 20.000 lần tra):

| n | list nhị phân (ms) | set (ms) | list (KB) | set (KB) |
|---|---|---|---|---|
| 100.000 | 21,1 | 4,0 | 782 | 4096 |
| 200.000 | 28,0 | 4,4 | 1586 | 8192 |
| 400.000 | 32,9 | 4,6 | 3215 | 16384 |

(Ba lần chạy cho kết quả rất gần nhau: ví dụ n = 400.000 ra 32,9 / 33,0 / 32,3 ms cho list và 4,6 / 4,6 / 4,3 ms cho set.)

Nhận xét:
- **Thời gian tra**: set luôn nhanh hơn, từ khoảng 5 lần (n = 100.000) đến khoảng 7 lần (n = 400.000). Khi n gấp đôi, thời gian của list tăng chậm (khoảng 1,2 đến 1,3 lần, đúng quy luật O(log n): thêm một bước nhị phân), còn set gần như không đổi (dao động quanh 4 đến 4,6 ms, đúng O(1)).
- **Bộ nhớ**: list nhỏ hơn set khoảng **5 lần** (782 KB so với 4096 KB), vì list chỉ lưu một con trỏ cho mỗi số hiệu, còn set là bảng băm phải để trống nhiều ô để tra nhanh và bảng luôn tăng theo lũy thừa của 2 (4096, 8192, 16384 KB). `sys.getsizeof` chỉ đo bản thân list/set; các chuỗi số hiệu dùng chung cho cả hai nên không đưa vào so sánh.

Chi phí thao tác khác trên kho 400.000 số hiệu (đo thêm, một thao tác ở giữa kho):
- chèn rồi xóa một số hiệu ở giữa **list**: khoảng 102 µs (cả cặp, do phải dịch phần tử phía sau);
- thêm rồi xóa trong **set**: khoảng 0,34 µs (khoảng 300 lần nhanh hơn);
- lấy toàn bộ số hiệu **theo thứ tự**: list đã xếp sẵn, chỉ cần duyệt (sao chép list 400.000 phần tử mất khoảng 18 ms); set phải `sorted(set)`: khoảng **252 ms** (khoảng 14 lần chậm hơn).

**Big-O** (n số hiệu trong kho):

| Thao tác | List xếp sẵn + bisect | Set |
|---|---|---|
| Tra (có hay không) | **O(log n)** (nhị phân) | **O(1)** trung bình |
| Nhận (thêm) | **O(n)**: tìm vị trí O(log n) nhưng `insert` dịch các phần tử phía sau | **O(1)** trung bình |
| Phát xong (xóa) | **O(n)**: tìm vị trí O(log n) nhưng `del` dịch các phần tử phía sau | **O(1)** trung bình |
| Liệt kê theo thứ tự | **O(n)** (đã xếp sẵn) | **O(n log n)** (phải xếp) |
| Tìm số hiệu kế tiếp / lân cận | **O(log n)** (`bisect`) | **O(n)** (duyệt hết) |
| Bộ nhớ | thấp (một con trỏ mỗi số hiệu) | cao (khoảng 5 lần ở các cỡ đã đo) |

Lưu ý: `Tracker` giữ **cả hai** nên nhận và phát xong của lớp là O(n) (do phần list), còn tra có thể chọn `has_set` (O(1)) hoặc `has_list` (O(log n)); mỗi bưu gửi tốn bộ nhớ ở cả hai cấu trúc (khoảng 20 MB cho 400.000 số hiệu: 3,2 MB cho list và 16 MB cho set).

## 5. Chọn list hay set

**Nên chọn list xếp sẵn dù tra chậm hơn set khi:**
1. **Cần liệt kê theo thứ tự thường xuyên** (như chức năng 1: in kho theo thứ tự số hiệu): list đã sẵn thứ tự, O(n); set phải xếp mỗi lần, O(n log n) (đo: khoảng 252 ms so với 18 ms ở 400.000 số hiệu).
2. **Cần tìm số hiệu kế tiếp, lân cận, hay một khoảng số hiệu** (ví dụ "bưu gửi tiếp theo cần phát", "mọi số hiệu từ ... đến ..."): `bisect` làm trong O(log n) rồi đọc các phần tử liền kề; set không có khái niệm thứ tự nên phải duyệt cả kho.
3. **Bộ nhớ hạn chế**: list nhỏ hơn khoảng 5 lần ở mọi cỡ đã đo (3,2 MB so với 16 MB ở 400.000 số hiệu), có ý nghĩa khi máy ở bưu cục cấu hình thấp hoặc kho lên tới hàng triệu số hiệu.
4. Kho **ít thay đổi trong ngày** (nhận và phát thưa) thì chi phí O(n) của chèn và xóa trong list (khoảng 0,1 ms một thao tác ở 400.000 số hiệu) hầu như không đáng kể.

**Nên chọn set khi** chủ yếu chỉ hỏi "có hay không" với số lượng tra rất lớn (kiểm tra hàng loạt cuối ca: nhanh hơn khoảng 5 đến 7 lần), hoặc nhận và phát xong rất dồn dập (mỗi lần O(1)).

**Đề xuất cho bưu cục:** giữ `Tracker` với **cả hai cấu trúc khớp nhau** như thiết kế của đề, vì mỗi cấu trúc phục vụ đúng việc của nó: dùng `has_set` cho kiểm tra hàng loạt và quét khi nhận hàng (tra nhiều, chỉ cần có/không), dùng list xếp sẵn cho hiển thị theo thứ tự và truy vấn kế tiếp. Chi phí là khoảng 20 MB bộ nhớ cho 400.000 số hiệu, chấp nhận được với kho cỡ vài trăm nghìn. Nếu máy bưu cục có bộ nhớ rất hạn chế hoặc kho lớn hơn nhiều, giữ chỉ list xếp sẵn (tra O(log n), chậm hơn set vài lần nhưng vẫn thuộc hàng mili giây cho hàng chục nghìn lần tra).
