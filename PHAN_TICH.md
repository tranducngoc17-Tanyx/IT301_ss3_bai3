# PHÂN TÍCH VÀ THIẾT KẾ – VIETJET CHECK-IN CLI

## 1. Bối cảnh và dữ liệu

Quầy check-in của chuyến VJ123 quản lý danh sách hành khách bằng `list`. Mỗi phần tử là `[mã đặt chỗ, họ tên, hành lý ký gửi (kg)]`. Dữ liệu luôn tăng dần theo mã đặt chỗ.

Danh sách ban đầu có 6 khách theo thứ tự: `AB123`, `BK207`, `CK310`, `DN452`, `HV518`, `QT609`. Mã hợp lệ gồm đúng 2 chữ cái tiếng Anh và 3 chữ số (chấp nhận chữ thường và khoảng trắng ở hai đầu); khi xử lý được chuẩn hóa thành chữ in hoa.

### Input / Output và xử lý trường hợp đặc biệt

| Chức năng | Input | Output khi hợp lệ | Trường hợp đặc biệt / thông báo |
|---|---|---|---|
| 1. Xem danh sách | Menu phụ `1` toàn bộ, `2` k đầu, `3` k cuối; nhập `k` nếu cần | In từng hành khách theo định dạng `STT. MÃ | Họ tên | kg kg`; cách 1 có thêm `Tổng: <n> hành khách` | Nếu `k > n`: in toàn bộ. `k` không là số nguyên dương: `Lỗi: Số hành khách phải là số nguyên dương`. Menu phụ khác 1–3: `Lựa chọn không hợp lệ.` |
| 2. Check-in | Mã, họ tên, hành lý (kg) | Chèn đúng thứ tự, in `Đã check-in <mã> ở vị trí <i>/<n>.` (i bắt đầu từ 1) | Sai mã: `Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số`; trùng mã: `Lỗi: Mã đặt chỗ <MÃ> đã check-in`; tên trống/toàn dấu cách: `Lỗi: Họ tên không được để trống`; kg không là số nguyên trong [0,40]: `Lỗi: Hành lý phải là số nguyên từ 0 đến 40 kg`. Mọi lỗi đều giữ nguyên danh sách. |
| 3. Tra cứu | Menu phụ `1` tuần tự, `2` dừng sớm; mã cần tìm | Nếu có: `Tìm ...: MÃ | Họ tên | <kg> kg (so sánh <s> mã).`; nếu không: `Tìm ...: không có <mã> (so sánh <s> mã).` | Sai mã: `Lỗi: Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số`; menu phụ không là 1 hoặc 2: `Lựa chọn không hợp lệ.` |
| 4. Thống kê | Danh sách hiện có | `Tổng hành lý: <kg> kg. Vượt 20 kg: <n> hành khách.` | Danh sách rỗng: tổng 0 kg, 0 khách vượt. Đúng 20 kg không tính là vượt. |
| 5. Thoát | Chọn `5` | `Đóng quầy check-in. Chúc chuyến bay tốt đẹp!` | Kết thúc vòng lặp. |
| Menu chính | Chọn 1–5 | Gọi chức năng tương ứng rồi quay lại menu | Lựa chọn sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình và mã giả

**Tổng quát:**

```text
passengers ← make_passengers()   # tạo một bản sao độc lập
Lặp:
    In menu chính
    Đọc lựa chọn
    Nếu 1: gọi view_menu(passengers)
    Nếu 2: gọi checkin_menu(passengers)
    Nếu 3: gọi find_menu(passengers)
    Nếu 4: nhận total, over_limit từ baggage_stats(passengers), rồi in kết quả
    Nếu 5: in lời chào và thoát vòng lặp
    Nếu khác: in thông báo lựa chọn không hợp lệ
```

**Xem danh sách:** lựa chọn 1 thì in tất cả và tổng số; lựa chọn 2 hoặc 3 thì đọc `k`, kiểm tra qua `parse_count`, dùng phép cắt `[:k]` hoặc `[-k:]`, in danh sách được chọn. Nếu lỗi, chỉ thông báo rồi trở lại menu chính. Xem danh sách không thay đổi dữ liệu.

**Check-in có giữ thứ tự:**

```text
code ← normalize_code(code_text)
position ← 0
Trong khi position < len(passengers) và mã ở position < code:
    position ← position + 1
Nếu position nằm trong danh sách và mã ở position = code: báo mã trùng
Nếu họ tên sau khi strip là rỗng: báo lỗi
Nếu hành lý không là số nguyên từ 0 đến 40: báo lỗi
passengers.insert(position, [code, tên đã strip, kg])
Trả về position + 1
```

