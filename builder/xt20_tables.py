"""Bảng phim X-T20 (ETERNA BLEACH BYPASS, NOSTALGIC Neg., REALA ACE), tính trên máy người dùng từ firmware của họ.
X-T20 film tables (ETERNA BLEACH BYPASS, NOSTALGIC Neg., REALA ACE), computed on the user's machine from their files.

Mỗi bảng là phần thay đổi còn thiếu để giai đoạn màu của X-T20 ra giống chuỗi màu của X100VI 1.31, tại 17^3 nút
trên khối RGB: đường cong, ma trận và dải sáng của film X100VI, bank màu mở rộng, bảng 17^3 của X100VI, luật chọn màu
dựng sẵn của REALA ACE, rồi phép đổi sang sRGB của X100VI. Các bước là phép tính của trình dựng bảng phim upstream
(research/film-simulation/analysis: stage_xt20_film_tables.py, stage_xt20_compact_tables.py và các module chúng
dùng), viết lại bằng thư viện chuẩn.

Every table is the change still needed for the X-T20's film stage to come out like the X100VI 1.31 colour chain, at
17^3 nodes over the RGB cube. The arithmetic is the upstream film-table staging code's, rewritten for the standard
library. So that every machine computes the same bytes, only IEEE basic operations are used directly; integer
powers, sin, atan2 and hypot are computed exactly or with 50 significant digits and rounded once (correct rounding).
The patch carries the few output words whose value differs from the approved tables (rounding-tie decisions).
"""
from bisect import bisect_right
from decimal import Decimal, localcontext
from fractions import Fraction
import struct

from xt20_sources import SourceError, signed_stock, unpack_stream, sha

# ---------------------------------------------------------------- deterministic math

_PI50 = Decimal('3.14159265358979323846264338327950288419716939937510582097494459')
PI = 3.141592653589793                      # numpy's np.pi (the double nearest pi)


def pow3(x):
    """x ** 3 correctly rounded (exact cube, one rounding)."""
    return float(Fraction(x) ** 3)


def _atan_small(t):
    """atan(t) for a Decimal |t| <= 1, by halving the argument and a Taylor series."""
    halvings = 0
    one = Decimal(1)
    while abs(t) > Decimal('0.05'):
        t = t / (one + (one + t * t).sqrt())
        halvings += 1
    term, total, k, t2 = t, t, 1, t * t
    while True:
        term = -term * t2
        add = term / (2 * k + 1)
        if add == 0 or abs(add) < Decimal('1e-60'):
            break
        total += add
        k += 1
    return total * (2 ** halvings)


def atan2(y, x):
    """IEEE atan2 (signs of zero included), correctly rounded."""
    import math
    negative_y = math.copysign(1.0, y) < 0
    if y == 0:
        if x > 0 or (x == 0 and math.copysign(1.0, x) > 0):
            return -0.0 if negative_y else 0.0
        return -PI if negative_y else PI
    if x == 0:
        return -PI / 2 if y < 0 else PI / 2
    with localcontext() as c:
        c.prec = 60
        dy, dx = Decimal(y), Decimal(x)
        if abs(dy) <= abs(dx):
            a = _atan_small(dy / dx)
            if dx < 0:
                a = a + _PI50 if dy > 0 else a - _PI50
        else:
            a = _atan_small(dx / dy)
            a = (_PI50 / 2 - a) if dy > 0 else (-_PI50 / 2 - a)
        return float(a)


def sin(x):
    """sin(x) correctly rounded, for |x| < 8."""
    with localcontext() as c:
        c.prec = 60
        d = Decimal(x)
        term, total, k, d2 = d, d, 1, d * d
        while True:
            term = -term * d2 / ((2 * k) * (2 * k + 1))
            if term == 0 or abs(term) < Decimal('1e-62'):
                break
            total += term
            k += 1
        return float(total)


def hypot(x, y):
    """hypot(x, y) correctly rounded."""
    with localcontext() as c:
        c.prec = 60
        return float((Decimal(x) ** 2 + Decimal(y) ** 2).sqrt())


def degrees(x):
    return x * (180.0 / PI)                 # numpy's npy_degrees


def clip(x, lo, hi):
    return lo if x < lo else hi if x > hi else x


def rint(x):
    return round(x)                         # round half to even, as np.rint


