#!/usr/bin/env python3
"""Dựng thẻ SD NHANH (SD boot v2) E22b cho Fujifilm X-T20 (firmware 2.11) từ firmware gốc DO BẠN TỰ TẢI + bản vá.
Builds the FAST (SD boot v2) card E22b for the Fujifilm X-T20 (firmware 2.11) from official firmware YOU download.

    python -I build_card.py FWUP0013.DAT FWUP0015.DAT FPUPDATE.DAT BAN_VA.xt20patch THU_MUC_XUAT [--dong-y]

Gói này không chứa byte nào của firmware Fujifilm và không chứa dữ liệu lấy từ firmware. Script:
  1. kiểm tra SHA-256 của ba file cập nhật chính thức bạn tự tải từ Fujifilm:
     X-T20 Ver. 2.11, X-H1 Ver. 2.15 và X100VI Ver. 1.31;
  2. dựng lại ảnh RAM gốc của X-T20 và ffsys.bin từ file của bạn, kiểm tra SHA-256;
  3. tính ra, ngay trên máy bạn, mọi dữ liệu bản mod cần từ các file đó (thông số giả lập màu, icon,
     mô tả film, bảng màu 3D của ba film, các đoạn trùng firmware, byte gốc và CRC của chỗ được vá),
     cộng các hiệu chỉnh màu và tham số luật màu của cộng đồng mang trong bản vá;
  4. ghép lại ffboot.bin (loader), FMPATCH.BIN và kiểm tra SHA-256 từng file trước khi ghi.
Sai ở bất kỳ bước nào: dừng, không ghi gì. Cần Python 3.8+, chỉ dùng thư viện chuẩn.

The package holds no Fujifilm firmware bytes and no data taken from the firmware. Everything the mod needs
from the firmware is computed here, from your files; each output is checked by SHA-256 before it is written.
"""
import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

if sys.version_info[:2] < (3, 8):
    print('LOI / ERROR: can Python 3.8 tro len / needs Python 3.8+ (dang chay / running %d.%d). '
          'https://www.python.org/downloads/' % sys.version_info[:2])
    raise SystemExit(1)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xt20_sources as sources    # noqa: E402
import xt20_derive as derive      # noqa: E402
import xt20_tables as tables      # noqa: E402

BASE_SIZE = 0x2B60000
# (RAM address, offset in the DAT, stored size, packed): the update file's own load map.
REGIONS = [
    (0x0000000, 131676, 0x10000, False),      # stage 2 (first 64 KiB of the loader area)
    (0x0950000, 1180252, 1024, False),        # section table
    (0x0040000, 393820, 113408, False),
    (0x01E0000, 19333724, 4381800, False),
    (0x06F0000, 25363036, 590640, False),
    (0x0950400, 1245788, 236096, False),
    (0x0A50400, 1770076, 236096, False),
    (0x0B51000, 2294364, 2097152, True),
    (0x1384000, 4391516, 3997696, True),
    (0x23B4000, 8389212, 8044544, False),
]
MAGIC3 = b'XT20PATCH3\n'
AGREE = ('YES', 'DONG Y', 'ĐỒNG Ý')
FILES = (sources.XT20, sources.XH1, sources.X100VI)
PAGES = {
    'XT20': 'https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-t20/',
    'XH1': 'https://www.fujifilm-x.com/global/support/download/firmware/cameras/x-h1/',
    'X100VI': 'https://www.fujifilm-x.com/global/support/download/firmware/cameras/x100vi/',
}


def files_text():
    return '\n'.join(f'  * {c.name:17s} file {c.filename} ({c.size:,} byte)\n'
                     f'      SHA-256 {c.sha256}\n      {PAGES[c.__name__]}'.replace(',', '.') for c in FILES)


