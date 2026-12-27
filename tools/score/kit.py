# The instruments the new world's score is made of: everything here is worked out from numbers, nothing is a library sound.
# (the only recording is the owner's own song, music/icarus-theme.mp3, cut up, slowed, or turned round)
#   /usr/bin/python3 tools/score/render.py …      numpy 2.0, scipy 1.13, ffmpeg. See render.py for how it is run.
# The recipes and where they come from: docs/research/2026-12-26-score.md, part 4.
import os, subprocess, tempfile, hashlib
import numpy as np
from scipy.signal import lfilter, butter, sosfilt, resample_poly, fftconvolve
from scipy.ndimage import uniform_filter1d, minimum_filter1d
np.seterr(all='ignore')   # (this Mac's numpy cries wolf over every matrix product)

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
TMP = os.environ.get('SCORE_TMP') or os.path.join(tempfile.gettempdir(), 'icarus-score'); os.makedirs(TMP, exist_ok=True)
A4 = 440 * 2 ** (1.4 / 1200)          # the song's own tuning
def hz(m): return A4 * 2 ** ((np.asarray(m, float) - 69) / 12)
D1, D2, D3, D4, D5 = 26, 38, 50, 62, 74
F32 = np.float32
def db(x): return 10 ** (x / 20)
def clamp(x, a=0., b=1.): return min(b, max(a, x))

# ── the song: 122.0 a minute in four, its plucked figure 3 3 3 3 4 sixteenths, its bass D C G D (two bars each), and the tune
#    of its climax (182.5 s): D C A · F G F D · C D A G D. The theme is the end of it: a step, a stand, a leap of a fifth
#    that wavers, a turn, a fall. Short long long short long: the dochmiac, which Greek tragedy kept for the worst moments
BPM = 122.0; BEAT = 60 / BPM; S16 = BEAT / 4; E8 = BEAT / 2; BAR = BEAT * 4
TH = [-2, 0, 7, 5, 0]; TD = [1, 3, 4, 1, 6]
UP = [2, 0, -7, -5, 0]                # upside down
FULL = [(0, 1.5, 0), (1.5, 1.5, -2), (3, 4, -5), (7, 1, 3), (8, 1.5, 5), (9.5, 1.5, 3), (11, 4, 0), (15, 1, -2), (16, 3, 0), (19, 4, 7), (23, 1, 5), (24, 6, 0)]
BASS = [0, -2, -7, 0]                 # D C G D
FALL = [0, -2, -3, -7]                # D C B G: the build before it
GROOVE = [0, 3, 6, 9, 12]             # of sixteen
DOCH = [0, 1, 3, 5, 6]                # of eight: the theme as a drum
ENH, CHR, DIA = [0, .63, 1.12, 4.98, 7.02, 7.65, 8.14, 12], [0, .63, 2.04, 4.98, 7.02, 7.65, 9.06, 12], [0, .63, 2.94, 4.98, 7.02, 7.65, 9.96, 12]

def seed(*a): return int(hashlib.md5(repr(a).encode()).hexdigest()[:8], 16)
def rg(*a): return np.random.default_rng(seed(*a))
def cached(fn):   # (kept on disk: a gong takes seconds to work out and is struck many times)
    def w(*a, **k):
        p = os.path.join(TMP, 'bank', fn.__name__ + '-' + hashlib.md5(repr((a, sorted(k.items()))).encode()).hexdigest()[:16] + '.npy')
        if os.path.exists(p):
            try: return np.load(p)
            except Exception: pass
        y = fn(*a, **k).astype(F32); os.makedirs(os.path.dirname(p), exist_ok=True); q = p + '.%d.npy' % os.getpid(); np.save(q, y); os.replace(q, p); return y
    return w

