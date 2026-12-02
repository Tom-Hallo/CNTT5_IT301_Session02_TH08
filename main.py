"""Chương trình menu dòng lệnh kiểm tra voucher Lazada. Chạy: python main.py"""
from voucher import make_vouchers, issue, total_value, find_duplicates_v1, find_duplicates_v2, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== LAZADA - KIỂM TRA VOUCHER ĐỢT 11.11 =====")
    print("1. Xem lô voucher")
    print("2. Phát thêm voucher")
    print("3. Kiểm tra mã trùng")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def view_menu(vouchers):
    """Chức năng 1, menu phụ: 1 toàn bộ kèm tổng giá trị; 2 k voucher phát gần nhất (mới nhất trước)."""
    if not vouchers:
        print("Hiện tại chưa có voucher nào.")
        return

    print("1. Toàn bộ | 2. k voucher gần nhất")
    try:
        sub_choice = int(input("Chọn cách xem: "))
    except ValueError:
        print("Lựa chọn không hợp lệ.")
        return

    match sub_choice:
        case 1:
            for i, v in enumerate(vouchers, start=1):
                print(f"{i}. {v[0]} | {v[1]}k")
            print(
                f"Tổng: {len(vouchers)} voucher, giá trị {total_value(vouchers)}k")

        case 2:
            raw_k = input("Nhập số lượng voucher muốn xem: ").strip()
            try:
                k = int(raw_k)
            except ValueError:
                print("Lỗi: Số voucher phải là số nguyên dương")
                return

            if k <= 0 or k > len(vouchers):
                print("Lỗi: Số voucher phải là số nguyên dương")
                return

            recent_vouchers = vouchers[-k:][::-1]
            for i, v in enumerate(recent_vouchers, start=1):
                print(f"{i}. {v[0]} | {v[1]}k")

        case _:
            print("Lựa chọn không hợp lệ.")


def duplicate_menu(vouchers):
    """Chức năng 3, menu phụ: chọn giải pháp; in "Mã trùng: <mã> (<k> lần), ..." hoặc "Không có mã trùng."."""
    print("1. Giải pháp 1 | 2. Giải pháp 2")
    try:
        sub_choice = int(input("Chọn giải pháp: "))
    except ValueError:
        print("Lựa chọn không hợp lệ.")
        return

    match sub_choice:
        case 1:
            dups = find_duplicates_v1(vouchers)
        case 2:
            dups = find_duplicates_v2(vouchers)
        case _:
            print("Lựa chọn không hợp lệ.")
            return

    if not dups:
        print("Không có mã trùng.")
    else:
        formatted = ", ".join(f"{code} ({count} lần)" for code, count in dups)
        print(f"Mã trùng: {formatted}")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian hai giải pháp với n = 1.000, 2.000, 4.000."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n, ms1, ms2 in rows:
        print(f"{n} | {ms1:.2f} | {ms2:.2f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    vouchers = make_vouchers()

    while True:
        show_menu()
        raw_choice = input("Nhập lựa chọn của bạn: ").strip()
        try:
            choice = int(raw_choice)
        except ValueError:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
            continue

        match choice:
            case 1:
                view_menu(vouchers)
            case 2:
                code_input = input("Nhập mã voucher: ")
                value_input = input("Nhập giá trị (10, 20, 50, 100): ")
                try:
                    v = issue(vouchers, code_input, value_input)
                    print(
                        f"Đã phát {v[0]} trị giá {v[1]}k. Lô có {len(vouchers)} voucher.")
                except ValueError as err:
                    print(f"Lỗi: {err}")
            case 3:
                duplicate_menu(vouchers)
            case 4:
                benchmark_menu()
            case 5:
                print("Đã khóa lô voucher. Tạm biệt!")
                break
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
