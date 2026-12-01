# Heights. First on the real ground, before any warping: the period edits (config.EDITS), the sea let down round central
# and eastern Crete, and buildings taken off the surface model in the hero zones. Then in game space: every sample of the
# finest level looks up its real point through the warp table, reads the ground there averaged to the scale it is drawn
# at, and is scaled up by its zone; the seabed is made up from distance to shore; and the 1:1 cores, where 30 m data is far
# too coarse to walk on, are smoothed on their flats, read with a curve instead of straight lines, and given made-up fine
# detail, all of which is recorded in a mask so it can be found and replaced by hand-built ground.
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
from scipy import ndimage as ndi
import config as C, project as P, zones as Z


def _plane(mos, r0, r1, c0, c1):
    """(E, N) of every sample in a window of the mosaic."""
    lat, lon = mos.latlon(np.arange(r0, r1)[:, None], np.arange(c0, c1)[None, :])
    return P.forward(lat + 0 * lon, lon + 0 * lat)


def _window(mos, shape, sites, pad_m=0.0):
    """The window of the mosaic a hand-drawn shape falls in, with a margin."""
    oe, on = Z.outline(shape, sites, 96)
    lat, lon = P.inverse(oe, on)
    dy, dx = mos.metres(float(lat.mean()))
    py, px = (pad_m / dy + 3) / mos.px, (pad_m / dx + 3) / mos.px
    return mos.window(lat.min() - py, lon.min() - px, lat.max() + py, lon.max() + px)


def _fill(values, hole):
    """Fill `hole` from its rim: the smoothest surface that meets the values round it (each filled sample is the mean of
    its four neighbours)."""
    idx = -np.ones(hole.shape, np.int64); n = int(hole.sum()); idx[hole] = np.arange(n)
    rr, cc = np.nonzero(hole)
    rows, cols, vals, b = [np.arange(n)], [np.arange(n)], [np.full(n, 4.0)], np.zeros(n)
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        r2, c2 = np.clip(rr + dr, 0, hole.shape[0] - 1), np.clip(cc + dc, 0, hole.shape[1] - 1)
        inside = hole[r2, c2]
        rows.append(np.arange(n)[inside]); cols.append(idx[r2, c2][inside]); vals.append(np.full(int(inside.sum()), -1.0))
        b[~inside] += values[r2, c2][~inside]
    M = sp.csc_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    out = values.copy(); out[hole] = spl.spsolve(M, b)
    return out


def edit(mos, sites, say=print):
    """Apply config.EDITS to the mosaic in place. -> [(shape, operation)] of those inside the region, for the pictures."""
    done = []
    for shape, op, why in C.EDITS:
        r0, r1, c0, c1 = _window(mos, shape, sites, 150)
        if r1 - r0 < 3 or c1 - c0 < 3: continue
        E, N = _plane(mos, r0, r1, c0, c1)
        inside = Z.sdist(shape, E, N, sites) <= 0
        el, land, water = mos.elev[r0:r1, c0:c1], mos.land[r0:r1, c0:c1], mos.water[r0:r1, c0:c1]
        if op == 'to_sea':
            n = int((inside & land).sum())
            el[inside] = 0; land[inside] = False; water[inside] = 1
        elif op == 'inpaint':
            hole = inside & land
            hole[[0, -1], :] = False; hole[:, [0, -1]] = False
            n = int(hole.sum())
            if n: el[...] = np.where(hole, np.maximum(_fill(el.astype(np.float64), hole), 0.3), el)
        elif op == 'drain':      # a lake's flat surface becomes a valley floor falling away from its old shore
            hole = inside & (water >= 2)
            hole = ndi.binary_dilation(hole, iterations=1) & inside
            hole[[0, -1], :] = False; hole[:, [0, -1]] = False
            n = int(hole.sum())
            if n:
                dy, dx = mos.metres(float(mos.latlon(r0, c0)[0]))
                depth = ndi.distance_transform_edt(hole, sampling=(dy, dx)) * C.DRAIN_SLOPE
                el[...] = np.where(hole, np.maximum(_fill(el.astype(np.float64), hole) - depth, 0.3), el)
                water[hole] = 0
        else: raise ValueError(f'edit {op}')
        say(f'  edit {op}: {why} ({n:,} samples)')
        done.append((shape, op))
    return done


