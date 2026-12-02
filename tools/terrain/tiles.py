# Tiles: the game's height map cut into 257 x 257 squares at five levels of detail, each a 16-bit greyscale PNG written
# and read by our own code (zlib and numpy; nothing a browser's canvas could round). A sample q means
# y = H_MIN + q * H_STEP. Level L has SPACING0 * 2^L metres between samples; tile (L, i, j) covers local x in
# [i, i + 1] * span and z in [j, j + 1] * span with span = 3200 * 2^L, row 0 its north edge and column 0 its west edge,
# and shares its edge samples with its neighbours. A tile that is all deep floor is not written.
import os, struct, zlib
import numpy as np
from scipy import ndimage as ndi
import config as C

DEEP_Q = int(round((C.DEEP - C.H_MIN) / C.H_STEP))
T = C.TILE_SAMPLES - 1          # samples a tile owns along a side (the 257th is its neighbour's first)


def quantise(y):
    return np.clip(np.rint((np.asarray(y, np.float64) - C.H_MIN) / C.H_STEP), 0, 65535).astype(np.uint16)


def _pad(a, rows, cols, fill):
    out = np.full((rows, cols), fill, a.dtype)
    out[:a.shape[0], :a.shape[1]] = a
    return out


def levels(y, land):
    """The whole map at each level, padded with deep floor out to whole tiles. -> [dict(y, land, q, ni, nj)] for L = 0.."""
    out = []
    for L in range(C.LEVELS):
        ni, nj = -(-(y.shape[1] - 1) // T), -(-(y.shape[0] - 1) // T)          # tiles across and down at this level
        yp, lp = _pad(y, nj * T + 1, ni * T + 1, C.DEEP), _pad(land, nj * T + 1, ni * T + 1, False)
        yp = np.where(~lp & (yp < C.DEEP + 0.25), np.float32(C.DEEP), yp)          # (sea within a hand of the floor is the floor: a coarser level's blur must not leave 10 cm steps at the edge of an absent tile)
        out.append(dict(y=yp, land=lp, q=quantise(yp), ni=ni, nj=nj))
        # the next level: every second sample, each from the 3 x 3 round it (weights 1 2 1 each way). Land leans toward
        # the highest land sample of the nine, so islands and peaks keep their height on the skyline; a sample is land
        # if enough of the nine is; sea stays sea.
        k = np.array([1, 2, 1], np.float32) / 4
        blur = lambda a: ndi.correlate1d(ndi.correlate1d(a.astype(np.float32), k, 0, mode='nearest'), k, 1, mode='nearest')
        lf = blur(lp)
        land_mean = blur(np.where(lp, yp, 0)) / np.maximum(lf, 1e-6)
        land_max = ndi.maximum_filter(np.where(lp, yp, -np.inf), size=3, mode='nearest')
        sea_mean = blur(np.where(lp, 0, yp)) / np.maximum(1 - lf, 1e-6)
        is_land = lf >= C.LOD_LAND_SHARE
        y2 = np.where(is_land, land_mean + C.LOD_MAX_BIAS * (land_max - land_mean), np.minimum(sea_mean, C.WATER - C.SEA_MIN_DEPTH_M))
        y, land = y2[::2, ::2].astype(np.float32), is_land[::2, ::2]
    return out


def png16(a):
    """A 16-bit greyscale PNG of a uint16 array: bit depth 16, colour type 0, no interlace, the three chunks it needs and
    no others. Each row is stored as the difference from the row above or the sample to its left, whichever is smaller."""
    h, w = a.shape
    raw = a.astype('>u2').tobytes()
    b = np.frombuffer(raw, np.uint8).reshape(h, w * 2).astype(np.int16)
    left = np.zeros_like(b); left[:, 2:] = b[:, :-2]
    up = np.zeros_like(b); up[1:] = b[:-1]
    ul = np.zeros_like(b); ul[1:, 2:] = b[:-1, :-2]
    p = left + up - ul
    pa, pb, pc = np.abs(p - left), np.abs(p - up), np.abs(p - ul)
    paeth = np.where((pa <= pb) & (pa <= pc), left, np.where(pb <= pc, up, ul))
    cand = [b, b - left, b - up, b - (left + up) // 2, b - paeth]                 # PNG filter types 0..4
    cand = [(c & 255).astype(np.uint8) for c in cand]
    cost = np.stack([np.minimum(c, 256 - c.astype(np.int16)).sum(1) for c in cand])   # (smallest sum of absolute differences)
    pick = cost.argmin(0)
    rows = np.empty((h, w * 2 + 1), np.uint8)
    rows[:, 0] = pick
    for f in range(5):
        m = pick == f
        rows[m, 1:] = cand[f][m]
    def chunk(tag, data): return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 16, 0, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows.tobytes(), 9)) + chunk(b'IEND', b''))


