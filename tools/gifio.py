"""Minimal animated GIF89a writer, pure Python: one global palette, an endless loop, and every
frame after the first stored as its difference from the previous one (the bounding box of what
changed, unchanged pixels transparent), which keeps pixel-art animations small."""
import struct


def _lzw(data, mcs):
    """GIF's variable-width LZW over a bytes-like of palette indices, packed in sub-blocks."""
    clear = 1 << mcs
    eoi = clear + 1
    out = bytearray()
    size = mcs + 1
    nxt = eoi + 1
    table = {}
    acc, nb = clear, size
    w = data[0]
    get = table.get
    for k in memoryview(data)[1:]:
        key = (w << 8) | k
        c = get(key)
        if c is not None:
            w = c
            continue
        acc |= w << nb
        nb += size
        while nb >= 8:
            out.append(acc & 255)
            acc >>= 8
            nb -= 8
        if nxt >= (1 << size) and size < 12:
            size += 1
        if nxt < 4096:
            table[key] = nxt
            nxt += 1
        else:
            acc |= clear << nb
            nb += size
            while nb >= 8:
                out.append(acc & 255)
                acc >>= 8
                nb -= 8
            table.clear()
            size = mcs + 1
            nxt = eoi + 1
        w = k
    acc |= w << nb
    nb += size
    if nxt >= (1 << size) and size < 12:
        size += 1
    acc |= eoi << nb
    nb += size
    while nb > 0:
        out.append(acc & 255)
        acc >>= 8
        nb -= 8
    blocks = bytearray()
    for i in range(0, len(out), 255):
        chunk = out[i:i + 255]
        blocks.append(len(chunk))
        blocks += chunk
    blocks.append(0)
    return bytes(blocks)


def _scale(rows, z):
    """Index rows (bytes) blown up z times, as one bytes object."""
    out = bytearray()
    for row in rows:
        n = len(row)
        big = bytearray(n * z)
        for k in range(z):
            big[k::z] = row
        out += bytes(big) * z
    return bytes(out)


def write(path, frames, palette, delay, scale=1):
    """frames: lists of rows (bytes of palette indices), all the same size; palette: up to 255
    (r, g, b); delay: hundredths of a second per frame (a number, or one per frame)."""
    h, w = len(frames[0]), len(frames[0][0])
    assert len(palette) <= 255, "one palette entry is kept for transparency"
    trans = len(palette)
    bits = max(2, (trans).bit_length())
    table = bytearray()
    for r, g, b in palette:
        table += bytes((r, g, b))
    table += bytes(3 * ((1 << bits) - len(palette)))
    delays = delay if isinstance(delay, (list, tuple)) else [delay] * len(frames)
    out = bytearray(b"GIF89a")
    out += struct.pack("<HHBBB", w * scale, h * scale, 0xF0 | (bits - 1), 0, 0)
    out += table
    out += b"\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00"
    prev = None
    for i, rows in enumerate(frames):
        if prev is None:
            x0, y0, x1, y1 = 0, 0, w - 1, h - 1
            part = rows
        else:
            ys = [y for y in range(h) if rows[y] != prev[y]]
            if not ys:
                x0 = y0 = x1 = y1 = 0
            else:
                y0, y1 = ys[0], ys[-1]
                x0, x1 = w, -1
                for y in ys:
                    a, b = rows[y], prev[y]
                    lo = next(x for x in range(w) if a[x] != b[x])
                    hi = next(x for x in range(w - 1, -1, -1) if a[x] != b[x])
                    x0, x1 = min(x0, lo), max(x1, hi)
            part = []
            for y in range(y0, y1 + 1):
                a, b = rows[y], prev[y]
                part.append(bytes(trans if a[x] == b[x] else a[x] for x in range(x0, x1 + 1)))
        out += struct.pack("<BBBBHBB", 0x21, 0xF9, 4, (1 << 2) | 1, delays[i], trans, 0)
        out += struct.pack("<BHHHHB", 0x2C, x0 * scale, y0 * scale, (x1 - x0 + 1) * scale, (y1 - y0 + 1) * scale, 0)
        out.append(bits)
        out += _lzw(_scale(part, scale), bits)
        prev = rows
    out.append(0x3B)
    with open(path, "wb") as fh:
        fh.write(out)
    return len(out)
