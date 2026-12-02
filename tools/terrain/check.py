# The tests a build must pass. Each prints its numbers and "pass" or "FAIL"; build.py exits 1 on any failure and leaves
# the previous build where it was.
#   1  no folds: every triangle of the fit and every corner of every cell of the table keeps positive area, and the
#      box's edges run one way
#   2  each hero core is a true copy: the Jacobian's stretches are 0.98 to 1.02, and random pairs of points are as far
#      apart in the game as on the WGS84 ellipsoid, within 2%
#   3  each hero island's coast, outside the ground its cores ease through, fits a plain scaled, turned and shifted copy
#      of itself within 0.5% of the island's length
#   4  round trips through the table: real to game to real within 30 m, game to real to game within 10 m
# and, after the tiles are cut: neighbouring tiles agree on their shared edge, and a tile read back is what was put in.
import os
import numpy as np
from scipy import ndimage as ndi
import config as C, project as P


def _line(say, ok, text):
    say(f"  {text}  {'pass' if ok else 'FAIL'}")
    return bool(ok)


def folds(fit, tab, say=print):
    a, b = fit.areas(fit.U, fit.V)
    n_tri, bad_tri = 2 * a.size, int((a <= 0).sum() + (b <= 0).sum())
    cellA = np.diff(fit.Ng)[:, None] * np.diff(fit.Eg)[None, :]
    worst = float(min((a / cellA).min(), (b / cellA).min()))            # game area over real area, at its smallest
    ok = _line(say, bad_tri == 0, f'test 1a  fit triangles: {bad_tri} of {n_tri:,} folded; smallest game/real area {worst:.2e} '
               f'(1:{1 / np.sqrt(max(worst, 1e-30)):.0f} across)')
    bad = int(tab.bent().sum())
    ok &= _line(say, bad == 0 and tab.missed == 0, f'test 1b  table cells: {bad} of {(tab.nx - 1) * (tab.nz - 1):,} have a corner turned the wrong way, {tab.missed} nodes unclaimed'
                + (f' ({tab.mended} nodes eased toward their neighbours first, by {tab.mend_m:.0f} real m at most)' if tab.mended else ''))
    mono = [np.all(np.diff(fit.V[:, 0]) > 0), np.all(np.diff(fit.V[:, -1]) > 0), np.all(np.diff(fit.U[0]) > 0), np.all(np.diff(fit.U[-1]) > 0)]
    straight = max(np.ptp(fit.U[:, 0]), np.ptp(fit.U[:, -1]), np.ptp(fit.V[0]), np.ptp(fit.V[-1]))
    ok &= _line(say, all(mono) and straight < 1e-6, f'test 1c  box edges: west, east, south, north run one way: {[bool(m) for m in mono]}; '
                f'off straight by at most {straight:.1e} m; world {fit.W:,.0f} x {fit.D:,.0f} m')
    return ok


def cores(zones, tab, say=print, seed=1):
    ok = True
    rng = np.random.default_rng(seed)
    Ex, Ez, Nx, Nz = tab.jacobian()
    cx, cz = (np.arange(tab.nx - 1) + 0.5) * tab.cell, (np.arange(tab.nz - 1) + 0.5) * tab.cell
    for z in zones.cores:
        b = z['bbox']
        # cells of the table whose four corners are all inside the core's shape
        inside = zones.dist(z, tab.G[..., 0], tab.G[..., 1]) <= 0
        cell_in = inside[:-1, :-1] & inside[:-1, 1:] & inside[1:, :-1] & inside[1:, 1:]
        if not cell_in.any(): ok &= _line(say, False, f"test 2   core {z['id']}: no table cell inside it"); continue
        lat = P.inverse(tab.G[:-1, :-1, 0][cell_in], tab.G[:-1, :-1, 1][cell_in])[0]
        kk = P.k(lat)
        # d(game)/d(ground) = inverse of d(real)/d(game), times how much longer the plane is than the ground
        det = Ex[cell_in] * Nz[cell_in] - Ez[cell_in] * Nx[cell_in]
        J = np.stack([np.stack([Nz[cell_in], -Ez[cell_in]], -1), np.stack([-Nx[cell_in], Ex[cell_in]], -1)], -2) / det[:, None, None] * kk[:, None, None]
        sv = np.linalg.svd(J, compute_uv=False)
        good = sv.min() >= C.CORE_SV_MIN and sv.max() <= C.CORE_SV_MAX
        ok &= _line(say, good, f"test 2a  core {z['id']}: Jacobian stretches {sv.min():.5f} to {sv.max():.5f} over {int(cell_in.sum()):,} cells "
                    f'(limits {C.CORE_SV_MIN} to {C.CORE_SV_MAX})')
        pts = []
        while sum(len(p[0]) for p in pts) < 2 * C.CORE_PAIRS:
            E = rng.uniform(b[0], b[2], 8000); N = rng.uniform(b[1], b[3], 8000)
            m = zones.dist(z, E, N) <= 0
            pts.append((E[m], N[m]))
        E, N = (np.concatenate([p[q] for p in pts])[:2 * C.CORE_PAIRS] for q in (0, 1))
        x, zz, found = tab.real_to_game(E, N)
        la, lo = P.inverse(E, N)
        h = C.CORE_PAIRS
        game = np.hypot(x[:h] - x[h:], zz[:h] - zz[h:])
        true = P.geodesic(la[:h], lo[:h], la[h:], lo[h:])[0]
        m = true > 20
        err = np.abs(game[m] / true[m] - 1)
        good = bool(found.all()) and err.max() <= C.CORE_PAIR_TOL
        ok &= _line(say, good, f"test 2b  core {z['id']}: {int(m.sum())} random pairs, game against ellipsoid: worst {100 * err.max():.4f}%, "
                    f'mean {100 * err.mean():.4f}% (limit {100 * C.CORE_PAIR_TOL:.0f}%)')
    return ok