def interp(x, xp, fp):
    """numpy.interp at one point (xp non-decreasing; default left/right values)."""
    n = len(xp)
    if x < xp[0]:
        return fp[0]
    if x > xp[-1]:
        return fp[-1]
    j = bisect_right(xp, x) - 1
    if j >= n - 1:
        return fp[n - 1]
    if xp[j] == x:
        return fp[j]
    slope = (fp[j + 1] - fp[j]) / (xp[j + 1] - xp[j])
    return slope * (x - xp[j]) + fp[j]


def accumulate_max(values):
    out, best = [], None
    for v in values:
        best = v if best is None or v > best else best
        out.append(best)
    return out


def inverse3(m):
    """3x3 inverse (rows), Gauss-Jordan with partial pivoting."""
    a = [list(row) + [1.0 if i == j else 0.0 for j in range(3)] for i, row in enumerate(m)]
    for col in range(3):
        pivot = max(range(col, 3), key=lambda r: abs(a[r][col]))
        a[col], a[pivot] = a[pivot], a[col]
        p = a[col][col]
        a[col] = [v / p for v in a[col]]
        for r in range(3):
            if r != col and a[r][col] != 0:
                f = a[r][col]
                a[r] = [v - f * w for v, w in zip(a[r], a[col])]
    return [row[3:] for row in a]


def inverse2(m):
    (a, b), (c, d) = m
    det = a * d - b * c
    return [[d / det, -b / det], [-c / det, a / det]]


def dot3(row, v):
    return row[0] * v[0] + row[1] * v[1] + row[2] * v[2]


LINSPACE = [i * (1.0 / 16384) for i in range(16385)]      # np.linspace(0, 1, 16385)
LINSPACE[-1] = 1.0

# ---------------------------------------------------------------- curves

SEGMENTS = (2, 2, 3, 4, 5, 5, 5, 6, 6)       # the X-T20 recipe curves' segments


def cc_curve(exponents, points):
    """color_calibration.evaluate (vectorized form) as a function of x."""
    widths = [2.0 ** e for e in exponents]
    total = sum(widths)
    cum, acc = [0.0], 0.0
    for w in widths:
        acc += w
        cum.append(acc)
    edges = [c / total for c in cum]
    pts = [float(p) for p in points]
    last = len(widths) - 1

    def f(x):
        x = clip(float(x), 0.0, 1.0)
        seg = clip(bisect_right(edges, x) - 1, 0, last)
        t = (x - edges[seg]) / (edges[seg + 1] - edges[seg])
        p0, p1, p2, p3 = pts[3 * seg:3 * seg + 4]
        u = 1 - t
        return pow3(u) * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + pow3(t) * p3
    return f


def g_evaluate(exponents, points, x):
    """lib/films generate.evaluate."""
    widths = [2 ** e for e in exponents]
    total, ends, start = sum(widths), [], 0
    for w in widths:
        start += w
        ends.append(start)
    x *= total
    i = min(bisect_right(ends, x), len(widths) - 1)
    start = 0 if i == 0 else ends[i - 1]
    t = (x - start) / widths[i]
    u = 1 - t
    p = points[3 * i:3 * i + 4]
    return pow3(u) * p[0] + 3 * u * u * t * p[1] + 3 * u * t * t * p[2] + pow3(t) * p[3]


# ---------------------------------------------------------------- the film stage (color_calibration)

def profile(matrix, chroma, bounds, corrections, gains, curves):
    return dict(matrix=[[float(matrix[3 * r + c]) / 1024 for c in range(3)] for r in range(3)],
                chroma=[float(v) / 1024 for v in chroma], bounds=list(bounds),
                corrections=[float(v) for v in corrections], gains=[float(v) for v in gains], curves=curves)


def at_color(p, level):
    return dict(p, chroma=[c * level / 128 for c in p['chroma']])


def band_factor(p, y):
    band = bisect_right(p['bounds'], clip(rint(y), 0, 255))
    return (p['gains'][band] + p['corrections'][band] * y / 256) / 256


def render_ycc(p, x):
    pre = [dot3(p['matrix'][k], x) for k in range(3)]
    m = [clip(v, 0.0, 1.0) for v in pre]
    r, g, b = (p['curves'][k](m[k]) / 16383 * 255 for k in range(3))
    y = (306 * r + 601 * g + 117 * b) / 1024
    dr, db = r - y, b - y
    c0, c1, c2, c3 = p['chroma']
    cr = (c0 * dr + c1 * db) * 730 / 1024
    cb = (c3 * db + c2 * dr) * 578 / 1024
    cr, cb = clip(cr, -128, 127.75), clip(cb, -128, 127.75)
    f = band_factor(p, y)
    cr, cb = cr * f, cb * f
    cr, cb = cr + 0.0, cb + 0.0
    return [y, 128 + clip(cb, -128, 127), 128 + clip(cr, -128, 127)]


