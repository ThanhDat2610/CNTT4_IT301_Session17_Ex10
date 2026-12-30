# Phân tích và thiết kế: bảng thi đua tài xế

## 1. Input / Output

Mỗi bản ghi tài xế là tuple `(ma, ten, so_chuyen, diem)` có kiểu `(str, str, int, float)`.

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `valid_drivers(drivers)` | `drivers: list[tuple[str, str, int, float]]` | `(valid, skipped)`: `tuple[list[tuple], list[str]]` — giữ nguyên thứ tự gốc ở cả hai list; điểm thuộc `[0, 5]`, số chuyến `>= 0`. | **Bẫy 3 (lỗi dữ liệu):** bản ghi điểm ngoài `[0, 5]` bị đẩy sang `skipped` dạng `"Bỏ qua <mã>: điểm <điểm>"`; bản ghi điểm hợp lệ nhưng `so_chuyen < 0` dạng `"Bỏ qua <mã>: số chuyến <số>"`. Kiểm tra điểm trước nên bản ghi lỗi cả hai chỉ báo lỗi điểm. **Bẫy 5:** không sửa list `drivers`. |
| `rank_drivers(drivers, rule)` | `drivers: list[tuple[str, str, int, float]]`, `rule: str` | `list[str]` — danh sách mã tài xế đã xếp theo quy tắc (`"thi đua"` hoặc `"danh bạ"` sau `normalize`). | **Bẫy 1 (ba tầng bằng nhau):** `"thi đua"` trả mã theo thứ tự điểm giảm, chuyến giảm, mã tăng. **Bẫy 2 (chuỗi giảm):** `"danh bạ"` trả tên giảm, cùng tên mã tăng. **Bẫy 4 (quy tắc biên):** `" THI ĐUA "`, `" danh bạ "` vẫn nhận; quy tắc sai (vd `"doanh thu"`) trả `["Quy tắc không hợp lệ: doanh thu"]`. **Bẫy 5:** không sửa `drivers`, 5.000 bản ghi chạy trong ~0.0016s (< 1s). |
| `board(drivers, rule, k)` | `drivers: list[tuple[str, str, int, float]]`, `rule: str`, `k: int` | `list[str]` — tối đa `k` dòng xếp hạng dạng `"<i>. <mã> <tên> <điểm> điểm, <số> chuyến"` (đánh số từ 1), nối tiếp các dòng `"Bỏ qua ..."` giữ nguyên thứ tự gốc. | **Bẫy 1 & 2:** áp dụng đúng thứ tự đã xếp ở `rank_drivers`. **Bẫy 3:** bản ghi lỗi không được vào bảng hạng mà nằm ở cuối danh sách dưới dạng `"Bỏ qua ..."`. **Bẫy 4:** quy tắc sai trả `["Quy tắc không hợp lệ: <rule>"]`; `k <= 0` chỉ trả các dòng `"Bỏ qua ..."` (không cắt từ cuối); `k > len(valid)` lấy hết tài xế hợp lệ rồi nối `"Bỏ qua ..."`. **Bẫy 5:** không sửa `drivers`. |

## 2. Khóa cho quy tắc thi đua

Quy tắc `"thi đua"` xếp trong **một lượt** bằng `sorted`:

```python
sorted(drivers, key=lambda d: (-d[3], -d[2], d[0]))
```

- `d[3]` (điểm hài lòng) và `d[2]` (số chuyến) là **số** (`float`, `int`), nên có thể dùng toán tử đổi dấu unary `-`: khi tăng theo `-score` thì tương đương giảm theo `score`; tương tự tăng theo `-trips` tương đương giảm theo `trips`.
- `d[0]` (mã tài xế, chuỗi) cần **tăng dần**, nên giữ nguyên dấu trong tuple khóa.
- Python so sánh tuple theo thứ tự từ điển từng phần tử: điểm → số chuyến → mã. Vì cả 3 chiều đã quy về tăng dần, chỉ cần đúng **1 lượt** `sorted` với `reverse=False` mặc định mà vẫn tránh được lỗi đảo ngược mã như khi dùng `reverse=True`.

## 3. Danh bạ bằng hai lượt

Chuỗi tên `d[1]` không hỗ trợ đổi dấu `-d[1]`, còn dùng `reverse=True` cho khóa `(d[1], d[0])` sẽ đảo luôn cả mã. Vì Timsort của Python (`sorted`) **ổn định** (giữ nguyên thứ tự tương đối của các phần tử bằng khóa), ta xếp **2 lượt** từ tiêu chí phụ đến tiêu chí chính:

