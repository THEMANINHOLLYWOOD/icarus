# Measures what was rendered, from the mp3 files themselves (nothing is played).   /usr/bin/python3 tools/score/check.py [names…] [--pic folder]
#   loud: BS.1770, the whole cue with every layer in · tp: true peak of the worst file · sum: peak of all layers together
#   <45, >8k: share of the energy down there and up there · seam: the step where a layer comes round, against the biggest one near it, and that step in dB (under -60 nobody hears it)
#   slip: how far the layers' marks are from where they should be, in samples at 48 kHz · bass: share of the bars the bass is silent
import sys, json
from kit import *
import render, cues
def layer(name, l, e=None):
    ch = l['ch']; y = render.read(render.OUT + '/' + l['f'], ch); m = y[:int(.2 * SR)].mean(1); m = bp(m, 500, 2000) if 0 else m; t = np.arange(len(m)); w = m[:int(.16 * SR)] ** 2; w[w < w.max() * .02] = 0; c = (w * t[:len(w)]).sum() / w.sum(); return y, c - render.MARK * SR
def bands(x):
    x = x.mean(1); n = 8192; w = np.hanning(n); P = 0
    for i in range(0, len(x) - n, n * 2): P = P + np.abs(np.fft.rfft(x[i:i + n] * w)) ** 2
    f = np.fft.rfftfreq(n, 1 / SR); s = P.sum() + 1e-20; return [100 * P[(f >= a) & (f < b)].sum() / s for a, b in ((0, 45), (45, 120), (120, 400), (400, 2000), (2000, 8000), (8000, 24000))]
def cue(name, pic=None):
    M = json.load(open(render.META + '/' + name + '.json')); Y = {}; out = []
    for l in M['layers']:
        y, slip = layer(name, l); a = int(round(render.PRE * SR + slip)); n = int(round(l['len'] * SR)); b = y[a:a + n]; join = np.abs(b[0] - b[-1]).max(); st = max(np.abs(np.diff(b[-4000:], axis=0)).max(), np.abs(np.diff(b[:4000], axis=0)).max()); after = y[a + n:a + n + 2400]; same = np.sqrt(((after - b[:2400]) ** 2).mean()) / (np.sqrt((b[:2400] ** 2).mean()) + 1e-6); b = b * l['g']; Y[l['n']] = b; out.append((l['n'], round(lufs(b), 1), round(tp(y), 1), round(slip, 1), round(float(join / (st + 1e-6)), 2), round(20 * np.log10(join * l['g'] + 1e-6))))
    N = int(max(l['len'] for l in M['layers']) * SR); S = sum(np.resize(np.repeat(x, 2, 1) * .7071 if x.shape[1] == 1 else x, (N, 2)) for x in Y.values()); B = bands(S); d = list(Y.values())[0][:, 0]; k = int(M['bar'] * SR); lo = lp(d, 160); e = np.array([np.sqrt((lo[i * k:(i + 1) * k] ** 2).mean()) for i in range(len(lo) // k)]); rest = (e < e.max() * .12).mean()
    print(flush=True, end=''); print('%-14s loud %6.1f  sum pk %5.1f  bands<45 %4.1f |120 %4.1f |400 %4.1f |2k %4.1f |8k %4.1f |>8k %4.2f  bass rests %3d%%' % (name, lufs(S), tp(S), *B, round(rest * 100))); print('    ' + '  '.join('%s %.1f tp%.1f slip%.1f seam%.2f/%d' % o for o in out))
    if pic:
        from PIL import Image; sys.path.insert(0, os.path.dirname(pic.rstrip('/'))); from look import spec; im = [spec(S, title=name + ' ALL', H=230, W=1000, win=.08)] + [spec(np.resize(y, (N, y.shape[1])), title=k, H=150, W=1000, win=.08) for k, y in Y.items()]; H = sum(i.size[1] + 4 for i in im); O = Image.new('L', (1000, H), 60); y0 = 0
        for i in im: O.paste(i, (0, y0)); y0 += i.size[1] + 4
        O.save(pic + '/' + name + '.png')
    return S, Y, M
if __name__ == '__main__':
    a = sys.argv[1:]; pic = None
    if '--pic' in a: i = a.index('--pic'); pic = a[i + 1]; del a[i:i + 2]; os.makedirs(pic, exist_ok=True)
    for n in a or list(render.CUES):
        try: cue(n, pic)
        except FileNotFoundError: print(n, 'not rendered')
