"""Đọc ba file cập nhật firmware CHÍNH THỨC do người dùng tự tải từ Fujifilm, ngay trên máy của họ.

Không file nào trong gói này chứa byte firmware: mọi dữ liệu cần lấy từ firmware (ảnh RAM gốc của
X-T20, thông số film, icon, mô tả) được đọc và tính ra tại đây, từ các file người dùng cung cấp.
Chỉ dùng thư viện chuẩn của Python.

Reads the three official update files the user downloaded, on the user's machine. Only standard
library. Each image is checked against its SHA-256 before use.
"""
import hashlib
import struct
from pathlib import Path

INVERT = bytes(255 - i for i in range(256))


class SourceError(Exception):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decompress(stream, size):
    """The update files' LZ: c < 0x80 is c literal bytes; otherwise a two-byte copy with a 12-bit
    distance and a 4-bit length. History before the start reads as zero."""
    out = bytearray()
    i, n = 0, len(stream)
    while i < n:
        c = stream[i]
        if c < 0x80:
            out += stream[i + 1:i + 1 + c]
            i += 1 + c
        else:
            b = stream[i + 1]
            i += 2
            distance, length = ((c & 0x7F) << 4) | (b >> 4), b & 0xF
            if distance == 0 or distance > len(out):
                out += bytes(length)
            elif distance >= length:
                start = len(out) - distance
                out += out[start:start + length]
            else:
                for _ in range(length):
                    out.append(out[-distance])
    if len(out) != size:
        raise SourceError('vùng giải nén có kích thước sai')
    return bytes(out)


def unpack_stream(plain, offset):
    """A packed stream: u32 unpacked size, u32 stored size, data from +0x14."""
    unpacked, stored = struct.unpack_from('<2I', plain, offset)
    return decompress(plain[offset + 0x14:offset + 0x14 + stored], unpacked)


class Firmware:
    """One update file: name, expected size and SHA-256, the RAM regions to rebuild and where its
    configuration store sits (the store is read straight from the bit-inverted file)."""
    name = ''
    filename = ''
    size = 0
    sha256 = ''
    regions = ()          # (address, file offset, stored size, packed)
    store_offset = None

    def __init__(self, path):
        data = Path(path).read_bytes()
        if len(data) != self.size or sha(data) != self.sha256:
            raise SourceError(f'{Path(path).name} không phải file cập nhật chính thức {self.name} '
                              f'({self.filename}, {self.size} byte, SHA-256 {self.sha256}).')
        self.plain = data.translate(INVERT)
        self._ram = None

    @property
    def ram(self):
        if self._ram is None:
            end = max(a + (s if not p else struct.unpack_from('<I', self.plain, o)[0]) for a, o, s, p in self.regions)
            image = bytearray(end)
            for address, offset, size, packed in self.regions:
                data = unpack_stream(self.plain, offset) if packed else self.plain[offset:offset + size]
                image[address:address + len(data)] = data
            self._ram = bytes(image)
        return self._ram

    @property
    def store(self):
        return self.plain[self.store_offset:self.store_offset + 0x20000]

    def u16(self, address, count=1):
        return list(struct.unpack_from(f'<{count}H', self.ram, address))

    def store_u16(self, ids):
        return [self.store[i] | self.store[i + 1] << 8 for i in ids]


def signed13(value):
    value &= 0x1fff
    return value - 0x2000 if value & 0x1000 else value


class XT20(Firmware):
    name, filename, size = 'X-T20 Ver. 2.11', 'FWUP0013.DAT', 53543984
    sha256 = 'b37faf524e6e2c72410e615a48feff05d6d2236f73f5cc6027c25863d7d48fad'
    regions = ((0x0000000, 0x2025c, 0x40000, False), (0x0950000, 0x12025c, 1024, False),
               (0x0040000, 0x6025c, 113408, False), (0x01E0000, 0x127025c, 4381800, False),
               (0x06F0000, 0x183025c, 590640, False), (0x0950400, 0x13025c, 236096, False),
               (0x0A50400, 0x1b025c, 236096, False), (0x0B51000, 0x23025c, 0, True),
               (0x1384000, 0x43025c, 0, True), (0x23B4000, 0x80025c, 8044544, False))
    store_offset = 0x2025c + 0xa0000


class XH1(Firmware):
    name, filename, size = 'X-H1 Ver. 2.15', 'FWUP0015.DAT', 54407600
    sha256 = '98187635e5b3e8356fbd9ad91d2d9b45863f2b451d8ce04f3a418d06e99646d0'
    regions = ((0x0000000, 0x20274, 0x40000, False), (0x0950000, 0x120274, 1024, False),
               (0x0040000, 0x60274, 113408, False), (0x01E0000, 0x1570274, 4406008, False),
               (0x06F0000, 0x1b30274, 590640, False), (0x0950400, 0x130274, 234176, False),
               (0x0A50400, 0x1b0274, 234176, False), (0x0B51000, 0x230274, 0, True),
               (0x156D000, 0x4d0274, 0, True), (0x2658000, 0x900274, 11026432, False))
    store_offset = 0x20274 + 0xa0000


class X100VI(Firmware):
    name, filename, size = 'X100VI Ver. 1.31', 'FPUPDATE.DAT', 109251576
    sha256 = '0d48d2ae26ac7ebab9b0e4cac56324807ec1ea8ae30df06b0b9e79066dc0a14a'
    CFG = (0x6602bc, 0x254910)                       # factory configuration, bit-inverted, not packed
    STREAMS = {'main': (0x9c02bc, 0x11c1000, '77456fe5c9808ce5e638b1a5f6f12d9e8e40c1751e1f9b4640134fde662e09d4'),
               'ui': (0x2b602bc, None, '8b200f477797764f843379338fc8611a7269a663e32a74e540e7fa99289b6edc')}

    def __init__(self, path):
        super().__init__(path)
        self._streams = {}

    @property
    def cfg(self):
        return self.plain[self.CFG[0]:self.CFG[0] + self.CFG[1]]

    def stream(self, name):
        if name not in self._streams:
            offset, _, digest = self.STREAMS[name]
            data = unpack_stream(self.plain, offset)
            if sha(data) != digest:
                raise SourceError(f'luồng {name} của {self.filename} giải nén ra dữ liệu không như mong đợi')
            self._streams[name] = data
        return self._streams[name]

    def read(self, address, size):
        offset, base, _ = self.STREAMS['main']
        data = self.stream('main')
        return data[address - base:address - base + size]

    def cfg_value(self, key, width=1):
        return int.from_bytes(self.cfg[key:key + width], 'little')


def signed_stock(value, mask):
    return (value | mask) - 65536 if value & mask else value


def open_all(xt20_path, xh1_path, x100vi_path):
    return XT20(xt20_path), XH1(xh1_path), X100VI(x100vi_path)
