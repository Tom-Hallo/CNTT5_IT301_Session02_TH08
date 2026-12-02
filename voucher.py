"""Nghiệp vụ kiểm tra mã voucher phát trùng trong một đợt khuyến mãi của Lazada.

Mỗi voucher là một list: [mã voucher, giá trị (nghìn đồng)]. Voucher được phát từ nhiều máy chủ nên một mã có thể bị phát nhiều lần.
"""
import timeit

SAMPLE_VOUCHERS = [
    ["LZ8K2Q1A", 50], ["LZ3M9P0B", 20], ["LZ8K2Q1A", 50], ["LZ7T4R2C", 100],
    ["LZ3M9P0B", 20], ["LZ1X5W6D", 10], ["LZ8K2Q1A", 50],
]
VALUES = (10, 20, 50, 100)


def make_vouchers():
    """Có sẵn. Trả về bản sao lô voucher mẫu."""
    return [v[:] for v in SAMPLE_VOUCHERS]


def make_big_vouchers(n):
    """Có sẵn. Lô giả lập n voucher, khoảng 1% số mã bị phát trùng."""
    return [[f"LZ{(k * 7919) % (n - n // 100):06d}", 10] for k in range(n)]


def issue(vouchers: list, code_text: str, value_text: int):
    """Phát thêm một voucher vào cuối lô (mã trùng vẫn được phát), trả về voucher. Lỗi (lô giữ nguyên):
    "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ", "Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)"."""

    code = str(code_text).strip().upper()

    if len(code) != 8 or not code.startswith("LZ") or not code.isalnum():
        raise ValueError(
            "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ")

    try:
        val = int(str(value_text).strip())
    except ValueError:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    if val not in (10, 20, 50, 100):
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    # chuyển thành list và appends vào vouchers
    voucher = [code_text.upper(), int(value_text)]

    voucher = [code, val]
    vouchers.append(voucher)
    return voucher


def total_value(vouchers):
    """Tổng giá trị lô (nghìn đồng)."""
    return sum(v[1] for v in vouchers)


def find_duplicates_v1(vouchers):
    """Giải pháp 1 (O(n^2)). List bộ (mã, số lần xuất hiện) của các mã xuất hiện từ 2 lần,
    xếp tăng dần theo mã; không làm đổi vouchers."""
    checked = []
    duplicates = []

    for v in vouchers:
        code = v[0]
        if code not in checked:
            checked.append(code)
            # Quét lại toàn bộ lô để đếm tần suất của code
            count = 0
            for item in vouchers:
                if item[0] == code:
                    count += 1
            if count >= 2:
                duplicates.append((code, count))

    return sorted(duplicates, key=lambda x: x[0])


def find_duplicates_v2(vouchers):
    """Giải pháp 2 (O(n log n)): cùng đầu ra với giải pháp 1, cách làm khác và nhanh hơn rõ rệt khi lô lớn."""
    if not vouchers:
        return []

    # Tạo bản sao chỉ chứa mã và sắp xếp tăng dần (không làm đổi vouchers gốc)
    sorted_codes = sorted(v[0] for v in vouchers)

    duplicates = []
    curr_code = sorted_codes[0]
    curr_count = 1

    for i in range(1, len(sorted_codes)):
        if sorted_codes[i] == curr_code:
            curr_count += 1
        else:
            if curr_count >= 2:
                duplicates.append((curr_code, curr_count))
            curr_code = sorted_codes[i]
            curr_count = 1

    # Chốt nhóm mã cuối cùng
    if curr_count >= 2:
        duplicates.append((curr_code, curr_count))

    return duplicates


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_vouchers(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for n in sizes:
        sample = make_big_vouchers(n)
        # timeit trả về giây -> nhân 1000 để đổi sang mili-giây (ms)
        ms_v1 = (timeit.timeit(lambda: find_duplicates_v1(
            sample), number=number) / number) * 1000
        ms_v2 = (timeit.timeit(lambda: find_duplicates_v2(
            sample), number=number) / number) * 1000
        results.append((n, ms_v1, ms_v2))
    return results