Tất cả việc kiểm tra được thực hiện **trước khi** chèn để đảm bảo dữ liệu lỗi không làm thay đổi danh sách. Với mã `AA001` sẽ chèn đầu, còn `ZZ999` chèn cuối. Với mã `CM211` sẽ chèn vào vị trí 4 trong danh sách mẫu.

**Hai phương án tìm kiếm:**

```text
Tuần tự:
    comparisons ← 0
    Với từng khách từ đầu đến cuối:
        comparisons += 1
        Nếu mã khách = mã cần tìm: trả về khách, comparisons
    Trả về None, comparisons

Dừng sớm (áp dụng nhờ dữ liệu đã tăng dần):
    comparisons ← 0
    Với từng khách từ đầu đến cuối:
        comparisons += 1
        Nếu mã khách = mã cần tìm: trả về khách, comparisons
        Nếu mã khách > mã cần tìm: trả về None, comparisons
    Trả về None, comparisons
```

Mỗi khách được xét tính là **một lần so sánh mã**, dù trong phương án dừng sớm có kiểm tra cả điều kiện bằng và lớn hơn. Chương trình chỉ thực hiện các lệnh nhập/xuất trong `main.py`; các hàm nghiệp vụ của `check_in.py` không dùng `input()` hoặc `print()`.

**Thống kê:** duyệt một vòng danh sách, cộng kg vào `total_kg` và tăng `over_limit` nếu kg lớn hơn 20; trả về hai số. Không tạo danh sách phụ.

## 3. Bảng số lần so sánh hai cách tìm

Với 6 mã theo thứ tự `AB123 < BK207 < CK310 < DN452 < HV518 < QT609`:

| Mã cần tìm | Tìm tuần tự | Tìm có dừng sớm | Số lần tiết kiệm | Giải thích |
|---|---:|---:|---:|---|
| `DN452` | 4 | 4 | 0 | Cùng tìm thấy ở khách thứ 4. |
| `CA000` | 6 | 3 | 3 | `CA000` nằm giữa `BK207` và `CK310`, gặp `CK310` thì dừng. |
| `AA000` | 6 | 1 | 5 | `AA000` nhỏ hơn mã đầu `AB123`, dừng ngay. |
| `ZZ999` | 6 | 6 | 0 | Mã lớn hơn tất cả mã hiện có, phải xem đủ 6 khách. |

**Nhận xét:** Dừng sớm tiết kiệm khi mã không tồn tại và xuất hiện một mã hiện có **lớn hơn** mã cần tìm trước khi quét hết danh sách. Nếu tìm thấy mã hoặc mã cần tìm lớn hơn mọi mã đang có thì không tiết kiệm số lần xét. Tìm tuần tự có độ phức tạp thời gian **O(n) xấu nhất**; tìm có dừng sớm cũng **O(n) xấu nhất**. Cả hai dùng **O(1)** bộ nhớ phụ (không tính dữ liệu đầu vào). Trường hợp tốt nhất đều O(1).

## 4. Chi phí check-in và bộ nhớ phụ của thống kê

- **Tìm vị trí chèn:** duyệt tối đa `n` phần tử, thời gian O(n).
- **Chèn bằng `list.insert`:** nếu thêm ở đầu hoặc giữa, Python phải dịch tối đa `n` phần tử sang phải, thời gian O(n); thêm cuối thường O(1) trung bình khi còn dung lượng.
- **Tổng thời gian check-in:** O(n) + O(n) = **O(n)** trong trường hợp xấu nhất (không phải O(n²)). Chỉ thêm 1 bản ghi mới, không tạo bản sao danh sách; ngoài bản ghi được thêm, bộ nhớ phụ để xử lý là O(1) (không kể việc cấp phát/mở rộng của list).
- **Thống kê hành lý:** chỉ lưu hai biến `total_kg`, `over_limit` và một tham chiếu phần tử trong lúc duyệt. Số biến không tăng khi số hành khách `n` tăng, nên dùng **O(1) bộ nhớ phụ**, còn thời gian duyệt là **O(n)**. Không dùng `filter`, list comprehension hay list tạm.

## 5. Kiểm thử và cấu trúc chương trình

- `check_in.py`: chứa dữ liệu mẫu và nghiệp vụ độc lập với giao diện.
- `main.py`: điều khiển menu và toàn bộ nhập/xuất.
- `kiem_tra.py`: tệp kiểm thử gốc, giữ nguyên.
- `PHAN_TICH.md`: báo cáo phân tích hiện tại.

Các ca kiểm thử chính gồm: chuẩn hóa mã chữ thường; từ chối mã sai; k sai hoặc lớn hơn n; tìm thấy và không tìm thấy bằng cả hai cách; thêm ở đầu/giữa/cuối; mã trùng, tên rỗng, kg âm/quá 40/không nguyên; tổng hành lý; menu sai; chương trình vẫn tiếp tục sau khi nhập lỗi.
