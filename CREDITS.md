# Ghi công / Credits

Thẻ E22b chủ yếu là công sức của cộng đồng upstream. Repo này chỉ chứa công cụ Windows, builder Python và bản vá
(mã mod đã biên dịch, không byte firmware nào). Mã nguồn nằm ở repo upstream và thuộc về các tác giả của nó.

Card E22b is mostly the work of the upstream community. This repository only holds the Windows tool, the Python builder
and the patch (the compiled mod, with no firmware byte). The sources live in the upstream repository and belong to
their authors.

## Dự án upstream / Upstream project

- **x70view** (`github.com/justjake/x70view`, private) and **FujiMod** (`github.com/justjake/fujimod`), led by
  **Jake Teton-Landis (justjake)**.
- **Marian Mularski (MariMul)**: X-T20 2.11 port. Base branch `MariMul-xt20-gen35`, eye sensor delay, card LUTs.
  Many X-Processor Pro mods.
- **ixralum**: the cap card builds the E line starts from (cap26), MY MENU and LUT work, testing on the X-T20.

## Tác giả các mod trên thẻ / Authors of the card's mods

**Cách lập danh sách / How the list was made:**
- VI: theo lịch sử git, tại commit gốc `249184dba97`, của các mod trên thẻ, thư viện của chúng và công cụ thẻ SD.
- EN: from the git history, at base `249184dba97`, of the card's mods, their libraries and the SD card tools.

Jake Teton-Landis, Taylor Chapman, Marian Mularski, Christopher Rudmin, byxk, frogboy33b, pif0, Shane Cranor,
Azoof Ahmed, yasohanzo, andrewferdi, goncalves da mota, extremelygayguy, Hijae Song, Richard Anggarda, itsties,
Blanc Ryuuzaki, jaredwssb, Yusuf, jacintosalz, Andy Wu, giuseppebisemi, AdamKadmon, Mobotto, fr0styx, immanuel,
improyes, Abdullah, Junsu, Mikyle Couto, Philipp Molitor, Weaksignals.

**Và những người khác / And others:**
- VI: lịch sử upstream có 76 tác giả.
- EN: the upstream history lists 76 authors.

## Thay đổi riêng của thẻ E22b / Card E22b's own changes

53 thay đổi trên nền cap26 `249184dba97` / 53 changes over the cap26 base `249184dba97`:
- **Marian Mularski (MariMul)**: the AUTO ISO fix (upstream `020f5eb380`): the effects' scratch memory moved off memory the
  stock firmware uses while shooting.
- **Globalnet626**: lib/clarity (8-row strips, segment scheduling).
- **haibangdang**: the other 51. They add:
  - PHASE AF RANGE, AF-S PHASE RETRY, AI FACE CHECK and FAR FACE SEARCH;
  - FACE RECOGNITION, the menu pages with columns, BATTERY LOG, and the fix for settings lost between sessions;
  - EYE SENSOR DELAY with 13 levels;
  - the LUT picker in the stock I.Q. menu;
  - HDR MERGE in RAW CONVERSION;
  - focal length display;
  - X-T20 ports of FHD bitrate, FACE SELECT and menu page marks;
  - ULTRAFINE display, F-LOG with DR200/400, build fixes.

- **MariMul**: also found the light limit that keeps an AF-C half press from using phase detection, and measured the contrast
  search on a camera (upstream #4685, #4650). The card uses that finding with its own code. MariMul's review of upstream #4552 led to the
  HDR MERGE and FACE SELECT fixes in E14.
- **opok**: the fix that keeps FACE SELECT and SNAP FOCUS on an Fn button after a power cycle (upstream #4740), since E17.
- **chris-rudmin** and the other authors of upstream's `interval-timer`: INTERVAL PRIORITY MODE and INTERVAL TIMER EXP SMOOTHING; the
  card has an X-T20 version.
- **pif0**: the film name colours (upstream #5023, X-T4). The card draws them with its own code over the stock menu.
- **YuNet-s**, the network behind AI FACE CHECK, by Shiqi Yu and others: BSD 3-Clause, `builder/LICENSE.yunet`. The card runs an
  integer version of it.
- **Libraries inside the compiled mod**, all under the MIT License: microtar (rxi), QR Code generator (Project Nayuki), jsmn (Serge
  Zaitsev) and json_schema_to_c (Alex Badics). Their notices are in [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt).

- **haibangdang**: also the Windows tool, the Python builder, the user-side film-table computation
  (`builder/xt20_tables.py`, a standard-library rewrite of the upstream table builder's arithmetic) and the patch
  format.

## Fujifilm

- VI: "Fujifilm", "X-T20", "X-H1", "X100VI" và tên các giả lập phim (như ETERNA, REALA ACE, NOSTALGIC Neg.) là của Fujifilm. Chúng chỉ
  được nhắc tới để nói rõ máy nào, kiểu màu nào. Các kiểu màu thêm trên thẻ là bản phỏng, không phải giả lập phim của Fujifilm. Firmware
  thuộc về Fujifilm, không nằm trong repo này; người dùng tự tải từ trang chính thức. Dự án không liên quan và không được Fujifilm chấp
  thuận.
- EN: "Fujifilm", "X-T20", "X-H1", "X100VI" and the film simulation names (such as ETERNA, REALA ACE, NOSTALGIC Neg.) belong to Fujifilm.
  They appear only to say which camera or which look is meant. The extra looks on the card are approximations, not Fujifilm's film
  simulations. The firmware belongs to Fujifilm, is not in this repository, and users download it from Fujifilm's official site. This
  project is not affiliated with or endorsed by Fujifilm.

## Chủ sở hữu quyền / Rights holders

- VI: nếu bạn giữ quyền với nội dung nào ở đây và muốn sửa hoặc gỡ nó, hãy mở một issue. Yêu cầu sẽ được xem sớm.
- EN: if you hold rights in anything here and want it changed or removed, please open an issue. It will be looked at promptly.
