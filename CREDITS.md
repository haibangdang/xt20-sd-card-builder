# Ghi công / Credits

Thẻ E10 chủ yếu là công sức của cộng đồng upstream. Repo này chỉ chứa công cụ Windows, builder Python và bản vá
(mã mod đã biên dịch, không byte firmware nào). Mã nguồn nằm ở repo upstream và thuộc về các tác giả của nó.

Card E10 is mostly the work of the upstream community. This repository only holds the Windows tool, the Python builder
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

## Thay đổi riêng của thẻ E10 / Card E10's own changes

37 thay đổi trên nền cap26 `249184dba97` / 37 changes over the cap26 base `249184dba97`:
- **Marian Mularski (MariMul)**: the AUTO ISO fix (upstream `020f5eb380`): the effects' scratch memory moved off memory the
  stock firmware uses while shooting.
- **Globalnet626**: lib/clarity (8-row strips, segment scheduling).
- **haibangdang**: the other 35. They add:
  - EYE SENSOR DELAY with 13 levels;
  - the LUT picker in the stock I.Q. menu;
  - HDR MERGE in RAW CONVERSION;
  - focal length display;
  - X-T20 ports of FHD bitrate, FACE SELECT and menu page marks;
  - ULTRAFINE display, F-LOG with DR200/400, build fixes.

- **haibangdang**: also the Windows tool, the Python builder, the user-side film-table computation
  (`builder/xt20_tables.py`, a standard-library rewrite of the upstream table builder's arithmetic) and the patch
  format.

## Fujifilm

- VI: "Fujifilm", "X-T20", "X-H1", "X100VI" là nhãn hiệu của Fujifilm. Firmware thuộc về Fujifilm, không nằm trong repo
  này; người dùng tự tải từ trang chính thức. Dự án không liên quan và không được Fujifilm chấp thuận.
- EN: "Fujifilm", "X-T20", "X-H1" and "X100VI" are Fujifilm trademarks. The firmware belongs to Fujifilm, is not in
  this repository, and users download it from Fujifilm's official site. This project is not affiliated with or
  endorsed by Fujifilm.