# ── small tools
def T(s): return np.arange(int(round(s * SR))) / SR
def sos(kind, f, o=2): return butter(o, np.asarray(f) / (SR / 2) if np.ndim(f) else f / (SR / 2), kind, output='sos')
def lp(x, f, o=2): return sosfilt(sos('low', f, o), x, axis=0)
def hp(x, f, o=2): return sosfilt(sos('high', f, o), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(sos('band', [a, b], o), x, axis=0)
def reso(x, f, bw):   # one resonance, 0 dB at its top
    r = np.exp(-np.pi * bw / SR); th = 2 * np.pi * f / SR; g = (1 - r) * np.sqrt(1 - 2 * r * np.cos(2 * th) + r * r); return lfilter([g], [1, -2 * r * np.cos(th), r * r], x, axis=0)
def peak(x, f, q, gdb):   # a bell curve
    A = 10 ** (gdb / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w); return lfilter(np.array([1 + al * A, -2 * c, 1 - al * A]) / (1 + al / A), [1, -2 * c / (1 + al / A), (1 - al / A) / (1 + al / A)], x, axis=0)
def env(t, pts):   # straight lines between (seconds, level)
    p = np.array(pts, float); return np.interp(t, p[:, 0], p[:, 1])
def smooth(x, secs):
    n = max(1, int(secs * SR / 2)); x = np.asarray(x, float)
    for _ in range(3): x = uniform_filter1d(x, n, mode='nearest')
    return x
def cosfade(n, up=True): k = 0.5 - 0.5 * np.cos(np.pi * (np.arange(n) + 0.5) / n); return k if up else k[::-1]
def edges(y, a=0.002, b=0.01):
    y = np.array(y, F32); na, nb = max(1, int(a * SR)), max(1, int(b * SR)); w = cosfade(na)[:len(y)]; v = cosfade(nb, False)[-len(y):]
    if y.ndim == 2: w = w[:, None]; v = v[:, None]
    y[:len(w)] *= w; y[-len(v):] *= v; return y
def norm(y, p=1.0): return (y * (p / (np.abs(y).max() + 1e-12))).astype(F32)
def pan2(y, p):   # equal power, with the far ear a hair late
    if y.ndim == 2: return y
    a = (clamp(p, -1, 1) + 1) * np.pi / 4; d = int(abs(p) * 0.00035 * SR); L, R = y * np.cos(a), y * np.sin(a); z = np.zeros(d, y.dtype)
    if d: (L, R) = (np.r_[z, L], np.r_[R, z]) if p > 0 else (np.r_[L, z], np.r_[z, R])
    return np.stack([L, R], 1)
def shift(y, r):   # played faster or slower
    if abs(r - 1) < 1e-5: return y
    n = int(len(y) / r); q = np.arange(n) * r; f = lambda c: np.interp(q, np.arange(len(c)), c); return (f(y) if y.ndim == 1 else np.stack([f(y[:, 0]), f(y[:, 1])], 1)).astype(F32)

class Can:
    """What a layer is laid out on: seconds long, going round (what rings past the end is heard at the start) or not."""
    def __init__(s, secs, loop=True, ch=2): s.n = int(round(secs * SR)); s.secs = s.n / SR; s.loop = loop; s.ch = ch; s.x = np.zeros((s.n, ch), F32)
    def add(s, t, y, g=1., pan=0.):
        y = np.asarray(y); i = int(round(t * SR))
        if s.ch == 1: y = (y if y.ndim == 1 else y.mean(1) * 1.2)[:, None]
        else: y = pan2(y, pan)
        if s.loop:
            i %= s.n; k = 0
            while k < len(y): m = min(len(y) - k, s.n - i); s.x[i:i + m] += (y[k:k + m] * g).astype(F32); k += m; i = 0
        else:
            a = max(0, -i); i += a; m = min(len(y) - a, s.n - i)
            if m > 0: s.x[i:i + m] += (y[a:a + m] * g).astype(F32)
        return s
    def mix(s, o, g=1.): s.x += (o.x if o.ch == s.ch else o.x.mean(1, keepdims=True) if s.ch == 1 else np.repeat(o.x, 2, 1)) * F32(g); return s
def around(x, fn, loop=True, pre=3.0):   # a filter with a memory, over something that goes round: it is run in on the end of it first
    if not loop: return fn(x).astype(F32)
    p = min(len(x), int(pre * SR)); return fn(np.concatenate([x[-p:], x])).astype(F32)[p:]

# ── rooms. Noise in bands, each dying at its own rate, the middle longest; a few first returns; nothing under 120 Hz
ROOMS = {  # seconds to die (middle), pre-delay, how dark, first returns (from, to, how many, level), a late slap (when, level)
    'olympus': (3.0, .024, 1.0, (.012, .09, 9, .5), None), 'field': (1.2, .012, .8, (.008, .05, 6, .5), (.36, .22)), 'tartarus': (7.0, .09, .45, (.05, .21, 7, .35), None),
    'sea': (2.4, .03, .6, (.02, .1, 5, .3), (.62, .1)), 'forge': (1.5, .006, 1.1, (.004, .045, 14, .8), None), 'street': (.9, .005, .9, (.005, .06, 12, .9), (.15, .2)),
    'wood': (.55, .003, .6, (.003, .03, 10, .6), (.27, .08)), 'room': (.7, .004, .8, (.004, .035, 10, .7), None), 'court': (1.0, .008, .9, (.007, .06, 9, .7), None), 'cave': (3.6, .035, .55, (.02, .14, 9, .6), (.42, .12)), 'close': (.25, .001, .7, (.001, .012, 8, .7), None)}
_ir = {}
def ir(name):
    if name in _ir: return _ir[name]
    Tm, pre, dark, (e0, e1, en, eg), slap = ROOMS[name]; r = rg('room', name); n = int((Tm * 1.15 + .05) * SR); t = np.arange(n) / SR; h = np.zeros((n, 2))
    for lo, hi, k, g in [(90, 250, .85, .8), (250, 500, 1.0, 1), (500, 1000, 1.0, 1), (1000, 2000, .9, .9), (2000, 4000, .72, .75 * dark ** .5), (4000, 7500, .5, .5 * dark), (7500, 14000, .3, .25 * dark ** 2)]:
        h += sosfilt(sos('band', [lo, hi]), r.standard_normal((n, 2)), axis=0) * (10 ** (-3 * t / (Tm * k)))[:, None] * g
    h *= np.minimum(1, t / max(.004, Tm * .012))[:, None]; h /= np.sqrt((h ** 2).sum(0).mean())
    for k in range(en):
        at = int((e0 + (e1 - e0) * (k / en) ** 1.3 + r.uniform(0, .004)) * SR); b = sosfilt(sos('band', [200, 5200 * max(.4, dark)]), np.r_[r.standard_normal(40) * np.hanning(40), np.zeros(200)]); b /= np.sqrt((b ** 2).sum()); w = r.uniform(.2, 1, 2); h[at:at + 240] += b[:, None] * w / np.linalg.norm(w) * eg * .35 * (1 - k / en * .6)
    if slap:
        at = int(slap[0] * SR); b = sosfilt(sos('band', [180, 1500]), r.standard_normal((int(.06 * SR), 2)) * np.hanning(int(.06 * SR))[:, None], axis=0); b /= np.sqrt((b ** 2).sum(0).mean()); m = min(len(b), n - at); h[at:at + m] += b[:m] * slap[1]
    h = np.concatenate([np.zeros((int(pre * SR), 2)), h]); _ir[name] = h.astype(F32); return _ir[name]
def hall(x, name, wet=.3, loop=True, dry=1.):
    if wet <= 0: return x
    h = ir(name); ch = x.shape[1]; s = around(x, lambda v: hp(v, 120), loop); h1 = h if ch == 2 else h.mean(1, keepdims=True) * 1.41
    y = np.stack([fftconvolve(s[:, c], h1[:, c]) for c in range(ch)], 1).astype(F32); n = len(x); o = y[:n].copy()
    if loop:
        k = n
        while k < len(y): m = min(n, len(y) - k); o[:m] += y[k:k + m]; k += n
    return (x * F32(dry) + o * F32(wet)).astype(F32)

# ── tape: bent a little, dulled a little, and drifting a few cents (a whole number of drifts in a loop, so it goes round)
def tape(x, drive=1.2, loop=True, cents=3., top=12000, wob=.7):
    n = len(x); secs = n / SR
    if cents:
        t = np.arange(n) / SR; k = max(1, round(wob * secs)); k2 = max(1, round(wob * .23 * secs)); dt = (cents / 1200 * np.log(2)) * secs / (2 * np.pi) * (np.sin(2 * np.pi * k * t / secs) / k * .7 + np.sin(2 * np.pi * k2 * t / secs + 1) / k2 * .5) * SR
        dt -= dt[0]; q = np.arange(n) + dt; x = np.stack([np.interp(q, np.arange(n), x[:, c], period=n if loop else None) for c in range(x.shape[1])], 1)
    if drive: y = around(x, lambda v: resample_poly(np.tanh(drive * resample_poly(v, 2, 1, axis=0) + .1) - np.tanh(.1), 1, 2, axis=0), loop, .5)[:n] / drive
    else: y = x
    return around(y, lambda v: lp(v, top, 1), loop, .2).astype(F32)

# ── bronze ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
# Struck, the low modes speak at once and only die; the high ones are fed by them and build for as long as a second, and by
# the square of the blow: so a soft stroke stays dark, and a hard one blooms.
RAMP = np.arange(24) / 24
@cached
def gong(f0=62., v=.7, kind='tam', take=0, secs=0., bright=1.):
    r = rg('gong', round(f0, 2), kind); q = rg('strike', round(f0, 2), kind, take, round(v, 2))   # (r: this gong, always the same metal; q: this blow)
    if kind == 'tam': low = np.r_[1, np.sort(r.uniform(1.25, 4.3, 7))]; la = np.r_[1, r.uniform(.45, .95, 7)]; n, top, dk = 230, 8200, 1.
    elif kind == 'boss': low = np.array([1, 2.0, 2.73, 3.01, 3.86, 4.9, 5.55, 6.8]); la = np.array([1, .62, .2, .3, .14, .16, .08, .07]); n, top, dk = 90, 6500, .8
    elif kind == 'shield': low = np.r_[1, np.sort(r.uniform(1.18, 5.2, 11))]; la = np.r_[.9, r.uniform(.4, 1, 11)]; n, top, dk = 150, 7800, .17
    elif kind == 'plate': low = np.r_[1, np.sort(r.uniform(1.1, 7, 14))]; la = np.r_[.8, r.uniform(.5, 1, 14)]; n, top, dk = 260, 7000, .75
    else: low = np.array([1, 2.71, 5.15, 7.4]); la = np.array([1, .5, .22, .08]); n, top, dk = 0, 9000, 1.7   # 'kymb': small thick cymbals, a pair of them, never quite one note
    S = secs or {'tam': 11., 'boss': 8., 'shield': 2.6, 'plate': 7., 'kymb': 6.}[kind]; t = T(S); y = np.zeros((len(t), 2)); tw = t + .0065 * v * 1.2 * (1 - np.exp(-t / 1.2)) * (0 if kind == 'kymb' else 1)
    def mode(f, a, rise, d, p, k):
        m = min(len(t), int(min(S, 5.5 * d) * SR)) // 24 * 24; u = np.arange(m // 24 + 1) * 24 / SR; e = (1 - np.exp(-u / rise)) ** k * np.exp(-u / d) * (1 + .16 * np.sin(2 * np.pi * r.uniform(.15, .9) * u + q.uniform(0, 6.3))) * a; e = (e[:-1, None] + (e[1:] - e[:-1])[:, None] * RAMP).ravel()
        s = np.sin(2 * np.pi * f * tw[:m] + q.uniform(0, 6.3)) * e; c = (p + 1) * np.pi / 4; y[:m, 0] += s * np.cos(c); y[:m, 1] += s * np.sin(c)
    for f, a in zip(low * f0, la):
        d = 9 * (max(f, 40) / 100) ** -.45 * dk * r.uniform(.8, 1.15); a = a * q.uniform(.75, 1.2) * (np.exp(-(f / (900 + 5200 * v)) ** 2) if kind != 'kymb' else 1)
        for s in (-1, 1): mode(f * (1 + s * r.uniform(.0006, .0032)), a * .55, .004, d, clamp(s * r.uniform(.1, .5), -1, 1), 1)   # (every mode is two, a hair apart: it beats)
    if v > .7 and kind in ('tam', 'plate'):
        for f in low[:2] * f0: mode(f / 2 if f > 70 else f, .3 * (v - .7) / .3, .25, 3.4, 0, 2)
    fs = np.sort(np.exp(r.uniform(np.log(max(280, f0 * 3.2)), np.log(top), n))) if n else []
    for f in fs:
        a = 1.6 * bright * v ** 2 * (f / 300) ** -.62 / np.sqrt(max(n, 60) / 60) * r.uniform(.4, 1.3) * q.uniform(.7, 1.25)
        mode(f, a, (.12 + .9 * (1 - np.exp(-(f - 300) / 2500))) * (dk if dk < .5 else 1), 9 * (f / 100) ** -.45 * dk, r.uniform(-.85, .85), 2)
    k = int(.012 * SR); c = q.standard_normal(k) * np.exp(-np.arange(k) / (.0018 * SR)); c = lp(c, 700 + 5200 * v * v + (2500 if kind == 'shield' else 0)); y[:k] += c[:, None] * (.35 if kind == 'shield' else .12 if kind != 'kymb' else .04) * v
    return edges(norm(y, .9), .0004, .05)
def soft(f0=62., take=0, top=900., kind='tam'):   # struck so gently it hardly speaks, with the ear against it
    y = gong(f0, .15, kind, take); return norm(lp(y, top, 1), .9)
def rev(y, a=.03): return edges(np.array(y[::-1]), a, .004)
@cached
def bowed_bronze(f=440., secs=6., take=0, parts=(1, 2.02, 2.93, 4.1, 5.4)):   # a bow drawn up the edge of a plate: one mode takes hold, then another
    r = rg('bbr', f, take); t = T(secs); y = np.zeros((len(t), 2))
    for i, k in enumerate(parts):
        c = r.uniform(.3, .75); e = np.clip((t / secs) / c, 0, 1) ** (1.5 + i * .6) * np.clip((1 - t / secs) / (1 - c), 0, 1) ** 1.2; w = 1 + .22 * np.interp(t, np.arange(0, secs + 1, .09), r.standard_normal(len(np.arange(0, secs + 1, .09))))
        for s in (-1, 1): p = clamp(s * r.uniform(.1, .7), -1, 1); z = np.sin(2 * np.pi * f * k * (1 + s * r.uniform(.0004, .0016)) * t + r.uniform(0, 6)) * e * w * (.62 ** i); y += np.stack([z * (1 - p), z * (1 + p)], 1) * .5
    y += bp(r.standard_normal((len(t), 2)), f * .95, min(9000, f * 3)) * (np.sin(np.pi * t / secs) ** 2)[:, None] * .05; return edges(norm(y, .9), .05, .2)

# ── skins, wood, stone, iron ──────────────────────────────────────────────────────────────────────────────────────────────
SKIN = np.array([1, 1.593, 2.136, 2.295, 2.653, 2.917, 3.155, 3.5, 3.599, 4.06, 4.15, 4.6, 4.9]); SM = np.array([0, 1, 2, 0, 3, 1, 4, 2, 0, 5, 3, 1, 6])
def drum(f0=52., v=.8, ring=.9, r=None, pair=1.135, hard=.4, slap=.25, drop=.15, edge=.2, body=1.):
    r = r or rg('d', f0, v); S = min(3.5, ring * 3.2 + .1); t = T(S); y = np.zeros(len(t)); tw = t + drop * v * .04 * (1 - np.exp(-t / .04)); pos = clamp(edge + r.normal(0, .07), .02, .95); fc = f0 * (3.2 + 9 * hard + 7 * v * hard + 3 * v)
    for i, (k, m) in enumerate(zip(SKIN, SM)):
        a = (1 - .55 * pos if m == 0 else pos ** min(m, 3) * 1.25 + .03) * np.exp(-(f0 * k / fc) ** 2) * r.uniform(.75, 1.2); d = ring * .42 * k ** -1.25 * r.uniform(.85, 1.15)
        for s, g in ((1, 1), (pair, .55 if ring < .7 else .3)) if i < 4 else ((1, 1),): u = min(len(t), int(7 * d * SR)); y[:u] += a * g * np.sin(2 * np.pi * f0 * k * s * tw[:u] * r.uniform(.997, 1.003)) * np.exp(-t[:u] / d)
    n = int(.09 * SR); w = r.standard_normal(n); c = lp(w, 240 + 900 * v) * np.exp(-np.arange(n) / (.011 * SR)) * 2.2 * body; s = bp(w[::-1], 900, 2600 + 1800 * v) * np.exp(-np.arange(n) / (.006 * SR)) * slap * 2.5 * v; y[:n] += (c + s) * .8
    return edges(np.tanh(y / (np.abs(y).max() + 1e-9) * (1 + .7 * v)) * v ** 1.15 * .9, .0006 + .0022 * (1 - clamp(hard)), .03)
def war(v=.8, size=0, r=None): return drum([52., 66., 84.][size] * (r.uniform(.985, 1.015) if r is not None else 1), v, [1.15, .9, .6][size], r, 1.135, .35, .18, .15, .22)
def tymp(kind='doum', v=.7, r=None, f0=124.):   # the frame drum of Dionysos and Cybele: open, edge, and the hand laid flat
    if kind == 'doum': return drum(f0, v, .34, r, 1.12, .5, .35, .06, .12)
    if kind == 'tek': return drum(f0 * 1.0, v, .12, r, 1.12, 1.6, 1.3, .02, .9) * .8
    return drum(f0 * .9, v, .05, r, 1.1, .9, 1.1, .05, .4) * .75
def ring_mod(fs, ds, amps, secs, r, click=.3, top=5000, cl=.0015):   # a struck solid: a few modes and the knock itself
    t = T(secs); y = np.zeros(len(t))
    for f, d, a in zip(fs, ds, amps): y += a * np.sin(2 * np.pi * f * r.uniform(.994, 1.006) * t + r.uniform(0, 1)) * np.exp(-t / d) * r.uniform(.8, 1.2)
    n = int(.02 * SR); y[:n] += lp(r.standard_normal(n), top) * np.exp(-np.arange(n) / (cl * SR)) * click; return edges(y, .0003, .01)
def krot(v=.7, r=None, bronze=False):   # krotala: two halves of split cane, never quite together
    y = np.zeros(int(.22 * SR))
    for k in range(2):
        f = r.uniform(1150, 1400) * (1.12 if k else 1); z = ring_mod([f, f * 2.3, f * 3.9], [.016, .009, .005] if not bronze else [.09, .06, .03], [1, .5, .25], .2, r, .5, 6500, .0008); i = int(k * r.uniform(.003, .011) * SR); m = min(len(z), len(y) - i); y[i:i + m] += z[:m] * (.8 if k else 1)
    return (y * v * .6).astype(F32)
def wood(f=420., v=.7, r=None): return (ring_mod([f, f * 2.57, f * 4.6], [.05, .022, .012], [1, .45, .2], .3, r, .4, 3500) * v * .7).astype(F32)
def stone(v=.7, r=None, f=700.): return (ring_mod([f * r.uniform(.8, 1.25), f * 2.1 * r.uniform(.9, 1.1), f * 3.7], [.022, .012, .006], [1, .7, .4], .12, r, 1., 4200, .003) * v * .6).astype(F32)
def anvil(f=520., v=.8, r=None, ring=1.): f1 = np.array([1, 2.76, 5.4, 8.93]) * f; return (ring_mod(np.r_[f1, f1[:2] * 1.004], np.r_[1.1, .7, .35, .15, 1., .6] * .7 * ring, np.r_[.8, .7, .4 * v, .2 * v, .5, .4], 2.4 * ring, r, .35, 6500, .0012) * v * .4).astype(F32)
def stomp(v=.8, r=None, men=14, spread=.017):   # so many men putting a foot down, not one of them quite with the next
    y = np.zeros(int(.6 * SR))
    for k in range(men):
        i = int(max(0, r.normal(.045, spread)) * SR); t = T(.3); f = r.uniform(58, 105); z = np.sin(2 * np.pi * f * (t + .012 * (1 - np.exp(-t / .02)))) * np.exp(-t / r.uniform(.03, .055)); n = int(.07 * SR); z[:n] += lp(r.standard_normal(n), r.uniform(260, 620)) * np.exp(-np.arange(n) / (.014 * SR)) * 1.6; y[i:i + len(z)] += z * r.uniform(.5, 1)
    return edges(np.tanh(y / men * 3.2) * v, .001, .05)
def rattle(secs=1., rate=48., r=None, a=.3):   # a dry tail shaken
    y = np.zeros(int(secs * SR) + 2400); t = 0.
    while t < secs: k = np.sin(np.pi * t / secs) ** a; f = r.uniform(2300, 3900); n = 260; i = int(t * SR); y[i:i + n] += np.sin(2 * np.pi * f * np.arange(n) / SR) * np.exp(-np.arange(n) / 55) * k * r.uniform(.4, 1); t += r.normal(1, .12) / rate
    return edges(y * .5, .01, .02)
def sub(f=36.7, v=.8, secs=1.2, r=None): t = T(secs); return edges(np.sin(2 * np.pi * f * (t + .02 * (1 - np.exp(-t / .03)))) * np.exp(-t / (secs * .32)) * v * .9, .004, .05)
def creak(secs=1.4, f=90., r=None):   # rope and timber taking a load: small slips, quicker and quicker, through a body
    y = np.zeros(int(secs * SR) + 400); t = 0.
    while t < secs - .01: u = t / secs; i = int(t * SR); y[i:i + 60] += np.hanning(60) * r.uniform(.4, 1) * np.sin(np.pi * u) ** .4; t += r.uniform(.6, 1.3) / (f * (.35 + .9 * u))
    return norm(edges(hp(sum(reso(y, f0, bw) * g for f0, bw, g in [(310, 50, 1), (540, 60, .8), (870, 90, .6), (1450, 160, .3)]), 170), .01, .03), .8)

# ── strings ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
STR = {  # how the loop dulls it (S), where it is plucked, seconds to die at 110 Hz, how bright the hand, the body it is on, strings to a note
    'lyre': (.35, .18, 3.2, .55, ((430, 9), (560, 12), (690, 14), (810, 18), (1250, 9)), 1), 'low': (.4, .22, 4.5, .4, ((120, 6), (210, 8), (380, 9), (560, 12)), 1), 'harp': (.3, .3, 4.2, .45, ((180, 5), (300, 7), (470, 8)), 1),
    'lute': (.3, .12, 1.6, .7, ((230, 6), (420, 9), (900, 9), (1700, 7)), 2), 'steel': (.12, .09, 3.6, .9, ((260, 5), (640, 7), (1900, 6), (3100, 6)), 2), 'skin': (.38, .1, .8, .85, ((300, 4), (640, 6), (1300, 6)), 1), 'dulc': (.1, .11, 3.0, .85, ((330, 4), (900, 5), (2100, 5)), 3), 'jaw': (.02, .5, 1., 1, ((800, 8),), 1)}
@cached
def pluck(f=147., kind='lyre', v=.7, take=0, secs=0.):
    S, beta, t60, hand, body, course = STR[kind]; r = rg('pluck', kind, take, round(f, 1)); T6 = t60 * (110 / f) ** .42; n = int((secs or min(5.5, T6 * 1.1 + .2)) * SR); y = np.zeros(n)
    for c in range(course):
        fc = f * 2 ** ((r.uniform(-4, 4) if course > 1 else r.uniform(-1.5, 1.5)) / 1200); P = SR / fc - S; N = int(P) - 1; d = P - N; L = np.array([-(d - 1) * (d - 2) * (d - 3) / 6, d * (d - 2) * (d - 3) / 2, -d * (d - 1) * (d - 3) / 2, d * (d - 1) * (d - 2) / 6])
        b = np.convolve(L, [1 - S, S]) * 10 ** (-3 / (fc * T6)); a = np.zeros(N + len(b)); a[0] = 1; a[N:N + len(b)] -= b
        m = int(P); x = np.zeros(n); e = r.standard_normal(m); e = lfilter([1 - .55], [1, -.55], e); e = lp(np.r_[e, np.zeros(64)], 700 + (hand * 7000 + 2500) * v ** 1.3, 1); x[:len(e)] = e - e.mean(); k = max(1, int(beta * r.uniform(.85, 1.15) * P)); x[k:] -= x[:-k].copy() * .92; i = int(c * r.uniform(.002, .006) * SR); z = lfilter([1], a, x); y[i:] += z[:n - i] if i else z
    w = sum(reso(y, bf * r.uniform(.98, 1.02), bf / q) for bf, q in body); y = y * .55 + w * .9; nk = int(.012 * SR); y[:nk] += bp(r.standard_normal(nk), 700, 3200) * np.exp(-np.arange(nk) / (.002 * SR)) * .25 * hand * v * np.abs(y).max()
    return edges(norm(hp(y, 45), .9) * v, .0004, .12)

def drift(r, n, step, sd): k = np.arange(0, n / SR + step * 2, step); return np.interp(np.arange(n) / SR, k, r.normal(0, sd, len(k)))   # a hand or a breath that is never quite still
def lagr(h, pos):   # reads a delay line between its samples
    i = np.floor(pos).astype(int); d = pos - i; k = np.arange(h.shape[0])[:, None]; a, b, c, e = h[k, i - 1], h[k, i], h[k, i + 1], h[k, i + 2]
    return a * (-d * (d - 1) * (d - 2) / 6) + b * ((d + 1) * (d - 1) * (d - 2) / 2) + c * (-(d + 1) * d * (d - 2) / 2) + e * ((d + 1) * d * (d - 1) / 6)
def bow(freq, vel, force=None, players=4, cents=6., r=None, dark=2200., beta=.127, slope=2.4):
    """A low string and a bow, worked out as a travelling wave (after STK's Bowed). freq, vel: a value for every sample."""
    r = r or rg('bow'); n = len(freq); K = players; fr = np.asarray(freq)[None] * 2 ** ((r.normal(0, cents, (K, 1)) + np.stack([drift(r, n, .31, 4) for _ in range(K)])) / 1200)
    pole = .75 - .2 * 22050 / SR; tot = SR / fr - (pole / (1 - pole)) - 1.2; db_ = tot * beta; dn = tot * (1 - beta); B = int(db_.min()) - 4; H = int(dn.max()) + 8; br = np.zeros((K, n + H)); nk = np.zeros((K, n + H)); out = np.zeros((K, n)); zi = np.zeros((K, 1)); sl = slope if force is None else force
    bv = np.asarray(vel)[None] * (1 + .05 * lfilter([.02], [1, -.98], r.standard_normal((K, n)), axis=1)) * r.uniform(.93, 1.07, (K, 1))
    for s in range(0, n, B):
        e = min(n, s + B); q = np.arange(s, e)[None] + H; o = lagr(br, q - db_[:, s:e]); f, zi = lfilter([.95 * (1 - pole)], [1, -pole], o, axis=1, zi=zi); R = -f; N = -lagr(nk, q - dn[:, s:e]); dv = bv[:, s:e] - (R + N); g = np.clip((np.abs(sl * (dv + .001)) + .75) ** -4, .01, .98); w = dv * g; nk[:, H + s:H + e] = R + w; br[:, H + s:H + e] = N + w; out[:, s:e] = o
    y = out; m = sum(reso(y.T, bf, bw) * g for bf, bw, g in [(92, 40, .9), (185, 60, .8), (290, 90, .6), (430, 120, .5), (820, 260, .35)]); y = lp(y.T * .5 + m, dark, 2); y = hp(y, 28); p = np.linspace(-.7, .7, K) if K > 1 else np.zeros(1)
    return norm(np.stack([y @ np.cos((p + 1) * np.pi / 4), y @ np.sin((p + 1) * np.pi / 4)], 1), .9)
def line(secs, pts, glide=.08):   # a pitch for every sample: (when, midi) with a slide into each
    t = T(secs); a = np.array([p[0] for p in pts]); m = np.array([p[1] for p in pts], float); i = np.clip(np.searchsorted(a, t, 'right') - 1, 0, len(a) - 1); return hz(smooth(np.r_[np.full(SR, m[0]), m[i], np.full(SR, m[i[-1]])], glide)[SR:-SR])
def fiddle(notes, secs, r, tone=((290, 60, 1), (460, 70, 1), (700, 120, .8), (1150, 250, .8), (2400, 700, .7), (3300, 900, .35)), vib=5.4, depth=14., top=5200, glide=.05, bite=.5):
    """One bowed string high up: (when, how long, midi, how hard). A slipping wave through a wooden (or gourd, or skin) body."""
    t = T(secs); n = len(t); f = line(secs, [(a, m) for a, d, m, v in notes], glide); e = np.zeros(n); vb = np.zeros(n)
    for a, d, m, v in notes: i, j = int(a * SR), min(n, int((a + d) * SR)); k = np.arange(j - i) / SR; s = np.minimum(1, k / .07) * np.minimum(1, (d - k) / .09).clip(0) * (.75 + .25 * np.sin(np.pi * k / max(d, .1))); e[i:j] = np.maximum(e[i:j], s * v); vb[i:j] = np.clip((k - .22) / .5, 0, 1)
    f = f * 2 ** ((depth * vb * np.sin(2 * np.pi * vib * t + np.interp(t, np.arange(0, secs + 1, .5), r.uniform(-.6, .6, len(np.arange(0, secs + 1, .5))))) + 3 * lfilter([.0005], [1, -.9995], r.standard_normal(n)) * 30) / 1200); ph = np.cumsum(f) / SR; y = np.zeros(n); K = int(min(28, top / max(60, np.median(f)) + 6))
    for k in range(1, K + 1): y += np.sin(2 * np.pi * k * ph) / k * np.clip((top * 1.6 - k * f) / top, 0, 1)
    y = y * e + bp(r.standard_normal(n), 900, 4200) * e * (.05 + .06 * np.abs(np.sin(np.pi * ph))) * bite; w = sum(reso(y, a, b) * g for a, b, g in tone); return norm(lp(y * .25 + w, top), .9)

# ── pipes ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K33 = hz(D4) / 288.3   # (the pipes in the Louvre, cut a third of a semitone shorter so that one of their holes is the song's D)
LO = np.array([183.5, 206.4, 218.5, 243.9, 269.5, 288.3, 327.8, 363.5]) * K33; HI = np.array([182.6, 214.6, 244.2, 271.2, 288.3, 324.7, 362.0, 400.9, 433.3, 490.0]) * K33
def reed(freq, breath, r, noise=.02):   # a beating reed on a closed cylinder (after STK's Clarinet)
    n = len(freq); D = SR / (2 * np.asarray(freq)) - 1.5; B = max(8, int(D.min()) - 4); H = int(D.max()) + 8; h = np.zeros((1, n + H)); w = lp(r.standard_normal(n), 5000, 1); p = np.asarray(breath) * (1 + noise * w); last = 0.
    for s in range(0, n, B):
        e = min(n, s + B); o = lagr(h, np.arange(s, e)[None] + H - D[None, s:e])[0]; a = .5 * (o + np.r_[last, o[:-1]]); last = o[-1]; pm = p[s:e]; dp = -.95 * a - pm; k = np.clip(.7 - .3 * dp, -1, 1); h[0, H + s:H + e] = pm + dp * k
    return h[0, H:]
def aulos(notes, secs, r, mouth=.78, sag=45., slide=.06, buzz=1., shade=0.):
    """One pipe: (when, how long, Hz, how hard). It slides from hole to hole, and sags as the breath goes."""
    t = T(secs); n = len(t); L = np.full(n, np.nan); br = np.zeros(n); lf = np.log2([x[2] for x in notes]); at = np.array([x[0] for x in notes]); i = np.clip(np.searchsorted(at, t, 'right') - 1, 0, len(at) - 1); L = smooth(np.r_[np.full(9600, lf[0]), lf[i], np.full(9600, lf[i[-1]])], slide)[9600:-9600]
    for a, d, f, v in notes:
        a0, b0 = int(a * SR), min(n, int((a + d) * SR)); k = np.arange(b0 - a0) / SR
        if len(k): br[a0:b0] = np.maximum(br[a0:b0], (mouth * (.9 + .16 * v)) * np.minimum(1, k / .035) ** .5 * np.minimum(1, (d - k) / .05).clip(0) ** .5); L[a0:b0] -= np.clip(1 - (d - k) / .28, 0, 1) ** 2 * sag / 1200 * (d > .7)
    L = smooth(L, .014); L += (np.interp(t, np.arange(0, secs + 1, .17), r.normal(0, 3.5, len(np.arange(0, secs + 1, .17)))) + shade) / 1200; on = lp(br, 30, 1); y = reed(2 ** L, br, r); y = y * np.clip(on / (mouth * .5), 0, 1)
    z = hp(np.tanh(2 * y * buzz + .3) - np.tanh(.3), 150, 2); z = z * .5 + reso(z, 950, 260) * .5 + reso(z, 2100, 600) * .42 + reso(z, 3300, 900) * .2; return edges(norm(lp(z, 6200, 2), .9) * 1., .004, .02)
def flute(notes, secs, r, air=.12, harm=(1, .42, .16, .08, .03), vib=4.8, depth=16., scoop=60., top=6500, glide=.045):
    """A flute across or down: (when, how long, midi, how hard)."""
    t = T(secs); n = len(t); f = line(secs, [(x[0], x[2]) for x in notes], glide); e = np.zeros(n); c = np.zeros(n); vb = np.zeros(n); sc = np.zeros(n)
    for a, d, m, v in notes:
        i, j = int(a * SR), min(n, int((a + d) * SR)); k = np.arange(j - i) / SR
        if len(k): e[i:j] = np.maximum(e[i:j], v * np.minimum(1, k / .05) * np.minimum(1, (d - k) / .08).clip(0) * (.8 + .2 * np.sin(np.pi * np.clip(k / d, 0, 1)))); c[i:j] += np.exp(-k / .022) * v; vb[i:j] = np.clip((k - .3) / .6, 0, 1); sc[i:j] = -scoop * np.exp(-k / .035)
    f = f * 2 ** ((depth * vb * np.sin(2 * np.pi * vib * t) + sc + np.interp(t, np.arange(0, secs + 1, .21), r.normal(0, 4, len(np.arange(0, secs + 1, .21))))) / 1200); ph = np.cumsum(f) / SR; y = sum(a * np.sin(2 * np.pi * (k + 1) * ph + k) * e ** (1 + .5 * k) for k, a in enumerate(harm)); fm = np.median(f)
    w = r.standard_normal(n); a_ = (reso(w, fm, fm * .12) * 1.6 + reso(w, fm * 2.02, fm * .2) + bp(w, 900, 4200) * .25); a_ = hp(a_, fm * .7); y = y * (1 + .1 * vb * np.sin(2 * np.pi * vib * t + 1)) + a_ * air * (e * 2.2 + c * 5); return edges(norm(lp(y, top), .9), .003, .02)
def horn(notes, secs, r, bright=1., body=1.):
    """Lips on a tube, a shell or a straight salpinx: brightness follows the breath. (when, how long, Hz, how hard)"""
    t = T(secs); n = len(t); f = line(secs, [(x[0], 69 + 12 * np.log2(x[2] / A4)) for x in notes], .05); e = np.zeros(n)
    for a, d, _, v in notes: i, j = int(a * SR), min(n, int((a + d) * SR)); k = np.arange(j - i) / SR; e[i:j] = np.maximum(e[i:j], v * np.minimum(1, k / .11) ** 1.4 * np.minimum(1, (d - k) / .16).clip(0))
    f = f * 2 ** ((np.interp(t, np.arange(0, secs + 1, .12), r.normal(0, 7, len(np.arange(0, secs + 1, .12)))) - 55 * np.clip(.35 - e, 0, 1)) / 1200); ph = np.cumsum(f) / SR; y = np.zeros(n)
    for k in range(1, 15): y += np.sin(2 * np.pi * k * ph + .3 * k) * np.exp(-(k - 1) * (1.15 - .85 * np.clip(e, 0, 1)) / bright) * e
    y = np.tanh(y * 1.4) + bp(r.standard_normal(n), 300, 1800) * e * .05; return edges(norm(lp(y * .7 + reso(y, 520, 200) * body + reso(y, 1150, 380) * .5, 4200), .9), .01, .04)

# ── throats ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
VOW = {'a': ((600, 1040, 2250, 2450, 2750), (0, -7, -9, -9, -20), (60, 70, 110, 120, 130)), 'e': ((400, 1620, 2400, 2800, 3100), (0, -12, -9, -12, -18), (40, 80, 100, 120, 120)), 'i': ((250, 1750, 2600, 3050, 3340), (0, -30, -16, -22, -28), (60, 90, 100, 120, 120)),
       'o': ((400, 750, 2400, 2600, 2900), (0, -11, -21, -20, -40), (40, 80, 100, 120, 120)), 'u': ((350, 600, 2400, 2675, 2950), (0, -20, -32, -28, -36), (40, 80, 100, 120, 120)), 'm': ((260, 900, 2100, 2600, 2900), (0, -26, -34, -38, -44), (60, 160, 200, 200, 200))}
def formant(x, v, k=1.): F, G, B = VOW[v]; return sum(reso(x, f * k, b * 1.25) * db(g * .8) for f, g, b in zip(F, G, B))
def glottis(f, r, open_=.6, jit=.01, rough=0.):   # the pulse of a throat: opens slowly, shuts quickly; rough: every second one weaker (the voice breaks)
    n = len(f); j = np.interp(np.arange(n) / SR, np.arange(0, n / SR + 1, .011), r.normal(0, jit, len(np.arange(0, n / SR + 1, .011)))); ph = np.cumsum(f * (1 + j)) / SR; u = (ph % 1) / open_; g = np.where(u < 1, 3 * u ** 2 - 2 * u ** 3, 0) - .3
    if np.any(rough): k = np.floor(ph); g = g * (1 - rough * (k % 2) * .8 - rough * .25 * (np.floor(k / 3) % 2))
    return np.diff(g, prepend=g[:1]) * (SR / np.maximum(f, 20)) * .06
def choir(notes, secs, r, men=12, cents=12., scoop=35., spread=.055, k=1., breath=.05, wide=.75, vib=.0):
    """Low men. notes: (when, how long, midi, vowel, how hard[, consonant]). Each comes in at his own time and drifts his own way."""
    t = T(secs); n = len(t); grp = 3; src = np.zeros((n, grp)); nz = np.zeros((n, grp)); at = np.array([x[0] for x in notes])
    for m in range(men):
        off = r.normal(0, spread); dt = r.normal(0, cents); f = np.zeros(n); e = np.zeros(n); f[:] = hz(notes[0][2]); vr = r.uniform(4.6, 5.8)
        for x in notes:
            a, d, p, v, g = x[:5]; i, j = max(0, int((a + off + r.normal(0, .015)) * SR)), min(n, int((a + d + r.normal(0, .04)) * SR)); q = np.arange(max(0, j - i)) / SR
            if len(q): at_ = min(.16, d * .3); f[i:] = hz(p + (dt + r.normal(0, 4)) / 100); f[i:j] *= 2 ** ((-scoop * np.exp(-q / .07)) / 1200); e[i:j] = np.maximum(e[i:j], g * np.minimum(1, q / at_) * np.minimum(1, (d - q) / .22).clip(0))
        f = np.exp(smooth(np.log(f), .05)) * 2 ** ((vib * np.sin(2 * np.pi * vr * t + m) + np.interp(t, np.arange(0, secs + 1, .35), r.normal(0, 5, len(np.arange(0, secs + 1, .35))))) / 1200); src[:, m % grp] += glottis(f, r) * smooth(e, .02) * r.uniform(.7, 1.1); nz[:, m % grp] += r.standard_normal(n) * smooth(e, .02) * breath
    src = lp(src, 3800, 1) + bp(nz, 200, 3500) * .5; vs = sorted(set(x[3] for x in notes)); W = {v: np.zeros(n) for v in vs}; cur = notes[0][3]; edge = [(max(0, int((x[0] - .03) * SR)), x[3]) for x in notes] + [(n, None)]; W[cur][:edge[0][0]] = 1
    for (i, v), (j, _) in zip(edge[:-1], edge[1:]): W[v][i:j] = 1
    y = sum(formant(src, v, k) * smooth(W[v], .07)[:, None] for v in vs)
    for x in notes:
        if len(x) > 5 and x[5]:
            i = int(max(0, x[0] - .045) * SR); c = x[5]
            if c in 'kpt': m = int(.02 * SR); b = bp(r.standard_normal((m, grp)), *{'k': (1200, 2600), 'p': (300, 1100), 't': (2200, 4600)}[c]) * np.exp(-np.arange(m) / (.005 * SR))[:, None] * .5 * x[4]; g0 = max(0, i - int(.05 * SR)); y[g0:i] *= np.linspace(1, .12, i - g0)[:, None]
            elif c == 's': m = int(.11 * SR); b = bp(r.standard_normal((m, grp)), 2800, 6200) * np.hanning(m)[:, None] * .05 * x[4]
            else: m = int(.035 * SR); y[i:i + m] *= (1 - .65 * np.hanning(len(y[i:i + m])))[:, None]; b = np.zeros((m, grp))
            m = min(m, n - i); y[i:i + m] += b[:m] * np.abs(y).max() * .5
    P = np.array([-wide, 0, wide]); return edges(norm(np.stack([y @ np.cos((P + 1) * np.pi / 4), y @ np.sin((P + 1) * np.pi / 4)], 1), .9), .01, .05)
def breath(secs=1.2, inn=True, r=None, v='a', k=1., low=.4):   # one breath: air through a throat, and nothing between breaths
    n = int(secs * SR); t = np.linspace(0, 1, n); w = r.standard_normal(n); w = lp(w, 2600, 1); y = formant(w, v, k) + formant(w, 'o', k * .8) * low; e = (t ** 1.4 * (1 - t) ** .35 if inn else (t ** .25) * (1 - t) ** 1.5); return edges(norm(hp(lp(y, 2300), 190) * e / e.max(), .8), .02, .04)
def throat(freq, amp, r, rough=.5, v=('o', 'a'), move=None, k=.85, air=.08):   # one big throat: the voice breaking under its own weight, the mouth opening and closing
    n = len(freq); s = glottis(freq, r, .55, .02, rough); s = s * amp + bp(r.standard_normal(n), 150, 2200) * amp * air; m = move if move is not None else np.full(n, .5); y = formant(s, v[0], k) * (1 - m) + formant(s, v[1], k) * m; return norm(hp(np.tanh(y / (np.abs(y).max() + 1e-9) * 1.8), 42), .9)
def rhombos(secs, r, f=70., spin=2.2):   # the bull-roarer: a blade of wood whirled on a cord, swelling and bending as it comes round
    t = T(secs); sp = spin * (1 + .12 * np.sin(2 * np.pi * t / secs)); a = 2 * np.pi * np.cumsum(sp) / SR; ff = f * (1 + .16 * np.sin(a) + .05 * np.sin(2 * a + 1)); ph = np.cumsum(ff) / SR; y = np.sin(2 * np.pi * ph) + .6 * np.sin(4 * np.pi * ph + .4) + .35 * np.sin(6 * np.pi * ph) + .16 * np.sin(8 * np.pi * ph) + bp(r.standard_normal(len(t)), 120, 900) * .5
    e = (.35 + .65 * (.5 + .5 * np.sin(a)) ** 1.5); return edges(norm(np.stack([y * e * (.6 + .4 * np.cos(a)), y * e * (.6 - .4 * np.cos(a))], 1), .9), .2, .4)

# ── the song itself, cut up ───────────────────────────────────────────────────────────────────────────────────────────────
_song = [None]
def song(a, b, ch=2):
    if _song[0] is None:
        p = os.path.join(TMP, 'song48.npy')
        if not os.path.exists(p): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', ROOT + '/music/icarus-theme.mp3', '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, F32).reshape(-1, 2); q = p + '.%d.npy' % os.getpid(); np.save(q, x); os.replace(q, p)
        _song[0] = np.load(p, mmap_mode='r')
    y = np.array(_song[0][int(a * SR):int(b * SR)]); return y if ch == 2 else y.mean(1)
