// The music of the new world, and the sounds that belong to it: warnings, throats, a monster's name on a drum.
// It is all rendered beforehand (tools/score) and lies in music/score; index.json says what is there. Here it is only played:
// up to four layers of a cue on one clock, going round for as long as is wanted, changing where the bar changes. While a cue
// plays the soundtrack is turned down to nothing (never stopped: Safari would not start it again), and gets the room back after.
//   cue(name, { level, fade }) · level(n) · lose(layer) · stop(fade) · sting(name, { k }) · tell(kind, { x, y, z, secs })
//   beast(voice, { x, y, z, size, mood }) · sign(id) · beat()
// Until the music has come, or with the sound off, every one of these does nothing and says nothing.
const DIR = new URL('../music/score/', import.meta.url), INDEX = new URL('index.json', DIR).href;
// a monster's name in long (2) and short (1) syllables, as it is said in Greek; the Sphinx knocks her riddle: four, two, three
const NAME = { typhon: '122', python: '22', aresdragon: '12112', argus: '22122', medusa: '121', cetus: '21', lion: '121121', hydra: '21222', bull: '212', cerberus: '211', boar: '2111211', chimera: '121',
  talos: '12', minotaur: '2221', sphinx: '1111.11.111', polyphemus: '1121', scylla: '21', cronus: '1221122', kronos: '1221122' };
const THROAT = { typhon: 'roar', python: 'hiss', aresdragon: 'hiss', argus: 'stone', medusa: 'hiss', cetus: 'bellow', lion: 'roar', hydra: 'hiss', bull: 'bellow', cerberus: 'bark', boar: 'growl', chimera: 'roar', talos: 'bronze', minotaur: 'bellow', sphinx: 'whisper', polyphemus: 'moan', scylla: 'shriek', cronus: 'stone', kronos: 'stone' };   // (only so that it is here before it is wanted)
const FATE = new Set(['phase', 'kill', 'win', 'lose', 'quake']), LOUD = new Set(['hit', 'weak', 'quake', 'wings']);   // (those are blows, not music)
const SWELL = 2.6;   // how long the longest warning is; a shorter one is its last part, so it always ends on the blow
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mod = (a, n) => ((a % n) + n) % n, nap = ms => new Promise(r => setTimeout(r, ms));

// a level that knows where it is, so that a new wish can be laid over one that has not happened yet, without a click
class Fader {
  constructor(p, v) { this.p = p; p.value = v; this.a = this.b = v; this.s = this.e = 0; }
  at(t) { return t <= this.s ? this.a : t >= this.e ? this.b : this.a + (this.b - this.a) * (t - this.s) / (this.e - this.s); }
  to(v, t, d, now) {
    const n = this.at(now); t = Math.max(t, now + 0.005); d = Math.max(0.004, d);
    this.p.cancelScheduledValues(0); this.p.setValueAtTime(n, now); this.p.setValueAtTime(n, t); this.p.linearRampToValueAtTime(v, t + d); this.a = n; this.b = v; this.s = t; this.e = t + d;
  }
}