NOTICE = """
======================================================================
 THẺ SD NHANH (SD BOOT V2) E22b CHO FUJIFILM X-T20  (firmware máy: 2.11)
 FAST SD CARD (SD BOOT V2) E22b FOR THE FUJIFILM X-T20 (camera firmware 2.11)
======================================================================
BẠN PHẢI TỰ TẢI BA FILE CẬP NHẬT CHÍNH THỨC TỪ FUJIFILM VÀ ĐẶT CẠNH SCRIPT NÀY.
YOU MUST DOWNLOAD THREE OFFICIAL UPDATE FILES FROM FUJIFILM, NEXT TO THIS SCRIPT:
{files}
  VI: Gói này KHÔNG kèm firmware và KHÔNG chứa dữ liệu lấy từ firmware của
      Fujifilm. File X-H1 và X100VI chỉ được đọc trên máy tính: KHÔNG chép
      chúng vào thẻ SD, KHÔNG dùng chúng để cập nhật máy nào. Bạn tự chịu
      trách nhiệm tuân thủ điều khoản của Fujifilm.
  EN: This package includes NO firmware and NO data taken from Fujifilm's
      firmware. The X-H1 and X100VI files are only read on the computer: do
      NOT copy them to the card or use them to update any camera. You are
      responsible for following Fujifilm's terms.

MIỄN TRỪ TRÁCH NHIỆM / DISCLAIMER
  VI: Bản mod thử nghiệm, miễn phí, KHÔNG có bảo hành. Không phải sản phẩm
      của Fujifilm. Bạn tự chịu mọi rủi ro (treo máy, mất dữ liệu, mất bảo
      hành). Phần lớn mã của thẻ là của các tác giả cộng đồng (CREDITS.md).
  EN: Experimental, free, NO warranty. Not a Fujifilm product. You take all
      risks (hangs, data loss, lost warranty). Most of the card's code is the
      community authors' work (CREDITS.md).

CHỈ KHỞI ĐỘNG TỪ THẺ SD - KHÔNG FLASH / SD CARD BOOT ONLY - NO FLASHING
  * Giữ NHẤN BÁNH XE LỆNH SAU + NÚT XOÁ khi bật máy = bản mod. Bật thường
    hoặc rút thẻ = firmware gốc.
    Hold the REAR COMMAND DIAL (pressed) + DELETE while switching on = the
    mod. A normal power-on or no card = stock firmware.
  * KHÔNG cập nhật firmware, KHÔNG vào service mode khi đang cắm thẻ này.
    Never update the firmware or enter service mode with this card inserted.
  * Không dùng Automatic Boot. / Do not use Automatic Boot.
======================================================================
"""

USAGE = """
CÁCH DÙNG / HOW TO USE:
  1. Thẻ SD FAT32 (thẻ tới 32 GB: format trong máy ảnh). Chép ffboot.bin,
     ffsys.bin, FMPATCH.BIN vào thư mục gốc của thẻ (LUT .cube: FUJIMOD\\LUTS\\).
     FAT32 SD card (up to 32 GB: format it in the camera). Copy ffboot.bin,
     ffsys.bin, FMPATCH.BIN to the card's root (.cube LUTs: FUJIMOD\\LUTS\\).
  2. Giữ NHẤN BÁNH XE LỆNH SAU + XOÁ, gạt ON, giữ 2-3 giây rồi nhả.
     Hold the rear command dial pressed + Delete, switch ON, keep 2-3 s.
  3. Bật máy bình thường (không giữ phím) = firmware gốc.
     A normal power-on (no keys) = stock firmware."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fail(message):
    print('LỖI / ERROR: ' + message)
    print('Không có file nào được ghi. / Nothing was written.')
    raise SystemExit(1)


def stock_image(plain):
    """The X-T20's RAM image as stock loads it (no card words), from the bit-inverted FWUP0013.DAT."""
    image = bytearray(BASE_SIZE)
    for address, offset, size, packed in REGIONS:
        data = sources.unpack_stream(plain, offset) if packed else plain[offset:offset + size]
        image[address:address + len(data)] = data
    return bytes(image)


def reseal(data):
    """FMBPATCH header: file size at 0x10, CRC-32 of everything after the 128-byte header at 0x14."""
    struct.pack_into('<I', data, 0x10, len(data))
    struct.pack_into('<I', data, 0x14, zlib.crc32(bytes(data[128:])) & 0xFFFFFFFF)


def load_patch(path):
    raw = Path(path).read_bytes()
    if not raw.startswith(MAGIC3):
        fail('đây không phải bản vá thẻ nhanh định dạng 3 / not a format-3 fast-card patch (.xt20patch)')
    header_size = struct.unpack_from('<I', raw, len(MAGIC3))[0]
    at = len(MAGIC3) + 4
    header = json.loads(raw[at:at + header_size])
    at += header_size
    parts = {}
    for name in ('fmpatch', 'loader'):
        size = header[name]['packed']
        parts[name] = bytearray(zlib.decompress(raw[at:at + size]))
        at += size
    return header, parts


