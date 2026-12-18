"""Tính lại, trên máy người dùng, mọi dữ liệu của bản vá có nguồn gốc từ firmware Fujifilm:
công thức film (từ X100VI 1.31, X-H1 2.15 và hàng màu gốc của X-T20 2.11), icon và mô tả film
(X100VI 1.31; mô tả có thể ngắt dòng lại cho X-T20), và các đoạn trùng nguyên văn với firmware.
Bản vá chỉ mang vị trí (địa chỉ, khoá), các phép tính, độ lệch hiệu chỉnh màu của cộng đồng, và
thông số riêng của film không lấy từ firmware (WARM CHROME / LEICA X); không mang giá trị lấy từ
firmware.

Recomputes, on the user's machine, everything in the patch that comes from Fujifilm firmware.
The arithmetic of recipes() is the film-sims generator's, kept identical so the result is byte
for byte the tested card (build_card.py checks the final SHA-256).
"""
import struct

from xt20_sources import SourceError, signed13, signed_stock

STANDARD = [2, 2, 3, 4, 5, 5, 5, 6, 6]       # the X-T20's tone-curve segments
NEUTRAL_CHROMA = [1024, 1024, 0, 0]
RECIPE = struct.Struct('<BBBB4B9h4h5h5H28H28H28HBB')   # struct xt20_film_recipe, 224 bytes (… keep, base)


# ---------------------------------------------------------------- curves (the generator's code)

def evaluate(exponents, points, x):
    widths = [2 ** e for e in exponents]
    x *= sum(widths)
    start = 0
    for i, width in enumerate(widths):
        if x < start + width or i == len(widths) - 1:
            s = (x - start) / width
            u = 1 - s
            p = points[3 * i:3 * i + 4]
            return u ** 3 * p[0] + 3 * u * u * s * p[1] + 3 * u * s * s * p[2] + s ** 3 * p[3]
        start += width


def fit_standard(target, segments=STANDARD):
    points, start = [round(target(0))], 0
    total = sum(2 ** e for e in segments)
    for e in segments:
        width = 2 ** e / total
        p0, p3 = points[-1], round(target(start + width))
        aa = ab = bb = ay = by = 0.0
        for j in range(1, 513):
            s = j / 513
            a, b = 3 * (1 - s) ** 2 * s, 3 * (1 - s) * s * s
            y = target(start + width * s) - (1 - s) ** 3 * p0 - s ** 3 * p3
            aa += a * a; ab += a * b; bb += b * b; ay += a * y; by += b * y
        det = aa * bb - ab * ab
        controls = [round((ay * bb - by * ab) / det), round((by * aa - ay * ab) / det)]
        points.extend([max(0, min(16383, v)) for v in controls] + [max(0, min(16383, p3))])
        start += width
    return points


# ---------------------------------------------------------------- reading the sources

def x100vi_film(vi, f):
    """One X100VI film from the factory configuration keys and tone records named in `f`."""
    if f['matrix_keys']:
        matrix = [signed_stock(vi.cfg_value(k, 2), 0xf000) for k in f['matrix_keys']]
    else:
        matrix = [1024, 0, 0, 0, 1024, 0, 0, 0, 1024]
    if f['chroma_keys']:
        raw = [signed_stock(vi.cfg_value(k, 2), 0xf000) for k in f['chroma_keys']]
        chroma = [raw[i] for i in (0, 2, 3, 1)]                # builder order
    else:
        chroma = [1024, 0, 0, 1024]
    if f['band_keys']:
        bounds = [vi.cfg_value(k, 1) for k in f['band_keys'][0]]
        values = [vi.cfg_value(k, 2) for k in f['band_keys'][1]]
        bands = dict(enabled=True, bounds=bounds, corrections=[signed_stock(v, 0xfc00) for v in values[:5]],
                     gains=values[5:])
    else:
        bands = dict(enabled=False, bounds=[0] * 4, corrections=[0] * 5, gains=[256] * 5)
    if struct.unpack('<I', vi.read(0x1c8938c, 4))[0] != 34:
        raise SourceError('bảng đường cong tone của X100VI không như mong đợi')
    curves = []
    for ident in f['curve_ids']:
        blob = vi.read(0x1c77208 + ident * 76, 76)
        if struct.unpack_from('<I', blob)[0] != ident:
            raise SourceError('bản ghi đường cong tone của X100VI không như mong đợi')
        curves.append((list(blob[4:14]), list(struct.unpack_from('<31H', blob, 14))))
    return dict(matrix=matrix, chroma=chroma, bands=bands, curves=curves, curve_ids=list(f['curve_ids']))


