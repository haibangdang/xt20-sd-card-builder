# Thẻ E10: sửa lỗi AUTO ISO khi bật hiệu ứng (22/12/2026)

E10 là E9 cộng **một** bản sửa: bộ nhớ tạm của các hiệu ứng ảnh được dời ra khỏi vùng firmware gốc đang dùng khi chụp.
Mã: m8 `dc9ec6c50b` (nhánh `haibangdang/xt20-lut-stock`), 50 mod, nền cap26. Bản sửa là commit `020f5eb380` của
Marian Mularski (MariMul), có trong cap28b.

| File (thẻ SD) | Byte | SHA-256 |
|---|---:|---|
| `ffboot.bin` (như E9) | 71.680 | `e86c4a51ba658189f634abcfb0554d97c147c918289a3d25a2976a1881eab81d` |
| `ffsys.bin` (như E9) | 2.048 | `d72448807cd394f157e31f38f1fb8eac4f628b7ddb674fa1fc1c447c68103d8e` |
| `FMPATCH.BIN` | 1.670.640 | `24bf2f44ea62c2719b5d2ebad6ed3d634d5ad377d375c7445137263c4fc7157d` |
| `FUJIMOD/LUTS/*.CUB` | 8 file | giống E7/E8/E9 |

- Chân trang FUJIMOD: `0.2.0-dc9ec6c 2026-12-22`.
- Chỉ `FMPATCH.BIN` khác E9. Thẻ đang có E8 hoặc E9 thì chỉ cần thay file này. Cài đặt và LUT trên thẻ giữ nguyên.
- Nếu máy lỗi: chép lại `FMPATCH.BIN` của E9 (`bcb7161e…`), nhưng khi đó dùng ISO cố định hoặc tắt hiệu ứng.
- 37 thay đổi trên nền cap26 `249184dba9` (xem [CREDITS.md](../CREDITS.md)).

## Lỗi được sửa

- **Người dùng cap26 báo:** AUTO ISO thì JPEG có vệt ngang; AUTO ISO với recipe Classic Cuban Neg thì máy treo. ISO tay
  không bị.
- **Nguyên nhân (upstream tìm ra từ một JPEG thật):** 2 MiB bộ nhớ tạm của COLOR CHROME, GRAIN, CLARITY… nằm ở
  `0x5400000..0x5600000`, lọt trong vùng làm việc `0x050ee000..0x05692000` của firmware gốc. Hai bên ghi đè lên nhau.
- **E8 và E9 đều dính.** Giả lập không tự ghi vào vùng này, nên trước đó không thấy lỗi.
- **Sửa:** dời vùng tạm sang `0x5700000..0x5900000`. Vùng này không chồng lên bộ nhớ xem trước LUT (`0x05b12000` trở lên).
- E10 khác E9 đúng 3 lệnh máy (địa chỉ `0x540` thành `0x570`), cộng chuỗi phiên bản và ngày.

## Đã kiểm trên giả lập (bản l20)

| Kiểm | Kết quả |
|---|---|
| Bản dựng l20 | Stack gate 0 FAIL; khởi động từ thẻ SD tới màn chụp; bản thường trú tới màn chụp; loader cũ `e86c4a51…` khởi động được |
| Không ai ghi đè: COLOR CHROME + FX BLUE STRONG, ISO AUTO1 (ISO 250) | JPEG của E9 và E10 giống nhau từng byte |
| Ghi đè vùng firmware gốc dùng khi chụp, **E9** | Hỏng: 40,34 % điểm ảnh khác, mất COLOR CHROME; tấm sau cũng hỏng |
| Ghi đè vùng đó, **E10** | Không khác điểm ảnh nào; tấm sau cũng đúng |
| ISO 6400, DR400, recipe Classic Cuban Neg, 2 tấm | Sạch, không vệt ngang; cỡ file bằng đúng E9 ngày 18/12 |
| AUTO3 (máy chọn ISO 800), Classic Cuban Neg, 2 tấm | Sạch, không vệt ngang; cỡ file bằng đúng E9 ngày 18/12; máy không treo |
| Bộ nhớ sau khi chụp | Hiệu ứng chỉ ghi trong vùng tạm mới, 0 khối bị đổi ngoài vùng đó |
| Hồi quy LUT (`lut_probe2`) | Đạt như E9: LUT áp đúng, OFF trả lại y hệt |
| Hồi quy EYE SENSOR DELAY | Khởi động với `2.0sec` đã lưu: đọc ra đúng 2,0 s |
| Hồi quy tiêu cự (`focal_probe4`) | Đạt 19/19 mục kiểm |

**Giới hạn:**
- Giả lập không tự tạo ra vệt đen như máy thật. Phép thử trên ghi đè vùng nhớ một cách chủ động, theo đúng vùng upstream
  đã xác định.
- Máy treo với Classic Cuban Neg chưa bao giờ tái hiện được trên giả lập, nên chưa chứng minh được là hết hẳn.
- E10 **chưa chạy trên máy thật**.

## Cách thử trên máy

1. Thay `FMPATCH.BIN` trên thẻ, bật máy. Chân trang FUJIMOD phải ghi `0.2.0-dc9ec6c`.
2. Đặt AUTO ISO (max 1600 trở lên), COLOR CHROME STRONG, FX BLUE STRONG, JPEG FINE. Chụp khoảng 10 tấm ở chỗ hơi tối để
   ISO tự nhảy lên 800–1600.
3. Phóng to từng tấm: không được có vệt ngang đen hay dải màu khác.
4. Nạp recipe Classic Cuban Neg với AUTO ISO, chụp 5 tấm. Máy phải chụp và xem lại bình thường.
5. Nếu còn vệt hoặc treo: giữ lại file JPEG/RAF gốc và thư mục `FUJIMOD` trên thẻ để gửi kèm báo lỗi.
