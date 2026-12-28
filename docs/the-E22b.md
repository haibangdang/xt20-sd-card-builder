# Thẻ E22b: menu dạng cột, nhận người quen bằng mã của máy (28/12/2026)

So với E17, E22b có ba trang menu mới, nhận ra người đã đăng ký, và sửa lỗi mất cài đặt khi đổi qua lại với firmware gốc.
Mã: m8 `8a6cee01ef`, 56 mod, nền cap26.

| File (thẻ SD) | Byte | SHA-256 |
|---|---:|---|
| `ffboot.bin` (như E9–E17) | 71.680 | `e86c4a51ba658189f634abcfb0554d97c147c918289a3d25a2976a1881eab81d` |
| `ffsys.bin` (như E9–E17) | 2.048 | `d72448807cd394f157e31f38f1fb8eac4f628b7ddb674fa1fc1c447c68103d8e` |
| `FMPATCH.BIN` | 1.870.826 | `d71980efbb6c8e94256d50786cf6c2e7151b984e028974dbf8da08af139cd03d` |

- Số bản: `0.2.0-8a6cee0 2026-12-28`, hiện khi bật DEV TOOLS > DEVELOPER SETTING > BUILD OVERLAY.
- Thẻ đang có E9 đến E17: chỉ `FMPATCH.BIN` đổi. Cài đặt và LUT trên thẻ giữ nguyên.
- Muốn quay lại E17: tải repo này ở commit `1696691` và dựng lại.

## MOVIE MODE: ba cột

MOVIE SETTING > MOVIE MODE là một trang có ba cột: độ phân giải, fps, bitrate. TRÁI/PHẢI đổi cột, LÊN/XUỐNG đổi giá trị, MENU/OK lưu,
BACK bỏ qua. Trang ghi luôn kích thước khung hình, thời gian quay được và tốc độ thẻ cần có. Chỉ chọn được những gì đi được với nhau.
260 Mbps chỉ dành cho 4K và cần thẻ nhanh.

## AI FACE CHECK: hai cột

AI FACE CHECK và FAR FACE SEARCH nằm chung một trang trong AF/MF SETTING. Các mức giống E17
([giải thích từng mức](https://github.com/haibangdang/xt20-sd-card-builder/blob/1696691/docs/the-E17.md)). FAR FACE SEARCH chỉ chạy khi AI FACE CHECK bật.

## FACE RECOGNITION: nhận người quen (thử nghiệm)

Đăng ký tới 8 người, P1 đến P8. Khi người đó ở trong khung ngắm, khung mặt có tên P1…P8, và máy ưu tiên lấy nét vào số nhỏ nhất.

1. Bật FACE/EYE DETECTION SETTING của máy và AI FACE CHECK.
2. AF/MF SETTING > FACE RECOGNITION, chọn một ô rồi MENU/OK:
   - **REGISTER**: quay về khung ngắm, đưa máy vào mặt, giữ yên tới khi đủ 5 ảnh.
   - **FROM A PHOTO**: lấy mặt từ ảnh có sẵn trên thẻ (JPEG, RAF). TRÁI/PHẢI đổi ảnh, LÊN/XUỐNG chọn mặt trong ảnh nhiều người.
   - **CHANGE ORDER**: đổi chỗ hai người. **DELETE**: xoá.
3. Hàng RECOGNITION bật hoặc tắt nhận diện. DELETE ALL xoá tất cả.

**Độ chính xác vừa phải.** Đo trên PC với ảnh báo chí công khai, 5 ảnh đăng ký, một lần nhìn:

| Mặt cao trong khung ngắm (cao 480 điểm ảnh) | Nhận đúng | Nhầm một người lạ với một người cụ thể |
|---|---|---|
| 90 điểm ảnh | 58 % | 0,5 % |
| 45 điểm ảnh | 55 % | 0,4 % |
| 28 điểm ảnh | 39 % | 0,2 % |

- Trên máy, thẻ gộp sáu lần nhìn gần nhất. Hãy đăng ký 5–10 ảnh khác nhau về ánh sáng và nét mặt. Chỉ 1–2 ảnh thì nhận rất yếu.
- Mặt phải nhìn thẳng. Càng nhiều người trong sổ thì càng dễ gọi nhầm tên.
- Thẻ ít khi phát hiện được khi bạn đăng ký nhầm người vào một ô đã có.
- Phần đo khuôn mặt là mã nhận mặt đời cũ còn nằm trong firmware 2.11 mà menu không dùng tới. Gói này không mang theo mã đó.
- Dữ liệu khuôn mặt nằm trên thẻ: `FUJIMOD/FACESF.BIN` và `FACEF1.PIC`…`FACEF8.PIC`. DELETE ALL xoá nội dung của chúng.

## Khác

- Cài đặt của mod (ví dụ ULTRAFINE+RAW) không còn mất khi đổi qua lại giữa thẻ mod và firmware gốc.
- INTERVAL PRIORITY MODE và INTERVAL TIMER EXP SMOOTHING cho chụp hẹn giờ.
- Tên film có màu trong menu FILM SIMULATION, tắt được trong SCREEN SET-UP.
- BATTERY LOG (DEVELOPER SETTING) ghi mức pin mỗi phút vào `FUJIMOD/BATTERY.CSV`.

## Đã kiểm

- **Trên giả lập, đúng `FMPATCH.BIN` này:** khởi động từ thẻ, các trang menu mới, đăng ký bằng máy và từ ảnh, nhận lại người đã đăng ký, đổi thứ tự, dò và chọn mặt: đạt. Với người chỉ đăng ký 1–2 ảnh, thẻ có lúc không nhận ra.
- **Trên giả lập, bản dựng ngay trước đó** (chỉ khác thứ tự hai dòng PHASE AF RANGE và AF-S PHASE RETRY): LUT, HDR MERGE, AUTO ISO, vào chế độ phim rồi quay lại: đạt.
- **Chưa chạy trên máy thật.** Phần nhận mặt gọi mã có sẵn của máy, cũng mới chạy trên giả lập. Ảnh hưởng tới pin chưa đo.
- **Lỗi vẽ đã biết:** trong FUJIMOD SET-UP, bấm xuống thì vạch chọn lệch sang dòng trống. Bấm OK vẫn mở DEV TOOLS.
