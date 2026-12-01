// Renders one of the game's effects offline, by name, and says how loud it is and where its energy sits (not deployed).
// It makes no sound: the browser is headless and muted, and the render is offline.
//   node tools/airtest/sfx.mjs scream 1          → scream.wav in the current folder, and a line of numbers
// For reference: the soundtrack arrives at the output at about −34 dB RMS (see render.mjs).
import fs from 'node:fs';
const { chromium } = await import('/Users/andres/.npm/_npx/9833c18b2d85bc59/node_modules/playwright/index.mjs');
const EXE = '/Users/andres/Library/Caches/ms-playwright/chromium-1243/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing';
const name = process.argv[2] || 'scream', args = process.argv.slice(3).map(Number), ROOT = process.env.ROOT || '/Users/andres/Desktop/Coding/Icarus', SECS = +(process.env.SECS || 3);
const browser = await chromium.launch({ headless: true, executablePath: fs.existsSync(EXE) ? EXE : undefined, args: ['--mute-audio'] });
const page = await (await browser.newContext()).newPage();
page.on('pageerror', e => console.log('PAGEERR', String(e).slice(0, 300)));
await page.route('**/*', r => { const u = new URL(r.request().url()); const f = ROOT + decodeURIComponent(u.pathname); if (u.pathname === '/') return r.fulfill({ status: 200, contentType: 'text/html', body: '<!doctype html><title>t</title>' });
  if (!fs.existsSync(f)) return r.fulfill({ status: 404, body: '' });
  r.fulfill({ status: 200, contentType: f.endsWith('.js') ? 'text/javascript' : f.endsWith('.json') ? 'application/json' : f.endsWith('.mp3') ? 'audio/mpeg' : 'application/octet-stream', body: fs.readFileSync(f) }); });
await page.goto('http://localhost:8131/');
const out = await page.evaluate(async ({ name, args, SECS }) => {
  const SR = 48000, off = new OfflineAudioContext({ numberOfChannels: 2, length: SR * SECS, sampleRate: SR });
  const { createAudio } = await import('/audio.js?' + Math.random());
  const audio = createAudio(); audio.init({ context: off, samples: false });
  await new Promise(r => setTimeout(r, 600));
  off.suspend(0.2).then(() => { try { audio.sfx[name](...args); } catch (e) { console.log(String(e)); } off.resume(); });
  const buf = await off.startRendering(), L = buf.getChannelData(0), R = buf.getChannelData(1), i16 = new Int16Array(L.length * 2);
  for (let i = 0; i < L.length; i++) { i16[i * 2] = Math.max(-1, Math.min(1, L[i])) * 32767; i16[i * 2 + 1] = Math.max(-1, Math.min(1, R[i])) * 32767; }
  let s = ''; const u8 = new Uint8Array(i16.buffer); for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
  return { b64: btoa(s), SR, has: typeof audio.sfx[name] };
}, { name, args, SECS });
await browser.close();
const pcm = Buffer.from(out.b64, 'base64'), SR = out.SR, hdr = Buffer.alloc(44);
hdr.write('RIFF', 0); hdr.writeUInt32LE(36 + pcm.length, 4); hdr.write('WAVEfmt ', 8); hdr.writeUInt32LE(16, 16); hdr.writeUInt16LE(1, 20); hdr.writeUInt16LE(2, 22); hdr.writeUInt32LE(SR, 24); hdr.writeUInt32LE(SR * 4, 28); hdr.writeUInt16LE(4, 32); hdr.writeUInt16LE(16, 34); hdr.write('data', 36); hdr.writeUInt32LE(pcm.length, 40);
fs.writeFileSync(name + '.wav', Buffer.concat([hdr, pcm]));
const x = new Int16Array(pcm.buffer, pcm.byteOffset, pcm.length / 2), n = x.length / 2, m = new Float32Array(n); let pk = 0;
for (let i = 0; i < n; i++) { m[i] = (x[i * 2] + x[i * 2 + 1]) / 65534; pk = Math.max(pk, Math.abs(x[i * 2]) / 32767, Math.abs(x[i * 2 + 1]) / 32767); }
// where it is sounding (above a thousandth of its peak), its level there, and its loudest twentieth of a second
let a = 0, b = n - 1; while (a < n && Math.abs(m[a]) < pk * 0.02) a++; while (b > a && Math.abs(m[b]) < pk * 0.02) b--;
let sum = 0; for (let i = a; i <= b; i++) sum += m[i] * m[i];
let loud = 0; const W = SR / 20; for (let o = a; o + W <= b; o += W / 2) { let e = 0; for (let i = 0; i < W; i++) e += m[o + i] * m[o + i]; loud = Math.max(loud, e / W); }
// how its energy is shared out, by a plain DFT of bands (Goertzel would do; this is small)
const N = 8192, BANDS = [0, 250, 500, 1000, 2000, 4000, 24000], band = new Float64Array(BANDS.length - 1); let tot = 0;
function fft(re, im) { const n = re.length; for (let i = 1, j = 0; i < n; i++) { let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; } }
  for (let len = 2; len <= n; len <<= 1) { const an = -2 * Math.PI / len, wr = Math.cos(an), wi = Math.sin(an); for (let i = 0; i < n; i += len) { let cr = 1, ci = 0; for (let k = 0; k < len / 2; k++) { const ur = re[i + k], ui = im[i + k], vr = re[i + k + len / 2] * cr - im[i + k + len / 2] * ci, vi = re[i + k + len / 2] * ci + im[i + k + len / 2] * cr; re[i + k] = ur + vr; im[i + k] = ui + vi; re[i + k + len / 2] = ur - vr; im[i + k + len / 2] = ui - vi; const t = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = t; } } } }
for (let o = a; o + N <= b; o += N / 2) { const re = new Float64Array(N), im = new Float64Array(N); for (let i = 0; i < N; i++) re[i] = m[o + i] * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / N)); fft(re, im);
  for (let k = 1; k < N / 2; k++) { const f = k * SR / N, p = re[k] * re[k] + im[k] * im[k]; tot += p; for (let j = 0; j < band.length; j++) if (f >= BANDS[j] && f < BANDS[j + 1]) band[j] += p; } }
const db = v => (10 * Math.log10(v + 1e-14)).toFixed(1);
console.log(`${name}(${args.join(', ')}) [${out.has}]: sounds for ${((b - a) / SR).toFixed(2)} s · rms ${db(sum / Math.max(1, b - a))} dB · loudest 50 ms ${db(loud)} dB · peak ${(20 * Math.log10(pk + 1e-9)).toFixed(1)} dB`);
console.log('share of its energy:', BANDS.slice(0, -1).map((f, j) => `${f}-${BANDS[j + 1] >= 24000 ? '' : BANDS[j + 1]} Hz ${(band[j] / (tot + 1e-14) * 100).toFixed(0)}%`).join(' · '));
