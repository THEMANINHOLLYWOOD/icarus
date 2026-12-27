// The ground of the new world: Greece and her islands, cut offline from real elevation into height tiles (tools/terrain makes
// them; DATA_SOURCES.md says from what). The game opens this only when its address says ?world=greece, and from then on asks
// one question of it, over and over: how high is the ground here?
//
// What is on disk, under world/greece/<build>/ (latest.json names the build):
//   manifest.json   origin, size, sea level, which tiles exist, the named places
//   L<n>/<i>_<j>.png   257 × 257 heights, 16-bit grey; level n has a height every 12.5 × 2ⁿ m, so a tile is 3.2 × 2ⁿ km across,
//                      and neighbours share their edge. A value q is the height hMin + q × step. A tile that is not there is deep sea.
// Game metres throughout; +x east, +z south. A tile is read with the page's own inflate, never through a canvas (Safari, asked
// privately, puts noise in what a canvas hands back, and a wrong high byte here is a spike twelve metres tall).

const PEND = 1;   // in a level's table: this tile exists and has not arrived (nothing there at all: open sea)

// one PNG, 16-bit grey, to its numbers
export async function decodePNG(buf) {
  const b = new Uint8Array(buf), dv = new DataView(b.buffer, b.byteOffset, b.byteLength), SIG = [137, 80, 78, 71, 13, 10, 26, 10];
  if (SIG.some((v, i) => b[i] !== v)) throw new Error('not a PNG');
  let o = 8, w = 0, h = 0; const idat = [];
  while (o + 12 <= b.length) {
    const n = dv.getUint32(o), type = String.fromCharCode(b[o + 4], b[o + 5], b[o + 6], b[o + 7]);
    if (type === 'IHDR') { w = dv.getUint32(o + 8); h = dv.getUint32(o + 12); if (b[o + 16] !== 16 || b[o + 17] !== 0 || b[o + 20] !== 0) throw new Error('not a plain 16-bit grey PNG'); }
    else if (type === 'IDAT') idat.push(b.subarray(o + 8, o + 8 + n));
    else if (type === 'IEND') break;
    o += 12 + n;
  }
  if (!w || !idat.length) throw new Error('empty PNG');
  const raw = new Uint8Array(await new Response(new Blob(idat).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  const stride = w * 2, q = new Uint16Array(w * h);
  if (raw.length < (stride + 1) * h) throw new Error('short PNG');
  let prev = new Uint8Array(stride);
  for (let y = 0, p = 0; y < h; y++) {
    const f = raw[p++], cur = raw.subarray(p, p + stride); p += stride;
    if (f === 1) for (let i = 2; i < stride; i++) cur[i] = (cur[i] + cur[i - 2]) & 255;
    else if (f === 2) for (let i = 0; i < stride; i++) cur[i] = (cur[i] + prev[i]) & 255;
    else if (f === 3) for (let i = 0; i < stride; i++) cur[i] = (cur[i] + (((i >= 2 ? cur[i - 2] : 0) + prev[i]) >> 1)) & 255;
    else if (f === 4) for (let i = 0; i < stride; i++) {
      const a = i >= 2 ? cur[i - 2] : 0, bb = prev[i], c = i >= 2 ? prev[i - 2] : 0, pa = Math.abs(bb - c), pb = Math.abs(a - c), pc = Math.abs(a + bb - 2 * c);
      cur[i] = (cur[i] + (pa <= pb && pa <= pc ? a : pb <= pc ? bb : c)) & 255;
    }
    else if (f !== 0) throw new Error('bad PNG filter');
    for (let x = 0, k = y * w; x < w; x++) q[k + x] = cur[2 * x] << 8 | cur[2 * x + 1];
    prev = cur;
  }
  return { w, h, q };
}

// What must not reach the live world's records from here: where he has been, what he named, his tallies. The live database
// knows two realms and files anything else as the old country; until it knows this one, those calls are answered here
// with nothing, and everything that is talk (the gods, voices, shapes) goes through as ever.
const KEPT_HOME = /^\/api\/world(?:[/?]|$)|^\/api\/hub\?(?:.*&)?fn=(?:stats|areas|ring)(?:&|$)/;
function keepRecordsHome() {
  const G = globalThis, held = [], real = G.fetch?.bind(G), pathOf = u => { try { const U = new URL(typeof u === 'string' ? u : u?.url ?? String(u), G.location?.href || 'http://x/'); return U.origin === (G.location?.origin ?? U.origin) ? U.pathname + U.search : ''; } catch { return ''; } };
  if (real) G.fetch = (u, init) => { const p = pathOf(u); if (p && KEPT_HOME.test(p)) { held.push(p); return Promise.resolve(new Response('null', { status: 200, headers: { 'Content-Type': 'application/json' } })); } return real(u, init); };
  const N = G.navigator, beacon = N?.sendBeacon?.bind(N);
  if (beacon) try { N.sendBeacon = (u, d) => { const p = pathOf(u); if (p && KEPT_HOME.test(p)) { held.push(p); return true; } return beacon(u, d); }; } catch {}
  return { held, real: real || null };
}

export async function open({ base = new URL('./greece/', import.meta.url).href, guard = true, fetcher = null, cap = 0, build: named = '' } = {}) {
  const kept = guard ? keepRecordsHome() : { held: [], real: null };
  const get = fetcher || kept.real || globalThis.fetch.bind(globalThis);
  const json = async (u, o) => { const r = await get(u, o); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
  const build = /^[a-z0-9][a-z0-9\-]{0,40}$/.test(named || '') ? named : (await json(base + 'latest.json', { cache: 'no-store' })).build, root = `${base}${build}/`, M = await json(root + 'manifest.json');   // (named: a build other than the latest, to try it)
  const [ox, oz] = M.origin, [W, D] = M.size, deep = M.deep, hMin = M.hMin, step = M.step, NS = M.tileSamples, NL = M.levels, top = NL - 1;
  const lev = [];
  for (let L = 0; L < NL; L++) {
    const sp = M.spacing0 * 2 ** L, span = sp * (NS - 1), nx = Math.ceil(W / span), nz = Math.ceil(D / span), t = new Array(nx * nz);
    for (const k of M.tiles[L] || []) { const [i, j] = k.split('_').map(Number); if (i >= 0 && j >= 0 && i < nx && j < nz) t[j * nx + i] = PEND; }
    lev.push({ sp, isp: 1 / sp, span, inv: 1 / span, nx, nz, t, n: (M.tiles[L] || []).length, got: 0 });
  }
  const S = { asked: 0, landed: 0, failed: 0, dropped: 0, bytes: 0, ms: 0 }, busy = new Map(), fineAt = new Map(), MAXF = cap || 72;
  let flying = 0, onTile = null, clock = 0;

  // the height at a point from one tile's numbers
  const at = (G, q, i, j, lx, lz) => {
    let u = (lx - i * G.span) * G.isp, v = (lz - j * G.span) * G.isp, c = u | 0, r = v | 0;
    if (c > NS - 2) c = NS - 2; if (r > NS - 2) r = NS - 2;
    u -= c; v -= r; const k = r * NS + c, a = q[k], b = q[k + 1], d = q[k + NS], e = q[k + NS + 1];
    return hMin + (a + (b - a) * u + (d - a + (a - b - d + e) * u) * v) * step;
  };
  // the ground, from the finest tile that has arrived at or above level L0 (the coarsest is always in hand)
  function hFrom(L0, x, z) {
    const lx = x - ox, lz = z - oz;
    if (!(lx >= 0 && lz >= 0 && lx < W && lz < D)) return deep;
    for (let L = L0; L < NL; L++) {
      const G = lev[L], i = (lx * G.inv) | 0, j = (lz * G.inv) | 0, q = G.t[j * G.nx + i];
      if (q === undefined) return deep;
      if (q !== PEND) return at(G, q, i, j, lx, lz);
    }
    return deep;
  }
  const h = (x, z) => hFrom(0, x, z);
  // for the far sheets: a level about as coarse as the sheet's own grid (the coarse levels keep peaks and islands at their height)
  const hL = (x, z, grid) => hFrom(grid < 100 ? Math.min(2, top) : grid < 400 ? Math.min(3, top) : top, x, z);

  function fetchTile(L, i, j) {
    const G = lev[L], ix = j * G.nx + i, key = L * 1e8 + ix;
    if (G.t[ix] !== PEND) return Promise.resolve(G.t[ix] !== undefined);
    if (busy.has(key)) return busy.get(key);
    S.asked++; flying++; const t0 = performance.now();
    const url = `${root}L${L}/${i}_${j}.png`, one = ms => get(url, globalThis.AbortSignal?.timeout ? { signal: AbortSignal.timeout(ms) } : undefined).then(r => { if (!r.ok) throw new Error(String(r.status)); return r.arrayBuffer(); });
    const p = one(12000).catch(() => one(20000)).then(async buf => {   // (one that never answers is let go and asked for once more)
      const { w, h: hh, q } = await decodePNG(buf); if (w !== NS || hh !== NS) throw new Error('tile size');
      G.t[ix] = q; G.got++; S.landed++; S.bytes += buf.byteLength; S.ms += performance.now() - t0; if (L === 0) fineAt.set(ix, ++clock);
      if (onTile) try { onTile(L, ox + i * G.span, oz + j * G.span, ox + (i + 1) * G.span, oz + (j + 1) * G.span); } catch (e) { console.error(e); }
      return true;
    }).catch(e => { S.failed++; console.warn('greece tile', L, i, j, String(e)); return false; }).finally(() => { flying--; busy.delete(key); });
    busy.set(key, p); return p;
  }
  // every tile of a level that touches a square, nearest first; `go`: fetch them (else just say whether all are in hand)
  function square(L, x, z, r, go) {
    const G = lev[L], lx = x - ox, lz = z - oz, i0 = Math.max(0, Math.floor((lx - r) * G.inv)), i1 = Math.min(G.nx - 1, Math.floor((lx + r) * G.inv)), j0 = Math.max(0, Math.floor((lz - r) * G.inv)), j1 = Math.min(G.nz - 1, Math.floor((lz + r) * G.inv));
    const out = []; let all = true;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) if (G.t[j * G.nx + i] === PEND) { all = false; if (go) out.push([((i + 0.5) * G.span - lx) ** 2 + ((j + 0.5) * G.span - lz) ** 2, i, j]); }
    if (go) { out.sort((a, b) => a[0] - b[0]); return out.map(o => fetchTile(L, o[1], o[2])); }
    return all;
  }
  // called as he moves: the fine ground round him and ahead of him, the middling ground further out; and what is far behind let go
  function want(x, z, vx = 0, vz = 0, near = 4200) {
    if (flying >= 6) return;
    const lead = 5, ax = x + vx * lead, az = z + vz * lead;
    square(0, x, z, near, true); if (vx * vx + vz * vz > 900) square(0, ax, az, near * 0.7, true);
    if (top >= 2) square(2, x, z, 7000, true); if (top >= 3) square(3, x, z, 14000, true);
    if (fineAt.size > MAXF) {   // the fine tiles furthest from him go back to being asked for
      const G = lev[0], lx = x - ox, lz = z - oz, keep = (near + 2 * G.span) ** 2;
      const far = [...fineAt.keys()].map(ix => [(((ix % G.nx) + 0.5) * G.span - lx) ** 2 + ((Math.floor(ix / G.nx) + 0.5) * G.span - lz) ** 2, ix]).filter(a => a[0] > keep).sort((a, b) => b[0] - a[0]);
      for (let k = 0; k < far.length && fineAt.size > MAXF; k++) { G.t[far[k][1]] = PEND; G.got--; fineAt.delete(far[k][1]); S.dropped++; }
    }
  }
  // is the fine ground under this square all in hand? (what was built before it was has to be built again)
  const fine = (x0, z0, x1, z1) => { const G = lev[0], i0 = Math.max(0, Math.floor((x0 - ox) * G.inv)), i1 = Math.min(G.nx - 1, Math.floor((x1 - ox) * G.inv)), j0 = Math.max(0, Math.floor((z0 - oz) * G.inv)), j1 = Math.min(G.nz - 1, Math.floor((z1 - oz) * G.inv));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) if (G.t[j * G.nx + i] === PEND) return false; return true; };
  // before he is set down somewhere: the ground there, fine
  // (never for longer than `most`: the coarse ground is always in hand, and the fine comes in under him when it comes. Waited for without end, a slow line left him in the dark)
  const ready = (x, z, r = 2400, most = 7000) => Promise.race([Promise.all([...square(0, x, z, r, true), ...(top >= 2 ? square(2, x, z, 7000, true) : [])]).then(() => true), new Promise(ok => setTimeout(() => ok(false), most))]);

  // the coarsest level entire, before anything is asked of it
  await Promise.all((M.tiles[top] || []).map(k => { const [i, j] = k.split('_').map(Number); return fetchTile(top, i, j); }));
  if (lev[top].got < lev[top].n) throw new Error('greece: the coarse ground did not arrive');

  const sites = M.sites || {}, site = id => sites[id] || null, start = sites[M.start || 'knossos'] || { x: ox + W / 2, z: oz + D / 2 };
  await ready(start.x, start.z);
  return {
    build, manifest: M, split: M.split, water: M.water, deep, origin: [ox, oz], size: [W, D], sites, site, start, mount: M.mount || null, titans: M.titans || [], scars: M.scars || [],
    h, hL, want, fine, ready, held: kept.held,
    set onTile(f) { onTile = f; }, get onTile() { return onTile; },
    stats: () => ({ build, ...S, flying, fine: fineAt.size, levels: lev.map(G => `${G.got}/${G.n}`), mem: Math.round(lev.reduce((a, G) => a + G.got, 0) * NS * NS * 2 / 1024) + ' KB', held: kept.held.length }),
  };
}
