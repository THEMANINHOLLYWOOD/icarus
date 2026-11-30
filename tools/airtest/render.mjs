// Renders the game's own air (no music) offline through a scripted flight and reports, per stretch, how loud it is and
// where its energy sits (not deployed). It makes no sound: the browser is headless and muted, and the render is offline.
//   node tools/airtest/render.mjs <tag>            → <tag>.wav in the current folder, and a table
//   SEGS=segs2.json …   the big bird slowing, boosting and weaving · NOSAMPLES=1 …   without the recordings
// For reference (2026-11-30): the soundtrack arrives at the output at about −34 dB RMS; his air is kept 5–12 dB under it,
// with next to nothing above 2 kHz. Needs playwright (the paths below are this Mac's).
import fs from 'node:fs';
const { chromium } = await import('/Users/andres/.npm/_npx/9833c18b2d85bc59/node_modules/playwright/index.mjs');
const EXE = '/Users/andres/Library/Caches/ms-playwright/chromium-1243/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing';
const tag = process.argv[2] || 'run', ROOT = process.env.ROOT || '/Users/andres/Desktop/Coding/Icarus';
const browser = await chromium.launch({ headless: true, executablePath: fs.existsSync(EXE) ? EXE : undefined, args: ['--mute-audio'] });
const page = await (await browser.newContext()).newPage();
page.on('pageerror', e => console.log('PAGEERR', String(e).slice(0, 300)));
// (the files straight off the disk: whatever is in the working tree, or another folder)
await page.route('**/*', r => { const u = new URL(r.request().url()); let f = ROOT + decodeURIComponent(u.pathname); if (u.pathname === '/') return r.fulfill({ status: 200, contentType: 'text/html', body: '<!doctype html><title>t</title>' });
  if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: '' });
  const t = f.endsWith('.js') ? 'text/javascript' : f.endsWith('.json') ? 'application/json' : f.endsWith('.mp3') ? 'audio/mpeg' : 'application/octet-stream'; r.fulfill({ status: 200, contentType: t, body: fs.readFileSync(f) }); });
await page.goto('http://localhost:8131/');
const SEG = JSON.parse(fs.readFileSync(new URL('./' + (process.env.SEGS || 'segs.json'), import.meta.url)));
const out = await page.evaluate(async ({ SEG, samples }) => {
  const SR = 48000, FPS = 60, SECS = SEG.reduce((a, s) => a + s.T, 0);
  const off = new OfflineAudioContext({ numberOfChannels: 2, length: SR * SECS, sampleRate: SR });
  const { createAudio } = await import('/audio.js?' + Math.random());
  const audio = createAudio(); audio.init({ context: off, samples });
  await Promise.race([Promise.resolve(typeof audio.ready === "function" ? audio.ready() : audio.ready), new Promise(r => setTimeout(r, 8000))]); await new Promise(r => setTimeout(r, 500));
  let f = 0; const at = t => { let a = 0; for (const s of SEG) { if (t < a + s.T) return [s, t - a]; a += s.T; } return [SEG[SEG.length - 1], 0]; };
  const tick = () => { const t = f / FPS, [s, u] = at(t), w = 1 + 0.03 * Math.sin(t * 1.7) + 0.015 * Math.sin(t * 4.1);
    const turn = (s.turn || 0) * Math.sin(u * 1.3), st = { state: s.state || 'play', form: s.form || 'phoenix', speed: (s.speed2 !== undefined ? s.speed + (s.speed2 - s.speed) * u / s.T : (s.speed || 0)) * w, vy: (s.vy || 0) + 2 * Math.sin(t * 0.9), grounded: !!s.grounded, diving: !!s.diving, boost: !!s.boost, flame: 1, realm: 'over', summit: false, sky: 0.3, water: 0, skim: 0, sub: 0, rain: 0, burning: false, falling: false,
      wind: s.wind ?? 0.15, turn, bank: turn * 0.45, alt: s.alt ?? 300, perched: false, g: (s.g ?? 1) + Math.abs(turn) * (s.gk || 0) };
    audio.update(1 / FPS, st); if (s.flap && Math.floor(u * s.flap) !== Math.floor((u - 1 / FPS) * s.flap)) audio.sfx.flap?.(0.7);
    f++; if (f < FPS * SECS) off.suspend(f / FPS).then(tick); off.resume(); };
  off.suspend(1 / FPS).then(tick);
  const buf = await off.startRendering(), L = buf.getChannelData(0), R = buf.getChannelData(1), i16 = new Int16Array(L.length * 2);
  let clip = 0; for (let i = 0; i < L.length; i++) { const a = Math.max(-1, Math.min(1, L[i])), b = Math.max(-1, Math.min(1, R[i])); if (Math.abs(L[i]) > 1) clip++; i16[i * 2] = a * 32767; i16[i * 2 + 1] = b * 32767; }
  let s = ''; const u8 = new Uint8Array(i16.buffer); for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
  return { b64: btoa(s), SR, SECS, clip, loops: audio.stats?.().loops || [] };
}, { SEG, samples: process.env.NOSAMPLES ? false : undefined });
await browser.close();
const pcm = Buffer.from(out.b64, 'base64'), SR = out.SR, hdr = Buffer.alloc(44);
hdr.write('RIFF', 0); hdr.writeUInt32LE(36 + pcm.length, 4); hdr.write('WAVEfmt ', 8); hdr.writeUInt32LE(16, 16); hdr.writeUInt16LE(1, 20); hdr.writeUInt16LE(2, 22); hdr.writeUInt32LE(SR, 24); hdr.writeUInt32LE(SR * 4, 28); hdr.writeUInt16LE(4, 32); hdr.writeUInt16LE(16, 34); hdr.write('data', 36); hdr.writeUInt32LE(pcm.length, 40);
fs.writeFileSync(tag + '.wav', Buffer.concat([hdr, pcm]));
const x = new Int16Array(pcm.buffer, pcm.byteOffset, pcm.length / 2), N = 4096;
function fft(re, im) { const n = re.length; for (let i = 1, j = 0; i < n; i++) { let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; } }
  for (let len = 2; len <= n; len <<= 1) { const a = -2 * Math.PI / len, wr = Math.cos(a), wi = Math.sin(a); for (let i = 0; i < n; i += len) { let cr = 1, ci = 0; for (let k = 0; k < len / 2; k++) { const ur = re[i + k], ui = im[i + k], vr = re[i + k + len / 2] * cr - im[i + k + len / 2] * ci, vi = re[i + k + len / 2] * ci + im[i + k + len / 2] * cr; re[i + k] = ur + vr; im[i + k] = ui + vi; re[i + k + len / 2] = ur - vr; im[i + k + len / 2] = ui - vi; const t = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = t; } } } }
