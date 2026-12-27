# What is played: every cue of the new world, written out. One theme feeds all of it (kit.py: TH, from the climax of the song).
#   whole: dawn · upside down: rise, talk · slowed: the bosses' endings · backwards: mercy, kronos · as a drum: titan, beast, rise
# Metre says who is speaking: gods in five, panic in the dochmiac, the dead in none. Genus says how wrong things are, over the
# same held D: diatonic for people, chromatic for gods, quarter tones for the Titans.
from kit import *
CUES = {}

class Q:
    def __init__(s, name, unit, per, grid, H, room):
        s.name, s.per, s.grid, s.H, s.room, s.r = name, per, grid, H, room, rg('cue', name)
        s.block = round(unit * per * H * 300) / 300; s.bar = s.block / H; s.u = s.bar / per   # (the harmony's own round is a whole number of samples at 44.1 and at 48 thousand, so every layer comes round true)
    def can(s, bars, ch=2): assert bars % s.H == 0, s.name; return Can(s.block * (bars // s.H), True, ch)
    def t(s, bar, un=0.): return bar * s.bar + un * s.u
    def fx(s, c, wet=.25, drive=1.1, top=11000, cents=2., lo=32, room=None, dry=1., loop=None):
        lp_ = c.loop if loop is None else loop; p = np.abs(c.x).max() + 1e-9; x = c.x / p * .8; x = hall(x, room or s.room, wet, lp_, dry); x = tape(x, drive, lp_, cents, top); c.x = around(x, lambda v: hp(v, lo, 2), lp_, 1.); return c
def cue(name, unit, per, grid, H, room='field', kind='fight', loud=-16., root=D2):
    def w(fn): CUES[name] = dict(name=name, unit=unit, per=per, grid=grid, H=H, room=room, kind=kind, loud=loud, root=root, fn=fn); return fn
    return w

class Man:   # a player: always a little late or a little early in his own way, and never the same twice
    def __init__(s, r, loose=.007): s.r = r; s.off = r.normal(0, .005); s.l = loose
    def __call__(s, t): return t + s.off + s.r.normal(0, s.l)
    def v(s, v): return clamp(v * s.r.uniform(.86, 1.12), .05, 1)

TT = [-1, 0, 3, 7, 8]
def theme(root, deg=TH, k=BEAT, last=5.): return [(a * k, d * k, root + m) for a, d, m in zip(TT, [1, 3, 4, 1, last], deg)]
def full(root, k=BEAT): return [(a * k, d * k, root + m) for a, d, m in FULL]
def hole(m, pipe=HI, shade=.95):   # the nearest hole on the pipe, half covered to bring it to the note
    h = 69 + 12 * np.log2(pipe / A4); i = np.argmin(np.abs(h - m)); return float(hz(h[i] + clamp(m - h[i], -shade, shade)))

def bowed(can, t, d, m, v=.13, a=.3, z=.35, g=.5, players=4, cents=7., dark=1600., r=None, to=None, force=None, pan=0.):   # one long stroke on a low string (to: slides there)
    n = int(d * SR); u = np.linspace(0, 1, n); e = np.minimum(1, u / a) ** .7 * np.minimum(1, (1 - u) / z) ** .8; f = hz(m + (0 if to is None else to - m) * (3 * u ** 2 - 2 * u ** 3)); y = bow(f, v * (.35 + .65 * e) * np.minimum(1, u * d / .15), force, players, cents, r, dark)
    can.add(t, edges(y * (e[:, None] ** 1.2), .03, .1), g, pan)
def men(can, t, notes, r, g=.5, **k):   # notes: (after t, how long, midi, vowel, how hard[, consonant])
    t0 = min(x[0] for x in notes) - .15; S = max(x[0] + x[1] for x in notes) - t0 + .4; can.add(t + t0, choir([(x[0] - t0, *x[1:]) for x in notes], S, r, **k), g)
def held(can, bars, bar, m, v='o', r=None, g=.4, men_=9, lev=.7, **k):   # men holding one note for as long as is wanted, each breathing in his own time
    L = can.secs; S = L + 1.
    for i in range(3): r2 = rg(can.n, m, i); t = r2.uniform(0, 2); N = []
    for i in range(men_):
        r2 = rg(can.n, m, i); t = r2.uniform(-5, 0); N = []
        while t < L - 1.2: d = r2.uniform(5, 8); N.append((t, min(d, L - .3 - t), m, v, lev * r2.uniform(.7, 1))); t += d + r2.uniform(.35, .6)
        N = [(max(0, a), d - max(0, -a), *x) for a, d, *x in N if d - max(0, -a) > .6]; can.add(0, choir(N, S, r2, men=1, spread=.02, wide=.0, **k)[:int(L * SR)] * 1., g / men_ ** .5, r2.uniform(-.7, .7))
def pipes(can, t, notes, r, g=.4, low=D4, pan=.18, shade=0., holdv=.5, spread=1., **k):   # two pipes in one mouth: one holds, one moves, and they beat
    t0 = min(x[0] for x in notes) - .05; S = max(x[0] + x[1] for x in notes) - t0 + .3; hi = [(a - t0, d, hole(m), v) for a, d, m, v in notes]; can.add(t + t0, aulos(hi, S, r, shade=shade, **k), g, pan)
    if low is not None:
        seg = []; a0 = hi[0][0]
        for (a, d, _, _), nx in zip(hi, hi[1:] + [None]):   # (they breathe together)
            if nx is None or nx[0] - (a + d) > .12: seg.append((a0, a + d - a0, hole(low, LO), holdv)); a0 = nx[0] if nx else 0
        can.add(t + t0, aulos(seg, S, r, sag=30, shade=shade * .3, **k), g * .62, -pan)
def strum(can, t, ms, r, kind='lyre', v=.7, g=.4, gap=.018, pan=0.):
    for i, m in enumerate(ms): can.add(t + i * gap * r.uniform(.7, 1.3), pluck(float(hz(m)), kind, v, int(r.integers(4))), g * r.uniform(.85, 1.1), pan + (i / max(1, len(ms) - 1) - .5) * .3)
def pl(can, t, m, r, kind='lyre', v=.7, g=.4, pan=0.): can.add(t, pluck(float(hz(m)), kind, round(float(clamp(v, .1, 1)) * 5) / 5, int(r.integers(4))), g * v ** .3 * r.uniform(.9, 1.08), pan)
def beatdrum(can, Mn, t, v, size=0, g=.7, low=None, pan=0.):   # a war drum, and under it the same blow as a pure low note
    can.add(Mn(t), war(Mn.v(v), size, Mn.r), g, pan)
    if low: can.add(t, sub(low, v, .9), g * .55)
def bronze(can, t, m, v=.5, r=None, kind='boss', g=.4, pan=0., bright=1.): can.add(t, gong(round(float(hz(m)), 2), round(v * 10) / 10, kind, int(r.integers(3)), 0., bright), g, pan)
def choke(y, tau=.32): return y * np.exp(-np.arange(len(y)) / (tau * SR))[:, None].astype(F32)   # struck, and a hand laid on it: bronze that is beaten in time must not be left to ring, or it all runs together into a hiss
def hands_on(can, q, bars):   # every piece of bronze stopped at once, and nothing until the bar is over
    k = int(.22 * SR); m = int(q.bar * SR); w = np.r_[cosfade(k, False), np.zeros(max(0, m - k - 40)), np.linspace(0, 1, 40)]
    for b in bars: i = int(round(q.t(b) * SR)) % can.n; j = np.arange(i, i + len(w)) % can.n; can.x[j] *= w[:, None].astype(F32)
def close(can, t, f, r, g=.5, top=900., kind='tam'): can.add(t, soft(f, int(r.integers(3)), top, kind), g)
def swell(can, t, f=62., secs=4., g=.4, kind='tam', v=.8, take=0):   # a gong turned round, so that it arrives at t
    y = gong(f, v, kind, take); n = int(secs * SR); can.add(t - secs, rev(y[:n] * cosfade(n, False)[:, None] ** .4), g)
def dipped(y, cents=-140, at=.25, secs=1.6):   # a gong let down into water as it sounds
    n = len(y); t = np.arange(n) / SR; q = np.cumsum(2 ** (cents / 1200 * np.clip((t - at) / secs, 0, 1) * (1 + .15 * np.sin(2 * np.pi * 3.1 * t)))); return np.stack([np.interp(q, np.arange(n), y[:, c]) for c in (0, 1)], 1)
def wave(can, t, secs, r, g=.2, f=(140, 760), pan=0.):   # one wave: it comes, and it goes, and then there is nothing
    n = int(secs * SR); u = np.linspace(0, 1, n); e = np.minimum(u / .55, 1) ** 2 * np.minimum(1, (1 - u) / .45) ** 1.3; y = bp(r.standard_normal((n, 2)), *f); can.add(t, edges(norm(y * e[:, None], .8), .05, .1), g, pan)
def once(secs, ch=2): return Can(secs, False, ch)
def pre(at, ch=2): c = Can(at + 2.5, False, ch); c.at = at; return c   # what is heard once, before the round begins at `at` (and rings on into it)
def lay(**k): return k

# ═════════ the war ═════════════════════════════════════════════════════════════════════════════════════════════════════════
@cue('rise', BEAT * 2, 4, [0, 1, 2, 3], 4, 'tartarus', 'calm', -19)
def rise(q):   # the ground opens. A pulse that is always quickening and never arrives; the theme upside down, in quarter tones
    r = q.r; d = q.can(12, 1); d.add(0, freeze(4.9, 9.6, d.secs, .5, -12, r), .34)
    for b in range(0, 12, 4): bowed(d, q.t(b), q.bar * 2.6, D1 + 12 * 0, .13, .35, .3, .5, 3, 9, 900, r, D1 - 1); bowed(d, q.t(b, .5), q.bar * 2.5, D1, .12, .4, .3, .42, 3, 9, 1100, r, D1 + 1.5); n = int(q.bar * 1.1 * SR); d.add(q.t(b + 2, 2.5), throat(line(n / SR, [(0, D1 + .3), (1.5, D1 - .6)], .6), np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5, r, .8, ('u', 'o'), np.linspace(.1, .8, n)), .2)
    p = q.can(16, 1); L = p.secs; R = 32 * 6 * np.log(2) / L; vel = {0: .95, 1: .5, 3: .75, 5: .8, 6: .6}
    for k in range(-2, 3):
        N = int(round(R * 2 ** k * L / np.log(2)))
        for n in range(N):
            if n % 8 not in vel: continue
            t = L * np.log2(1 + n * np.log(2) / (R * 2 ** k * L)); u = t / L + k; g = np.cos(np.pi * (u - .5) / 5) ** 2
            if g > .004: f = 56 * 2 ** ((u - .5) / 3.2); p.add(t + r.normal(0, .004), drum(f, clamp(vel[n % 8] * r.uniform(.85, 1.1)), .8 * 2 ** (-(u) / 3), r, 1.135, .35, .2), .75 * g)
    m = q.can(16); up = [1.12, 0, -7, -4.98, 0]
    for i, b in enumerate([0, 2, 5, 7, 8]): bronze(m, q.t(b), D3 + up[i], .5, r, 'boss', .34, [-.3, .2, -.1, .3, 0][i])
    for b, f in ((0, 58), (8, 58), (12, 49)): swell(m, q.t(b), f, 6.5, .42); m.add(q.t(b), gong(f, .8, 'tam', b % 3), .5)
    m.add(q.t(11), gong(41., .8, 'plate', 1), .26)
    v = q.can(16)
    for b, o in ((3, 0), (11, -12)): men(v, q.t(b), [(a * q.u * 1.33, e * q.u * 1.33, D3 + o + s, w, .8, c) for a, e, s, w, c in zip([0, 1, 4, 8, 9], [1, 2.8, 3.8, 1, 3.4], up, 'uoaou', ['', '', '', '', ''])], r, .6, men=14, cents=16, scoop=60)
    i = pre(7.6); i.add(.3, creak(3.2, 34, r), .3, -.4); i.add(1.1, creak(2.6, 27, r), .3, .5); swell(i, 7.6, 49, 6.8, .7, 'tam', .9)
    for k in range(34): t = 1 + 6 * r.random() ** .6; i.add(t, stone(r.uniform(.2, .7), r, r.uniform(260, 700)), .35 * (t / 7), r.uniform(-.8, .8))
    i.add(4.2, breath(3.0, True, r, 'o', .7), .3); i.add(7.62, sub(36.7, 1, 2.4), .8); i.add(7.62, war(1., 0, r), .8); i.add(7.64, gong(49., 1., 'tam', 2), .6)
    e = once(9.); e.add(.0, gong(49., .9, 'tam', 1), .8); e.add(0, sub(36.7, .9, 2), .6); men(e, .2, [(.0, 3.4, D2, 'u', .6), (0, 3.4, D2 + 7, 'u', .4)], r, .3)
    return lay(drone=(q.fx(d, .2, 1.4, 4500, 4), -23), pulse=(q.fx(p, .1, 1.4, 7000, room='cave'), -20), metal=(q.fx(m, .3, 1.1, 8000), -24), voice=(q.fx(v, .4, 1.1, 6000), -23), intro=(q.fx(i, .3, 1.2, 9000), -20), end=(q.fx(e, .3), -21))

@cue('board', S16 * 1.5, 16, GROOVE, 4, 'olympus', 'calm', -25)
def board(q):   # the choosing: the song's own plucked figure under a hand, and all of it waiting
    r = q.r; d = q.can(16, 1); d.add(0, freeze(256, 262.5, d.secs, .5, 0, r), .2)
    for b, m in ((0, D2), (4, D2 + 5), (8, D2), (12, D2 - 2)): bowed(d, q.t(b), q.bar * 3.3, m, .125, .4, .4, .4, 3, 6, 1100, r); bowed(d, q.t(b, 8), q.bar * 2.6, D2 + 7, .12, .45, .4, .22, 2, 6, 1200, r)
    p = q.can(16, 1); A = Man(r, .012); os = [[0, 7, 10, 12, 7], [0, 7, 9, 12, 5], [-2, 5, 10, 12, 5], [0, 7, 12, 10, 7]]
    for b in range(16):
        for i, un in enumerate(GROOVE): 
            if b % 4 == 3 and i > 2: continue
            pl(p, A(q.t(b, un)), D2 + os[b % 4][i], r, 'low', .4 + .2 * (i == 0), .4)
        if b % 2 == 0: p.add(A(q.t(b)), tymp('doum', .3, r, 92), .5)
        if b % 8 == 7: p.add(A(q.t(b, 12)), krot(.25, r), .3); p.add(A(q.t(b, 13)), krot(.18, r), .3)
    m = q.can(20)
    for b in range(0, 20, 2): close(m, q.t(b, r.choice([0, 6])), [62, 74, 62, 55][b // 2 % 4], r, .5 * r.uniform(.6, 1))
    for b, s in ((3, 7), (9, 6), (9.5, 7), (15, 0)): bronze(m, q.t(b), D5 + s + 12, .3, r, 'kymb', .07, r.uniform(-.5, .5))
    v = q.can(20); k = q.u * 4
    pipes(v, q.t(4), [(a, e, m_, .55) for a, e, m_ in theme(D4, k=k, last=4)], r, .32, buzz=.7)
    for a, e, m_ in theme(D3, UP, k): pl(v, q.t(13) + a, m_, r, 'lyre', .6, .5)
    for a, e, m_ in theme(D4, k=k): pl(v, q.t(17) + a - k, m_, r, 'lyre', .4, .3, .2)
    e = once(6.); close(e, 0, 62, r, .7); pl(e, .02, D2, r, 'low', .6, .5); pl(e, .06, D3, r, 'lyre', .5, .4)
    return lay(drone=(q.fx(d, .2, 1.1, 4000), -29), pulse=(q.fx(p, .16, 1.1, 7000), -29), metal=(q.fx(m, .2, 1, 7000), -31), melody=(q.fx(v, .35, 1, 6500), -30), end=(q.fx(e, .3), -28))

@cue('sea', E8 * 4 / 3, 6, [0, 1, 2, 4], 8, 'sea', 'fight', -17)
def sea(q):   # short short long long: rowers. Shells for horns, gongs let down into the water
    r = q.r; d = q.can(24, 1); seq = [0, -2, -7, None]
    for b in range(0, 24, 2):
        s = seq[b // 2 % 4]
        if s is not None: bowed(d, q.t(b), q.bar * 1.95, D2 + s, .13, .5, .35, .6, 4, 7, 1300, r, D2 + s + (.0 if b % 8 else -.3)); bowed(d, q.t(b), q.bar * 1.9, D1 + 12 + s + 7, .12, .55, .35, .2, 2, 8, 1500, r)
        else: wave(d, q.t(b, -3), q.bar * 2.2, r, .22, (90, 420))
    p = q.can(24, 1); A, B, O = Man(r), Man(r), Man(r, .012)
    for b in range(24):
        sec = b // 8
        for un, v in ((0, .95), (1, .42), (2, .72), (4, .6)): beatdrum(p, A, q.t(b, un), v * (.8 if sec == 1 else 1), 1 if un else 0, .8, 36.7 * (2 ** (((0, -2, -7, 0)[b // 2 % 4]) / 12) if un == 0 and b % 4 != 3 else 0) or None)
        p.add(O(q.t(b, 2)), wood(210, .5, r), .5); p.add(O(q.t(b, 4)), wood(180, .6, r), .5)
        if b % 2: p.add(O(q.t(b, 3.2)), creak(.55, 60, r), .16)
        if sec == 2: 
            for un in (0, 2, 4, 5): p.add(B(q.t(b, un)), tymp('doum' if un in (0, 4) else 'tek', .5, r), .5)
        if b % 8 == 7: 
            for i, un in enumerate((3, 3.5, 4, 4.5, 5, 5.5)): beatdrum(p, B, q.t(b, un), .4 + .1 * i, 2, .6)
        if b % 4 == 0: p.add(q.t(b), stomp(.8, r), .6)
    m = q.can(32); g = lambda s, v, tk: gong(round(float(hz(D3 + s)), 2), v, 'boss', tk)
    for b in range(0, 32, 2): s = (0, -2, -7, 0)[b // 2 % 4]; m.add(q.t(b), dipped(g(s, .6, b % 3), -110 - 60 * (b % 4 == 0)), .4, (-.35, .35)[b // 2 % 2]); m.add(q.t(b, 4), dipped(g(s + 12, .4, (b + 1) % 3), 90, .1, .8), .16, (.4, -.4)[b // 2 % 2])
    for b in (0, 16): swell(m, q.t(b), 55, 3.6, .4); m.add(q.t(b), gong(55., .9, 'tam', b // 16), .45)
    for b in range(4, 32, 8): bronze(m, q.t(b, 3), D5 + 12 + (7, 5, 0, 7)[b // 8], .5, r, 'kymb', .06, .3)
    hands_on(m, q, (7, 15, 23, 31)); v = q.can(32)
    for b, s in ((0, 0), (4, 7)): v.add(q.t(b), horn([(0, q.u * 1.0, 146.8, .6), (q.u, q.u * 4.6, 146.8 * (1.5 if s else 1.), .95)], q.bar * 1.6, r), .4, -.4)
    v.add(q.t(2), horn([(0, q.u * 5, 98., .8)], q.bar * 1.4, r), .28, .5)
    pipes(v, q.t(8), [(a, e, m_, .8) for a, e, m_ in full(D4)], r, .42)
    men(v, 0, [(q.t(16 + b, un), q.u * dl, D3 + s, 'o' if un else 'e', .8, 'k' if un == 0 else '') for b in range(8) for un, dl in ((0, .8), (2, 1.7), (4, 1.7)) for s in ((0, -2, -7, 0)[b // 2 % 4],)], r, .4, men=12)
    for a, e, m_ in theme(D3): v.add(q.t(25) + a, horn([(0, e * .96, float(hz(m_)), .9)], e + .2, r), .4, 0)
    i = pre(q.bar * 3); i.add(0, horn([(0, .4, 146.8, .5), (.4, 3.0, 220., 1.)], 3.8, r), .5, -.5); i.add(q.bar * 1.4, horn([(0, 2.6, 146.8, .9)], 3., r), .4, .5); wave(i, .2, 5.0, r, .3, (110, 600)); swell(i, q.bar * 3 - .02, 55, 4.2, .5)
    for un, vv in ((12, .5), (13, .4), (14, .6), (16, .8)): i.add(un * q.u, war(vv, 1, r), .7)
    return lay(drone=(q.fx(d, .12, 1.3, 4500), -22), pulse=(q.fx(p, .1, 1.3, 9000, room='field'), -19), metal=(q.fx(m, .22, 1.1, 8500), -23), voice=(q.fx(v, .3, 1.2, 7500), -21), intro=(q.fx(i, .3, 1.2), -20), end=fin(q, 'conch'))

@cue('sky', S16 * 4 / 3, 12, [0, 3, 6, 9], 8, 'field', 'fight', -17)
def sky(q):   # high, quick and thin: hands on frame drums, a gallop, small bronze, pipes that will not stay down
    r = q.r; d = q.can(24, 1)
    for b in range(0, 24, 4):
        s = (0, -2, -3, -7, 0, None)[b // 4]
        if s is not None: bowed(d, q.t(b), q.bar * 3.6, D2 + s, .13, .3, .4, .5, 3, 6, 1500, r)
        bowed(d, q.t(b), q.bar * 3.8, D3 + 7, .12, .5, .4, .2, 3, 9, 2600, r, D3 + (7 if b % 8 else 9)); bowed(d, q.t(b, 6), q.bar * 3.4, D3 + 12, .12, .5, .4, .14, 2, 9, 3000, r)
    p = q.can(24, 1); A, B, C = Man(r, .005), Man(r, .006), Man(r)
    for b in range(24):
        s = (0, -2, -3, -7)[b // 2 % 4]; hot = b % 8 >= 4
        for un, k, v in ((0, 'doum', .9), (2, 'tek', .45), (3, 'tek', .7), (5, 'tek', .4), (6, 'doum', .75), (8, 'tek', .4), (9, 'tek', .75), (10, 'ka', .35), (11, 'tek', .5)): p.add(A(q.t(b, un)), tymp(k, A.v(v), r, 136), .7)
        if hot:
            for un in (1, 4, 7, 10): p.add(B(q.t(b, un)), tymp('ka', .35, r, 160), .55)
        beatdrum(p, C, q.t(b), .7, 2, .6, 73.4 if b % 4 < 3 else None)
        if b % 2: beatdrum(p, C, q.t(b, 9), .55, 2, .5)
        for un, o in ((0, 0), (2, 12), (3, 7), (5, 12), (6, 3 if b % 4 < 2 else 5), (8, 12), (9, 7), (11, 10)): pl(p, B(q.t(b, un)), D3 + s + o if o != 12 else D4, r, 'lyre', .6 if un % 3 == 0 else .4, .2)
        if b == 23: 
            for un in range(6, 12): beatdrum(p, C, q.t(b, un), .4 + .09 * (un - 6), 2, .6)
    m = q.can(32)
    for b in range(32):
        if b % 4 == 0: bronze(m, q.t(b), D4 + (0, -2, -3, 5)[b // 4 % 4], .6, r, 'boss', .24, r.uniform(-.5, .5))
        for un in ((0, 8), (3, 6, 11), (6,), (2, 9))[b % 4]: bronze(m, q.t(b, un), D5 + 12 + r.choice([0, 7, 5, 10]), .3, r, 'kymb', .05 * r.uniform(.6, 1.2), r.uniform(-.8, .8))
    for b in (0, 16): m.add(q.t(b, .3), gong(44., .9, 'plate', b // 16), .34); swell(m, q.t(b), 98, 2.6, .3, 'tam', .8)
    for b in (7, 15, 23, 31): m.add(q.t(b, 6), bowed_bronze(float(hz(D5 + 7)), q.bar * 1.6, b % 2), .08, .5)
    hands_on(m, q, (15, 31)); v = q.can(32); hs = lambda b, us, ms, vv=.7: [(q.t(b, u0) , q.u * ((us + [12])[i + 1] - u0) * .92, m_, vv) for i, (u0, m_) in enumerate(zip(us, ms))]
    for b0, run in ((0, [62, 64, 65, 69, 67, 65, 64, 62]), (4, [69, 67, 69, 72, 69, 67, 65, 62]), (16, [62, 64, 65, 69, 72, 69, 67, 69]), (20, [74, 72, 69, 67, 65, 64, 62, 60])):
        N = []; 
        for b in range(2): N += hs(b, [0, 2, 3, 6, 8, 9], [run[(i + b * 3) % 8] for i in range(6)])
        N += [(q.t(2), q.bar * 1.5, run[-1] if run[-1] > 60 else 62, .8)]; pipes(v, q.t(b0), N, r, .34, slide=.03)
    pipes(v, q.t(8), [(a, e, m_, .95) for a, e, m_ in full(D4)], r, .44)
    for a, e, m_ in theme(D4): v.add(q.t(25) + a, horn([(0, e * .95, float(hz(m_)), 1.)], e + .2, r, 1.5, .4), .36, -.3)
    i = pre(q.bar * 2); i.add(0, bowed_bronze(float(hz(D5)), q.bar * 2 - .1, 1), .3); swell(i, q.bar * 2 - .02, 98, 3.2, .5); 
    for un in range(12, 24): i.add(un * q.u, tymp('tek' if un % 3 else 'doum', .3 + .05 * (un - 12), r, 136), .7)
    return lay(drone=(q.fx(d, .14, 1.2, 6000), -25), pulse=(q.fx(p, .1, 1.2, 10000), -19.5), metal=(q.fx(m, .25, 1, 9500, room='olympus'), -25), melody=(q.fx(v, .24, 1.2, 8000), -20.5), intro=(q.fx(i, .3), -20), end=fin(q, 'pipes'))

@cue('forge', E8, 7, [0, 2, 3, 5], 4, 'forge', 'fight', -16.5)
def forge(q):   # long short long long: three hammers on three anvils, a bellows between them, and one low grinding note
    r = q.r; d = q.can(28, 1)
    for b in range(0, 28, 4): s = (0, 0, -2, 0, 1, 0, None)[b // 4]; s is not None and bowed(d, q.t(b), q.bar * 3.5, D1 + 12 + s, .15, .15, .3, .6, 4, 9, 1300, r, None, 3.2)
    for b in range(0, 28, 2): d.add(q.t(b, 5), breath(1.0, True, r, 'o', .55), .22); d.add(q.t(b + 1, 2), breath(1.3, False, r, 'u', .55), .26)
    p = q.can(28, 1); A, B, C, G = Man(r, .005), Man(r, .006), Man(r, .005), Man(r)
    for b in range(28):
        sec = b // 4 % 7
        for un, v in ((0, .95), (2, .5), (3, .8), (5, .7)): beatdrum(p, G, q.t(b, un), v, 0 if un == 0 else 1, .7, 36.7 if un in (0, 3) and sec != 6 else None)
        for un, v in ((0, .8), (3, .55), (5, .6)): p.add(A(q.t(b, un)), anvil(float(hz(D4)) * 1.003, A.v(v), r, .5), .55)
        if sec % 2: 
            for un in (1, 2, 4, 6): p.add(B(q.t(b, un)), anvil(float(hz(D4 + 7)), B.v(.5), r, .35), .36)
        if b % 4 == 3:
            for un in (5, 5.5, 6, 6.5): p.add(C(q.t(b, un)), anvil(float(hz(D5)), C.v(.6), r, .3), .34)
        if sec == 6: p.add(G(q.t(b, 2)), stomp(.7, r), .5); p.add(G(q.t(b, 5)), stomp(.8, r), .5)
    m = q.can(36)
    for b in range(36):
        if b % 2 == 0: bronze(m, q.t(b), D3 + (0, -2, 0, 1, 0, 3, 1, -2, 0)[b // 4], .7, r, 'boss', .3, -.3)
        for un in ((3,), (0, 5), (3,), (2, 5))[b % 4]: m.add(q.t(b, un), gong(round(236 * (1, 1.19, .84)[(b + un) % 3], 1), .7, 'shield', b % 3), .3 * r.uniform(.6, 1), r.uniform(-.7, .7))
        if b % 12 == 0: m.add(q.t(b), gong(52., .9, 'tam', b // 12), .5); swell(m, q.t(b), 52, 2.4, .4)
        if b % 12 == 7: n = int(1.1 * SR); m.add(q.t(b, 5), bp(r.standard_normal((n, 2)), 900, 4200) * (np.exp(-np.arange(n) / (.22 * SR)) * np.minimum(1, np.arange(n) / 900))[:, None], .16)   # (iron into water)
    hands_on(m, q, (10, 11, 22, 23, 34, 35)); v = q.can(36)
    for b0, deg in ((3, TH), (12, UP), (21, TH), (30, TH)):
        for a, e, m_ in theme(D3, deg, q.u * 2.3333): v.add(q.t(b0) + a, anvil(float(hz(m_ + 12)), .8, r, 1.3), .5, .15); n = int((e + .3) * SR); bowed(v, q.t(b0) + a, e + .3, m_ - 12 if m_ > D2 + 6 else m_, .15, .08, .25, .34, 4, 9, 1900, r, None, 3.4)
    men(v, 0, [(q.t(16 + b, un), q.u * dl * .7, D3 + s, 'a', .9, 'k') for b in range(4) for un, dl, s in ((0, 2, 0), (3, 2, 0), (5, 2, 1))], r, .4, men=12)
    i = pre(q.bar * 2.); 
    for k, un in enumerate((0, 7, 10, 12, 13)): i.add(un * q.u, anvil(float(hz(D4)), .5 + .1 * k, r, 1.), .6, (-.4, .4)[k % 2])
    i.add(q.bar * .8, breath(1.6, True, r, 'o', .5), .4); swell(i, q.bar * 2 - .02, 52, 2.6, .5)
    return lay(drone=(q.fx(d, .1, 1.8, 4200), -22), pulse=(q.fx(p, .16, 1.4, 9500), -18), metal=(q.fx(m, .16, 1.2, 9000), -22), melody=(q.fx(v, .18, 1.5, 8000), -20.5), intro=(q.fx(i, .2), -20), end=fin(q, 'anvil'))

@cue('wilds', E8 * .8, 10, [0, 2, 3, 5, 7, 8], 8, 'wood', 'fight', -17)
def wilds(q):   # long short long, twice: hands, cane, feet and two pipes. Nothing here is made of metal but the bells on their ankles
    r = q.r; d = q.can(24, 1)
    for b in range(0, 24, 4):
        if b % 12 != 8: S = q.bar * 3.4; d.add(q.t(b), aulos([(0, S * .47, LO[0] * .5, .6), (S * .5, S * .47, LO[(0, 1, 0)[b // 4 % 3]] * .5, .6)], S + .2, r, slide=.1, buzz=.8), .3); d.add(q.t(b, .2), aulos([(0, S * .47, LO[5] * .5, .6), (S * .5, S * .47, LO[5] * .5, .6)], S + .2, r, buzz=.8), .34)
    p = q.can(24, 1); A, B, C, K = Man(r, .006), Man(r, .008), Man(r, .009), Man(r, .008)
    for b in range(24):
        hot = b % 8 >= 4
        for un, k, v in ((0, 'doum', .95), (2, 'tek', .55), (3, 'doum', .7), (5, 'doum', .8), (7, 'tek', .55), (8, 'tek', .7), (9, 'ka', .4)): p.add(A(q.t(b, un)), tymp(k, A.v(v), r, 112), .85)
        for un, k, v in ((1, 'ka', .4), (3, 'tek', .5), (4, 'tek', .45), (6, 'ka', .4), (8, 'doum', .5)): hot and p.add(B(q.t(b, un)), tymp(k, B.v(v), r, 148), .7)
        for un in ((0, 2, 3), (0, 2, 3, 5, 6, 7, 8))[hot]: p.add(K(q.t(b, un)), krot(K.v(.55 if un % 5 else .75), r), .5)
        p.add(C(q.t(b)), stomp(.8, r, 10, .022), .7); p.add(C(q.t(b, 5)), stomp(.6, r, 10, .022), .6)
        if b % 8 == 7: 
            for i, un in enumerate((5, 6, 7, 7.5, 8, 8.5, 9, 9.5)): p.add(B(q.t(b, un)), tymp('tek', .35 + .08 * i, r, 124), .8)
    m = q.can(32)
    for b in range(32):
        for un in ((0, 3, 5, 8), (0, 5), (0, 3, 5, 8), (0, 2, 3, 5, 7, 8))[b % 4]: m.add(q.t(b, un) + r.normal(0, .008), krot(.35, r, True), .3, r.uniform(-.6, .6)); r.random() < .4 and bronze(m, q.t(b, un), D5 + 19 + r.choice([0, 3, 5]), .3, r, 'kymb', .02, r.uniform(-.8, .8))
        if b % 8 == 0: close(m, q.t(b), 82, r, .5, 1300)
        if b % 4 == 2: strum(m, q.t(b, 5), [D3, D3 + 7, D4, D4 + 3 + (b % 8 == 6)], r, 'lyre', .7, .3, .014, .4); strum(m, q.t(b, 8), [D4 + 7, D4, D3 + 7], r, 'lyre', .5, .24, .012, .4)
    v = q.can(32); H = 69 + 12 * np.log2(HI / A4); ph = [[4, 5, 4, 3, 4, 2], [4, 5, 6, 5, 4, 3], [6, 7, 6, 5, 6, 4], [8, 7, 6, 5, 4, 4]]; us = (0, 2, 3, 5, 7, 8)
    def dance(b0, order, vv=.8): N = [(q.t(b, un), q.u * (2, 1, 2, 2, 1, 2)[i] * .9, H[ph[o][i]], vv) for b, o in enumerate(order) for i, un in enumerate(us) if not (o == 3 and i == 5)]; pipes(v, q.t(b0), N, r, .42, slide=.025, buzz=1.2)
    dance(0, [0, 1, 0, 3]); dance(4, [2, 1, 0, 3]); dance(16, [2, 2, 1, 3], .9); dance(28, [0, 1, 2, 3], .9)
    pipes(v, q.t(8), [(a, e, m_, .9) for a, e, m_ in full(D4)], r, .44, buzz=1.2)
    men(v, 0, [(q.t(20 + b, un), q.u * dl, D3 + s, w, .9, c) for b in range(4) for un, dl, s, w, c in ((0, 1.7, 0, 'e', ''), (2, .8, 0, 'o', 'k'), (3, 1.8, (3, 0, 5, 0)[b], 'e', ''))], r, .42, men=11, cents=24, spread=.03, k=1.12)
    i = pre(q.bar * 2)
    for un in (0, 2, 3, 5, 7, 8): i.add(un * q.u, krot(.5, r), .6, -.3)
    for un in (10, 12, 13, 15, 16, 17, 18, 18.5, 19, 19.5): i.add(un * q.u, tymp('tek' if un % 5 else 'doum', .5 + .02 * un, r, 112), .8, .2)
    i.add(q.bar, aulos([(0, q.bar * .9, HI[4], .9)], q.bar, r), .4)
    return lay(drone=(q.fx(d, .16, 1.1, 4000), -26), pulse=(q.fx(p, .18, 1.2, 10000), -18.5), metal=(q.fx(m, .16, 1., 9500), -27), melody=(q.fx(v, .22, 1.1, 8000), -20.5), intro=(q.fx(i, .2), -20), end=fin(q, 'dance'))

@cue('city', E8, 8, [0, 1, 2, 4, 5, 6], 8, 'street', 'fight', -16.5)
def city(q):   # short short long: the step the Spartans marched in. Feet, spears on shields, and men's voices in a street
    r = q.r; d = q.can(24, 1)
    for i, b in enumerate(range(0, 24, 2)):
        s = (0, -2, -7, 0)[i % 4]
        if i % 4 != 3: men(d, q.t(b), [(0, q.bar * 1.85, D2 + s, 'o', .8), (.1, q.bar * 1.8, D2 + s + 7, 'o', .5)], r, .5, men=10, cents=13); i % 4 == 0 and bowed(d, q.t(b), q.bar * 1.8, D1 + 12 + s, .13, .2, .3, .4, 3, 7, 900, r)
    p = q.can(24, 1); A, G = Man(r, .006), Man(r)
    for b in range(24):
        hot = b // 8
        for un, v in ((0, .5), (1, .5), (2, .95), (4, .5), (5, .5), (6, .85)): p.add(q.t(b, un), stomp(v, r, 16 if v > .6 else 9), .8)
        for un, v in ((0, .5), (1, .45), (2, .9), (4, .45), (5, .5), (6, .8)): (hot or un in (2, 6)) and beatdrum(p, G, q.t(b, un), v, 1 if v < .6 else 0, .62, 36.7 if un == 2 and b % 4 < 3 else None)
        if hot == 2: 
            for un in range(16): p.add(A(q.t(b, un / 2)), tymp('tek' if un % 4 else 'doum', .32 + .15 * (un % 4 == 0), r, 150), .45)
        if b % 8 == 7: [beatdrum(p, G, q.t(b, un), .5 + .06 * k, 2, .6) for k, un in enumerate((4, 5, 5.5, 6, 6.5, 7, 7.5))]
    m = q.can(32); sh = [214., 236., 262., 290.]
    for b in range(32):
        for un, v in ((2, .8), (6, .7)): [m.add(q.t(b, un) + r.uniform(0, .022), gong(sh[j], round(v, 1), 'shield', int(r.integers(3))), .2 * r.uniform(.6, 1.1), (-.8, -.3, .3, .8)[j]) for j in range(4) if r.random() < .8]
        if b % 8 in (6, 7): [m.add(q.t(b, un), gong(sh[int(r.integers(4))], .5, 'shield', int(r.integers(3))), .13, r.uniform(-.8, .8)) for un in (0, 1, 3, 4, 5, 7)]
        if b % 4 == 0: bronze(m, q.t(b), D3 + (0, -7)[b // 4 % 2], .7, r, 'boss', .26)
        if b % 16 == 0: m.add(q.t(b), gong(62., .9, 'tam', b // 16), .4)
    for b in range(8, 12): [bronze(m, q.t(b, un), D4 + 7, .8, r, 'boss', .16, .6) for un in range(0, 8, 2)]   # (somebody beating the alarm, on the best bronze he has)
    hands_on(m, q, (15, 23, 31)); v = q.can(32); w = ['i', 'a', 'o', 'e', 'e']; cs = ['', 'k', 'r', 'p', 's']
    men(v, 0, [(q.t(b, un), q.u * dl, D3 + s, x, vv, c) for b in (0, 1, 4, 5, 24, 25, 28, 29) for un, dl, s, x, vv, c in ((0, .8, 0, 'e', .7, ''), (1, .8, 0, 'e', .7, 'l'), (2, 1.8, 3 if b % 2 else 0, 'u', .95, 'l'), (4, .8, 0, 'e', .7, ''), (5, .8, 0, 'e', .7, 'l'), (6, 1.8, 0, 'u', .95, 'l'))], r, .5, men=16, spread=.03, cents=20)   # (eleleu: what they shouted going in)
    men(v, q.t(8), [(a, e * .96, m_, 'aoa'[i % 3], .85, 'r' if i % 2 else '') for i, (a, e, m_) in enumerate(full(D3))], r, .55, men=16)
    men(v, q.t(17), [(a, e * .97, m_, w[i], .95, cs[i]) for i, (a, e, m_) in enumerate(theme(D3))], r, .6, men=16); men(v, q.t(17), [(a, e * .97, m_, w[i], .8, cs[i]) for i, (a, e, m_) in enumerate(theme(D3 - 5, [-2, 0, 5, 3, 5]))], r, .35, men=8)
    pipes(v, q.t(21), [(a, e, m_, .9) for a, e, m_ in theme(D4, last=3)], r, .28)
    i = pre(q.bar * 2); [i.add(un * q.u, stomp(.4 + .035 * un, r, 16), .9) for un in (0, 1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14)]; [i.add(un * q.u + r.uniform(0, .02), gong(sh[k % 4], .6, 'shield', k % 3), .3, r.uniform(-.7, .7)) for k, un in enumerate((6, 6, 10, 10, 14, 14, 14))]
    return lay(drone=(q.fx(d, .14, 1.2, 4500), -23), pulse=(q.fx(p, .16, 1.3, 9000), -18.5), metal=(q.fx(m, .18, 1.1, 9000), -22.5), voice=(q.fx(v, .2, 1.2, 7500), -20), intro=(q.fx(i, .25), -20), end=fin(q, 'men'))

@cue('pit', BEAT * 2, 4, [0, 2], 4, 'tartarus', 'calm', -22)
def pit(q):   # Tartarus. Nothing keeps time here but a heart, and it is not sure of itself
    r = q.r; d = q.can(12, 1)
    for b, s, z in ((0, 0, -.5), (4, -.63, .0), (8, .5, -1)): n = int(q.bar * 3.4 * SR); u = np.linspace(0, 1, n); d.add(q.t(b), throat(hz(D1 + s + (z - s) * u), np.sin(np.pi * u) ** .8, r, .75, ('u', 'a'), .1 + .5 * np.sin(np.pi * u * 2) ** 2, .8, .2), .4); bowed(d, q.t(b), q.bar * 3.6, D1 + s, .12, .4, .4, .4, 3, 10, 700, r, D1 + z)
    d.add(q.t(3), breath(3.2, True, r, 'u', .55), .16); d.add(q.t(7, 1), breath(3.8, False, r, 'o', .5), .18); d.add(q.t(11, 1), breath(3.0, True, r, 'a', .5), .15)
    p = q.can(16, 1)
    for b in range(16):
        if b % 8 == 7: continue
        o = r.normal(0, .09); p.add(q.t(b) + abs(o), drum(44, .7, .8, r, 1.1, .12, .02), .8); p.add(q.t(b, .42) + abs(o), drum(41, .45, .7, r, 1.1, .1, .02), .7)
        if b % 4 == 2: t = q.t(b, r.uniform(1, 3)); [p.add(t + k * .23 * .8 ** k * 1.4, stone(.5 * .75 ** k, r, 420), .35) for k in range(5)]
    m = q.can(16)
    for b, f in ((4, 49), (10, 41), (16, 58)): swell(m, q.t(b), f, 7., .5, 'tam', .7, b % 3)
    for b in (1, 6, 13): m.add(q.t(b), bowed_bronze((311., 207.5, 233.)[b % 3], 7., b), .13, r.uniform(-.6, .6)); m.add(q.t(b, 1), bowed_bronze((311., 207.5, 233.)[b % 3] * 1.029, 6.5, b + 1), .1, r.uniform(-.6, .6))
    for b in (3, 8, 12): close(m, q.t(b, 1), 46, r, .7, 500)
    for b in (5, 14): t = q.t(b); [m.add(t + k * r.uniform(.05, .1), gong(410. + 60 * (k % 4), .3, 'shield', k % 3), .06, -.6 + .1 * k) for k in range(12)]   # (a chain let run)
    v = q.can(16)
    for b, c in ((2, (0, .63, -4.98)), (9, (0, 1.12, -7))): men(v, q.t(b), [(k * 1.6, q.bar * 2.4 - k * 1.2, D2 + 12 + s, 'umo'[k], .6 - .1 * k) for k, s in enumerate(c)], r, .4, men=9, cents=20, scoop=90)
    for a, e, m_ in theme(D2 + 12, [-1.12, 0, 7.02, 6.4, 0], q.u * 1.1, 3): men(v, q.t(13) + a, [(0, e * .8, m_ - 12, 'u', .5)], r, .22, men=5, cents=22, breath=.3)
    i = pre(6.2); swell(i, 6.2, 41, 6., .7, 'tam', .8); i.add(6.2, sub(34., 1, 2.4), .9); i.add(6.22, drum(44, .8, .9, r, 1.1, .12, .02), .8)
    e = once(8.); close(e, 0, 46, r, .8, 500); e.add(.1, breath(3.4, False, r, 'u', .5), .3)
    return lay(drone=(q.fx(d, .2, 1.4, 2600, 5), -26), pulse=(q.fx(p, .3, 1.2, 5000), -26), metal=(q.fx(m, .4, 1, 6000), -29), voice=(q.fx(v, .5, 1, 4500), -28), intro=(q.fx(i, .4), -23), end=(q.fx(e, .4), -26))

@cue('titan', E8, 8, DOCH, 8, 'field', 'fight', -15.5)
def titan(q):   # hand to hand with something the size of a hill: the theme beaten out as the metre of terror, and the bass falling D C B G
    r = q.r; d = q.can(24, 1); fall = FALL
    for i, b in enumerate(range(0, 24, 2)):
        s = fall[i % 4]
        if i // 4 == 1 and i % 4 > 1: continue
        for un, dl in ((0, 1), (1, 2), (3, 2), (5, 1), (6, 2)): bowed(d, q.t(b, un), q.u * dl * .98, D1 + 12 + s, .15, .05, .2, .5, 4, 9, 1500, r, None, 3.)
        bowed(d, q.t(b + 1), q.bar * .95, D1 + 12 + s, .14, .1, .35, .5, 4, 9, 1300, r, D1 + 12 + s + (.63 if i % 2 else 0), 3.)
    p = q.can(24, 1); A, B, C = Man(r, .006), Man(r, .007), Man(r, .009)
    for b in range(24):
        sec = b // 8; low = 36.7 * 2 ** (fall[b // 2 % 4] / 12)
        for un, v in ((0, .6), (1, .95), (3, .9), (5, .6), (6, 1.)): beatdrum(p, A, q.t(b, un), v, 0, .85, low if not (sec == 1 and b % 4 > 1) else None); sec and beatdrum(p, B, q.t(b, un), v * .7, 1, .5)
        if sec == 2: [beatdrum(p, C, q.t(b, un), .5, 2, .45) for un in (2, 4, 7, 7.5)]
        if b % 2: p.add(C(q.t(b, 7)), stomp(.9, r, 18), .8)
        if b % 8 == 7: [beatdrum(p, C, q.t(b, 4 + k * .5), .5 + .06 * k, 1, .6) for k in range(8)]
    m = q.can(32)
    for b in range(32):
        if b % 2 == 0: bronze(m, q.t(b, 1), D3 + fall[b // 2 % 4], .8, r, 'boss', .3, (-.4, .4)[b // 2 % 2])
        if b % 8 == 0: m.add(q.t(b), gong((49., 58.)[b // 8 % 2], 1., 'tam', b // 8 % 3), .5); swell(m, q.t(b), 58, 2.8, .4)
        [m.add(q.t(b, un), gong(196. * (1, .89)[b % 2], .7, 'shield', int(r.integers(3))), .2, r.uniform(-.7, .7)) for un in ((1, 6), (3,), (1, 3, 6), (0, 6))[b % 4]]
        if b % 16 == 12: m.add(q.t(b), gong(41., .9, 'plate', b // 16), .3)
    hands_on(m, q, (7, 15, 22, 23, 31)); v = q.can(32); en = [-1.12, 0, 7.02, 5.8, 0]
    men(v, q.t(1), [(a, e * .96, m_, 'uaoau'[i], .95, 'k' if i == 2 else '') for i, (a, e, m_) in enumerate(theme(D3, en, BEAT))], r, .5, men=16, cents=17)
    men(v, q.t(5), [(a, e * .96, m_, 'uoaou'[i], .9) for i, (a, e, m_) in enumerate(theme(D3, [1.12, 0, -7, -4.98, 0], BEAT, 4))], r, .5, men=16, cents=17)
    for a, e, m_ in theme(D3, last=6): v.add(q.t(17) + a, horn([(0, e * .96, float(hz(m_)), 1.)], e + .3, r, 1.3), .5, -.2); v.add(q.t(17) + a + .02, horn([(0, e * .96, float(hz(m_ - 12)), 1.)], e + .3, r, 1.), .4, .3)
    pipes(v, q.t(8), [(a, e, m_, .95) for a, e, m_ in full(D4)], r, .36, buzz=1.3); men(v, q.t(24), [(a, e * .96, m_, 'aoa'[i % 3], .95, 'r' if i % 2 else '') for i, (a, e, m_) in enumerate(full(D3))], r, .55, men=18)
    i = pre(q.bar * 3); swell(i, q.bar * 3 - .02, 49, 5.5, .7, 'tam', 1.); i.add(.2, throat(line(4, [(0, D1 + 5), (2, D1)], .8), np.sin(np.pi * np.linspace(0, 1, 4 * SR)) ** 1.2, r, .8, ('o', 'a'), np.linspace(0, 1, 4 * SR)), .5); [i.add(q.bar * 2 + un * q.u, war(.6 + .05 * un, 0, r), .8) for un in (0, 1, 3, 5, 6)]
    return lay(drone=(q.fx(d, .1, 1.7, 4000), -20.5), pulse=(q.fx(p, .12, 1.5, 8000), -17.5), metal=(q.fx(m, .2, 1.2, 8500), -21.5), voice=(q.fx(v, .22, 1.2, 7500), -19), intro=(q.fx(i, .25, 1.3), -19), end=fin(q, 'grief'))

@cue('talk', BEAT * 2, 4, [0, 2], 4, 'olympus', 'calm', -27)
def talk(q):   # a Titan who would rather speak. Low strings, far under a voice; the theme upside down, one note to a breath
    r = q.r; d = q.can(12, 1); d.add(0, freeze(19.8, 24.5, d.secs, .55, 0, r), .16)
    for b, m in ((0, D2), (4, D2 - 3), (8, D2 - 7)): bowed(d, q.t(b), q.bar * 3.7, m, .12, .4, .45, .5, 4, 6, 700, r); bowed(d, q.t(b, 2), q.bar * 3, m + 7, .115, .5, .4, .26, 3, 6, 800, r)
    p = q.can(16, 1); A = Man(r, .02)
    for b in range(16):
        s = (0, 0, -3, -7)[b // 4]
        for un, o, v in ((0, 0, .5), (1.5, 7, .3), (2.5, 12, .3))[:3 if b % 2 == 0 else 1]: pl(p, A(q.t(b, un)), D2 + s + o, r, 'low', v, .5)
    m = q.can(16)
    for b in range(0, 16, 4): close(m, q.t(b, 2), (55, 62, 46, 55)[b // 4], r, .6, 480)
    v = q.can(16); up = [2.04, 0, -7, -4.98, 0]
    for i, (b, un) in enumerate(((1, 3), (2, 0), (5, 0), (6, 3), (7, 0))): pl(v, q.t(b, un), D3 + up[i], r, 'lyre', .5, .5); pl(v, q.t(b, un) + .03, D3 + up[i] - 12, r, 'low', .4, .3)
    pipes(v, q.t(11), [(0, q.bar * .8, D3 + 7, .4), (q.bar * .84, q.bar * 1.7, D3 + 12, .45)], r, .14, D3 + 12, buzz=.5)
    e = once(6.); pl(e, 0, D2, r, 'low', .6, .7); pl(e, .05, D2 + 7, r, 'low', .5, .5); close(e, .1, 55, r, .5, 500)
    return lay(drone=(q.fx(d, .18, 1.1, 2200), -31), pulse=(q.fx(p, .18, 1, 4500), -33), metal=(q.fx(m, .25, 1, 4000), -36), melody=(q.fx(v, .35, 1, 4500), -34), end=(q.fx(e, .3), -30))

@cue('dawn', S16, 16, GROOVE, 8, 'olympus', 'calm', -18)
def dawn(q):   # it is over and the sun is coming. The whole tune, for the first time, over the song's own bass, with the third made major
    r = q.r; d = q.can(24, 1); d.add(0, freeze(228, 236, d.secs, .5, 0, r), .14)
    for i, b in enumerate(range(0, 24, 2)):
        s = BASS[i % 4]; (i % 8 != 7) and bowed(d, q.t(b), q.bar * 1.97, D2 + s, .13, .3, .3, .6, 4, 6, 1500, r); men(d, q.t(b), [(0, q.bar * 1.95, D3 + s, 'o', .6), (.1, q.bar * 1.9, D3 + (4 if s in (0,) else 5 if s == -7 else 2) - (0), 'o', .45)], r, .3, men=8, spread=.09)
    p = q.can(24, 1); A, B = Man(r, .009), Man(r, .012)
    for b in range(24):
        s = BASS[b // 2 % 4]; ch = {0: [0, 7, 12, 16, 14], -2: [-2, 5, 10, 14, 12], -7: [-7, 0, 5, 12, 9]}[s]
        for i, un in enumerate(GROOVE + [13]): pl(p, A(q.t(b, un)), D2 + 12 + ch[(i + b % 2) % 5], r, 'lyre', .55 if i == 0 else .4, .42)
        pl(p, B(q.t(b)), D2 + s, r, 'low', .6, .5); b % 2 and pl(p, B(q.t(b, 9)), D2 + s + 7, r, 'low', .45, .4)
        if b >= 8: b % 2 == 0 and p.add(B(q.t(b)), tymp('doum', .5, r, 88), .6)
        if b >= 16: [p.add(B(q.t(b, un)), tymp(k, .3, r, 104), .5) for un, k in ((6, 'doum'), (9, 'tek'), (12, 'tek'))]
    m = q.can(32)
    for b in range(0, 32, 2): bronze(m, q.t(b), D3 + BASS[b // 2 % 4] + (12 if b % 4 else 0), .5, r, 'boss', .26, (-.3, .3)[b // 2 % 2])
    for b in range(1, 32, 2): bronze(m, q.t(b, (0, 6, 12)[b % 3]), D5 + 12 + (0, 4, 7, 0, 9, 7, 4, 2)[b // 2 % 8], .4, r, 'kymb', .05, r.uniform(-.7, .7))
    for b in (0, 16): m.add(q.t(b, .1), gong(62., .8, 'tam', b // 16), .36); swell(m, q.t(b), 62, 4.5, .36, 'tam', .7)
    v = q.can(32); w = 'iaoeeaoiaoee'
    pipes(v, 0, [(a, e, m_, .7) for a, e, m_ in full(D4)], r, .42); men(v, q.t(8), [(a, e * .97, m_, w[i], .8, 'r' if i in (2, 7) else '') for i, (a, e, m_) in enumerate(full(D3))], r, .5, men=14)
    men(v, q.t(16), [(a, e * .97, m_, w[i], .95, 'r' if i in (2, 7) else '') for i, (a, e, m_) in enumerate(full(D3))], r, .5, men=16); men(v, q.t(16), [(a, e * .97, m_ + (4 if m_ - D3 in (0, 5) else 3), w[i], .7) for i, (a, e, m_) in enumerate(full(D3))], r, .28, men=8, k=1.1); pipes(v, q.t(16), [(a, e, m_, .85) for a, e, m_ in full(D4)], r, .34)
    for a, e, m_ in theme(D4): pl(v, q.t(25) + a, m_, r, 'harp', .7, .5); pl(v, q.t(25) + a, m_ - 12, r, 'lyre', .6, .3)
    for a, e, m_ in theme(D4, [-2, 0, 4, 2, 0]): pl(v, q.t(29) + a, m_, r, 'harp', .5, .4, .3)
    i = pre(q.bar * 4); i.add(.0, bowed_bronze(float(hz(D5)), q.bar * 4, 2), .12); swell(i, q.bar * 4 - .02, 62, 6.5, .4, 'tam', .7)
    for a, e, m_ in theme(D4, k=BEAT * 1.0, last=4): pl(i, q.bar * 1 + a, m_, r, 'lyre', .6, .7)
    e = once(11.); [pl(e, k * .11, D2 + s, r, 'harp', .6, .5, -.3 + .1 * k) for k, s in enumerate((0, 7, 12, 16, 19, 24))]; men(e, .3, [(0, 5, D3, 'o', .7), (.1, 5, D3 + 4, 'o', .5), (0, 5, D2, 'o', .7)], r, .4); bronze(e, .02, D3, .5, r, 'boss', .4); e.add(.05, gong(62., .5, 'tam', 1), .3)
    return lay(drone=(q.fx(d, .2, 1.1, 4500), -25), pulse=(q.fx(p, .16, 1.1, 8000), -25), metal=(q.fx(m, .22, 1, 8500), -28), voice=(q.fx(v, .34, 1.1, 7500), -21), intro=(q.fx(i, .3), -25), end=(q.fx(e, .35), -22))

@cue('mercy', BEAT, 6, [0, 3], 4, 'court', 'calm', -25)
def mercy(q):   # Memory pleads. The song runs backwards behind her lyre, and the lyre answers it the right way round
    r = q.r; d = q.can(16, 1); d.add(0, freeze(166.5, 169, d.secs, .6, 0, r), .2); bowed(d, q.t(0), q.bar * 3.6, D2, .12, .4, .4, .4, 2, 5, 900, r); bowed(d, q.t(8), q.bar * 3.6, D2 - 3, .12, .4, .4, .4, 2, 5, 900, r)
    p = q.can(16, 1); A = Man(r, .02)
    for b in range(16): s = (0, 0, -2, -2, -3, -3, -7, 0)[b % 8]; [pl(p, A(q.t(b, un)), D3 + s + o, r, 'lyre', v, .45) for un, o, v in ((0, 0, .5), (1, 7, .3), (2, 12, .35), (3, 15 if s == 0 else 12, .4), (4, 12, .3), (5, 7, .25)) if not (b % 4 == 3 and un > 2)]
    m = q.can(16)
    for t0, a, b in ((0, 182.45, 190.4), (8, 190.4, 197.3)): y = song(a, b)[::-1] * np.r_[np.linspace(0, 1, int((b - a) * SR * .8)), np.linspace(1, 0, int((b - a) * SR) - int((b - a) * SR * .8))][:, None]; m.add(q.t(t0), lp(hp(y, 260), 2600), .3)
    for b in (4, 12): close(m, q.t(b), 74, r, .3, 700)
    v = q.can(16); H = [(a, e, m_, .5) for a, e, m_ in theme(D4, k=BEAT * 1.5, last=4)]
    for a, e, m_, vv in H: pl(v, q.t(5) + a, m_, r, 'harp', .55, .6); 
    v.add(q.t(9), fiddle([(a + BEAT * 1.5, e, m_, .7) for a, e, m_, _ in H], 26 * BEAT * 1.0 + 1, r, vib=5, depth=11, top=3200, bite=.3), .34, .1)
    for a, e, m_ in theme(D3, TH[::-1], BEAT * 1.0): pl(v, q.t(14) + a, m_, r, 'lyre', .4, .4, -.2)
    e = once(7.); [pl(e, k * .5 * 1.12 ** k, D4 + s, r, 'harp', .5, .6) for k, s in enumerate((7, 5, 0))]; close(e, 1.2, 62, r, .3)
    return lay(drone=(q.fx(d, .2, 1.1, 3000), -31), pulse=(q.fx(p, .22, 1, 6500, 5), -29), metal=(q.fx(m, .3, 1.2, 4500, 6), -31), melody=(q.fx(v, .34, 1, 7000), -28), end=(q.fx(e, .35), -27))

@cue('dead', BEAT * 2, 4, [0], 4, 'cave', 'calm', -26)
def dead(q):   # they have no time any more. One pipe where there should be two
    r = q.r; d = q.can(12, 1); d.add(0, freeze(265, 270, d.secs, .6, -12, r), .2); bowed(d, q.t(1), q.bar * 4, D2, .115, .5, .5, .4, 2, 9, 600, r, D2 - .5); bowed(d, q.t(7), q.bar * 4, D2 - 5, .115, .5, .5, .4, 2, 9, 600, r, D2 - 5.4)
    p = q.can(16, 1)
    for t, v in ((.4, .5), (9.3, .4), (10.0, .25), (23.7, .5), (37.1, .35), (38.2, .3), (52.6, .45)): p.add(t, tymp('doum', v, r, 78), .8)
    for t in (15., 44.): [p.add(t + r.uniform(0, 2.5), stone(.25, r, 900), .3) for _ in range(5)]
    m = q.can(16)
    for b, f in ((2, 62), (7, 49), (12, 55)): close(m, q.t(b, 1), f, r, .6, 600)
    for b in (5, 15): swell(m, q.t(b), 74, 6, .24, 'tam', .5)
    v = q.can(16); N = [(0, 1.7, 0), (2.1, 2.6, 7), (5.0, .6, 5.6), (5.7, 3.2, 3), (13.5, 2.0, 3), (15.7, 1.1, 0), (17., 3.8, -1.4), (30., .7, -2), (30.8, 2.4, 0), (33.4, 3.6, 7), (37.2, .8, 5), (38.2, 5., 0)]
    v.add(3., aulos([(a, e, hole(D4 + s), .5) for a, e, s in N], 45., r, mouth=.74, sag=80, slide=.12, buzz=.6), .5, -.2)
    for t in (24., 50.): men(v, t, [(0, 4.5, D3, 'u', .4), (.6, 4, D3 + 3, 'u', .3)], r, .16, men=6, breath=.5, cents=24)
    e = once(6.); e.add(0, aulos([(0, 3.2, hole(D4), .4)], 4, r, mouth=.74, sag=120, buzz=.6), .5); close(e, .2, 49, r, .5, 500)
    return lay(drone=(q.fx(d, .25, 1.1, 2200, 5), -31), pulse=(q.fx(p, .3, 1, 5000), -34), metal=(q.fx(m, .35, 1, 5000), -34), melody=(q.fx(v, .5, 1, 5500, 5), -28.5), end=(q.fx(e, .5), -29))

# ═════════ endings: the last three notes, each on its own blow, and the room left to finish it ════════════════════════════════
def fin(q, how, secs=9., loud=-18.):
    r = rg('fin', q.name); e = once(secs); b = q.u * max(1, round(.5 / q.u)); T0 = [0, b * 2, b * 3]; N = [(D3 + 7, 0), (D3 + 5, 1), (D3, 2)]
    for m, i in N:
        t = T0[i]; big = i == 2; L = (b * 1.9, b * .95, 4.2)[i]; e.add(t, war(1. if big else .8, 0, r), .7); e.add(t, sub(36.7 * (1 if big else 1.335 if i else 1.5), .9, 1.8 if big else .7), .5)
        if how in ('men', 'grief', 'conch', 'throat'): men(e, t, [(0, L, m, 'o' if big else 'a', .9), (0, L, m - 12, 'o' if big else 'a', .8)] + ([(.1, L, D3 + (3 if how in ('grief', 'throat') else 7), 'o', .5)] if big else []), r, .45, men=16)
        if how == 'conch': e.add(t, horn([(0, L, float(hz(m)), 1.)], L + .3, r), .4, -.3)
        if how in ('pipes', 'dance'): pipes(e, t, [(0, L, m + 12, .9)], r, .45, buzz=1.2)
        if how == 'dance': big or e.add(t, stomp(1, r), .8); strum(e, t, [m - 12, m - 5, m, m + 7], r, 'lyre', .8, .4)
        if how == 'anvil': e.add(t, anvil(float(hz(m + 12)), .9, r, 1.6), .6); bowed(e, t, L, m - 12, .15, .06, .5, .5, 4, 8, 1600, r, None, 3.2)
        if how == 'grief': e.add(t, horn([(0, L, float(hz(m)), .9)], L + .3, r, .8), .3, .3)
        bronze(e, t, m, .8 if big else .6, r, 'boss', .36, (-.3, .3, 0)[i])
    e.add(T0[2], gong(55., 1., 'tam', 1), .7); e.x[int(-1.5 * SR):] *= cosfade(int(1.5 * SR), False)[:, None]
    return (q.fx(e, .28, 1.2, 9500), loud)
