# Pictures of a build, for a person to judge before anything else: the scales in config.py have consequences only a
# picture shows (a 1:1 core swelling a 1:10 island, a strait squeezed thin).
#   grid.png                 the real graticule and the coasts drawn through the warp; land coloured by the scale it got
#   relief.png               shaded relief of the whole game map
#   relief-<core>.png        close-ups at full detail
#   <place>-before/after.png the period edits, in real space
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
import config as C, project as P, zones as Z


def font(size=13):
    try: return ImageFont.load_default(size=size)
    except TypeError: return ImageFont.load_default()


def label(d, xy, text, size=13, fill=(20, 20, 20), halo=(255, 255, 255), anchor='la'):
    d.text(xy, text, font=font(size), fill=fill, stroke_width=2, stroke_fill=halo, anchor=anchor)


def save(im, path):
    """PNG under the size limit: full colour if it fits, else 256 colours."""
    im.save(path, optimize=True)
    if os.path.getsize(path) > C.PICTURE_MAX_BYTES:
        im.convert('RGB').quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)
    return os.path.getsize(path)


def hillshade(y, spacing, z=1.0):
    """Light from the north-west on a height grid whose rows run north to south. -> 0..1"""
    gz, gx = np.gradient(y.astype(np.float64), spacing)       # d/d(south), d/d(east)
    az, alt = np.radians(C.SUN_AZIMUTH), np.radians(C.SUN_ALTITUDE)
    lx, ln, lu = np.sin(az) * np.cos(alt), np.cos(az) * np.cos(alt), np.sin(alt)
    nx, nn = -z * gx, z * gz                                    # the ground's normal, east and north parts
    return np.clip((nx * lx + nn * ln + lu) / np.sqrt(nx * nx + nn * nn + 1), 0, 1)


def ramp(t, stops):
    """Colour along a list of (position, (r, g, b))."""
    t = np.asarray(t, float)
    xs = [s[0] for s in stops]
    return np.stack([np.interp(t, xs, [s[1][k] for s in stops]) for k in range(3)], -1)


RATIO_STOPS = [(0.0, (214, 69, 65)), (np.log(3), (235, 151, 78)), (np.log(5), (130, 190, 110)), (np.log(10), (226, 207, 160)), (np.log(30), (176, 172, 160)), (np.log(60), (120, 118, 112))]
LAND_STOPS = [(0, (172, 196, 140)), (60, (196, 205, 150)), (200, (222, 210, 160)), (450, (205, 180, 140)), (800, (190, 170, 150)), (1500, (235, 232, 226))]


def furniture(d, w, h, ppm, title=None):
    """A 5 km scale bar, a north arrow and a title on a game-space picture (ppm: pixels to a game metre)."""
    bar = C.SCALE_BAR_M * ppm
    x0, y0 = 24, h - 30
    d.rectangle([x0 - 8, y0 - 24, x0 + bar + 8, y0 + 12], fill=(255, 255, 255), outline=(40, 40, 40))
    d.line([(x0, y0), (x0 + bar, y0)], fill=(20, 20, 20), width=3)
    for k in range(6): d.line([(x0 + bar * k / 5, y0 - 5), (x0 + bar * k / 5, y0 + 1)], fill=(20, 20, 20), width=1)
    d.text((x0 + bar / 2, y0 - 8), f'{C.SCALE_BAR_M / 1000:g} km in the game', font=font(12), fill=(20, 20, 20), anchor='ms')
    ax, ay = w - 40, 70
    d.polygon([(ax, ay - 44), (ax - 11, ay), (ax, ay - 10), (ax + 11, ay)], fill=(20, 20, 20), outline=(255, 255, 255))
    label(d, (ax, ay + 4), 'N', 16, anchor='ma')
    if title: label(d, (12, 8), title, 14)


