# Our own reader for the Copernicus elevation files, so the map needs no GDAL. They are GeoTIFFs laid out for the cloud:
# 3600 x 3600 float32, cut in 1024-sample tiles, each DEFLATEd after the floating-point predictor (TIFF predictor 3: the
# four bytes of every sample in a row are dealt into four runs, most significant first, and the whole row is then stored
# as byte-to-byte differences). Undoing it is a running sum over bytes and a re-deal. The water masks are bytes with the
# plain horizontal predictor or none. Only the full-size picture is read; the smaller ones inside the file are ignored.
#   python3 tools/terrain/cog.py <file.tif>      prints what it is and where it sits
import struct, sys, zlib
import numpy as np

_TYPES = {1: 'B', 2: 'c', 3: 'H', 4: 'I', 5: 'II', 6: 'b', 7: 'B', 8: 'h', 9: 'i', 10: 'ii', 11: 'f', 12: 'd', 16: 'Q', 17: 'q', 18: 'Q'}


def _ifd(buf):
    """The first directory of a TIFF (classic or big) as {tag: tuple}."""
    bo = {b'II': '<', b'MM': '>'}[buf[:2]]
    magic = struct.unpack(bo + 'H', buf[2:4])[0]
    big = magic == 43
    if magic not in (42, 43): raise ValueError('not a TIFF')
    off = struct.unpack(bo + ('Q' if big else 'I'), buf[8:16] if big else buf[4:8])[0]
    n = struct.unpack(bo + ('Q' if big else 'H'), buf[off:off + (8 if big else 2)])[0]
    p, step, inl = off + (8 if big else 2), (20 if big else 12), (8 if big else 4)
    tags = {}
    for k in range(n):
        e = buf[p + k * step:p + (k + 1) * step]
        tag, typ = struct.unpack(bo + 'HH', e[:4])
        cnt = struct.unpack(bo + ('Q' if big else 'I'), e[4:4 + inl])[0]
        fmt = _TYPES.get(typ)
        if fmt is None: continue
        size = struct.calcsize('=' + fmt) * cnt
        raw = e[4 + inl:4 + 2 * inl][:size] if size <= inl else buf[struct.unpack(bo + ('Q' if big else 'I'), e[4 + inl:4 + 2 * inl])[0]:][:size]
        tags[tag] = raw.rstrip(b'\0').decode('latin1') if typ == 2 else struct.unpack(bo + fmt * cnt, raw)
    return bo, tags


