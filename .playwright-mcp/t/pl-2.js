async (page) => {
  const D = '/private/tmp/claude-501/-Users-andres-Desktop-Coding-Icarus/3f63a95c-b4e2-4aea-b1e2-cbd24635cda4/scratchpad/kno/pl/', tag = (page.viewportSize().width < 900 ? 'ph-' : 'dk-');
  const errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 300)));
  await page.evaluate(() => { const I = window.__icarus; I.setStorm?.(0); I.setDay?.(0.36); });
  const go = (id) => page.evaluate(async (id) => { const I = window.__icarus, S = I.GRW.site(id); await I.grwGo({ x: S.x, z: S.z }); for (let t = 0; t < 40 && !I.GRS.spots.get(id); t++) await new Promise(r => setTimeout(r, 250)); const sp = I.GRS.spots.get(id); await I.grwGo({ x: sp.x, z: sp.z }); await new Promise(r => setTimeout(r, 2500)); return { x: sp.x, y: sp.y, z: sp.z, ry: sp.ry }; }, id);
  const a = await go('athens');
  await page.evaluate(sp => window.T.shot(sp.x, sp.y + 2, sp.z, sp.x + 260, sp.y + 230, sp.z + 300, sp.x, sp.y - 10, sp.z, 55), a); await page.waitForTimeout(5000); await page.screenshot({ path: D + tag + 'athens-air.png' });
  await page.evaluate(sp => window.T.shot(sp.x, sp.y + 2, sp.z, sp.x + 10, sp.y + 4, sp.z + 40, sp.x, sp.y + 4, sp.z - 8, 65), a); await page.waitForTimeout(3500); await page.screenshot({ path: D + tag + 'athens-hall.png' });
  const k = await go('ikaria');
  await page.evaluate(sp => { const fx = Math.sin(sp.ry), fz = Math.cos(sp.ry); window.T.shot(sp.x, sp.y + 2, sp.z, sp.x + fx * 380 + fz * 120, sp.y - 60, sp.z + fz * 380 - fx * 120, sp.x, sp.y - 40, sp.z, 60); }, k); await page.waitForTimeout(5000); await page.screenshot({ path: D + tag + 'ikaria-sea.png' });
  await page.evaluate(() => window.T.free());
  return JSON.stringify({ a, k, errs });
}