- **Lượt 1 (tiêu chí phụ):** xếp mã tăng dần (`key=lambda d: d[0]`).
- **Lượt 2 (tiêu chí chính):** xếp tên giảm dần (`key=lambda d: d[1], reverse=True`). Các bản ghi cùng tên giữ nguyên thứ tự mã tăng dần từ lượt 1.

Chạy tay trên 6 tài xế hợp lệ (thứ tự ban đầu: `TX204 Minh`, `TX117 Khang`, `TX309 Long`, `TX150 Minh`, `TX221 Tâm`, `TX098 Hưng`):

| Lượt | Khóa | Thứ tự sau lượt |
|---|---|---|
| Ban đầu | — | `TX204 (Minh)`, `TX117 (Khang)`, `TX309 (Long)`, `TX150 (Minh)`, `TX221 (Tâm)`, `TX098 (Hưng)` |
| Lượt 1 | `key=lambda d: d[0]` (mã tăng dần) | `TX098 (Hưng)`, `TX117 (Khang)`, `TX150 (Minh)`, `TX204 (Minh)`, `TX221 (Tâm)`, `TX309 (Long)` |
| Lượt 2 | `key=lambda d: d[1], reverse=True` (tên giảm dần, ổn định) | `TX221 (Tâm)`, `TX150 (Minh)`, `TX204 (Minh)`, `TX309 (Long)`, `TX117 (Khang)`, `TX098 (Hưng)` |

> **So sánh thứ tự tên theo Python (Unicode code point):** `"Tâm"` (`T`=84) > `"Minh"` (`M`=77) > `"Long"` (`L`=76) > `"Khang"` (`K`=75) > `"Hưng"` (`H`=72).

**Kết quả sai nếu dùng `sorted(drivers, key=lambda d: (d[1], d[0]), reverse=True)`:**

- Hai tài xế tên `"Minh"` có cặp khóa `("Minh", "TX204") > ("Minh", "TX150")`.
- Kết quả bị đảo mã thành `['TX221', 'TX204', 'TX150', 'TX309', 'TX117', 'TX098']` (`TX204` đứng trước `TX150`, sai yêu cầu mã tăng dần).

## 4. Giải thuật board và lưu đồ

Các bước của `board(drivers, rule, k)`:

- **B1.** Chuẩn hóa quy tắc: `normalized = normalize(rule)`.
- **B2.** Kiểm tra `normalized in RULES`. Nếu sai, trả ngay `[f"Quy tắc không hợp lệ: {normalized}"]`.
- **B3.** Lọc dữ liệu bằng `valid, skipped = valid_drivers(drivers)` (kiểm tra điểm trước, số chuyến sau; giữ thứ tự gốc).
- **B4.** Sắp xếp `valid` bằng `_sort_drivers(valid, normalized)`:
  - Nếu `"thi đua"`: 1 lượt `sorted(valid, key=lambda d: (-d[3], -d[2], d[0]))`.
  - Nếu `"danh bạ"`: 2 lượt `sorted` (mã tăng dần → tên giảm dần).
- **B5.** Tính `limit = max(0, k)` để đảm bảo `k <= 0` cho 0 dòng hạng, `k > len(ordered)` lấy toàn bộ.
- **B6.** Tạo `ranked_lines` bằng cách định dạng từng phần tử trong `ordered[:limit]` theo mẫu `"{index}. {code} {name} {score} điểm, {trips} chuyến"` (bắt đầu từ 1).
- **B7.** Trả về `ranked_lines + skipped`.

```mermaid
flowchart TD
    A["Bắt đầu: board(drivers, rule, k)"] --> B["B1: normalized = normalize(rule)"]
    B --> C{"B2: normalized in RULES?"}
    C -- "Không" --> D["Trả về ['Quy tắc không hợp lệ: ...']"]
    C -- "Có" --> E["B3: valid, skipped = valid_drivers(drivers)"]
    E --> F{"B4: normalized == 'thi đua'?"}
    F -- "Có" --> G["sorted(valid, key=(-score, -trips, code))"]
    F -- "Không (danh bạ)" --> H["Lượt 1: sorted theo code tăng dần<br/>Lượt 2: sorted theo name giảm dần"]
    G --> I["B5: limit = max(0, k)"]
    H --> I
    I --> J["B6: Định dạng ordered[:limit] đánh số từ 1"]
    J --> K["B7: Trả về ranked_lines + skipped"]
```