def curve_table(curve):
    """A stage curve at np.linspace(0, 1, 16385), on the 8-bit scale, made monotone (color_calibration.inverse)."""
    return accumulate_max([curve(v) / 16383 * 255 for v in LINSPACE])


def invert(p, tables, inverse_matrix, t):
    """color_calibration.invert for one target (no tint, no hue stage)."""
    y = dot3((0.299, 0.587, 0.114), t)
    cr, cb = 0.713 * (t[0] - y) - 0.0, 0.564 * (t[2] - y) - 0.0
    f = band_factor(p, y)
    if not f > 0:
        f = 1
    cr, cb = cr / f / (730 / 1024), cb / f / (578 / 1024)
    c0, c1, c2, c3 = p['chroma']
    det = c0 * c3 - c1 * c2
    if abs(det) < 1e-6:
        dr = db = 0.0
    else:
        dr, db = (c3 * cr - c1 * cb) / det, (c0 * cb - c2 * cr) / det
    rgb = [y + dr, y - (306 * dr + 117 * db) / 601, y + db]
    m = [interp(rgb[k], tables[k], LINSPACE) for k in range(3)]
    return [dot3(inverse_matrix[k], m) for k in range(3)]


# ---------------------------------------------------------------- X100VI pieces (film_table_priors, extra_color)

TABLES_ADDR, TABLE_BYTES = 0x1c893c0, 0xb640
TABLE_NODES = [i * 256.0 for i in range(16)] + [4095.0]
WORKING_DECODE, WORKING_ENCODE = 12, 13
WORKING_TO_SRGB = [[1432 / 1024, -408 / 1024, 0 / 1024], [0 / 1024, 1024 / 1024, 0 / 1024],
                   [0 / 1024, -44 / 1024, 1068 / 1024]]


class Image:
    """The X100VI 1.31 image as the upstream engine reads it: decoded main (0x11c1000) and second (0x2b8f000)
    streams, the factory configuration, key-table lookups."""
    AUX = (0x10e02bc, 0x2b8f000, 0x1539000, '14b0557bd724fa74b51ff641fcd5481da5b3ac64146d4fc69375086dafcfb174')

    def __init__(self, vi):
        self.vi = vi
        offset, base, size, digest = self.AUX
        aux = unpack_stream(vi.plain, offset)
        if sha(aux) != digest:
            raise SourceError('luồng thứ hai của X100VI giải nén ra dữ liệu không như mong đợi')
        main = vi.stream('main')
        self.regions = [(0x11c1000, main[:0xb22000]), (base, aux[:size])]

    def read(self, addr, size):
        for base, data in self.regions:
            if base <= addr and addr + size <= base + len(data):
                return data[addr - base:addr - base + size]
        raise SourceError(f'X100VI: địa chỉ ngoài vùng đã nạp {addr:#x}')

    def u32(self, addr):
        return struct.unpack('<I', self.read(addr, 4))[0]

    def lookup(self, table, index, count=1, width=1):
        return [self.vi.cfg_value(self.u32(table + (index * count + i) * 4), width) for i in range(count)]

    def curve(self, ident):
        blob = self.vi.read(0x1c77208 + ident * 76, 76)
        if struct.unpack_from('<I', blob)[0] != ident:
            raise SourceError('bản ghi đường cong tone của X100VI không như mong đợi')
        return list(blob[4:14]), list(struct.unpack_from('<31H', blob, 14))


def rgb_table(image, index):
    """film_table_priors.rgb_table: X100VI 17^3 table `index`, trilinear as scipy's RegularGridInterpolator."""
    raw = struct.unpack(f'<{TABLE_BYTES // 2}H', image.read(TABLES_ADDR + index * TABLE_BYTES, TABLE_BYTES))
    node = lambda r, g, b, k: float(raw[((b * 18 + g) * 18 + r) * 4 + k])     # values[r, g, b, k]

    def locate(v):
        i = clip(bisect_right(TABLE_NODES, v) - 1, 0, 15)
        return i, (v - TABLE_NODES[i]) / (TABLE_NODES[i + 1] - TABLE_NODES[i])

    def table(rgb):
        (i0, y0), (i1, y1), (i2, y2) = (locate(clip(c * 16, 0, 4095)) for c in rgb)
        out = []
        for k in range(3):
            value = 0.0                     # scipy starts from np.array([0.]) and adds each corner's term
            for a, wa in ((i0, 1 - y0), (i0 + 1, y0)):
                for b, wb in ((i1, 1 - y1), (i1 + 1, y1)):
                    for c, wc in ((i2, 1 - y2), (i2 + 1, y2)):
                        weight = 1.0 * wa * wb * wc
                        value = value + node(a, b, c, k) * weight
            out.append(value)
        return [v / 16 for v in out]
    return table


