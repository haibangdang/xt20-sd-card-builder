# X-T20 SD card builder: thẻ nhanh E17 / fast card E17

[Tiếng Việt](#tiếng-việt) · [English](#english) · [Ghi công / Credits](CREDITS.md) · [Điều khoản / Terms](TERMS.txt)

---

## Tiếng Việt

### Đây là gì

Công cụ Windows tạo thẻ SD **nhanh (SD boot v2)** E17 cho **Fujifilm X-T20 chạy firmware 2.11**, gồm ba file
`ffboot.bin`, `ffsys.bin` và `FMPATCH.BIN`, bằng Python trên máy bạn. Mất khoảng 15–20 giây.

**Repo không chứa:**
- firmware hay byte nào của Fujifilm, kể cả dữ liệu tính ra từ firmware;
- ảnh chụp giao diện của máy;
- mã nguồn upstream hay patch trên mã nguồn đó.

**Cách tạo thẻ:**
- Bạn tự tải 3 file firmware từ trang chính thức của Fujifilm.
- `builder\build_card.py` (Python, chỉ dùng thư viện chuẩn) đọc 3 file đó để tính lại mọi dữ liệu cần lấy từ firmware,
  kể cả bảng màu 3D 235 KB của ETERNA BLEACH BYPASS, NOSTALGIC Neg. và REALA ACE (`builder\xt20_tables.py`).
- Nó ghép với bản vá `builder\xt20-211-e17.xt20patch`, rồi kiểm SHA-256 từng file trước khi ghi.
- `builder\` được xuất từ repo bảo trì riêng tư `haibangdang/xt20-card-builder-maintainer` bằng
  `release.py export e17`. Lệnh này chỉ chép khi không đoạn 16 byte nào của các file trùng 3 file firmware. Commit
  nguồn và SHA-256 từng file nằm trong [`builder/SOURCE.txt`](builder/SOURCE.txt).

**Mới trong E17 (24/12/2026), so với E14:**
- Nút Fn gán cho FACE SELECT hoặc SNAP FOCUS giữ đúng chức năng sau khi tắt máy.
- Nhận mặt nhỏ tốt hơn, bớt khung nhầm. FAR FACE SEARCH có thêm mức **1.5X+2X+5X**.
- Giải thích từng mức và các giới hạn: [`docs/the-E17.md`](docs/the-E17.md).

Bốn mục lấy nét và nhận diện mặt nằm ở AF/MF SETTING, trang 3/3, mặc định OFF. Hai mục lấy nét pha **chưa thử trên máy thật**.
Muốn dựng thẻ E14 cũ: dùng repo này ở commit `a009085`.

**Thẻ E17:** 52 mod trên nền cap26, menu gốc của máy (không giao diện Focal):

| Tính năng | Ở đâu trên máy |
|---|---|
| PHASE AF RANGE: lấy nét pha tới F11 ở AF-S, và trong cảnh tối hơn ở AF-C | AF/MF SETTING |
| AF-S PHASE RETRY: đo pha tối đa 6 lần trước khi dò tương phản | AF/MF SETTING |
| AI FACE CHECK: bỏ khung mặt sai, bám theo mặt máy làm mất | AF/MF SETTING |
| FAR FACE SEARCH: tìm mặt nhỏ quanh điểm lấy nét, ba mức tới 1.5X+2X+5X | AF/MF SETTING |
| EYE SENSOR DELAY 13 mức: OFF, 0,1–1,0 s, 1,5 s, 2,0 s | SET UP > SCREEN SET-UP |
| LUT từ thẻ (`FUJIMOD\LUTS\*.cube`) | I.Q. > LUT |
| HDR MERGE: ghép bộ AE BKT 3 khung | Khi RAW CONVERSION |
| Hiện tiêu cự theo vòng zoom | Live view / EVF / PLAY |
| 7 giả lập phim thêm, CLARITY, COLOR CHROME, GRAIN, HALATION, recipe, BITRATE FHD… | I.Q., MOVIE, SET UP |

### Cần có

- **Windows 10/11.**
- **Python 3.8+.** Nếu máy chưa có, file `.bat` đề nghị cài bằng winget.
- **Ba file firmware** tải từ Fujifilm (mã SHA-256 nằm trong [`firmware.tsv`](firmware.tsv)):

| Máy | Phiên bản | File | Byte | Trang chính thức | Link file |
|---|---|---|---:|---|---|
| X-T20 | 2.11 | `FWUP0013.DAT` | 53.543.984 | [x-t20](https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-t20/) | [FWUP0013.DAT](https://dl.fujifilm-x.com/support/firmware/x-t20-211-c11o28bm/FWUP0013.DAT) |
| X-H1 | 2.15 | `FWUP0015.DAT` | 54.407.600 | [x-h1](https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-h1/) | [FWUP0015.DAT](https://dl.fujifilm-x.com/support/firmware/x-h1-215-og6u23as/FWUP0015.DAT) |
| X100VI | 1.31 | `FPUPDATE.DAT` | 109.251.576 | [x100vi](https://www.fujifilm-x.com/global/support/download/firmware/cameras/x100vi/) | [FPUPDATE.DAT](https://dl.fujifilm-x.com/support/firmware/x100vi-131-a7wr26ib/FPUPDATE.DAT) |

X-H1 và X100VI chỉ được đọc trên máy tính, để tính dữ liệu giả lập phim, bảng màu 3D, icon và mô tả. Không chép
chúng vào thẻ, không cập nhật máy nào bằng chúng.

### Cách dùng

1. Nhấp đúp **`TaoThe-CreateCard.bat`**.
2. Đọc điều khoản, gõ **`yes`**.
3. Màn hình hiện link firmware; gõ `open` để mở các trang tải. Tải 3 file, ví dụ vào `Downloads`.
4. Chỉ nhấn Enter để công cụ tự tìm trong Downloads, Desktop và thư mục công cụ, hoặc gõ/dán/kéo thả thư mục chứa
   firmware. Công cụ kiểm SHA-256; trình duyệt có đổi tên file (`FWUP0015 (1).DAT`) cũng được. Thiếu file thì nó hỏi
   lại thư mục khác.
5. Gõ **`yes`** để tạo thẻ. File thẻ nằm ở `out\card\`.
6. Nếu muốn chép vào thẻ:
   - nhập ký tự ổ thẻ SD (thẻ phải là **FAT32**) rồi gõ **`yes`**;
   - 3 file cũ trên thẻ được sao lưu trước vào `out\sd-backup-…`;
   - công cụ không định dạng, không xoá gì.

**Kết quả đúng:**

| File | Byte | SHA-256 |
|---|---:|---|
| `ffboot.bin` | 71.680 | `e86c4a51ba658189f634abcfb0554d97c147c918289a3d25a2976a1881eab81d` |
| `ffsys.bin` | 2.048 | `d72448807cd394f157e31f38f1fb8eac4f628b7ddb674fa1fc1c447c68103d8e` |
| `FMPATCH.BIN` | 1.774.564 | `afa5fac6d6c17be1126e7ca5c5de1077576ba574deae405441ffe1c9d99f557c` |

### Dùng trên máy

- Bật máy bằng thẻ: giữ **nhấn bánh xe lệnh sau + nút Xoá** khi bật. Bật thường là firmware gốc.
- Chỉ **firmware 2.11**.
- **Không** cập nhật firmware, **không** vào service mode khi thẻ còn trong máy.
- **Không** dùng Automatic Boot.
- LUT: chép file `.cube` vào `FUJIMOD\LUTS\` trên thẻ.
- Nếu máy treo: tắt máy, tháo pin, rút thẻ, bật lại bình thường. Muốn quay lại bản cũ thì chép lại file từ
  `out\sd-backup-…`.

### Bản vá chứa gì

- **Bản vá chỉ mang phần do người làm mod viết:**
  - mã mod đã biên dịch, mọi byte lấy từ firmware đã được xoá;
  - vị trí dữ liệu cần đọc lại từ firmware của bạn;
  - các hiệu chỉnh màu của cộng đồng, dưới dạng độ lệch;
  - các tham số mà cộng đồng khớp cho luật màu của REALA ACE;
  - mạng nhận diện mặt YuNet-s (BSD 3-Clause, [`builder/LICENSE.yunet`](builder/LICENSE.yunet)).
- **Máy bạn tự tính lại:**
  - `ffsys.bin`;
  - thông số 6 giả lập phim, 15 icon và 5 mô tả;
  - bảng màu 3D của ba film (235 KB), làm tròn đúng nên máy nào cũng ra cùng từng byte;
  - 2.679 đoạn trùng firmware;
  - 350 byte gốc và CRC mà `FMPATCH.BIN` dùng để kiểm.
- **Kiểm khi đóng gói:**
  - không đoạn 16 byte nào của bản vá trùng firmware;
  - dựng lại ra đúng từng byte thẻ E17.
- **Giới hạn:** một số tham số thuật toán mà người làm mod giải mã từ firmware rồi viết thành số trong mã nguồn (luật
  COLOR CHROME, CLARITY, F-Log) nằm trong mã mod.
- **Bản quyền:**
  - Fujifilm: repo không mang byte firmware nào; mỗi người tự tải firmware và chỉ đọc nó trên máy mình.
  - Mã mod đã biên dịch trong bản vá, và phép tính bảng phim trong `xt20_tables.py`, là công sức của các tác giả
    upstream ([CREDITS.md](CREDITS.md)). Chỉ dùng cho bạn; không phát tán khi chưa được nhóm upstream đồng ý.

### Tình trạng kiểm thử

- **Công cụ:** chạy trọn trên Windows: điều khoản, kiểm firmware có file bị đổi tên, Python, tạo thẻ. Kết quả đúng
  từng byte, khoảng 15 giây. Dựng thử trên Linux ARM64 cũng ra đúng từng byte.
- **Script chép thẻ:** đã thử việc từ chối ổ cứng và ổ không tồn tại. Chưa chép lên thẻ thật.
- **Thẻ E17 trên giả lập:** khởi động từ thẻ SD, menu, chụp ảnh, khuôn mặt, nút Fn, AUTO ISO, LUT, EYE SENSOR DELAY và tiêu cự đều
  đạt. HDR MERGE đã thử ở E14, mã không đổi. Giả lập không mô phỏng được việc đo pha.
- **Trên máy thật:** một thẻ thử có cùng phần khuôn mặt đã chạy. Mặt nhỏ hiện khung ổn định hơn bản trước, nhưng cụm nút D-pad của một
  tay cầm chơi game vẫn bị nhận nhầm là mặt. **Chưa thử:** hai mục lấy nét pha, AUTO ISO, thời gian cảm biến mắt.

---

## English

### What this is

A Windows tool that builds the **fast (SD boot v2)** card E17 for the **Fujifilm X-T20 on firmware 2.11**: `ffboot.bin`,
`ffsys.bin` and `FMPATCH.BIN`, with Python on your computer. It takes about 15–20 seconds.

**The repository holds no:**
- firmware nor any Fujifilm byte, including data computed from the firmware;
- screenshots of the camera's interface;
- upstream sources or patches over them.

**How the card is built:**
- You download three official firmware files from Fujifilm.
- `builder\build_card.py` (Python, standard library only) computes everything taken from the firmware from those
  files.
- It combines that with the patch `builder\xt20-211-e17.xt20patch`, then checks each file's SHA-256 before writing it.
- `builder\` is exported from the private maintainer repository `haibangdang/xt20-card-builder-maintainer` with
  `release.py export e17`, which copies only when no 16-byte window of the files occurs in the three firmware files. The
  source commit and each file's SHA-256 are in [`builder/SOURCE.txt`](builder/SOURCE.txt).

**New in E17 (2026-12-24), since E14:**
- An Fn button set to FACE SELECT or SNAP FOCUS keeps its function after a power cycle.
- Small faces are found more often, with fewer false frames. FAR FACE SEARCH gains a **1.5X+2X+5X** level.
- Details and limits (Vietnamese): [`docs/the-E17.md`](docs/the-E17.md).

The four focus and face rows are in AF/MF SETTING, page 3/3, OFF by default:
- **PHASE AF RANGE:** phase detection up to F11 in AF-S (stock F8), and in darker scenes in AF-C. WIDE+ZONE also makes an AF-C
  zone follow the largest group of points that agree.
- **AF-S PHASE RETRY:** up to six phase readings (stock three) before the contrast search.
- **AI FACE CHECK:** a small neural network removes false faces (FILTER), and follows or finds faces the camera loses
  (FILTER+FIND).
- **FAR FACE SEARCH:** looks for smaller faces around the focus point. Needs AI FACE CHECK. At 1.5X+2X+5X, put the focus point
  right on the face.

The two phase detection rows are **not tested on a camera yet**. To build the older card E14, use this repository at commit
`a009085`.

**Card E17:** 52 mods on the cap26 base, using the camera's stock menus (no Focal UI). See the table above:
- the four focus and face rows;
- EYE SENSOR DELAY with 13 levels;
- card LUTs in I.Q. > LUT;
- HDR MERGE in RAW CONVERSION;
- focal length display;
- 7 extra film simulations, CLARITY, COLOR CHROME, GRAIN, HALATION, recipes, FHD bitrate and more.

### Requirements

- **Windows 10/11.**
- **Python 3.8+.** The `.bat` offers a winget install if Python is missing.
- **The three Fujifilm files** in the table above (SHA-256 in [`firmware.tsv`](firmware.tsv)). X-H1 and X100VI are only
  read on the computer for film-simulation data, 3D colour tables, icons and descriptions. Never copy them to the card
  or update a camera with them.

### Usage

1. Double-click **`TaoThe-CreateCard.bat`**.
2. Read the terms and type **`yes`**.
3. The firmware links appear; type `open` to open the download pages. Download the 3 files, e.g. into `Downloads`.
4. Press Enter alone to search Downloads, Desktop and the tool's folder, or type, paste or drag the firmware folder.
   The tool checks the SHA-256; browser-renamed files (`FWUP0015 (1).DAT`) are fine. If files are missing, it asks
   for another folder.
5. Type **`yes`** to build the card. The files appear in `out\card\`, with the SHA-256 values in the table above.
6. To copy them to a card:
   - enter the SD card drive letter (the card must be **FAT32**) and type **`yes`**;
   - the 3 old files on the card are backed up first to `out\sd-backup-…`;
   - nothing is formatted or deleted.

### On the camera

- Boot from the card: hold the **rear command dial pressed + Delete** while switching on. A normal power-on runs the
  stock firmware.
- **Firmware 2.11 only.**
- **Never** update the firmware or enter service mode with the card inserted.
- **Do not** use Automatic Boot.
- LUTs: copy `.cube` files to `FUJIMOD\LUTS\` on the card.
- If the camera hangs: power off, remove the battery and the card, power on normally. Restore the old files from
  `out\sd-backup-…` to go back.

### What the patch holds

- **The patch holds only the mod authors' work:**
  - the compiled mod with every firmware byte cleared;
  - where to read data back from your firmware;
  - community colour calibrations as differences;
  - the parameters the community fitted for REALA ACE's colour law;
  - the YuNet-s face detection network (BSD 3-Clause, [`builder/LICENSE.yunet`](builder/LICENSE.yunet)).
- **Your computer computes:**
  - `ffsys.bin`;
  - 6 film simulations' parameters, 15 icons and 5 descriptions;
  - three films' 3D colour tables (235 KB), correctly rounded so every computer gets the same bytes;
  - 2,679 spans shared with the firmware;
  - the 350 stock values and CRCs `FMPATCH.BIN` checks.
- **Checked when the package was made:**
  - no 16-byte window of the patch occurs in any firmware image;
  - the rebuild is byte-identical to card E17.
- **Limit:** algorithm parameters that mod authors decoded from the firmware and wrote as numbers in their source
  (COLOR CHROME law, CLARITY, F-Log) are part of the mod code.
- **Copyright:**
  - Fujifilm: the repository carries no firmware byte; everyone downloads the firmware and reads it only on their own
    computer.
  - The compiled mod code in the patch, and the film-table arithmetic in `xt20_tables.py`, are the upstream authors'
    work ([CREDITS.md](CREDITS.md)). It is for your own use; do not redistribute it without the upstream team's consent.

### Test status

- **Tool:** run end to end on Windows: terms, firmware check with a renamed file, Python, build. Byte-identical
  result in about 15 seconds. A test build on Linux ARM64 is byte-identical as well.
- **SD copy script:** refusal of a fixed drive and of a missing drive tested. It has not yet copied to a real card.
- **Card E17 in the emulator:** SD boot, menus, photographs, faces, Fn buttons, AUTO ISO, LUTs, EYE SENSOR DELAY and focal
  length pass. HDR MERGE was tested in E14; its code has not changed. The emulator does not simulate phase detection.
- **On a camera:** a test card with the same face detection ran. Small faces kept their frame more steadily than before, but the
  D-pad of a game controller is still taken for a face. **Not tested yet:** the two phase detection rows, AUTO ISO, real
  eye-sensor timing.

---

## Repo / Repository

```
TaoThe-CreateCard.bat   công cụ chính / the main tool (VI + EN)
TERMS.txt, CREDITS.md   điều khoản, ghi công / terms, credits
firmware.tsv            firmware cần tải: link, kích thước, SHA-256 / required firmware: links, size, SHA-256
builder/                build_card.py, xt20_sources.py, xt20_derive.py, xt20_tables.py, xt20-211-e17.xt20patch,
                        LICENSE.yunet, SOURCE.txt (xuất từ repo bảo trì / exported from the maintainer repository)
scripts/                check_firmware.ps1, copy_to_sd.ps1
card/SHA256SUMS         mã băm thẻ E17 / card E17 hashes
docs/the-E17.md         ghi chú thẻ E17 (tiếng Việt) / card E17 notes (Vietnamese)
```
