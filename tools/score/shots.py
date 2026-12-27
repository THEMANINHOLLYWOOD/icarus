# The short sounds: stings, the nine warnings before a blow, eleven throats, and the drum that beats a monster's name.
# Each file is several sounds one after another; index.json says where each begins, how long it is, and how loud to play it.
from cues import *
NAMES = ['sting', 'fate', 'tell', 'sign'] + ['beast-' + v for v in 'roar bellow hiss growl bark bronze stone breath moan shriek whisper'.split()]
def mono(y): return y if y.ndim == 1 else y.mean(1) * 1.2
def loudest(x):   # the loudest 0.4 s of it, in LUFS
    x = x[:, None] if x.ndim == 1 else x; p = (kw(x) ** 2).mean(1); n = int(.4 * SR); p = np.r_[p, np.zeros(n)]; c = np.cumsum(p); return float(-.691 + 10 * np.log10((c[n:] - c[:-n]).max() / n * 2 + 1e-12))
def ramp(n): return np.linspace(0, 1, n)
def syn(secs, *parts):   # (when, sound, how much) laid on one line
    c = Can(secs, False, 1); [c.add(t, y, g) for t, y, g in parts]; return c.x[:, 0]

# ── stings ──
def stings():
    r = rg('sting'); out = {}; wet = lambda c, room='field', w=.25, lo=32: hp(hall(c.x / (np.abs(c.x).max() + 1e-9) * .8, room, w, False), lo)
    def put(n, secs, fn, target, room='field', w=.25, takes=1):
        for k in range(takes): c = once(secs); fn(c, k, rg('sting', n, k)); y = wet(c, room, w); y[-int(.25 * secs * SR):] *= cosfade(int(.25 * secs * SR), False)[:, None]; out.setdefault(n, []).append((y, target))
    put('gong', 6.5, lambda c, k, r: c.add(0, gong((62., 49.)[k], .85, 'tam', k), .9), -17, 'olympus', .25, 2)
    def hit(c, k, r): c.add(0, war(.9, 1, r), .8); c.add(0, gong((214., 236., 262., 196.)[k], .8, 'shield', k % 3), .3); c.add(.004, stone(.9, r, 900), .5); c.add(0, sub(58, .7, .35), .5)
    put('hit', .9, hit, -18, 'street', .12, 4)
    def weak(c, k, r): c.add(0, war(1., 0, r), .6); bronze(c, 0, D4 + (0, 7)[k], .9, r, 'boss', .5); bronze(c, .01, D5 + 12 + (0, 7)[k], .7, r, 'kymb', .3); c.add(0, anvil(float(hz(D5 + (0, 7)[k])), .8, r, .8), .3); c.add(.05, stone(.7, r, 2200), .3)
    put('weak', 2.6, weak, -16, 'field', .25, 2)
    def choice(c, k, r): close(c, 0, 74, r, .6, 700); pl(c, .0, D3, r, 'low', .6, .6); pl(c, .16, D3 + 7, r, 'lyre', .55, .5)
    put('choice', 2.2, choice, -23, 'court', .3)
    def thread(c, k, r): pl(c, 0, D4 - 2, r, 'harp', .5, .5); pl(c, .34, D4, r, 'harp', .6, .6); c.add(.1, bowed_bronze(float(hz(D5)), 2.6, 1, (1, 2.02, 2.93)), .16)
    put('thread', 3.2, thread, -23, 'olympus', .4)
    def wings(c, k, r):
        for i in range(3): L = .34 - .03 * i; n = int(L * SR); u = ramp(n); y = bp(r.standard_normal(n), 70, 520) * np.sin(np.pi * u ** .8) ** 1.6; c.add(.04 + i * (.33 - .03 * k), norm(y, .8), .8 - .1 * i, (-.3, .3, 0)[i]); c.add(.04 + i * (.33 - .03 * k) + L * .55, drum(70, .5, .1, r, 1.1, .3, .1), .35)
    put('wings', 1.4, wings, -21, 'field', .12, 2)
    put('lyre', 2.8, lambda c, k, r: strum(c, 0, [D3 + x for x in ((0, 7, 12, 15), (-2, 5, 10, 12), (0, 7, 12, 16))[k]], r, 'lyre', .7, .5, .035), -21, 'court', .3, 3)
    return out
