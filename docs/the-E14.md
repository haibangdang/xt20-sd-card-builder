# Thẻ E14: lấy nét pha và nhận diện mặt (23/12/2026)

E14 là E10 cộng bốn mục mới trong **AF/MF SETTING**, trang 3/3. Cả bốn mặc định **OFF**; khi OFF, máy lấy nét và tìm mặt
như firmware gốc. Mã: m8 `a5c00e3e9a` (nhánh `haibangdang/xt20-lut-stock`), 52 mod, nền cap26.

| File (thẻ SD) | Byte | SHA-256 |
|---|---:|---|
| `ffboot.bin` (như E9, E10) | 71.680 | `e86c4a51ba658189f634abcfb0554d97c147c918289a3d25a2976a1881eab81d` |
| `ffsys.bin` (như E9, E10) | 2.048 | `d72448807cd394f157e31f38f1fb8eac4f628b7ddb674fa1fc1c447c68103d8e` |
| `FMPATCH.BIN` | 1.772.268 | `3810d83147c3fb288da54d2eaf0d1dafa06ec35a86aaeeda4c2cce04098ea028` |

- Chân trang FUJIMOD: `0.2.0-a5c00e3 2026-12-23`.
- Thẻ đang có E8, E9 hoặc E10: chỉ `FMPATCH.BIN` đổi. Cài đặt và LUT trên thẻ giữ nguyên.
- Muốn quay lại E10: tải repo này ở commit `98cf7f0` và dựng lại.

## Lấy nét

Máy có hai cách lấy nét. **Pha** biết ngay phải xoay nét về phía nào nên nhanh. **Tương phản** phải rà tới rà lui nên chậm.

**PHASE AF RANGE**: dùng được pha trong nhiều tình huống hơn.

| Mức | Máy làm gì |
|---|---|
| OFF | Như máy gốc: ở AF-S, pha chỉ dùng tới F8 |
| WIDE | AF-S dùng pha tới F11, theo giá trị của X-T2/X-H1. AF-C dùng pha trong cảnh tối hơn; khi bấm nửa nút là 1 stop, bằng AF-S |
| WIDE+ZONE | Như WIDE. Khi dùng AF-C với ZONE, máy theo nhóm điểm khớp nhau nhất, bớt bị nền phía sau kéo nét đi |

**AF-S PHASE RETRY**: cho lúc chuyển từ vật xa sang vật gần. Chỉ áp dụng khi chụp ảnh AF-S.

| Mức | Máy làm gì |
|---|---|
| OFF | Như máy gốc: đo pha tối đa 3 lần rồi dò tương phản |
| MORE | Đo pha tối đa 6 lần |
| MORE+WIDE | Đo tối đa 6 lần, và lần cuối chấp nhận độ lệch gấp đôi. Ít phải rà hơn nhưng có thể kém chính xác hơn |

## Nhận diện mặt

Phải bật **FACE/EYE DETECTION SETTING** của máy (trang 1/3) thì hai mục này mới chạy.

**AI FACE CHECK**: một mạng nơ-ron nhỏ (YuNet-s) kiểm lại các khuôn mặt máy báo.

| Mức | Máy làm gì |
|---|---|
| OFF | Như máy gốc |
| FILTER | Bỏ khung nằm ở chỗ không phải mặt |
| FILTER+FIND | Như FILTER. Khi máy mất dấu mặt (quay ngang, cúi), khung đi theo người bằng màu và hoa văn. Khi chưa có mặt nào, mạng tự tìm thêm |

**FAR FACE SEARCH**: phóng to vùng quanh điểm lấy nét để tìm mặt nhỏ. Cần AI FACE CHECK ở FILTER hoặc FILTER+FIND.

| Mức | Mặt nhỏ nhất thấy được, so với chiều cao khung hình |
|---|---|
| OFF | 1/10, như máy gốc |
| 1.5X | 1/15 |
| 1.5X+2X | 1/20 |

Ngoài ra, E14 có sáu bản sửa cho HDR MERGE và FACE SELECT.

## Đã kiểm

- **Trên giả lập, đúng `FMPATCH.BIN` này:** khởi động từ thẻ, menu và lưu cài đặt, chụp ở AF-S/AF-C/MF, khuôn mặt, FACE SELECT,
  HDR MERGE, RESIZE, AUTO ISO, LUT, tiêu cự, EYE SENSOR DELAY, chuyển sang quay phim: đạt.
- **Khi OFF:** 1.500 lần bấm AF-S mô phỏng trong mã gốc cho kết quả giống hệt firmware gốc.
- **Trên một máy X-T20 thật, thẻ E13** (cùng phần khuôn mặt), một clip, mỗi bên quay một lần, trước và sau khi bật FILTER+FIND và
  1.5X+2X:

| | Trước | Sau |
|---|---:|---:|
| Khung nằm đúng trên mặt | 50 % | 80 % |
| Với mặt nhỏ ở xa | 25 % | 81 % |
| Lâu nhất không có khung đúng | 5,1 giây | 0,7 giây |

## Giới hạn

- **PHASE AF RANGE và AF-S PHASE RETRY chưa thử trên máy thật.** Giả lập không mô phỏng được việc đo pha, nên chưa biết lấy nét có
  nhanh hoặc đúng hơn không.
- Trong chỗ tối, kết quả pha kém chắc hơn. Máy hay báo nét nhầm thì đặt PHASE AF RANGE về OFF.
- Ô 2X của FAR FACE SEARCH có thể tự tắt giữa chừng. Tắt rồi bật lại máy là dùng lại được.
- Khi người đi nhanh, khung có lúc còn ở chỗ cũ tối đa khoảng 0,4 giây.

## Cách thử lấy nét

1. **AF-S:** đặt máy trên chân, lấy nét vật xa rồi vật cách khoảng 0,5 m, 10 lần ở mỗi mức của AF-S PHASE RETRY. Chụp lại mỗi lần để
   xem ảnh có nét thật không.
2. **AF-C:** trong phòng hơi tối, khẩu F8, bấm nửa nút 10 lần với PHASE AF RANGE = OFF, rồi 10 lần với WIDE. Xem máy có rà tới
   rà lui không.
