# Phân tích và thiết kế: kiểm tra voucher Lazada

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem lô voucher** (`view_menu`) | `vouchers`: `list[list]` (`[mã: str, giá_trị: int]`)<br>Cách xem: `int` (`1` toàn bộ, `2` `k` gần nhất)<br>`k`: `int` khi chọn `2` | - Chọn `1`: in từng dòng `<stt>. <mã> \| <giá_trị>k` và dòng `Tổng: <số_lượng> voucher, giá trị <tổng>k`.<br>- Chọn `2`: in `k` voucher cuối theo thứ tự mới nhất trước (`<stt>. <mã> \| <giá_trị>k`). | - Lô rỗng: `Hiện tại chưa có voucher nào.`<br>- Chọn cách xem sai/chữ: `Lựa chọn không hợp lệ.`<br>- `k` không phải số nguyên dương hoặc vượt số lượng lô: `Lỗi: Số voucher phải là số nguyên dương` |
| **2. Phát thêm voucher** (`issue` & `case 2`) | `vouchers`: `list[list]`<br>`code_text`: `str`<br>`value_text`: `str` hoặc `int` | Thêm `[mã_hoa, giá_trị]` vào cuối `vouchers`, trả về voucher và in `Đã phát <mã> trị giá <giá_trị>k. Lô có <n> voucher.` | - Mã không đủ 8 ký tự chữ/số hoặc không bắt đầu bằng `LZ`: `Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ`<br>- Giá trị không thuộc `{10, 20, 50, 100}` hoặc sai định dạng: `Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)`<br>- Mã trùng vẫn được phát; lô giữ nguyên khi có lỗi. |
| **3. Kiểm tra mã trùng** (`duplicate_menu`, `find_duplicates_v1`, `find_duplicates_v2`) | `vouchers`: `list[list]`<br>Giải pháp: `int` (`1` hoặc `2`) | Trả về `list[tuple[str, int]]` `(mã, số_lần)` xếp tăng dần theo mã; in `Mã trùng: <mã> (<k> lần), ...` | - Không có mã trùng hoặc lô rỗng/1 voucher: trả về `[]` và in `Không có mã trùng.`<br>- Chọn giải pháp sai: `Lựa chọn không hợp lệ.`<br>- Không làm đổi `vouchers` gốc; 200.000 mã chạy dưới 2 giây ở giải pháp 2. |
| **4. Đo so sánh hai giải pháp** (`benchmark` & `benchmark_menu`) | `sizes`: `tuple[int, ...]` hoặc `list[int]`<br>`number`: `int` (mặc định `1`) | Trả về `list[tuple[int, float, float]]` `(n, ms_v1, ms_v2)` và in bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)`. | - Đo trên bản sao giả lập `make_big_vouchers(n)` nên không làm đổi lô chính của chương trình. |
| **5. Thoát** (`case 5`) | Phím `5` (`int`) | In `Đã khóa lô voucher. Tạm biệt!` và thoát vòng lặp menu. | - Nhập sai lựa chọn 1–5 hoặc nhập chữ: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `vouchers = make_vouchers()` một lần ở đầu `main()`, sau đó chạy vòng lặp `while True`.
2. In menu chính (`1` đến `5`) và đọc lựa chọn từ `input()`. Nếu ép `int` lỗi hoặc giá trị ngoài `1..5`, in `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."` và lặp lại.
3. **Nhánh `1` (`view_menu`):** Hỏi cách xem (`1` hoặc `2`). Nhánh `1` duyệt toàn bộ `vouchers` và gọi `total_value(vouchers)` để in tổng; nhánh `2` kiểm tra `k` nguyên dương trong phạm vi lô rồi cắt `vouchers[-k:][::-1]` để in từ mới nhất đến cũ hơn.
4. **Nhánh `2` (`issue`):** Nhận mã và giá trị, gọi `issue(vouchers, code_input, value_input)`. Nếu hợp lệ thì nối vào cuối `vouchers` và in thông báo kèm tổng số lượng hiện tại; nếu `ValueError` thì in `Lỗi: <thông báo>`.
5. **Nhánh `3` (`duplicate_menu`):** Hỏi chọn giải pháp `1` hoặc `2`, gọi `find_duplicates_v1(vouchers)` hoặc `find_duplicates_v2(vouchers)` và định dạng đầu ra.
6. **Nhánh `4` (`benchmark_menu`):** Gọi `benchmark(SIZES)` với `SIZES = (1000, 2000, 4000)` và in bảng thời gian tính bằng mili-giây (`ms`).
7. **Nhánh `5`:** In `"Đã khóa lô voucher. Tạm biệt!"` và `break` để kết thúc chương trình.