def freeze(a, b, secs, win=.42, semis=0., r=None, loop=True):   # a stretch of the song held still for as long as is wanted: its colours, none of its time (going round without a seam)
    r = r or rg('frz', a, b); x = song(a, b); x = shift(x, 2 ** (semis / 12)) if semis else x; n = int(round(secs * SR)); k = max(4, int(round(n / (win * SR / 2)))); hop = n / k; W = int(2 * hop); w = np.sin(np.pi * (np.arange(W) + .5) / W) ** 2; y = np.zeros((n + W, 2)); span = max(1, len(x) - W)
    if len(x) < W: x = np.concatenate([x, np.zeros((W - len(x) + 1, 2), F32)]); span = 1
    for i in range(k):
        u = i / k; q = int((.5 - .5 * np.cos(2 * np.pi * u) if loop else u) * (span - 1)); S = np.abs(np.fft.rfft(x[q:q + W] * w[:, None], axis=0)); ph = r.uniform(0, 2 * np.pi, S.shape); ph[:, 1] = ph[:, 0] + r.normal(0, .9, len(ph)); g = np.fft.irfft(S * np.exp(1j * ph), W, axis=0) * w[:, None]; o = int(round(i * hop)); y[o:o + W] += g
    o = y[:n].copy()
    if loop: o[:W] += y[n:n + W]
    return norm(o, .9)
