# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tóm tắt | Lựa chọn `1` (chuỗi); đọc hai sổ trong bộ nhớ (list các `[mã: str, tiền: int]`) | `Hệ thống: 5 giao dịch, tổng 4.299.000đ` và `Ngân hàng: 5 giao dịch, tổng 3.793.000đ` | Sổ rỗng: `0 giao dịch, tổng 0đ` |
| 2. Thêm giao dịch | Chọn sổ `1`/`2` (chuỗi), mã (chuỗi), số tiền (chuỗi) | `Đã thêm VP1005 560.000đ. Sổ có 6 giao dịch.` (mã được `strip` + viết hoa) | Chọn sổ sai: `Lựa chọn không hợp lệ.`; mã sai dạng: `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`; mã trùng: `Lỗi: Mã VP1001 đã có trong sổ`; tiền sai: `Lỗi: Số tiền phải là số nguyên dương` (sổ giữ nguyên) |
| 3. Đối soát | Chọn giải pháp `1`/`2` (chuỗi) | Ba dòng, mã tăng dần: `Chỉ có ở hệ thống: VP1005`, `Chỉ có ở ngân hàng: VP1004`, `Lệch số tiền: VP1003 hệ thống 89.000đ, ngân hàng 98.000đ` | Nhóm rỗng: `(không có)`; hai sổ rỗng: cả ba dòng `(không có)`; một sổ rỗng: mọi mã của sổ kia vào nhóm "chỉ có ở"; chọn sai: `Lựa chọn không hợp lệ.`; hai sổ không bị đổi |
| 4. Đo so sánh | Lựa chọn `4` | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` cho n = 1000, 2000, 4000, kèm tỉ lệ `(xK.K)` so với n trước | — |
| 5. Thoát | Lựa chọn `5` | `Đã lưu biên bản đối soát. Tạm biệt!` | Menu chính nhập sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```
system, bank = make_books()
lặp:
    in menu; đọc lựa chọn
    1: in summary(system), summary(bank)
    2: chọn sổ (sai -> báo, về menu chính)
       đọc mã, tiền -> add_tx; ValueError -> in "Lỗi: <thông báo>"; thành công -> in "Đã thêm ..."
    3: chọn giải pháp (sai -> báo) -> reconcile_v1/v2 -> print_result
    4: benchmark((1000, 2000, 4000)) -> in bảng, tỉ lệ = giá trị hiện tại / giá trị dòng trước
    5: in lời chào, kết thúc
    khác: in thông báo lỗi menu chính
```
Hàm nghiệp vụ (`doi_soat.py`) không `print`/`input`; mọi nhập/xuất nằm ở `main.py`. Hết dữ liệu nhập (EOF) coi như Thoát, nên chương trình không dừng vì lỗi.

## 3. Hai giải pháp đối soát

### Giải pháp 1: quét tuyến tính (so từng giao dịch với cả sổ kia)

**Ý tưởng:** với mỗi giao dịch của hệ thống, duyệt sao kê để tìm cùng mã; với mỗi giao dịch của sao kê, duyệt sổ hệ thống xem có mã đó không. Cuối cùng sắp xếp ba list.

**Minh họa trên dữ liệu mẫu:**
- VP1001 (hệ thống) -> tìm thấy ở ngân hàng, 150.000 = 150.000: khớp.
- VP1003 -> tìm thấy, 89.000 ≠ 98.000: lệch tiền.
- VP1005 -> quét hết 5 dòng ngân hàng, không thấy: chỉ có ở hệ thống.
- Chiều ngược lại: VP1004 không có trong sổ hệ thống: chỉ có ở ngân hàng.

**Mã giả:**
```
for (mã, tiền) in system:
    tìm = None
    for (mã2, tiền2) in bank: nếu mã2 == mã: tìm = tiền2; dừng
    nếu tìm là None: thêm mã vào only_system
    ngược lại nếu tìm != tiền: thêm (mã, tiền, tìm) vào mismatch
