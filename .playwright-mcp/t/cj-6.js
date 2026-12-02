async (page) => {
  const D = '/private/tmp/claude-501/-Users-andres-Desktop-Coding-Icarus/3f63a95c-b4e2-4aea-b1e2-cbd24635cda4/scratchpad/conj/s6/', tag = (page.viewportSize().width < 900 ? 'ph-' : 'dk-');
  const out = {}, errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 240)));
  await page.evaluate(async () => { const I = window.__icarus; I.setStorm?.(0); I.setDay?.(0.4); const K = I.GRW.site('knossos'); await I.grwGo({ x: K.x + 330, z: K.z + 160 }, 'human'); I.toHumanTest(); I.player.flame = 1; });
  await page.waitForTimeout(2500);
  const say = t => page.evaluate(t => window.__icarus.conjHear(t.toLowerCase(), t.trim().split(/\s+/).length, t), t);
  const st = () => page.evaluate(() => { const I = window.__icarus, p = I.player, C = I.CONJ; return { flame: +p.flame.toFixed(2), things: C.list.filter(T => T.mode !== 'leave').map(T => `${T.def.name}/${T.def.moves}/${T.mode}/${T.boxes ? T.boxes.length : '-'}/${Math.round(Math.hypot(T.pos.x - p.pos.x, T.pos.z - p.pos.z))}m`), cjBoxes: I.ROCKS.boxes.filter(b => b.cj).length }; });
  const fill = () => page.evaluate(() => { window.__icarus.player.flame = 1; window.__icarus.CONJ.coolT = 0; });
  out.wall = await say('build a wall'); await page.waitForTimeout(2200); out.a = await st();
  out.onWall = await page.evaluate(() => { const I = window.__icarus, T = I.CONJ.list.find(T => T.def.name === 'wall'); if (!T) return null; const g = I.topAt(T.pos.x, T.pos.z, T.pos.y + 20), t = I.terrainAt(T.pos.x, T.pos.z); return { top: +(g - t).toFixed(2) }; });
  await page.evaluate(() => { const I = window.__icarus, T = I.CONJ.list.find(T => T.def.name === 'wall'), p = I.player.pos; window.T.shot(p.x, p.y, p.z, p.x + (p.x - T.pos.x) * 1.4 + 6, p.y + 9, p.z + (p.z - T.pos.z) * 1.4 + 6, T.pos.x, T.pos.y + 3, T.pos.z, 60); });
  await page.waitForTimeout(1500); await page.screenshot({ path: D + tag + '1-wall.png' }); await page.evaluate(() => window.T.free());
  await fill(); out.bridge = await say('make me a bridge'); await page.waitForTimeout(2200); await fill(); out.tower = await say('build a tower'); await page.waitForTimeout(2600); out.b = await st();
  await page.evaluate(() => { const I = window.__icarus, p = I.player.pos; window.T.shot(p.x, p.y, p.z, p.x + 30, p.y + 22, p.z + 40, p.x - 10, p.y + 4, p.z - 20, 60); }); await page.waitForTimeout(1500); await page.screenshot({ path: D + tag + '2-bridge-tower.png' }); await page.evaluate(() => window.T.free());
  out.gone = await say('go away'); await page.waitForTimeout(1500); out.c = await st();
  await fill(); out.shield = await say('give me a shield'); await page.waitForTimeout(1500); await fill(); out.spear = await say('give me a spear of fire'); await page.waitForTimeout(1500); out.d = await st();
  await page.evaluate(() => { const I = window.__icarus, p = I.player.pos; window.T.shot(p.x, p.y, p.z, p.x + 3.5, p.y + 2.2, p.z + 3.5, p.x, p.y + 1.1, p.z, 55); }); await page.waitForTimeout(1500); await page.screenshot({ path: D + tag + '3-held.png' }); await page.evaluate(() => window.T.free());
  // something to throw at: the dead, woken here
  await page.evaluate(async () => { const I = window.__icarus; I.zomStart(); const p = I.player; await new Promise(r => setTimeout(r, 5000)); const u = I.ZOM.list[0]; if (u) { p.pos.set(u.x + 40, I.terrainAt(u.x + 40, u.z) + 1, u.z); I.player.flame = 1; } }); await page.waitForTimeout(1500);
  out.throw = await page.evaluate(() => { const I = window.__icarus, Z = I.ZOM, hp0 = Z.list.reduce((a, u) => a + u.hp, 0); I.conjHear('throw it', 2, 'throw it'); I.step(3); const sp = I.CONJ.list.find(T => /spear/.test(T.def.name)); return { n: Z.list.length, hp0, hp1: Z.list.reduce((a, u) => a + u.hp, 0), cool: sp ? +(sp.coolT - I.time || 0).toFixed(1) : null }; });
  await fill(); out.net = await say('give me a net'); await page.waitForTimeout(1500);
  out.netThrow = await page.evaluate(() => { const I = window.__icarus; I.conjHear('net, throw', 2, 'net, throw'); I.step(2); return { held: I.ZOM.list.filter(u => u.holdT > 0).length, of: I.ZOM.list.length }; });
  out.e = await st();
  await page.evaluate(() => { const I = window.__icarus; I.zomEnd?.(false, true); });
  out.errs = errs;
  return JSON.stringify(out);
}