def copy_runs(buffer, copies, srcs):
    for at, name, offset, length in copies:
        buffer[at:at + length] = derive.source_bytes(srcs, name)[offset:offset + length]


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
    agreed = any(a in ('--dong-y', '--agree') for a in argv)
    argv = [a for a in argv if a not in ('--dong-y', '--agree')]
    if len(argv) != 6:
        print(__doc__)
        return 2
    paths = [Path(p) for p in argv[1:4]]
    patch_path, output = Path(argv[4]), Path(argv[5])
    print(NOTICE.format(files=files_text()))
    if not agreed:
        try:
            answer = input('Gõ yes rồi Enter nếu bạn đã đọc và chấp nhận / Type yes and Enter to accept: ')
        except EOFError:
            answer = ''
        if answer.strip().upper() not in AGREE:
            fail('bạn chưa đồng ý / you did not accept.')
    for path, kind in zip(paths, FILES):
        if not path.is_file():
            fail(f'không thấy / not found: {path}\n     Tải / download {kind.filename} ({kind.name}): '
                 f'{PAGES[kind.__name__]}')
    print('[1/6] Kiểm tra ba file firmware / Checking the three firmware files ...')
    try:
        srcs = tuple(kind(path) for kind, path in zip(FILES, paths))
    except sources.SourceError as e:
        fail(str(e) + '\n     Hãy tải lại đúng file / download the exact file again.')
    print(f'[2/6] Đọc bản vá / Reading the patch {patch_path.name} ...')
    header, parts = load_patch(patch_path)
    if header['sources']['xt20']['sha256'] != sources.XT20.sha256:
        fail('bản vá này dành cho firmware khác / this patch is for other firmware')
    print('[3/6] Dựng ảnh gốc X-T20 và ffsys.bin từ firmware của bạn / Rebuilding the stock image and ffsys.bin ...')
    plain = srcs[0].plain
    image = stock_image(plain)
    f = header['ffsys']
    ffsys = plain[f['offset']:f['offset'] + f['size']]
    if sha(image) != header['stock_sha256'] or sha(ffsys) != f['sha256']:
        fail('ảnh gốc hoặc ffsys.bin không có SHA-256 mong đợi / unexpected stock image or ffsys.bin')
    print('[4/6] Ghép ffboot.bin (loader) / Assembling ffboot.bin (loader) ...')
    loader = parts['loader']
    copy_runs(loader, header['loader']['copies'], srcs)
    if len(loader) != header['loader']['size'] or sha(loader) != header['loader']['sha256']:
        fail('ffboot.bin không có SHA-256 mong đợi / ffboot.bin has an unexpected SHA-256')
    print('[5/6] Tính dữ liệu từ firmware và ghép FMPATCH.BIN / Deriving the firmware data, assembling FMPATCH.BIN ...')
    fm = header['fmpatch']
    try:
        patch = bytearray(derive.fill(bytes(parts['fmpatch']), fm, srcs))
    except sources.SourceError as e:
        fail(str(e))
    try:
        recipes = {r['slug']: r for r in derive.apply_deltas(derive.recipes(*srcs, fm['derive']), fm['derive']['deltas'])}
        tables.fill(patch, fm['tables'], *srcs, recipes, derive.x100vi_film)
    except sources.SourceError as e:
        fail(str(e))
    for offset, kind, address, length in fm['olds']:
        stock = image[address:address + length]
        if kind == 'old':
            patch[offset:offset + length] = stock
        else:
            struct.pack_into('<I', patch, offset, zlib.crc32(stock) & 0xFFFFFFFF)
    reseal(patch)
    if len(patch) != fm['size'] or sha(patch) != fm['sha256']:
        fail('FMPATCH.BIN không có SHA-256 mong đợi (sai firmware hoặc bản vá hỏng) / '
             'FMPATCH.BIN has an unexpected SHA-256 (wrong firmware or a damaged patch)')
    print('[6/6] Ghi file / Writing the files ...')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'ffboot.bin').write_bytes(bytes(loader))
    (output / 'ffsys.bin').write_bytes(ffsys)
    (output / 'FMPATCH.BIN').write_bytes(bytes(patch))
    (output / 'FUJIMOD' / 'LUTS').mkdir(parents=True, exist_ok=True)
    print(f'\nTHÀNH CÔNG / DONE: {header["name"]}')
    for name, data in (('ffboot.bin', loader), ('ffsys.bin', ffsys), ('FMPATCH.BIN', patch)):
        print(f'  {name:12s} {len(data):>9} byte  SHA-256 {sha(data)}')
    print(f'Đã ghi vào / written to: {output.resolve()}')
    print(USAGE)
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