## 5. Bộ dữ liệu thử

Ký hiệu `BASE` là 6 tài xế hợp lệ của kịch bản; `BAD = BASE + [("TX999", "Phúc", 30, 5.5), ("TX888", "Quân", -2, 4.0)]`.

| # | Bẫy kiểm thử | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Bẫy 1 — Ba tầng bằng nhau | `rank_drivers(BASE, "thi đua")` | `['TX098', 'TX117', 'TX150', 'TX204', 'TX309', 'TX221']` | `['TX098', 'TX117', 'TX150', 'TX204', 'TX309', 'TX221']` |
| 2 | Bẫy 2 — Chuỗi giảm, mã tăng | `rank_drivers(BASE, "danh bạ")` | `['TX221', 'TX150', 'TX204', 'TX309', 'TX117', 'TX098']` | `['TX221', 'TX150', 'TX204', 'TX309', 'TX117', 'TX098']` |
| 3 | Bẫy 3 — Bản ghi lỗi điểm & số chuyến | `valid_drivers(BAD)` | `len(valid) == 6`, `skipped == ['Bỏ qua TX999: điểm 5.5', 'Bỏ qua TX888: số chuyến -2']` | Đúng 6 hợp lệ, `['Bỏ qua TX999: điểm 5.5', 'Bỏ qua TX888: số chuyến -2']` |
| 4 | Bẫy 3 — Lỗi cả điểm lẫn số chuyến | `valid_drivers([('TX777', 'An', -3, 5.8)])` | `([], ['Bỏ qua TX777: điểm 5.8'])` (ưu tiên báo điểm) | `([], ['Bỏ qua TX777: điểm 5.8'])` |
| 5 | Bẫy 4 — Quy tắc hoa/khoảng trắng & sai | `board(BASE, " THI ĐUA ", 2)` và `board(BASE, "doanh thu", 3)` | `['1. TX098 Hưng 4.9 điểm, 61 chuyến', '2. TX117 Khang 4.9 điểm, 61 chuyến']` và `['Quy tắc không hợp lệ: doanh thu']` | Khớp chính xác |
| 6 | Bẫy 4 — `k` ở biên (`0`, `-5`, `99`) | `board(BAD, "thi đua", k)` với `k = 0, -5, 99` | `k = 0, -5`: chỉ 2 dòng `Bỏ qua`; `k = 99`: 8 dòng (6 hạng + 2 bỏ qua) | `k = 0, -5`: `['Bỏ qua TX999: điểm 5.5', 'Bỏ qua TX888: số chuyến -2']`; `k = 99`: 8 dòng |
| 7 | Bẫy 5 — Không sửa dữ liệu gốc | Gọi `rank_drivers(copy, "danh bạ")` và `board(copy, "thi đua", 3)` | `copy == BASE` | `True` |
| 8 | Bẫy 5 — Hiệu năng 5.000 bản ghi | `rank_drivers(big_5000, "danh bạ")` (`random.Random(17)`) | Đúng thứ tự và `< 1s` | `5000` mã đúng, thời gian `0.0016s` (`pytest -q`: `6 passed`) |

## 6. Độ phức tạp

Gọi `n` là số tài xế đầu vào, `m <= n` là số tài xế hợp lệ, `k' = min(max(0, k), m)`.

| Hàm / Quy tắc | Thời gian | Bộ nhớ phụ | Giải thích |
|---|---|---|---|
| `rank_drivers(drivers, "thi đua")` | `O(n log n)` | `O(n)` | 1 lượt `sorted` (Timsort) với khóa tuple 3 phần tử và 1 list kết quả chứa `n` mã. |
| `rank_drivers(drivers, "danh bạ")` | `O(n log n)` | `O(n)` | 2 lượt `sorted` nối tiếp (`2 · O(n log n) = O(n log n)`), mỗi lượt tạo list mới kích thước `n` và list mã cuối cùng kích thước `n`. |
| `board(drivers, rule, k)` | `O(n log n)` | `O(n)` | Kiểm tra hợp lệ `O(n)` + sắp xếp `m` bản ghi `O(m log m)` + tạo `k'` dòng hạng và `n - m` dòng bỏ qua `O(n)`. Với `m <= n`, tổng thời gian là `O(n log n)` và bộ nhớ phụ `O(n)`. Trường hợp quy tắc sai dừng sớm ở `O(1)`. |