## 3. Hai giải pháp tìm mã trùng

### Giải pháp 1
* **Cách làm (`find_duplicates_v1`):** Duyệt qua từng voucher trong `vouchers`. Với mỗi mã chưa có trong danh sách `checked`, thêm vào `checked` và duyệt lại toàn bộ `vouchers` để đếm số lần xuất hiện của mã đó. Nếu số lần $\ge 2$, thêm bộ `(mã, số_lần)` vào `duplicates`. Cuối cùng gọi `sorted(duplicates, key=lambda x: x[0])` để xếp tăng dần theo mã mà không sửa `vouchers`.
* **Độ phức tạp:** Thời gian $O(n^2)$ (duyệt lồng và kiểm tra `code not in checked`); bộ nhớ phụ $O(n)$ cho `checked` và `duplicates`.

### Giải pháp 2
* **Cách làm (`find_duplicates_v2`):** Nếu `vouchers` rỗng thì trả về `[]`. Ngược lại, trích xuất toàn bộ mã sang một danh sách mới và sắp xếp tăng dần bằng `sorted(v[0] for v in vouchers)` để các mã giống nhau đứng liền kề nhau, giữ nguyên `vouchers` gốc. Duyệt một lượt từ chỉ số `1` đến hết danh sách đã sắp xếp để đếm độ dài từng cụm mã giống nhau; khi chuyển sang mã mới (hoặc kết thúc vòng lặp), nếu cụm có số lượng $\ge 2$ thì ghi `(curr_code, curr_count)` vào kết quả.
* **Độ phức tạp:** Thời gian $O(n \log n)$ (chi phối bởi `sorted()`, còn lượt đếm cụm chỉ tốn $O(n)$); bộ nhớ phụ $O(n)$ cho danh sách mã đã sắp xếp và danh sách kết quả.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| **Tốc độ (Big-O, số đo)** | Thời gian $O(n^2)$; tăng khoảng $4\times$ khi $n$ gấp đôi, rất chậm khi dữ liệu lớn. | Thời gian $O(n \log n)$; tăng chậm hơn nhiều khi $n$ tăng, chạy nhanh trên tập lớn. |
| **Bộ nhớ phụ** | $O(n)$ (lưu `checked` và `duplicates`). | $O(n)$ (lưu bản sao danh sách mã đã sắp xếp và kết quả). |
| **Độ dễ đọc** | Rất trực quan, dễ hình dung ngay logic đếm từng mã. | Rõ ràng theo 2 pha: sắp xếp bản sao rồi gom cụm đếm số lần. |
| **Dễ bảo trì** | Dễ đọc nhưng khó mở rộng khi quy mô dữ liệu tăng cao. | Tách biệt rõ ràng giữa sắp xếp và gom nhóm, dễ kiểm soát bất biến. |
| **Phù hợp lô 200.000 mã** | Không phù hợp (số bước bậc hai gây trễ lớn, không đáp ứng mốc 2 giây). | Phù hợp (hoàn thành 200.000 mã dưới 2 giây và không làm đổi lô gốc). |

**Phiên bản Python, máy đo:**
* **Phiên bản Python:** Python 3.x *(chạy `python --version` để điền phiên bản chính xác)*
* **Máy đo:** ASUS TUF Dash F15 (Intel Core i7, RAM 16GB, Windows 11)

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | *[Điền số đo từ chức năng 4]* | *[Điền số đo từ chức năng 4]* |
| 2.000 | *[Điền số đo từ chức năng 4]* | *[Điền số đo từ chức năng 4]* |
| 4.000 | *[Điền số đo từ chức năng 4]* | *[Điền số đo từ chức năng 4]* |

**Lựa chọn và lý do:**
Chọn **Giải pháp 2** cho vận hành thực tế vì đạt độ phức tạp thời gian $O(n \log n)$ thay vì $O(n^2)$, đáp ứng yêu cầu xử lý 200.000 voucher trong dưới 2 giây mà vẫn tạo bản sao riêng để giữ nguyên danh sách `vouchers` gốc và trả về đúng thứ tự tăng dần theo mã. Giải pháp 1 chỉ phù hợp làm mốc đối chiếu trực quan và kiểm chứng tính đúng đắn trên bộ dữ liệu nhỏ.