for (mã, _) in bank: nếu không có mã trong system: thêm vào only_bank
trả về sorted(...) của ba list
```

### Giải pháp 2: bảng băm (dict)

**Ý tưởng:** dựng `dict` mã -> tiền cho mỗi sổ (một lượt duyệt); tra cứu sự tồn tại và so tiền chỉ mất O(1) trung bình.

**Minh họa trên dữ liệu mẫu:** `system_map = {VP1001:150000, VP1002:2300000, VP1003:89000, VP1005:560000, VP1006:1200000}`, `bank_map` tương tự với VP1004:45000 và VP1003:98000. `VP1005 not in bank_map` -> chỉ có ở hệ thống; `VP1004 not in system_map` -> chỉ có ở ngân hàng; `VP1003` có ở cả hai nhưng 89000 ≠ 98000 -> lệch.

**Mã giả:**
```
system_map = {mã: tiền for (mã, tiền) in system}
bank_map   = {mã: tiền for (mã, tiền) in bank}
only_system = sorted(mã trong system_map mà không có trong bank_map)
only_bank   = sorted(mã trong bank_map mà không có trong system_map)
mismatch    = sorted((mã, tiền_hệ_thống, tiền_ngân_hàng) với mã có ở cả hai và tiền khác nhau)
```

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n·m) cho phần quét (n, m: kích thước hai sổ) + O(k log k) sắp xếp kết quả. Đo: n = 4000 mất ~361 ms; tăng gấp đôi n thì thời gian ~×4 | O(n + m) + O(k log k). Đo: n = 4000 mất ~1,0 ms; tăng gấp đôi n thì ~×2. Với 100.000 giao dịch: ~45 ms (yêu cầu < 2 s) |
| Bộ nhớ phụ | O(1) ngoài list kết quả | O(n + m) cho hai dict |
| Độ dễ đọc | Hai vòng lặp lồng nhau, dài, dễ hiểu từng bước nhưng nhiều dòng | Ngắn gọn, gần với mô tả nghiệp vụ ("mã có/không có trong sổ kia") |
| Dễ bảo trì | Dễ lỗi khi sửa (cờ `found`, `break`); hiệu năng nhạy với kích thước dữ liệu | Ít dòng, ít chỗ sai; đổi quy tắc so khớp chỉ sửa một biểu thức |
| Phù hợp ngày sale | Không: ước tính với 100.000 giao dịch (gấp 25 lần n=4000, thời gian ×625) cần khoảng 361 ms × 625 ≈ 3,8 phút, vượt xa yêu cầu 2 s và chậm hơn giải pháp 2 hàng nghìn lần | Có: xử lý 100.000 giao dịch trong chục mili giây |

Phiên bản Python, máy đo: Python 3.12.3, máy chạy sandbox Linux (mỗi số là trung bình của 3 lần đo `timeit`).

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 22,7 | 0,24 |
| 2.000 | 90,4 (×4,0) | 0,55 (×2,3) |
| 4.000 | 361,0 (×4,0) | 1,02 (×1,9) |

(Số đo thay đổi theo máy; bạn nên chạy lại chức năng 4 trên máy mình và thay số nếu cần.)

Lựa chọn và lý do: **chọn giải pháp 2 cho ngày sale.** Thời gian tăng tuyến tính theo số giao dịch (×2 khi n gấp đôi) thay vì bình phương (×4), nên 100.000 giao dịch chỉ mất vài chục ms so với hàng giờ của giải pháp 1. Đổi lại phải dùng thêm bộ nhớ O(n + m) cho hai dict, một cái giá nhỏ với vài trăm nghìn giao dịch. Giải pháp 1 chỉ còn ý nghĩa khi sổ rất nhỏ và bộ nhớ cực kỳ hạn chế; giữ lại để đối chiếu kết quả (hai giải pháp được kiểm tra cho cùng đầu ra trên 200 bộ ngẫu nhiên).
