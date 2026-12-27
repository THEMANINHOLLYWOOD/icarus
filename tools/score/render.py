# Renders the score: each cue's layers going round, the once-heard beginning, the ending; the stings, tells, voices and signs.
#   /usr/bin/python3 tools/score/render.py sea forge …      those cues (or: war boss book faith shots all; -j 4 for four at once)
#   /usr/bin/python3 tools/score/render.py index            puts music/score/index.json together from what has been rendered
# What it keeps while it works (gongs, the song, the layers as they were before mp3) is in $SCORE_TMP, or the system's temp folder.
import sys, json, time, traceback
from kit import *
import cues, cues2, shots
CUES = cues.CUES; OUT = ROOT + '/music/score'; META = TMP + '/meta'; STEM = TMP + '/stems'
for d in (OUT, META, STEM): os.makedirs(d, exist_ok=True)
MARK, PRE, POST = .06, .3, .3   # where the mark sits, where the sound begins, how much is kept after the end
LV = {'drone': 0, 'pulse': 1, 'metal': 2, 'melody': 3, 'voice': 3}
# rate, channels, kilobits (or, under ten, lame's own measure of quality: layers that are mostly silence cost almost nothing)
FMT = {'drone': (24000, 1, 26), 'pulse': (32000, 1, 6), 'metal': (32000, 2, 50), 'melody': (24000, 2, 50), 'voice': (24000, 2, 50), 'intro': (32000, 2, 64), 'end': (32000, 2, 60)}
CALM = {'drone': (24000, 1, 24), 'pulse': (24000, 1, 6), 'metal': (24000, 2, 40), 'melody': (24000, 2, 6), 'voice': (24000, 2, 44), 'intro': (24000, 2, 48), 'end': (24000, 2, 48)}

def mark(n=int(PRE * SR)):   # every decoder puts its own silence in front of an mp3: this small blip, played to nobody, says exactly how much
    x = np.zeros(n); m = int(.012 * SR); c = int(MARK * SR); x[c - m // 2:c - m // 2 + m] = np.hanning(m) ** 2 * np.sin(2 * np.pi * 1000 * (np.arange(m) - m / 2) / SR + np.pi / 2) * .5; return x
def write(path, x, fmt):
    sr, ch, kb = fmt; x = x if x.ndim == 2 else x[:, None]; x = x.mean(1, keepdims=True) if ch == 1 and x.shape[1] == 2 else np.repeat(x, 2, 1) if ch == 2 and x.shape[1] == 1 else x
    q = path + '.%d.mp3' % os.getpid(); a = ['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-map_metadata', '-1', '-ar', str(sr), '-c:a', 'libmp3lame', *(['-q:a', str(kb)] if kb < 10 else ['-abr', '1', '-b:a', '%dk' % kb]), '-compression_level', '0', q]; subprocess.run(a, input=np.ascontiguousarray(x, F32).tobytes(), check=True); os.replace(q, path); return os.path.getsize(path)
def read(path, ch): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ar', str(SR), '-ac', str(ch), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, F32).reshape(-1, ch)

def seat(x, want, loop, ceil=-3.):   # as loud as it should be, and never over
    y = limit(x * db(want - lufs(x)), ceil, loop); return limit(y * db(clamp(want - lufs(y), -6, 6)), ceil, loop)
def save(name, layer, x, loop, calm=False):
    g = db(tp(x)) / db(-2.2); f = x / F32(g); n = len(f); p, z = int(.1 * SR), int(POST * SR); lead = np.zeros((int(PRE * SR), f.shape[1]), F32); lead += mark()[:, None]
    if loop: lead[-p:] += f[-p:] * cosfade(p)[:, None]; tail = f[:z]
    else: tail = np.zeros((z, f.shape[1]), F32)
    F = (CALM if calm else FMT)[layer]; fn = '%s-%s.mp3' % (name, layer); size = write(OUT + '/' + fn, np.concatenate([lead, f, tail]), F); np.save(STEM + '/%s-%s.npy' % (name, layer), x.astype(F32)); return dict(f=fn, len=round(n / SR, 6), g=round(float(g), 4), ch=F[1], kb=round(size / 1024))
def one(name):
    C = CUES[name]; q = cues.Q(name, C['unit'], C['per'], C['grid'], C['H'], C['room']); t = time.time(); np.random.seed(seed(name)); R = C['fn'](q); calm = C['kind'] != 'fight'; L = {}
    for k, v in R.items():
        if k in LV: L[k] = seat(v[0].x, v[1], True)
    n = int(60 * SR); tot = sum(np.resize(np.repeat(x, 2, 1) * .7071 if x.shape[1] == 1 else x, (n, 2)) for x in L.values()); trim = C['loud'] - lufs(tot); M = dict(u=q.u, per=q.per, grid=q.grid, bar=q.bar, H=q.H, kind=C['kind'], root=C['root'], layers=[])
    for k, x in L.items(): x = limit(x * F32(db(trim)), -2.5, True); L[k] = x; M['layers'].append(dict(n=k, lv=min(1, LV[k]) if calm else LV[k], **save(name, k, x, True, calm)))
    for k in ('intro', 'end'):
        if k in R: x = seat(R[k][0].x, R[k][1] + (0 if k == 'end' else trim * .5), False, -2.5); M[k] = save(name, k, edges(x, .003, .05), False, calm)
    if 'intro' in R: M['intro']['at'] = round(R['intro'][0].at, 6)
    json.dump(M, open(META + '/' + name + '.json', 'w')); print('%-14s %5.1f s  %s' % (name, time.time() - t, '  '.join('%s %.0fs %dk %.1f' % (l['n'], l['len'], l['kb'], lufs(L[l['n']])) for l in M['layers'])), 'trim %.1f' % trim, flush=True)
def safe(n):
    try: one(n) if n in CUES else shots.make(n, sys.modules[__name__])
    except Exception: print('FAILED', n); traceback.print_exc(); return 1
    return 0
def index():
    I = dict(v=hashlib.md5(b''.join(open(OUT + '/' + f, 'rb').read() for f in sorted(os.listdir(OUT)) if f.endswith('.mp3'))).hexdigest()[:8], mark=MARK, pre=PRE, cues={}, shots={})
    for n in CUES: p = META + '/' + n + '.json'; os.path.exists(p) and I['cues'].__setitem__(n, json.load(open(p)))
    for n in shots.NAMES: p = META + '/shot-' + n + '.json'; os.path.exists(p) and I['shots'].__setitem__(n, json.load(open(p)))
    json.dump(I, open(OUT + '/index.json', 'w'), separators=(',', ':')); sz = sum(os.path.getsize(OUT + '/' + f) for f in os.listdir(OUT)); print(len(I['cues']), 'cues', len(I['shots']), 'shots', round(sz / 1e6, 2), 'MB')
if __name__ == '__main__':
    a = sys.argv[1:]; j = 1
    if '-j' in a: i = a.index('-j'); j = int(a[i + 1]); del a[i:i + 2]
    G = dict(war=[n for n in CUES if '.' not in n], boss=[n for n in CUES if n.startswith('boss.')], book=[n for n in CUES if n.startswith('book.')], faith=[n for n in CUES if n.startswith('faith.')], shots=list(shots.NAMES)); G['all'] = list(CUES) + G['shots']
    W = [n for x in a for n in (G[x] if x in G else [x]) if x != 'index']
    if W:
        if j > 1:
            from multiprocessing import get_context
            with get_context('spawn').Pool(j, maxtasksperchild=3) as P: bad = sum(P.imap_unordered(safe, W))
        else: bad = sum(map(safe, W))
        print('failed:', bad)
    index()