def unpng16(data):
    """Read one of our tiles back the way the game does: gather IDAT, inflate, undo each row's filter, read big-endian
    16-bit samples. -> uint16 array."""
    if data[:8] != b'\x89PNG\r\n\x1a\n': raise ValueError('not a PNG')
    p, idat, w = 8, [], None
    while p < len(data):
        n, tag = struct.unpack('>I4s', data[p:p + 8]); body = data[p + 8:p + 8 + n]; p += 12 + n
        if tag == b'IHDR':
            w, h, depth, colour, _, _, lace = struct.unpack('>IIBBBBB', body)
            if (depth, colour, lace) != (16, 0, 0): raise ValueError('not a 16-bit greyscale PNG without interlace')
        elif tag == b'IDAT': idat.append(body)
    raw = np.frombuffer(zlib.decompress(b''.join(idat)), np.uint8).reshape(h, w * 2 + 1)
    out = np.zeros((h, w * 2), np.uint8)
    prev = np.zeros(w * 2, np.int32)
    for r in range(h):
        f, line = int(raw[r, 0]), raw[r, 1:].astype(np.int32)
        if f == 0: cur = line
        elif f == 2: cur = (line + prev) & 255
        elif f == 1:      # each sample's two bytes add on to the two bytes of the sample before: a running sum down each
            cur = (np.cumsum(line.reshape(w, 2), 0) & 255).reshape(-1)
        else:             # average and Paeth look at the byte just made: one byte at a time
            cur = np.zeros(w * 2, np.int32)
            for x in range(w * 2):
                a = cur[x - 2] if x >= 2 else 0; b = prev[x]; c = prev[x - 2] if x >= 2 else 0
                if f == 3: pred = (a + b) // 2
                else:
                    q = a + b - c; qa, qb, qc = abs(q - a), abs(q - b), abs(q - c)
                    pred = a if qa <= qb and qa <= qc else b if qb <= qc else c
                cur[x] = (line[x] + pred) & 255
        out[r] = cur; prev = cur
    return out.view('>u2').reshape(h, w).astype(np.uint16)


def write(out_dir, lv, say=print):
    """Cut every level into tiles and write those that are not all deep floor. -> ({level: [names]}, bytes written)."""
    written, total = {}, 0
    for L, d in enumerate(lv):
        os.makedirs(os.path.join(out_dir, f'L{L}'), exist_ok=True)
        names = []
        for j in range(d['nj']):
            for i in range(d['ni']):
                q = d['q'][j * T:j * T + C.TILE_SAMPLES, i * T:i * T + C.TILE_SAMPLES]
                if not (q != DEEP_Q).any(): continue
                data = png16(q)
                with open(os.path.join(out_dir, f'L{L}', f'{i}_{j}.png'), 'wb') as f: f.write(data)
                names.append(f'{i}_{j}'); total += len(data)
        written[L] = names
        say(f"  level {L}: {len(names)} of {d['ni'] * d['nj']} tiles written ({C.SPACING0 * 2 ** L:g} m samples, {C.TILE0_M * 2 ** L / 1000:g} km tiles)")
    return written, total


def expect(lv, written, count=12, seed=7):
    """A handful of samples (level, tile, column, row, q) for a page or a test to check a decoder against, exactly."""
    rng = np.random.default_rng(seed)
    out = []
    for L, names in written.items():
        for name in list(rng.choice(names, min(len(names), max(1, count // len(written))), replace=False)):
            i, j = (int(v) for v in name.split('_'))
            q = lv[L]['q'][j * T:j * T + C.TILE_SAMPLES, i * T:i * T + C.TILE_SAMPLES]
            land = np.argwhere(q > int(round((C.WATER - C.H_MIN) / C.H_STEP)))
            r, c = (int(v) for v in (land[rng.integers(len(land))] if len(land) else (rng.integers(257), rng.integers(257))))
            out.append(dict(level=int(L), tile=str(name), col=c, row=r, q=int(q[r, c])))
    return out
