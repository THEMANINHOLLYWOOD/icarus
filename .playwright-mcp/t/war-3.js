async (page) => {
  const D = '/private/tmp/claude-501/-Users-andres-Desktop-Coding-Icarus/3f63a95c-b4e2-4aea-b1e2-cbd24635cda4/scratchpad/war/s2/', tag = (page.viewportSize().width < 900 ? 'ph-' : 'dk-');
  const errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 240)));
  await page.evaluate(() => window.__icarus.warStart());
  for (let k = 0; k < 400; k++) { const t = await page.evaluate(() => window.__icarus.WAR.t); if (t >= 26.5) break; await page.waitForTimeout(250); }
  await page.screenshot({ path: D + tag + 'crete-fire.png' });
  const fires = await page.evaluate(() => { const I = window.__icarus; I.warSkip(); return I.BLAZE ? I.BLAZE.fires?.length ?? null : null; });
  return JSON.stringify({ fires, errs });
}
