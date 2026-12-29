# Phân tích và thiết kế: cước taxi Vinasun

## 1. Input / Output

Quy ước: mọi dữ liệu nhập là chuỗi `str`. Quãng đường lưu theo đơn vị **0,1 km** (12.5 km là `125`). Hàm nghiệp vụ (`cuoc_taxi.py`) không `input()`/`print()`; khi dữ liệu sai chúng `raise ValueError(thông báo)`, `main.py` bắt lại và in `Lỗi: <thông báo>` nên chương trình không dừng vì lỗi. Chương trình bắt đầu với xe 4 chỗ.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem bảng cước | không | 4 dòng của loại xe đang chọn: `Bậc 1 (đến 1.0 km): 12.000đ/km`, ..., `Bậc 4 (trên 30.0 km): 11.000đ/km` | không có lỗi nhập |
| 2. Chọn loại xe (`check_car`) | menu phụ: `4` hoặc `7` (`str`) | `Đang tính cho xe 7 chỗ`; menu chính in lại với `(XE 7 CHỖ)` | Loại xe khác (`5`, chữ, rỗng) -> `Lỗi: Loại xe phải là 4 hoặc 7`; loại xe đang chọn giữ nguyên |
| 3. Tính cước một chuyến (`parse_km`, `tier_of`, `fare`) | quãng đường km (`str`) | `12.5 km \| bậc 3 \| 188.200đ` | Bẫy 1: đúng ngưỡng 1, 10, 30 km thuộc bậc dưới (`10.0 km \| bậc 2 \| 154.200đ`), 10.1 km mới sang bậc 3 (`155.560đ`). Bẫy 2: `0`, `0.0`, `1000`, `12.55`, `1,5`, `5.`, `.5`, `-3`, chữ, rỗng -> `Lỗi: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân`, không tính. Bẫy 3: cước lũy tiến, mỗi bậc chỉ tính phần quãng đường nằm trong bậc |
| 4. Tính cước nhiều chuyến (`many_trips`) | các chuyến cách nhau dấu chấm phẩy (`str`), ví dụ `12.5; 0.8; 31` | mỗi chuyến một dòng như chức năng 3, rồi `Tổng 3 chuyến: 703.100đ` (xe 7 chỗ) | Phần rỗng (`;;`) được bỏ qua. Bẫy 4: một chuyến sai -> `Lỗi: Chuyến thứ 2: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân` (số thứ tự đếm trong các chuyến không rỗng), **không in gì khác**, không in tổng. Không có chuyến nào (`" ; "`) -> `Lỗi: Chưa nhập chuyến nào`. Bẫy 5: 100.000 chuyến trong 2 giây (đo: khoảng 0,27 giây) |
| 5. Thoát | không | `Tạm biệt!` | Lựa chọn menu sai (chữ, rỗng, số khác): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hiện lại menu |

Hàm nghiệp vụ:

| Hàm | Đầu vào | Trả về |
|---|---|---|
| `check_car(text)` | `str` | `"4"` hoặc `"7"` (đã bỏ khoảng trắng); sai -> `ValueError("Loại xe phải là 4 hoặc 7")` |
| `parse_km(text)` | `str` | `int` theo đơn vị 0,1 km, từ 1 đến 9999 (`" 12.5 "` -> 125, `"10"` -> 100, `"3.0"` -> 30); sai -> `ValueError` như bẫy 2 |
| `tier_of(tenths)` | `int` | bậc 0 đến 3 (ngưỡng thuộc bậc dưới), chỉ một dòng `bisect_left`, không `if`, không vòng lặp |
| `fare(car, tenths)` | `str`, `int` | cước lũy tiến (đồng), `int` |
| `many_trips(car, text)` | `str`, `str` | list `(quãng đường, bậc, cước)`; sai -> `ValueError("Chuyến thứ <k>: <lỗi>")` hoặc `ValueError("Chưa nhập chuyến nào")` |

## 2. Luồng chương trình và menu phụ

