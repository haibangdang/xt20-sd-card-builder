# X-T20 SD card builder: thẻ nhanh E22b / fast card E22b

[Tiếng Việt](#tiếng-việt) · [English](#english) · [Ghi công / Credits](CREDITS.md) · [Điều khoản / Terms](TERMS.txt) ·
[Giấy phép / License](LICENSE)

> **Không phải sản phẩm của Fujifilm.** Fujifilm không làm, không hỗ trợ và không chấp thuận công cụ này. Ngày 14/12/2026 hãng khuyên
> không dùng phần mềm sửa đổi: máy có thể hỏng vĩnh viễn, ảnh có thể mất, bảo hành có thể hết hiệu lực. Hãy đọc
> [thông báo của Fujifilm](https://www.fujifilm-x.com/global/news/important-notice-regarding-software-modification-tools/) trước khi dùng.
>
> **Not a Fujifilm product.** Fujifilm does not make, support or endorse this tool. On December 14, 2026 it advised customers not to use
> modified software: the camera may be permanently damaged, pictures may be lost and the warranty may be voided. Read
> [Fujifilm's notice](https://www.fujifilm-x.com/global/news/important-notice-regarding-software-modification-tools/) first.

> **Dự án cá nhân, miễn phí, phi thương mại**, làm để tìm hiểu và dùng cho máy của chính mình. Không bán, không nhận tiền, không nhận
> quảng cáo.
>
> **A free, non-commercial personal project**, made for learning and for use on one's own camera. Nothing is sold, and no payments or ads
> are accepted.

> **NGHIÊM CẤM BÁN.** Không được bán công cụ, gói mod, file đã dựng hay thẻ SD có các file đó; không thu tiền dựng hộ, cài hộ hoặc cho
> tải; không bán máy ảnh kèm thẻ này. Nếu bạn đã trả tiền để có thẻ này, người bán không được phép làm vậy: thẻ miễn phí tại repo này.
> Xem [`LICENSE`](LICENSE).
>
> **NOT FOR SALE.** Do not sell the tool, the mod package, the built files or an SD card with them, charge for building, installing or
> downloading them, or sell a camera together with this card. If you paid for this card, the seller had no permission: it is free in this
> repository. See [`LICENSE`](LICENSE).

> **Cảnh báo: không tự phân phối lại các file sau chỉnh sửa.** `ffboot.bin`, `ffsys.bin`, `FMPATCH.BIN` do công cụ tạo ra, và mọi bản
> sửa từ chúng, chỉ dùng cho máy của bạn. Đừng gửi, đăng lên mạng hay bán, dù miễn phí hay có phí: chúng có dữ liệu từ firmware của
> Fujifilm. Muốn chia sẻ thì gửi link repo này.
>
> **Warning: do not redistribute the modified files.** `ffboot.bin`, `ffsys.bin` and `FMPATCH.BIN` built by this tool, and any changed
> version of them, are for your own camera only. Do not send, upload or sell them, free or paid: they contain data from Fujifilm's
> firmware. Share the link to this repository instead.

---

## Tiếng Việt

### Đây là gì

Công cụ Windows tạo thẻ SD **nhanh (SD boot v2)** E22b cho **Fujifilm X-T20 chạy firmware 2.11**, gồm ba file
`ffboot.bin`, `ffsys.bin` và `FMPATCH.BIN`, bằng Python trên máy bạn. Mất khoảng 15–20 giây.

**Repo không chứa:**
- file firmware nào của Fujifilm, hay đoạn nào từ 16 byte trở lên trùng với ba firmware cần dùng, trừ chữ thông thường và
  dãy lặp (đã quét mọi file);
- ảnh chụp giao diện của máy;
- mã nguồn upstream hay patch trên mã nguồn đó.

**Cách tạo thẻ:**
- Bạn tự tải 3 file firmware từ trang chính thức của Fujifilm, theo điều khoản của họ.
- `builder\build_card.py` (Python, chỉ dùng thư viện chuẩn) đọc 3 file đó để tính lại mọi dữ liệu cần lấy từ firmware,
  kể cả bảng màu 3D 235 KB của ETERNA BLEACH BYPASS, NOSTALGIC Neg. và REALA ACE (`builder\xt20_tables.py`).
- Nó ghép với bản vá `builder\xt20-211-e22b.xt20patch`, rồi kiểm SHA-256 từng file trước khi ghi.
- `builder\` được xuất từ repo bảo trì riêng tư `haibangdang/xt20-card-builder-maintainer` bằng
  `release.py export e22b`. Lệnh này chỉ chép khi không đoạn 16 byte nào của các file trùng 3 file firmware. Commit
  nguồn và SHA-256 từng file nằm trong [`builder/SOURCE.txt`](builder/SOURCE.txt).

**Mới trong E22b (28/12/2026), so với E17:**
- **MOVIE MODE** là một trang ba cột: độ phân giải, fps, bitrate (tới 260 Mbps cho 4K).
- **AI FACE CHECK** và **FAR FACE SEARCH** nằm chung một trang hai cột.
- **FACE RECOGNITION** (thử nghiệm): nhận tới 8 người đã đăng ký và ưu tiên lấy nét theo thứ tự. Đăng ký bằng máy hoặc từ ảnh trên
  thẻ. Nó dùng phần nhận mặt có sẵn trong firmware của máy, nên **độ chính xác không cao**: đo trên PC, mỗi lần nhìn nhận đúng
  khoảng 55–58 % khi mặt đủ lớn.
- Cài đặt của mod không còn mất khi đổi qua lại với firmware gốc.
- INTERVAL PRIORITY MODE, INTERVAL TIMER EXP SMOOTHING, tên film có màu, BATTERY LOG.
- Cách dùng và các giới hạn: [`docs/the-E22b.md`](docs/the-E22b.md).

**E22b chưa chạy trên máy thật**, mới thử trên giả lập. Muốn dựng thẻ E17 cũ: dùng repo này ở commit `1696691`.

**Thẻ E22b:** 56 mod trên nền cap26, menu gốc của máy (không giao diện Focal):

| Tính năng | Ở đâu trên máy |
|---|---|
| PHASE AF RANGE: lấy nét pha tới F11 ở AF-S, và trong cảnh tối hơn ở AF-C | AF/MF SETTING |
| AF-S PHASE RETRY: đo pha tối đa 6 lần trước khi dò tương phản | AF/MF SETTING |
| AI FACE CHECK: bỏ khung mặt sai, bám theo mặt máy làm mất; FAR FACE SEARCH: tìm mặt nhỏ quanh điểm lấy nét | AF/MF SETTING > AI FACE CHECK |
| FACE RECOGNITION: nhận tới 8 người, ưu tiên lấy nét theo thứ tự (thử nghiệm) | AF/MF SETTING |
| MOVIE MODE ba cột: độ phân giải, fps, bitrate 36–260 Mbps | MOVIE SETTING |
| INTERVAL PRIORITY MODE, INTERVAL TIMER EXP SMOOTHING | Dưới INTERVAL TIMER SHOOTING |
| EYE SENSOR DELAY 13 mức: OFF, 0,1–1,0 s, 1,5 s, 2,0 s | SET UP > SCREEN SET-UP |
| LUT từ thẻ (`FUJIMOD\LUTS\*.cube`) | I.Q. > LUT |
| HDR MERGE: ghép bộ AE BKT 3 khung | Khi RAW CONVERSION |
| Hiện tiêu cự theo vòng zoom | Live view / EVF / PLAY |
| 7 kiểu màu phim thêm (bản phỏng, không phải giả lập phim chính hãng), CLARITY, COLOR CHROME, GRAIN, HALATION, recipe… | I.Q., SET UP |

### Cần có

- **Windows 10/11.**
- **Python 3.8+.** Nếu máy chưa có, file `.bat` đề nghị cài bằng winget.
- **Ba file firmware** tải từ Fujifilm (mã SHA-256 nằm trong [`firmware.tsv`](firmware.tsv)):

| Máy | Phiên bản | File | Byte | Trang chính thức |
|---|---|---|---:|---|
| X-T20 | 2.11 | `FWUP0013.DAT` | 53.543.984 | [x-t20](https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-t20/) |
| X-H1 | 2.15 | `FWUP0015.DAT` | 54.407.600 | [x-h1](https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-h1/) |
| X100VI | 1.31 | `FPUPDATE.DAT` | 109.251.576 | [x100vi](https://www.fujifilm-x.com/global/support/download/firmware/cameras/x100vi/) |

Hãy đọc điều khoản của Fujifilm trên trang tải. Nếu điều khoản đó hoặc luật nơi bạn sống không cho phép, đừng dùng công cụ này.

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
7. **Giữ ba file vừa dựng cho riêng bạn**, xem [Giấy phép và chia sẻ](#giấy-phép-và-chia-sẻ).

**Kết quả đúng:**

| File | Byte | SHA-256 |
|---|---:|---|
| `ffboot.bin` | 71.680 | `e86c4a51ba658189f634abcfb0554d97c147c918289a3d25a2976a1881eab81d` |
| `ffsys.bin` | 2.048 | `d72448807cd394f157e31f38f1fb8eac4f628b7ddb674fa1fc1c447c68103d8e` |
| `FMPATCH.BIN` | 1.870.826 | `d71980efbb6c8e94256d50786cf6c2e7151b984e028974dbf8da08af139cd03d` |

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
  - mạng dò mặt YuNet-s (BSD 3-Clause, [`builder/LICENSE.yunet`](builder/LICENSE.yunet));
  - bảng so sánh khuôn mặt 10 KB của FACE RECOGNITION: số thống kê tính từ ảnh công khai (LFW), không chứa ảnh nào;
  - bốn thư viện MIT: microtar, QR Code generator, jsmn, json_schema_to_c ([`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt)).
- **Máy bạn tự tính lại:**
  - `ffsys.bin`;
  - thông số 6 giả lập phim, 15 icon và 5 mô tả;
  - bảng màu 3D của ba film (235 KB), làm tròn đúng nên máy nào cũng ra cùng từng byte;
  - 2.746 đoạn trùng firmware;
  - 357 byte gốc và CRC mà `FMPATCH.BIN` dùng để kiểm.
- **Kiểm khi đóng gói:**
  - không đoạn 16 byte nào của bản vá trùng firmware;
  - dựng lại ra đúng từng byte thẻ E22b.
- **Giới hạn:** một số tham số thuật toán mà người làm mod giải mã từ firmware rồi viết thành số trong mã nguồn (luật
  COLOR CHROME, CLARITY, F-Log) nằm trong mã mod.

### Giấy phép và chia sẻ

Toàn văn: [`LICENSE`](LICENSE). Repo này cho xem mã và dùng miễn phí, nhưng không phải mã nguồn mở: **cấm bán mọi phần**.

| Phần | Bạn được làm gì |
|---|---|
| **Công cụ:** `TaoThe-CreateCard.bat`, `scripts\`, `build_card.py`, `xt20_sources.py` | Dùng, sửa, chia sẻ miễn phí, không thương mại, giữ nguyên điều khoản. **Không bán** |
| **Gói mod:** bản vá `.xt20patch`, `xt20_derive.py`, `xt20_tables.py` | Miễn phí cho cá nhân. Không phân phối lại. **Không bán** |
| **File dựng ra:** `ffboot.bin`, `ffsys.bin`, `FMPATCH.BIN` | Chỉ dùng cho máy của bạn. **Không chia sẻ, không bán** |

- **Vì sao không chia sẻ file dựng ra:** repo không mang byte firmware nào, nhưng ba file này thì có, vì công cụ lấy dữ liệu từ firmware
  bạn tải. Đừng gửi, đăng lên mạng hay bán chúng, kể cả trong thẻ SD hoặc file nén.
- **Muốn giới thiệu cho người khác:** gửi link repo này để họ tự tải firmware và tự dựng.
- **Phần của upstream:** mã mod đã biên dịch và phép tính bảng phim chủ yếu là công sức của các tác giả upstream
  ([CREDITS.md](CREDITS.md)). Họ giữ mọi quyền của mình; giấy phép ở đây chỉ nói về phần của haibangdang.

### Tình trạng kiểm thử

- **Công cụ:** chạy trọn trên Windows: điều khoản, kiểm firmware có file bị đổi tên, Python, tạo thẻ. Kết quả đúng
  từng byte, khoảng 15 giây. Dựng thử trên Linux ARM64 cũng ra đúng từng byte.
- **Script chép thẻ:** đã thử việc từ chối ổ cứng và ổ không tồn tại. Chưa chép lên thẻ thật.
- **Thẻ E22b trên giả lập, đúng `FMPATCH.BIN` này:** khởi động từ thẻ SD, các trang menu, dò và chọn mặt, đăng ký bằng máy và từ ảnh,
  nhận lại người đã đăng ký: đạt. Người chỉ đăng ký 1–2 ảnh có lúc không được nhận ra.
- **Bản dựng ngay trước đó** (chỉ khác thứ tự hai dòng menu): LUT, HDR MERGE, AUTO ISO, chế độ phim: đạt. Giả lập không mô phỏng được
  việc đo pha.
- **Trên máy thật: E22b chưa chạy.** Một thẻ thử có cùng phần dò khuôn mặt đã chạy: mặt nhỏ hiện khung ổn định hơn bản trước, nhưng cụm
  nút D-pad của một tay cầm chơi game vẫn bị nhận nhầm là mặt.

---

## English

### What this is

A Windows tool that builds the **fast (SD boot v2)** card E22b for the **Fujifilm X-T20 on firmware 2.11**: `ffboot.bin`,
`ffsys.bin` and `FMPATCH.BIN`, with Python on your computer. It takes about 15–20 seconds.

**The repository holds no:**
- Fujifilm firmware file, nor any passage of 16 bytes or more found in the three firmware files, apart from plain text and repeating
  patterns (every file was scanned);
- screenshots of the camera's interface;
- upstream sources or patches over them.

**How the card is built:**
- You download three official firmware files from Fujifilm's site, under its terms.
- `builder\build_card.py` (Python, standard library only) computes everything taken from the firmware from those
  files.
- It combines that with the patch `builder\xt20-211-e22b.xt20patch`, then checks each file's SHA-256 before writing it.
- `builder\` is exported from the private maintainer repository `haibangdang/xt20-card-builder-maintainer` with
  `release.py export e22b`, which copies only when no 16-byte window of the files occurs in the three firmware files. The
  source commit and each file's SHA-256 are in [`builder/SOURCE.txt`](builder/SOURCE.txt).

**New in E22b (2026-12-28), since E17:**
- **MOVIE MODE** is one page with three columns: size, frame rate and bit rate (up to 260 Mbps in 4K).
- **AI FACE CHECK** and **FAR FACE SEARCH** share one page with two columns.
- **FACE RECOGNITION** (experimental): recognises up to eight registered people and focuses on them in your order. Register
  with the camera or from photographs on the card. It uses recognition code that is already in the camera's own firmware (this
  repository does not carry it), so its **accuracy is not high**: about 55–58 % right per look at a large enough face, measured
  on a PC.
- The mod's settings are no longer lost when you switch between the card and the stock firmware.
- INTERVAL PRIORITY MODE, INTERVAL TIMER EXP SMOOTHING, coloured film names and BATTERY LOG.
- How to use it and its limits (Vietnamese): [`docs/the-E22b.md`](docs/the-E22b.md).

**E22b has not run on a camera yet**, only in the emulator. To build the older card E17, use this repository at commit
`1696691`.

The focus and face rows are in AF/MF SETTING, OFF by default:
- **PHASE AF RANGE:** phase detection up to F11 in AF-S (stock F8), and in darker scenes in AF-C. WIDE+ZONE also makes an AF-C
  zone follow the largest group of points that agree.
- **AF-S PHASE RETRY:** up to six phase readings (stock three) before the contrast search.
- **AI FACE CHECK:** a small neural network removes false faces (FILTER), and follows or finds faces the camera loses
  (FILTER+FIND). FAR FACE SEARCH, on the same page, looks for smaller faces around the focus point.
- **FACE RECOGNITION:** needs the camera's face detection and AI FACE CHECK.

**Card E22b:** 56 mods on the cap26 base, using the camera's stock menus (no Focal UI). See the table above:
- the focus and face rows, and the pages with columns;
- EYE SENSOR DELAY with 13 levels;
- card LUTs in I.Q. > LUT;
- HDR MERGE in RAW CONVERSION;
- focal length display;
- 7 extra film looks (approximations, not Fujifilm's own film simulations), CLARITY, COLOR CHROME, GRAIN, HALATION, recipes and more.

### Requirements

- **Windows 10/11.**
- **Python 3.8+.** The `.bat` offers a winget install if Python is missing.
- **The three Fujifilm files** in the table above (SHA-256 in [`firmware.tsv`](firmware.tsv)). X-H1 and X100VI are only
  read on the computer for film-simulation data, 3D colour tables, icons and descriptions. Never copy them to the card
  or update a camera with them.
- **Fujifilm's terms:** read them on its download pages. If they, or the law where you live, do not allow this use, do not use
  this tool.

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
7. **Keep the three built files to yourself**, see [License and sharing](#license-and-sharing).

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
  - the YuNet-s face detection network (BSD 3-Clause, [`builder/LICENSE.yunet`](builder/LICENSE.yunet));
  - a 10 KB table for FACE RECOGNITION's comparison: statistics computed from public photographs (LFW), with no picture in it;
  - four MIT libraries: microtar, QR Code generator, jsmn and json_schema_to_c ([`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt)).
