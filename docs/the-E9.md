# Thẻ E9: EYE SENSOR DELAY chỉnh được thời gian, tắt được (14/12/2026)

E9 là E8 (LUT, HDR các mức, tiêu cự đổi theo vòng zoom) cộng một thay đổi: **EYE SENSOR DELAY có 13 mức** thay vì 3.
Mã: m8 `cdadc1d5b2` (nhánh `haibangdang/xt20-lut-stock`), 50 mod. Nhánh E/HDR m9 cũng có cùng commit (`ddf5daea27`).

| File (thẻ SD) | Byte | SHA-256 |
|---|---:|---|
| `ffboot.bin` (không đổi) | 71.680 | `e86c4a51ba658189f634abcfb0554d97c147c918289a3d25a2976a1881eab81d` |
| `ffsys.bin` (không đổi) | 2.048 | `d72448807cd394f157e31f38f1fb8eac4f628b7ddb674fa1fc1c447c68103d8e` |
| `FMPATCH.BIN` | 1.670.640 | `bcb7161e75f23e2d3c526cae6edaf46d148a40bd9d9eaa71558a340e475fde7a` |
| `FUJIMOD/LUTS/*.CUB` | 8 file | giống E7/E8 |

- Chân trang FUJIMOD: `0.2.0-cdadc1d 2026-12-14`.
- Chỉ `FMPATCH.BIN` khác E8. Thẻ đang có E8 thì chỉ cần thay file này.
- Nếu máy lỗi: chép lại `FMPATCH.BIN` của E8 (`e1e07bd0…`).
- 36 thay đổi trên nền cap26 `249184dba9` (xem [CREDITS.md](../CREDITS.md)).

## EYE SENSOR DELAY

Vị trí: **SET UP > SCREEN SET-UP > EYE SENSOR DELAY**, ở trang 3/3, ngay dưới MENU STYLE.
Mod chỉ có tác dụng khi VIEW MODE đặt ở EYE SENSOR.

| Mức | Ý nghĩa |
|---|---|
| `OFF` | Tắt delay: EVF bật ngay khi cảm biến mắt thấy, y như máy gốc |
| `0.1 SEC` … `1.0 SEC` (bước 0,1 s) | Mắt phải ở sát cảm biến đủ thời gian này thì EVF mới bật |
| `1.5 SEC`, `2.0 SEC` | Như trên, lâu hơn |

- Mặc định vẫn là `0.3 SEC`, như E8. Thẻ của bạn chưa lưu giá trị nào, nên đang chạy ở 0,3 s.
- Bỏ máy khỏi mắt thì màn LCD bật lại ngay như máy gốc, ở mọi mức.
- Lưu trong `FUJIMOD/SETTINGS.JSN`, ví dụ `"eye_sensor_delay": {"delay": "1.5sec"}`. Ở mức mặc định 0,3 s thì không ghi
  khoá này.
- Các tên cũ `off`, `0.3sec`, `0.6sec` giữ nguyên nghĩa. Thẻ đã lưu 0,6 s vẫn giữ 0,6 s. Giá trị lạ thì về 0,3 s.
- Mã giữ phím "mắt tới", hẹn giờ và hủy khi rời mắt vẫn là mã X-T20 của MariMul. Chỉ bảng thời gian đổi: hẹn giờ một lần,
  mili-giây lấy từ bảng `0, 100, …, 1000, 1500, 2000`.

## Đã kiểm trên giả lập (bản l19)

| Kiểm | Kết quả |
|---|---|
| Bản dựng l19 | Stack gate 0 FAIL; khởi động SD tới REC; bản thường trú tới REC; loader cũ `e86c4a51…` khởi động được |
| Menu trong bản dựng | Dòng EYE SENSOR DELAY có 13 lựa chọn `off`…`2.0sec` |
| Nhãn và bảng thời gian trong RAM | `OFF`, `0.1 SEC` … `2.0 SEC`; mili-giây `0 … 1000, 1500, 2000` |
| Mở popup | 13 dòng, con trỏ ở `0.3 SEC`, 8 dòng mỗi trang |
| Chọn `1.5 SEC`, `2.0 SEC`, `OFF` | Giá trị trong RAM đúng; SETTINGS.JSN ghi `"1.5sec"`, `"2.0sec"`, `"off"`; trang SCREEN SETTING hiện `1.5 SEC` |
| Chọn lại `0.3 SEC` | Giá trị 3; khoá `eye_sensor_delay` biến khỏi SETTINGS.JSN (mặc định thì không ghi) |
| Khởi động với `"2.0sec"` / `"off"` / `"0.1sec"` đã lưu | Đọc ra 2,0 s / OFF / 0,1 s |
| Khởi động với `"0.6sec"` kiểu cũ | Đọc ra 0,6 s |
| Khởi động với giá trị lạ `"0.25sec"` | Giữ mặc định 0,3 s |
| Hồi quy tiêu cự (`focal_probe4`, `focal_probe3`) | Như E8: bảng giả tìm đúng, live view/EVF/PLAY như cũ |
| Hồi quy LUT (`lut_probe2`) | PASS như E8: BLEACH áp, OFF trả lại y hệt |

Giới hạn của lần kiểm này:
- Giả lập X-T20 không mô phỏng cảm biến mắt, nên chưa đo thời gian chuyển EVF thật. Phần này cần thử trên máy.
- Bộ điều hướng menu của giả lập dò đường qua các bảng menu gốc. Nó vấp ở bảng `0xf70f3c` (trùng khoá dòng) và
  bảng `0xea03f4` (khác dữ kiện kiểm), và thẻ E8 cũng bị y như vậy. Probe đọc hai bảng đó không kiểm chặt.
- Khi mở menu lần thứ 4–5 liên tiếp, giả lập hay bấm quá dòng, nên lần chọn `0.7 SEC` không chạy xong. Menu của máy
  vẫn đúng; lỗi nằm ở bộ điều hướng.

## Cách thử trên máy

1. Thay `FMPATCH.BIN` trên thẻ bằng bản này, bật máy. Chân trang FUJIMOD phải ghi `0.2.0-cdadc1d`.
2. Kiểm VIEW MODE đang ở EYE SENSOR (nút VIEW MODE cạnh EVF).
3. Vào SET UP > SCREEN SET-UP > EYE SENSOR DELAY, chọn `OFF`. Đưa máy lên mắt: EVF phải bật gần như ngay, như máy gốc.
4. Chọn `2.0 SEC`. Đưa máy lên mắt rồi bỏ ra trước 2 giây: màn LCD phải giữ nguyên. Giữ mắt quá 2 giây: EVF phải bật.
5. Chọn mức bạn thích (ví dụ `0.5 SEC`), tắt rồi bật máy: mức đó phải còn.
6. Thử nhanh tiêu cự và LUT như với E8 nếu tiện.