```
main():
    car <- "4"                                    # bắt đầu với xe 4 chỗ
    lặp:
        in menu chính (kèm loại xe đang chọn); đọc lựa chọn
        "5": in "Tạm biệt!"; dừng
        thử:
            "1": in bảng cước của car
            "2": menu phụ: đọc "Loại xe (4 hoặc 7)" -> car <- check_car(...); in "Đang tính cho xe <4/7> chỗ"
            "3": tenths <- parse_km(đọc km); in "<km> | bậc <tier_of + 1> | <money(fare(car, tenths))>"
            "4": rows <- many_trips(car, đọc các chuyến)       # kiểm tra mọi chuyến TRƯỚC khi in
                 in từng dòng chuyến; in "Tổng <n> chuyến: <money(tổng cước)>"
            khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
        nếu ValueError: in "Lỗi: <thông báo>"       # chương trình KHÔNG dừng, loại xe không đổi
```

Ở chức năng 2, `car` chỉ được gán **sau khi** `check_car` thành công, nên nhập sai không làm mất loại xe đang chọn. Ở chức năng 4, `many_trips` trả list hoặc báo lỗi trước khi vòng in bắt đầu, nên một chuyến sai thì chỉ có dòng lỗi.

## 3. bisect_left hay bisect_right: bảng bậc

`LIMITS = [10, 100, 300]` (đơn vị 0,1 km, tức 1, 10, 30 km). Bậc đúng: đến 1 km là bậc 0, đến 10 km là bậc 1, đến 30 km là bậc 2, trên 30 km là bậc 3; **ngưỡng thuộc bậc dưới** ("đến 10 km" gồm cả 10 km).

| Quãng đường | tenths | `bisect_left(LIMITS, tenths)` | `bisect_right(LIMITS, tenths)` | Bậc đúng |
|---|---|---|---|---|
| 1 km | 10 | **0** | 1 | 0 |
| 1.1 km | 11 | **1** | 1 | 1 |
| 10 km | 100 | **1** | 2 | 1 |
| 10.1 km | 101 | **2** | 2 | 2 |
| 30 km | 300 | **2** | 3 | 2 |
| 30.1 km | 301 | **3** | 3 | 3 |

Chọn **`bisect_left`**: nó trả vị trí chèn **bên trái** các phần tử bằng `tenths`, nên khi `tenths` đúng bằng một ngưỡng thì nó nằm **trước** ngưỡng đó (bậc dưới). `bisect_right` trả vị trí bên phải các phần tử bằng nhau nên đẩy đúng ngưỡng lên bậc trên (sai ở các dòng 1, 3, 5 của bảng): đó chính là lỗi "chuyến đúng 10 km bị tính sang bậc 3" của phần mềm cũ (dấu `<` trong chuỗi `if … elif` làm điều tương tự). Vì `tier_of` chỉ là `return bisect_left(LIMITS, tenths)`, không `if`, không vòng lặp, nên quy tắc "đến" nằm đúng ở lựa chọn `bisect_left`.

## 4. Cước lũy tiến: giải thuật, chạy tay 12.5 km

**Giải thuật từng bước** (`fare(car, tenths)`):
- B1: `lows = [0] + LIMITS` (cận dưới mỗi bậc: 0, 10, 100, 300); `highs = LIMITS + [tenths]` (cận trên mỗi bậc: 10, 100, 300, và chính `tenths` cho bậc cuối).
- B2: `t = tier_of(tenths)`: bậc của quãng đường; chỉ các bậc 0 đến `t` có quãng đường rơi vào, các bậc trên bỏ qua.
- B3: Với mỗi bậc `k` từ 0 đến `t`: `part = min(tenths, highs[k]) - lows[k]` (phần quãng đường nằm trong bậc k, đơn vị 0,1 km); cước bậc k là `part * RATES[car][k] // 10` (đơn giá đồng/km, quãng đường tính theo 0,1 km nên chia 10).
- B4: Cộng cước các bậc, trả tổng.

**Chạy tay 12.5 km, xe 4 chỗ** (`tenths = 125`, `RATES["4"] = [12000, 15800, 13600, 11000]`):