def store_order(chroma):
    """X100VI builder order (CrCr, CrCb, CbCr, CbCb) -> X-T20 store order."""
    return [chroma[0], chroma[3], chroma[1], chroma[2]]


def matrix_row(fw, table, row):
    return [signed13(v) for v in fw.store_u16(fw.u16(table + 18 * row, 9))]


def chroma_row(fw, table, row):
    return [signed13(v) for v in fw.store_u16(fw.u16(table + 8 * row, 4))]


def xh1_eterna(h1, t):
    """ETERNA as the X-H1 2.15 builds it for stored value 18 (the generator's reading)."""
    ram, u32 = h1.ram, lambda a: struct.unpack_from('<I', h1.ram, a)[0]
    code = ram[t['slot_switch']:t['slot_switch'] + 0x100]
    if struct.unpack_from('<3I', code, 8) != (0xe2411001, 0xe3510011, 0x979ff101):
        raise SourceError('X-H1: bảng chọn slot không như mong đợi')
    mov = u32(struct.unpack_from('<I', code, 0x18 + 4 * 17)[0])
    if mov & 0xfffff000 != 0xe3a03000:
        raise SourceError('X-H1: slot của ETERNA không như mong đợi')
    slot, selector = mov & 0xff, t['selector']
    row = h1.store[h1.u16(t['matrix_select'] + 2 * selector)[0]] - 1
    tone_values = {h1.store[h1.u16(t['tone_value'] + 2 * (16 * group + selector))[0]] for group in range(5)}
    if len(tone_values) != 1:
        raise SourceError('X-H1: đường cong ETERNA phụ thuộc dải DR')
    tone_value, = tone_values
    keys = {h1.store[i] for i in h1.u16(t['tone_keys'] + 12 * (tone_value - 1), 6)}
    if len(keys) != 1:
        raise SourceError('X-H1: khoá đường cong ETERNA phụ thuộc dải')
    key, = keys
    count = u32(t['tone_records'])
    record = next(t['tone_records'] + 8 + 0x48 * i for i in range(count)
                  if u32(t['tone_records'] + 8 + 0x48 * i) == key)
    if list(ram[record + 4:record + 13]) != STANDARD:
        raise SourceError('X-H1: đường cong ETERNA không dùng phân đoạn chuẩn')
    return dict(matrix=matrix_row(h1, t['matrix_rows'], row), chroma=chroma_row(h1, t['chroma_rows'], row),
                points=list(struct.unpack_from('<28H', ram, record + 14)),
                highlight_family=h1.store[h1.u16(t['highlight_family'] + 2 * slot)[0]])


# ---------------------------------------------------------------- the recipes (generator's generate())