def grains(can, src, count, r, size=(.08, .35), g=.3, rates=(1,), rv=.5, where=None):   # a cloud of small pieces of it
    for _ in range(count):
        L = r.uniform(*size); m = int(L * SR); i = r.integers(0, max(1, len(src) - m)); y = src[i:i + m] * np.hanning(len(src[i:i + m]))[:, None]; q = rates[r.integers(len(rates))]; y = shift(y, q) if q != 1 else y; y = y[::-1] if r.random() < rv else y; t = r.uniform(0, can.secs) if where is None else where(r); can.add(t, y * g * r.uniform(.3, 1))

# ── how loud (BS.1770), and what is written to disk ───────────────────────────────────────────────────────────────────────
def kw(x):   # what the ear makes of it
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
def lufs(x):
    x = np.atleast_2d(x.T).T; y = kw(x).astype(F32) ** 2; h = int(.1 * SR); m = len(y) // h
    if m < 4: return -70.
    p = y[:m * h].reshape(m, h, -1).mean(1).sum(1) * (2 if x.shape[1] == 1 else 1) / (1 if x.shape[1] == 2 else 2) * 1.; b = np.convolve(p, np.ones(4) / 4, 'valid'); l = -.691 + 10 * np.log10(b + 1e-12); k = b[l > -70]
    if not len(k): return -70.
    g = -.691 + 10 * np.log10(k.mean()) - 10; k = b[l > max(-70, g)]; return float(-.691 + 10 * np.log10(k.mean()))
