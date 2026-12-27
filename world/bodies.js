// The bodies of the book's monsters: sculpted here in code, each one skin over its own bones, drawn in one call.
// makeBody(THREE, id, q) gives { mesh, bone, rest, rig, chains, heads, weak, U, H }. Forward is -z, up is y, sizes are the
// sculptor's own (a man-shaped giant is ten high): whoever calls it sets the scale. q: how finely (1 a desk, 0.6 a phone).
// Everything is made to be read in letters: an open outline, thick limbs, light on dark, eyes and mouths that burn.

const TAU = Math.PI * 2, clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, ss = t => t * t * (3 - 2 * t);
const dice = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const h3 = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
function noise(x, y, z) {
  const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), u = ss(x - X), v = ss(y - Y), w = ss(z - Z);
  const L = (a, b, t) => a + (b - a) * t, g = (i, j, k) => h3(X + i, Y + j, Z + k);
  return L(L(L(g(0, 0, 0), g(1, 0, 0), u), L(g(0, 1, 0), g(1, 1, 0), u), v), L(L(g(0, 0, 1), g(1, 0, 1), u), L(g(0, 1, 1), g(1, 1, 1), u), v), w);
}
const crack = (x, y, z, k) => { const n = Math.abs(noise(x * k, y * k, z * k) - 0.5); return n < 0.045 ? 1 - n / 0.045 : 0; };   // (thin bright lines, like cooling lava)

function sculptor(THREE, q) {
  const bones = [], at = {}, P = [], N = [], C = [], G = [], SI = [], SW = [], I = [], r = dice(11);
  const S = { r, q, bones, at,
    c: h => { const k = new THREE.Color(h); return [k.r, k.g, k.b]; },
    mix: (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)],
    bone(name, parent, x, y, z) { at[name] = bones.length; bones.push({ name, parent, x, y, z }); return name; },
    // a limb, a trunk, a tail: rings strung along a line of knots [x, y, z, rx, ry, bone, colour, glow]
    loft(K, o = {}) {
      const sides = Math.max(5, Math.round((o.sides || 10) * q)), seg = Math.max(1, Math.round((o.seg || 3) * (q < 1 ? 0.7 : 1))), n = K.length, base = P.length / 3, start = I.length, rings = [], up = o.up || [0, 1, 0];
      const cr = (i, t, k) => { const a = K[Math.max(0, i - 1)][k], b = K[i][k], c = K[Math.min(n - 1, i + 1)][k], d = K[Math.min(n - 1, i + 2)][k]; return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t); };
      for (let i = 0; i < n - 1; i++) for (let s = 0; s < seg + (i === n - 2 ? 1 : 0); s++) { const t = s / seg, A = K[i], B = K[i + 1]; rings.push({ x: cr(i, t, 0), y: cr(i, t, 1), z: cr(i, t, 2), rx: Math.max(0.004, cr(i, t, 3)), ry: Math.max(0.004, cr(i, t, 4)), a: A[5], b: B[5], w: ss(t), c: S.mix(A[6], B[6], t), g: lerp(A[7] || 0, B[7] || 0, t), u: (i + t) / (n - 1) }); }
      const cap = (R, dir, d) => [0.86, 0.55, 0.05].map(k => ({ ...R, x: R.x + dir[0] * d * (1 - k) * 0.9, y: R.y + dir[1] * d * (1 - k) * 0.9, z: R.z + dir[2] * d * (1 - k) * 0.9, rx: R.rx * k, ry: R.ry * k }));
      const dirOf = (A, B) => { const d = [B.x - A.x, B.y - A.y, B.z - A.z], l = Math.hypot(...d) || 1; return d.map(v => v / l); };
      if (o.cap0 !== 0) { const d = dirOf(rings[1], rings[0]); rings.unshift(...cap(rings[0], d, Math.min(rings[0].rx, rings[0].ry) * (o.cap0 || 1)).reverse()); }
      if (o.cap1 !== 0) { const L = rings[rings.length - 1], d = dirOf(rings[rings.length - 2], L); rings.push(...cap(L, d, Math.min(L.rx, L.ry) * (o.cap1 || 1))); }
      let px = null;
      rings.forEach((R, i) => {
        const T = dirOf(rings[Math.max(0, i - 1)], rings[Math.min(rings.length - 1, i + 1)]); let ux = up[0], uy = up[1], uz = up[2]; if (Math.abs(ux * T[0] + uy * T[1] + uz * T[2]) > 0.97) { [ux, uy, uz] = px || [0, 0, -1]; }
        let sx = uy * T[2] - uz * T[1], sy = uz * T[0] - ux * T[2], sz = ux * T[1] - uy * T[0], l = Math.hypot(sx, sy, sz) || 1; sx /= l; sy /= l; sz /= l;
        const vx = T[1] * sz - T[2] * sy, vy = T[2] * sx - T[0] * sz, vz = T[0] * sy - T[1] * sx; px = [vx, vy, vz];
        for (let j = 0; j < sides; j++) { const a = j / sides * TAU, ca = Math.cos(a), sa = Math.sin(a), m = o.f ? o.f(R.u, a) : 1, x = R.x + (sx * ca * R.rx + vx * sa * R.ry) * m, y = R.y + (sy * ca * R.rx + vy * sa * R.ry) * m, z = R.z + (sz * ca * R.rx + vz * sa * R.ry) * m;
          put(x, y, z, R.c, R.g, at[R.a], at[R.b], R.w, sa, o, R.u, a); }
      });
      for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < sides; j++) { const a = base + i * sides + j, b = base + i * sides + (j + 1) % sides, c = a + sides, d = b + sides; I.push(a, b, c, b, d, c); }
      norm(base, start); return S;
    },
    // a lump: muscle, skull, eye
    ball(b, p, rad, c, o = {}) {
      const rows = Math.max(4, Math.round((o.rows || 7) * q)), cols = Math.max(6, Math.round((o.cols || 10) * q)), base = P.length / 3, start = I.length, R = o.rot || [0, 0, 0], ry = Array.isArray(rad) ? rad : [rad, rad, rad];
      const cx = Math.cos(R[0]), sx = Math.sin(R[0]), cy = Math.cos(R[1]), sy = Math.sin(R[1]), cz = Math.cos(R[2]), sz = Math.sin(R[2]);
      for (let i = 0; i <= rows; i++) for (let j = 0; j < cols; j++) { const f = i / rows * Math.PI, a = j / cols * TAU, m = o.f ? o.f(i / rows, a) : 1; let x = Math.sin(f) * Math.cos(a) * ry[0] * m, y = Math.cos(f) * ry[1] * m, z = Math.sin(f) * Math.sin(a) * ry[2] * m, t;
        t = x * cz - y * sz; y = x * sz + y * cz; x = t; t = x * cy + z * sy; z = -x * sy + z * cy; x = t; t = y * cx - z * sx; z = y * sx + z * cx; y = t;
        put(p[0] + x, p[1] + y, p[2] + z, c, o.g || 0, at[b], at[b], 0, Math.cos(f), o, i / rows, a, o.w); }
      for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) { const a = base + i * cols + j, b2 = base + i * cols + (j + 1) % cols, c2 = a + cols, d = b2 + cols; I.push(a, b2, c2, b2, d, c2); }
      norm(base, start); return S;
    },
    // a horn, a claw, a tooth, a tuft of mane: from its root to its point, bent on the way
    spike(b, a, t, rad, c, o = {}) {
      const sides = o.sides || 5, n = o.n || 3, base = P.length / 3, start = I.length, B = o.bend || [0, 0, 0], tc = o.tip || c; let T = [t[0] - a[0], t[1] - a[1], t[2] - a[2]]; const L = Math.hypot(...T) || 1; T = T.map(v => v / L);
      const up = Math.abs(T[1]) > 0.9 ? [0, 0, 1] : [0, 1, 0]; let s = [up[1] * T[2] - up[2] * T[1], up[2] * T[0] - up[0] * T[2], up[0] * T[1] - up[1] * T[0]]; const l = Math.hypot(...s) || 1; s = s.map(v => v / l); const v = [T[1] * s[2] - T[2] * s[1], T[2] * s[0] - T[0] * s[2], T[0] * s[1] - T[1] * s[0]];
      for (let i = 0; i <= n; i++) { const u = i / n, k = Math.sin(u * Math.PI), rr = rad * (i === n ? 0.02 : Math.pow(1 - u, o.pow || 0.8)) * (o.ridge ? 1 + 0.12 * (i % 2) : 1), cc = S.mix(c, tc, u);
        for (let j = 0; j < sides; j++) { const an = j / sides * TAU, ca = Math.cos(an) * rr * (o.flat || 1), sa = Math.sin(an) * rr; put(a[0] + T[0] * L * u + B[0] * k + s[0] * ca + v[0] * sa, a[1] + T[1] * L * u + B[1] * k + s[1] * ca + v[1] * sa, a[2] + T[2] * L * u + B[2] * k + s[2] * ca + v[2] * sa, cc, (o.g || 0) * (o.gt ? u : 1), at[b], at[o.b2 || b], u * (o.b2 ? 1 : 0), Math.sin(an), o, u, an, o.w); } }
      for (let i = 0; i < n; i++) for (let j = 0; j < sides; j++) { const a0 = base + i * sides + j, b0 = base + i * sides + (j + 1) % sides, c0 = a0 + sides, d0 = b0 + sides; I.push(a0, b0, c0, b0, d0, c0); }
      norm(base, start); return S;
    },
    // a thin sheet: a wing's skin, a fin, a cape. rows of points, each [x, y, z, bone]
    sheet(rows, c, o = {}) {
      const base = P.length / 3, start = I.length, w = rows[0].length;
      rows.forEach((R, i) => R.forEach((p, j) => put(p[0], p[1], p[2], o.col ? o.col(i / (rows.length - 1), j / (w - 1)) : c, o.g || 0, at[p[3]], at[p[4] || p[3]], p[5] || 0, 0.4, o, i / (rows.length - 1), j / (w - 1))));
      for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < w - 1; j++) { const a = base + i * w + j; I.push(a, a + 1, a + w, a + 1, a + w + 1, a + w); }
      norm(base, start); return S;
    },
    build(mat) {
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('glow', new THREE.Float32BufferAttribute(G, 2));
      g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(SI, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(SW, 4)); g.setIndex(I);
      const m = new THREE.SkinnedMesh(g, mat), B = bones.map(b => { const k = new THREE.Bone(); k.name = b.name; return k; }), root = new THREE.Group(), rest = {}, inv = [];
      bones.forEach((b, i) => { const p = b.parent != null ? bones[at[b.parent]] : null; B[i].position.set(b.x - (p ? p.x : 0), b.y - (p ? p.y : 0), b.z - (p ? p.z : 0)); (p ? B[at[b.parent]] : root).add(B[i]); rest[b.name] = { x: B[i].position.x, y: B[i].position.y, z: B[i].position.z, X: b.x, Y: b.y, Z: b.z }; inv.push(new THREE.Matrix4().makeTranslation(-b.x, -b.y, -b.z)); });
      m.frustumCulled = false; m.bindMode = 'detached'; m.bind(new THREE.Skeleton(B, inv), new THREE.Matrix4());   // (the bones hang on a frame of their own, never in the scene, at nought: a hundred kilometres out their numbers would be too coarse, and the skin would shiver)
      const bone = {}; for (const b of bones) bone[b.name] = B[at[b.name]];
      return { frame: root, mesh: m, bone, rest, tris: I.length / 3 };
    } };
  function put(x, y, z, c, g, a, b, w, light, o, u, an, weak) {
    let k = (0.8 + 0.24 * light) * (0.86 + 0.28 * noise(x * 3.1 + 9, y * 3.1, z * 3.1)), cc = c, gg = g, wk = weak || 0;
    if (o.paint) { const R = o.paint(u, an, x, y, z, c); if (R) { cc = R.c || cc; gg = R.g ?? gg; wk = R.w ?? wk; if (R.k) k *= R.k; } }
    if (gg > 0) k = 1; P.push(x, y, z); N.push(0, 0, 0); C.push(cc[0] * k, cc[1] * k, cc[2] * k); G.push(gg, wk); SI.push(a, b, 0, 0); SW.push(1 - w, w, 0, 0);
  }
  function norm(base, start) {
    for (let i = start; i < I.length; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ax = P[b] - P[a], ay = P[b + 1] - P[a + 1], az = P[b + 2] - P[a + 2], bx = P[c] - P[a], by = P[c + 1] - P[a + 1], bz = P[c + 2] - P[a + 2], nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx; for (const k of [a, b, c]) { N[k] += nx; N[k + 1] += ny; N[k + 2] += nz; } }
    for (let i = base * 3; i < N.length; i += 3) { const l = Math.hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; }
  }
  return S;
}
const both = f => { f(-1, 'L'); f(1, 'R'); };