def recipes(t20, h1, vi, spec):
    films = {int(k): x100vi_film(vi, f) for k, f in spec['x100vi'].items()}
    vec = lambda m, c: list(m) + list(c)
    xt = spec['xt20']
    pairs = [(vec(films[int(v)]['matrix'], store_order(films[int(v)]['chroma'])),
              vec(matrix_row(t20, xt['matrix_rows'], row), chroma_row(t20, xt['chroma_rows'], row)))
             for v, row in xt['shared']]
    eterna = xh1_eterna(h1, spec['xh1'])
    pairs.append((vec(films[18]['matrix'], store_order(films[18]['chroma'])), vec(eterna['matrix'], eterna['chroma'])))
    offset = [sum(t[i] - v[i] for v, t in pairs) / len(pairs) for i in range(13)]
    out = []
    for film in spec['films']:
        r = dict(slug=film['slug'], value=film['value'])
        if film['source'] == 'xh1':
            r.update(matrix=eterna['matrix'], chroma=eterna['chroma'], points=eterna['points'],
                     highlight_family=eterna['highlight_family'])
            bands = films[18]['bands']
        elif film['source'] == 'x100vi':
            src = films[film['x100vi']]
            v = vec(src['matrix'], store_order(src['chroma']))
            mapped = [max(-4096, min(4095, round(v[i] + offset[i]))) for i in range(13)]
            fits = [fit_standard(lambda x, k=k: evaluate(k[0], k[1], x)) for k in src['curves']]
            r.update(matrix=mapped[:9], chroma=mapped[9:], points=fits[0], highlight_family=0)
            if len(set(src['curve_ids'])) > 1:
                r.update(points2=fits[1], points3=fits[2])
            bands = src['bands']
        elif film['source'] == 'fixed':                         # LEICA X: the mod's own numbers, no firmware input
            r.update({k: (list(v) if isinstance(v, list) else v) for k, v in film['recipe'].items()})
            out.append(r)
            continue
        else:                                                   # Neutral: identity colour on PROVIA's tone (X100VI)
            src = films[int(spec['neutral_tone'])]
            fits = [fit_standard(lambda x, k=k: evaluate(k[0], k[1], x)) for k in src['curves']]
            r.update(matrix=[1024, 0, 0, 0, 1024, 0, 0, 0, 1024], chroma=NEUTRAL_CHROMA, points=fits[0],
                     highlight_family=0)
            if len(set(src['curve_ids'])) > 1:
                r.update(points2=fits[1], points3=fits[2])
            bands = None
        if bands and bands['enabled']:
            r.update(luma=1, bounds=list(bands['bounds']), corrections=list(bands['corrections']),
                     gains=list(bands['gains']))
        else:
            r.update(luma=0, bounds=[0] * 4, corrections=[0] * 5, gains=[256] * 5)
        out.append(r)
    return out


FIELDS = ('matrix', 'chroma', 'points', 'points2', 'points3')


def apply_deltas(recipes_, deltas):
    """The community colour calibrations, carried as differences from the recipes above."""
    out = []
    for r in recipes_:
        d = deltas.get(r['slug'])
        r = dict(r)
        if d:
            base2, base3 = r.get('points2', r['points']), r.get('points3', r['points'])
            for key, base in (('matrix', r['matrix']), ('chroma', r['chroma']), ('points', r['points']),
                              ('points2', base2), ('points3', base3)):
                if key in d:
                    r[key] = [b + x for b, x in zip(base, d[key])]
            if d.get('channels') == 0:
                r.pop('points2', None)
                r.pop('points3', None)
        out.append(r)
    return out


def render_recipes(recipes_):
    out = b''
    for r in recipes_:
        channels = 'points2' in r
        out += RECIPE.pack(r['value'], r['highlight_family'], r['luma'], int(channels), *r['bounds'],
                           *r['matrix'], *r['chroma'], *r['corrections'], *r['gains'], *r['points'],
                           *(r['points2'] if channels else [0] * 28), *(r['points3'] if channels else [0] * 28),
                           r.get('keep', 0), r.get('base', 0))
    return out



SOURCE_ROW = struct.Struct('<9h4h4B5h5H9BB28H')         # lib/films struct film_recipe (116 bytes)
STANDARD_SEGMENTS = (2, 2, 3, 4, 5, 5, 5, 6, 6)