| Bậc k | Cận dưới - cận trên | Phần quãng đường trong bậc `min(125, cận trên) - cận dưới` | Cước `phần x đơn giá // 10` |
|---|---|---|---|
| 0 | 0 đến 10 | min(125, 10) - 0 = 10 (1 km) | 10 x 12000 // 10 = 12.000 |
| 1 | 10 đến 100 | min(125, 100) - 10 = 90 (9 km) | 90 x 15800 // 10 = 142.200 |
| 2 | 100 đến 300 | min(125, 300) - 100 = 25 (2,5 km) | 25 x 13600 // 10 = 34.000 |
| 3 | trên 300 | `tier_of(125) = 2` nên không xét bậc 3 | 0 |

Tổng: 12.000 + 142.200 + 34.000 = **188.200đ**, đúng `12.5 km | bậc 3 | 188.200đ`. Kiểm tra thêm: 10.0 km là 12.000 + 90 x 15800 // 10 = 12.000 + 142.200 = **154.200đ** (bậc 2, không có phần bậc 3); 10.1 km thêm 1 x 13600 // 10 = 1.360 nên **155.560đ**; xe 7 chỗ 12.5 km: 13.000 + 158.400 + 37.500 = **208.900đ**. Nhân cả chuyến 12.5 km với đơn giá bậc cuối sẽ cho 12,5 x 13.600 = 170.000đ, sai (bẫy 3).

**Vì sao lưu theo 0,1 km thay vì số thực?** Số thực nhị phân không biểu diễn đúng nhiều số thập phân: `0.1 * 3` là `0.30000000000000004` chứ không phải `0.3`, nên `0.1 * 3 == 0.3` là `False`. Với quãng đường dạng số thực, phép so sánh với ngưỡng (đặc biệt "đúng bằng 10 km") và việc cộng, nhân với đơn giá có thể lệch ở chữ số cuối, kéo một chuyến đúng ngưỡng sang bậc sai hoặc làm cước lệch vài đồng. Đổi quãng đường thành **số nguyên theo 0,1 km** (12.5 -> 125) thì mọi phép so sánh với ngưỡng, phép trừ lấy phần trong bậc, và phép nhân với đơn giá đều là số nguyên, **chính xác tuyệt đối**; chỉ cuối cùng mới chia nguyên cho 10 (`//`). Số tiền cũng là số nguyên đồng, không có số lẻ.

## 5. Thêm bậc mới; Big-O

**Thêm một bậc mới vào bảng cước** (ví dụ thêm ngưỡng "đến 100 km" và tách riêng bậc trên 100 km):

- Với `bisect`: chỉ sửa **dữ liệu**: thêm một số vào `LIMITS` (ví dụ `[10, 100, 300, 1000]`) và thêm một đơn giá vào cuối mỗi list trong `RATES`. Các hàm `tier_of` (`bisect_left` trên `LIMITS`), `fare` (vòng lặp qua các bậc dùng `LIMITS`) và `show_table` (đã viết chung cho mọi số bậc) **không phải sửa dòng nào**.
- Với chuỗi `if … elif` cũ: phải thêm một nhánh `elif` mới vào chuỗi điều kiện, **giữ đúng thứ tự** các nhánh (và đúng `<` hay `<=` ở từng nhánh); phải thêm phần tính cước cho bậc mới vào phép tính từng bậc; dễ quên một chỗ hoặc đảo thứ tự nhánh. Mỗi lần đổi bảng cước là sửa cả logic chứ không chỉ dữ liệu, như đề đã nêu.

**Big-O tra bậc:**
- `tier_of` dùng tìm nhị phân trên list ngưỡng: **O(log k)** cho k ngưỡng (k = 3 nên thực tế là hằng số, ít bước), so với chuỗi `if … elif`: **O(k)** (xét lần lượt từng nhánh trong trường hợp xấu nhất). Khi bảng cước có nhiều bậc, nhị phân ít bước hơn hẳn.
- `fare`: duyệt tối đa k + 1 bậc, **O(k)**, với bảng cố định là O(1). `many_trips` cho m chuyến: **O(m)** thời gian và O(m) bộ nhớ cho list kết quả; đo 100.000 chuyến mất khoảng 0,27 giây (giới hạn 2 giây).
