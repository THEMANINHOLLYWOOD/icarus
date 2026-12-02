async (page) => {
  const D = '/private/tmp/claude-501/-Users-andres-Desktop-Coding-Icarus/3f63a95c-b4e2-4aea-b1e2-cbd24635cda4/scratchpad/kno/pl/', tag = (page.viewportSize().width < 900 ? 'ph-' : 'dk-');
  const errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 300)));
  await page.evaluate(() => { const I = window.__icarus; I.setStorm?.(0); I.setDay?.(0.36); });
  const ids = (process.env.IDS || 'phaistos,malia,psychro,idaean,ida,naxos,delos,kalymnos,ikaria').split(','), out = {};
  for (const id of ids) {
    const r = await page.evaluate(async (id) => { const I = window.__icarus, S = I.grSite ? I.grSite(id) : I.GRW.site(id); if (!S) return { none: 1 };
      await I.grwGo({ x: S.x, z: S.z }); for (let t = 0; t < 40 && !I.GRS.spots.get(id); t++) await new Promise(r => setTimeout(r, 250));
      const sp = I.GRS.spots.get(id); if (!sp) return { nospot: 1, has: I.GRS.spots.has(id) };
      await I.grwGo({ x: sp.x, z: sp.z }); await new Promise(r => setTimeout(r, 2500));
      const D = id === 'athens' ? 170 : sp.kind === 'peak' || sp.kind === 'sun' ? 34 : sp.kind === 'fall' ? 130 : 46, H = sp.kind === 'fall' ? 40 : sp.kind === 'citadel' ? 40 : 16;
      const ty = sp.y + (sp.kind === 'fall' ? -10 : 3); let cx, cy, cz;
      for (let k = 0; k < 24; k++) { const a = sp.ry + 0.35 + (k % 2 ? -1 : 1) * Math.ceil(k / 2) * 0.27, x = sp.x + Math.sin(a) * D, z = sp.z + Math.cos(a) * D, y = Math.max(sp.y + H, I.terrainAt(x, z) + 6, I.WATER + 6);
        let clear = true; for (let t = 0.1; t < 0.95; t += 0.05) { const px = x + (sp.x - x) * t, pz = z + (sp.z - z) * t, py = y + (ty - y) * t; if (I.terrainAt(px, pz) > py - 1.5) { clear = false; break; } }
        cx = x; cy = y; cz = z; if (clear) break; }
      window.T.shot(sp.x, sp.y + 2, sp.z, cx, cy, cz, sp.x, ty, sp.z, 60);
      return { x: Math.round(sp.x), z: Math.round(sp.z), y: +sp.y.toFixed(1), d: Math.round(Math.hypot(sp.x - S.x, sp.z - S.z)), kind: sp.kind };
    }, id);
    out[id] = r; if (r.x !== undefined) { await page.waitForTimeout(4500); await page.screenshot({ path: D + tag + id + '.png' }); }
  }
  await page.evaluate(() => window.T.free());
  return JSON.stringify({ out, errs });
}