def render_sources(recipes_):
    """The added films' rows of film_sources (film-sims/xpp/generate.py render_sources): the recipe on the
    standard segments, gain source 0, first channel's points."""
    return b''.join(SOURCE_ROW.pack(*r['matrix'], *r['chroma'], *r['bounds'], *r['corrections'], *r['gains'],
                                    *STANDARD_SEGMENTS, 0, *r['points']) for r in recipes_)


# ---------------------------------------------------------------- X100VI icons and descriptions

def x100vi_icon(vi, ident, ui):
    """The GVFF artwork of catalog entry `ident` of the X100VI's UI resources (ui: catalog facts)."""
    data = vi.stream('ui')
    rows = [struct.unpack_from('<HHIQ', data, ui['catalog_offset'] + 16 * i) for i in range(ui['catalog_count'])]
    base = ui['resource_base']
    pointers = sorted({row[3] for row in rows if base <= row[3] < base + len(data)})
    width, height, kind, pointer = rows[ident]
    end = next(p for p in pointers if p > pointer)
    blob = data[pointer - base:end - base]
    if kind != 1 or blob[:4] != b'GVFF' or blob[8:12] != b'\x02\x00\x01\x00':
        raise SourceError('icon của X100VI không đúng định dạng mong đợi')
    return blob


def x100vi_description(vi, ident, ui, layout=None):
    """An English description of the X100VI's language resources, lines joined by '\\n'. With `layout`
    (words per line: the mod's own line breaks for the X-T20's narrower rows) the same words are
    re-wrapped, one space between words and '\\n' between lines."""
    plain, lang, lbase = vi.plain, ui['language_dat'], ui['language_base']
    header = plain[lang + ident * 16:lang + ident * 16 + 16]
    count, pointer = header[2], struct.unpack_from('<Q', header, 8)[0]
    if not 1 <= count <= 3:
        raise SourceError('mô tả film của X100VI không như mong đợi')
    lines = []
    for i in range(count):
        record = lang + pointer - lbase + 16 * i
        offset = lang + struct.unpack_from('<Q', plain, record)[0] - lbase
        end = offset
        while plain[end:end + 2] != b'\0\0':
            end += 2
        lines.append(plain[offset:end].decode('utf-16le').rstrip())     # as the generator: no trailing spaces
    if layout is None:
        return '\n'.join(lines)
    words = ' '.join(lines).split()
    if sum(layout) != len(words):
        raise SourceError('mô tả film của X100VI không như mong đợi')
    out, at = [], 0
    for n in layout:
        out.append(' '.join(words[at:at + n]))
        at += n
    return '\n'.join(out)


# ---------------------------------------------------------------- filling the patch

def source_bytes(sources, name):
    t20, h1, vi = sources
    return {'xt20': lambda: t20.ram, 'xh1': lambda: h1.ram, 'x100vi-main': lambda: vi.stream('main'),
            'x100vi-ui': lambda: vi.stream('ui'), 'xt20-dat': lambda: t20.plain}[name]()


def fill(tail, header, sources):
    """Write every derived piece of the patch's tail. Returns the filled tail."""
    t20, h1, vi = sources
    spec = header['derive']
    tail = bytearray(tail)
    for at, name, offset, length in spec['copies']:                      # verbatim runs
        tail[at:at + length] = source_bytes(sources, name)[offset:offset + length]
    films = apply_deltas(recipes(t20, h1, vi, spec), spec['deltas'])
    block = render_recipes(films)
    at = spec['recipes_at']
    tail[at:at + len(block)] = block
    if 'sources_at' in spec:
        block = render_sources(films)
        tail[spec['sources_at']:spec['sources_at'] + len(block)] = block
    for at, ident in spec['icons']:
        blob = x100vi_icon(vi, ident, spec['ui'])
        tail[at:at + len(blob)] = blob
    for at, ident, *layout in spec['texts']:
        text = x100vi_description(vi, ident, spec['ui'], *layout).encode('ascii')
        tail[at:at + len(text)] = text
    return bytes(tail)
