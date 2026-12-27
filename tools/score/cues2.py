# The seven kinds of boss, the five books and their moods, and the fourteen villages.
from cues import *

# ═════════ the bosses. Each has a metre, one sound nobody else has, and a last part that is kept from him until the last ═════════
@cue('boss.heavy', S16 * 1.5, 16, GROOVE, 4, 'forge', 'fight', -15.5)
def heavy(q):   # bronze and bull: the song's 3 3 3 3 4 at two thirds of its pace, played by something that weighs as much as a house
    r = q.r; d = q.can(16, 1)
    for i, b in enumerate(range(0, 16, 2)):
        if i % 4 == 3: continue
        s = FALL[i % 4]; bowed(d, q.t(b), q.bar * 1.0, D1 + 12 + s, .16, .04, .3, .6, 4, 8, 1200, r, None, 3.6); bowed(d, q.t(b + 1), q.bar * .56, D1 + 12 + s, .16, .04, .3, .6, 4, 8, 1200, r, None, 3.6); bowed(d, q.t(b + 1, 9), q.bar * .42, D1 + 12 + s + (1 if i % 2 else 0), .16, .05, .2, .5, 4, 8, 1300, r, None, 3.6)
    p = q.can(16, 1); A, B, C = Man(r, .006), Man(r, .008), Man(r, .008)
    for b in range(16):
        s = FALL[b // 2 % 4]; low = 36.7 * 2 ** (s / 12); quiet = b % 8 >= 6
        for i, un in enumerate(GROOVE):
            v = (1., .7, .75, .7, .9)[i]
            if quiet and i in (1, 3): continue
            beatdrum(p, A, q.t(b, un), v, 0, .9, low if i in (0, 2, 4) and not quiet else None)
            i in (0, 4) and p.add(B(q.t(b, un)), stomp(.9, r, 18, .012), .7)
        for un in (5, 8, 11, 13, 14, 15): (b % 2 or un > 12) and beatdrum(p, C, q.t(b, un), .3 + .05 * (un - 11 if un > 11 else 0), 2, .42)
        p.add(B(q.t(b, 7)), creak(.5, 46, r), .18)
    m = q.can(20)
    for b in range(20):
        for i, un in enumerate(GROOVE):
            if (b + i) % 2 == 0: m.add(q.t(b, un), choke(gong(round(146.8 * (1, 1.19, .89, 1, 1.33)[i], 1), .8, 'plate', (b + i) % 3, 3.2), .3 if i else .55), .4, (-.6, .4, -.2, .6, 0)[i])
        if b % 2 == 0: bronze(m, q.t(b), D3 + FALL[b // 2 % 4], .8, r, 'boss', .34); m.add(q.t(b, 12), anvil(float(hz(D3)), .8, r, 1.6), .3, .3)
        if b % 10 == 0: m.add(q.t(b), gong(41., 1., 'tam', b // 10), .55); swell(m, q.t(b), 41, 3, .45)
    hands_on(m, q, (8, 9, 18, 19)); v = q.can(20)
    for b0, deg in ((0, TH), (10, UP)):
        for i, (a, e, m_) in enumerate(theme(D3, deg, q.u * 3.2, 6)): t = q.t(b0) + a + q.u * 3.2; v.add(t, horn([(0, e * .96, float(hz(m_ - 12)), 1.)], e + .3, r, 1.4), .5, -.25); v.add(t + .015, horn([(0, e * .95, float(hz(m_)), .95)], e + .3, r, 1.2), .36, .3); men(v, t, [(0, e * .95, m_ - 12, 'o' if i % 2 else 'a', .9, 'k' if i == 2 else '')], r, .4, men=14)
    men(v, 0, [(q.t(b, un), q.u * dl, D2 + s, 'a', 1., 'k') for b in range(5, 9) for un, dl, s in ((0, 2, 0), (3, 2, 0), (6, 2, 1), (9, 2, 0), (12, 3, -2))], r, .5, men=18, spread=.022)
    men(v, 0, [(q.t(b, un), q.u * dl, D2 + s, 'a', 1., 'k') for b in range(15, 19) for un, dl, s in ((0, 2, 0), (3, 2, 0), (6, 2, 1), (9, 2, 3), (12, 3, 0))], r, .5, men=18, spread=.022)
    i = pre(q.bar * 2); [i.add(q.t(0, un), war(.55 + .4 * (un / 28), 0, r), .9) for un in (0, 6, 12, 16, 19, 22, 25, 28)]; [i.add(q.t(0, un), stomp(.9, r, 18), .7) for un in (0, 12, 16, 22, 28)]; swell(i, q.bar * 2 - .02, 41, 5, .7, 'tam', 1.); i.add(.1, creak(2.5, 30, r), .3)
    return lay(drone=(q.fx(d, .1, 2., 3800), -20), pulse=(q.fx(p, .16, 1.6, 8000), -17), metal=(q.fx(m, .16, 1.4, 8500), -21), voice=(q.fx(v, .2, 1.4, 7000, room='field'), -18.5), intro=(q.fx(i, .2, 1.3), -18), end=fin(q, 'men', 10.))

@cue('boss.serpent', E8 * 2 / 3, 11, [0, 3, 6, 9], 4, 'cave', 'fight', -16)
def serpent(q):   # three threes and a two: it never quite comes round when he thinks. Nothing holds a pitch; everything slides
    r = q.r; d = q.can(28, 1)
    for i, b in enumerate(range(0, 28, 4)):
        s = (0, 1, 0, -2, 0, 3, None)[i]
        if s is None: continue
        bowed(d, q.t(b), q.bar * 2.1, D2 + s, .13, .3, .2, .5, 4, 10, 1500, r, D2 + s + 1.); bowed(d, q.t(b + 2), q.bar * 1.9, D2 + s + 1., .14, .2, .35, .5, 4, 10, 1700, r, D2 + s - .4)
        bowed(d, q.t(b), q.bar * 3.6, D2 + 7 + s, .12, .5, .4, .22, 3, 12, 2200, r, D2 + 6 + s)
    p = q.can(28, 1); A, B, C = Man(r, .005), Man(r, .006), Man(r, .007)
    for b in range(28):
        sec = b // 4 % 7; gap = b % 14 == 13
        for un, k, v in ((0, 'doum', .95), (2, 'ka', .35), (3, 'doum', .7), (5, 'tek', .45), (6, 'doum', .75), (7, 'ka', .35), (8, 'tek', .4), (9, 'tek', .75), (10, 'tek', .6)):
            if gap and un > 3: continue
            p.add(A(q.t(b, un)), tymp(k, A.v(v), r, 118), .85)
        gap or beatdrum(p, C, q.t(b), .85, 1, .7, 36.7 if b % 4 < 3 else None); sec % 2 and not gap and beatdrum(p, C, q.t(b, 6), .6, 1, .5)
        p.add(B(q.t(b, (9, 3)[b % 2])), rattle(q.u * (2, 5)[b % 2], 52, r), .32)
        if gap: p.add(q.t(b, 4), rattle(q.u * 6.5, 60, r, .8), .55)
    m = q.can(36)
    for b in range(36):
        for un in ((0, 6), (3, 9), (0,), (6, 9, 10))[b % 4]: m.add(q.t(b, un), gong(round(330 * (1, 1.06, .94)[(b + un) % 3], 1), .6, 'shield', b % 3), .16 * r.uniform(.6, 1.1), r.uniform(-.8, .8))
        if b % 4 == 0: bronze(m, q.t(b), D3 + (0, 1, 0, -2, 3, 1, 0, 7, 1)[b // 4], .6, r, 'boss', .3, r.uniform(-.4, .4))
        if b % 12 == 0: m.add(q.t(b), gong(49., .8, 'tam', b // 12), .42)
        if b % 12 == 6: m.add(q.t(b), bowed_bronze((587.3, 622.3, 554.4)[b // 12], q.bar * 5, b // 12), .15, (-.6, .6, 0)[b // 12])
    hands_on(m, q, (17, 35)); v = q.can(36); H = lambda k, vv=.85: float(hz(D4 + k))
    def snake(b0, seq): v.add(q.t(b0), aulos([(q.t(b, un), q.u * L * .96, H(k), .85) for b, un, L, k in seq], q.bar * 4, r, slide=.13, buzz=1.3), .42, .2); v.add(q.t(b0) + .03, aulos([(q.t(b, un), q.u * L * .96, H(k) * 1.012, .8) for b, un, L, k in seq], q.bar * 4, r, slide=.2, buzz=1.3), .32, -.3)
    a = [(0, 0, 3, 0), (0, 3, 3, 1), (0, 6, 3, 0), (0, 9, 2, 4), (1, 0, 6, 5), (1, 6, 5, 4), (2, 0, 3, 5), (2, 3, 3, 4), (2, 6, 3, 1), (2, 9, 2, 0), (3, 0, 9, -1)]; b_ = [(0, 0, 3, 7), (0, 3, 3, 8), (0, 6, 5, 7), (1, 0, 3, 5), (1, 3, 3, 4), (1, 6, 5, 5), (2, 0, 3, 8), (2, 3, 3, 7), (2, 6, 3, 4), (2, 9, 2, 1), (3, 0, 9, 0)]
    snake(0, a); snake(4, b_); snake(18, a); snake(22, b_); snake(32, b_)
    for b0 in (10, 28): [men(v, q.t(b0) + a_, [(0, e * .97, m_ - 12, 'u', .9)], r, .55, men=12, cents=18, scoop=130) for a_, e, m_ in theme(D3, [-2, 0, 7, 5, 1], q.u * 3, 5)]
    i = pre(q.bar * 3); i.add(0, rattle(1.2, 40, r), .5, -.5); i.add(q.bar * 1.0, rattle(1.6, 52, r), .6, .5); i.add(.2, breath(2.6, True, r, 'e', .5), .35); swell(i, q.bar * 3 - .02, 49, 3.6, .5); [i.add(q.t(2, un), tymp('tek' if un % 3 else 'doum', .5 + .04 * un, r, 118), .8) for un in (0, 3, 6, 8, 9, 10)]
    return lay(drone=(q.fx(d, .16, 1.5, 4800), -21.5), pulse=(q.fx(p, .16, 1.2, 9500, room='street'), -18), metal=(q.fx(m, .3, 1.1, 9000), -23), melody=(q.fx(v, .25, 1.3, 7500), -19.5), intro=(q.fx(i, .3), -20), end=fin(q, 'pipes'))

@cue('boss.beast', E8 * 2 / 3, 8, DOCH, 8, 'wood', 'fight', -15.5)
def beast(q):   # teeth. The metre of terror at a run, hides and claws, and a throat somewhere in it that is not a man's
    r = q.r; d = q.can(40, 1)
    for i, b in enumerate(range(0, 40, 4)):
        s = (0, 0, 3, 1, 0, 0, -2, 1, None, 0)[i]
        if s is None: continue
        for k in range(4): [bowed(d, q.t(b + k, un), q.u * dl * .95, D2 + s, .16, .06, .2, .5, 3, 9, 1700, r, None, 3.6) for un, dl in ((0, 1), (1, 2), (3, 2), (5, 1), (6, 2)) if not (k == 3 and un > 4)]
        n = int(q.bar * 1.7 * SR); d.add(q.t(b + 2), throat(line(n / SR, [(0, D2 - 3 + s), (.7, D2 - 6 + s)], .4), np.sin(np.pi * np.linspace(0, 1, n)) ** 1.2, r, .9, ('o', 'a'), np.linspace(.2, 1, n), .8), .3)
    p = q.can(40, 1); A, B, C = Man(r, .005), Man(r, .006), Man(r, .007)
    for b in range(40):
        sec = b // 8; brk = b % 8 == 7
        for un, v in ((0, .55), (1, .95), (3, .85), (5, .55), (6, .95)): beatdrum(p, A, q.t(b, un), v, 1, .75, 41.2 if un in (1, 6) and sec != 4 and not brk else None)
        for un, k, v in ((0, 'tek', .5), (1, 'doum', .8), (2, 'ka', .4), (3, 'doum', .7), (4, 'ka', .4), (5, 'tek', .5), (6, 'doum', .8), (7, 'tek', .55)): sec in (1, 3, 4) and p.add(B(q.t(b, un)), tymp(k, B.v(v), r, 140), .65)
        if sec % 2 == 0: [p.add(C(q.t(b, un)), krot(.6, r), .4) for un in (1, 3, 6)]
        if brk: [beatdrum(p, C, q.t(b, un), .5 + .06 * k, 2, .55) for k, un in enumerate((4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5))]
        if b % 4 == 3: [p.add(q.t(b, 6) + k * .021, stone(.7 - .1 * k, r, 1900), .3) for k in range(4)]   # (claws on rock)
    m = q.can(48)
    for b in range(48):
        for un in ((1, 6), (3,), (1, 3, 6), (6,))[b % 4]: m.add(q.t(b, un), gong(round(178 * (1, 1.12)[b % 2], 1), .7, 'shield', int(r.integers(3))), .22, r.uniform(-.7, .7))
        if b % 4 == 0: bronze(m, q.t(b, 1), D3 + (0, 0, 3, 1, 0, 0, -2, 1, 0, 0, 3, 1)[b // 4], .7, r, 'boss', .28, r.uniform(-.4, .4))
        if b % 16 == 0: m.add(q.t(b), gong(55., .9, 'tam', b // 16), .45); swell(m, q.t(b), 55, 2.4, .35)
        if b % 16 == 10: m.add(q.t(b), gong(62., .8, 'plate', b // 16), .26)
    hands_on(m, q, (15, 23, 31, 46, 47)); v = q.can(48); en = [-1.12, 0, 7.02, 5.8, 0]
    for b0 in (0, 24):
        for i, (a, e, m_) in enumerate(theme(D3, en if b0 else TH, q.u * 3, 6)): n = int((e + .1) * SR); u = np.linspace(0, 1, n); f = hz(m_ - 12 + .8 * np.sin(np.pi * u) - 1.5 * np.clip((u - .8) / .2, 0, 1)); v.add(q.t(b0, 3) + a, throat(f, np.minimum(1, u * 12) * np.minimum(1, (1 - u) * 6), r, .75, ('o', 'a'), .3 + .7 * np.sin(np.pi * u), .8, .12), .42, -.15); men(v, q.t(b0, 3) + a, [(0, e * .95, m_, 'a', .95, 'k' if i in (0, 2) else '')], r, .62, men=14)
    pipes(v, q.t(10), [(q.t(b, un), q.u * dl * .92, D4 + (7, 8, 7, 3, 5)[i] - (0, 2, 4, 5)[b % 4], .95) for b in range(6) for i, (un, dl) in enumerate(((0, 1), (1, 2), (3, 2), (5, 1), (6, 2)))], r, .36, slide=.03, buzz=1.5)
    men(v, 0, [(q.t(34 + b, un), q.u * dl * .85, D3 + s, 'a', 1., 'k') for b in range(8) for un, dl, s in ((0, 1, 0), (1, 2, 0), (3, 2, 0), (5, 1, 0), (6, 2, (1, 3, 1, -2)[b % 4]))], r, .5, men=16, spread=.02)
    i = pre(q.bar * 3); n = int(3 * SR); u = np.linspace(0, 1, n); i.add(.3, throat(hz(D2 - 8 + 9 * u ** 2), u ** 1.5 * np.minimum(1, (1 - u) * 8), r, .9, ('u', 'a'), u, .75), .7); swell(i, q.bar * 3 - .02, 55, 3, .5); [i.add(q.t(2, un), war(.7 + .04 * un, 1, r), .8) for un in (0, 1, 3, 5, 6, 7)]
    return lay(drone=(q.fx(d, .1, 1.9, 4200), -21), pulse=(q.fx(p, .16, 1.5, 9000), -17.5), metal=(q.fx(m, .16, 1.3, 9000), -22), voice=(q.fx(v, .2, 1.4, 7500), -18.5), intro=(q.fx(i, .25), -19), end=fin(q, 'throat'))

@cue('boss.gaze', E8, 9, [0, 2, 4, 6], 4, 'court', 'fight', -17)
def gaze(q):   # two two two three. A heart, bowed bronze that hangs a hair out of tune, and holes in the music where everybody holds still
    r = q.r; d = q.can(24, 1)
    for i, b in enumerate(range(0, 24, 4)):
        s = (0, .5, 0, -2, 1, 0)[i]; bowed(d, q.t(b), q.bar * 2.7, D2 + s, .12, .45, .25, .5, 4, 14, 1300, r, D2 + s + .4); bowed(d, q.t(b), q.bar * 2.7, D3 + 6.5 + s, .115, .5, .25, .2, 3, 16, 2400, r, D3 + 7 + s)
        # (nothing in the fourth bar)
    p = q.can(24, 1); A, B = Man(r, .008), Man(r, .006)
    for b in range(24):
        hole_ = b % 4 == 3; hot = b // 8 == 2
        for un, v in ((0, .85), (.7, .55), (6, .6), (6.7, .4)): (not hole_ or un < 1) and p.add(A(q.t(b, un)), drum(58 if un in (0, 6) else 53, v, .55, r, 1.1, .2, .05), .85)
        if not hole_: [p.add(B(q.t(b, un)), stone(.4 if un % 2 else .6, r, 1500), .34) for un in (0, 2, 4, 6, 7, 8)]; beatdrum(p, A, q.t(b, 6), .75, 0, .6, 36.7); hot and [p.add(B(q.t(b, un)), tymp('tek' if un else 'doum', .5, r, 104), .7) for un in (0, 2, 4, 6, 7, 8)]
        else: p.add(q.t(b, 5), breath(1.6, True, r, 'a', .85), .22)
    m = q.can(28)
    for i, b in enumerate(range(0, 28, 4)):
        f = (587.3, 622.3, 587.3, 554.4, 659.3, 587.3, 622.3)[i]; m.add(q.t(b), bowed_bronze(f, q.bar * 3.2, i % 3), .22, -.6); m.add(q.t(b, 1), bowed_bronze(f * 1.021, q.bar * 3.0, (i + 1) % 3), .2, .6); bronze(m, q.t(b), D3 + (0, 1, 0, -2, 3, 0, 1)[i], .5, r, 'boss', .3)
        for un in (2, 4, 6): bronze(m, q.t(b + 1, un), D5 + 12 + r.choice([0, 1, 7, 6]), .4, r, 'kymb', .06, r.uniform(-.8, .8))
        if i % 3 == 0: swell(m, q.t(b), 62, 3.6, .4); m.add(q.t(b), gong(62., .8, 'tam', i % 3), .4)
    v = q.can(28); w = ['e', 'a', 'o', 'e', 'u']
    for b0 in (0, 16):
        for i, (a, e, m_) in enumerate(theme(D3, [-2, 0, 7, 6.4, 1], q.u * 2.25, 5)): men(v, q.t(b0) + a + q.u * 3, [(0, e * .97, m_, w[i], .7)], r, .4, men=7, cents=9, scoop=140, breath=.25); v.add(q.t(b0) + a + q.u * 3, aulos([(0, e * .97, float(hz(m_ + 12)), .8)], e + .2, r, buzz=.9, slide=.12), .3, .3)
    for b in (8, 9, 10, 12, 13, 14, 24, 25, 26): [v.add(q.t(b, un), bowed_bronze(float(hz(D4 + s)), q.u * 2.2, 1, (1, 2.02, 2.93)), .2, pn) for un, s, pn in ((0, 0, -.5), (2, 1, .5), (4, 7, -.5), (6, 6, .5))]; men(v, q.t(b), [(q.u * un, q.u * .8, D2, 'a', .9, 's') for un in (0, 2, 4, 6)], r, .3, men=9, breath=.5)
    i = pre(q.bar * 2); i.add(0, bowed_bronze(587.3, q.bar * 2, 0), .4, -.6); i.add(.4, bowed_bronze(599.6, q.bar * 2 - .4, 1), .4, .6); [i.add(q.t(b, un), drum(58, .6, .5, r, 1.1, .2, .05), .8) for b in (0, 1) for un in (0, .7, 6, 6.7)]
    return lay(drone=(q.fx(d, .2, 1.3, 4500), -23), pulse=(q.fx(p, .2, 1.2, 8500), -19), metal=(q.fx(m, .26, 1., 9000), -23), voice=(q.fx(v, .3, 1.1, 7500), -20.5), intro=(q.fx(i, .3), -21), end=fin(q, 'pipes'))

@cue('boss.sea', E8 * 5 / 3, 6, [0, 1, 2, 4], 4, 'sea', 'fight', -15.5)
def bsea(q):   # the same rowers' metre, but the thing keeping it is under them. Shells, a gong let into the water, and a very long wave
    r = q.r; d = q.can(20, 1)
    for i, b in enumerate(range(0, 20, 2)):
        s = (0, 0, -2, -7, None, 0, 1, -2, -7, None)[i]
        if s is None: wave(d, q.t(b), q.bar * 2, r, .3, (60, 340)); continue
        bowed(d, q.t(b), q.bar * 1.9, D1 + 12 + s, .15, .35, .35, .6, 4, 9, 1100, r, D1 + 12 + s - .5, 3.2); d.add(q.t(b, .5), sub(float(hz(D1 + s + (12 if s < -5 else 0))), .6, 3.4), .3)
    p = q.can(20, 1); A, B, O = Man(r), Man(r), Man(r, .014)
    for b in range(20):
        rest = b % 10 in (8, 9)
        for un, v in ((0, 1.), (1, .5), (2, .85), (4, .75)): (not rest or un == 0) and beatdrum(p, A, q.t(b, un), v, 0, .9, 36.7 if un in (0, 2) and not rest else None)
        if b // 5 in (1, 3): [beatdrum(p, B, q.t(b, un), .45 + .05 * (un % 2), 1, .5) for un in (3, 3.5, 5, 5.5)]
        p.add(O(q.t(b, 2)), creak(.8, 42, r), .2); p.add(O(q.t(b, 4)), wood(150, .7, r), .5); p.add(q.t(b), stomp(.8, r, 12), .5)
        if b % 5 == 4: [beatdrum(p, B, q.t(b, 3 + k * .5), .5 + .08 * k, 1, .6) for k in range(6)]
    m = q.can(24)
    for i, b in enumerate(range(0, 24, 2)):
        s = (0, 0, -2, -7, 1, 0)[i % 6]; m.add(q.t(b), dipped(gong(round(float(hz(D3 + s)), 2), .8, 'boss', i % 3), -170, .3, 2.2), .44, (-.4, .4)[i % 2]); m.add(q.t(b + 1, 2), dipped(gong(round(float(hz(D3 + s + 7)), 2), .5, 'boss', (i + 1) % 3), 120, .1, 1.), .2, (.5, -.5)[i % 2])
        if i % 4 == 0: m.add(q.t(b), dipped(gong(46., 1., 'tam', i % 3), -90, .5, 3), .6); swell(m, q.t(b), 46, 4, .5)
    hands_on(m, q, (11, 23)); v = q.can(24)
    for a, e, m_ in theme(D3, k=q.u * 2, last=7): v.add(q.t(0) + a + q.u * 2, horn([(0, e * .97, float(hz(m_ - 12)), 1.)], e + .3, r, 1.3), .5, -.3); v.add(q.t(0) + a + q.u * 2 + .05, horn([(0, e * .97, float(hz(m_)), 1.)], e + .3, r, 1.1), .42, .35)
    men(v, 0, [(q.t(8 + b, un), q.u * dl * .9, D3 + s, x, .95, c) for b in range(6) for un, dl, s, x, c in ((0, .9, 0, 'e', 'k'), (1, .9, 0, 'e', ''), (2, 1.9, (0, 0, -2, -7, 1, 0)[b], 'o', 'r'), (4, 1.9, (0, 0, -2, -7, 1, 0)[b], 'o', ''))], r, .55, men=18, spread=.03)
    for i, (a, e, m_) in enumerate(theme(D3, UP, q.u * 2, 7)): men(v, q.t(15) + a, [(0, e * .96, m_, 'uoaou'[i], .9), (0, e * .96, m_ - 12 if m_ > D2 + 6 else m_, 'u', .8)], r, .55, men=16, cents=16); v.add(q.t(15) + a, horn([(0, e * .96, float(hz(m_)), .9)], e + .3, r, 1.), .3, -.4)
    i = pre(q.bar * 3); wave(i, 0, q.bar * 3, r, .5, (70, 480)); i.add(.3, horn([(0, 3.2, 73.4, 1.)], 3.6, r, 1.2), .6, -.5); i.add(q.bar * 1.5, horn([(0, 3.2, 110., 1.)], 3.6, r, 1.2), .5, .5); swell(i, q.bar * 3 - .02, 46, 6, .7, 'tam', 1.); [i.add(q.t(2, un), war(.7 + .05 * un, 0, r), .8) for un in (0, 1, 2, 4, 5)]
    return lay(drone=(q.fx(d, .12, 1.5, 3600), -20.5), pulse=(q.fx(p, .14, 1.4, 8000), -17), metal=(q.fx(m, .3, 1.2, 8000), -20.5), voice=(q.fx(v, .3, 1.3, 7000), -18.5), intro=(q.fx(i, .3), -19), end=fin(q, 'conch', 11.))

@cue('boss.typhon', S16 * 1.5, 10, [0, 3, 5, 8], 8, 'field', 'fight', -15.5)
def typhon(q):   # three two three two: a hundred heads and no two agreed. A blade of wood whirled on a cord, and every voice there is
    r = q.r; d = q.can(24, 1)
    for i, b in enumerate(range(0, 24, 4)):
        s = (0, 0, 1, -2, 0, None)[i]
        if s is None: d.add(q.t(b), rhombos(q.bar * 3.9, r, 46, 1.6), .5); continue
        bowed(d, q.t(b), q.bar * 2.8, D1 + 12 + s, .15, .2, .25, .55, 4, 10, 1200, r, D1 + 12 + s + .5, 3.4); d.add(q.t(b, 2), rhombos(q.bar * 2.5, r, 55 * 2 ** (s / 12), 2.0 + .3 * i), .4)
    p = q.can(24, 1); A, B, C = Man(r, .006), Man(r, .007), Man(r, .009)
    for b in range(24):
        sec = b // 8; brk = b % 8 == 7
        for un, v in ((0, 1.), (3, .8), (5, .95), (8, .8)): beatdrum(p, A, q.t(b, un), v, 0, .9, 36.7 if un in (0, 5) and sec != 1 else None)
        for un, v in ((1.5, .4), (4, .45), (6.5, .4), (9, .5)): sec and beatdrum(p, B, q.t(b, un), v, 1, .55)
        if sec == 2: [p.add(C(q.t(b, un)), tymp('tek', .5, r, 130), .6) for un in range(10)]
        b % 2 and p.add(C(q.t(b, 5)), stomp(1., r, 20, .02), .8)
        if brk: [beatdrum(p, B, q.t(b, 5 + k * .5), .5 + .05 * k, 1, .65) for k in range(10)]
    m = q.can(32)
    for b in range(32):
        for un in ((0, 5), (3, 8), (0, 3, 5, 8), (5,))[b % 4]: m.add(q.t(b, un), choke(gong(round(165 * (1, 1.06, .89, 1.19)[int(r.integers(4))], 1), .8, 'plate', int(r.integers(3)), 2.6), .26), .36, r.uniform(-.8, .8))
        if b % 2 == 0: bronze(m, q.t(b), D3 + (0, 0, 1, -2, 0, 3, 1, -2)[b // 2 % 8], .8, r, 'boss', .3, r.uniform(-.4, .4))
        if b % 8 == 0: m.add(q.t(b), gong((41., 49.)[b // 8 % 2], 1., 'tam', b // 8 % 3), .55); swell(m, q.t(b), 49, 3, .4)
    hands_on(m, q, (7, 15, 22, 23, 31)); v = q.can(32)
    for i, (a, e, m_) in enumerate(theme(D3, k=q.u * 2.5, last=7)):
        t = q.t(0, 5) + a; men(v, t, [(0, e * .96, m_, 'uaoau'[i], 1., 'k' if i == 2 else '')], r, .5, men=16); n = int((e + .2) * SR); u = np.linspace(0, 1, n); v.add(t, throat(hz(m_ - 24 + .4 * np.sin(9 * u)) if m_ > D3 + 3 else hz(np.full(n, m_ - 12.)), np.minimum(1, u * 10) * np.minimum(1, (1 - u) * 5), r, .8, ('o', 'a'), .5 + .5 * np.sin(np.pi * u), .7), .45)
    heads = [('a', 7, .9), ('e', 0, 1.2), ('o', -5, .75), ('i', 12, 1.3), ('a', 3, 1.05), ('u', -12, .6)]   # (his voices: now bull, now lion, now pups, now a hiss: Hesiod, Theogony 830)
    for b in range(9, 16):
        for k in range(5): w, s, kk = heads[int(r.integers(6))]; un = r.choice([0, 3, 5, 8]); L = q.u * r.choice([2, 3, 5]); n = int(L * SR); u = np.linspace(0, 1, n); v.add(q.t(b, un), throat(hz(D3 - 5 + s + r.uniform(-1, 1) + 3 * np.sin(np.pi * u)), np.minimum(1, u * 14) * (1 - u) ** .6, r, r.uniform(.3, .9), (w, 'a'), u, kk, .15), .28, r.uniform(-.9, .9))
    men(v, 0, [(q.t(b, un), q.u * dl * .9, D3 + s, 'a', 1., 'k') for b in range(17, 24) for un, dl, s in ((0, 3, 0), (3, 2, 1), (5, 3, 0), (8, 2, (3, 1, -2, 1)[b % 4]))], r, .55, men=18, spread=.025); men(v, q.t(17), [(a, e * .96, m_, 'aoa'[i % 3], .9) for i, (a, e, m_) in enumerate(theme(D4, k=q.u * 2.5, last=7))], r, .4, men=10, k=1.15)
    for i, (a, e, m_) in enumerate(theme(D3, UP, q.u * 2.5, 6)): men(v, q.t(25) + a, [(0, e * .96, m_, 'uoaou'[i], 1.), (0, e * .96, m_ + 7, 'o', .6)], r, .55, men=18, cents=17); v.add(q.t(25) + a, horn([(0, e * .96, float(hz(m_)), 1.)], e + .3, r, 1.2), .3, .4)
    i = pre(q.bar * 4); i.add(0, rhombos(q.bar * 4, r, 44, 1.2), .6); n = int(5 * SR); u = np.linspace(0, 1, n); i.add(1.5, throat(hz(D1 - 2 + 5 * u), u ** 1.2 * np.minimum(1, (1 - u) * 7), r, .9, ('u', 'a'), u, .6), .6); swell(i, q.bar * 4 - .02, 41, 6.5, .7, 'tam', 1.); [i.add(q.t(3, un), war(.7 + .03 * un, 0, r), .9) for un in (0, 3, 5, 6.5, 8, 9)]
    return lay(drone=(q.fx(d, .12, 1.7, 3800), -20), pulse=(q.fx(p, .14, 1.6, 8000), -16.8), metal=(q.fx(m, .18, 1.4, 8500), -20.5), voice=(q.fx(v, .24, 1.4, 7500), -17.5), intro=(q.fx(i, .25), -18.5), end=fin(q, 'grief', 12.))

@cue('boss.kronos', E8, 12, [0, 3, 6, 9], 4, 'olympus', 'fight', -15.5)
def kronos(q):   # twelve to the bar and a sickle for the pendulum. Everything he plays is played backwards; the last voice is the song's own
    r = q.r; d = q.can(16, 1)
    for i, b in enumerate(range(0, 16, 2)):
        s = (0, -2, -3, -7, 0, -2, -3, None)[i]
        if s is None: continue
        n = int(q.bar * 1.9 * SR); u = np.linspace(0, 1, n); y = bow(hz(D1 + 12 + s + 0 * u), .16 * np.minimum(1, u * 40) * (1 - u) ** .5 + .04, np.float64(3.2), 4, 9, r, 1300); d.add(q.t(b), rev(y * ((1 - u) ** 1.3)[:, None], .05), .6)   # (each note begins where it should have died)
    p = q.can(16, 1); A, B = Man(r, .003), Man(r, .007)
    for b in range(16):
        sec = b // 4
        for un in range(0, 12, 3): p.add(q.t(b, un), anvil(float(hz(D5 + (7 if un == 0 else 0))), .55 if un else .8, r, .35), .3); p.add(q.t(b, un + 1.5), wood(620, .5, r), .22)   # (tick, tock)
        for un, v in ((0, 1.), (3, .6), (6, .9), (9, .65)): beatdrum(p, B, q.t(b, un), v, 0, .8, 36.7 * 2 ** (FALL[b // 2 % 4] / 12) if un in (0, 6) and sec < 3 else None)
        if sec % 2: [beatdrum(p, B, q.t(b, un), .5, 1, .5) for un in (4, 5, 10, 11)]
        if sec > 1: [p.add(A(q.t(b, un)), tymp('doum' if un % 3 == 0 else 'tek', .5, r, 112), .6) for un in range(12)]
        if b % 4 == 3: y = war(1., 0, r)[::-1]; p.add(q.t(b + 1) - len(y) / SR, edges(y, .02, .004), .8)
    m = q.can(20)
    for i, b in enumerate(range(0, 20, 2)):
        swell(m, q.t(b), round(float(hz(D3 + FALL[i % 4])), 2), 2.6, .34, 'boss', .8, i % 3); bronze(m, q.t(b), D3 + FALL[i % 4], .8, r, 'boss', .3, (-.4, .4)[i % 2]); swell(m, q.t(b + 1, 6), round(float(hz(D4 + FALL[i % 4])), 2), 1.4, .2, 'boss', .7, (i + 1) % 3)
        if i % 5 == 0: m.add(q.t(b), gong(41., 1., 'tam', i % 3), .5); swell(m, q.t(b), 41, 5, .5, 'tam', 1.)
        y = bowed_bronze(880. if i % 2 else 830.6, 1.3, i % 3, (1, 1.42, 2.3, 3.7)); m.add(q.t(b + 1, 9), y[::-1], .16, (-.7, .7)[i % 2])   # (the sickle)
    hands_on(m, q, (9, 19)); v = q.can(20)
    for i, (a, e, m_) in enumerate(theme(D3, TH[::-1], q.u * 2, 6)): men(v, q.t(0, 2) + a, [(0, e * .97, m_, 'uoaou'[i], .95), (0, e * .97, m_ - 12, 'u', .8)], r, .55, men=16, cents=17)
    for i, (a, e, m_) in enumerate(theme(D3, [-1.12, 0, 7.02, 5.8, 0], q.u * 2, 6)): men(v, q.t(4, 2) + a, [(0, e * .97, m_, 'uaoau'[i], .95)], r, .5, men=16, cents=17); v.add(q.t(4, 2) + a, horn([(0, e * .97, float(hz(m_ - 12)), 1.)], e + .3, r, 1.3), .4)
    for b0, a, b in ((9, 182.5, 190.5), (12, 190.5, 197.4), (15, 182.5, 190.5)):   # the boy's own song, turned round, under all of it; and then, once, the right way
        y = hp(song(a, b), 240); y = y if b0 == 15 else y[::-1]; k = int(.3 * SR); y = edges(y, .3, .8); v.add(q.t(b0), y * db(-16 - lufs(y)), .8)
    for i, (a, e, m_) in enumerate(theme(D3, k=q.u * 2, last=5)): men(v, q.t(15) + a + q.u * 16, [(0, e * .96, m_, 'iaoee'[i], 1.)], r, .4, men=16)
    i = pre(q.bar * 3); [i.add(un * q.u * 3, anvil(float(hz(D5)), .4 + .04 * un, r, .5), .5, (-.4, .4)[un % 2]) for un in range(12)]; [i.add(un * q.u * 3 + q.u * 1.5, wood(620, .4, r), .3) for un in range(12)]; swell(i, q.bar * 3 - .02, 41, 7.5, .8, 'tam', 1.); y = hp(song(4.9, 11.), 200)[::-1]; i.add(q.bar * 3 - len(y) / SR, edges(y, 1., .02), .5)
    return lay(drone=(q.fx(d, .12, 1.5, 3800), -20.5), pulse=(q.fx(p, .16, 1.4, 9000, room='court'), -17), metal=(q.fx(m, .24, 1.2, 9000), -20.5), voice=(q.fx(v, .26, 1.2, 8000), -18), intro=(q.fx(i, .3), -19), end=fin(q, 'grief', 13., -17.5))

# ═════════ the books: for under a voice. Slow, low or high but never in the middle where words are, and mostly rests ═════════════
def under(c): c.x = around(c.x, lambda v: peak(v, 1900, .8, -6), c.loop, .2); return c   # (room for the words)
@cue('book.1', BEAT * 2, 4, [0], 4, 'olympus', 'calm', -26)
def book1(q):   # the making of the world: one low note, and out of it, slowly, a fifth, an octave, a string
    r = q.r; d = q.can(12, 1); d.add(0, freeze(14.6, 19.5, d.secs, .6, -12, r), .24)
    for b, m, e in ((0, D2, 5), (4, D2 + 7, 4), (7, D2, 4.6)): bowed(d, q.t(b), q.bar * e, m, .12, .5, .4, .5, 3, 6, 700, r)
    m = q.can(16)
    for b, f in ((0, 55), (6, 62), (11, 49)): close(m, q.t(b), f, r, .6, 560)
    for b, s in ((3, 0), (8, 7), (13, 2)): m.add(q.t(b), bowed_bronze(float(hz(D4 + s)), 8., b % 3, (1, 2.02, 2.93)), .12, r.uniform(-.5, .5))
    v = q.can(16)
    for a, e, m_ in theme(D3, k=q.u * 1.5, last=3): pl(v, q.t(2) + a, m_, r, 'harp', .45, .5)
    for a, e, m_ in theme(D2, UP, q.u * 1.5, 3): pl(v, q.t(10) + a, m_ + 12, r, 'low', .5, .5)
    pl(v, q.t(7), D3 + 12, r, 'harp', .3, .3); pl(v, q.t(15), D3 + 7, r, 'harp', .3, .3)
    return lay(drone=(q.fx(d, .25, 1.1, 1800), -30), metal=(q.fx(m, .4, 1, 3500), -32), melody=(q.fx(under(v), .4, 1, 5000), -30))
@cue('book.2', BEAT * 1.5, 4, [0], 4, 'olympus', 'calm', -26)
def book2(q):   # the gods, and those who met them: a lyre that keeps coming back to the same three notes, and small bronze a long way off
    r = q.r; d = q.can(16, 1)
    for b, m in ((0, D2), (4, D2 - 2), (8, D2 + 5), (12, D2)): bowed(d, q.t(b), q.bar * 3.7, m, .12, .4, .4, .45, 3, 6, 800, r)
    p = q.can(16, 1); A = Man(r, .016)
    for b in range(16):
        s = (0, -2, 5, 0)[b // 4]
        for un, o in ((0, 0), (1, 7), (2, 12), (3, 7))[:4 if b % 4 != 3 else 1]: pl(p, A(q.t(b, un)), D2 + 12 + s - (12 if un == 0 else 0) + o, r, 'lyre' if un else 'low', .4 - .04 * un, .45)
    m = q.can(20)
    for b, s in ((1, 7), (4, 0), (6, 2), (9, 5), (12, 7), (13, 0), (17, 9)): bronze(m, q.t(b, 2), D5 + 12 + s, .3, r, 'kymb', .07, r.uniform(-.7, .7))
    for b in (0, 10): close(m, q.t(b), 74, r, .3, 700)
    v = q.can(20); pipes(v, q.t(5), [(a, e, m_, .5) for a, e, m_ in theme(D4, k=q.u, last=4)], r, .24, None, .3, buzz=.6)
    for a, e, m_ in theme(D3, TH, q.u, 4): pl(v, q.t(14) + a, m_, r, 'harp', .5, .5)
    return lay(drone=(q.fx(d, .2, 1.1, 2200), -30), pulse=(q.fx(p, .25, 1, 5000), -30), metal=(q.fx(m, .35, 1, 8000), -36), melody=(q.fx(under(v), .4, 1, 5000), -32))
@cue('book.3', BEAT, 4, [0, 2], 8, 'court', 'calm', -26)
def book3(q):   # the heroes: somebody walking, a long way, with a drum on his hip
    r = q.r; d = q.can(24, 1)
    for b, m in ((0, D2), (4, D2 + 3), (8, D2 - 2), (12, D2), (16, D2 + 5), (20, D2 - 2)): bowed(d, q.t(b), q.bar * 3.7, m, .12, .35, .4, .45, 3, 6, 900, r)
    p = q.can(24, 1); A, B = Man(r, .012), Man(r, .014)
    for b in range(24):
        if b % 8 == 7: continue
        p.add(A(q.t(b)), tymp('doum', .42, r, 96), .7); p.add(A(q.t(b, 1.5)), tymp('ka', .25, r, 96), .5); p.add(A(q.t(b, 2)), tymp('doum', .3, r, 96), .6); b % 2 and p.add(A(q.t(b, 3)), tymp('tek', .22, r, 96), .5)
        s = (0, 3, -2, 0, 5, -2)[b // 4]; pl(p, B(q.t(b)), D2 + s, r, 'low', .45, .4); pl(p, B(q.t(b, 2.5)), D2 + 7 + s, r, 'low', .3, .35)
    v = q.can(32)
    for b0, deg, k in ((4, TH, 'lyre'), (20, UP, 'lyre'), (28, TH, 'harp')): [pl(v, q.t(b0) + a, m_, r, k, .5, .5) for a, e, m_ in theme(D3, deg)]
    for a, e, m_ in theme(D3, k=BEAT, last=4): v.add(q.t(12) + a, horn([(0, e * .95, float(hz(m_)), .45)], e + .2, r, .7), .22, .4)   # (over the hill)
    return lay(drone=(q.fx(d, .18, 1.1, 2400), -30), pulse=(q.fx(p, .2, 1, 5500), -29), melody=(q.fx(under(v), .4, 1, 5000, room='olympus'), -31))
@cue('book.4', BEAT * 1.5, 5, [0, 3], 4, 'room', 'calm', -26)
def book4(q):   # the houses: five beats, one always missing, and a half step in the bass that nobody will talk about
    r = q.r; d = q.can(12, 1)
    for b, m, to in ((0, D2, D2), (4, D2, D2 + 1), (8, D2 + 1, D2)): bowed(d, q.t(b), q.bar * 3.6, m, .12, .4, .4, .5, 3, 7, 800, r, to); bowed(d, q.t(b, 2), q.bar * 3, m + 7, .115, .5, .4, .2, 2, 9, 1000, r, to + 7)
    p = q.can(16, 1); A = Man(r, .016)
    for b in range(16):
        s = (0, 1, 0, -2)[b // 4]
        for un, o in ((0, 0), (1, 12), (2, 15 if s != 1 else 16), (3, 7)): (b % 4 == 3 and un > 1) or pl(p, A(q.t(b, un)), D2 + s + o, r, 'low', .45 - .06 * un, .45)
        b % 4 == 2 and p.add(A(q.t(b, 3)), drum(60, .35, .6, r, 1.1, .15, .02), .5)
    v = q.can(16)
    v.add(q.t(2), fiddle([(a, e * .98, m_ - 12, .5) for a, e, m_ in theme(D4, [-2, 0, 7, 6, 0], q.u, 4)], 13 * q.u + .5, r, vib=5, depth=9, top=2600, bite=.25), .3, -.2)
    for a, e, m_ in theme(D3, [1, 0, -7, -6, 0], q.u, 4): pl(v, q.t(10) + a, m_, r, 'lyre', .45, .5, .2)
    return lay(drone=(q.fx(d, .16, 1.1, 2200), -29), pulse=(q.fx(p, .18, 1, 4500), -29.5), melody=(q.fx(under(v), .35, 1, 4500, room='court'), -32))
@cue('book.5', E8 * 4 / 3, 6, [0, 2], 8, 'sea', 'calm', -26)
def book5(q):   # Troy, and the way home: an oar, an oar, a long time, and a shell from a ship that is not theirs
    r = q.r; d = q.can(24, 1)
    for b, m in ((0, D2), (4, D2 - 2), (8, D2 - 7), (12, D2), (16, D2 + 3), (20, D2 - 2)): bowed(d, q.t(b), q.bar * 3.6, m, .12, .45, .4, .5, 3, 6, 800, r)
    for b in (3, 11, 19): wave(d, q.t(b), q.bar * 2.6, r, .06, (110, 420))
    p = q.can(24, 1); O, A = Man(r, .02), Man(r, .015)
    for b in range(24):
        if b % 8 == 7: continue
        p.add(O(q.t(b)), drum(74, .4, .5, r, 1.1, .2, .04), .7); p.add(O(q.t(b, 2)), wood(170, .35, r), .4); b % 2 or p.add(O(q.t(b, 3)), creak(.7, 40, r), .07); s = (0, -2, -7, 0, 3, -2)[b // 4]; pl(p, A(q.t(b)), D2 + s + (12 if s < -5 else 0), r, 'low', .4, .45); b % 2 and pl(p, A(q.t(b, 4)), D3 + s + 7, r, 'lyre', .3, .3)
    v = q.can(32)
    for a, e, m_ in theme(D3, k=BEAT * 1.0, last=5): v.add(q.t(5) + a, horn([(0, e * .96, float(hz(m_)), .4)], e + .2, r, .6), .24, -.5)
    for b0, deg in ((14, TH), (26, UP)): [pl(v, q.t(b0) + a, m_, r, 'lyre', .5, .5, .1) for a, e, m_ in theme(D3 + (12 if deg is TH else 0), deg, BEAT)]
    return lay(drone=(q.fx(d, .2, 1.1, 2000), -29), pulse=(q.fx(p, .25, 1, 5000), -30), melody=(q.fx(under(v), .4, 1, 4800), -31))
@cue('book.tell', BEAT * 2, 4, [0], 4, 'court', 'calm', -28)
def booktell(q):   # somebody telling it: a hand resting on strings between sentences
    r = q.r; d = q.can(12, 1); d.add(0, freeze(19.8, 24.5, d.secs, .6, -12, r), .2); bowed(d, q.t(0), q.bar * 5, D2, .115, .45, .4, .4, 2, 5, 600, r); bowed(d, q.t(6.5), q.bar * 5, D2 - 5, .115, .45, .4, .4, 2, 5, 600, r)
    v = q.can(16); up = [2, 0, -7, -5, 0]
    for b, un, o in ((0, 2, (0, 7, 12)), (4, 1, (-2, 5, 10)), (8, 2, (-5, 2, 7)), (12, 1, (0, 7, 14))): strum(v, q.t(b, un), [D2 + 12 + x for x in o], r, 'lyre', .4, .4, .07)
    for i, (b, un) in enumerate(((1, 3), (2, 1), (5, 3), (6, 2), (7, 0))): pl(v, q.t(b, un), D3 + TH[i], r, 'harp', .4, .45)
    for i, (b, un) in enumerate(((9, 3), (10, 1), (13, 2), (14, 1), (14, 3))): pl(v, q.t(b, un), D3 + up[i], r, 'harp', .35, .4)
    return lay(drone=(q.fx(d, .2, 1.1, 1700), -32), melody=(q.fx(under(v), .35, 1, 4500), -30.5))
@cue('book.sorrow', BEAT * 2, 4, [0], 4, 'cave', 'calm', -26)
def booksorrow(q):   # no wailing. A low string that cannot finish the tune, and men humming with their mouths shut
    r = q.r; d = q.can(12, 1); d.add(0, freeze(252, 257, d.secs, .6, -12, r), .18)
    for b, m, to in ((0, D2, D2), (4, D2 - 3, D2 - 3), (8, D2 - 7, D2 - 6.6)): bowed(d, q.t(b), q.bar * 3.8, m, .12, .45, .45, .5, 3, 7, 700, r, to)
    m = q.can(12); men(m, q.t(2), [(0, 6., D3 - 12 + 12, 'm', .5), (6.4, 5.5, D3 - 2, 'm', .45)], r, .3, men=6, cents=15, breath=.1); men(m, q.t(8), [(0, 6., D3 - 5, 'm', .45), (6.4, 6., D3 - 7, 'm', .4)], r, .3, men=6, cents=15, breath=.1)
    v = q.can(16)
    for b0, deg, n in ((1, TH, 4), (6, TH, 3), (11, TH, 5)): N = theme(D3, deg, BEAT * 1.4, 4)[:n]; v.add(q.t(b0), fiddle([(a + BEAT * 1.4, e * .99, m_, .55) for a, e, m_ in N], N[-1][0] + N[-1][1] + 1.4, r, ((190, 50, 1), (330, 70, 1), (560, 120, .7), (1000, 260, .4)), 4.6, 12, 2400, .09, .3), .5, .05)
    return lay(drone=(q.fx(d, .25, 1.1, 1800), -30), voice=(q.fx(m, .4, 1, 2400), -33), melody=(q.fx(under(v), .4, 1, 4200), -29))
@cue('book.run', E8, 6, [0, 3], 8, 'wood', 'calm', -24)
def bookrun(q):   # running, but quietly: fingers on a drum, cane, and a lyre that has to keep up
    r = q.r; d = q.can(24, 1)
    for b, m in ((0, D2), (4, D2), (8, D2 + 3), (12, D2 - 2), (16, D2 + 1), (20, D2)): bowed(d, q.t(b), q.bar * 3.4, m, .13, .2, .4, .45, 3, 7, 900, r)
    p = q.can(24, 1); A, B = Man(r, .006), Man(r, .008)
    for b in range(24):
        for un, k, v in ((0, 'doum', .6), (1, 'ka', .28), (2, 'tek', .32), (3, 'doum', .45), (4, 'tek', .35), (5, 'ka', .3)): b % 8 == 7 and un > 2 or p.add(A(q.t(b, un)), tymp(k, A.v(v), r, 122), .7)
        b % 2 and [p.add(B(q.t(b, un)), krot(.25, r), .3) for un in (0, 2, 3)]; b % 4 == 0 and p.add(q.t(b), sub(36.7, .5, 1.), .4)
    m = q.can(24); [pl(m, B(q.t(b, un)), D3 + (0, 0, 3, -2, 1, 0)[b // 4] + o, r, 'lyre', .45 if un % 3 == 0 else .3, .4, .25) for b in range(24) for un, o in ((0, 0), (1, 7), (2, 12), (3, 7), (4, 12), (5, 10)) if b % 8 < 6]
    v = q.can(32); [pipes(v, q.t(b0), [(a, e, m_, .5) for a, e, m_ in theme(D4, deg, last=3)], r, .24, None, -.2, buzz=.7) for b0, deg in ((6, TH), (22, UP))]
    return lay(drone=(q.fx(d, .14, 1.2, 2400), -28.5), pulse=(q.fx(p, .16, 1, 6500), -27), metal=(q.fx(under(m), .2, 1, 5500), -30), melody=(q.fx(under(v), .3, 1, 5000), -31))
@cue('book.wonder', BEAT * 2, 4, [0], 4, 'olympus', 'calm', -26)
def bookwonder(q):   # something nobody has seen before: the third turns major, and everything is a little too high to touch
    r = q.r; d = q.can(12, 1); d.add(0, freeze(228, 233, d.secs, .6, 0, r), .14)
    for b, m in ((0, D2), (4, D2 + 5), (8, D2 - 2)): bowed(d, q.t(b), q.bar * 3.7, m, .12, .5, .4, .45, 3, 5, 900, r); bowed(d, q.t(b, 1), q.bar * 3.4, m + 16, .115, .5, .45, .2, 3, 6, 1500, r)
    m = q.can(16)
    for b, s in ((0, 0), (3, 4), (6, 7), (9, 2), (12, 9), (14, 4)): m.add(q.t(b), bowed_bronze(float(hz(D5 + s)), 7., b % 3, (1, 2.0, 3.0)), .1, r.uniform(-.7, .7)); bronze(m, q.t(b, 2), D5 + 12 + s, .3, r, 'kymb', .05, r.uniform(-.6, .6))
    v = q.can(16)
    for b0 in (1, 9): [pl(v, q.t(b0) + a, m_, r, 'harp', .5, .5) for a, e, m_ in theme(D4, [-1, 0, 7, 4, 2] if b0 == 1 else [-2, 0, 7, 4, 0], q.u, 4)]
    for b, ch in ((0, (0, 7, 16)), (5, (5, 12, 21)), (8, (-2, 5, 14)), (13, (0, 7, 16, 19))): [pl(v, q.t(b) + k * .16, D3 + x, r, 'harp', .35, .35, -.4 + .25 * k) for k, x in enumerate(ch)]
    men(v, q.t(5), [(0, q.bar * 2, D3 + 4, 'u', .4), (0, q.bar * 2, D3 + 9, 'u', .35)], r, .12, men=8, spread=.2)
    return lay(drone=(q.fx(d, .25, 1.1, 2600), -30), metal=(q.fx(m, .4, 1, 7500), -34), melody=(q.fx(under(v), .45, 1, 5500), -29))

# ═════════ the fourteen villages: what is played there on an ordinary evening by whoever has an instrument, and mostly nobody has.
#    Never what is sung or struck in worship. What is left out, and why: docs/research/2026-12-26-faith-worlds.md ═════════════════════
def faith(id, unit, per, grid, H, room='field', loud=-27., root=D2): return cue('faith.' + id, unit, per, grid, H, room, 'calm', loud, root)
def tune(q, b0, s, root, scale, g=1.):   # a tune written as degrees: "1:2 3:1 .:1" is degree, how many units (a dot rests)
    out = []; u = 0.
    for w in s.split():
        a, L = w.split(':'); L = float(L) * g
        if a != '.': k = int(a.rstrip("'")); o = k // len(scale) if k >= 0 else -((-k - 1) // len(scale) + 1); out.append((q.t(b0, u), L * q.u, root + scale[k % len(scale)] + 12 * o))
        u += L
    return out
def low(d, q, bars, root, r, g=.4, dark=700, each=4, notes=(0,), players=2):   # one low string, breathing
    for i, b in enumerate(range(0, bars, each)): bowed(d, q.t(b), q.bar * each * .8, root + notes[i % len(notes)], .115, .45, .45, g, players, 5, dark, r)

@faith('christian', E8 * 1.25, 6, [0, 3], 4, 'field')
def christian(q):   # Maramures: a fiddle, and a guitar of a few strings struck as a drone
    r = q.r; sc = [0, 2, 4, 6, 7, 9, 10]; p = q.can(16, 1); A = Man(r, .012)
    for b in range(16):
        if 6 <= b < 8 or 14 <= b: continue
        for un in (0, 2, 3, 5): strum(p, A(q.t(b, un)), [D3, D3 + 7, D3 + 12] if b % 4 != 2 else [D3 + 2, D3 + 9, D3 + 14], r, 'lute', .5 if un % 3 == 0 else .3, .3, .009)
    v = q.can(24); N = tune(q, 0, '4:2 5:1 4:1 3:1 2:1 1:2 2:1 0:3 .:6 2:1 3:1 4:1 6:2 5:1 4:2 3:1 2:3 .:6 4:1 5:1 6:1 7:3 6:1 5:1 4:1 3:2 1:1 0:4', D4, sc); v.add(q.t(1), fiddle([(a, d * .97, m, .6) for a, d, m in N], N[-1][0] + 3, r, bite=.6, top=4200), .5, .1)
    return lay(pulse=(q.fx(p, .2, 1, 6000), -31), melody=(q.fx(v, .35, 1, 6000), -29))
@faith('muslim', E8 * 1.5, 8, [0, 3, 6], 4, 'street')
def muslim(q):   # the Atlas: a lotar, five notes, and one soft frame drum. Between them, a long time
    r = q.r; sc = [0, 2, 5, 7, 10]; p = q.can(16, 1); A = Man(r, .012)
    for b in range(16):
        if b % 8 > 5: continue
        [p.add(A(q.t(b, un)), tymp(k, v, r, 92), .7) for un, k, v in ((0, 'doum', .4), (3, 'tek', .2), (4, 'doum', .3), (6, 'tek', .22))]
    v = q.can(24)
    for b0, s in ((0, '0:1 0:1 1:1 2:2 1:1 0:2 3:1 3:1 2:1 1:2 0:3'), (4, '4:1 3:1 2:1 3:2 2:1 1:2 0:1 1:1 2:1 1:1 0:4'), (12, '0:1 0:1 1:1 2:2 3:1 4:2 5:2 4:1 3:2 2:3'), (16, '3:1 2:1 1:1 2:2 1:1 0:2 0:1 1:1 0:4')): [pl(v, q.t(0) + a, m, r, 'skin', .6 if i % 3 else .75, .5) for i, (a, d, m) in enumerate(tune(q, b0, s, D3, sc))]
    return lay(pulse=(q.fx(p, .16, 1, 5000), -32), melody=(q.fx(v, .2, 1, 6000), -29))
@faith('hindu', BEAT * 1.0, 4, [0, 2], 4, 'court')
def hindu(q):   # by the river: a bamboo flute, a very quiet pair of hand drums, a held fifth
    r = q.r; sc = [0, 2, 4, 5, 7, 9, 10]; d = q.can(20, 1); low(d, q, 20, D2, r, .4, 900, 4, (0, 0, 0, 7, 0))
    p = q.can(24, 1); A = Man(r, .01); [p.add(A(q.t(b, un)), drum(f, v, dcy, r, 1.02, .5, .15, dr), .5) for b in range(24) if b % 8 > 3 for un, f, v, dcy, dr in ((0, 96, .35, .3, .5), (1, 262, .3, .12, .02), (1.5, 262, .2, .1, .02), (2, 96, .25, .3, .5), (3, 262, .3, .12, .02))]
    v = q.can(28); f = lambda b0, s: (lambda N: v.add(q.t(b0), flute([(a, d_ * .98, m, .6) for a, d_, m in N], N[-1][0] + N[-1][1] + .6, r, .1, glide=.09, scoop=40), .5, -.1))(tune(q, 0, s, D4, sc)); f(1, '4:3 5:1 4:1 2:1 3:2 2:1 1:1 0:4'); f(8, '0:1 1:1 2:2 4:3 6:1 5:1 4:4'); f(15, '7:3 6:1 5:1 4:1 5:2 4:1 2:1 1:1 2:1 0:4'); f(22, '2:2 1:1 0:1 -2:2 0:5')
    return lay(drone=(q.fx(d, .2, 1, 2000), -33), pulse=(q.fx(p, .2, 1, 5000), -35), melody=(q.fx(v, .4, 1, 5500, room='olympus'), -29))
@faith('buddhist', BEAT * 1.5, 4, [0, 2], 4, 'field')
def buddhist(q):   # Ladakh: a plucked lute, five notes, a slow four, and once in a while a flute from the next terrace
    r = q.r; sc = [0, 2, 4, 7, 9]; v = q.can(16); A = Man(r, .014)
    for b0, s in ((0, '0:1 2:1 3:1 2:1 1:2 0:2 2:1 3:1 4:1 3:1 2:3'), (5, '5:1 4:1 3:1 2:1 3:2 1:2 0:4'), (10, '0:1 1:1 2:1 3:1 4:2 3:1 2:1 1:1 2:1 0:3')): [(pl(v, A(q.t(0) + a), m, r, 'lute', .55, .5), pl(v, A(q.t(0) + a) + .5 * q.u, m, r, 'lute', .3, .3) if d > 1.5 * q.u else 0, i % 4 == 0 and pl(v, A(q.t(0) + a), D2 + 12, r, 'lute', .4, .35)) for i, (a, d, m) in enumerate(tune(q, b0, s, D3 + 12, sc))]
    m = q.can(20); N = tune(q, 0, '3:3 4:1 5:3 4:1 3:2 2:2 1:4', D4, sc); m.add(q.t(8), flute([(a, d * .97, x, .5) for a, d, x in N], N[-1][0] + 5, r, .16), .4, .5)
    return lay(pulse=(q.fx(v, .18, 1, 5500), -29), melody=(q.fx(m, .5, 1, 4000), -34))
@faith('jewish', E8 * 1.5, 6, [0, 2, 5], 4, 'room')
def jewish(q):   # a town in Galicia: a fiddle and a tsimbl, a slow three whose second beat comes late
    r = q.r; sc = [0, 1, 4, 5, 7, 8, 10]; p = q.can(16, 1); A = Man(r, .01)
    for b in range(16):
        if b % 8 == 7: continue
        ch = [(0, 7, 12, 16), (0, 7, 12, 16), (5, 12, 17, 20), (0, 7, 12, 16)][b // 2 % 4]; pl(p, A(q.t(b)), D2 + 12 + ch[0], r, 'dulc', .5, .5); [strum(p, A(q.t(b, un)), [D3 + x for x in ch[1:]], r, 'dulc', .3, .22, .012) for un in (2.35, 4)]
    v = q.can(24); f = lambda b0, s: (lambda N: v.add(q.t(b0), fiddle([(a, d_ * .97, m, .6) for a, d_, m in N], N[-1][0] + N[-1][1] + .6, r, vib=5.8, depth=17, top=4600, glide=.06), .5, -.1))(tune(q, 0, s, D4, sc)); f(1, '4:2 5:1 4:1 3:1 2:1 3:3 2:1 1:1 2:1 0:6'); f(7, '2:1 3:1 4:4 6:1 5:1 4:2 3:1 2:1 1:3 0:4'); f(15, '7:3 6:1 5:1 4:1 5:2 4:1 3:1 2:2 3:1 2:1 1:4 0:5')
    return lay(pulse=(q.fx(p, .2, 1, 6500), -31), melody=(q.fx(v, .3, 1, 6000), -29))
@faith('sikh', E8 * .9, 8, [0, 3, 6], 4, 'field')
def sikh(q):   # a village in the Punjab: one plucked string, two flutes in one mouth, and a dhol with a swing in its walk
    r = q.r; sc = [0, 2, 4, 5, 7, 9, 10]; p = q.can(24, 1); A = Man(r, .007); sw = lambda un: un + (.28 if un % 2 else 0)
    for b in range(24):
        if b % 8 > 5: continue
        [p.add(A(q.t(b, sw(un))), drum(86, v, .32, r, 1.06, .4, .2) if k else drum(230, v, .07, r, 1.05, 1., .7, .02) * .6, .55) for un, k, v in ((0, 1, .5), (1, 0, .25), (2, 0, .35), (3, 1, .4), (4, 0, .3), (5, 0, .3), (6, 1, .45), (7, 0, .3))]
    m = q.can(24); [pl(m, A(q.t(b, sw(un))), D4 + o, r, 'steel', .5, .3, .4) for b in range(24) if b % 8 in (0, 1, 4, 5) for un, o in ((0, 0), (1, 0), (2, 7), (3, 0), (4, 5), (5, 4), (6, 0))]
    v = q.can(32); f = lambda b0, s: (lambda N: (v.add(q.t(b0), flute([(a, d_ * .96, x, .6) for a, d_, x in N], N[-1][0] + N[-1][1] + .4, r, .1, vib=6, depth=10), .42, -.3), v.add(q.t(b0), flute([(0, N[-1][0] + N[-1][1], D4, .4)], N[-1][0] + N[-1][1] + .4, r, .1, vib=0), .16, -.1)))(tune(q, 0, s, D4, sc)); f(2, '4:2 4:1 5:1 4:2 3:1 2:1 3:3 2:1 1:2 0:6'); f(12, '7:3 6:1 5:2 4:2 5:1 4:1 3:1 2:1 1:2 0:6'); f(22, '2:2 3:2 4:4 5:1 4:1 3:2 2:2 1:2 0:6')
    return lay(pulse=(q.fx(p, .16, 1, 6000), -31), metal=(q.fx(m, .2, 1, 6500), -35), melody=(q.fx(v, .3, 1, 6000), -29.5))
@faith('taoist', BEAT * 1.4, 4, [0, 2], 4, 'court')
def taoist(q):   # a teahouse in Anhui: flute, two-string fiddle and lute, all playing the one tune, each in his own way
    r = q.r; sc = [0, 2, 4, 7, 9]; T_ = [(0, '2:1 3:1 4:2 3:1 2:1 1:2 0:3'), (6, '3:1 4:1 5:2 4:1 3:1 2:1 1:1 2:3'), (13, '5:2 4:1 3:1 2:1 3:1 1:2 0:4')]; v = q.can(20); p = q.can(20); A = Man(r, .018)
    for b0, s in T_:
        N = tune(q, 0, s, D4, sc); v.add(q.t(b0), flute([(a, d * .97, m, .55) for a, d, m in N], N[-1][0] + 5, r, .13, vib=5.2), .42, -.3); v.add(q.t(b0) + .05, fiddle([(a, d * .96, m, .5) for a, d, m in N if d > q.u * .5], N[-1][0] + 5, r, ((420, 60, 1), (900, 120, .9), (1700, 300, .5)), 5.6, 18, 3600, .07, .4), .22, .35)
        for i, (a, d, m) in enumerate(N): pl(p, A(q.t(b0) + a), m - 12, r, 'lute', .45, .4); pl(p, A(q.t(b0) + a + .5 * q.u), m - 12 + (0, 2, -3)[i % 3] * (m - 12 + (0, 2, -3)[i % 3] - D3) % 1, r, 'lute', .25, .3) if d > .9 * q.u else 0
    return lay(pulse=(q.fx(p, .2, 1, 5500), -31), melody=(q.fx(v, .35, 1, 6000), -29))
@faith('shinto', BEAT * 1.2, 4, [0, 2], 4, 'field')
def shinto(q):   # a mountain village: a bamboo flute, a small drum on an easy two, and the hills
    r = q.r; sc = [0, 2, 5, 7, 9]; p = q.can(20, 1); A = Man(r, .012); [p.add(A(q.t(b, un)), drum(118 if un % 2 == 0 else 176, v, .22, r, 1.08, .4, .15), .5) for b in range(20) if b % 10 in (3, 4, 5, 6) for un, v in ((0, .4), (2, .25), (3, .2))]
    v = q.can(24); f = lambda b0, s, pn=-.2: (lambda N: v.add(q.t(b0), flute([(a, d * .97, m, .6) for a, d, m in N], N[-1][0] + N[-1][1] + .6, r, .2, (1, .3, .22, .06), 4.4, 22, 110, glide=.05), .5, pn))(tune(q, 0, s, D4 + 12, sc)); f(0, '3:3 4:1 3:1 2:1 1:4'); f(5, '1:1 2:1 3:2 5:3 4:1 3:4'); f(12, '3:2 2:1 1:1 0:2 1:4'); f(18, '4:1 3:1 2:2 3:1 1:1 0:4')
    return lay(pulse=(q.fx(p, .3, 1, 4500), -35), melody=(q.fx(v, .45, 1, 6000, room='olympus'), -29))
@faith('jain', E8 * 1.6, 8, [0, 4], 4, 'court')
def jain(q):   # Kutch: a jaw harp turning over, a bowed gourd, two flutes. The quietest of all of them
    r = q.r; sc = [0, 2, 4, 7, 9, 11]; p = q.can(16, 1); A = Man(r, .01)
    for b in range(16):
        if b % 8 > 4: continue
        for un, k in ((0, 5), (1.5, 8), (3, 6), (4, 5), (5.5, 9), (7, 7)): y = pluck(float(hz(D2 + 12)), 'jaw', .6, un and 1, 1.1); y = reso(y, 146.8 * k, 60) * 1.6 + y * .25; p.add(A(q.t(b, un)), y * np.exp(-np.arange(len(y)) / (.35 * SR)), .3)
        p.add(A(q.t(b)), tymp('doum', .25, r, 104), .4)
    v = q.can(24); N = tune(q, 0, '3:3 4:1 3:2 2:2 1:2 2:2 0:6', D4, sc); v.add(q.t(2), fiddle([(a, d * .97, m, .5) for a, d, m in N], N[-1][0] + 5, r, ((350, 60, 1), (800, 140, .8), (1500, 300, .5)), 5, 12, 3000, .08, .4), .4, -.2)
    for b0, s in ((9, '4:2 5:2 6:3 5:1 4:4'), (16, '6:3 5:1 4:2 3:2 2:2 1:2 0:5')): N = tune(q, 0, s, D4, sc); L = N[-1][0] + N[-1][1]; v.add(q.t(b0), flute([(a, d * .97, m, .5) for a, d, m in N], L + .5, r, .1), .36, .3); v.add(q.t(b0), flute([(0, L, D4, .4)], L + .5, r, .08, vib=0), .14, .1)
    return lay(pulse=(q.fx(p, .2, 1, 5500), -33), melody=(q.fx(v, .4, 1, 5500), -30))
@faith('zoroastrian', E8 * 1.1, 6, [0, 3], 4, 'court')
def zoroastrian(q):   # the plain by Yazd: a setar, a frame drum in six, a reed flute. Shur, with its second a quarter tone low
    r = q.r; sc = [0, 1.5, 3, 5, 7, 8, 10]; p = q.can(24, 1); A = Man(r, .009); [p.add(A(q.t(b, un)), tymp(k, v, r, 108), .6) for b in range(24) if b % 8 > 1 and b % 8 < 7 for un, k, v in ((0, 'doum', .42), (2, 'tek', .22), (3, 'doum', .3), (4, 'tek', .25), (5, 'ka', .2))]
    v = q.can(28)
    for b0, s in ((0, '0:1 0:1 1:1 2:2 1:1 0:3 3:1 2:1 1:1 2:2 1:1 0:3'), (6, '4:1 4:1 3:1 2:2 3:1 4:3 5:1 4:1 3:1 2:1 1:1 2:1 0:4'), (16, '7:2 6:1 5:1 4:1 3:1 4:3 3:1 2:1 1:1 0:5')): [(pl(v, q.t(0) + a, m, r, 'lute', .5, .45, .2), [pl(v, q.t(0) + a + k * q.u * .5, m, r, 'lute', .28, .3, .2) for k in range(1, int(d / q.u * 2))]) for a, d, m in tune(q, b0, s, D3 + 12, sc)]
    N = tune(q, 0, '4:4 3:1 2:1 3:3 2:1 1:2 0:6', D4, sc); v.add(q.t(21), flute([(a, d * .98, m, .6) for a, d, m in N], N[-1][0] + 5, r, .3, (1, .6, .5, .2, .1), 5, 14, 30, 5000, .1), .34, -.4)
    return lay(pulse=(q.fx(p, .2, 1, 5500), -33), melody=(q.fx(v, .3, 1, 6000), -29))
@faith('norse', BEAT * 1.3, 4, [0, 2], 4, 'room')
def norse(q):   # by the long fire: a six-string lyre and a boxwood pipe with five notes in it, A to E, like the one they dug up in York
    r = q.r; sc = [0, 2, 3, 5, 7]; R_ = D3 + 7; p = q.can(16, 1); A = Man(r, .014)
    for b in range(16):
        if b % 8 > 5: continue
        strum(p, A(q.t(b)), [D3 - 5 + x for x in ((0, 7, 12), (5, 12, 14))[b // 2 % 2]], r, 'lyre', .45, .4, .03); [pl(p, A(q.t(b, un)), D3 + 7 + o, r, 'lyre', .3, .35) for un, o in ((1, 0), (2, 3 if b % 4 < 2 else 5), (3, 0))]
    v = q.can(20)
    for b0, s in ((2, '4:2 3:1 2:1 1:1 2:1 0:3'), (8, '0:1 1:1 2:2 3:1 2:1 1:1 0:1 1:3'), (15, '4:1 3:1 4:2 2:1 1:1 0:4')): N = tune(q, 0, s, R_, sc); v.add(q.t(b0), flute([(a, d * .88, m + 12, .55) for a, d, m in N], N[-1][0] + 4, r, .26, (1, .2, .3, .05), vib=0, scoop=90), .45, .3)
    return lay(pulse=(q.fx(p, .25, 1, 5000), -30), melody=(q.fx(v, .35, 1, 5000), -31))
@faith('egyptian', BEAT * 1.6, 4, [0, 2], 4, 'court')
def egyptian(q):   # a supper at Amarna: a low harp and few notes. Nobody knows how they tuned; this is a guess and says so by keeping to four of them
    r = q.r; p = q.can(16, 1); A = Man(r, .016)
    for b, o in ((0, (0, 7)), (1, (0, 12)), (2, (-2, 5)), (4, (0, 7)), (5, (5, 12)), (8, (0, 7)), (9, (0, 12)), (10, (-2, 5)), (11, (0, 7)), (13, (5, 0))): [pl(p, A(q.t(b, un)), D2 + x, r, 'harp', .55 - .1 * k, .6) for k, (un, x) in enumerate(zip((0, 2), o))]
    v = q.can(20); sc = [0, 2, 5, 7]
    for b0, s in ((1, '3:1 2:1 3:2 1:1 0:3'), (6, '4:2 3:1 2:1 1:1 2:3'), (11, '3:1 3:1 2:1 1:1 0:4')): [pl(v, A(q.t(0) + a), m, r, 'harp', .5, .5, .2) for a, d, m in tune(q, b0, s, D3, sc)]
    N = tune(q, 0, '3:3 2:1 1:2 2:1 0:4', D4, sc); pipes(v, q.t(15), [(a, d * .97, m, .4) for a, d, m in N], r, .12, D4, buzz=.5)
    return lay(pulse=(q.fx(p, .25, 1, 4500), -29.5), melody=(q.fx(v, .3, 1, 5000), -30))
@faith('aztec', E8 * 1.2, 8, [0, 3, 6], 4, 'field')
def aztec(q):   # the lake gardens at dusk: a hollow log that has two notes, a tall drum, and a clay flute with four holes
    r = q.r; p = q.can(24, 1); A = Man(r, .009)
    def log(m, v): f = float(hz(m)); return (ring_mod([f, f * 2.7, f * 5.1], [.16, .05, .02], [1, .3, .12], .6, r, .3, 2600) * v * .7).astype(F32)
    for b in range(24):
        if b % 8 > 5: continue
        [p.add(A(q.t(b, un)), log(D3 + 7 + (5 if k else 0), v), .55) for un, k, v in ((0, 0, .6), (2, 1, .4), (3, 0, .5), (5, 1, .4), (6, 0, .5))]; b % 2 == 0 and p.add(A(q.t(b)), drum(82, .4, .45, r, 1.05, .25, .05), .6)
    v = q.can(28); sc = [0, 3, 5, 7, 10]; f = lambda b0, s: (lambda N: v.add(q.t(b0), flute([(a, d * .94, m, .6) for a, d, m in N], N[-1][0] + N[-1][1] + .4, r, .22, (1, .12, .1, .02), 5, 9, 70, 4500, .04), .5, .2))(tune(q, 0, s, D4 + 12, sc)); f(3, '2:2 1:1 2:1 3:4 1:1 2:1 0:4'); f(12, '3:2 4:1 3:1 2:3 1:1 2:1 1:1 0:5'); f(21, '0:1 1:1 2:3 3:1 2:1 1:1 0:5')
    return lay(pulse=(q.fx(p, .2, 1, 5000), -31), melody=(q.fx(v, .4, 1, 5000), -30))
@faith('mesopotamian', BEAT * 1.4, 4, [0, 2], 4, 'court')
def mesopotamian(q):   # the marsh side of Ur: a big low lyre, plain seven notes, tuned the way the tablets say, by fifths; reeds, once
    r = q.r; sc = [0, 2.04, 4.08, 4.98, 7.02, 9.06, 11.1]; p = q.can(16, 1); A = Man(r, .015)
    for b in range(16):
        if b % 8 > 5: continue
        s = (0, -4.98, 0, -2.94)[b // 2 % 4]; pl(p, A(q.t(b)), D2 + s + (12 if s < -4 else 0), r, 'low', .55, .6); pl(p, A(q.t(b, 1.5)), D2 + 7.02 + s, r, 'low', .35, .5); pl(p, A(q.t(b, 3)), D3 + s, r, 'low', .35, .45)
    v = q.can(20)
    for b0, s in ((1, '4:1 3:1 2:2 3:1 1:1 0:3'), (6, '2:1 3:1 4:2 5:1 4:1 3:1 2:1 1:3'), (12, '7:2 6:1 5:1 4:1 3:1 2:1 1:1 0:4')): [pl(v, A(q.t(0) + a), m, r, 'lyre', .5, .5, .2) for a, d, m in tune(q, b0, s, D3, sc)]
    N = tune(q, 0, '4:3 3:1 2:2 1:2 0:4', D4, sc); pipes(v, q.t(16), [(a, d * .97, m, .4) for a, d, m in N], r, .12, D4, buzz=.5)
    return lay(pulse=(q.fx(p, .22, 1, 4500), -29.5), melody=(q.fx(v, .3, 1, 5000), -30))