def grid(path, tab, zones, sites, mos, title='', graticule=None):
    """graticule: (thin lines every so many degrees, bold lines every so many); default 0.05 and GRATICULE_DEG."""
    fine, bold = graticule or (0.05, C.GRATICULE_DEG)
    W, D = tab.W, tab.D
    ppm = 1600.0 / max(W, D)
    w, h = int(round(W * ppm)), int(round(D * ppm))
    XX, ZZ = np.meshgrid((np.arange(w) + 0.5) / ppm, (np.arange(h) + 0.5) / ppm)
    E, N = tab.game_to_real(XX, ZZ)
    ratio = ndi.map_coordinates(tab.ratio(), [ZZ / tab.cell, XX / tab.cell], order=1, mode='nearest')
    lat, lon = P.inverse(E, N)
    lod = np.log2(np.maximum(ratio / ppm / np.mean(mos.metres(36.0)), 1))
    land = mos.sample(lat, lon, lod, 'L') >= 0.5
    sea_t = np.clip((np.log(ratio) - np.log(8)) / (np.log(60) - np.log(8)), 0, 1)[..., None]
    rgb = np.where(land[..., None], ramp(np.log(np.maximum(ratio, 1)), RATIO_STOPS), np.array([214, 232, 244]) * (1 - sea_t) + np.array([120, 160, 200]) * sea_t)
    coast = land & ~ndi.binary_erosion(land)
    rgb[coast] = rgb[coast] * 0.45
    im = Image.fromarray(rgb.astype(np.uint8)); d = ImageDraw.Draw(im)
    r = tab.fit.rect
    la0, lo0 = P.inverse(np.array([r[0], r[2]]), np.array([r[1], r[1]]))     # (the box's corners, to know which lines to draw)
    la1, lo1 = P.inverse(np.array([r[0], r[2]]), np.array([r[3], r[3]]))
    lats = np.arange(np.floor(min(la0.min(), la1.min()) / fine) * fine, la1.max() + fine, fine)
    lons = np.arange(np.floor(min(lo0.min(), lo1.min()) / fine) * fine, max(lo0.max(), lo1.max()) + fine, fine)
    step = int(round(bold / fine))
    def through(la, lo):
        Ep, Np = P.forward(la, lo)
        x, z, f = tab.real_to_game(Ep, Np)
        return x * ppm, z * ppm, f
    def stroke(x, z, f, fill, width):
        run = []
        for a, b, ok in zip(x, z, f):
            if ok: run.append((a, b))
            else:
                if len(run) > 1: d.line(run, fill=fill, width=width)
                run = []
        if len(run) > 1: d.line(run, fill=fill, width=width)
    marks = []
    for major in (False, True):
        for k, la in enumerate(lats):
            if (round(la / fine) % step == 0) != major: continue
            lo = np.linspace(lons[0], lons[-1], 1500)
            x, z, f = through(np.full(lo.shape, la), lo)
            stroke(x, z, f, (70, 70, 80) if major else (150, 160, 170), 2 if major else 1)
            if major and f.any(): marks.append((x[f][0] + 4, z[f][0] + 2, f'{la:.2f} N'))
        for k, lo in enumerate(lons):
            if (round(lo / fine) % step == 0) != major: continue
            la = np.linspace(lats[0], lats[-1], 1500)
            x, z, f = through(la, np.full(la.shape, lo))
            stroke(x, z, f, (70, 70, 80) if major else (150, 160, 170), 2 if major else 1)
            if major and f.any(): marks.append((x[f][-1] + 4, z[f][-1] + 16, f'{lo:.2f} E'))
    for z_ in zones.zones:      # the hand-drawn zones, through the warp
        o = Z.outline(z_['shape'], sites) if z_['shape'][0] != 'land' else None
        if o is None: continue
        Eo, No = np.interp(np.linspace(0, len(o[0]) - 1, 600), np.arange(len(o[0])), o[0]), np.interp(np.linspace(0, len(o[1]) - 1, 600), np.arange(len(o[1])), o[1])
        x, z, f = tab.real_to_game(Eo, No)
        stroke(x * ppm, z * ppm, f, (150, 0, 0) if z_.get('rigid') else (200, 90, 0), 3 if z_.get('rigid') else 2)
    for (x, z, text) in marks: label(d, (x, z), text, 12, fill=(50, 50, 70))
    for sid, s in sites.items():
        x, z, f = tab.real_to_game(s['E'], s['N'])
        if not f[0]: continue
        x, z = float(x[0]) * ppm, float(z[0]) * ppm
        d.ellipse([x - 3, z - 3, x + 3, z + 3], fill=(0, 0, 0), outline=(255, 255, 255))
        label(d, (x + 6, z - 7), s['name'], 13)
    # key
    kx, ky = 14, 34
    d.rectangle([kx - 6, ky - 6, kx + 250, ky + 112], fill=(255, 255, 255), outline=(40, 40, 40))
    for q, (name, rr) in enumerate((('1:1 core', 1), ('1:3 valley', 3), ('1:5 hero island', 5), ('1:10 Crete', 10), ('1:30 other land', 30))):
        d.rectangle([kx, ky + q * 17, kx + 22, ky + q * 17 + 12], fill=tuple(int(v) for v in ramp(np.log(rr), RATIO_STOPS)), outline=(60, 60, 60))
        d.text((kx + 30, ky + q * 17 - 1), name + ' (land is coloured by the scale it got)' * (q == 0), font=font(11), fill=(20, 20, 20))
    d.text((kx, ky + 88), f'grid: real lat/lon, every {fine:g} deg; bold every {bold:g}', font=font(11), fill=(20, 20, 20))
    furniture(d, w, h, ppm, title)
    return save(im, path)


