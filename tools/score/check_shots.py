# The short sounds, measured: loudness and peak of each, how far apart the nine warnings are by ear (bands, brightness, how
# noisy, how it beats, which way it moves; the last second only, which is all he may get), and the same for the eleven throats.
#   /usr/bin/python3 tools/score/check_shots.py [--pic folder]
import sys, json
from kit import *
import render, shots
EDGE = [30, 80, 160, 320, 640, 1250, 2500, 5000, 10000]
def load(n):
    M = json.load(open(render.META + '/shot-' + n + '.json')); ch = 2 if n in ('sting', 'fate') else 1; y = render.read(render.OUT + '/' + M['f'], ch); m = y[:int(.16 * SR)].mean(1) ** 2; m[m < m.max() * .02] = 0; off = (m * np.arange(len(m))).sum() / m.sum() / SR - render.MARK; return M, y, off
def cut(y, off, q): a = int((q[0] + off) * SR); return y[a:a + int(q[1] * SR)]
def feel(x):
    x = x.mean(1); n = 2048; h = 512; w = np.hanning(n); S = np.array([np.abs(np.fft.rfft(x[i:i + n] * w)) ** 2 for i in range(0, len(x) - n, h)]) + 1e-12; f = np.fft.rfftfreq(n, 1 / SR); E = S.sum(1); P = S.sum(0); b = np.array([P[(f >= a) & (f < c)].sum() for a, c in zip(EDGE, EDGE[1:])]); b = 10 * np.log10(b / b.sum() + 1e-5); k = f > 0; cen = lambda p: np.exp((np.log(f[k]) * p[k]).sum() / p[k].sum()); half = len(S) // 2; mv = 12 * np.log2(cen(S[half:].sum(0)) / cen(S[:half].sum(0))); flat = np.mean([np.log10(np.exp(np.log(s[(f > 100) & (f < 6000)]).mean()) / s[(f > 100) & (f < 6000)].mean()) for s in S[E > E.max() * .02]])
    e = np.log(E + E.max() * 1e-3); e = e - uniform_filter1d(e, 25); beat = e.std() * 6; flux = np.maximum(np.diff(np.log(S[:, k] + S.max() * 1e-5), axis=0), 0).mean() * 12; return np.r_[b / 6, 3 * np.log2(cen(P) / 500), flat * 3, beat, flux, np.clip(mv, -24, 24) / 4]
def apart(F, what):
    N = list(F); D = np.array([[np.linalg.norm(F[a] - F[b]) for b in N] for a in N]); D[np.eye(len(N)) > 0] = 99; print(what, 'nearest neighbours:', '  '.join('%s-%s %.1f' % (a, N[D[i].argmin()], D[i].min()) for i, a in enumerate(N))); return D
if __name__ == '__main__':
    pic = sys.argv[sys.argv.index('--pic') + 1] if '--pic' in sys.argv else None; sys.path.insert(0, os.path.dirname(pic.rstrip('/')) if pic else '.'); im = []
    if pic: from look import spec
    for n in shots.NAMES:
        M, y, off = load(n); out = []
        for k, L in M['at'].items():
            for q in L: x = cut(y, off, q) * q[2]; out.append('%s %.1f/%.1f' % (k, shots.loudest(x), tp(x)))
        print('%-14s off %.2f ms  ' % (n, off * 1000) + '  '.join(out))
    M, y, off = load('tell'); K = [k for k in M['at'] if '.' not in k]; F = {}
    for k in K:
        x = cut(y, off, M['at'][k][0]); e = uniform_filter1d(x[:, 0].astype(float) ** 2, 480); last = np.nonzero(np.abs(x[:, 0]) > np.abs(x).max() * .05)[0][-1]; F[k] = feel(x[-SR:]); print('  %-7s loud until %.1f ms before the blow; loudest at %.0f ms before' % (k, (len(x) - last) / SR * 1000, (len(x) - e.argmax()) / SR * 1000))
        if pic: im.append((k, np.r_[cut(y, off, M['at'][k + '.head'][0]), np.zeros((2400, 1), F32), x]))
    apart(F, 'warnings (last second):'); H = {k: feel(np.r_[cut(y, off, M['at'][k + '.head'][0]), np.zeros((4800, 1))]) for k in K}; apart(H, 'warnings (first word):'); B = {}
    for n in shots.NAMES:
        if n.startswith('beast-'): M, y, off = load(n); X = [cut(y, off, q) for q in M['at']['anger']]; B[n[6:]] = np.mean([feel(x) for x in X], 0); im.append((n, np.concatenate([cut(y, off, M['at'][m][0]) for m in ('idle', 'anger', 'hurt', 'death')]))) if pic else 0
    apart(B, 'throats (angry):')
    if pic:
        from PIL import Image; P = [spec(x, title=t, H=170, W=640, win=.04) for t, x in im]; h = P[0].size[1] + 6; O = Image.new('L', (3 * 646, h * ((len(P) + 2) // 3)), 80); [O.paste(p, ((i % 3) * 646, (i // 3) * h)) for i, p in enumerate(P)]; O.save(pic + '/shots.png')
