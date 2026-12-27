# Can the theme be found in what was rendered, by something that was not told where it is? The pitches of a layer are read from
# its mp3, and the theme (right way up, upside down, backwards) is tried at every place, height and pace; then thirty-six made-up
# five-note tunes in the same rhythm are tried the same way. z: how far the theme stands above them (over 3.5, and on a D: it is there).
#   /usr/bin/python3 tools/score/check_theme.py [names…]      with "pulse" or "metal" after a name: that layer, which should find nothing
import sys, json
from kit import *
import render
HOP = .08; MS = np.arange(27, 88, .5)
def pitches(x):
    x = x.mean(1); n = 8192; w = np.hanning(n); k = int(HOP * SR); F = [np.abs(np.fft.rfft(x[i:i + n] * w, 2 * n)) for i in range(0, len(x) - n, k)]; F = np.array(F) ** .5; f = hz(MS); S = 0
    for h in range(1, 7): S = S + F[:, np.minimum(np.round(f * h * 2 * n / SR).astype(int), F.shape[1] - 1)] * .8 ** h
    lo = F[:, np.minimum(np.round(f * .5 * 2 * n / SR).astype(int), F.shape[1] - 1)]; S = S - .5 * lo; S = S - np.median(S, 1, keepdims=True); S = np.maximum(S, 0); loud = F.max(1); return S / (S.max(1, keepdims=True) + 1e-6) * (loud > loud.max() * .12)[:, None]
BENT = {'boss.serpent': [-2, 0, 7, 5, 1], 'boss.gaze': [-2, 0, 7, 6.5, 1], 'pit': [-1, 0, 7, 6.5, 0]}   # (here it is meant to be wrong: it ends a half step high, or a quarter tone out)
def best(S, deg, ks):
    C = np.vstack([np.zeros((1, S.shape[1])), np.cumsum(np.vstack([S, S[:int(24 / HOP)]]), 0)]); T0 = len(S); top = (0, 0, 0, 0)
    for k in ks:
        t = np.array([0, 1, 4, 8, 9]) * k / HOP; d = np.array([1, 3, 4, 1, 3.5]) * k / HOP; W = np.array([1.2, 1, 1, 1.2, .8]); tot = 0; ok = np.arange(14, S.shape[1] - 16)
        for a, e, g, wt in zip(t, d, deg, W):
            i = (np.arange(T0) + int(a + .12 * e)); j = np.minimum(i + max(1, int(.72 * e)), len(C) - 1); i = np.minimum(i, len(C) - 2); q = (C[j] - C[i]) / np.maximum(1, j - i)[:, None]; tot = tot + wt * np.minimum(1, q[:, ok + int(round(g * 2))])
        v = tot / W.sum(); m = np.unravel_index(v.argmax(), v.shape); top = max(top, (float(v[m]), m[0] * HOP, float(MS[ok[m[1]]]), float(k)))
    return top
def look(name, which=None):
    M = json.load(open(render.META + '/' + name + '.json')); L = [l for l in M['layers'] if (l['n'] == which if which else l['n'] in ('melody', 'voice'))]
    if not L: return
    l = L[0]; y = render.read(render.OUT + '/' + l['f'], l['ch'])[int(render.PRE * SR):][:int(l['len'] * SR)]; S = pitches(y); u = M['u']; ks = sorted({round(k, 3) for k in [BEAT, u, u * 1.5, u * 2, u * 2.25, u * 2.3333, u * 2.5, u * 3, u * 3.2, BEAT * 1.4, BEAT * 1.5] if .3 < k < 1.6}); r = rg('ctl', 0); ctl = []
    while len(ctl) < 36:
        c = [int(v) for v in r.integers(-7, 8, 5)]
        if min(abs(a - b) for a, b in zip(c, c[1:])) and c not in (TH, UP, TH[::-1]): ctl.append(c)
    v = np.array([best(S, c, ks)[0] for c in ctl]); R = [(w, best(S, d, ks)) for w, d in (('whole', TH), ('upside down', UP), ('backwards', TH[::-1]), *((('bent', BENT[name]),) if name in BENT else ()))]; R.sort(key=lambda q: -q[1][0]); print('%-18s' % (name + (' ' + which if which else '')), '  '.join('%s z %.1f (at %.1f s on %.1f, %.2f s a beat)' % (w, (b[0] - v.mean()) / v.std(), b[1], b[2], b[3]) for w, b in R[:2]), flush=True)
if __name__ == '__main__':
    a = sys.argv[1:] or [n for n in render.CUES if not n.startswith('faith')]; i = 0
    while i < len(a): w = a[i + 1] if i + 1 < len(a) and a[i + 1] in ('pulse', 'metal', 'drone') else None; look(a[i], w); i += 2 if w else 1