def lower_sea(mos, say=print):
    """The sea stood lower against central and eastern Crete: the land there stands that much higher above it, and the
    shore moves out over a shelf of made-up slope. In place."""
    s, w, n, e = C.SEA_LOWER_BOX
    ease = C.SEA_LOWER_EASE_KM * 1000
    dy, dx = mos.metres((s + n) / 2)
    r0, r1, c0, c1 = mos.window(s - ease / dy / mos.px, w - ease / dx / mos.px, n + ease / dy / mos.px, e + ease / dx / mos.px)
    if r1 - r0 < 8 or c1 - c0 < 8: return
    # how much, on a coarse lattice (it changes over kilometres), then spread to every sample
    rs, cs = np.unique(np.r_[np.arange(r0, r1, 32), r1 - 1]), np.unique(np.r_[np.arange(c0, c1, 32), c1 - 1])
    lat, lon = mos.latlon(rs[:, None], cs[None, :])
    E, N = P.forward(lat + 0 * lon, lon + 0 * lat)
    coarse = C.SEA_LOWER_M * Z.smooth(1 - np.maximum(Z.sdist(('box', C.SEA_LOWER_BOX), E, N), 0) / ease)
    rows = np.arange(r0, r1); cols = np.arange(c0, c1)
    a = np.stack([np.interp(cols, cs, row) for row in coarse])
    lower = np.stack([np.interp(rows, rs, a[:, k]) for k in range(a.shape[1])], 1).astype(np.float32)
    el, land = mos.elev[r0:r1, c0:c1], mos.land[r0:r1, c0:c1]
    off = ndi.distance_transform_edt(~land, sampling=(dy, dx)).astype(np.float32)      # metres from the old shore
    shelf = lower - C.SHELF_SLOPE * off
    gained = ~land & (shelf > 0)
    el[...] = np.where(land, el + lower, np.where(gained, shelf, 0))
    mos.water[r0:r1, c0:c1][gained] = 0
    land |= gained
    say(f'  sea lowered by up to {C.SEA_LOWER_M:g} m: {int(gained.sum()):,} samples of shore gained ({gained.sum() * dy * dx / 1e6:.1f} km2)')


def debuild(mos, sites, say=print):
    """Hero zones: take buildings off the surface model. An opening (the lowest then the highest over a window about as
    wide as a large building) cuts off whatever stands proud of the ground on a narrow base; that is smoothed, and blended
    in only where the surface did stand proud by a few metres and the ground is not itself a crag. In place."""
    for z in C.ZONES:
        if not z.get('debuild') or any(isinstance(p, str) and p not in sites for p in z['shape'][1:]): continue
        r0, r1, c0, c1 = _window(mos, z['shape'], sites, C.DEBUILD_EASE_M + 200)
        if r1 - r0 < 8 or c1 - c0 < 8: continue
        dy, dx = mos.metres(float(mos.latlon((r0 + r1) / 2, c0)[0]))
        E, N = _plane(mos, r0, r1, c0, c1)
        k = Z.smooth(1 - np.maximum(Z.sdist(z['shape'], E, N, sites), 0) / C.DEBUILD_EASE_M)
        el, land = mos.elev[r0:r1, c0:c1], mos.land[r0:r1, c0:c1]
        size = (max(3, int(round(C.DEBUILD_OPEN_M / dy)) | 1), max(3, int(round(C.DEBUILD_OPEN_M / dx)) | 1))
        low = ndi.minimum_filter(np.where(land, el, np.inf), size=size)             # (the sea is not ground: it neither
        opened = ndi.maximum_filter(np.where(land, low, -np.inf), size=size)        # lowers the shore nor raises it)
        opened = np.where(land, np.minimum(opened, el), 0)
        sig = (C.DEBUILD_SMOOTH_M / dy, C.DEBUILD_SMOOTH_M / dx)
        wsum = np.maximum(ndi.gaussian_filter(land.astype(np.float32), sig), 1e-6)
        soft = ndi.gaussian_filter(np.where(land, opened, 0).astype(np.float32), sig) / wsum
        gy, gx = np.gradient(soft); slope = np.hypot(gy / dy, gx / dx)
        proud = Z.smooth((el - opened - C.DEBUILD_T0) / (C.DEBUILD_T1 - C.DEBUILD_T0))
        mask = ndi.gaussian_filter((proud * (1 - Z.smooth((slope - C.DEBUILD_SLOPE0) / (C.DEBUILD_SLOPE1 - C.DEBUILD_SLOPE0)))).astype(np.float32), 1.0)
        mask = np.clip(mask * 1.5, 0, 1) * k * land
        before = el.copy()
        el[...] = np.where(land, el + (np.minimum(soft, el) - el) * mask, el)
        say(f"  buildings off in {z['id']}: {int((mask > 0.5).sum()):,} samples changed by more than half, mean {float((before - el)[mask > 0.5].mean()) if (mask > 0.5).any() else 0:.1f} m lower, most {float((before - el).max()):.1f} m")


def crop(mos, box):
    """A copy of the mosaic inside a box in degrees, for a before-and-after picture."""
    r0, r1, c0, c1 = mos.window(*box)
    return dict(elev=mos.elev[r0:r1, c0:c1].copy(), land=mos.land[r0:r1, c0:c1].copy(), corner=tuple(float(v) for v in mos.latlon(r0, c0)))