def fates():
    out = {}
    def put(n, secs, fn, target, room, w):
        c = once(secs); fn(c, rg('fate', n)); y = hp(hall(c.x / (np.abs(c.x).max() + 1e-9) * .8, room, w, False), 30); y[-int(.3 * secs * SR):] *= cosfade(int(.3 * secs * SR), False)[:, None]; out[n] = [(tape(y, 1.2, False, 0), target)]
    def phase(c, r):   # something in it gives, or wakes
        c.add(0, gong(41., 1., 'tam', 1), .8); c.add(0, war(1., 0, r), .8); c.add(0, sub(32.7, 1., 2.2), .7); c.add(.02, gong(73.4, .9, 'plate', 0), .35); [c.add(.05 + k * .06, stone(.8, r, 500), .4, r.uniform(-.7, .7)) for k in range(6)]
        men(c, .1, [(0, 3., D2, 'a', .9), (0, 3., D3 + 1, 'o', .7), (.1, 2.9, D3 - 5, 'o', .7)], r, .45, men=14, scoop=200); swell(c, 3.4, 98, 3, .4, 'tam', .8); c.add(3.4, war(.8, 0, r), .5)
    def kill(c, r):   # it falls, a long way
        for t, m in ((0, D3 + 7), (.5, D3 + 5), (.95, D3)): c.add(t, war(1., 0, r), .7); bronze(c, t, m, .8, r, 'boss', .4); men(c, t, [(0, .5 if t < .9 else 3.6, m, 'a' if t < .9 else 'o', .9), (0, .5 if t < .9 else 3.6, m - 12, 'o', .8)], r, .4, men=14)
        c.add(.95, gong(49., 1., 'tam', 2), .7); c.add(.95, sub(36.7, 1., 2.6), .6)
    def win(c, r):
        [pl(c, .09 * k, D3 + x, r, 'harp', .7, .55, -.4 + .14 * k) for k, x in enumerate((-12, -5, 0, 4, 7, 12))]; pipes(c, .75, [(a, e, m, .75) for a, e, m in theme(D4, k=.34, last=6)], r, .4); men(c, 2.1, [(0, 3.6, D3, 'o', .7), (.1, 3.4, D3 + 4, 'o', .5), (0, 3.6, D2, 'o', .7)], r, .36); bronze(c, 3.1, D3, .6, r, 'boss', .3); [pl(c, 3.12 + .07 * k, D3 + x, r, 'harp', .6, .4) for k, x in enumerate((0, 7, 12, 16))]
    def lose(c, r):   # upside down and going under
        for a, e, m in theme(D3, UP, .5, 4): pl(c, a + .5, m, r, 'low', .6 - .06 * a, .5)
        bowed(c, 0, 5.4, D2, .13, .08, .5, .6, 4, 9, 900, r, D2 - 2.4); close(c, 0, 46, r, .8, 500); c.add(0, war(.7, 0, r), .6); c.add(3.2, breath(2., False, r, 'u', .6), .16)
    def quake(c, r):
        n = int(4.2 * SR); u = ramp(n); e = np.minimum(1, u * 6) * (1 - u) ** 1.2; y = bp(r.standard_normal(n), 34, 90, 1) * (1 + .6 * lp(r.standard_normal(n), 7) / .02 * .03); c.add(0, norm(y * e, .9), .8); c.add(0, war(1., 0, r), .6); c.add(.05, creak(2.6, 26, r), .25)
        for _ in range(46): t = 3.4 * r.random() ** 1.5; c.add(t, stone(r.uniform(.3, .9), r, r.uniform(240, 800)), .5 * (1 - t / 4), r.uniform(-.9, .9))
    for a in (('phase', 6., phase, -13.5, 'field', .3), ('kill', 7., kill, -14, 'field', .3), ('win', 7.5, win, -16.5, 'olympus', .35), ('lose', 6.5, lose, -18, 'cave', .3), ('quake', 4.8, quake, -16, 'field', .12)): put(*a)
    return out

