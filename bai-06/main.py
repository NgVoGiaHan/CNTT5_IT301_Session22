"""Chương trình menu dòng lệnh tra bưu gửi VNPost. Chạy: python main.py"""
from buu_gui import Tracker, make_codes, check_code, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPOST - TRA BƯU GỬI EMS =====")
    print("1. Xem bưu gửi trong kho")
    print("2. Nhận bưu gửi")
    print("3. Phát xong bưu gửi")
    print("4. Kiểm tra hàng loạt")
    print("5. Đo so sánh list và set")
    print("6. Thoát")


def read_line(prompt):
    """Đọc một dòng; hết dữ liệu nhập thì trả None để chương trình dừng êm (không báo lỗi)."""
    try:
        return input(prompt)
    except EOFError:
        return None


def do_batch(tracker):
    """Chức năng 4: kiểm tra hàng loạt, in số có trên tổng và các số hiệu thiếu (nếu có)."""
    found, missing = tracker.batch(read_line("Các số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy): ") or "")
    print(f"Có {len(found)}/{len(found) + len(missing)} số hiệu trong kho")
    if missing:
        print("Không có: " + ", ".join(missing))


def do_benchmark():
    """Chức năng 5: đo so sánh list nhị phân và set."""
    print("n | list nhị phân (ms) | set (ms) | list (KB) | set (KB)")
    for n, list_ms, set_ms, list_kb, set_kb in benchmark():
        print(f"{n} | {list_ms:.1f} | {set_ms:.1f} | {list_kb} | {set_kb}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    tracker = Tracker(make_codes())
    while True:
        show_menu()
        choice = read_line("Chọn chức năng (1-6): ")
        if choice is None:
            break
        choice = choice.strip()
        if choice == "6":
            print(f"Kho còn {len(tracker.codes)} bưu gửi. Tạm biệt!")
            break
        try:
            if choice == "1":
                for position, code in enumerate(tracker.codes):
                    print(f"{position}. {code}")
            elif choice == "2":
                code, position = tracker.add(read_line("Số hiệu: ") or "")
                print(f"Đã nhận {code} ở vị trí {position}")
            elif choice == "3":
                print(f"Đã phát {tracker.deliver(read_line('Số hiệu: ') or '')}")
            elif choice == "4":
                do_batch(tracker)
            elif choice == "5":
                do_benchmark()
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()