def read(path):
    """-> (array [rows, cols] north row first, geo) where geo = dict(lat0, lon0, dlat, dlon) places the CENTRE of
    sample [0, 0] and the step to the next (dlat is negative: rows run south)."""
    with open(path, 'rb') as f: buf = f.read()
    bo, t = _ifd(buf)
    W, H = t[256][0], t[257][0]
    bits, fmt, comp, pred = t[258][0], t.get(339, (1,))[0], t.get(259, (1,))[0], t.get(317, (1,))[0]
    if t.get(277, (1,))[0] != 1: raise ValueError('more than one sample per pixel')
    if comp not in (1, 8, 32946): raise ValueError(f'compression {comp} is not one this reader knows (1 none, 8 deflate)')
    dt = {(32, 3): 'f4', (8, 1): 'u1', (16, 1): 'u2', (16, 2): 'i2', (32, 1): 'u4', (32, 2): 'i4'}[(bits, fmt)]
    nb = bits // 8
    if 322 in t: tw, th, offs, cnts = t[322][0], t[323][0], t[324], t[325]
    else: tw, th, offs, cnts = W, t.get(278, (H,))[0], t[273], t[279]          # strips: tiles as wide as the picture
    out = np.zeros((H, W), bo + dt if nb > 1 else dt)
    across = -(-W // tw)
    for k, (o, c) in enumerate(zip(offs, cnts)):
        if c == 0: continue                                                      # (a tile left out is all zero)
        raw = buf[o:o + c]
        if comp != 1: raw = zlib.decompress(raw)
        rows = len(raw) // (tw * nb)
        a = np.frombuffer(raw, np.uint8, rows * tw * nb).reshape(rows, tw * nb)
        if pred == 3:      # undo the differences along each row of bytes, then put each sample's bytes back together
            a = np.cumsum(a, axis=1, dtype=np.uint8).reshape(rows, nb, tw).transpose(0, 2, 1)
            a = np.ascontiguousarray(a).view('>' + dt).reshape(rows, tw)
        elif pred == 2:    # differences between whole samples
            a = np.cumsum(a.view(bo + dt).reshape(rows, tw), axis=1, dtype=bo + dt)
        elif pred == 1: a = a.view(bo + dt).reshape(rows, tw)
        else: raise ValueError(f'predictor {pred}')
        r0, c0 = (k // across) * th, (k % across) * tw
        hh, ww = min(rows, H - r0), min(tw, W - c0)
        if hh > 0 and ww > 0: out[r0:r0 + hh, c0:c0 + ww] = a[:hh, :ww]
    out = out.astype(dt)                                                         # native byte order
    # where it sits: a tie point (sample i, j -> lon, lat) and a step. "Pixel is area" ties a sample's corner,
    # "pixel is point" its centre (GeoKey 1025: 1 area, 2 point).
    sx, sy = t[33550][0], t[33550][1]
    i, j, _, x, y = t[33922][:5]
    keys = t.get(34735, ())
    point = any(keys[q] == 1025 and keys[q + 3] == 2 for q in range(4, len(keys) - 3, 4))
    half = 0.0 if point else 0.5
    geo = dict(lon0=x + (half - i) * sx, lat0=y - (half - j) * sy, dlon=sx, dlat=-sy, point=point)
    return out, geo


def spread(a, k, lines):
    """A square sampled k times more coarsely than the mosaic, spread over the mosaic's samples: straight lines between
    its own samples (elevation), or the nearest of them (the water mask)."""
    n = a.shape[0]
    j = np.arange(n * k)
    if not lines:
        i = np.minimum((j + k // 2) // k, n - 1)
        return a[i][:, i]
    i0 = j // k; i1 = np.minimum(i0 + 1, n - 1); f = ((j % k) / k).astype(np.float32)
    a = a[i0] * (1 - f)[:, None] + a[i1] * f[:, None]
    return a[:, i0] * (1 - f)[None, :] + a[:, i1] * f[None, :]


class Mosaic:
    """The region's squares side by side as one grid of samples, north row first, one sample per arc second. `elev` is
    metres above the sea (0 at sea), `water` the mask (0 land, 1 ocean, 2 lake, 3 river). A square with no file is sea;
    one read at 3 arc seconds is spread over the finer grid. After pyramid(): E[k] and L[k] are elevation and the share
    of land averaged over 2^k x 2^k samples, which is how the map is averaged down where the game's scale needs coarser
    ground than the data has."""

    def __init__(self, paths, px, say=print):
        lats, lons = sorted({k[0] for k in paths}), sorted({k[1] for k in paths})
        self.px, self.top, self.west = px, lats[-1] + 1, lons[0]
        self.shape = (len(lats) * px, len(lons) * px)
        self.elev = np.zeros(self.shape, np.float32)
        self.water = np.ones(self.shape, np.uint8)
        self.squares = {}
        for (lat, lon), (dem, wbm) in sorted(paths.items()):
            r0, c0 = (self.top - 1 - lat) * px, (lon - self.west) * px
            self.squares[(lat, lon)] = (r0, c0, dem is not None, 1)
            if dem is None: continue
            for path, into in ((dem, self.elev), (wbm, self.water)):
                a, g = read(path)
                n = a.shape[0]
                if a.shape != (n, n) or px % n or abs(g['lat0'] - (lat + 1)) > 1e-9 or abs(g['lon0'] - lon) > 1e-9 or abs(g['dlon'] - 1 / n) > 1e-12:
                    raise ValueError(f'{path}: not the square at {lat}, {lon} that was expected: {a.shape} {g}')
                if n != px:
                    a = spread(a, px // n, into is self.elev)
                    self.squares[(lat, lon)] = (r0, c0, True, px // n)
                into[r0:r0 + px, c0:c0 + px] = a
            if self.squares[(lat, lon)][3] > 1:      # (the sea stays exactly 0 where the spread ran a shore out over it)
                e = self.elev[r0:r0 + px, c0:c0 + px]; e[self.water[r0:r0 + px, c0:c0 + px] == 1] = 0
        self.land = self.water != 1
        self.E = self.L = None

    def rc(self, lat, lon):
        """Degrees -> (row, column), fractional; sample centres are on whole numbers."""
        return (self.top - np.asarray(lat, float)) * self.px, (np.asarray(lon, float) - self.west) * self.px

    def latlon(self, r, c):
        return self.top - np.asarray(r, float) / self.px, self.west + np.asarray(c, float) / self.px

    def window(self, south, west, north, east):
        """The (r0, r1, c0, c1) of the samples inside a box in degrees, kept inside the mosaic."""
        r0, c0 = self.rc(north, west); r1, c1 = self.rc(south, east)
        return (max(0, int(np.ceil(r0))), min(self.shape[0], int(np.floor(r1)) + 1), max(0, int(np.ceil(c0))), min(self.shape[1], int(np.floor(c1)) + 1))

    def metres(self, lat):
        """The size of one sample on the ground at this latitude: (north-south, east-west)."""
        p = np.radians(lat); e2 = 0.00669437999014
        m = 6378137.0 * (1 - e2) / (1 - e2 * np.sin(p) ** 2) ** 1.5
        n = 6378137.0 / np.sqrt(1 - e2 * np.sin(p) ** 2)
        return float(np.radians(1 / self.px) * m), float(np.radians(1 / self.px) * n * np.cos(p))

    def pyramid(self, levels):
        """Average down by twos, `levels` times (an odd edge repeats its last row or column). In bands of rows, to keep
        the memory down on a large region."""
        def half(a):
            a = a.astype(np.float32, copy=False)
            if a.shape[0] % 2: a = np.concatenate([a, a[-1:]])
            if a.shape[1] % 2: a = np.concatenate([a, a[:, -1:]], 1)
            return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) * np.float32(0.25)
        self.E, self.L = [self.elev], [self.land]
        for _ in range(levels):
            for stack in (self.E, self.L):
                a = stack[-1]
                stack.append(np.concatenate([half(a[r:r + 4096]) for r in range(0, a.shape[0], 4096)]))

    def _bilinear(self, a, r, c):
        h, w = a.shape
        r, c = np.clip(r, 0, h - 1), np.clip(c, 0, w - 1)
        r0, c0 = np.minimum(r.astype(np.int64), h - 2), np.minimum(c.astype(np.int64), w - 2)
        fr, fc = (r - r0).astype(np.float32), (c - c0).astype(np.float32)
        return ((a[r0, c0] * (1 - fc) + a[r0, c0 + 1] * fc) * (1 - fr) + (a[r0 + 1, c0] * (1 - fc) + a[r0 + 1, c0 + 1] * fc) * fr).astype(np.float32)

    def sample(self, lat, lon, lod, which='E'):
        """Elevation ('E') or the share of land ('L') at these places, averaged over about 2^lod samples across: straight
        lines between samples within a level, and between the two nearest levels."""
        lv = self.E if which == 'E' else self.L
        r, c = self.rc(lat, lon)
        lod = np.clip(np.asarray(lod, np.float32), 0, len(lv) - 1 - 1e-4)
        k0 = np.floor(lod).astype(np.int64); f = lod - k0
        out = np.zeros(r.shape, np.float32)
        for k in range(len(lv)):
            for kk, wgt in ((k, 1 - f), (k - 1, f)):                # level k is the lower of the pair, or the upper
                m = (k0 == kk) & (wgt > 0) if kk >= 0 else None
                if m is None or not m.any(): continue
                s = 2.0 ** k
                out[m] += wgt[m] * self._bilinear(lv[k], (r[m] + 0.5) / s - 0.5, (c[m] + 0.5) / s - 0.5)
        return out

    def seams(self, say=print, max_extra=60.0):
        """Neighbouring files must agree where they meet: the step across a seam is compared with the step between the
        two rows (or columns) just inside it. -> True when no seam is worse than the ground beside it allows."""
        ok, px = True, self.px
        for (lat, lon), (r0, c0, have, k) in sorted(self.squares.items()):
            for other, name in (((lat, lon + 1), 'east'), ((lat - 1, lon), 'south')):
                there = self.squares.get(other, (0, 0, False, 1))
                if not have or not there[2]: continue
                # (a square spread from coarser samples is compared at its own samples: k apart, and along the seam
                # only where both squares have one)
                along = slice(None, None, max(k, there[3]))
                if name == 'east': a, b, c = (self.elev[r0:r0 + px, c0 + px + d][along] for d in (-2 * k, -k, 0))
                else: a, b, c = (self.elev[r0 + px + d, c0:c0 + px][along] for d in (-2 * k, -k, 0))
                m = (a != 0) & (b != 0) & (c != 0)
                if m.sum() < 20: continue
                inside, across = float(np.sqrt(np.mean((b[m] - a[m]) ** 2))), float(np.sqrt(np.mean((c[m] - b[m]) ** 2)))
                worst = float(np.abs(c[m] - b[m]).max())
                good = across <= 1.5 * inside + 0.5 and worst <= float(np.abs(b[m] - a[m]).max()) + max_extra
                ok &= good
                say(f"  seam {lat:+d} {lon:+d} {name}: {int(m.sum())} land samples, step across {across:.2f} m rms (inside {inside:.2f}), worst {worst:.1f} m  {'pass' if good else 'FAIL'}")
        return ok


if __name__ == '__main__':
    a, g = read(sys.argv[1])
    print(a.shape, a.dtype, 'min %.2f max %.2f' % (a.min(), a.max()), 'zeros %.1f%%' % (100 * float((a == 0).mean())), g)