def similarity(src, dst):
    """Best scaled, turned and shifted copy of src (n, 2) onto dst (n, 2). -> (rms residual, scale, turn in degrees)."""
    a, b = src - src.mean(0), dst - dst.mean(0)
    za, zb = a[:, 0] + 1j * a[:, 1], b[:, 0] + 1j * b[:, 1]
    m = (np.conj(za) * zb).sum() / (np.abs(za) ** 2).sum()
    return float(np.sqrt(np.mean(np.abs(zb - m * za) ** 2))), float(abs(m)), float(np.degrees(np.angle(m)))


def heroes(zones, tab, say=print):
    ok = True
    R = C.ZONE_RASTER_M
    for z in zones.zones:
        if not z.get('hero'): continue
        m = z['mask']
        lab, n = ndi.label(m)                                              # the island itself: not the rocks off it, which drift
        if n > 1:
            size = ndi.sum(m, lab, np.arange(1, n + 1))
            m = np.isin(lab, 1 + np.nonzero(size >= C.HERO_PIECE_MIN * size.max())[0])
        shore = m & ~ndi.binary_erosion(m)
        jj, ii = np.nonzero(shore)
        E, N = zones.rect[0] + (ii + 0.5) * R, zones.rect[1] + (jj + 0.5) * R
        keep = np.ones(E.shape, bool)
        for c in zones.cores: keep &= zones.dist(c, E, N) > c['blend_km'] * 1000
        x, zz, found = tab.real_to_game(E, N)
        keep &= found
        src, dst = np.stack([E[keep], N[keep]], 1), np.stack([x[keep], -zz[keep]], 1)
        rms, scale, turn = similarity(src, dst)
        some = dst[::max(1, len(dst) // 500)]
        length = float(np.hypot(dst[:, None, 0] - some[None, :, 0], dst[:, None, 1] - some[None, :, 1]).max())   # its two coast points farthest apart, in the game
        good = rms <= C.HERO_FIT_MAX * length
        ok &= _line(say, good, f"test 3   hero island {z['id']}: {int(keep.sum())} coast points ({int((~keep).sum())} left out by a core), fits a copy at "
                    f'1:{1 / scale:.3f} turned {turn:+.2f} deg; rms {rms:.1f} m of {length:,.0f} m long = {100 * rms / length:.3f}% (limit {100 * C.HERO_FIT_MAX:.1f}%)')
    return ok


def round_trips(tab, say=print, seed=2):
    rng = np.random.default_rng(seed)
    n = C.ROUND_POINTS
    # game -> real -> game
    x, z = rng.uniform(0, tab.W, n), rng.uniform(0, tab.D, n)
    E, N = tab.game_to_real(x, z)
    x2, z2, found = tab.real_to_game(E, N)
    eg = np.hypot(x2 - x, z2 - z)
    ok = _line(say, found.all() and eg.max() <= C.ROUND_GAME_M, f'test 4a  game -> real -> game, {n:,} points: worst {eg.max():.2e} m, {int((~found).sum())} lost (limit {C.ROUND_GAME_M:g} m)')
    # real -> game -> real, over the real points the map covers
    r = tab.fit.rect
    E, N = rng.uniform(r[0], r[2], n), rng.uniform(r[1], r[3], n)
    x, z, found = tab.real_to_game(E, N)
    E2, N2 = tab.game_to_real(x, z)
    er = np.hypot(E2 - E, N2 - N)
    ok &= _line(say, found.all() and er.max() <= C.ROUND_REAL_M, f'test 4b  real -> game -> real, {n:,} points: worst {er.max():.2e} m, {int((~found).sum())} lost (limit {C.ROUND_REAL_M:g} m)')
    # for the record: how far the fit itself and the coarser table the game is sent are from the table
    xf, zf = tab.fit.forward(E, N)
    Gs = tab.shipped().astype(np.float64)
    c = [z / C.TABLE_SHIP, x / C.TABLE_SHIP]
    Es, Ns = ndi.map_coordinates(Gs[..., 0], c, order=1, mode='nearest'), ndi.map_coordinates(Gs[..., 1], c, order=1, mode='nearest')
    es = np.hypot(Es - E, Ns - N)
    say(f'  (for the record: the fit and the table differ by at most {np.hypot(xf - x, zf - z).max():.1f} game m; the shipped {C.TABLE_SHIP:g} m table gives a '
        f'real point within {np.percentile(es, 50):.1f} m median, {np.percentile(es, 99):.0f} m at the 99th percentile, {es.max():.0f} m worst, of the {tab.cell:g} m one)')
    return ok


def flight(sites, tab, say=print, a=None, b=None, lo=None, hi=None):
    """A flight between two sites, against the distance wanted for it if any (by default the flight the sea was sized
    for). -> (inside what was wanted, metres, bearing)."""
    if a is None: a, b, lo, hi = C.FLIGHT_FROM, C.FLIGHT_TO, C.FLIGHT_MIN_M, C.FLIGHT_MAX_M
    sa, sb = sites[a], sites[b]
    x, z, _ = tab.real_to_game(np.array([sa['E'], sb['E']]), np.array([sa['N'], sb['N']]))
    d = float(np.hypot(x[1] - x[0], z[1] - z[0])); brg = float(np.degrees(np.arctan2(x[1] - x[0], -(z[1] - z[0]))) % 360)
    true, az = P.geodesic(sa['lat'], sa['lon'], sb['lat'], sb['lon'])
    ok = lo is None or lo <= d <= hi
    wanted = '' if lo is None else f"; wanted {lo:,.0f} to {hi:,.0f} m)  {'inside' if ok else 'OUTSIDE (a target, not one of the tests: the build goes on)'}"
    say(f"  flight   {a} to {b}: {d:,.0f} m in the game, {d / C.CRUISE / 60:.2f} minutes at {C.CRUISE:g} m/s, bearing {brg:.1f} deg "
        f"(real: {float(true) / 1000:.1f} km at {float(az):.1f} deg" + (wanted or ')'))
    return ok, d, brg


def tiles(out_dir, levels, written, say=print):
    """Read every written tile back with our own decoder: neighbours must agree sample for sample on the edge they share,
    and every tile must hold exactly the numbers it was cut from (and so sit within half a step of the heights)."""
    import tiles as T
    ok, n_edges, bad_edges, worst, n = True, 0, 0, 0, 0
    for L, names in written.items():
        got = {}
        for name in names:
            i, j = (int(v) for v in name.split('_'))
            q = T.unpng16(open(os.path.join(out_dir, f'L{L}', f'{name}.png'), 'rb').read())
            got[(i, j)] = q; n += 1
            want = levels[L]['q'][j * 256:j * 256 + 257, i * 256:i * 256 + 257]
            worst = max(worst, int(np.abs(q.astype(np.int64) - want).max()))
        deep = int(round((C.DEEP - C.H_MIN) / C.H_STEP))
        for (i, j), q in got.items():
            for (di, dj, mine, theirs) in ((1, 0, q[:, -1], lambda o: o[:, 0]), (0, 1, q[-1], lambda o: o[0])):
                o = got.get((i + di, j + dj))
                n_edges += 1
                bad_edges += int(not np.array_equal(mine, theirs(o) if o is not None else np.full(257, deep, np.uint16)))
    ok &= _line(say, bad_edges == 0, f'tiles    {n} tiles read back; {n_edges} shared edges (an absent neighbour is the deep floor), {bad_edges} disagree')
    y = levels[0]['y']; q = levels[0]['q']
    err = float(np.abs(C.H_MIN + q[:y.shape[0], :y.shape[1]] * C.H_STEP - y).max())
    ok &= _line(say, worst == 0 and err <= C.TILE_DECODE_TOL + 1e-6, f'tiles    read back against what was cut: {worst} steps off at worst; against the heights: {100 * err:.2f} cm at worst (limit {100 * C.TILE_DECODE_TOL:.1f} cm)')
    try:      # a second opinion, from a decoder that is not ours
        from PIL import Image
        L, name = next((L, names[len(names) // 2]) for L, names in written.items() if names)
        a = np.asarray(Image.open(os.path.join(out_dir, f'L{L}', f'{name}.png')))
        b = T.unpng16(open(os.path.join(out_dir, f'L{L}', f'{name}.png'), 'rb').read())
        ok &= _line(say, a.dtype == np.uint16 and np.array_equal(a, b), f'tiles    L{L}/{name}.png read by Pillow: 16-bit grey, identical to our own reading')
    except ImportError: pass
    return ok