def _ycc(rgb):
    r, g, b = rgb
    y = (306 * r + 601 * g + 117 * b) / 1024
    return [y, 128 + (b - y) * 578 / 1024, 128 + (r - y) * 730 / 1024]


def _rgb(x):
    y, cb, cr = x[0], x[1] - 128, x[2] - 128
    return [y + cr * 1024 / 730, y - (306 * cr * 1024 / 730 + 117 * cb * 1024 / 578) / 601, y + cb * 1024 / 578]


def ycc_table(table):
    def apply(x):
        rgb = [clip(v, 0, 255) for v in _rgb(x)]
        a, b = _ycc(table(rgb)), _ycc(rgb)
        return [x[k] + a[k] - b[k] for k in range(3)]
    return apply


MASKS = [0xfc00] * 4 + [0, 0, 0xff00] + [0xf800] * 14
WINDOW_DEG_PER_UNIT = 0.385


def bank_preset(image, selector):
    """extra_color.decode for one selector."""
    signed = lambda v, m: (v | m) - 65536 if m and v & m else v
    codes = image.lookup(0x3660e10, selector - 1, 6)
    v = [signed(x, m) for x, m in zip(image.lookup(0x365fea0, selector - 1, 21, 2), MASKS)]
    return dict(knots_a=codes[1:4], knots_b=codes[4:6], matrix=v[:4], window=dict(v4=v[4], v5=v[5], v6=v[6]),
                group_a=v[7:15], group_b=v[15:21])


def _bands(knots, offsets, gains, k):
    i = bisect_right(knots, k)
    return (float(gains[i]) + float(offsets[i]) * k / 256) / 256


def bank(preset):
    """film_table_priors.bank over extra_color.measured_stage."""
    c, _, s, _ = preset['matrix']
    axis = degrees(atan2(float(c), float(-s))) % 360
    below = WINDOW_DEG_PER_UNIT * preset['window']['v5']
    above = WINDOW_DEG_PER_UNIT * preset['window']['v4']
    v6 = preset['window']['v6']

    def apply(ycc):
        y, cb, cr = ycc[0], ycc[1] - 128, ycc[2] - 128
        d = (degrees(atan2(cr, cb)) - axis + 180) % 360 - 180
        w = sin(PI / 2 * clip(1 - abs(d) / (below if d < 0 else above), 0, 1)) ** 2
        a = _bands(preset['knots_a'], preset['group_a'][:4], preset['group_a'][4:], y)
        b = _bands(preset['knots_b'], preset['group_b'][:3], preset['group_b'][3:], hypot(cb, cr))
        k = 1 + v6 / 256 * w * a * b
        return [y, cb * k + 128, cr * k + 128]
    return apply


def working_to_srgb(image):
    """film_table_priors.working_space's to_srgb."""
    decode = [g_evaluate(*image.curve(WORKING_DECODE), v) / 16383 for v in LINSPACE]
    encode = [g_evaluate(*image.curve(WORKING_ENCODE), v) / 16383 for v in LINSPACE]
    if any(b < a for a, b in zip(decode, decode[1:])) or any(b < a for a, b in zip(encode, encode[1:])):
        raise SourceError('đường cong không gian màu của X100VI không đơn điệu')

    def apply(x):
        lin = [interp(clip(v / 255, 0, 1), LINSPACE, decode) for v in _rgb(x)]
        linear = [dot3(WORKING_TO_SRGB[k], lin) for k in range(3)]
        return _ycc([interp(clip(v, 0, 1), LINSPACE, encode) * 255 for v in linear])
    return apply


# ---------------------------------------------------------------- REALA ACE's built-in law (lib/color-chrome law.py)

DEG, TURN = 64, 360 * 64
ATAN_TABLE = None
MIN_R, MIN_GU, MIN_GV, MIN_B = 5743, 1410, 2925, 7258
KAPPA_Q = 24
CHROME, BLUE = 0, 1