# ── warnings. Each is a word said at once (head), and a swell that is played so its last moment is the blow, however long he is given:
#    so everything in a swell is counted backwards from its end
W = 2.6
def tells():
    n = int(W * SR); x = np.arange(n) / SR; to = W - x; g = np.exp(-to / .95); out = {}   # (to: seconds left)
    def cut(y, e=g): y = norm(y, .9) * e; y[-int(.008 * SR):] *= cosfade(int(.008 * SR), False); return y
    def beats(fn, gaps):   # blows counted back from the end
        y = np.zeros(n + SR)
        for k, a in enumerate(gaps): i = int((W - a) * SR); z = fn(k, a); y[i:i + len(z)] += z[:len(y) - i]
        return y[:n]
    r = rg('tell'); turn = lambda f0, f1: 2 * np.pi * np.cumsum(f0 + (f1 - f0) * np.exp(-to / .8)) / SR; back = lambda ph: ph - ph[-1]
    m = mono(bowed_bronze(392., W + .8, 1, (1, 1.41, 2.02, 2.93, 4.1)))[:n]; m = m / (smooth(np.abs(m), .3) + .02); a = np.clip(.5 + .5 * np.cos(back(turn(1.4, 6.5))), 0, 1) ** 2.2; sc = bp(r.standard_normal(n), 900, 2600) * .22 * np.abs(m).max(); s = cut((m + sc) * (.08 + a))   # a blade coming round, and round
    out['sweep'] = (syn(.55, (0, edges(bp(r.standard_normal(int(.35 * SR)), 1100, 3600) * ramp(int(.35 * SR)) ** .5 * (1 - ramp(int(.35 * SR))), .01, .1) * 2, .5), (.0, mono(gong(392., .7, 'shield', 0))[:int(.5 * SR)], .5)), s)
    f = 34 + 44 * np.exp(-to / .7); y = np.sin(2 * np.pi * np.cumsum(f) / SR); y += .5 * np.sin(4 * np.pi * np.cumsum(f) / SR); cr = creak(W, 38, rg('ts'))[:n]; br = breath(W, True, rg('tsb'), 'o', .5)[:n]; out['slam'] = (syn(.6, (0, throat(line(.4, [(0, D2 - 1), (.1, D2 - 6)], .1), (1 - ramp(int(.4 * SR))) ** 1.2, r, .6, ('u', 'o'), None, .6), .8), (0, sub(46, .8, .5), .7)), cut(y * .8 + np.resize(cr, n) * .3 + br * .35, g))
    z = np.zeros((n, 2)); k = gong(98., .9, 'tam', 1)[:n]; z[-len(k):] += k[::-1]; k = gong(146.8, .8, 'plate', 0)[:n]; z[-len(k):] += .5 * k[::-1]; out['ring'] = (syn(.8, (0, soft(98., 0, 1800)[:int(.8 * SR), 0], .8), (0, mono(gong(1174.7, .5, 'kymb', 0))[:int(.7 * SR)], .12)), cut(hp(mono(z), 90) / (smooth(np.abs(mono(z)), .4) + .02), g))
    kn = lambda k, a: np.r_[wood((300, 340, 390)[k], .95, r), np.zeros(10)] * 1.5; rope = np.zeros(n + 100); t = W - .02
    while t > 0: i = int(t * SR); rope[i:i + 60] += np.hanning(60) * r.uniform(.5, 1); t -= .012 + .035 * (W - t) ** .8 * r.uniform(.7, 1.3)
    rope = hp(sum(reso(rope[:n], q, b) * w for q, b, w in ((520, 40, 1), (880, 60, .8), (1500, 120, .5))), 250); out['throw'] = (syn(.45, (0, wood(300, .9, r), 1.), (.09, wood(390, .9, r), .9), (.0, creak(.3, 160, r), .4)), cut(norm(rope, .5) * g + beats(kn, (.62, .3, .1)) * .9, 1.))
    w = r.standard_normal(n); q = np.exp(-to / .8); y = (formant(w, 'u', .7) * (1 - q) + formant(w, 'a', .95) * q) + formant(w, 'e', .8) * .3; out['breath'] = (syn(.5, (0, breath(.45, True, r, 'a', .8), 1.)), cut(hp(lp(y, 2600), 260), g))
    gaps = np.cumsum([.07, .08, .095, .12, .15, .19, .25, .33, .42, .5]) ; sn = lambda k, a: throat(line(.16, [(0, D3 - k * .7), (.06, D3 - 5 - k * .7)], .05), (1 - ramp(int(.16 * SR))) ** .8 * np.minimum(1, ramp(int(.16 * SR)) * 12), r, .85, ('e', 'a'), None, .85, .25) * (1. - .07 * k); out['lunge'] = (syn(.45, (0, throat(line(.32, [(0, D3 + 1), (.12, D3 - 6)], .08), (1 - ramp(int(.32 * SR))) ** 1.1 * np.minimum(1, ramp(int(.32 * SR)) * 15), r, .9, ('e', 'a'), None, .85, .2), 1.), (.02, wood(900, .8, r), .4)), cut(beats(sn, gaps), g ** .85))
    f = hz(D2 + 26 * np.clip(to / W, 0, 1) ** .8); ph = 2 * np.pi * np.cumsum(f) / SR; vb = 1 + .5 * np.sin(back(turn(3, 9))); y = (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph) + .2 * np.sin(1.5 * ph)) * vb + bp(r.standard_normal(n), 200, 700) * .25; hf = line(.5, [(0, D4), (.03, D3 - 3)], .22); out['pull'] = (syn(.6, (0, np.sin(2 * np.pi * np.cumsum(hf) / SR) * (1 - ramp(len(hf))) ** 1.2, .8), (0, sub(60, .6, .4), .5)), cut(y, g ** .8))
    f2 = 1174.7 * (1 + .075 * np.clip(to / 1.6, 0, 1) ** .9); y = np.sin(2 * np.pi * 1174.7 * x) + np.sin(2 * np.pi * np.cumsum(f2) / SR) + .25 * np.sin(2 * np.pi * 2.02 * 1174.7 * x) + .25 * np.sin(2 * np.pi * 2.02 * np.cumsum(f2) / SR) ; out['gaze'] = (syn(.8, (0, mono(gong(1244.5, .7, 'kymb', 1))[:int(.8 * SR)], .8)), cut(y, g))
    y = np.zeros(n + 4000); t = W - .015
    while t > 0: i = int(t * SR); z = krot(r.uniform(.3, .9), r) if r.random() < .6 else stone(r.uniform(.4, .9), r, r.uniform(1800, 3200)); y[i:i + len(z)] += z[:len(y) - i]; t -= (.016 + .05 * (W - t)) * r.uniform(.3, 1.8)
    out['brood'] = (syn(.45, (0, rattle(.3, 70, r, .2), 1.4), *[(.03 * k, krot(.7, r), .5) for k in range(7)]), cut(hp(y[:n], 700), g ** 1.1)); return out

