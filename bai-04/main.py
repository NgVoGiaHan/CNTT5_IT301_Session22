"""Chương trình menu dòng lệnh tính cước taxi Vinasun. Chạy: python main.py"""
from cuoc_taxi import LIMITS, RATES, NAMES, money, show_km, check_car, parse_km, tier_of, fare, many_trips


def show_menu(car):
    """Có sẵn. In menu chính kèm loại xe đang chọn."""
    print()
    print("===== VINASUN - TÍNH CƯỚC (%s) =====" % NAMES[car].upper())
    print("1. Xem bảng cước")
    print("2. Chọn loại xe")
    print("3. Tính cước một chuyến")
    print("4. Tính cước nhiều chuyến")
    print("5. Thoát")


def show_table(car):
    """Có sẵn. In bảng cước của loại xe car."""
    lows = [0] + LIMITS
    for k, rate in enumerate(RATES[car]):
        to = "đến " + show_km(LIMITS[k]) if k < len(LIMITS) else "trên " + show_km(lows[k])
        print("Bậc %d (%s): %s/km" % (k + 1, to, money(rate)))


def read_line(prompt):
    """Đọc một dòng; hết dữ liệu nhập thì trả None để chương trình dừng êm (không báo lỗi)."""
    try:
        return input(prompt)
    except EOFError:
        return None


def show_trip(tenths, tier, cost):
    """In một dòng chuyến: "<km> | bậc <b> | <cước>" (bậc hiển thị đếm từ 1)."""
    print(f"{show_km(tenths)} | bậc {tier + 1} | {money(cost)}")


def do_one_trip(car):
    """Chức năng 3: tính cước một chuyến."""
    tenths = parse_km(read_line("Quãng đường (km): ") or "")
    show_trip(tenths, tier_of(tenths), fare(car, tenths))


def do_many_trips(car):
    """Chức năng 4: tính cước nhiều chuyến; nhập sai thì chỉ báo lỗi, không in chuyến nào."""
    rows = many_trips(car, read_line("Các chuyến (cách nhau dấu chấm phẩy): ") or "")
    for tenths, tier, cost in rows:
        show_trip(tenths, tier, cost)
    print(f"Tổng {len(rows)} chuyến: {money(sum(cost for _, _, cost in rows))}")


def main():
    """Vòng lặp menu; bắt đầu với xe 4 chỗ; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    car = "4"
    while True:
        show_menu(car)
        choice = read_line("Chọn chức năng (1-5): ")
        if choice is None:
            break
        choice = choice.strip()
        if choice == "5":
            print("Tạm biệt!")
            break
        try:
            if choice == "1":
                show_table(car)
            elif choice == "2":
                car = check_car(read_line("Loại xe (4 hoặc 7): ") or "")
                print(f"Đang tính cho {NAMES[car]}")
            elif choice == "3":
                do_one_trip(car)
            elif choice == "4":
                do_many_trips(car)
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()
