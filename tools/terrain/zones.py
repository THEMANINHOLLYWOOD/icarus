# Places and zones. Turns config.SITES into points (some are read off the data: a peak, the nearest shore, a cliff) and
# config.ZONES into fields over the real plane: at any point, the ratio across and up that the ground there should have,
# how hard it should hold it, and which rigid core (if any) it belongs to. A zone's values hold inside its shape and ease
# into what lies under it over its blend distance (ratios and weights ease in proportion, so 1 to 10 passes through 3.2
# halfway, not 5.5).
import numpy as np
from scipy import ndimage as ndi
import config as C, project as P

RASTER_M = C.ZONE_RASTER_M
NO_CAP = 1000.0           # a slope no ground has: "no cap" where the caps of zones are eased into one another


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def where(p, sites):
    """A place in a shape: a site's name, or (lat, lon). -> (E, N)."""
    lat, lon = (sites[p]['lat'], sites[p]['lon']) if isinstance(p, str) else p
    E, N = P.forward(lat, lon)
    return float(E), float(N)


def sdist(shape, E, N, sites=None):
    """Metres from the edge of a hand-drawn shape, negative inside (disc, capsule, polygon, box)."""
    kind = shape[0]
    if kind == 'disc':
        cx, cy = where(shape[1], sites)
        return np.hypot(E - cx, N - cy) - shape[2] * 1000
    if kind == 'capsule':
        (ax, ay), (bx, by) = where(shape[1], sites), where(shape[2], sites)
        t = np.clip(((E - ax) * (bx - ax) + (N - ay) * (by - ay)) / max((bx - ax) ** 2 + (by - ay) ** 2, 1e-9), 0, 1)
        return np.hypot(E - ax - t * (bx - ax), N - ay - t * (by - ay)) - shape[3] * 1000
    if kind == 'box':        # (south, west, north, east) in degrees, as a four-cornered polygon
        s, w, n, e = shape[1]
        return sdist(('polygon', [(s, w), (s, e), (n, e), (n, w)]), E, N, sites)
    if kind == 'polygon':
        pts = [where(p, sites) for p in shape[1]]
        E, N = np.asarray(E, float), np.asarray(N, float)
        d = np.full(E.shape, np.inf); inside = np.zeros(E.shape, bool)
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            t = np.clip(((E - ax) * (bx - ax) + (N - ay) * (by - ay)) / max((bx - ax) ** 2 + (by - ay) ** 2, 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(E - ax - t * (bx - ax), N - ay - t * (by - ay)))
            cross = ((ay > N) != (by > N)) & (E < ax + (N - ay) * (bx - ax) / np.where(by == ay, 1e-9, by - ay))
            inside ^= cross
        return np.where(inside, -d, d)
    raise ValueError(f'shape {kind}')


def outline(shape, sites, n=96):
    """The edge of a hand-drawn shape as a closed line of (E, N) points, for the pictures."""
    kind = shape[0]
    a = np.linspace(0, 2 * np.pi, n)
    if kind == 'disc':
        cx, cy = where(shape[1], sites)
        return cx + shape[2] * 1000 * np.cos(a), cy + shape[2] * 1000 * np.sin(a)
    if kind == 'capsule':
        (ax, ay), (bx, by) = where(shape[1], sites), where(shape[2], sites)
        th, r = np.arctan2(by - ay, bx - ax), shape[3] * 1000
        h = np.linspace(-np.pi / 2, np.pi / 2, n // 2)
        return (np.r_[bx + r * np.cos(th + h), ax + r * np.cos(th + np.pi + h), bx + r * np.cos(th + h[0])],
                np.r_[by + r * np.sin(th + h), ay + r * np.sin(th + np.pi + h), by + r * np.sin(th + h[0])])
    if kind == 'box':
        s, w, n_, e = shape[1]
        return outline(('polygon', [(s, w), (s, e), (n_, e), (n_, w)]), sites)
    if kind == 'polygon':
        pts = [where(p, sites) for p in shape[1]]; pts = pts + pts[:1]
        E = np.concatenate([np.linspace(a[0], b[0], 12) for a, b in zip(pts, pts[1:])])
        N = np.concatenate([np.linspace(a[1], b[1], 12) for a, b in zip(pts, pts[1:])])
        return E, N
    return None


# ---- sites -------------------------------------------------------------------------------------------------------------
def find_sites(mos, rect, say=print, region=None):
    """config.SITES -> {id: dict(lat, lon, name, kind, ...)} for those of this region inside the real rectangle. The
    'find' ones are read off the (already edited) data; a fixed one that the data puts in the sea is moved to the
    nearest land."""
    out = {}
    dy, dx = mos.metres(36.0)
    for sid, s in C.SITES.items():
        if 'only' in s and region not in s['only']: continue
        d = dict(name=s['name'], kind=s['kind'], approx=True)
        how = s.get('find')
        if how == 'toward':      # a point so far from one site on the way to another
            if s['of'] not in out or s['toward'] not in out: continue
            a, b = out[s['of']], out[s['toward']]
            t = s['km'] * 1000 / np.hypot(b['E'] - a['E'], b['N'] - a['N'])
            la, lo = P.inverse(a['E'] + t * (b['E'] - a['E']), a['N'] + t * (b['N'] - a['N']))
            d.update(lat=float(la), lon=float(lo), source=f"{s['km']:g} km from {s['of']} toward {s['toward']}", approx=False)
        elif how == 'peak':
            so, w, n, e = s['box']
            r0, r1, c0, c1 = mos.window(so, w, n, e)
            if r1 <= r0 or c1 <= c0: continue
            win = mos.elev[r0:r1, c0:c1]
            if win.max() <= 0: continue
            r, c = np.unravel_index(win.argmax(), win.shape)
            lat, lon = mos.latlon(r0 + r, c0 + c)
            d.update(lat=float(lat), lon=float(lon), source='highest sample of the elevation data in a hand-drawn box', approx=False)
        elif how in ('coast', 'south_cliff'):
            la, lo = s['near']
            km = s.get('within_km', 3.0)
            dy, dx = mos.metres(la)
            r0, r1, c0, c1 = mos.window(la - km * 1000 / dy / mos.px, lo - km * 1000 / dx / mos.px, la + km * 1000 / dy / mos.px, lo + km * 1000 / dx / mos.px)
            if r1 - r0 < 8 or c1 - c0 < 8: continue
            land, el = mos.land[r0:r1, c0:c1], mos.elev[r0:r1, c0:c1]
            rr, cc = np.mgrid[r0:r1, c0:c1]
            rn, cn = mos.rc(la, lo)
            dist = np.hypot((rr - rn) * dy, (cc - cn) * dx)
            if how == 'coast':       # the shore nearest the given point
                shore = land & ~ndi.binary_erosion(land, border_value=1)
                if not shore.any(): continue
                k = np.where(shore, dist, np.inf).argmin()
                d.update(source='the shore nearest %.4f N %.4f E in the elevation data' % (la, lo), approx=False)
            else:                    # a shore that faces south, with the most height a short way inland
                up = int(round(C.CLIFF_RISE_M / dy))
                south_sea = np.zeros_like(land); south_sea[:-3] = ~land[1:-2] & ~land[2:-1] & ~land[3:]
                rise = np.zeros_like(el); rise[up:] = el[:-up]
                cand = land & south_sea & (dist <= km * 1000)
                if not cand.any(): continue
                k = np.where(cand, rise, -1).argmax()
                d.update(source='the south-facing shore within %.0f km of %.2f N %.2f E with the most height %d m inland (%.0f m)'
                         % (km, la, lo, C.CLIFF_RISE_M, float(rise.flat[k])), approx=False)
            lat, lon = mos.latlon(rr.flat[k], cc.flat[k])
            d.update(lat=float(lat), lon=float(lon))
        else:
            la, lo = s['at']
            d.update(lat=la, lon=lo, source="the brief's coordinates; to be checked against Pleiades")
            r, c = (int(round(float(v))) for v in mos.rc(la, lo))
            if 0 <= r < mos.shape[0] and 0 <= c < mos.shape[1] and not mos.land[r, c]:
                dy, dx = mos.metres(la)
                kr, kc = int(C.SITE_SNAP_KM * 1000 / dy), int(C.SITE_SNAP_KM * 1000 / dx)
                r0, r1, c0, c1 = max(0, r - kr), min(mos.shape[0], r + kr + 1), max(0, c - kc), min(mos.shape[1], c + kc + 1)
                rr, cc = np.mgrid[r0:r1, c0:c1]
                dist = np.where(mos.land[r0:r1, c0:c1], np.hypot((rr - r) * dy, (cc - c) * dx), np.inf)
                if np.isfinite(dist.min()) and dist.min() <= C.SITE_SNAP_KM * 1000:
                    k = dist.argmin(); la2, lo2 = mos.latlon(rr.flat[k], cc.flat[k])
                    d.update(lat=float(la2), lon=float(lo2), moved_m=round(float(dist.min())), source=d['source'] + '; in the sea in the data, moved to the nearest land')
        E, N = P.forward(d['lat'], d['lon'])
        if not (rect[0] < E < rect[2] and rect[1] < N < rect[3]): continue
        d.update(E=float(E), N=float(N))
        out[sid] = d
    return out


# ---- zones -------------------------------------------------------------------------------------------------------------
class Zones:
    def __init__(self, rect, mos, sites, say=print, region=None):
        self.rect, self.sites = rect, sites
        E0, N0, E1, N1 = rect
        self.nE, self.nN = int(np.ceil((E1 - E0) / RASTER_M)), int(np.ceil((N1 - N0) / RASTER_M))
        Ec, Nc = E0 + (np.arange(self.nE) + 0.5) * RASTER_M, N0 + (np.arange(self.nN) + 0.5) * RASTER_M
        self.land = np.zeros((self.nN, self.nE), bool)           # row 0 is the south edge
        self.lat = np.zeros((self.nN, self.nE), np.float32); self.lon = np.zeros((self.nN, self.nE), np.float32)
        lod = np.log2(RASTER_M / np.mean(mos.metres(36.0)))
        for j0 in range(0, self.nN, 512):
            EE, NN = np.meshgrid(Ec, Nc[j0:j0 + 512])
            la, lo = P.inverse(EE, NN)
            self.lat[j0:j0 + 512], self.lon[j0:j0 + 512] = la, lo
            self.land[j0:j0 + 512] = mos.sample(la, lo, np.full(la.shape, lod, np.float32), 'L') >= 0.5
        self.zones = []
        pieces = ndi.label(self.land)[0]                 # every separate piece of land, numbered
        over = C.REGIONS.get(region, {}).get('zones', {})
        for z in C.ZONES:
            if 'only' in z and region not in z['only']: continue
            z = dict(z, **over.get(z['id'], {})); sh = z['shape']
            z.setdefault('max_slope_deg', C.MAX_SLOPE_DEG)
            if sh[0] == 'land':
                m = self.land
                if sh[1] is not None:                    # the land inside the box; an island the box cuts through is left out whole
                    s, w, n, e = sh[1]
                    box = (self.lat >= s) & (self.lat <= n) & (self.lon >= w) & (self.lon <= e)
                    cut = np.unique(pieces[self.land & ~box & ndi.binary_dilation(box, iterations=3)])
                    m = m & box & ~np.isin(pieces, cut)
                if not m.any(): continue
                jj, ii = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
                pad = int(np.ceil(z['blend_km'] * 1000 / RASTER_M)) + 2
                j0, j1, i0, i1 = max(0, jj[0] - pad), min(self.nN, jj[-1] + pad + 1), max(0, ii[0] - pad), min(self.nE, ii[-1] + pad + 1)
                z['dist'] = (ndi.distance_transform_edt(~m[j0:j1, i0:i1]) * RASTER_M).astype(np.float32)
                z['win'] = (j0, i0)
                z['mask'] = m
                z['bbox'] = (E0 + ii[0] * RASTER_M, N0 + jj[0] * RASTER_M, E0 + (ii[-1] + 1) * RASTER_M, N0 + (jj[-1] + 1) * RASTER_M)
            else:
                if any(isinstance(p, str) and p not in sites for p in sh[1:]): continue      # (a site outside this region)
                oe, on = outline(sh, sites)
                if oe.max() < E0 or oe.min() > E1 or on.max() < N0 or on.min() > N1: continue
                z['bbox'] = (float(oe.min()), float(on.min()), float(oe.max()), float(on.max()))
                if z.get('hero'):                        # (its land, for the similarity test)
                    EE, NN = np.meshgrid(Ec, Nc)
                    z['mask'] = self.land & (sdist(sh, EE, NN, sites) <= 0)
            self.zones.append(z)
        self.cores = [z for z in self.zones if z.get('rigid')]
        say('  zones: ' + ', '.join(f"{z['id']} 1:{z['h']}" for z in self.zones) + f'; land is {100 * self.land.mean():.1f}% of the box')

    def dist(self, z, E, N):
        """Metres outside a zone (0 or less inside)."""
        if z['shape'][0] != 'land': return sdist(z['shape'], E, N, self.sites)
        j0, i0 = z['win']
        j = (np.asarray(N) - self.rect[1]) / RASTER_M - 0.5 - j0
        i = (np.asarray(E) - self.rect[0]) / RASTER_M - 0.5 - i0
        h, w = z['dist'].shape
        far = (j < 0) | (j > h - 1) | (i < 0) | (i > w - 1)
        d = ndi.map_coordinates(z['dist'], [np.clip(j, 0, h - 1), np.clip(i, 0, w - 1)], order=1, mode='nearest')
        return np.where(far, 1e9, d)

    def influence(self, z, E, N, d=None):
        """1 inside a zone, easing to 0 at its blend distance: how much of the zone's SCALE holds here."""
        d = self.dist(z, E, N) if d is None else d
        return smooth(1 - np.maximum(d, 0) / (z['blend_km'] * 1000))

    def hold(self, z, d):
        """How much of the zone's WEIGHT holds here. Weight does not ease out with the scale: land is stiff to its
        shore and the water beside it is soft at once (W_EASE_KM), or an island's own skirt of sea would bend it; and the
        ground a core eases through is evenly soft all the way out (wreach_km), or all the squeeze would gather at the
        core's rim."""
        return smooth(1 - np.maximum(d - z.get('wreach_km', 0.0) * 1000, 0) / (C.W_EASE_KM * 1000))

    def fields(self, E, N):
        """At these points: ratio (across), vratio (up), w (weight), sea (1 in open water, 0 on a zone's own ground),
        core (which rigid core's shape the point is in, -1 for none), kcore (the strongest hold a core has here, 0..1),
        cap (the steepest the scaled ground may be, as a slope; NO_CAP where nothing limits it)."""
        E, N = np.asarray(E, float), np.asarray(N, float)
        lr = np.full(E.shape, np.log(C.SEA_RATIO)); lv = np.full(E.shape, np.log(self.zones[0]['v'] if self.zones else 3.0))
        lw = np.full(E.shape, np.log(C.W_SEA)); sea = np.ones(E.shape)
        core = np.full(E.shape, -1, np.int32); kcore = np.zeros(E.shape); kmax = np.zeros(E.shape)
        lc = np.full(E.shape, np.log(NO_CAP))
        for z in self.zones:
            d = self.dist(z, E, N)
            k = self.influence(z, E, N, d)
            kw = self.hold(z, d)
            lr += (np.log(z['h']) - lr) * k; lv += (np.log(z['v']) - lv) * k; lw += (np.log(z['w']) - lw) * kw
            lc += (np.log(NO_CAP if z['max_slope_deg'] is None else np.tan(np.radians(z['max_slope_deg']))) - lc) * k
            sea *= 1 - kw; kmax = np.maximum(kmax, k)
            if z.get('rigid'):
                core[d <= 0] = self.cores.index(z); kcore = np.maximum(kcore, k)
        # the water beside a shore, as far out as the shore's scale reaches, holds that scale a little: without it the sea
        # slides past a coast in a sliver a few metres wide
        lw = np.maximum(lw, np.log(C.W_SEA) + (np.log(C.W_SKIRT) - np.log(C.W_SEA)) * kmax)
        return dict(ratio=np.exp(lr), vratio=np.exp(lv), w=np.exp(lw), sea=sea, core=core, kcore=kcore, cap=np.exp(lc))

    def land_at(self, E, N):
        j = np.clip(((np.asarray(N) - self.rect[1]) / RASTER_M).astype(int), 0, self.nN - 1)
        i = np.clip(((np.asarray(E) - self.rect[0]) / RASTER_M).astype(int), 0, self.nE - 1)
        return self.land[j, i]