def colours(y, land, spacing, z):
    sh = hillshade(y, spacing, z)
    lc = ramp(np.clip(y - C.WATER, 0, None), LAND_STOPS)
    depth = np.clip((C.WATER - y) / (C.WATER - C.DEEP), 0, 1)[..., None]
    sc = np.array([150, 205, 215]) * (1 - depth) + np.array([58, 98, 150]) * depth
    rgb = np.where(land[..., None], lc * (0.35 + 0.8 * sh[..., None]), sc * (0.88 + 0.16 * sh[..., None]))
    return np.clip(rgb, 0, 255).astype(np.uint8)


def relief(path, y, land, spacing, sites=None, origin=(0.0, 0.0), crop=None, title='', exaggerate=1.0, names=True):
    """Shaded relief of a height grid (rows north to south). crop = (x0, z0, x1, z1) in local game metres."""
    if crop:
        i0, j0, i1, j1 = (int(round(v / spacing)) for v in crop)
        i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, y.shape[1]), min(j1, y.shape[0])
    else: i0, j0, i1, j1 = 0, 0, y.shape[1], y.shape[0]
    im = Image.fromarray(colours(y[j0:j1, i0:i1], land[j0:j1, i0:i1], spacing, exaggerate)); d = ImageDraw.Draw(im)
    ppm = 1 / spacing
    if sites and names:
        for sid, s in sites.items():
            if 'lx' not in s: continue
            x, z = (s['lx'] - i0 * spacing) * ppm, (s['lz'] - j0 * spacing) * ppm
            if not (0 <= x < im.width and 0 <= z < im.height): continue
            d.ellipse([x - 3, z - 3, x + 3, z + 3], fill=(0, 0, 0), outline=(255, 255, 255))
            label(d, (x + 6, z - 7), s['name'], 13)
    furniture(d, im.width, im.height, ppm, title)
    return save(im, path)


def real_relief(path, elev, land, dy, dx, shapes, sites, corner, px, title=''):
    """Shaded relief of a window of the real data (rows north to south, `corner` = lat, lon of its first sample), with the
    edits' shapes drawn on it. Each sample is drawn a few pixels across, so the picture is about 1700 wide."""
    up = max(1, min(4, round(1700 / elev.shape[1])))
    gy, gx = np.gradient(elev.astype(np.float64)); gy /= dy; gx /= dx
    az, alt = np.radians(C.SUN_AZIMUTH), np.radians(C.SUN_ALTITUDE)
    lx, ln, lu = np.sin(az) * np.cos(alt), np.cos(az) * np.cos(alt), np.sin(alt)
    zf = 2.0
    sh = np.clip((-zf * gx * lx + zf * gy * ln + lu) / np.sqrt((zf * gx) ** 2 + (zf * gy) ** 2 + 1), 0, 1)
    rgb = np.where(land[..., None], ramp(np.clip(elev, 0, None), LAND_STOPS) * (0.35 + 0.8 * sh[..., None]), np.array([150, 190, 215.0]))
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((elev.shape[1] * up, elev.shape[0] * up), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for shape, op in shapes:
        o = Z.outline(shape, sites, 240)
        la, lo = P.inverse(o[0], o[1])
        pts = [((b - corner[1]) * px * up + up / 2, (corner[0] - a) * px * up + up / 2) for a, b in zip(la, lo)]
        d.line(pts + pts[:1], fill={'inpaint': (255, 220, 0), 'to_sea': (0, 235, 255), 'drain': (255, 90, 200)}[op], width=2)
    bar = 1000 / dx * up
    d.rectangle([14, im.height - 44, 30 + bar, im.height - 10], fill=(255, 255, 255), outline=(40, 40, 40))
    d.line([(22, im.height - 20), (22 + bar, im.height - 20)], fill=(20, 20, 20), width=3)
    d.text((22 + bar / 2, im.height - 26), '1 km on the ground', font=font(12), fill=(20, 20, 20), anchor='ms')
    label(d, (12, 8), title, 14)
    return save(im, path)