# ── throats. Big things: slow, low, and never the same twice. idle 3, anger 3, hurt 2, death 1
MOOD = {'idle': (1.5, 3, -21), 'anger': (2.0, 3, -14.5), 'hurt': (.95, 2, -16), 'death': (3.4, 1, -14)}
def voice(kind, mood, take):
    r = rg('beast', kind, mood, take); S = MOOD[mood][0] * r.uniform(.88, 1.1); n = int(S * SR); u = ramp(n); t = u * S; q = r.uniform(-1.2, 1.2)
    bend = {'idle': -1.5 * u + .8 * np.sin(2 * np.pi * u), 'anger': 5 * np.sin(np.pi * u ** .7) - 4 * u ** 2, 'hurt': 6 * (1 - u) ** 2 - 5 * u, 'death': 3 * np.exp(-u * 5) - 9 * u ** 1.4}[mood] + q; e = {'idle': np.sin(np.pi * u ** .8) ** 1.3, 'anger': np.minimum(1, u * 9) ** 1.5 * np.minimum(1, (1 - u) * 2.6) ** 1.2, 'hurt': np.minimum(1, u * 25) * (1 - u) ** 1.1, 'death': np.minimum(1, u * 12) * (1 - u) ** .8 * (1 - .5 * np.clip(np.sin(2 * np.pi * (3 * u + 4 * u * u)), 0, 1) * u)}[mood]
    rough = {'idle': .55, 'anger': .85, 'hurt': .7, 'death': .95}[mood]; op = np.sin(np.pi * u ** .8); L = lambda y: np.resize(np.r_[y, np.zeros(n)], n) if len(y) < n else y[:n]; air = lambda v, k, lo, hi: norm(bp(formant(r.standard_normal(n), v, k), lo, hi) * e, 1.); sb = lambda f, g: np.sin(2 * np.pi * np.cumsum(f * 2 ** (bend / 24)) / SR) * e * g
    T_ = lambda m, v, k, ro=rough, a=.12, w=1.: throat(hz(m + bend * w) * (1 + .02 * np.interp(t, np.arange(0, S + 1, .05), r.normal(0, 1, len(np.arange(0, S + 1, .05))))), e, r, ro, v, op, k, a)
    if kind == 'roar': y = T_(D2 + 3, ('u', 'a'), .78, .7) + .75 * T_(D3 - 1, ('u', 'a'), .92, .35, .1, 1.3) + .4 * T_(D2 - 4, ('o', 'a'), .7, .95) + .25 * air('a', .75, 300, 2800) + sb(46, .16) + (.3 * norm(L(mono(bowed_bronze(207.5, S + .2, take % 3)))) * e if mood != 'idle' else 0)
    elif kind == 'bellow': f = D2 + 5 + bend * .8 + (3 * np.sin(np.pi * u) if mood == 'anger' else 0); y = T_(D2 + 5, ('u', 'o'), .68, rough * .45, .1, .9) + .6 * L(horn([(0, S * .96, float(hz(D2 + 5 + q)), .9)], S, r, 1.1)) * e + .4 * T_(D1 + 5, ('u', 'o'), .6, .6) + .15 * air('o', .6, 150, 1200)
    elif kind == 'hiss': c = bp(r.standard_normal(n), 1500, 5200, 1) * (1 + .5 * np.sin(2 * np.pi * np.cumsum(17 + 10 * op) / SR)); y = norm(c * e, .7) + .5 * air('e', .8, 700, 3000) + .8 * L(rattle(S * .95, 44 if mood == 'idle' else 62, r)) * e + .5 * T_(D1 + 7, ('u', 'e'), .8, .9, .3)
    elif kind == 'growl': gl = .55 + .45 * np.sin(2 * np.pi * np.cumsum(7 + 4 * op) / SR); y = T_(D1 + 5, ('o', 'e'), .75, .95) * gl + .6 * T_(D1 + 12, ('u', 'o'), .7, .9) * gl + .22 * air('o', .7, 150, 1800) * gl + sb(38, .12)
    elif kind == 'bark':
        y = np.zeros(n); k = {'idle': 1, 'anger': 4, 'hurt': 3, 'death': 5}[mood]
        for i in range(k): a = int(n * i / max(k, 1) * (.9 + .1 * r.random())); d = int((.22 if mood != 'death' else .3 + .06 * i) * SR); v = ramp(d); p = D3 + (4 if mood == 'hurt' else 0) - (2.5 * i if mood == 'death' else 0) + r.uniform(-1.5, 1.5); z = throat(hz(p + 5 * np.sin(np.pi * v ** .5) - 7 * v), np.minimum(1, v * 14) * (1 - v) ** 1.1, r, .75, ('u', 'a'), np.sin(np.pi * v ** .7), .82, .2); m = min(d, n - a); y[a:a + m] += z[:m] * r.uniform(.75, 1); w = wood(700, .8, r)[:max(0, n - a - d // 2)]; y[a + d // 2:a + d // 2 + len(w)] += w * .4
        y += .3 * T_(D1 + 8, ('u', 'o'), .7, .95)
    elif kind == 'bronze': pl_ = L(mono(gong(73.4 * 2 ** (q / 12), .9, 'plate', take % 3))); y = .5 * norm(sum(formant(pl_, v, .75) * w for v, w in (('o', 1 - op), ('a', op)))) * (.2 + .8 * e) * 1.7 + .3 * T_(D2 - 5, ('o', 'a'), .7, .9, .05) * (1 + .6 * np.sin(2 * np.pi * 146.8 * t)) + .5 * norm(L(mono(bowed_bronze(155.6 * 2 ** (q / 12), S + .3, take % 3, (1, 1.41, 2.02, 2.93, 4.1))))) * e * 1.6 + .5 * L(creak(S * .9, 60, r)) * e
    elif kind == 'stone':
        y = .9 * norm(L(creak(S * .98, 34 + 10 * (mood == 'anger'), r))) * e + .6 * norm(bp(r.standard_normal(n), 50, 240) * (1 + .8 * np.sin(2 * np.pi * np.cumsum(11 + 6 * op) / SR))) * e + sb(36, .18) + .4 * T_(D1 + 2, ('u', 'o'), .55, .95)
        for _ in range({'idle': 5, 'anger': 16, 'hurt': 12, 'death': 34}[mood]): a = int(r.uniform(0, .9) * n); z = stone(r.uniform(.4, 1), r, r.uniform(260, 1100)); m = min(len(z), n - a); y[a:a + m] += z[:m] * r.uniform(.3, .9)
    elif kind == 'breath': b = shift(breath(S * .62, mood in ('idle', 'anger'), r, 'a' if mood != 'idle' else 'o', .9), .62); y = L(b) * (1.1 if mood == 'idle' else .8) + .45 * T_(D1 + 3, ('u', 'o'), .6, .9, .3) * (mood != 'idle' or .5) + (.4 * air('a', .6, 200, 1800) if mood != 'idle' else 0)
    elif kind == 'moan': y = T_(D2 + 2, ('u', 'o'), .8, .12 + .4 * (mood == 'death'), .06) + .6 * T_(D2 + 2 + (6.4 if mood != 'idle' else 5), ('u', 'o'), .85, .1, .06) + .35 * norm(mono(bow(hz(D2 - 10 + bend * .8), .13 * np.minimum(1, u * 10), None, 3, 10, r, 1000))) * e
    elif kind == 'shriek': p = D5 - 3 + bend * 1.3; ph = np.cumsum(hz(p) * (1 + .05 * np.interp(t, np.arange(0, S + 1, .018), r.normal(0, 1, len(np.arange(0, S + 1, .018)))))) / SR; z = np.tanh(2.2 * (np.sin(2 * np.pi * ph) + .7 * np.sin(np.pi * ph + 1) + .4 * np.sin(4 * np.pi * ph))); y = .7 * norm(reso(z, 1150, 300) + .8 * reso(z, 2500, 600) + .3 * z) * e + .5 * T_(D4 - 2, ('e', 'a'), 1.15, .9, .2) + .3 * norm(L(mono(bowed_bronze(740. * 2 ** (q / 12), S + .2, take % 3, (1, 1.41, 2.3))))) * e
    else:   # whisper: several mouths, no words
        y = np.zeros(n)
        for m in range(5):
            a = int(r.uniform(0, .25) * n); w = r.standard_normal(n)
            while a < n - 3000: d = int(r.uniform(.07, .2) * SR); d = min(d, n - a); v = 'aeiou'[int(r.integers(5))]; z = formant(w[a:a + d], v, r.uniform(.8, 1.15)); z = hp(z, 350) * np.sin(np.pi * ramp(d)) ** .7; z = z[::-1] if r.random() < .4 else z; y[a:a + d] += z / (np.abs(z).max() + 1e-9) * r.uniform(.3, 1); a += d + int(r.uniform(.01, .12) * SR)
        y = norm(lp(y, 5200) * e, .8) + .3 * T_(D1 + 9, ('u', 'e'), .7, .8, .4)
    y = np.tanh(norm(y, 1.) * (1.7 if mood != 'idle' else 1.2)); return edges(hp(y, 36), .008, .06)

# ── a name as a drum: the long blow and the short one, three of each
def signs():
    out = {}
    for n, k in (('long', 3), ('short', 3)):
        for i in range(k): r = rg('sign', n, i); c = once(2.4 if n == 'long' else .7); c.add(0, war(1. if n == 'long' else .8, 0 if n == 'long' else 1, r), .8); c.add(0, gong(73.4 if n == 'long' else 146.8, .7, 'boss', i % 3), .3 if n == 'long' else .16); n == 'long' and c.add(0, sub(36.7, .9, 1.4), .5); y = hall(c.x, 'field', .15, False); y[-int(.3 * len(y)):] *= cosfade(int(.3 * len(y)), False)[:, None]; out.setdefault(n, []).append((y, -15 if n == 'long' else -18))
    return out

def make(name, R):
    """Lays the sounds of one file end to end and writes it. In the index: name -> [[from, how long, gain], …]"""
    if name == 'sting': S = stings()
    elif name == 'fate': S = fates()
    elif name == 'sign': S = signs()
    elif name == 'tell': S = {}; [S.update({k + '.head': [(edges(h, .001, .14), -21)], k: [(edges(s, .08, .008), -18)]}) for k, (h, s) in tells().items()]
    else: kind = name[6:]; S = {m: [(voice(kind, m, i) if 1 else 0, MOOD[m][2]) for i in range(MOOD[m][1])] for m in MOOD}
    two = name in ('sting', 'fate'); sr = 32000; at = R.PRE; X = [np.repeat(R.mark()[:, None], 2 if two else 1, 1)]; M = dict(f=name + '.mp3', at={})
    for k, L in S.items():
        for y, target in L:
            y = y if two else mono(y); y = y[:, None] if y.ndim == 1 else y; y = y / (np.abs(y).max() + 1e-9) * db(-2.4); y = y.astype(F32); g = db(target - loudest(y)); M['at'].setdefault(k, []).append([round(at, 5), round(len(y) / SR, 5), round(float(g), 4)]); gap = np.zeros((int(.08 * SR), y.shape[1]), F32); X += [y, gap]; at += (len(y) + len(gap)) / SR
    x = np.concatenate(X); size = R.write(R.OUT + '/' + name + '.mp3', x, (sr, 2 if two else 1, 6)); M['len'] = round(len(x) / SR, 3); np.save(R.STEM + '/shot-' + name + '.npy', x.astype(F32)); json.dump(M, open(R.META + '/shot-' + name + '.json', 'w')); print('%-14s %5.1f s %4dk  tp %.1f' % (name, len(x) / SR, size / 1024, tp(x)), flush=True)
import json
