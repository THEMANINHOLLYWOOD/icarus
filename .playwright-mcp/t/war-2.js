async (page) => {
  const D = '/private/tmp/claude-501/-Users-andres-Desktop-Coding-Icarus/3f63a95c-b4e2-4aea-b1e2-cbd24635cda4/scratchpad/war/s2/', tag = (page.viewportSize().width < 900 ? 'ph-' : 'dk-');
  const out = {}, errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 240)));
  const st = () => page.evaluate(() => { const I = window.__icarus, W = I.WAR, p = I.player; return { on: W.on, phase: W.phase, t: +W.t.toFixed(1), red: +W.red.toFixed(2), struck: W.struck, shot: W.ev.shot, hud: !document.querySelector('#hud').classList.contains('hidden'), cap: W.cap?.textContent || '', form: p.form, sp: Math.round(p.speed), flame: +p.flame.toFixed(2), state: typeof I.state === 'function' ? I.state() : I.state, coarse: I.grwCoarse.size }; });
  await page.evaluate(() => window.__icarus.warStart()); out.t0 = await st();
  // a picture in each shot (the clock is the game's own)
  const at = async (t, name) => { let s; for (let k = 0; k < 400; k++) { s = await st(); if (!s.on || s.phase === 'fight' || s.t >= t) break; await page.waitForTimeout(250); } await page.screenshot({ path: D + tag + name + '.png' }); return s; };
  out.s1 = await at(5, '1-mountain'); out.s2 = await at(16, '2-titan'); out.s2b = await at(19.7, '2b-struck'); out.s3 = await at(27, '3-crete'); out.s4 = await at(39, '4-athens'); out.s5 = await at(51, '5-house'); out.s6 = await at(60, '6-bird');
  await page.waitForTimeout(4000); out.handed = await st(); await page.screenshot({ path: D + tag + '7-his.png' });
  // then the rest of the night run fast: the last of them struck, morning, and over
  await page.evaluate(() => { const I = window.__icarus, p = I.player; for (let s = 0; s < 70 && I.WAR.on; s++) { for (let k = 0; k < 6; k++) { if (p.form === 'phoenix') { p.pitch = 0; p.yaw += 0.05; p.pos.y = Math.max(p.pos.y, I.SKY_LIMIT - 600); p.flame = 1; } I.step(10); } } });
  await page.waitForTimeout(1500); out.end = await st(); out.titans = await page.evaluate(() => { const I = window.__icarus; return { story: I.story ? I.story.titans : 'n/a', seen: localStorage.getItem('icarus.war') }; });
  await page.screenshot({ path: D + tag + '8-morning.png' }); out.errs = errs;
  return JSON.stringify(out);
}