// ───────── skin: lit like everything else in the world, with four things of its own: what burns in it (eyes, mouths, cracks),
//           the places that hurt it (dim when shut, blazing when open), an edge of light so its outline stands off the dark, a
//           white blink when it is struck; and it comes apart into sparks when it dies
function skin(THREE, rim = [0.5, 0.42, 0.34]) {
  const U = { uHot: { value: 1 }, uW: { value: new THREE.Vector4(0.25, 0.25, 0.25, 0.25) }, uFlash: { value: 0 }, uGone: { value: 0 }, uRim: { value: new THREE.Color(...rim) }, uT: { value: 0 }, uTint: { value: new THREE.Color(1, 1, 1) } };
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  m.customProgramCacheKey = () => 'beast1';
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 glow; varying vec2 vGl; varying vec3 vBp, vVp, vVn;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvGl = glow; vBp = position; vVp = -mvPosition.xyz; vVn = normalize(transformedNormal);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vGl; varying vec3 vBp, vVp, vVn; uniform float uHot, uFlash, uGone, uT; uniform vec4 uW; uniform vec3 uRim, uTint;\nfloat bh(vec3 p) { return fract(sin(dot(floor(p), vec3(12.99, 78.23, 37.72))) * 43758.5); }')
      .replace('#include <color_fragment>', '#include <color_fragment>\n{ float g = bh(vBp * 9.0) * 0.6 + bh(vBp * 3.0) * 0.4; if (g < uGone) discard; diffuseColor.rgb *= uTint; }')
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { float w = vGl.y < 0.5 ? 0.0 : vGl.y < 1.5 ? uW.x : vGl.y < 2.5 ? uW.y : vGl.y < 3.5 ? uW.z : uW.w;
          totalEmissiveRadiance += vColor.rgb * vGl.x * uHot * (0.85 + 0.15 * sin(uT * 7.0 + vBp.y * 3.0));
          totalEmissiveRadiance += vec3(1.0, 0.62, 0.2) * w * (0.8 + 0.2 * sin(uT * 11.0 + vBp.y * 4.0));
          float r = 1.0 - abs(dot(normalize(vVp), normalize(vVn))); totalEmissiveRadiance += uRim * r * r * r;
          totalEmissiveRadiance += vec3(uFlash);
          if (uGone > 0.0) { float g = bh(vBp * 9.0) * 0.6 + bh(vBp * 3.0) * 0.4; totalEmissiveRadiance += vec3(3.0, 1.2, 0.3) * smoothstep(uGone + 0.12, uGone, g); } }`);
  };
  return { m, U };
}

// ───────────────────────── heads ─────────────────────────
function teeth(S, b, z0, z1, x0, x1, y, len, n, dir, c, r = 0.05, X = 0) { for (let i = 0; i < n; i++) { const t = n > 1 ? i / (n - 1) : 0; for (const s of [-1, 1]) { const x = lerp(x0, x1, t) * s, z = lerp(z0, z1, t), l = len * (0.75 + S.r() * 0.5) * (i === n - 1 ? 1.7 : 1); S.spike(b, [X + x, y, z], [X + x * 0.97, y + dir * l, z + 0.03], r * (i === n - 1 ? 1.5 : 1), c, { sides: 4, n: 1 }); } } }
const EYE = '#ffb040', BONE = '#efe4c8';
function beastHead(S, b, j, p, k, o) {   // lion, dog, chimera: skull, brow, muzzle, jaw, teeth, burning eyes
  const [X, Y, Z] = p, q3 = (x, y, z) => [X + x * k, Y + y * k, Z + z * k], c = S.c(o.c), c2 = S.c(o.c2 || o.c), dk = S.c('#120c0a'), bone = S.c(BONE), eye = S.c(o.eye || EYE), long = o.long || 1;
  S.ball(b, q3(0, 0.12, -0.22), [0.56 * k, 0.5 * k, 0.62 * k], c);
  S.loft([[...q3(0, 0.1, -0.5), 0.42 * k, 0.36 * k, b, c], [...q3(0, 0.04, -0.5 - 0.42 * long), 0.33 * k, 0.27 * k, b, c2], [...q3(0, 0.0, -0.5 - 0.8 * long), 0.27 * k, 0.22 * k, b, c2]], { sides: 9, seg: 2 });
  S.ball(b, q3(0, 0.12, -0.52 - 0.86 * long), [0.15 * k, 0.1 * k, 0.1 * k], dk);
  both(s => { S.ball(b, q3(0.3 * s, 0.34, -0.55), [0.2 * k, 0.1 * k, 0.2 * k], c, { rot: [0.2, 0, -0.35 * s] }); S.ball(b, q3(0.36 * s, -0.05, -0.32), [0.22 * k, 0.26 * k, 0.3 * k], c);
    S.ball(b, q3(0.27 * s, 0.22, -0.72), [0.11 * k, 0.075 * k, 0.09 * k], eye, { g: 3.2, rows: 5, cols: 7 });
    if (o.ears === 'dog') S.spike(b, q3(0.32 * s, 0.45, -0.1), q3(0.55 * s, 1.05, 0.05), 0.2 * k, c, { flat: 0.6 }); else S.ball(b, q3(0.45 * s, 0.52, -0.02), [0.17 * k, 0.19 * k, 0.09 * k], c2); });
  teeth(S, b, -0.62 * k + Z, -(0.5 + 0.74 * long) * k + Z, 0.27 * k, 0.17 * k, Y - 0.14 * k, 0.17 * k, 5, -1, bone, 0.045 * k, X);
  S.ball(j, q3(0, -0.16, -0.72 * long), [0.2 * k, 0.05 * k, 0.4 * k], S.c('#ff5a20'), { g: 1.6 });
  S.loft([[...q3(0, -0.2, -0.2), 0.36 * k, 0.2 * k, b, c], [...q3(0, -0.28, -0.5), 0.3 * k, 0.14 * k, j, c], [...q3(0, -0.3, -0.5 - 0.7 * long), 0.2 * k, 0.1 * k, j, c2]], { sides: 8, seg: 2 });
  teeth(S, j, -0.55 * k + Z, -(0.5 + 0.66 * long) * k + Z, 0.22 * k, 0.14 * k, Y - 0.22 * k, 0.14 * k, 4, 1, bone, 0.04 * k, X);
  if (o.rows3) for (let r = 1; r < 3; r++) teeth(S, b, -0.6 * k + Z, -1.5 * k + Z, (0.27 - r * 0.07) * k, (0.17 - r * 0.04) * k, Y - 0.1 * k, 0.16 * k, 5, -1, bone, 0.04 * k, X);
}
function mane(S, b, p, r0, len, rows, per, cA, cB, back = 0.8, o = {}) { const a = S.c(cA), t = S.c(cB); for (let k = 0; k < rows; k++) for (let i = 0; i < per; i++) { const an = (i + k * 0.5) / per * TAU, x = Math.cos(an), y = Math.sin(an), l = len * (0.75 + S.r() * 0.5) * (o.top && y > 0 ? o.top : 1), r = r0 * (1 + k * 0.12), z = p[2] + k * (o.dz || 0.3); S.spike(k > rows / 2 && o.b2 ? o.b2 : b, [p[0] + x * r * 0.8, p[1] + y * r * 0.85, z], [p[0] + x * (r + l), p[1] + y * (r + l) - 0.1 * l, z + l * back], len * 0.26, a, { tip: t, sides: 4, n: 2, flat: 1.5, bend: [0, 0, -0.12 * l], g: o.g || 0, gt: 1 }); } }

// ───────────────────────── four legs: lion, bull, boar, hound, chimera, sphinx ─────────────────────────
function fourLegs(S, o) {
  const { L, H, W } = o, c = S.c(o.c), belly = S.c(o.belly || o.c), low = S.c(o.low || o.c), zf = -L / 2, zh = L / 2, F = o.paint, th = o.thick || 1;
  S.bone('hip', null, 0, H, zh); S.bone('spine', 'hip', 0, H * 1.02, 0); S.bone('chest', 'spine', 0, H * 1.02, zf);
  const ny = H + o.neck[1], nz = zf - o.neck[2]; S.bone('neck', 'chest', 0, H * 1.12, zf - 0.25); S.bone('head', 'neck', 0, ny, nz); S.bone('jaw', 'head', 0, ny - 0.2 * o.hk, nz - 0.2 * o.hk);
  both((s, n) => { S.bone('fa' + n, 'chest', s * W * 0.72, H * 0.98, zf); S.bone('fb' + n, 'fa' + n, s * W * 0.78, H * 0.52, zf + 0.12); S.bone('fc' + n, 'fb' + n, s * W * 0.78, H * 0.14, zf - 0.02); S.bone('ha' + n, 'hip', s * W * 0.68, H * 0.98, zh); S.bone('hb' + n, 'ha' + n, s * W * 0.76, H * 0.5, zh + 0.42); S.bone('hc' + n, 'hb' + n, s * W * 0.76, H * 0.14, zh + 0.1); });
  const T = o.tail || { n: 6, len: 3 }; for (let i = 0; i < T.n; i++) S.bone('t' + i, i ? 't' + (i - 1) : 'hip', 0, H * 1.08 + (T.up || 0) * i / T.n, zh + 0.6 + i * T.len / T.n);
  // the trunk: rump, loin, ribs, the deep chest, the shoulders' hump
  const B = o.body; S.loft([[0, H * 1.0, zh + 0.75, 0.35 * B[2], 0.4 * B[2], 'hip', c], [0, H * 1.0, zh + 0.2, 0.86 * B[2], 0.92 * B[2], 'hip', c], [0, H * 1.02, zh - L * 0.28, 0.8 * B[1], 0.86 * B[1], 'spine', c], [0, H * 0.98, -L * 0.1, 0.92 * B[0], 1.02 * B[0], 'spine', c], [0, H * 0.98 + (o.hump || 0) * 0.4, zf + 0.1, 1.02 * B[0], 1.15 * B[0] + (o.hump || 0) * 0.5, 'chest', c], [0, H * 1.06 + (o.hump || 0) * 0.3, zf - 0.55, 0.78 * B[0], 0.86 * B[0], 'chest', c]],
    { sides: 16, seg: 5, paint: F || ((u, a, x, y) => ({ c: S.mix(c, belly, clamp(-Math.sin(a) * 1.3)), k: 1 + (u > 0.35 && u < 0.7 && Math.abs(Math.cos(a)) > 0.6 ? 0.12 * Math.sin(u * 70) : 0) })), f: (u, a) => 1 + 0.03 * Math.sin(u * 60) * (u > 0.35 && u < 0.7 ? 1 : 0) + 0.05 * Math.sin(a * 2) });
  S.loft([[0, H * 1.06, zf - 0.2, 0.75 * o.nr, 0.85 * o.nr, 'chest', c], [0, lerp(H * 1.08, ny, 0.5), lerp(zf - 0.2, nz, 0.5), 0.6 * o.nr, 0.68 * o.nr, 'neck', c], [0, ny, nz + 0.1, 0.46 * o.nr, 0.5 * o.nr, 'head', c]], { sides: 12, seg: 3 });
  both((s, n) => {
    const x = s * W * 0.72, x2 = s * W * 0.78;
    S.ball('fa' + n, [s * W * 0.74, H * 0.92, zf], [0.42 * th, 0.72 * th, 0.6 * th], c, { rot: [0.2, 0, 0] }); S.ball('ha' + n, [s * W * 0.7, H * 0.88, zh + 0.02], [0.44 * th, 0.82 * th, 0.72 * th], c, { rot: [-0.25, 0, 0] });
    S.loft([[x, H * 0.95, zf, 0.4 * th, 0.46 * th, 'fa' + n, c], [x2, H * 0.7, zf + 0.08, 0.32 * th, 0.36 * th, 'fa' + n, c], [x2, H * 0.5, zf + 0.12, 0.23 * th, 0.25 * th, 'fb' + n, c], [x2, H * 0.3, zf + 0.04, 0.2 * th, 0.21 * th, 'fb' + n, low], [x2, H * 0.1, zf - 0.02, 0.19 * th, 0.2 * th, 'fc' + n, low]], { sides: 9, seg: 3, up: [0, 0, -1] });
    S.loft([[s * W * 0.68, H * 0.98, zh, 0.44 * th, 0.58 * th, 'ha' + n, c], [x2, H * 0.72, zh + 0.12, 0.36 * th, 0.48 * th, 'ha' + n, c], [x2, H * 0.48, zh + 0.42, 0.22 * th, 0.25 * th, 'hb' + n, c], [x2, H * 0.28, zh + 0.26, 0.17 * th, 0.19 * th, 'hb' + n, low], [x2, H * 0.1, zh + 0.1, 0.18 * th, 0.19 * th, 'hc' + n, low]], { sides: 9, seg: 3, up: [0, 0, -1] });
    for (const [b, z] of [['fc' + n, zf - 0.02], ['hc' + n, zh + 0.1]]) if (o.hoof) { S.loft([[x2, H * 0.12, z, 0.2 * th, 0.2 * th, b, low], [x2, 0.02, z - 0.08, 0.27 * th, 0.3 * th, b, S.c('#17110e')]], { sides: 8, seg: 1, up: [0, 0, -1] }); } else { S.ball(b, [x2, 0.17 * th, z - 0.16], [0.31 * th, 0.19 * th, 0.42 * th], low); for (let i = -1; i <= 1; i++) { S.ball(b, [x2 + i * 0.17 * th, 0.13 * th, z - 0.46 * th], [0.11 * th, 0.12 * th, 0.16 * th], low, { rows: 5, cols: 6 }); S.spike(b, [x2 + i * 0.17 * th, 0.16 * th, z - 0.56 * th], [x2 + i * 0.19 * th, 0.0, z - 0.86 * th], 0.055 * th, S.c(BONE), { sides: 4, bend: [0, 0.07, 0] }); } }
  });
  const tk = []; for (let i = 0; i < T.n; i++) { const t = i / (T.n - 1), rr = lerp(T.r || 0.17, (T.r || 0.17) * (T.end === 'snake' ? 0.85 : 0.5), t); tk.push([0, H * 1.08 + (T.up || 0) * i / T.n, zh + 0.6 + i * T.len / T.n, rr, rr, 't' + i, S.c(T.c || o.c)]); }
  S.loft(tk, { sides: 7, seg: 2, paint: T.end === 'snake' ? scales(S, T.c || '#3c5a34', '#c8b060', 40) : null });
  const e = tk[tk.length - 1], eb = 't' + (T.n - 1);
  if (T.end === 'tuft') for (let i = 0; i < 14; i++) { const a = i / 14 * TAU; S.spike(eb, [e[0], e[1], e[2]], [Math.cos(a) * 0.32, e[1] + Math.sin(a) * 0.32, e[2] + 0.75 + S.r() * 0.3], 0.11, S.c(T.c2 || '#3a1c10'), { sides: 4, n: 2 }); }
  if (T.end === 'snake') { S.bone('snake', eb, 0, e[1], e[2] + 0.1); S.bone('snakejaw', 'snake', 0, e[1] - 0.06, e[2] + 0.15); snakeHead(S, 'snake', 'snakejaw', [0, e[1], e[2] + 0.1], 0.42, { c: T.c || '#3c5a34', back: 1 }); }
}
const scales = (S, a, b, k = 60, belly = null) => { const A = S.c(a), B = S.c(b), E = belly && S.c(belly); return (u, an) => { const d = Math.abs((u * k + an / TAU * 8) % 1 - 0.5) + Math.abs((u * k - an / TAU * 8 + 99) % 1 - 0.5), top = Math.sin(an); return { c: E && top < -0.55 ? E : S.mix(A, B, d < 0.34 ? 0.75 : top > 0.8 ? 0.35 : 0.05), k: d > 0.62 ? 0.7 : 1.08 }; }; };
function snakeHead(S, b, j, p, k, o = {}) {   // broad behind the eyes, two long fangs, a tongue; back: it looks along +z (a tail that bites)
  const d = o.back ? -1 : 1, q3 = (x, y, z) => [p[0] + x * k, p[1] + y * k, p[2] + z * k * d], c = S.c(o.c), c2 = S.c(o.c2 || o.c), eye = S.c(o.eye || '#ffd040'), bone = S.c(BONE);
  S.loft([[...q3(0, 0, 0.1), 0.34 * k, 0.32 * k, b, c], [...q3(0, 0.08, -0.35), 0.62 * k, 0.4 * k, b, c], [...q3(0, 0.06, -0.85), 0.46 * k, 0.3 * k, b, c2], [...q3(0, 0.0, -1.35), 0.27 * k, 0.17 * k, b, c2]], { sides: 11, seg: 3 });
  both(s => { S.ball(b, q3(0.36 * s, 0.3, -0.62), [0.13 * k, 0.12 * k, 0.17 * k], eye, { g: 3.4, rows: 5, cols: 7 }); S.spike(b, q3(0.42 * s, 0.36, -0.75), q3(0.5 * s, 0.62, 0.05), 0.12 * k, c2, { sides: 4 }); S.spike(b, q3(0.19 * s, -0.08, -1.12), q3(0.18 * s, -0.72, -0.98), 0.075 * k, bone, { sides: 5, bend: [0, 0, -0.1 * k * d] });
    if (o.horn) S.spike(b, q3(0.3 * s, 0.4, -0.25), q3(0.72 * s, 1.15, 0.75), 0.15 * k, bone, { ridge: 1, n: 5, bend: [0.1 * s * k, 0.25 * k, 0] }); });
  S.ball(j, q3(0, -0.12, -0.75), [0.3 * k, 0.06 * k, 0.5 * k], S.c('#ff4a18'), { g: 1.7 });
  S.loft([[...q3(0, -0.12, -0.05), 0.42 * k, 0.2 * k, b, c], [...q3(0, -0.22, -0.55), 0.42 * k, 0.13 * k, j, c2], [...q3(0, -0.2, -1.25), 0.21 * k, 0.09 * k, j, c2]], { sides: 9, seg: 2 });
  both(s => { for (let i = 0; i < 4; i++) S.spike(j, q3(s * (0.34 - i * 0.055), -0.14, -0.55 - i * 0.2), q3(s * (0.33 - i * 0.05), 0.12, -0.56 - i * 0.2), 0.04 * k, bone, { sides: 4, n: 1 }); S.spike(j, q3(0, -0.12, -1.2), q3(0.13 * s, -0.1, -2.0), 0.045 * k, S.c('#c02018'), { sides: 4, bend: [0, 0.1 * k, 0], g: 0.6 }); });
}
function bullHead(S, b, j, p, k, o) {
  const [X, Y, Z] = p, q3 = (x, y, z) => [X + x * k, Y + y * k, Z + z * k], c = S.c(o.c), c2 = S.c(o.c2 || '#d8c8a8'), bone = S.c('#f2e6c4'), dk = S.c('#241612');
  S.loft([[...q3(0, 0.2, 0.05), 0.5 * k, 0.52 * k, b, c], [...q3(0, 0.12, -0.4), 0.48 * k, 0.48 * k, b, c], [...q3(0, -0.12, -0.95), 0.34 * k, 0.34 * k, b, c], [...q3(0, -0.28, -1.35), 0.33 * k, 0.27 * k, b, c2]], { sides: 11, seg: 3 });
  both(s => { S.spike(b, q3(0.36 * s, 0.5, -0.15), q3(1.35 * s, 1.35, -0.75), 0.2 * k, bone, { n: 7, sides: 7, ridge: 1, bend: [0.55 * s * k, -0.35 * k, -0.1 * k], tip: S.c('#3a2a20') }); S.spike(b, q3(0.45 * s, 0.32, 0), q3(1.0 * s, 0.16, 0.12), 0.18 * k, c, { sides: 5, flat: 0.5 });
    S.ball(b, q3(0.4 * s, 0.2, -0.55), [0.09 * k, 0.09 * k, 0.12 * k], S.c(o.eye || '#ff7a28'), { g: 3.4, rows: 5, cols: 7 }); S.ball(b, q3(0.36 * s, 0.36, -0.5), [0.16 * k, 0.09 * k, 0.2 * k], c); S.ball(b, q3(0.16 * s, -0.2, -1.6), [0.08 * k, 0.07 * k, 0.05 * k], S.c('#ff6a28'), { g: 1.2, rows: 4, cols: 6 }); });
  for (let i = 0; i < 12; i++) S.spike(b, q3((S.r() - 0.5) * 0.5, 0.58, -0.2 + S.r() * 0.2), q3((S.r() - 0.5) * 0.8, 0.45, -0.7 - S.r() * 0.2), 0.1 * k, dk, { sides: 4, bend: [0, 0.2 * k, 0] });
  S.loft([[...q3(0, -0.12, -0.2), 0.32 * k, 0.24 * k, b, c], [...q3(0, -0.38, -0.7), 0.25 * k, 0.16 * k, j, c], [...q3(0, -0.5, -1.25), 0.24 * k, 0.13 * k, j, c2]], { sides: 8, seg: 2 });
}
function boarHead(S, b, j, p, k, o) {
  const [X, Y, Z] = p, q3 = (x, y, z) => [X + x * k, Y + y * k, Z + z * k], c = S.c(o.c), c2 = S.c(o.c2 || '#6a4a3a'), bone = S.c('#f4ead0');
  S.loft([[...q3(0, 0.15, 0.1), 0.56 * k, 0.6 * k, b, c], [...q3(0, 0.05, -0.45), 0.48 * k, 0.5 * k, b, c], [...q3(0, -0.12, -1.1), 0.29 * k, 0.29 * k, b, c2], [...q3(0, -0.16, -1.7), 0.25 * k, 0.24 * k, b, c2]], { sides: 11, seg: 3 });
  S.ball(b, q3(0, -0.16, -1.78), [0.29 * k, 0.27 * k, 0.09 * k], S.c('#a87868'));
  both(s => { S.ball(b, q3(0.11 * s, -0.14, -1.87), [0.06 * k, 0.08 * k, 0.03 * k], S.c('#ff6a28'), { g: 1.4, rows: 4, cols: 6 }); S.spike(b, q3(0.36 * s, 0.55, 0.05), q3(0.62 * s, 1.1, 0.2), 0.19 * k, c, { flat: 0.5 }); S.ball(b, q3(0.36 * s, 0.2, -0.62), [0.09 * k, 0.08 * k, 0.1 * k], S.c('#ff4a18'), { g: 3.6, rows: 5, cols: 7 });
    S.spike(j, q3(0.28 * s, -0.32, -1.4), q3(0.5 * s, 0.7, -1.62), 0.14 * k, bone, { n: 6, sides: 6, bend: [0.26 * s * k, -0.12 * k, -0.24 * k] }); S.spike(b, q3(0.27 * s, -0.25, -1.15), q3(0.52 * s, 0.22, -1.3), 0.08 * k, bone, { n: 4, bend: [0.2 * s * k, 0, 0] }); });
  S.loft([[...q3(0, -0.2, -0.3), 0.4 * k, 0.26 * k, b, c], [...q3(0, -0.4, -0.85), 0.28 * k, 0.17 * k, j, c2], [...q3(0, -0.42, -1.5), 0.2 * k, 0.12 * k, j, c2]], { sides: 8, seg: 2 });
}
function goatHead(S, b, j, p, k, o) {
  const [X, Y, Z] = p, q3 = (x, y, z) => [X + x * k, Y + y * k, Z + z * k], c = S.c(o.c), bone = S.c('#c8b088');
  S.loft([[...q3(0, 0.1, 0.1), 0.34 * k, 0.4 * k, b, c], [...q3(0, 0.05, -0.4), 0.31 * k, 0.34 * k, b, c], [...q3(0, -0.15, -1.1), 0.19 * k, 0.2 * k, b, c]], { sides: 9, seg: 3 });
  both(s => { S.spike(b, q3(0.18 * s, 0.4, -0.05), q3(0.75 * s, 1.2, 1.15), 0.17 * k, bone, { n: 8, sides: 6, ridge: 1, bend: [0.1 * s * k, 0.75 * k, 0] }); S.ball(b, q3(0.27 * s, 0.14, -0.45), [0.08 * k, 0.07 * k, 0.1 * k], S.c('#ffe060'), { g: 3.4, rows: 5, cols: 7 }); S.spike(b, q3(0.3 * s, 0.2, 0), q3(0.8 * s, 0.0, 0.1), 0.13 * k, c, { flat: 0.5 }); });
  S.ball(j, q3(0, -0.2, -0.7), [0.14 * k, 0.05 * k, 0.3 * k], S.c('#ff7a20'), { g: 2.4 });
  S.loft([[...q3(0, -0.12, -0.1), 0.24 * k, 0.18 * k, b, c], [...q3(0, -0.3, -0.5), 0.17 * k, 0.11 * k, j, c], [...q3(0, -0.36, -1.0), 0.12 * k, 0.08 * k, j, c]], { sides: 7, seg: 2 }); S.spike(j, q3(0, -0.4, -0.85), q3(0, -1.15, -0.8), 0.14 * k, S.c('#e8dcc0'), { sides: 5 });
}

// ───────────────────────── two legs: Argus, Medusa, Talos, the Minotaur, Polyphemus, Kronos, Typhon's upper half ─────────────────────────
function twoLegs(S, o) {
  const c = S.c(o.c), c2 = S.c(o.c2 || o.c), w = o.wide || 1, m = o.mus ?? 1, F = o.paint, P = (u, a, x, y, z, k) => F ? F(u, a, x, y, z, k) : null, up = [0, 0, -1], leg = o.legs !== false;
  S.bone('hips', null, 0, 5, 0); S.bone('spine', 'hips', 0, 5.9, 0); S.bone('chest', 'spine', 0, 7.0, 0); S.bone('neck', 'chest', 0, 8.45, -0.05); S.bone('head', 'neck', 0, 8.95, -0.12); S.bone('jaw', 'head', 0, 9.05, -0.2);
  both((s, n) => { S.bone('arm' + n, 'chest', s * 1.42 * w, 8.02, 0); S.bone('fore' + n, 'arm' + n, s * 1.68 * w, 6.35, 0.06); S.bone('hand' + n, 'fore' + n, s * 1.74 * w, 4.78, -0.05); if (leg) { S.bone('thigh' + n, 'hips', s * 0.62 * w, 4.85, 0); S.bone('shin' + n, 'thigh' + n, s * 0.74 * w, 2.62, -0.04); S.bone('foot' + n, 'shin' + n, s * 0.76 * w, 0.42, 0.06); } });
  const bl = o.belly || 0;
  S.loft([[0, 4.55, 0, 0.82 * w, 0.62, 'hips', c2], [0, 5.1, 0, 0.98 * w, 0.72 + bl * 0.3, 'hips', c2], [0, 5.8, -bl * 0.25, 0.86 * w + bl * 0.3, 0.62 + bl * 0.75, 'spine', c], [0, 6.6, -bl * 0.12, 1.04 * w, 0.72 + bl * 0.4, 'spine', c], [0, 7.5, 0, 1.32 * w, 0.84, 'chest', c], [0, 8.1, 0.02, 1.16 * w, 0.72, 'chest', c], [0, 8.5, 0.0, 0.5 * w, 0.46, 'neck', c]], { sides: 18, seg: 5, up, paint: F && P });
  S.loft([[0, 8.3, 0.02, 0.5 * w, 0.5, 'chest', c], [0, 8.75, -0.05, 0.38 * w, 0.4, 'neck', c], [0, 9.1, -0.1, 0.36, 0.38, 'head', c]], { sides: 10, seg: 2, up, paint: F && P });
  const pt = { paint: F && P };
  both((s, n) => {
    if (m) { S.ball('chest', [s * 0.55 * w, 7.62, -0.6], [0.58 * w, 0.42, 0.32 * m], c, { rot: [0.15, 0, 0.12 * s], ...pt }); S.ball('chest', [s * 0.86 * w, 8.18, 0.12], [0.62 * w, 0.3, 0.44], c, pt); S.ball('chest', [s * 0.95 * w, 7.0, 0.28], [0.42 * w, 0.85, 0.42], c, pt); for (let i = 0; i < 3 && !bl; i++) S.ball('spine', [s * 0.25 * w, 6.85 - i * 0.42, -0.66], [0.23 * w, 0.19, 0.13 * m], c, { rows: 5, cols: 7, ...pt }); }
    S.ball('arm' + n, [s * 1.48 * w, 8.0, 0], [0.52, 0.56, 0.54].map(v => v * (0.75 + 0.25 * m) * o.arm), c, pt);
    const x1 = s * 1.42 * w, x2 = s * 1.68 * w, x3 = s * 1.74 * w, A = o.arm;
    S.loft([[x1, 8.05, 0, 0.42 * A, 0.44 * A, 'arm' + n, c], [lerp(x1, x2, 0.45), 7.2, 0, 0.4 * A, 0.46 * A, 'arm' + n, c], [x2, 6.4, 0.06, 0.29 * A, 0.3 * A, 'fore' + n, c], [lerp(x2, x3, 0.3), 5.9, 0.03, 0.34 * A, 0.36 * A, 'fore' + n, c], [x3, 4.85, -0.03, 0.2 * A, 0.22 * A, 'hand' + n, c]], { sides: 11, seg: 3, up, ...pt });
    S.ball('hand' + n, [x3, 4.5, -0.08], [0.2 * A, 0.34 * A, 0.28 * A], c, pt); for (let i = 0; i < 4; i++) { const z = -0.3 * A + i * 0.17 * A; S.loft([[x3 + s * 0.04, 4.3, z, 0.085 * A, 0.085 * A, 'hand' + n, c], [x3 - s * 0.06, 3.98, z - 0.03, 0.08 * A, 0.08 * A, 'hand' + n, c], [x3 - s * 0.2, 3.76, z - 0.02, 0.06 * A, 0.06 * A, 'hand' + n, c]], { sides: 6, seg: 1, up }); if (o.claws) S.spike('hand' + n, [x3 - s * 0.2, 3.78, z], [x3 - s * 0.34, 3.4, z - 0.06], 0.055 * A, S.c(BONE), { sides: 4 }); } S.loft([[x3 - s * 0.1, 4.62, -0.28 * A, 0.09 * A, 0.09 * A, 'hand' + n, c], [x3 - s * 0.26, 4.28, -0.42 * A, 0.07 * A, 0.07 * A, 'hand' + n, c]], { sides: 6, seg: 1, up });
    if (!leg) return; const y1 = s * 0.62 * w, y2 = s * 0.74 * w, y3 = s * 0.76 * w, G = o.leg || 1, hoof = o.hoof;
    S.loft([[y1, 4.95, 0, 0.56 * G, 0.58 * G, 'thigh' + n, c2], [lerp(y1, y2, 0.4), 3.9, -0.04, 0.53 * G, 0.58 * G, 'thigh' + n, c2], [y2, 2.7, -0.06, 0.34 * G, 0.36 * G, 'shin' + n, c2], [y2, 1.95, 0.08, 0.36 * G, 0.42 * G, 'shin' + n, c2], [y3, 0.6, 0.06, 0.2 * G, 0.23 * G, 'foot' + n, c2]], { sides: 11, seg: 3, up, paint: o.fur || (F && P) });
    if (hoof) S.loft([[y3, 0.5, 0.05, 0.24 * G, 0.26 * G, 'foot' + n, c2], [y3, 0.03, -0.08, 0.36 * G, 0.42 * G, 'foot' + n, S.c('#15100d')]], { sides: 9, seg: 1, up });
    else { S.loft([[y3, 0.3, 0.32, 0.22 * G, 0.24 * G, 'foot' + n, c2], [y3, 0.28, -0.1, 0.28 * G, 0.24 * G, 'foot' + n, c2], [y3, 0.14, -0.72, 0.32 * G, 0.13 * G, 'foot' + n, c2]], { sides: 9, seg: 2, ...pt }); for (let i = -2; i <= 2; i++) S.ball('foot' + n, [y3 + i * 0.13 * G, 0.12, -0.88 + Math.abs(i) * 0.05], [0.08 * G, 0.09, 0.14], c2, { rows: 4, cols: 6 }); }
  });
}
function manHead(S, o) {   // bone 'head' at 8.95; eyes, brow, nose, a mouth that opens, beard and hair as asked
  const c = S.c(o.c), Y = 9.55, k = o.k || 1, eye = S.c(o.eye || '#ffd070'), hair = S.c(o.hair || '#2a1c14'), pt = o.paint ? { paint: (u, a, x, y, z, q) => o.paint(u, a, x, y, z, q) } : {}, z = v => -0.12 + v * k, y = v => 9.05 + (v - 9.05) * k;
  S.ball('head', [0, y(Y + 0.12), z(0.02)], [0.5 * k, 0.58 * k, 0.58 * k], c, { rows: 9, cols: 12, ...pt }); S.loft([[0, y(9.45), z(-0.32), 0.42 * k, 0.3 * k, 'head', c], [0, y(9.15), z(-0.36), 0.36 * k, 0.24 * k, 'head', c]], { sides: 10, seg: 2, up: [0, 0, -1], ...pt });
  S.loft([[0, y(9.78), z(-0.52), 0.09 * k, 0.09 * k, 'head', c], [0, y(9.45), z(-0.72), 0.14 * k, 0.13 * k, 'head', c], [0, y(9.36), z(-0.6), 0.16 * k, 0.08 * k, 'head', c]], { sides: 7, seg: 2, up: [0, 0, -1], ...pt });
  if (o.one) { S.ball('head', [0, y(9.92), z(-0.42)], [0.34 * k, 0.3 * k, 0.26 * k], S.c('#f4ecd0'), { g: 0.9, w: 1 }); S.ball('head', [0, y(9.92), z(-0.62)], [0.17 * k, 0.17 * k, 0.1 * k], S.c('#ff8a20'), { g: 3, w: 1 }); S.ball('head', [0, y(9.92), z(-0.7)], [0.07 * k, 0.08 * k, 0.05 * k], S.c('#100808')); S.loft([[-0.42 * k, y(10.12), z(-0.4), 0.1 * k, 0.12 * k, 'head', c], [0, y(10.26), z(-0.58), 0.13 * k, 0.14 * k, 'head', c], [0.42 * k, y(10.12), z(-0.4), 0.1 * k, 0.12 * k, 'head', c]], { sides: 7, seg: 3 }); }
  else both(s => { S.ball('head', [0.2 * s * k, y(9.72), z(-0.5)], [0.105 * k, 0.07 * k, 0.07 * k], eye, { g: o.eg || 3, rows: 5, cols: 7, w: o.ew || 0 }); S.loft([[0.05 * s * k, y(9.8), z(-0.6), 0.07 * k, 0.07 * k, 'head', c], [0.38 * s * k, y(9.88), z(-0.42), 0.07 * k, 0.06 * k, 'head', c]], { sides: 6, seg: 1 }); S.ball('head', [0.5 * s * k, y(9.6), z(0)], [0.07 * k, 0.15 * k, 0.1 * k], c, { rows: 5, cols: 6 }); });
  S.ball('jaw', [0, y(9.17), z(-0.52)], [0.2 * k, 0.07 * k, 0.12 * k], S.c(o.maw || '#7a1a10'), { g: o.mg ?? 0.8 });
  S.loft([[0, y(9.28), z(-0.05), 0.42 * k, 0.24 * k, 'head', c], [0, y(9.06), z(-0.3), 0.36 * k, 0.2 * k, 'jaw', c], [0, y(8.98), z(-0.56), 0.22 * k, 0.13 * k, 'jaw', c]], { sides: 9, seg: 2 });
  if (o.beard) for (let i = 0; i < 26; i++) { const a = (i / 25 - 0.5) * 2.6, x = Math.sin(a) * 0.42 * k, zz = z(-0.12 - Math.cos(a) * 0.46), l = o.beard * (0.6 + 0.5 * Math.cos(a)) * (0.8 + S.r() * 0.4); S.spike('jaw', [x, y(9.12), zz], [x * 0.7, y(9.1) - l, zz - 0.18 * l], 0.13 * k, S.c(o.beardC || o.hair || '#cfc6b4'), { sides: 4, n: 3, b2: l > 0.7 ? 'chest' : 'jaw', bend: [0, 0, -0.12 * l] }); }
  if (o.hairL) for (let i = 0; i < 34; i++) { const a = i / 34 * TAU, f = Math.cos(a), x = Math.sin(a) * 0.46 * k; if (f > 0.62) continue; const zz = z(-f * 0.42 + 0.06); S.spike('head', [x, y(9.98), zz], [x * 1.55, y(9.95) - o.hairL * (0.8 + S.r() * 0.4), zz + 0.26], 0.16 * k, hair, { sides: 4, n: 3, bend: [x * 0.3, 0.12, 0.1] }); }
}
function wing(S, s, n, parent, p, span, o) {   // two bones; feathers in three rows, or skin between fingers
  const c = S.c(o.c), c2 = S.c(o.c2 || o.c), a = S.bone('wa' + n, parent, ...p), e = [p[0] + s * span * 0.42, p[1] + span * 0.18, p[2] + 0.25 * span * 0.3], b = S.bone('wb' + n, a, ...e), t = [p[0] + s * span, p[1] + span * 0.1, p[2] + 0.2 * span];
  S.loft([[...p, 0.2 * o.th, 0.2 * o.th, a, c], [...e, 0.15 * o.th, 0.15 * o.th, b, c], [...t, 0.05, 0.05, b, c]], { sides: 7, seg: 3 });
  if (o.skin) { const R = []; for (let i = 0; i <= 4; i++) { const u = i / 4, row = []; for (let j = 0; j <= 8; j++) { const v = j / 8, X = v < 0.42 ? [lerp(p[0], e[0], v / 0.42), lerp(p[1], e[1], v / 0.42), lerp(p[2], e[2], v / 0.42)] : [lerp(e[0], t[0], (v - 0.42) / 0.58), lerp(e[1], t[1], (v - 0.42) / 0.58), lerp(e[2], t[2], (v - 0.42) / 0.58)], sc = 1 - 0.28 * Math.abs(Math.sin(v * Math.PI * 3.5)) * u; row.push([X[0], X[1] - u * 0.2 * span * sc, X[2] + u * 0.42 * span * sc * (1 - v * 0.55), v < 0.4 ? a : b]); } R.push(row); } S.sheet(R, c2, { col: (u, v) => S.mix(c2, c, Math.abs(Math.sin(v * Math.PI * 3.5)) < 0.2 ? 0.9 : u * 0.3) }); for (let i = 1; i < 4; i++) { const v = 0.42 + i * 0.17, X = [lerp(e[0], t[0], (v - 0.42) / 0.58), lerp(e[1], t[1], (v - 0.42) / 0.58), lerp(e[2], t[2], (v - 0.42) / 0.58)]; S.spike(b, X, [X[0], X[1] - 0.18 * span, X[2] + 0.4 * span * (1 - v * 0.55)], 0.07 * o.th, c, { sides: 4 }); } }
  else for (let row = 0; row < 3; row++) for (let i = 0; i < 11; i++) { const v = (i + row * 0.3) / 11, A = v < 0.42, u = A ? v / 0.42 : (v - 0.42) / 0.58, X = A ? [lerp(p[0], e[0], u), lerp(p[1], e[1], u), lerp(p[2], e[2], u)] : [lerp(e[0], t[0], u), lerp(e[1], t[1], u), lerp(e[2], t[2], u)], l = span * [0.42, 0.28, 0.16][row] * (0.7 + 0.5 * Math.sin(v * 2.6)); S.spike(A ? a : b, X, [X[0] + s * l * v * 0.75, X[1] - l * 0.25 - row * 0.03, X[2] + l * (1 - v * 0.5)], 0.17 * o.th * (span / 5), S.mix(c, c2, row * 0.4 + S.r() * 0.2), { sides: 4, n: 2, flat: 1.9 }); }
}

// ───────────────────────── long bodies: a chain of bones that follows its head ─────────────────────────
function chain(S, name, n, len, x = 0, y = 0, z = 0) { const B = []; for (let i = 0; i < n; i++) B.push(S.bone(name + i, null, x, y, z + i * len / (n - 1))); return B; }
function longBody(S, B, len, rad, o, x = 0, y = 0, z0 = 0) { const n = B.length, c = S.c(o.c); S.loft(B.map((b, i) => { const t = i / (n - 1), rr = rad(t); return [x, y, z0 + i * len / (n - 1), rr, rr * (o.oval || 0.92), b, c]; }), { sides: o.sides || 13, seg: o.seg || 3, paint: o.paint, f: o.f, cap0: o.cap0 }); }

const MAKE = {
  lion(S) {
    fourLegs(S, { L: 4.0, H: 2.7, W: 1.0, body: [1.05, 0.88, 0.98], neck: [0, 0.95, 1.25], nr: 1.05, hk: 1.18, thick: 1.12, c: '#c08a3a', belly: '#e6cf98', low: '#d0a050', tail: { n: 7, len: 3.4, r: 0.15, end: 'tuft', up: 0.6 } });
    beastHead(S, 'head', 'jaw', [0, 3.65, -3.25], 1.18, { c: '#c89244', c2: '#ecd7a6', eye: '#ffc030' });
    mane(S, 'head', [0, 3.72, -3.0], 0.62, 1.05, 2, 20, '#6a2c12', '#c0561e', 0.55, { dz: 0.3 }); mane(S, 'neck', [0, 3.45, -2.45], 0.8, 1.35, 3, 20, '#4a1c0c', '#9a3c16', 0.9, { dz: 0.34, b2: 'chest' });
    return { rig: 'quad', heads: [['head', 'jaw']], weak: { throat: ['neck', 0, -0.55, -0.2, 0.8] }, H: 4.6 };
  },
  bull(S) {
    fourLegs(S, { L: 4.2, H: 2.7, W: 1.05, body: [1.2, 0.95, 0.98], neck: [0, 0.45, 1.35], nr: 1.3, hk: 1.25, thick: 1.1, hump: 1.0, hoof: 1, c: '#e8dfcc', belly: '#bfae90', low: '#6a4a34', tail: { n: 6, len: 2.2, r: 0.12, end: 'tuft', c: '#d8ccb4', c2: '#3a2418' } });
    bullHead(S, 'head', 'jaw', [0, 3.15, -3.45], 1.3, { c: '#e0d4bc', c2: '#f4ead4' });
    S.loft([[0, 2.5, -2.6, 0.12, 0.35, 'neck', S.c('#cdbfa4')], [0, 1.95, -2.4, 0.1, 0.3, 'chest', S.c('#cdbfa4')], [0, 1.6, -1.8, 0.1, 0.2, 'chest', S.c('#cdbfa4')]], { sides: 6 });
    return { rig: 'quad', heads: [['head', 'jaw']], weak: { hump: ['chest', 0, 1.35, 0.1, 0.9] }, H: 4.4, back: ['spine', 0, 1.15, 0] };
  },
  boar(S) {
    fourLegs(S, { L: 3.6, H: 2.2, W: 0.98, body: [1.25, 1.0, 0.95], neck: [0, 0.12, 1.15], nr: 1.45, hk: 1.35, thick: 0.86, hump: 1.1, hoof: 1, c: '#3a2a24', belly: '#5a4438', low: '#241a16', tail: { n: 5, len: 1.3, r: 0.09, end: 'tuft', c2: '#1a1210' } });
    boarHead(S, 'head', 'jaw', [0, 2.32, -2.95], 1.35, { c: '#3e2c26', c2: '#6e5044' });
    for (let i = 0; i < 46; i++) { const t = i / 45, z = lerp(-2.9, 2.0, t), h = 2.2 + 1.15 + (t < 0.4 ? 1.0 * Math.sin(t / 0.4 * Math.PI) * 0.75 : 0) - t * 0.35, b = t < 0.12 ? 'neck' : t < 0.4 ? 'chest' : t < 0.7 ? 'spine' : 'hip'; for (const s of [-1, 0, 1]) S.spike(b, [s * 0.24, h - 0.3 - Math.abs(s) * 0.12, z], [s * 0.5, h + 0.62 + S.r() * 0.45 - t * 0.4, z + 0.55], 0.075, S.c('#171010'), { sides: 4, n: 2, tip: S.c('#e06a2a'), g: 0.8, gt: 1 }); }
    return { rig: 'quad', heads: [['head', 'jaw']], weak: { ear: ['head', 0.75, 0.35, 0.3, 0.8] }, H: 3.9 };
  },
  cerberus(S) {
    fourLegs(S, { L: 4.0, H: 3.0, W: 1.12, body: [1.18, 0.86, 0.92], neck: [0, 1.0, 1.35], nr: 0.98, hk: 1.12, thick: 1.12, c: '#2a2426', belly: '#3a2c2c', low: '#1c1618', paint: (u, a, x, y, z) => { const g = crack(x, y, z, 1.7); return g > 0 ? { c: S.c('#ff5a1a'), g: 1.6 * g } : null; }, tail: { n: 9, len: 4.2, r: 0.24, end: 'snake', up: 1.4, c: '#4a5a30' } });
    const D = { c: '#2e2628', c2: '#4a3c3c', ears: 'dog', long: 1.25, eye: '#ff5020' }; beastHead(S, 'head', 'jaw', [0, 4.0, -3.35], 1.12, D);
    both((s, n) => { const x = s * 1.45, y = 3.75, z = -2.95; S.bone('neck' + n, 'chest', s * 0.62, 3.3, -2.0); S.bone('head' + n, 'neck' + n, x, y, z); S.bone('jaw' + n, 'head' + n, x, y - 0.22, z - 0.22); S.loft([[s * 0.55, 3.2, -1.9, 0.72, 0.8, 'chest', S.c('#2a2426')], [s * 1.05, 3.5, -2.45, 0.56, 0.62, 'neck' + n, S.c('#2a2426')], [x, y, z + 0.1, 0.46, 0.5, 'head' + n, S.c('#2a2426')]], { sides: 11, seg: 3 }); beastHead(S, 'head' + n, 'jaw' + n, [x, y, z], 1.05, D); mane(S, 'head' + n, [x, y, z + 0.3], 0.5, 0.75, 2, 12, '#3c4a28', '#a8c050', 0.9); });
    mane(S, 'head', [0, 4.05, -3.05], 0.55, 0.85, 2, 14, '#3c4a28', '#a8c050', 0.9);
    return { rig: 'quad', heads: [['head', 'jaw'], ['headL', 'jawL', 'neckL'], ['headR', 'jawR', 'neckR']], weak: { throat: ['neck', 0, -0.6, -0.2, 0.9] }, H: 5.2, back: ['chest', 0, 1.35, 0.2] };
  },
  chimera(S) {
    fourLegs(S, { L: 4.4, H: 2.7, W: 1.0, body: [1.05, 0.86, 0.98], neck: [0, 0.8, 1.25], nr: 1.05, hk: 1.12, thick: 1.08, c: '#b07a34', belly: '#dcc088', low: '#7a5a34', tail: { n: 11, len: 5.4, r: 0.3, end: 'snake', up: 3.0, c: '#3c6a3c' } });
    beastHead(S, 'head', 'jaw', [0, 3.5, -3.45], 1.12, { c: '#bc8438', c2: '#e6cc98', eye: '#ffb428' }); mane(S, 'head', [0, 3.55, -3.2], 0.58, 0.95, 2, 18, '#5a2410', '#b04c1a', 0.55); mane(S, 'neck', [0, 3.35, -2.65], 0.75, 1.15, 2, 18, '#401808', '#8a3412', 0.9, { b2: 'chest' });
    const g = S.c('#d8d0c0'); S.bone('gneck', 'spine', 0, 3.6, 0.2); S.bone('ghead', 'gneck', 0, 5.6, -0.45); S.bone('gjaw', 'ghead', 0, 5.45, -0.55); S.loft([[0, 3.2, 0.3, 0.72, 0.78, 'spine', S.c('#b07a34')], [0, 4.3, 0.05, 0.46, 0.52, 'gneck', g], [0, 5.55, -0.4, 0.34, 0.38, 'ghead', g]], { sides: 10, seg: 4, up: [0, 0, -1] }); goatHead(S, 'ghead', 'gjaw', [0, 5.6, -0.45], 1.25, { c: '#ddd4c4' });
    return { rig: 'quad', heads: [['head', 'jaw'], ['ghead', 'gjaw', 'gneck'], ['snake', 'snakejaw']], weak: { maw: ['ghead', 0, -0.2, -0.9, 0.9] }, H: 6.9 };
  },
  sphinx(S) {
    fourLegs(S, { L: 4.2, H: 2.5, W: 0.98, body: [1.0, 0.84, 0.96], neck: [0, 1.55, 0.75], nr: 0.8, hk: 0.9, thick: 1.0, c: '#d8b878', belly: '#f0e0b8', low: '#c8a060', tail: { n: 8, len: 3.6, r: 0.14, end: 'tuft', up: 1.0 } });
    const sk = S.c('#e6c09a'), Y = 4.05, Z = -2.85; S.loft([[0, 2.7, -2.3, 0.95, 0.75, 'chest', S.c('#d8b878')], [0, 3.35, -2.55, 0.78, 0.6, 'neck', sk], [0, 3.8, -2.75, 0.3, 0.3, 'head', sk]], { sides: 12, seg: 3, up: [0, 0, -1] }); both(s => S.ball('neck', [s * 0.32, 3.15, -2.98], [0.32, 0.3, 0.3], sk));
    S.ball('head', [0, Y + 0.4, Z - 0.05], [0.5, 0.62, 0.55], sk, { rows: 9, cols: 12 }); S.loft([[0, Y + 0.55, Z - 0.52, 0.07, 0.08, 'head', sk], [0, Y + 0.28, Z - 0.66, 0.11, 0.1, 'head', sk]], { sides: 6, up: [0, 0, -1] }); both(s => { S.ball('head', [0.2 * s, Y + 0.5, Z - 0.52], [0.11, 0.06, 0.06], S.c('#80f0ff'), { g: 3.4, rows: 5, cols: 7 }); S.loft([[0.06 * s, Y + 0.62, Z - 0.58, 0.05, 0.04, 'head', S.c('#2a1810')], [0.36 * s, Y + 0.68, Z - 0.42, 0.04, 0.03, 'head', S.c('#2a1810')]], { sides: 5, seg: 1 }); });
    S.ball('jaw', [0, Y + 0.08, Z - 0.54], [0.15, 0.05, 0.07], S.c('#c02a28'), { g: 0.7 }); S.ball('jaw', [0, Y - 0.08, Z - 0.35], [0.28, 0.18, 0.28], sk);
    for (let i = 0; i < 40; i++) { const a = i / 40 * TAU, f = Math.cos(a); if (f > 0.55) continue; const x = Math.sin(a) * 0.48, z = Z - f * 0.42 + 0.05; S.spike('head', [x, Y + 0.85, z], [x * 1.9, Y - 0.75 - S.r() * 0.3, z + 0.35], 0.16, S.c('#1c100c'), { sides: 4, n: 4, b2: 'neck', bend: [x * 0.5, 0.2, 0.15] }); }
    S.loft([[0, Y + 0.98, Z - 0.02, 0.5, 0.5, 'head', S.c('#f0b840'), 0.4], [0, Y + 1.12, Z - 0.02, 0.52, 0.52, 'head', S.c('#f0b840'), 0.6]], { sides: 14, seg: 1, up: [0, 0, -1] }); for (let i = 0; i < 7; i++) { const a = (i / 6 - 0.5) * 2.4; S.spike('head', [Math.sin(a) * 0.48, Y + 1.1, Z - Math.cos(a) * 0.48], [Math.sin(a) * 0.62, Y + 1.65 + 0.25 * Math.cos(a), Z - Math.cos(a) * 0.6], 0.1, S.c('#ffcc50'), { g: 0.9, sides: 4 }); }
    both((s, n) => wing(S, s, n, 'chest', [s * 0.7, 3.35, -1.35], 6.2, { c: '#8a5a2a', c2: '#f0dcae', th: 1.3 }));
    return { rig: 'quad', wings: 1, heads: [['head', 'jaw']], weak: { heart: ['chest', 0, 0, -1.0, 1.0] }, H: 5.8 };
  },
  argus(S) {
    const eye = []; twoLegs(S, { c: '#a8825e', c2: '#8a6646', arm: 1.15, wide: 1.12, leg: 1.12 }); manHead(S, { c: '#a8825e', eye: '#80ffd0', hairL: 0.9, hair: '#2c2018', beard: 0.5 });
    // his hundred eyes, in rows he can be lulled by: arms, breast, thighs, back
    const put = (b, x, y, z, s, row) => { S.ball(b, [x, y, z], [s, s * 0.82, s * 0.62], S.c('#eafff4'), { rows: 5, cols: 7, g: 0.5, w: row }); S.ball(b, [x * 1.02, y, z * 1.12 + Math.sign(z) * 0.02], [s * 0.52, s * 0.52, s * 0.42], S.c('#30ffb0'), { rows: 5, cols: 7, g: 2.6, w: row }); eye.push([b, x, y, z, row]); };
    for (let i = 0; i < 8; i++) { const t = i / 7; both((s, n) => { put(t < 0.5 ? 'arm' + n : 'fore' + n, s * (1.5 + t * 0.4) * 1.12, lerp(7.9, 4.9, t), -0.42 + t * 0.12, 0.2, s < 0 ? 1 : 2); }); } for (let r = 0; r < 4; r++) for (let i = -2; i <= 2; i++) put(r < 2 ? 'chest' : 'spine', i * 0.42 * (1 - r * 0.07), 7.95 - r * 0.62, -0.92 + Math.abs(i) * 0.12 + r * 0.05, 0.19, 3);
    for (let r = 0; r < 4; r++) for (let i = -2; i <= 2; i++) put(r < 2 ? 'chest' : 'spine', i * 0.44, 7.95 - r * 0.62, 0.84 - Math.abs(i) * 0.1, 0.19, 4); for (let i = 0; i < 4; i++) both((s, n) => put('thigh' + n, s * 0.72 * 1.1, 4.5 - i * 0.5, -0.6, 0.17, 3));
    S.loft([[0, 5.2, 0, 1.12, 0.82, 'hips', S.c('#d8a050')], [0, 4.2, 0, 1.3, 0.95, 'hips', S.c('#c08838')], [0, 3.3, 0, 1.4, 1.05, 'hips', S.c('#8a5a24')]], { sides: 16, seg: 2, up: [0, 0, -1], cap0: 0, cap1: 0, f: (u, a) => 1 + 0.06 * Math.sin(a * 9) });
    return { rig: 'biped', eyes: eye, heads: [['head', 'jaw']], weak: { last: ['neck', 0, 0.1, 0.5, 0.9] }, H: 10.4 };
  },
  medusa(S) {
    const sc = scales(S, '#3a6a4a', '#d8b850', 26), sk = '#8fb08a'; twoLegs(S, { c: sk, c2: '#3a6a4a', arm: 0.86, wide: 0.86, mus: 0.35, leg: 0.95, claws: 1, fur: sc }); manHead(S, { c: sk, eye: '#c8ff40', eg: 1.2, ew: 1, maw: '#ff3020', mg: 1.6, k: 1.12 });
    both(s => { S.ball('chest', [s * 0.42, 7.5, -0.68], [0.4, 0.38, 0.34], S.c('#d8b050')); S.spike('head', [0.17 * s, 9.2, -0.72], [0.3 * s, 9.75, -0.95], 0.07, S.c(BONE), { sides: 4 }); S.spike('head', [0.12 * s, 9.2, -0.74], [0.13 * s, 8.8, -0.82], 0.05, S.c(BONE), { sides: 4 }); });
    S.loft([[0, 5.7, 0, 0.84, 0.66, 'hips', S.c('#e0b850')], [0, 4.6, 0, 1.02, 0.8, 'hips', S.c('#3a6a4a')], [0, 3.0, 0, 1.2, 0.95, 'hips', S.c('#2c5038')], [0, 1.7, 0, 1.4, 1.1, 'hips', S.c('#1c3424')]], { sides: 18, seg: 4, up: [0, 0, -1], cap0: 0, cap1: 0, paint: sc, f: (u, a) => 1 + 0.05 * Math.sin(a * 11) * u });
    const chains = {}; for (let i = 0; i < 13; i++) { const a = (i / 12 - 0.5) * 4.6, ax = Math.sin(a), az = -Math.cos(a) * 0.6, base = [ax * 0.42, 10.05 + 0.18 * Math.cos(a * 1.4), -0.05 + az * 0.4], nm = 'sn' + i, B = []; for (let k = 0; k < 4; k++) { const t = k / 3; B.push(S.bone(nm + '_' + k, k ? nm + '_' + (k - 1) : 'head', base[0] + ax * t * 1.25, base[1] + (0.55 + 0.4 * Math.cos(a)) * Math.sin(t * 2.0) * 1.05, base[2] + az * t * 0.9 + 0.12 * t)); }
      const at = k => { const b = S.bones[S.at[nm + '_' + k]]; return [b.x, b.y, b.z]; }; S.loft([0, 1, 2, 3].map(k => [...at(k), 0.15 - k * 0.02, 0.15 - k * 0.02, nm + '_' + k, S.c('#4a7a3c')]), { sides: 7, seg: 2, paint: scales(S, '#3c6a34', '#d8d060', 14) }); const h = at(3), d = [ax, 0.15, az - 0.3], hp = [h[0] + d[0] * 0.18, h[1] + 0.02, h[2] + d[2] * 0.18]; S.ball(nm + '_3', hp, [0.2, 0.14, 0.24], S.c('#5c8c44'), { rot: [0, -a, 0] }); for (const s of [-1, 1]) S.ball(nm + '_3', [hp[0] + Math.cos(a) * 0.11 * s, hp[1] + 0.07, hp[2] - 0.1 + Math.sin(a) * 0.1 * s], [0.045, 0.045, 0.045], S.c('#ffe040'), { g: 3, rows: 4, cols: 5 }); chains['sn' + i] = B; }
    both((s, n) => wing(S, s, n, 'chest', [s * 0.45, 7.9, 0.5], 5.4, { c: '#b8862c', c2: '#f4dc90', th: 1.1 }));
    return { rig: 'biped', wings: 1, hair: chains, heads: [['head', 'jaw']], weak: { neck: ['neck', 0, 0, 0, 0.9], eyes: ['head', 0, 0.7, -0.6, 0.6] }, H: 11.2 };
  },
  talos(S) {
    const B = S.c('#c8802c'), D = S.c('#5a3014'), V = S.c('#ff9a30'); const plate = (u, a, x, y, z) => { const seam = Math.min(Math.abs((y * 1.35) % 1 - 0.5), Math.abs(((x + z) * 0.9 + 50) % 1 - 0.5)); return seam < 0.035 ? { c: D, k: 0.6 } : { c: S.mix(B, S.c('#6fae8c'), clamp(noise(x * 1.3, y * 1.3, z * 1.3) * 2.4 - 1.35)), k: 1.1 }; };
    twoLegs(S, { c: '#c8802c', c2: '#b4702a', arm: 1.35, wide: 1.3, leg: 1.4, paint: plate }); manHead(S, { c: '#c8802c', eye: '#ffe080', eg: 3.8, paint: plate, maw: '#ffb040', mg: 2.4, k: 1.1 });
    S.loft([[0, 9.7, 0.0, 0.62, 0.72, 'head', B], [0, 10.35, 0.05, 0.56, 0.66, 'head', B], [0, 10.75, 0.08, 0.2, 0.25, 'head', B]], { sides: 12, seg: 3, up: [0, 0, -1], paint: plate }); for (let i = 0; i < 12; i++) { const t = i / 11, z = lerp(-0.75, 1.3, t); S.spike('head', [0, 10.55 - t * t * 1.1, z * 0.62], [0, 11.65 - t * t * 1.7, z], 0.15, S.c('#e0a040'), { sides: 4, flat: 0.5, tip: S.c('#ffd070') }); }
    // the one vein, from the neck down to the nail in the right ankle
    S.loft([[0.42, 8.6, -0.5, 0.09, 0.09, 'chest', V, 2.4], [0.72, 7.4, -0.98, 0.1, 0.1, 'chest', V, 2.4], [0.5, 6.0, -0.86, 0.1, 0.1, 'spine', V, 2.4], [0.9, 4.7, -0.78, 0.1, 0.1, 'thighR', V, 2.4], [1.12, 3.2, -0.66, 0.1, 0.1, 'thighR', V, 2.4], [1.12, 2.2, -0.62, 0.1, 0.1, 'shinR', V, 2.4], [1.18, 0.75, -0.36, 0.12, 0.12, 'footR', V, 3]], { sides: 7, seg: 3, up: [1, 0, 0] });
    S.ball('footR', [1.5, 0.75, 0.05], [0.3, 0.3, 0.3], S.c('#fff0c0'), { g: 1.2, w: 1 }); S.spike('footR', [1.4, 0.75, 0.05], [2.05, 0.78, 0.05], 0.17, S.c('#ffe0a0'), { g: 1, w: 1, sides: 6 }); both((s, n) => { for (let i = 0; i < 5; i++) S.ball('chest', [s * (0.5 + 0.2 * i) * 1.2, 8.3 - i * 0.05, -0.55 - 0.05 * i], [0.07, 0.07, 0.07], S.c('#ffd880'), { rows: 4, cols: 5 }); S.loft([[s * 2.28, 5.6, 0, 0.52, 0.52, 'fore' + n, B], [s * 2.26, 5.0, 0, 0.44, 0.44, 'fore' + n, B]], { sides: 10, up: [0, 0, -1], paint: plate }); });
    return { rig: 'biped', heads: [['head', 'jaw']], weak: { nail: ['footR', 0.75, 0.35, 0, 1.0] }, H: 11.6 };
  },
  minotaur(S) {
    const fur = (u, a, x, y, z) => ({ c: S.mix(S.c('#3c241a'), S.c('#6e4630'), noise(x * 5, y * 1.6, z * 5)) }); twoLegs(S, { c: '#8a5c40', c2: '#4a2e20', arm: 1.3, wide: 1.22, leg: 1.12, hoof: 1, fur }); bullHead(S, 'head', 'jaw', [0, 9.35, -0.15], 0.98, { c: '#4a2c1e', c2: '#8a6450', eye: '#ff3a18' });
    for (let i = 0; i < 44; i++) { const a = i / 44 * TAU, x = Math.cos(a) * 0.72, z = Math.sin(a) * 0.55; S.spike('chest', [x, 8.6, z], [x * 1.9, 7.75 - S.r() * 0.5, z * 1.9], 0.2, S.c('#2c1a12'), { sides: 4, n: 2, tip: S.c('#7a4a30') }); }
    S.loft([[0, 5.4, 0, 1.12, 0.86, 'hips', S.c('#b02c1c')], [0, 4.4, 0, 1.24, 0.95, 'hips', S.c('#8a2014')], [0, 3.6, 0, 1.2, 0.95, 'hips', S.c('#5a140c')]], { sides: 14, seg: 2, up: [0, 0, -1], cap0: 0, cap1: 0, f: (u, a) => 1 + 0.07 * Math.sin(a * 8) });
    const X = 1.74 * 1.22, br = S.c('#d89a40'); S.loft([[X, 4.35, 2.0, 0.11, 0.11, 'handR', S.c('#5a3a22')], [X, 4.35, 0, 0.12, 0.12, 'handR', S.c('#6a4628')], [X, 4.35, -3.6, 0.12, 0.12, 'handR', S.c('#5a3a22')]], { sides: 7, seg: 3 }); for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const a = (i / 8 - 0.5) * 1.7; S.spike('handR', [X, 4.35 + s * 0.1, -3.1], [X, 4.35 + s * 1.55 * Math.cos(a), -3.1 + Math.sin(a) * 1.55], 0.32, br, { sides: 4, flat: 0.35, n: 2, tip: S.c('#ffe8b0'), g: 0.35, gt: 1, pow: 0.3 }); }
    return { rig: 'biped', prop: 'axe', heads: [['head', 'jaw']], weak: { heart: ['chest', 0, 0.55, -0.85, 1.1] }, H: 10.9 };
  },
  polyphemus(S) {
    twoLegs(S, { c: '#b08a68', c2: '#a07a58', arm: 1.32, wide: 1.36, leg: 1.36, belly: 0.9, mus: 0.8 }); manHead(S, { c: '#b89070', one: 1, k: 1.34, hairL: 1.25, hair: '#3a2a1e', beard: 1.15, beardC: '#4a3628' });
    for (let i = 0; i < 40; i++) { const a = i / 40 * TAU; S.spike('hips', [Math.cos(a) * 1.3, 5.2, Math.sin(a) * 0.98], [Math.cos(a) * 1.7, 3.3 - S.r() * 0.7, Math.sin(a) * 1.35], 0.32, S.c(i % 3 ? '#d8ccb4' : '#8a7a64'), { sides: 4, n: 2 }); }
    const X = 1.74 * 1.36, w = S.c('#6a4a2c'); S.loft([[X, 4.35, 1.3, 0.16, 0.16, 'handR', w], [X, 4.35, -1.5, 0.24, 0.24, 'handR', w], [X, 4.35, -3.4, 0.42, 0.42, 'handR', w], [X, 4.35, -4.6, 0.5, 0.5, 'handR', w]], { sides: 9, seg: 3, f: (u, a) => 1 + 0.14 * Math.sin(a * 3 + u * 22) }); for (let i = 0; i < 7; i++) { const a = i * 2.4; S.spike('handR', [X + Math.cos(a) * 0.35, 4.35 + Math.sin(a) * 0.35, -2.8 - i * 0.25], [X + Math.cos(a) * 0.95, 4.35 + Math.sin(a) * 0.95, -3.1 - i * 0.25], 0.12, w, { sides: 4 }); }
    return { rig: 'biped', prop: 'club', heads: [['head', 'jaw']], weak: { eye: ['head', 0, 1.25, -0.8, 1.0] }, H: 11 };
  },
  cronus(S) { return MAKE.kronos(S); },
  kronos(S) {
    const st = (u, a, x, y, z, c) => { const g = crack(x + 3, y, z, 1.5); return g > 0 ? { c: S.c('#ffb050'), g: 2.0 * g } : null; }; twoLegs(S, { c: '#5a4c56', c2: '#43384a', arm: 1.24, wide: 1.24, leg: 1.22, paint: st }); manHead(S, { c: '#6a5a60', eye: '#ffe8a0', eg: 4, maw: '#ff9a30', mg: 2.6, hairL: 1.6, hair: '#cfc4b8', beard: 2.2, beardC: '#e0d6c8', k: 1.16 });
    for (let i = 0; i < 11; i++) { const a = i / 11 * TAU; S.spike('head', [Math.sin(a) * 0.55, 10.25, -Math.cos(a) * 0.6 - 0.1], [Math.sin(a) * 0.85, 11.25 + 0.5 * Math.cos(a), -Math.cos(a) * 0.9 - 0.1], 0.13, S.c('#c89838'), { sides: 4, tip: S.c('#ffe090'), g: 1.2, gt: 1 }); } S.loft([[0, 10.15, -0.1, 0.6, 0.66, 'head', S.c('#c89838')], [0, 10.4, -0.1, 0.63, 0.69, 'head', S.c('#e8b850')]], { sides: 14, seg: 1, up: [0, 0, -1] });
    S.loft([[0, 5.7, 0, 1.12, 0.84, 'hips', S.c('#d0a040')], [0, 4.6, 0, 1.4, 1.1, 'hips', S.c('#3a2440')], [0, 2.8, 0.1, 1.75, 1.45, 'hips', S.c('#2a1830')], [0, 1.0, 0.25, 2.2, 1.95, 'hips', S.c('#180c1c')]], { sides: 20, seg: 4, up: [0, 0, -1], cap0: 0, cap1: 0, f: (u, a) => 1 + 0.09 * Math.sin(a * 10) * (0.3 + u), paint: (u, a, x, y, z) => { const s = h3(Math.floor(x * 5), Math.floor(y * 5), Math.floor(z * 5)); return s > 0.965 ? { c: S.c('#e8f0ff'), g: 2.4 } : null; } });
    const R = [], cp = S.c('#241430'); for (let i = 0; i <= 8; i++) { const t = i / 8, row = []; for (let j = 0; j <= 10; j++) { const u = j / 10 - 0.5; row.push([u * (3.0 + t * 3.2), lerp(8.35, 0.7, t), 0.7 + t * 2.4 + Math.cos(u * 14) * 0.18 * t, t < 0.4 ? 'chest' : 'hips']); } R.push(row); } S.sheet(R, cp, { col: (u, v) => S.mix(cp, S.c('#6a3a70'), Math.abs(Math.sin(v * 22)) * 0.4 + (u > 0.94 ? 0.5 : 0)) });
    const X = 1.74 * 1.24, ad = S.c('#dfe8f4'); S.loft([[X, 4.35, 1.8, 0.12, 0.12, 'handR', S.c('#6a4a2a')], [X, 4.35, -2.6, 0.13, 0.13, 'handR', S.c('#6a4a2a')]], { sides: 7, seg: 2 }); const K = []; for (let i = 0; i <= 9; i++) { const a = -0.2 + i / 9 * 3.6; K.push([X, 4.35 + 2.05 - Math.cos(a) * 2.05, -2.7 - Math.sin(a) * 2.35, 0.05, 0.42 * Math.pow(1 - i / 9.6, 0.6), 'handR', ad, 0.55]); } S.loft(K, { sides: 7, seg: 2, up: [0, 1, 0] });
    return { rig: 'biped', prop: 'sickle', heads: [['head', 'jaw']], weak: { heart: ['chest', 0, 0.45, -1.0, 1.1], maw: ['head', 0, 0.2, -0.6, 0.8] }, H: 11.8 };
  },
  typhon(S) {
    const sk = (u, a, x, y, z) => { const g = crack(x, y + 5, z, 1.4); return g > 0 ? { c: S.c('#ff6a1c'), g: 2.2 * g } : { k: 0.9 + 0.2 * Math.sin(y * 16) }; }; twoLegs(S, { c: '#54403a', c2: '#3c3430', arm: 1.4, wide: 1.36, legs: false, claws: 1, paint: sk }); manHead(S, { c: '#5c443c', eye: '#ff5018', eg: 4.4, maw: '#ff8020', mg: 3, hairL: 1.8, hair: '#1a1212', beard: 1.3, beardC: '#1a1212', k: 1.2 });
    const chains = {}, heads = [['head', 'jaw']]; both((s, n) => { const B = []; for (let i = 0; i < 13; i++) B.push(S.bone('leg' + n + i, null, s * (0.6 + i * 0.35), Math.max(0.6, 4.9 - i * 0.55), 0.2 + i * 0.7)); chains['leg' + n] = B; S.loft(B.map((b, i) => { const q = S.bones[S.at[b]], t = i / 12, r = lerp(1.05, 0.34, t); return [q.x, q.y, q.z, r, r * 0.95, b, S.c('#3c5a3c')]; }), { sides: 13, seg: 3, paint: scales(S, '#2e4a34', '#a8b458', 34, '#b8a870') }); S.bone('lh' + n, 'leg' + n + 12, s * 4.8, 0.6, 8.7); S.bone('lj' + n, 'lh' + n, s * 4.8, 0.5, 8.8); snakeHead(S, 'lh' + n, 'lj' + n, [s * 4.8, 0.6, 8.7], 0.85, { c: '#2e4a34', c2: '#6a7a3c', back: 1, eye: '#ff6020' }); });
    // the snakes' heads that rise from his shoulders
    for (let i = 0; i < 6; i++) { const s = i % 2 ? 1 : -1, r = i >> 1, B = [], bx = s * (0.75 + r * 0.42), ax = s * (0.35 + r * 0.55), nm = 'sh' + i; for (let k = 0; k < 6; k++) B.push(S.bone(nm + '_' + k, k ? nm + '_' + (k - 1) : 'chest', bx + ax * k * 0.42, 8.2 + k * (0.62 - r * 0.1), 0.35 + 0.1 * r - k * 0.1)); const at = k => { const b = S.bones[S.at[nm + '_' + k]]; return [b.x, b.y, b.z]; }; S.loft(B.map((b, k) => [...at(k), 0.42 - k * 0.035, 0.42 - k * 0.035, b, S.c('#3c5a3c')]), { sides: 9, seg: 2, up: [0, 0, -1], paint: scales(S, '#34503a', '#b4a850', 16) }); const h = at(5); S.bone(nm + 'h', nm + '_5', h[0], h[1] + 0.1, h[2]); S.bone(nm + 'j', nm + 'h', h[0], h[1], h[2] - 0.1); snakeHead(S, nm + 'h', nm + 'j', [h[0], h[1] + 0.1, h[2]], 0.78, { c: '#3a5a3c', c2: '#7a8a44', horn: 1, eye: '#ff7020' }); heads.push([nm + 'h', nm + 'j', nm + '_1']); chains[nm] = B; }
    both((s, n) => wing(S, s, n, 'chest', [s * 0.6, 7.9, 0.75], 9.5, { c: '#2a1c1c', c2: '#6a2a1c', th: 1.9, skin: 1 }));
    return { rig: 'biped', wings: 1, legChains: ['legL', 'legR'], chains, heads, weak: { heart: ['chest', 0, 0.5, -1.05, 1.2] }, H: 13 };
  },
  python(S) {
    const n = 26, len = 34, B = chain(S, 's', n, len); longBody(S, B, len, t => 0.25 + 1.0 * Math.pow(Math.sin(Math.min(1, t * 1.06 + 0.1) * Math.PI), 0.6) * (t > 0.9 ? 1 - (t - 0.9) * 6 : 1), { c: '#2c5a40', paint: scales(S, '#1e4632', '#c8b04a', 70, '#d8c890'), sides: 14, f: (u, a) => 1 + (Math.sin(a) > 0.85 ? 0.1 * Math.abs(Math.sin(u * 110)) : 0) });
    for (let i = 0; i < 40; i++) { const t = i / 39 * 0.82, k = Math.min(n - 1, Math.round(t * (n - 1))), z = t * len; S.spike('s' + k, [0, 0.9, z], [0, 1.75 - t * 0.5, z + 0.75], 0.17, S.c('#173626'), { sides: 4, flat: 0.5, tip: S.c('#c8b04a') }); }
    S.bone('head', 's0', 0, 0.1, -0.2); S.bone('jaw', 'head', 0, -0.1, -0.3); snakeHead(S, 'head', 'jaw', [0, 0.1, -0.2], 1.75, { c: '#2a5c40', c2: '#5a8a48', horn: 1, eye: '#ffe040' });
    return { rig: 'serpent', chains: { body: B }, len, heads: [['head', 'jaw']], weak: { throat: ['s2', 0, 0, 0, 1.4], mid: ['s9', 0, 0, 0, 1.6], low: ['s16', 0, 0, 0, 1.5] }, H: 3 };
  },
  aresdragon(S) {
    const n = 24, len = 30, B = chain(S, 's', n, len); longBody(S, B, len, t => 0.3 + 1.05 * Math.pow(Math.sin(Math.min(1, t * 1.05 + 0.12) * Math.PI), 0.55) * (t > 0.88 ? 1 - (t - 0.88) * 6 : 1), { c: '#6a2432', paint: scales(S, '#4a1622', '#e0a040', 58, '#d8b070'), sides: 14 });
    for (let i = 0; i < 34; i++) { const t = i / 33 * 0.8, k = Math.min(n - 1, Math.round(t * (n - 1))), z = t * len; S.spike('s' + k, [0, 0.95, z], [0, 2.4 - t * 0.9, z + 0.6], 0.24, S.c('#7a1c1c'), { sides: 4, flat: 0.45, tip: S.c('#ffb040'), g: 0.7, gt: 1, w: 1 }); }
    S.bone('head', 's0', 0, 0.1, -0.2); S.bone('jaw', 'head', 0, -0.1, -0.3); snakeHead(S, 'head', 'jaw', [0, 0.1, -0.2], 1.8, { c: '#5a1c28', c2: '#a04838', horn: 1, eye: '#ff4020' }); for (let r = 0; r < 3; r++) teeth(S, 'head', -1.1, -2.3, 0.62 - r * 0.12, 0.34 - r * 0.08, -0.05, 0.42, 5, -1, S.c(BONE), 0.07);
    for (let i = 0; i < 9; i++) { const a = (i / 8 - 0.5) * 2.6; S.spike('head', [Math.sin(a) * 0.7, 0.35 + Math.cos(a) * 0.35, 0.1], [Math.sin(a) * 1.7, 0.6 + Math.cos(a) * 1.9, 0.95], 0.2, S.c('#e0a030'), { sides: 4, flat: 0.5, g: 0.6, gt: 1, tip: S.c('#ffe080') }); }
    return { rig: 'serpent', chains: { body: B }, len, heads: [['head', 'jaw']], weak: { spine: ['s6', 0, 1.0, 0, 1.6], maw: ['head', 0, -0.1, -1.6, 1.6] }, H: 3 };
  },
  cetus(S) {
    const n = 18, len = 27, B = chain(S, 's', n, len); longBody(S, B, len, t => 0.4 + 2.0 * Math.pow(Math.sin(Math.min(1, t * 0.95 + 0.16) * Math.PI), 0.75), { c: '#26505c', oval: 1.05, sides: 16, paint: (u, a, x, y, z) => { const top = Math.sin(a), sp = noise(x * 1.4, y * 1.4, z * 1.1); return { c: top < -0.35 ? S.c('#d0dcc8') : S.mix(S.c('#1c4450'), S.c('#4c94a0'), sp > 0.62 ? 0.9 : 0.1), k: top < -0.35 ? 0.92 + 0.12 * Math.sin(a * 26) : 1 }; } });
    for (let i = 0; i < 26; i++) { const t = i / 25 * 0.85 + 0.05, k = Math.min(n - 1, Math.round(t * (n - 1))), z = t * len, h = 0.4 + 2.0 * Math.pow(Math.sin(Math.min(1, t * 0.95 + 0.16) * Math.PI), 0.75); S.spike('s' + k, [0, h * 0.95, z], [0, h + 1.5 * Math.sin(t * 2.8) + 0.4, z + 0.8], 0.34, S.c('#17363e'), { sides: 4, flat: 0.35, tip: S.c('#7ce0d0'), g: 0.7, gt: 1 }); }
    S.bone('head', 's0', 0, 0.2, -0.3); S.bone('jaw', 'head', 0, -0.35, -0.5); const c = S.c('#2a5a66'), k2 = S.c('#4c94a0'); S.loft([[0, 0.1, 0.5, 1.0, 1.0, 'head', c], [0, 0.35, -0.9, 1.25, 1.0, 'head', c], [0, 0.2, -2.4, 0.85, 0.6, 'head', k2], [0, 0.15, -3.9, 0.62, 0.42, 'head', k2]], { sides: 13, seg: 4 }); S.ball('jaw', [0, -0.35, -2.0], [0.62, 0.12, 1.4], S.c('#ff5a28'), { g: 1.7 }); S.loft([[0, -0.3, -0.2, 1.0, 0.55, 'head', c], [0, -0.65, -1.6, 0.85, 0.34, 'jaw', c], [0, -0.62, -3.6, 0.5, 0.22, 'jaw', k2]], { sides: 11, seg: 3 });
    teeth(S, 'head', -1.3, -3.7, 0.85, 0.45, -0.05, 0.55, 9, -1, S.c(BONE), 0.11); teeth(S, 'jaw', -1.4, -3.4, 0.72, 0.38, -0.5, 0.5, 8, 1, S.c(BONE), 0.1); both((s, m) => { S.ball('head', [0.82 * s, 0.85, -1.35], [0.27, 0.24, 0.32], S.c('#c0ffe0'), { g: 3.4 }); S.ball('head', [0.8 * s, 1.1, -1.3], [0.36, 0.17, 0.5], c); for (let i = 0; i < 6; i++) S.spike('head', [0.95 * s, 0.4 - i * 0.12, 0.2], [2.3 * s, 1.4 - i * 0.5, 1.5], 0.16, S.c('#3a7a84'), { sides: 4, flat: 0.6, tip: S.c('#8ff0e0'), g: 0.5, gt: 1 });
      S.bone('fl' + m, 's4', 1.6 * s, -0.7, 6.4); const R = []; for (let i = 0; i <= 3; i++) { const row = []; for (let j = 0; j <= 5; j++) { const v = j / 5; row.push([s * (1.4 + v * 4.6), -0.7 - v * 1.3 + (i % 2) * 0.05, 5.6 + v * 2.2 + i * 0.75 * (1 - v * 0.75), 'fl' + m]); } R.push(row); } S.sheet(R, S.c('#3a7a84'), { col: (u, v) => S.mix(S.c('#1c4450'), S.c('#7cd0c8'), v) }); });
    both(s => { const R = []; for (let i = 0; i <= 3; i++) { const row = []; for (let j = 0; j <= 5; j++) { const v = j / 5; row.push([s * v * 4.2, 0.1, len - 0.6 + i * 0.9 * (1 - v * 0.55) + v * 1.7, 's' + (n - 1)]); } R.push(row); } S.sheet(R, c, { col: (u, v) => S.mix(S.c('#1c4450'), S.c('#7cd0c8'), v) }); });
    S.ball('s3', [1.6, 0.3, 4.6], [0.7, 0.9, 0.9], S.c('#ffb060'), { g: 0.3, w: 1 });
    return { rig: 'serpent', fat: 1, chains: { body: B }, len, heads: [['head', 'jaw']], weak: { shoulder: ['s3', 1.7, 0.3, 0, 1.6] }, H: 4 };
  },
  hydra(S) {
    const g = '#3a4a2c', pt = scales(S, '#2c3a24', '#b0a040', 30, '#c0b080'), N = 9, heads = [], chains = {}, stump = []; S.bone('hip', null, 0, 2.4, 0); const nT = 12, T = []; for (let i = 0; i < nT; i++) T.push(S.bone('tl' + i, null, 0, Math.max(0.5, 2.2 - i * 0.25), 2.6 + i * 1.0)); chains.tail = T;
    S.loft([[0, 3.2, -3.2, 1.2, 1.1, 'hip', S.c(g)], [0, 2.9, -2.2, 2.2, 1.9, 'hip', S.c(g)], [0, 2.4, 0, 2.6, 2.1, 'hip', S.c(g)], [0, 2.1, 2.2, 1.8, 1.6, 'hip', S.c(g)], [0, 1.9, 3.2, 1.3, 1.2, 'hip', S.c(g)]], { sides: 18, seg: 5, paint: pt }); S.loft(T.map((b, i) => { const q = S.bones[S.at[b]], r = lerp(1.4, 0.15, Math.pow(i / 11, 0.8)); return [0, q.y, q.z, r, r, b, S.c(g)]; }), { sides: 11, seg: 3, paint: scales(S, '#2c3a24', '#b0a040', 26, '#c0b080') });
    both((s, n) => { for (const [k, z] of [['f', -1.7], ['h', 1.4]]) { S.bone(k + 'a' + n, 'hip', s * 2.0, 2.2, z); S.bone(k + 'b' + n, k + 'a' + n, s * 3.0, 1.7, z + 0.1); S.bone(k + 'c' + n, k + 'b' + n, s * 3.15, 0.35, z - 0.1); S.loft([[s * 1.8, 2.3, z, 0.95, 0.95, k + 'a' + n, S.c(g)], [s * 2.95, 1.8, z + 0.1, 0.62, 0.6, k + 'b' + n, S.c(g)], [s * 3.15, 0.5, z - 0.05, 0.42, 0.44, k + 'c' + n, S.c(g)]], { sides: 10, seg: 3, up: [0, 0, -1], paint: pt }); S.ball(k + 'c' + n, [s * 3.2, 0.25, z - 0.35], [0.6, 0.28, 0.8], S.c(g)); for (let i = -1; i <= 1; i++) S.spike(k + 'c' + n, [s * 3.2 + i * 0.32, 0.28, z - 0.95], [s * 3.2 + i * 0.4, 0, z - 1.65], 0.12, S.c(BONE), { sides: 4 }); } });
    // nine necks, fanned; the middle one is the one that does not die, and is gold
    for (let i = 0; i < N; i++) { const a = (i - 4) / 4, gold = i === 4, B = [], nm = 'n' + i, bx = a * 1.7, bz = -2.6 + Math.abs(a) * 0.9 + (i % 2) * 0.35; for (let k = 0; k < 7; k++) { const t = k / 6; B.push(S.bone(nm + '_' + k, null, bx + a * t * 4.2, 3.2 + t * (7.2 - Math.abs(a) * 2.6), bz - t * 1.2)); } const at = k => { const b = S.bones[S.at[nm + '_' + k]]; return [b.x, b.y, b.z]; }; const c = gold ? '#8a7430' : g;
      S.loft(B.map((b, k) => [...at(k), 0.78 - k * 0.05, 0.78 - k * 0.05, b, S.c(c)]), { sides: 11, seg: 3, up: [0, 0, -1], paint: scales(S, gold ? '#6a5820' : '#2c3a24', gold ? '#ffe080' : '#b0a040', 22, '#c0b080') }); const h = at(6); S.bone('h' + i, nm + '_6', h[0], h[1] + 0.1, h[2]); S.bone('j' + i, 'h' + i, h[0], h[1] - 0.05, h[2] - 0.1); snakeHead(S, 'h' + i, 'j' + i, [h[0], h[1] + 0.1, h[2]], 1.25, { c: gold ? '#a08838' : '#34462a', c2: gold ? '#ffd870' : '#6a7a3c', horn: 1, eye: gold ? '#ffffff' : '#ffc030' });
      for (let k = 1; k < 6; k++) { const p = at(k); S.spike(B[k], [p[0], p[1], p[2] + 0.55], [p[0], p[1] + 0.7, p[2] + 1.35], 0.18, S.c('#1c2816'), { sides: 4, flat: 0.5, tip: S.c('#c8b040') }); } heads.push(['h' + i, 'j' + i, nm + '_0']); chains[nm] = B; stump.push(nm); }
    return { rig: 'hydra', chains, heads, necks: stump, weak: {}, H: 11 };
  },
  scylla(S) {
    const sk = '#8aa0a4', N = 6, heads = [], chains = {}, stump = []; S.bone('hip', null, 0, 3, 0); S.bone('chestb', 'hip', 0, 6.4, -1.2); S.bone('head', 'chestb', 0, 8.6, -1.6); S.bone('jaw', 'head', 0, 8.6, -1.8);
    S.loft([[0, 0.4, 1.0, 3.8, 3.2, 'hip', S.c('#243238')], [0, 2.4, 0.5, 3.0, 2.6, 'hip', S.c('#2c4048')], [0, 4.4, -0.3, 1.5, 1.2, 'hip', S.c('#4c6a70')], [0, 6.2, -1.0, 1.15, 0.85, 'chestb', S.c(sk)], [0, 7.4, -1.4, 1.35, 0.8, 'chestb', S.c(sk)], [0, 8.3, -1.55, 0.42, 0.42, 'head', S.c(sk)]], { sides: 16, seg: 4, up: [0, 0, -1], f: (u, a) => 1 + (u < 0.45 ? 0.16 * Math.sin(a * 7 + u * 9) : 0) });
    S.ball('head', [0, 9.1, -1.75], [0.6, 0.72, 0.66], S.c(sk)); both(s => { S.ball('head', [0.24 * s, 9.2, -2.3], [0.14, 0.08, 0.08], S.c('#a0ffe0'), { g: 3.6 }); S.ball('chestb', [0.45 * s, 7.0, -2.1], [0.42, 0.4, 0.36], S.c(sk)); }); S.ball('jaw', [0, 8.75, -2.3], [0.22, 0.12, 0.1], S.c('#ff3828'), { g: 1.8 }); for (let i = 0; i < 40; i++) { const a = i / 40 * TAU; if (Math.cos(a) > 0.55) continue; S.spike('head', [Math.sin(a) * 0.55, 9.5, -1.75 - Math.cos(a) * 0.5], [Math.sin(a) * 2.2, 7.0 - S.r() * 1.8, -1.2 - Math.cos(a) * 1.4], 0.2, S.c('#142428'), { sides: 4, n: 4, tip: S.c('#5ab0a0'), bend: [Math.sin(a) * 0.6, 0.3, 0.2] }); }
    for (let i = 0; i < N; i++) { const a = (i - 2.5) / 2.5, B = [], nm = 'n' + i; for (let k = 0; k < 8; k++) { const t = k / 7; B.push(S.bone(nm + '_' + k, null, a * 2.2 + a * t * 5.0, 2.6 + Math.sin(t * 2.2) * 4.0 + (i % 2) * t * 1.6, -0.8 - t * 5.2)); } const at = k => { const b = S.bones[S.at[nm + '_' + k]]; return [b.x, b.y, b.z]; }; S.loft(B.map((b, k) => [...at(k), 0.72 - k * 0.03, 0.72 - k * 0.03, b, S.c('#3c5c64')]), { sides: 11, seg: 3, paint: scales(S, '#22383e', '#7ab8b0', 24, '#b8c8b8') }); const h = at(7); S.bone('h' + i, nm + '_7', h[0], h[1], h[2]); S.bone('j' + i, 'h' + i, h[0], h[1] - 0.2, h[2] - 0.15); beastHead(S, 'h' + i, 'j' + i, h, 1.5, { c: '#3a5a62', c2: '#7aa8a8', long: 1.5, eye: '#ff6a30', ears: 'dog', rows3: 1 }); heads.push(['h' + i, 'j' + i, nm + '_0']); chains[nm] = B; stump.push(nm); }
    return { rig: 'hydra', still: 1, chains, heads, necks: stump, weak: {}, H: 10 };
  } };

export { sculptor, skin, both };
export const BODY_IDS = Object.keys(MAKE);
export function makeBody(THREE, id, q = 1) {
  const S = sculptor(THREE, q), D = MAKE[id](S), K = skin(THREE), B = S.build(K.m); return { id, ...D, ...B, U: K.U, mat: K.m, dispose() { B.mesh.geometry.dispose(); K.m.dispose(); B.mesh.skeleton.dispose(); } };
}