def _atan_table():
    """law.ATAN: round(degrees(atan(i / 64)) * 64), with a correctly rounded atan."""
    return [round(degrees(atan2(i / 64, 1.0)) * DEG) for i in range(65)]


def selective_profile(image, table, a, b, literal_zero=False):
    """extract_x100vi_film_engine.selective_color_profiles, one (effect, FX Blue) profile: six rows of
    codes[3], primary[4], secondary[4]."""
    slot = image.read(0x36653f8 + a * 3 + b, 1)[0]
    rows = []
    for row in range(6):
        addr = table + slot * 264 + row * 44
        if literal_zero and slot == 0:
            codes = [image.u32(addr + 4 * i) for i in range(3)]
            primary = [image.u32(addr + 12 + 4 * i) for i in range(4)]
            secondary = [image.u32(addr + 28 + 4 * i) for i in range(4)]
        else:
            codes = image.lookup(addr, 0, 3)
            primary = image.lookup(addr + 12, 0, 4, 2)
            secondary = image.lookup(addr + 28, 0, 4, 2)
        rows.append([*codes, *[signed_stock(v, 0xfc00) for v in primary], *[signed_stock(v, 0xc000) for v in secondary]])
    return rows


def reala_law_tables(image, law):
    """law.tables(law.config(load(), 0, 0, reala=True, film='REALA ACE', working=True)), with the decoded firmware
    rows read from the user's X100VI file and the fitted parameters (law.json's `assumed`) from the patch."""
    global ATAN_TABLE
    ATAN_TABLE = _atan_table()
    bounds6 = image.lookup(0x3665600, 0, 6, 2)
    for a, b in ((1, 0), (0, 1), (1, 1)):
        if image.lookup(0x36655a0, a + 2 * b, 6, 2) != bounds6:
            raise SourceError('X100VI: biên vùng màu không thống nhất')
    selector = image.vi.cfg_value(0x1f759)
    header = [signed_stock(v, 0xf000) for v in image.lookup(0x3665420, selector, 12, 2)] if 1 <= selector <= 7 \
        else [0] * 12
    shapes = {CHROME: selective_profile(image, 0x36658b0, 1, 0, True)[0],
              BLUE: selective_profile(image, 0x36658b0, 0, 1, True)[1]}
    shapes = {f: (tuple(r[:3]), tuple(r[3:7]), tuple(r[7:11])) for f, r in shapes.items()}
    rows = []
    for row in selective_profile(image, 0x36661f8, 0, 0):
        codes, primary, secondary = tuple(row[:3]), tuple(row[3:7]), tuple(row[7:11])
        if not any(primary) and not any(secondary):
            rows.append((CHROME, 0))
            continue
        matches = []
        for family, (fc, fp, fs) in shapes.items():
            if codes != fc:
                continue
            scale = secondary[0] * 256 / fs[0]
            away = lambda x: int(int(abs(x) + 0.5)) * (1 if x >= 0 else -1)
            if scale == int(scale) and all(away(scale / 256 * w) == g for w, g in zip(fp + fs, primary + secondary)):
                matches.append((family, int(scale)))
        if len(matches) != 1:
            raise SourceError('X100VI: hàng chọn màu của REALA không như mong đợi')
        rows.append(matches[0])
    assumed = law['assumed']
    order = assumed['row_sectors']
    sector_rows = [None] * 6
    for r, s in enumerate(order):
        sector_rows[s] = rows[r]
    bank = law['bank']                                    # 'reala_ace_working' (the patch says)
    own = {k: v for k, v in assumed.get('banks', {}).get(bank, {}).items() if k != 'source'}
    merged = {k: dict(assumed[k], **own.get(k, {})) for k in ('planes', 'kappa')}
    film_law = law.get('film_assumed')                    # the film's family override, if any
    kappa_src = film_law['kappa'] if film_law else merged['kappa']
    kappa = tuple(round(kappa_src[f] * (1 << KAPPA_Q)) for f in ('chrome', 'blue'))
    planes = []
    for family in ('chrome', 'blue'):
        p = merged['planes'][family]
        normals = []
        for t in p['triples']:
            a, b = header[3 * t], header[3 * t + 1]
            n = (a, b) if p['order'] == 'cb_cr' else (b, a)
            normals.append(tuple(p['sign'] * x for x in n))
        planes.append((normals + [(0, 0)] * 2)[:2])
    cfg = dict(bounds=tuple(v * DEG for v in bounds6), family=tuple(f for f, _ in sector_rows),
               scale=tuple(s for _, s in sector_rows), kappa=kappa, planes=planes,
               codes=(shapes[CHROME][0], shapes[BLUE][0]), primary=(shapes[CHROME][1], shapes[BLUE][1]),
               secondary=(shapes[CHROME][2], shapes[BLUE][2]))
    return _law_tables(cfg)


