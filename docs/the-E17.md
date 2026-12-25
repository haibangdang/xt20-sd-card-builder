# Thẻ E17: lấy nét pha, mặt nhỏ và xa, nút Fn (24/12/2026)

E17 là bản mới nhất trong repo này. So với E14, nó sửa lỗi nút Fn và nhận mặt nhỏ tốt hơn. Không có mục menu mới, chỉ có thêm một
mức cho FAR FACE SEARCH. Mã: m8 `95b1177585` (nhánh `haibangdang/xt20-lut-stock`), 52 mod, nền cap26.

| File (thẻ SD) | Byte | SHA-256 |
|---|---:|---|
| `ffboot.bin` (như E9–E14) | 71.680 | `e86c4a51ba658189f634abcfb0554d97c147c918289a3d25a2976a1881eab81d` |
| `ffsys.bin` (như E9–E14) | 2.048 | `d72448807cd394f157e31f38f1fb8eac4f628b7ddb674fa1fc1c447c68103d8e` |
| `FMPATCH.BIN` | 1.774.564 | `afa5fac6d6c17be1126e7ca5c5de1077576ba574deae405441ffe1c9d99f557c` |

- Chân trang FUJIMOD: `0.2.0-95b1177 2026-12-24`.
- Thẻ đang có E8 đến E14: chỉ `FMPATCH.BIN` đổi. Cài đặt và LUT trên thẻ giữ nguyên.
- Muốn quay lại E14: tải repo này ở commit `a009085` và dựng lại. E14 không có mức 1.5X+2X+5X, nên hãy chọn lại FAR FACE SEARCH.

## Mới so với E14

1. **Nút Fn giữ đúng chức năng sau khi tắt máy.** Trước đây, nút gán cho FACE SELECT bị trống, nút gán cho SNAP FOCUS mở danh sách
   khoảng cách. Cách sửa là của opok (upstream #4740). Nếu nút đã bị hỏng ở E14, gán lại một lần trong E17.
2. **Mặt nhỏ được nhìn đủ chi tiết.** Trên PC, mạng nhận 99 % mặt cao 20 điểm ảnh (trên ảnh 640×480), trước đây là 54 %.
3. **Bớt khung nhầm.** Mặt mới phải qua hai lần nhìn với hai cỡ cắt khác nhau. Mặt rất rõ thì hiện khung ngay.
4. **FAR FACE SEARCH có thêm mức 1.5X+2X+5X.** Ở mức 2X và 5X, mạng tự nhìn vùng quanh điểm lấy nét, vì bộ dò của máy không phóng to
   được. Hai mức này nay chạy cả khi AI FACE CHECK chỉ ở FILTER.
5. Khi FAR FACE SEARCH bật mà AI FACE CHECK tắt, dòng menu ghi `FAR FACE: AI CHECK OFF`.

## Lấy nét

Máy có hai cách lấy nét. **Pha** biết ngay phải xoay nét về phía nào nên nhanh. **Tương phản** phải rà tới rà lui nên chậm.
Hai mục dưới đây nằm trong **AF/MF SETTING**, trang 3/3, mặc định **OFF**, giống hệt E14.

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

Phải bật **FACE/EYE DETECTION SETTING** của máy (trang 1/3) thì hai mục này mới chạy. Cả hai cũng ở trang 3/3, mặc định **OFF**.

**AI FACE CHECK**: một mạng nơ-ron nhỏ (YuNet-s) kiểm lại các khuôn mặt máy báo.

| Mức | Máy làm gì |
|---|---|
| OFF | Như máy gốc |
| FILTER | Bỏ khung nằm ở chỗ không phải mặt |
| FILTER+FIND | Như FILTER. Khi máy mất dấu mặt (quay ngang, cúi), khung đi theo người bằng màu và hoa văn. Khi chưa có mặt nào, mạng tự tìm thêm |

**FAR FACE SEARCH**: tìm mặt nhỏ quanh điểm lấy nét. Cần AI FACE CHECK ở FILTER hoặc FILTER+FIND.

| Mức | Mặt nhỏ nhất thấy được, so với chiều cao khung hình |
|---|---|
| OFF | 1/10, như máy gốc |
| 1.5X | 1/15 |
| 1.5X+2X | khoảng 1/24 |
| 1.5X+2X+5X | khoảng 1/30, nếu điểm lấy nét nằm **ngay trên mặt** |

Mặt càng nhỏ thì khung càng hay chớp tắt. Thử trên PC với ảnh tối, nhiễu và hơi mất nét, ở mức cao nhất: mặt cao 1/20 khung hình có khung
38–47 % thời gian, mặt cao 1/10 có khung 67–71 % thời gian.

E17 chỉ tìm và giữ khung mặt, **không nhận ra người đó là ai**.

## Đã kiểm

- **Trên giả lập, đúng `FMPATCH.BIN` này:** khởi động từ thẻ, menu và lưu cài đặt, chụp ở AF-S/AF-C/MF, khuôn mặt ở cả ba mức xa,
  FACE SELECT, nút Fn sau khi tắt bật máy, AUTO ISO, LUT, tiêu cự, EYE SENSOR DELAY, vào chế độ phim rồi quay lại: đạt.
- HDR MERGE và RESIZE không chạy lại, vì mã hai phần này không đổi so với E14.
- **Trên một máy X-T20 thật:** đã chạy một thẻ thử có cùng phần khuôn mặt này. Mặt người ở 35 mm hiện khung ổn định hơn bản E16. Chưa đo
  thành số, và file `FMPATCH.BIN` của E17 chưa được chạy riêng trên máy thật.

## Giới hạn

- **Vẫn có khung nhầm.** Trên máy thật, cụm nút D-pad của tay cầm Xbox vẫn bị nhận là mặt (mặt lộn ngược).
- FILTER kèm 1.5X+2X hoặc 1.5X+2X+5X có thêm khung nhầm khi lia máy nhanh. Nếu thấy phiền, đặt FAR FACE SEARCH về 1.5X hoặc OFF.
- **PHASE AF RANGE và AF-S PHASE RETRY chưa thử trên máy thật.** Giả lập không mô phỏng được việc đo pha, nên chưa biết lấy nét có
  nhanh hoặc đúng hơn không. Máy hay báo nét nhầm thì đặt PHASE AF RANGE về OFF.
- Lấy nét tay với MF ASSIST = DIGITAL SPLIT IMAGE rồi chụp có LUT hoặc hiệu ứng: **có thể** hỏng ảnh. Điều này suy ra từ mã, chưa
  thử; E10–E14 cũng vậy.

## Cách thử lấy nét

1. **AF-S:** đặt máy trên chân, lấy nét vật xa rồi vật cách khoảng 0,5 m, 10 lần ở mỗi mức của AF-S PHASE RETRY. Chụp lại mỗi lần để
   xem ảnh có nét thật không.
2. **AF-C:** trong phòng hơi tối, khẩu F8, bấm nửa nút 10 lần với PHASE AF RANGE = OFF, rồi 10 lần với WIDE. Xem máy có rà tới
   rà lui không.