const BANDS = [0, 120, 400, 1000, 2000, 4000, 8000, 24000], db = v => (10 * Math.log10(v + 1e-14)).toFixed(1).padStart(6);
// A-weighting, so "how loud it is to an ear" is one number
const Aw = f => { const f2 = f * f, n = 12194 ** 2 * f2 * f2, d = (f2 + 20.6 ** 2) * Math.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2); return (n / d * 1.2589) ** 2; };
let t0 = 0; console.log('stretch'.padEnd(34), ' rms    dBA   peak | <120  -400   -1k   -2k   -4k   -8k   8k+ | centroid  rough  >2k%');
for (const s of SEG) { const a = Math.floor((t0 + Math.min(1.6, s.T * 0.35)) * SR), b = Math.floor((t0 + s.T) * SR); t0 += s.T;
  let sum = 0, pk = 0; const m = new Float32Array(b - a); for (let i = a; i < b; i++) { const v = (x[i * 2] + x[i * 2 + 1]) / 65534; m[i - a] = v; sum += v * v; pk = Math.max(pk, Math.abs(x[i * 2]) / 32767, Math.abs(x[i * 2 + 1]) / 32767); }
  const band = new Float64Array(BANDS.length - 1); let tot = 0, cen = 0, aw = 0, frames = 0;
  for (let o = 0; o + N <= m.length; o += N / 2) { const re = new Float64Array(N), im = new Float64Array(N); for (let i = 0; i < N; i++) re[i] = m[o + i] * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / N)); fft(re, im); frames++;
    for (let k = 1; k < N / 2; k++) { const f = k * SR / N, p = (re[k] * re[k] + im[k] * im[k]) / (N * N) * 8 / 3 * 2; tot += p; cen += p * f; aw += p * Aw(f); for (let j = 0; j < band.length; j++) if (f >= BANDS[j] && f < BANDS[j + 1]) band[j] += p; } }
  // roughness: how much the loudness flutters between 12 and 80 times a second (what static and a rattle have, and a steady rush has not)
  const H = 240, env = []; for (let o = 0; o + H <= m.length; o += H) { let e = 0; for (let i = 0; i < H; i++) e += m[o + i] * m[o + i]; env.push(Math.sqrt(e / H)); }
  let lp = env[0], hp = 0, mean = 0; const fl = []; for (const e of env) { lp += (e - lp) * 0.25; fl.push(e - lp); mean += e; } mean /= env.length; for (const v of fl) hp += v * v; const rough = Math.sqrt(hp / fl.length) / (mean + 1e-9);
  const hi = (band[4] + band[5] + band[6]) / (tot + 1e-14) * 100;
  console.log(s.name.padEnd(34), db(sum / m.length), db(aw / frames), (20 * Math.log10(pk + 1e-9)).toFixed(1).padStart(6), '|', [...band].map(v => db(v / frames)).join(''), '|', (cen / (tot + 1e-14)).toFixed(0).padStart(7), rough.toFixed(3).padStart(7), hi.toFixed(1).padStart(6)); }
console.log('clipped samples:', out.clip, ' loops loaded:', out.loops.join(','));
