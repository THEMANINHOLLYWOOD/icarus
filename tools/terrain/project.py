# Latitude and longitude to a flat plane and back: Lambert conformal conic on the WGS84 ellipsoid, two standard parallels
# (config.LCC_*). Metres east (E) and north (N) of the origin; north is up along the central meridian. Shapes keep their
# angles everywhere; lengths are true on the two parallels and off by about a tenth of a percent at worst over Greece.
# Also the true distance between two points on the ellipsoid (Vincenty), which the tests measure the game against.
#   python3 tools/terrain/project.py      runs the checks in config.PROJ_CHECKS
import numpy as np
import config as C

_e = np.sqrt(C.WGS84_F * (2 - C.WGS84_F))
_m = lambda p: np.cos(p) / np.sqrt(1 - (_e * np.sin(p)) ** 2)
_t = lambda p: np.tan(np.pi / 4 - p / 2) / ((1 - _e * np.sin(p)) / (1 + _e * np.sin(p))) ** (_e / 2)
_p1, _p2, _p0, _l0 = (np.radians(v) for v in (C.LCC_LAT1, C.LCC_LAT2, C.LCC_LAT0, C.LCC_LON0))
LCC_N = float((np.log(_m(_p1)) - np.log(_m(_p2))) / (np.log(_t(_p1)) - np.log(_t(_p2))))
LCC_F = float(_m(_p1) / (LCC_N * _t(_p1) ** LCC_N))
LCC_RHO0 = float(C.WGS84_A * LCC_F * _t(_p0) ** LCC_N)


def forward(lat, lon):
    """degrees -> (E, N) metres."""
    p, l = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    rho = C.WGS84_A * LCC_F * _t(p) ** LCC_N
    th = LCC_N * (l - _l0)
    return rho * np.sin(th), LCC_RHO0 - rho * np.cos(th)


def inverse(E, N):
    """(E, N) metres -> (lat, lon) degrees."""
    E, N = np.asarray(E, float), np.asarray(N, float)
    rho = np.hypot(E, LCC_RHO0 - N)
    t = (rho / (C.WGS84_A * LCC_F)) ** (1 / LCC_N)
    p = np.pi / 2 - 2 * np.arctan(t)
    for _ in range(6):   # (converges to a hundredth of a millimetre in four)
        p = np.pi / 2 - 2 * np.arctan(t * ((1 - _e * np.sin(p)) / (1 + _e * np.sin(p))) ** (_e / 2))
    return np.degrees(p), np.degrees(np.arctan2(E, LCC_RHO0 - N) / LCC_N + _l0)


def k(lat):
    """How much longer a short line is on the plane than on the ground, at this latitude."""
    p = np.radians(np.asarray(lat, float))
    return (C.WGS84_A * LCC_F * _t(p) ** LCC_N) * LCC_N / (C.WGS84_A * _m(p))


def geodesic(lat1, lon1, lat2, lon2):
    """Metres along the ellipsoid, and the bearing at the start in degrees east of north (Vincenty's inverse)."""
    a, f = C.WGS84_A, C.WGS84_F; b = a * (1 - f)
    p1, p2 = np.radians(np.asarray(lat1, float)), np.radians(np.asarray(lat2, float))
    L = np.radians(np.asarray(lon2, float) - np.asarray(lon1, float))
    U1, U2 = np.arctan((1 - f) * np.tan(p1)), np.arctan((1 - f) * np.tan(p2))
    s1, c1, s2, c2 = np.sin(U1), np.cos(U1), np.sin(U2), np.cos(U2)
    lam = L + np.zeros_like(p1 + p2)
    for _ in range(40):
        sl, cl = np.sin(lam), np.cos(lam)
        ss = np.hypot(c2 * sl, c1 * s2 - s1 * c2 * cl)
        cs = s1 * s2 + c1 * c2 * cl
        sig = np.arctan2(ss, cs)
        sa = c1 * c2 * sl / np.where(ss == 0, 1, ss)
        ca2 = 1 - sa ** 2
        c2m = cs - 2 * s1 * s2 / np.where(ca2 == 0, 1, ca2)
        Cc = f / 16 * ca2 * (4 + f * (4 - 3 * ca2))
        lam = L + (1 - Cc) * f * sa * (sig + Cc * ss * (c2m + Cc * cs * (-1 + 2 * c2m ** 2)))
    u2 = ca2 * (a * a - b * b) / (b * b)
    A = 1 + u2 / 16384 * (4096 + u2 * (-768 + u2 * (320 - 175 * u2)))
    B = u2 / 1024 * (256 + u2 * (-128 + u2 * (74 - 47 * u2)))
    ds = B * ss * (c2m + B / 4 * (cs * (-1 + 2 * c2m ** 2) - B / 6 * c2m * (-3 + 4 * ss ** 2) * (-3 + 4 * c2m ** 2)))
    az = np.degrees(np.arctan2(c2 * np.sin(lam), c1 * s2 - s1 * c2 * np.cos(lam))) % 360
    return b * A * (sig - ds), az


def box_rect(box):
    """The real rectangle (E0, N0, E1, N1) of a box in degrees: its west and east edges through the middle latitude, its
    south and north edges where they cross the central meridian (so it never reaches past the box's parallels, which
    curve north away from that meridian). With trim, the west and east edges are through the box's north corners
    instead, where its meridians are closest together, so the rectangle stays between them all the way down."""
    mid = box['north'] if box.get('trim') else (box['south'] + box['north']) / 2
    E0, E1 = forward(mid, box['west'])[0], forward(mid, box['east'])[0]
    N0, N1 = forward(box['south'], C.LCC_LON0)[1], forward(box['north'], C.LCC_LON0)[1]
    return float(E0), float(N0), float(E1), float(N1)


def describe():
    """What the manifest says about the plane, with the derived numbers a reader needs to go back and forth."""
    return dict(type='lambert conformal conic', ellipsoid='WGS84', a=C.WGS84_A, f=C.WGS84_F, e=float(_e), lat1=C.LCC_LAT1, lat2=C.LCC_LAT2,
                lat0=C.LCC_LAT0, lon0=C.LCC_LON0, n=LCC_N, F=LCC_F, rho0=LCC_RHO0,
                note='E = rho sin(n (lon - lon0)), N = rho0 - rho cos(n (lon - lon0)), rho = a F t(lat)^n, '
                     't = tan(pi/4 - lat/2) / ((1 - e sin lat) / (1 + e sin lat))^(e/2); metres, N up')


def check(say=print):
    ok = True
    for (a, b, km) in C.PROJ_CHECKS:
        (Ea, Na), (Eb, Nb) = forward(*a), forward(*b)
        plane = float(np.hypot(Eb - Ea, Nb - Na)) / 1000
        geo = float(geodesic(a[0], a[1], b[0], b[1])[0]) / 1000
        la, lo = inverse(Ea, Na)
        good = abs(plane / geo - 1) <= C.PROJ_TOL and abs(plane - km) <= C.PROJ_DOC_KM and abs(la - a[0]) < 1e-9 and abs(lo - a[1]) < 1e-9
        ok &= good
        say(f"  projection {a} -> {b}: plane {plane:.2f} km, ellipsoid {geo:.2f} km ({100 * (plane / geo - 1):+.3f}%, limit "
            f"{100 * C.PROJ_TOL:.2f}%), the doc's {km:.0f} km ({plane - km:+.2f} km)  {'pass' if good else 'FAIL'}")
    return ok


if __name__ == '__main__':
    import sys
    sys.exit(0 if check() else 1)