- **Your computer computes:**
  - `ffsys.bin`;
  - 6 film simulations' parameters, 15 icons and 5 descriptions;
  - three films' 3D colour tables (235 KB), correctly rounded so every computer gets the same bytes;
  - 2,746 spans shared with the firmware;
  - the 357 stock values and CRCs `FMPATCH.BIN` checks.
- **Checked when the package was made:**
  - no 16-byte window of the patch occurs in any firmware image;
  - the rebuild is byte-identical to card E22b.
- **Limit:** algorithm parameters that mod authors decoded from the firmware and wrote as numbers in their source
  (COLOR CHROME law, CLARITY, F-Log) are part of the mod code.

### License and sharing

Full text: [`LICENSE`](LICENSE). You may look at the source and use it for free, but it is not open source: **no part of it may be
sold**.

| Part | What you may do |
|---|---|
| **The tool:** `TaoThe-CreateCard.bat`, `scripts\`, `build_card.py`, `xt20_sources.py` | Use, change and share for free, non-commercially, under the same terms. **No sale** |
| **The mod package:** the `.xt20patch` file, `xt20_derive.py`, `xt20_tables.py` | Free for personal use. No redistribution. **No sale** |
| **The built files:** `ffboot.bin`, `ffsys.bin`, `FMPATCH.BIN` | For your own camera only. **Do not share or sell them** |

- **Why the built files must not be shared:** the repository carries no firmware byte, but these three files do, because the tool takes
  data from the firmware you downloaded. Do not send, upload or sell them, including on an SD card or in an archive.
- **To recommend the card to others:** send them the link to this repository, so they download the firmware and build their own.
- **The upstream part:** the compiled mod and the film-table arithmetic are mostly the upstream authors' work
  ([CREDITS.md](CREDITS.md)). They keep all their rights; the license here covers only haibangdang's part.

### Test status

- **Tool:** run end to end on Windows: terms, firmware check with a renamed file, Python, build. Byte-identical
  result in about 15 seconds. A test build on Linux ARM64 is byte-identical as well.
- **SD copy script:** refusal of a fixed drive and of a missing drive tested. It has not yet copied to a real card.
- **Card E22b in the emulator, this exact `FMPATCH.BIN`:** SD boot, the menu pages, finding and selecting faces, registering with
  the camera and from photographs, and recognising registered people pass. People with only one or two registered pictures are
  sometimes not recognised.
- **The build just before it** (only the order of two menu rows differs): LUTs, HDR MERGE, AUTO ISO and movie mode pass. The
  emulator does not simulate phase detection.
- **On a camera: E22b has not run yet.** A test card with the same face detection did: small faces kept their frame more
  steadily than before, but the D-pad of a game controller is still taken for a face.

---

## Repo / Repository

```
TaoThe-CreateCard.bat   công cụ chính / the main tool (VI + EN)
TERMS.txt, CREDITS.md   điều khoản, ghi công / terms, credits
LICENSE                 giấy phép / license
THIRD-PARTY-NOTICES.txt giấy phép của thư viện trong thẻ / licenses of the libraries in the card
firmware.tsv            firmware cần tải: link, kích thước, SHA-256 / required firmware: links, size, SHA-256
builder/                build_card.py, xt20_sources.py, xt20_derive.py, xt20_tables.py, xt20-211-e22b.xt20patch,
                        LICENSE.yunet, SOURCE.txt (xuất từ repo bảo trì / exported from the maintainer repository)
scripts/                check_firmware.ps1, copy_to_sd.ps1
card/SHA256SUMS         mã băm thẻ E22b / card E22b hashes
docs/the-E22b.md        ghi chú thẻ E22b (tiếng Việt) / card E22b notes (Vietnamese)
```