export function open(G, GM) {
  const A = G.audio, small = !!G.TOUCH, heard = new Set(), shots = new Map(), playing = new Set();
  let I = null, Ip = null, cur = null, going = [], want = null, seq = 0, busy = null, retry = 0, force = false, last = null, backAt = 0, held = false, name = null, count = 0;
  const now = () => A.ctx.currentTime, on = () => !!(A && A.ctx && (force || !A.muted));
  const late = () => clamp(A.ctx.outputLatency || A.ctx.baseLatency || 0, 0, 0.15);   // (what is asked for now is heard this much later: a warning has to end when the blow is seen)

  // ── fetching. Every mp3 comes out of every decoder with some silence of the decoder's own in front: a small blip at a known place in the file says how much
  const index = () => I ? Promise.resolve(I) : (Ip ||= fetch(INDEX).then(r => { if (!r.ok) throw 0; return r.json(); }).then(j => (I = j)).catch(e => { Ip = null; throw e; }));
  async function decode(f) {
    const r = await fetch(new URL(f + '?v=' + I.v, DIR).href); if (!r.ok) throw 0; const raw = await r.arrayBuffer(); let b = null;
    if (small) { try { b = await new OfflineAudioContext(1, 1, 24000).decodeAudioData(raw.slice(0)); } catch {} }   // (on a phone a minute of music is kept at half the rate and in one channel: 6 MB and not 24)
    b ||= await A.ctx.decodeAudioData(raw); const sr = b.sampleRate;
    if (small && b.numberOfChannels > 1) { const m = A.ctx.createBuffer(1, b.length, sr), o = m.getChannelData(0), l = b.getChannelData(0), q = b.getChannelData(1); for (let i = 0; i < o.length; i++) o[i] = (l[i] + q[i]) * 0.6; b = m; }
    const d = b.getChannelData(0), n = Math.min(d.length, Math.floor(0.19 * sr)); let top = 0, s = 0, w = 0; for (let i = 0; i < n; i++) top = Math.max(top, d[i] * d[i]);
    for (let i = 0; i < n; i++) { const e = d[i] * d[i]; if (e > top * 0.02) { s += e; w += e * i; } }
    return { b, off: top > 1e-3 ? w / s / sr - I.mark : 0, k: b.numberOfChannels === 1 ? Math.SQRT1_2 : 1 };   // (one channel is heard from both sides: 3 dB more than it was measured at)
  }

  // ── a cue
  const top = C => C.L.reduce((m, l) => Math.max(m, l.lv), 0);
  function thin(C, l) {   // after the third time round the music starts to leave things out: first the tune, then the bronze; in the quiet ones, now and then, all of it
    const n = C.round; if (n < 3 || (C.calm && C.level > 1)) return false; if (l.n === 'melody' || l.n === 'voice') return n % 3 !== 2; if (l.n === 'metal') return n % 2 === 1; return C.calm && n % 5 === 4;
  }
  const open_ = (C, l) => l.lv <= C.level && !C.lost.has(l.n) && !thin(C, l);
  const nextBar = (C, t) => C.t0 + Math.max(0, Math.ceil((t + 0.03 - C.t0) / C.D.bar)) * C.D.bar;
  function nextBeat(C, t) { const x = (t + 0.015 - C.t0) / C.D.bar, b = Math.floor(x), u = (x - b) * C.D.per; for (const g of C.D.grid) if (g >= u) return C.t0 + b * C.D.bar + g * C.D.u; return C.t0 + (b + 1) * C.D.bar; }
  function gates(C, at) {   // what should be heard is let in on the bar; what should not is let ring to the next beat
    const t = now(), b = at ?? nextBar(C, t); for (const l of C.L) { if (!l.src) continue; const v = open_(C, l) ? 1 : 0; if (l.F.b !== v) l.F.to(v, v ? b - 0.008 : b, v ? 0.008 : Math.min(0.5, C.D.u * 2), t); }
  }
  function join(C, l, first) {   // a layer takes its place on the clock: from the beginning, or in the middle if it came late
    const x = A.ctx, t = now(), len = l.len, s = x.createBufferSource(), g = x.createGain(), k = x.createGain(), a = l.B.off + I.pre, when = Math.max(C.t0, t + 0.06);
    s.buffer = l.B.b; s.loop = true; s.loopStart = a; s.loopEnd = a + len; k.gain.value = l.g * l.B.k; s.connect(g); g.connect(k); k.connect(C.out); l.src = s; l.node = k;
    const hear = open_(C, l); l.F = new Fader(g.gain, first && hear ? 1 : 0); s.start(when, a + mod(when - C.t0, len)); if (!first && hear) l.F.to(1, nextBar(C, t + 0.06) - 0.008, 0.008, t);
  }
  function once(def, B, t, dest, k = 1) { const s = A.ctx.createBufferSource(), g = A.ctx.createGain(); s.buffer = B.b; g.gain.value = def.g * B.k * k; s.connect(g); g.connect(dest); s.start(t, B.off + I.pre, def.len + 0.05); s.onended = () => { try { g.disconnect(); } catch {} }; return s; }
  function away(C, t, f) { C.F.to(0, t, f, now()); C.dead = Math.max(t, now()) + f + 0.05; going.push(C); if (C.intro) try { C.intro.stop(C.dead); } catch {} }
  function drop(l) { try { l.src?.stop(); l.src?.disconnect(); l.node?.disconnect(); } catch {} l.src = l.node = l.B = null; }
  function bury(C) { C.L.forEach(drop); try { C.out.disconnect(); } catch {} C.gone = true; }
  function room(k, s) { held = !k; backAt = 0; A.songHold?.(k, s); }

  async function go() {
    const w = want; if (!w || !on() || busy === w.name || performance.now() < retry) return; const id = ++seq; busy = w.name;
    try {
      await index(); const D = I.cues[w.name]; if (!D) { if (want === w) want = null; return; }
      const C = { n: w.name, D, L: D.layers.map(l => ({ ...l })), calm: D.kind !== 'fight', level: w.level, lost: new Set(), round: 0, live: () => id === seq || cur === C }, need = C.L.filter((l, i) => l.lv <= w.level || !i), rest = C.L.filter(l => !need.includes(l));
      if (small) { const has = [cur, ...going].filter(Boolean).flatMap(c => c.L.filter(l => l.B).map(l => [c, l])); while (has.length && has.length + need.length > 5) { const [c, l] = has.sort((a, b) => a[1].lv - b[1].lv).pop(); if (l.F) l.F.to(0, now(), 0.3, now()); setTimeout(() => drop(l), 450); } }   // (never more than five of them in a phone at once: the old music gives up its upper parts first)
      let intro = null; await Promise.all([...need.map(async l => { l.B = await decode(l.f); }), D.intro && !heard.has(w.name) ? decode(D.intro.f).then(b => { intro = b; }).catch(() => {}) : 0]);
      if (id !== seq || !want || want.name !== w.name) return;
      C.level = want.level; begin(C, want, intro); if (C.n.startsWith('boss.')) for (const s of ['tell', 'sign', 'fate', 'sting']) shot(s); else shot('sting');
      if (D.end) rest.push(C.end = { ...D.end, lv: 9 });
      for (const l of rest) {
        if (small) { while (C.live() && going.length) await nap(200); while (C.live() && l.lv < 9 && l.lv > C.level + 1) await nap(400); }   // (and a part is not unpacked before the one below it is wanted)
        if (cur !== C) return; const B = await decode(l.f); if (cur !== C) return; l.B = B; if (l !== C.end) join(C, l);
      }
    } catch { retry = performance.now() + 4000; } finally { if (busy === w.name) busy = null; }
  }
  function begin(C, w, intro) {
    const x = A.ctx, t = now(), D = C.D, at = cur ? nextBar(cur, t) : t + 0.08, first = !!intro; C.out = x.createGain(); C.out.connect(A.bus('music')); C.t0 = at + (first ? D.intro.at : 0); C.p0 = C.t0; heard.add(C.n);
    C.F = new Fader(C.out.gain, first || !C.calm ? 1 : 0); if (!first && C.calm) C.F.to(1, at, w.fade, t);
    if (cur) away(cur, at, Math.max(0.25, first ? Math.min(w.fade, D.intro.at * 0.6) : w.fade)); cur = C; if (first) C.intro = once(D.intro, intro, at, C.out);
    for (const l of C.L) if (l.B) join(C, l, true); room(0, first || C.calm ? w.fade / 3 : 0.3); if (name) spell(name);
  }

  function cue(n, o = {}) {
    n = String(n); const lv = clamp(Math.round(+(o.level ?? 1) || 0), 0, 3), fade = clamp(+(o.fade ?? 2) || 0, 0.05, 12);
    want = { name: n, level: lv, fade }; if (cur && cur.n === n) { seq++; busy = null; if (cur.level !== lv) level(lv); return; }
    retry = 0; if (A?.ctx) go();
  }
  function level(n) {
    n = clamp(Math.round(+n || 0), 0, 3); if (want) want.level = n; const C = cur; if (!C || (want && want.name !== C.n) || C.level === n) return;
    if (n > C.level) C.lost.clear(); C.level = n; C.round = 0; C.p0 = now(); gates(C);
  }
  function lose(l) { const C = cur; if (!C) return; const L = typeof l === 'number' ? C.L[l] : C.L.find(q => q.n === l) || (l === 'voice' || l === 'melody' ? C.L.find(q => q.lv === top(C)) : null); if (L) { C.lost.add(L.n); gates(C, nextBeat(C, now())); } }
  function stop(fade = 2) { want = null; seq++; busy = null; name = null; if (!cur) return; const t = now(); fade = clamp(+fade || 0, 0.05, 12); last = { C: cur, t }; away(cur, t + 0.01, fade); backAt = t + fade * 0.6 + (cur.calm ? 0 : 1.2); cur = null; }   // (after a fight, a breath: its last blow may still be coming)

  // ── the short sounds
  function shot(n) {   // here, or on its way
    let S = shots.get(n); if (S) { S.used = ++count; return S.B ? S : null; } if (!on()) return null;
    S = { n, used: ++count, B: null, D: null, p: null }; shots.set(n, S); S.p = index().then(async () => { S.D = I.shots[n]; if (!S.D) return; S.B = await decode(S.D.f); const T = [...shots.values()].filter(q => q.n.startsWith('beast-') && q.B).sort((a, b) => a.used - b.used); while (T.length > (small ? 2 : 6)) shots.delete(T.shift().n); }).catch(() => { setTimeout(() => shots.delete(n), 5000); }); return null;
  }
  function pick(S, k) { const L = S.D.at[k]; if (!L) return null; let i = Math.floor(Math.random() * L.length); if (L.length > 1 && S['l' + k] === i) i = (i + 1) % L.length; S['l' + k] = i; return L[i]; }   // (never the same one twice running)
  function play(S, q, t, dest, o = {}) {   // one sound out of a file: q = [from, how long, how loud]
    if (playing.size > (small ? 8 : 16)) return null; const s = A.ctx.createBufferSource(), g = A.ctx.createGain(), k = q[2] * S.B.k * (o.k ?? 1), r = o.rate || 1, skip = o.skip || 0; let n = g;
    s.buffer = S.B.b; s.playbackRate.value = r; if (o.lp) { const f = A.ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.lp; g.connect(f); n = f; }
    if (skip) { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(k, t + 0.04); } else g.gain.value = k; s.connect(g); n.connect(dest); s.start(t, S.B.off + q[0] + skip, q[1] - skip + 0.01); playing.add(s); s.onended = () => { playing.delete(s); try { g.disconnect(); n.disconnect(); } catch {} }; return s;
  }
  function there(o, fn, life) {   // from where it is, if that is known
    let did = false; const go_ = () => { did = true; fn(A.bus('sfx')); }; if ([o.x, o.y, o.z].every(Number.isFinite)) A.at3(o.x, o.y, o.z, go_, { vol: 1, ref: o.ref || 60, max: 1600, roll: 0.75, life, doppler: false }); if (!did) go_();
  }
  function sting(n, o = {}) {
    if (!on()) return; const k = clamp(+(o.k ?? 1) || 0, 0, 1.5), t = now() + 0.005;
    if (n === 'kill') {   // a fight ends with its own ending, on the beat (or just after it has been stopped)
      const C = cur && !cur.calm ? cur : last && t - last.t < 4 && !last.C.calm ? last.C : null; if (C && C.end && C.end.B) { const at = C === cur ? nextBeat(C, t) : t; if (C === cur) { away(C, at, 0.12); cur = null; want = null; seq++; busy = null; } last = null; once(C.end, C.end.B, at, A.bus('music'), k); room(0, 0.3); if (!cur) backAt = at + C.end.len - 3; return; }
    }
    const S = shot(FATE.has(n) ? 'fate' : 'sting'), q = S && pick(S, n); if (!q) return; let at = t; if (n === 'phase' && cur) { const b = nextBeat(cur, t); if (b - t < 0.4) at = b; }   // (a change of the fight lands on the beat)
    if (n === 'lose' && k >= 1 && cur) { cur.F.to(0.35, t, 0.3, now()); cur.lift = t + 3.5; }
    play(S, q, at, A.bus(LOUD.has(n) ? 'sfx' : 'music'), { k });
  }
  function tell(kind, o = {}) {
    if (!on()) return; const S = shot('tell'); if (!S) return; const q = S.D.at[kind], h = S.D.at[kind + '.head']; if (!q) return; const secs = clamp(+(o.secs ?? 1.2) || 1.2, 0.25, 8);
    there(o, d => { const t = now() + 0.005, end = now() + Math.max(0.2, secs - late()), L = q[0][1]; if (h) play(S, h[0], t, d); play(S, q[0], Math.max(t, end - L), d, { skip: Math.max(0, L - (end - t)) }); }, (secs + 1) * 1000);
  }
  function beast(v, o = {}, again) {
    if (!on()) return; const S = shot('beast-' + v), t = now(); if (!S) { const s = shots.get('beast-' + v); if (!again && s?.p) { const T0 = performance.now(); s.p.then(() => { if (s.B && performance.now() - T0 < 700) { try { beast(v, o, true); } catch {} } }); } return; }
    if (S.t && t - S.t < 0.3) return; S.t = t; const q = pick(S, o.mood || 'anger') || pick(S, 'anger'); if (!q) return; const z = clamp(+o.size || 4.5, 0.5, 14), rate = clamp((4.5 / z) ** 0.3, 0.66, 1.4) * (0.96 + Math.random() * 0.08);   // (the bigger it is, the slower and lower)
    there({ ...o, ref: 40 + z * 8 }, d => { play(S, q, t + 0.005, d, { rate, k: clamp(0.7 + z * 0.06, 0.7, 1.25) }); if (z > 5.5 && o.mood !== 'idle' && !small) play(S, q, t + 0.03, d, { rate: rate * 0.5, k: 0.6, lp: 420 }); }, (q[1] / rate * 2 + 1) * 1000);
  }
  function spell(id) {   // its name, beaten out from the next bar (from the first one, if the music is only now beginning)
    const C = cur, S = shot('sign'), P = NAME[id]; name = null; if (!P || !C) return; if (!S) { const s = shots.get('sign'); s?.p?.then(() => { if (cur === C && s.B) try { spell(id); } catch {} }); return; }
    let u = C.D.u; while (u < 0.2) u *= 2; while (u > 0.42) u /= 2; let t = nextBar(C, now()); for (const c of P) { if (c === '.') { t += u * 2; continue; } const q = pick(S, c === '2' ? 'long' : 'short'); q && play(S, q, t, A.bus('music'), { k: 1 }); t += u * +c; }
  }
  function sign(id) { if (!on()) return; const v = THROAT[id]; if (v) shot('beast-' + v); shot('sign'); if (cur && (!want || want.name === cur.n)) spell(id); else name = id; }
  function beat() {   // bpm is such that half a beat is the smallest step of the metre: next + any number of those is a place where something can land
    const C = cur; if (!C || !A.ctx) return null; const D = C.D, x = (now() - late() - C.t0) / D.bar, bar = Math.floor(x), u = (x - bar) * D.per; let i = D.grid.length - 1; while (i > 0 && D.grid[i] > u) i--; const a = D.grid[i], b = D.grid[i + 1] ?? D.per; return { bpm: 30 / D.u, bar, beat: i, phase: clamp((u - a) / (b - a)), next: (b - u) * D.u };
  }

  function tick() {
    if (!A || !A.ctx) return; const t = now(); if (want && (!cur || cur.n !== want.name) && !busy) go();
    for (let i = going.length; i--;) if (t > going[i].dead) { bury(going[i]); going.splice(i, 1); }
    const C = cur; if (C) { const n = Math.max(0, Math.floor((t - C.p0) / Math.max(...C.L.map(l => l.len)))); if (n !== C.round) { C.round = n; gates(C); } if (C.lift && t > C.lift) { C.lift = 0; C.F.to(1, t, 2, t); } }
    if (held && !cur && backAt && t > backAt) room(1, 1.6);
  }
  const quiet = f => (...a) => { try { return f(...a); } catch { return null; } };   // (music is never worth stopping the game for)
  setInterval(quiet(tick), 200);
  return { cue: quiet(cue), level: quiet(level), lose: quiet(lose), stop: quiet(stop), sting: quiet(sting), tell: quiet(tell), beast: quiet(beast), sign: quiet(sign), beat: quiet(beat),
    _: { force(b) { force = b; }, tick, small, get cur() { return cur; }, get I() { return I; }, get busy() { return busy; }, shot, info: () => ({ cue: cur?.n || null, level: cur?.level, t0: cur?.t0, now: A.ctx ? now() : 0, round: cur?.round, layers: cur?.L.map(l => ({ n: l.n, on: !!l.src, v: l.F ? +l.F.at(now()).toFixed(3) : null, to: l.F?.b, at: l.F?.s, sr: l.B?.b.sampleRate, ch: l.B?.b.numberOfChannels, off: l.B && +(l.B.off * 1000).toFixed(3) })), end: !!cur?.end?.B, going: going.length, decoded: [cur, ...going].filter(Boolean).reduce((n, c) => n + c.L.filter(l => l.B).length, 0), shots: [...shots.values()].filter(s => s.B).map(s => s.n), playing: playing.size, held, backAt }) } };   // (tests only)
}