def tp(x): return float(20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-9))
def limit(x, ceil=-2., loop=True):   # looks ahead 4 ms, lets go in 90
    c = db(ceil)
    def go(v):
        p = np.abs(resample_poly(v, 4, 1, axis=0)).max(1); p = p[:len(p) // 4 * 4].reshape(-1, 4).max(1)[:len(v)]; p = np.r_[p, np.zeros(len(v) - len(p))]; g = np.minimum(1, c / np.maximum(p, 1e-9))
        if g.min() >= 1: return v
        k = int(.004 * SR); g = minimum_filter1d(g, 2 * k + 1); a = np.exp(-1 / (.09 * SR)); d = 1 - g; d = lfilter([1 - np.exp(-1 / (.0012 * SR))], [1, -np.exp(-1 / (.0012 * SR))], d); B = 64; m = len(d) // B + 1; q = np.pad(d, (0, m * B - len(d))).reshape(m, B).max(1); o = 0.; e = np.zeros(m); aa = a ** B
        for i in range(m): o = max(q[i], o * aa); e[i] = o
        s = np.interp(np.arange(len(d)), np.arange(m) * B + B / 2, np.maximum(e, np.r_[e[1:], 0])); return v * (1 - np.maximum(s, 1 - g))[:, None]
    return around(x, go, loop, 1.)
