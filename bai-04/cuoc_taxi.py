"""Tính cước taxi Vinasun theo bậc quãng đường: tra bậc bằng bisect, cước lũy tiến theo từng bậc."""
from bisect import bisect_left

LIMITS = [10, 100, 300]  # ngưỡng bậc theo đơn vị 0,1 km: đến 1 km, đến 10 km, đến 30 km, trên 30 km
RATES = {"4": [12000, 15800, 13600, 11000], "7": [13000, 17600, 15000, 12400]}  # đồng/km mỗi bậc
NAMES = {"4": "xe 4 chỗ", "7": "xe 7 chỗ"}


def money(value):
    """Có sẵn. 188200 -> "188.200đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def show_km(tenths):
    """Có sẵn. 125 -> "12.5 km"."""
    return "%d.%d km" % (tenths // 10, tenths % 10)


def check_car(text):
    """Loại xe "4" hoặc "7"; trả chuỗi đã bỏ khoảng trắng.

    Ý tưởng: bỏ khoảng trắng hai đầu rồi so với các khóa của bảng RATES; ngoài "4", "7" thì báo lỗi.
    Độ phức tạp: O(1).
    """
    clean = str(text).strip()
    if clean not in RATES:
        raise ValueError("Loại xe phải là 4 hoặc 7")
    return clean


def parse_km(text):
    """Đọc quãng đường "12.5" (tối đa một chữ số thập phân, 0.1 đến 999.9); trả số nguyên theo đơn vị 0,1 km.

    Ý tưởng: tách phần nguyên và phần thập phân tại dấu chấm, kiểm tra từng phần chỉ gồm chữ số
    (phần thập phân đúng một chữ số nếu có dấu chấm), rồi ghép thành số nguyên đơn vị 0,1 km
    (12.5 -> 12 * 10 + 5 = 125) để tránh sai số số thực. Dấu phẩy, "5.", ".5", số âm, chữ đều bị loại.
    Độ phức tạp: O(độ dài chuỗi).
    """
    message = "Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân"
    clean = str(text).strip()
    whole, dot, fraction = clean.partition(".")
    if not (whole.isascii() and whole.isdigit()):
        raise ValueError(message)
    if dot and not (len(fraction) == 1 and fraction.isascii() and fraction.isdigit()):
        raise ValueError(message)
    tenths = int(whole) * 10 + (int(fraction) if dot else 0)
    if not 1 <= tenths <= 9999:
        raise ValueError(message)
    return tenths


def tier_of(tenths):
    """Bậc (0 đến 3) của quãng đường; ngưỡng thuộc bậc dưới ("đến 10 km" gồm 10 km). Dùng bisect, không if.

    Ý tưởng: bisect_left trả vị trí chèn bên TRÁI các phần tử bằng tenths trong LIMITS, nên đúng ngưỡng
    (tenths bằng một giá trị của LIMITS) thuộc bậc dưới: 10 -> 0, 11 -> 1, 100 -> 1, 101 -> 2, 301 -> 3.
    bisect_right sẽ cho kết quả sai (đẩy đúng ngưỡng lên bậc trên).
    Độ phức tạp: O(log k) cho k ngưỡng (ở đây k = 3, thực tế hằng số).
    """
    return bisect_left(LIMITS, tenths)


def fare(car, tenths):
    """Cước lũy tiến (đồng): mỗi bậc tính phần quãng đường nằm trong bậc đó nhân đơn giá của bậc.

    Ý tưởng: bậc t = tier_of(tenths); với mỗi bậc k từ 0 đến t, phần quãng đường trong bậc là
    min(tenths, cận trên bậc k) - cận dưới bậc k (cận trên của bậc cuối là chính tenths). Cước bậc k là
    phần đó (đơn vị 0,1 km) nhân đơn giá đồng/km rồi chia nguyên 10, cộng các bậc lại.
    Độ phức tạp: O(số bậc) = O(1) với bảng cước cố định.
    """
    lows = [0] + LIMITS
    highs = LIMITS + [tenths]
    total = 0
    for k in range(tier_of(tenths) + 1):
        part = min(tenths, highs[k]) - lows[k]  # phần quãng đường nằm trong bậc k (đơn vị 0,1 km)
        total += part * RATES[car][k] // 10
    return total


def many_trips(car, text):
    """Đọc "12.5; 0.8; 31" (bỏ phần rỗng); trả list (quãng đường, bậc, cước). Sai một chuyến thì báo "Chuyến thứ <k>: <lỗi>".

    Ý tưởng: tách theo dấu chấm phẩy, bỏ phần rỗng, đánh số các chuyến còn lại từ 1; mỗi chuyến đọc bằng
    parse_km rồi tính tier_of và fare. Gặp chuyến sai thì báo ngay (kèm số thứ tự), không trả kết quả nào,
    nên không có chuyến nào bị tính dở. Không nhập chuyến nào thì báo "Chưa nhập chuyến nào".
    Độ phức tạp: O(m) cho m chuyến (mỗi chuyến O(1)).
    """
    parts = [part.strip() for part in str(text).split(";") if part.strip() != ""]
    if not parts:
        raise ValueError("Chưa nhập chuyến nào")
    rows = []
    for number, part in enumerate(parts, start=1):
        try:
            tenths = parse_km(part)
        except ValueError as error:
            raise ValueError(f"Chuyến thứ {number}: {error}")
        rows.append((tenths, tier_of(tenths), fare(car, tenths)))
    return rows