# ---- game space --------------------------------------------------------------------------------------------------------
def _noise(shape, rng):
    """Made-up detail, -1..1: one wave about NOISE_WAVE_M long and shorter ones at half the length and half the height."""
    out = np.zeros(shape); amp, total = 1.0, 0.0
    cell = max(1, int(round(C.NOISE_WAVE_M / 2 / C.SPACING0)))
    for _ in range(C.NOISE_OCTAVES):
        coarse = rng.uniform(-1, 1, (shape[0] // cell + 3, shape[1] // cell + 3))
        if cell > 1:
            jj, ii = np.mgrid[0:shape[0], 0:shape[1]]
            layer = ndi.map_coordinates(coarse, [jj / cell + 1, ii / cell + 1], order=3, mode='nearest')
        else: layer = coarse[1:shape[0] + 1, 1:shape[1] + 1]
        out += amp * layer; total += amp
        amp *= 0.5; cell = max(1, cell // 2)
    return out / total


def compose(mos, zones, tab, say=print):
    """-> dict(y, land, synthetic, vratio): the finest level of the game map, rows north to south, SPACING0 apart, from the
    north-west corner; y in game metres."""
    sp0 = C.SPACING0
    nx, nz = int(round(tab.W / sp0)) + 1, int(round(tab.D / sp0)) + 1
    px_m = float(np.mean(mos.metres(36.0)))
    # what the zones say, and the scale the fit gave, at the table's nodes (they change slowly: looked up between nodes)
    f = zones.fields(tab.G[..., 0], tab.G[..., 1])
    ratio_n = tab.ratio()
    e = np.zeros((nz, nx), np.float32); lf = np.zeros((nz, nx), np.float32)
    vr = np.zeros((nz, nx), np.float32); kc = np.zeros((nz, nx), np.float32); hr = np.zeros((nz, nx), np.float32)
    cores = []
    for z in zones.cores:      # each core's ground at full detail, with its flats smoothed
        r0, r1, c0, c1 = _window(mos, z['shape'], zones.sites, z['blend_km'] * 1000 + 200)
        dy, dx = mos.metres(float(mos.latlon((r0 + r1) / 2, c0)[0]))
        el, land = mos.elev[r0:r1, c0:c1].astype(np.float32), mos.land[r0:r1, c0:c1]
        sig = (C.CORE_DENOISE_M / dy, C.CORE_DENOISE_M / dx)
        wsum = np.maximum(ndi.gaussian_filter(land.astype(np.float32), sig), 1e-6)
        soft = ndi.gaussian_filter(np.where(land, el, 0), sig) / wsum
        gy, gx = np.gradient(soft); slope = np.hypot(gy / dy, gx / dx)
        flat = 1 - Z.smooth((slope - C.CORE_FLAT_SLOPE0) / (C.CORE_FLAT_SLOPE1 - C.CORE_FLAT_SLOPE0))
        el = np.where(land, el + (soft - el) * flat, 0).astype(np.float32)
        cores.append((r0, c0, ndi.spline_filter(el, order=3), ndi.spline_filter(ndi.gaussian_filter(land.astype(np.float32), 0.7), order=3)))
    for j0 in range(0, nz, 256):
        j1 = min(nz, j0 + 256)
        zz, xx = np.meshgrid(np.arange(j0, j1) * sp0, np.arange(nx) * sp0, indexing='ij')
        at = [zz / tab.cell, xx / tab.cell]
        E, N = tab.game_to_real(xx, zz)
        lat, lon = P.inverse(E, N)
        ratio = ndi.map_coordinates(ratio_n, at, order=1, mode='nearest')
        lod = np.log2(np.maximum(ratio * sp0 / px_m, 1.0)).astype(np.float32)
        eb, lb = mos.sample(lat, lon, lod, 'E'), mos.sample(lat, lon, lod, 'L')
        k = ndi.map_coordinates(f['kcore'], at, order=1, mode='nearest').astype(np.float32)
        m = k > 0
        if m.any():
            r, c = mos.rc(lat[m], lon[m])
            ec, lc, hit = eb[m].copy(), lb[m].copy(), np.zeros(int(m.sum()), bool)
            for r0, c0, se, sl in cores:
                inside = (r >= r0 + 2) & (r <= r0 + se.shape[0] - 3) & (c >= c0 + 2) & (c <= c0 + se.shape[1] - 3) & ~hit
                if not inside.any(): continue
                ec[inside] = ndi.map_coordinates(se, [r[inside] - r0, c[inside] - c0], order=3, mode='nearest', prefilter=False)
                lc[inside] = ndi.map_coordinates(sl, [r[inside] - r0, c[inside] - c0], order=3, mode='nearest', prefilter=False)
                hit |= inside
            eb[m] += (np.maximum(ec, 0) - eb[m]) * k[m]; lb[m] += (lc - lb[m]) * k[m]
        e[j0:j1], lf[j0:j1], kc[j0:j1], hr[j0:j1] = eb, lb, k, ratio
        vr[j0:j1] = ndi.map_coordinates(f['vratio'], at, order=1, mode='nearest')
    # the map's rim is sea
    x, z = np.arange(nx) * sp0, np.arange(nz) * sp0
    rim = np.minimum(np.minimum(x, tab.W - x)[None, :], np.minimum(z, tab.D - z)[:, None])
    fade = Z.smooth((rim - C.EDGE_SEA_M) / (C.EDGE_FADE_M - C.EDGE_SEA_M)).astype(np.float32)
    land = (lf >= 0.5) & (fade > 0)
    up = np.maximum(e * fade / vr, C.COAST_MIN_M)                       # game metres above the water
    y = np.where(land, C.WATER + up, C.WATER).astype(np.float32)
    # the seabed: deeper with distance from the shore, down to the deep floor. Its slope at the shore is a gentle shelf
    # drawn as steep as the game draws the land beside it (across at that land's ratio, up at its ratio: off an island at
    # 1:30 across and 1:3 up everything is ten times steeper, and so is its shelf), and steeper again off a steep coast.
    off, (nj, ni) = ndi.distance_transform_edt(~land, return_indices=True)
    off = (off * sp0).astype(np.float32)
    gz, gx = np.gradient(y, sp0); steep = np.hypot(gz, gx) * land
    size = 2 * int(round(C.SEABED_COAST_M / sp0)) + 1
    coast = ndi.uniform_filter(steep, size) / np.maximum(ndi.uniform_filter(land.astype(np.float32), size), 1e-6)
    fall = np.clip(C.SEABED_SLOPE_MIN * (hr / vr)[nj, ni] + C.SEABED_SLOPE_GAIN * coast[nj, ni], C.SEABED_SLOPE_MIN, C.SEABED_SLOPE_MAX)
    fall = ndi.gaussian_filter(fall.astype(np.float32), C.SEABED_BLEND_M / sp0)                      # (one shore's slope eases into the next's)
    deep = C.WATER - C.DEEP
    t = np.clip(off * fall / (2 * deep), 0, 1)
    depth = deep * (1 - (1 - t) ** 2)
    depth = np.maximum(ndi.gaussian_filter(depth, 3.0), np.minimum(depth, C.SEA_MIN_DEPTH_M))      # (soften the creases between two shores)
    depth = np.maximum(depth, deep * Z.smooth(1 - rim / C.EDGE_DEEP_M))
    depth = np.where(off >= 2 * deep / np.maximum(fall, 1e-6), deep, np.minimum(depth, deep))
    y = np.where(land, y, C.WATER - np.maximum(depth, C.SEA_MIN_DEPTH_M)).astype(np.float32)
    # made-up detail in the cores: nothing at the waterline, little on flats, more on cliffs
    synthetic = kc * land
    if synthetic.any():
        jj, ii = np.nonzero(synthetic > 0)
        a0, a1, b0, b1 = jj.min(), jj.max() + 1, ii.min(), ii.max() + 1
        gz, gx = np.gradient(y[a0:a1, b0:b1], sp0); slope = np.hypot(gz, gx)
        amp = C.NOISE_FLAT_M + (C.NOISE_CLIFF_M - C.NOISE_FLAT_M) * Z.smooth((slope - C.NOISE_SLOPE0) / (C.NOISE_SLOPE1 - C.NOISE_SLOPE0))
        amp = amp * synthetic[a0:a1, b0:b1] * np.clip((y[a0:a1, b0:b1] - C.WATER) / C.NOISE_SHORE_M, 0, 1)
        n = _noise((a1 - a0, b1 - b0), np.random.default_rng(C.NOISE_SEED))
        y[a0:a1, b0:b1] = np.where(land[a0:a1, b0:b1], np.maximum(y[a0:a1, b0:b1] + amp * n, C.WATER + C.COAST_MIN_M), y[a0:a1, b0:b1])
    y = np.clip(y, C.DEEP, C.H_MIN + 65535 * C.H_STEP)
    say(f'  heights: {nx} x {nz} samples at {sp0:g} m; land {100 * land.mean():.1f}%; highest {float(y.max()):.1f} m, lowest {float(y.min()):.1f} m; '
        f'made-up detail on {int((synthetic > 0.5).sum()):,} samples')
    return dict(y=y, land=land, synthetic=synthetic.astype(np.float32), vratio=vr)


def at(h, x, z):
    """The ground's height at local game (x, z), between samples."""
    return float(ndi.map_coordinates(h['y'], [[z / C.SPACING0], [x / C.SPACING0]], order=1, mode='nearest')[0])