def _hue(u, v):
    ax, ay = abs(u), abs(v)
    lo, hi = min(ax, ay), max(ax, ay)
    t = (lo << 12) // max(hi, 1) if hi > 0 else 0
    i, f = t >> 6, t & 63
    table = ATAN_TABLE + [ATAN_TABLE[-1]]
    a = table[i] + (((table[i + 1] - table[i]) * f) >> 6)
    a = a if ax >= ay else 90 * DEG - a
    a = (a if v >= 0 else TURN - a) if u >= 0 else (180 * DEG - a if v >= 0 else 180 * DEG + a)
    return 0 if (ax | ay) == 0 else a % TURN


def _gate(codes, primary, secondary):
    out = []
    for x in range(256):
        i = sum(1 for c in codes if x >= c)
        out.append(clip(secondary[i] + ((primary[i] * x) >> 8), 0, 255))
    return out


def _sector(b, h):
    out = 0
    for s in range(6):
        if (h - b[s]) % TURN < (b[(s + 1) % 6] - b[s]) % TURN:
            out = s
    return out


def _law_tables(c):
    bounds, family, scale = list(c['bounds']), list(c['family']), list(c['scale'])
    spans = [(bounds[(i + 1) % 6] - bounds[i]) % TURN for i in range(6)]
    widths = [min(8 * DEG, min(spans[(i - 1) % 6], spans[i]) // 2) for i in range(6)]
    for i in range(6):
        if family[i] == family[(i - 1) % 6] and scale[i] == scale[(i - 1) % 6]:
            widths[i] = 0
    gates = []
    halves = []
    for f in (CHROME, BLUE):
        half = c['primary'][f][0] == 0 and c['secondary'][f][0] == 128 and c['codes'][f][0] >= 128
        halves.append(half)
        gates.append([g << half for g in _gate(c['codes'][f], c['primary'][f], c['secondary'][f])])
    table, shares = [0] * 16384, [0] * 16384
    for cr in range(0, 256, 2):
        for cb in range(0, 256, 2):
            u2, v2 = 2 * cb + 1 - 256, 2 * cr + 1 - 256
            h = _hue(u2, v2)
            s = _sector(bounds, h)
            nxt = (s + 1) % 6
            left, right = (h - bounds[s]) % TURN, (bounds[nxt] - h) % TURN
            use_left, use_right = left < widths[s], right < widths[nxt]
            neighbor = (s - 1) % 6 if use_left else nxt
            width = widths[s] if use_left else widths[nxt]
            distance = left if use_left else right
            weight = ((width - distance) * 128) // max(width, 1) if (use_left or use_right) else 0
            scales = [(scale[s] * (256 - weight) if family[s] == f else 0)
                      + (scale[neighbor] * weight if family[neighbor] == f else 0) for f in (CHROME, BLUE)]
            drops, corrections = [], 0
            for f in (CHROME, BLUE):
                half = halves[f]

                def drop(u, v):
                    amount = sum(max(nu * u + nv * v, 0) for nu, nv in c['planes'][f])
                    return min((amount * scales[f] * c['kappa'][f] + (1 << (40 + half))) >> (41 + half), 255 >> half)
                corners = [drop(u2 + du, v2 + dv) for dv in (-1, 1) for du in (-1, 1)]
                lo, hi = min(corners), max(corners)
                refine = weight == 0 and scales[f] != 0 and hi - lo <= 3
                base = hi if lo == hi else max(1, hi - 1)
                if refine:
                    corrections |= sum(((v - base) & 3) << (2 * i) for i, v in enumerate(corners))
                drops.append(base if refine else drop(u2, v2))
            dc, db = drops
            m = min(min(MIN_R * v2, -MIN_GU * u2 - MIN_GV * v2), MIN_B * u2)
            m = min((-m + 4096) >> 13, 255)
            index = (cr >> 1) << 7 | (cb >> 1)
            table[index] = (dc | db << 8) & 0xffff
            shares[index] = ((m | corrections << 8) & 0xffff) if (dc | db) != 0 else 0
    return table, shares, gates


def _law_apply_luma(tables, y, cb, cr):
    """law.apply on one packed pair (y, y, cb, cr): the output luma."""
    table, shares, gates = tables
    index = (cr >> 1) << 7 | (cb >> 1)
    e, sh = table[index], shares[index]
    corner = (cb & 1) | (cr & 1) << 1
    correction = (((sh >> (8 + 2 * corner)) & 3) ^ 2) - 2
    dc = (e & 0xff) + (correction if e < 256 else 0)
    db = (e >> 8) + (correction if e >= 256 else 0)
    x = max(y - (sh & 0xff), 0)
    d = (dc * gates[CHROME][x] + db * gates[BLUE][x] + 128) >> 8
    return y - d if y > d else 0


def built_in(law_tables):
    """camera_table.built_in: REALA ACE's luma drop at the rounded bytes (other films: None, no change)."""
    def apply(ycc):
        q = [int(clip(rint(v), 0, 255)) for v in ycc]
        out = list(ycc)
        out[0] -= float(q[0]) - float(_law_apply_luma(law_tables, q[0], q[1], q[2]))
        return out
    return apply


# ---------------------------------------------------------------- nodes and words (camera_table, test_lut3d_delta)

RGB_KNOTS = tuple(range(0, 256, 16)) + (255,)
_YW, _CBW, _CRW = (0.299, 0.587, 0.114), (-0.168736, -0.331264, 0.5), (0.5, -0.418688, -0.081312)


def node_colors():
    """camera_table.rgb_words' node YCbCr: red fastest."""
    out = []
    for b in RGB_KNOTS:
        for g in RGB_KNOTS:
            for r in RGB_KNOTS:
                rgb = (float(r), float(g), float(b))
                out.append([dot3(_YW, rgb), 128 + dot3(_CBW, rgb), 128 + dot3(_CRW, rgb)])
    return out


def rgb_word(change):
    d = [clip(v, -128, 127) + 128 for v in change]
    y, cb, cr = rint(d[0] * 4), rint(d[1] * 8), rint(d[2] * 8)
    return (cb | y << 11 | cr << 21) & 0xffffffff


def rgb_words(apply, nodes):
    words = []
    for ycc in nodes:
        out = apply(ycc)
        words.append(rgb_word([out[k] - ycc[k] for k in range(3)]))
    return words


# ---------------------------------------------------------------- profiles and the three films

def body_profile(recipe):
    chroma = [recipe['chroma'][i] for i in (0, 2, 3, 1)]
    curves = [cc_curve(SEGMENTS, recipe.get(key, recipe['points'])) for key in ('points', 'points2', 'points3')]
    return profile(recipe['matrix'], chroma, recipe['bounds'], recipe['corrections'], recipe['gains'], curves)


def reference_profile(film):
    """film: derive.x100vi_film output (matrix, chroma in builder order, bands, curves)."""
    bands = film['bands']
    curves = [cc_curve(e, p) for e, p in film['curves']]
    return profile(film['matrix'], film['chroma'], bands['bounds'], bands['corrections'],
                   bands['gains'] if bands['enabled'] else [256] * 5, curves)


def residual(stage, reference, nodes):
    """stage_xt20_film_tables.residual."""
    tables = [curve_table(c) for c in stage['curves']]
    inv = inverse3(stage['matrix'])

    def apply(ycc):
        source = [clip(v, 0, 1) for v in invert(stage, tables, inv, _rgb(ycc))]
        ref, ren = reference(source), render_ycc(stage, source)
        return [ycc[k] + ref[k] - ren[k] for k in range(3)]
    return rgb_words(apply, nodes)


def u16(values):
    return struct.pack(f'<{len(values)}H', *values)


def compact(body, donor, post, nodes):
    """stage_xt20_compact_tables.profile_data + profile_payload: target (donor) curves, source curves, inverse
    curves, the post table's words, and the profile pair's numbers."""
    x = [i / 256 for i in range(257)]
    source = [[rint(c(v)) for v in x] for c in body['curves']]
    target = [[rint(c(v)) for v in x] for c in donor['curves']]
    inverse_x = [i / 1024 for i in range(1025)]
    inverse = []
    for c in body['curves']:
        ys = accumulate_max([c(v) for v in LINSPACE])
        ys = accumulate_max([v / 16383 for v in ys])
        inverse.append([rint(interp(t, ys, LINSPACE) * 16383) for t in inverse_x])
    chroma2 = [body['chroma'][0:2], body['chroma'][2:4]]
    pair = dict(inverse_matrix=[v for row in inverse3(body['matrix']) for v in row],
                inverse_chroma=[v for row in inverse2(chroma2) for v in row])
    for name, p in (('source', body), ('target', donor)):
        pair[name] = dict(matrix=[v for row in p['matrix'] for v in row], chroma=list(p['chroma']),
                          corrections=list(p['corrections']), gains=list(p['gains']), bounds=list(p['bounds']))
    after = rgb_words(post, nodes)
    return dict(curves=[u16(r) for r in target], source=[u16(r) for r in source], inverse=[u16(r) for r in inverse],
                words=after, pair=pair)


def compute(t20, h1, vi, recipes, spec, x100vi_film):
    """{film id: data} for spec['films'] (from the patch). recipes: {slug: recipe} as derive computes them;
    x100vi_film(vi, keys): derive.x100vi_film."""
    image = Image(vi)
    to_srgb = working_to_srgb(image)
    nodes = node_colors()
    law = reala_law_tables(image, spec['law']) if any(f.get('law') for f in spec['films']) else None
    out = {}
    for f in spec['films']:
        body = body_profile(recipes[f['slug']])
        donor = reference_profile(x100vi_film(vi, f['x100vi']))
        table = ycc_table(rgb_table(image, f['table']))
        bank_step = bank(bank_preset(image, f['bank'])) if f.get('bank') else None
        law_step = built_in(law) if f.get('law') else None

        def post(ycc, table=table, bank_step=bank_step, law_step=law_step):
            v = bank_step(ycc) if bank_step else ycc
            v = table(v)
            v = law_step(v) if law_step else v
            return to_srgb(v)
        if f['order'] == 'per-color-level':
            words = []
            for level in f['levels']:
                target = at_color(donor, level)

                def reference(x, target=target):
                    return post(render_ycc(target, x))
                words += residual(at_color(body, level), reference, nodes)
            out[f['id']] = dict(words=words)
        else:
            out[f['id']] = compact(body, donor, post, nodes)
    return out


# ---------------------------------------------------------------- writing the tables into FMPATCH.BIN

PROFILE_ROLES = (('source', 0), ('target', 100))       # struct film_derive_profile_pair: two 100-byte profiles,
PROFILE_FLOATS = (('matrix', 0), ('chroma', 36), ('corrections', 52), ('gains', 72))   # then inverse_matrix at 200,
PROFILE_BOUNDS = 92                                     # inverse_chroma at 236; pointers are the mod's own words


def fill(patch, spec, t20, h1, vi, recipes, x100vi_film):
    """Compute the film tables of spec['films'] and write them at their FMPATCH.BIN offsets."""
    out = compute(t20, h1, vi, recipes, spec, x100vi_film)
    for f in spec['films']:
        o = out[f['id']]
        words = struct.pack(f'<{len(o["words"])}I', *o['words'])
        patch[f['words_at']:f['words_at'] + len(words)] = words
        if 'curves' not in o:
            continue
        for key in ('curves', 'source', 'inverse'):
            data = b''.join(o[key])
            patch[f[key + '_at']:f[key + '_at'] + len(data)] = data
        at = f['profile_at']
        for role, base in PROFILE_ROLES:
            for key, offset in PROFILE_FLOATS:
                values = o['pair'][role][key]
                patch[at + base + offset:at + base + offset + 4 * len(values)] = struct.pack(f'<{len(values)}f', *values)
            patch[at + base + PROFILE_BOUNDS:at + base + PROFILE_BOUNDS + 4] = bytes(o['pair'][role]['bounds'])
        patch[at + 200:at + 236] = struct.pack('<9f', *o['pair']['inverse_matrix'])
        patch[at + 236:at + 252] = struct.pack('<4f', *o['pair']['inverse_chroma'])
    for at, data in spec.get('fixes', []):
        raw = bytes.fromhex(data)
        patch[at:at + len(raw)] = raw


def regions(f):
    """(offset, length) of every byte fill() writes for one film entry."""
    if f['order'] == 'per-color-level':
        return [(f['words_at'], 4 * 4913 * len(f['levels']))]
    at = f['profile_at']
    out = [(f['words_at'], 4 * 4913), (f['curves_at'], 2 * 3 * 257), (f['source_at'], 2 * 3 * 257),
           (f['inverse_at'], 2 * 3 * 1025), (at + 200, 52)]
    for _, base in PROFILE_ROLES:
        out += [(at + base, 96)]
    return out
