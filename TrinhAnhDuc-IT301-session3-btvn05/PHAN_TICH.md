# Phân tích và thiết kế: nhật ký quẹt thẻ Viettel Tower

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 | k — chuỗi số nguyên dương | `1. 13:30 \| VT4096` … (mới nhất trước) | `Lỗi: Số lượt phải là số nguyên dương` |
| 2 | mã thẻ (chuỗi), giờ `HH:MM` | `Đã ghi lượt VT5000 lúc 14:00. Tổng 9 lượt.` | `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`; `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`; `Lỗi: Giờ quẹt không được sớm hơn lượt trước (14:00)` |
| 3 (2 tra cứu) | `1`/`2`; mã thẻ | `Thẻ VT1024 quẹt 3 lượt.` / `Giờ đông nhất: 08:00-08:59 (3 lượt).` | menu phụ sai: `Lựa chọn không hợp lệ.` |
| 4 | không nhập | bảng `n \| đếm lượt một thẻ (ms) \| giờ đông nhất (ms)` với n = 20.000, 40.000, 80.000 | — |
| Menu chính, menu phụ | `1-5`, `1-2` | in lại menu sau mỗi lượt | menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 5 | `5` | `Đã lưu nhật ký. Tạm biệt!` | — |

## 2. Luồng chương trình

```
logs = make_logs()                      # đã xếp theo thời gian
lặp:
    in menu chính; đọc lựa chọn
    1: đọc k -> latest(logs, k) -> in từng lượt kèm số thứ tự
    2: đọc mã, giờ -> add_swipe (kiểm tra mã -> giờ -> thứ tự thời gian)
         thành công: in "Đã ghi lượt <mã> lúc <HH:MM>. Tổng <n> lượt."
         ValueError: in "Lỗi: <thông báo>", nhật ký không đổi
    3: menu phụ 1/2 -> count_card hoặc busiest_hour
    4: benchmark(20k, 40k, 80k) -> in bảng kèm tỉ lệ so với n trước
    5: in "Đã lưu nhật ký. Tạm biệt!"; dừng
    khác: in thông báo lựa chọn không hợp lệ
```

Thứ tự kiểm tra trong `add_swipe`: **mã thẻ → giờ hợp lệ → không sớm hơn lượt trước**. Nhờ vậy mọi trường hợp sai đều báo đúng một thông báo và không làm đổi nhật ký.

## 3. Big-O

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `parse_time` | O(1) | O(1) | tách chuỗi cố định 5 ký tự |
| `latest(logs, k)` | O(k) | O(k) | lấy k phần tử cuối và đảo ngược |
| `add_swipe` | O(1) | O(1) | thêm vào cuối list |
| `count_card` | O(n) | O(1) | duyệt một lượt, chỉ giữ biến đếm |
| `busiest_hour` | O(n) | O(1) (24 bộ đếm) | một list 24 phần tử, không tăng theo số lượt |
| `benchmark` | O(n) mỗi lần đo | O(n) cho nhật ký giả lập | `make_big_logs(n)` tạo n lượt |

`busiest_hour` dùng mảng 24 phần tử thay vì `dict`/`Counter`: bộ nhớ phụ là hằng số, đúng yêu cầu "không tăng theo số lượt".

## 4. Số đo trên máy của bạn

Phiên bản Python, máy đo: **Python 3.14.9, x86_64** (Linux), `number=20`.

| n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|---|---|---|
| 20.000 | 2,246 | 1,845 |
| 40.000 | 4,785 | 3,613 |
| 80.000 | 8,272 | 6,666 |

Nhận xét: khi n tăng gấp đôi, thời gian cả hai thao tác tăng khoảng **2,0 lần** (2,246 → 4,785 → 8,272; 1,845 → 3,613 → 6,666). Đúng với O(n) dự kiến: chi phí tỉ lệ thuận với số lượt, không có bước sắp xếp. `busiest_hour` nhanh hơn `count_card` một chút vì chỉ đọc `log[1]` và tăng một ô trong mảng 24 phần tử, còn `count_card` phải chuẩn hóa chuỗi mã thẻ cho từng lượt.
