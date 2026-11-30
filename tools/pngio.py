"""Minimal PNG read/write (8-bit RGB/RGBA, non-interlaced), pure Python."""
import struct, zlib


def read(path):
    b = open(path, "rb").read()
    w, h = struct.unpack(">II", b[16:24]); ct = b[25]
    i, idat = 8, b""
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]; t = b[i + 4:i + 8]
        if t == b"IDAT":
            idat += b[i + 8:i + 8 + n]
        i += 12 + n
    raw = zlib.decompress(idat); bpp = 4 if ct == 6 else 3; st = w * bpp + 1
    prev = bytearray(w * bpp); px = []
    for y in range(h):
        f = raw[y * st]; line = bytearray(raw[y * st + 1:(y + 1) * st])
        for x in range(len(line)):
            a = line[x - bpp] if x >= bpp else 0; up = prev[x]; c = prev[x - bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + up) & 255
            elif f == 3: line[x] = (line[x] + (a + up) // 2) & 255
            elif f == 4:
                p_ = a + up - c; pa, pb, pc = abs(p_ - a), abs(p_ - up), abs(p_ - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
        prev = line
        row = [list(line[i:i + bpp]) + ([] if bpp == 4 else [255]) for i in range(0, len(line), bpp)]
        px.append(row)
    return w, h, px


def write(path, px):
    h = len(px); w = len(px[0])
    raw = bytearray()
    for r in px:
        raw.append(0)
        for p in r:
            raw.extend(bytes(p[:4]))
    def ch(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(bytes(raw), 6)) + ch(b"IEND", b""))


def sheet(cells, cw, chh, cols, bg=(70, 70, 70)):
    """cells: list of (w, h, px); returns a flattened sheet."""
    rows = (len(cells) + cols - 1) // cols
    out = [[list(bg) + [255] for _ in range(cw * cols)] for _ in range(chh * rows)]
    for k, (w, h, px) in enumerate(cells):
        ox, oy = (k % cols) * cw, (k // cols) * chh
        for y in range(min(h, chh)):
            for x in range(min(w, cw)):
                p = px[y][x]; a = p[3] / 255
                out[oy + y][ox + x] = [int(p[0] * a + bg[0] * (1 - a)), int(p[1] * a + bg[1] * (1 - a)), int(p[2] * a + bg[2] * (1 - a)), 255]
    return out
