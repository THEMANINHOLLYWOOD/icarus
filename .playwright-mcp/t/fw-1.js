async (page) => {
  const D = '/private/tmp/claude-501/-Users-andres-Desktop-Coding-Icarus/3f63a95c-b4e2-4aea-b1e2-cbd24635cda4/scratchpad/kno/fw/', tag = (page.viewportSize().width < 900 ? 'ph-' : 'dk-');
  const errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 300)));
  const ids = (process.env.IDS || 'christian,muslim,hindu,buddhist,jewish,sikh,taoist,shinto,jain,zoroastrian,norse,egyptian,aztec,mesopotamian').split(','), out = {};
  for (const id of ids) {
    const r = await page.evaluate(async (id) => { const I = window.__icarus; let B = null;
      for (let k = -3; k <= 3 && !B; k++) for (let j = -3; j <= 3 && !B; j++) for (let i = -3; i <= 3 && !B; i++) { const c = I.czCell(i, j, k); if (c && I.fwOf(c.id)?.id === id) B = c; }
      if (!B) return { none: 1 };
      B.pos = I.COSMOS.pos.clone().set(B.x, B.y, B.z); I.COSMOS.pos.set(B.x, B.y + B.R * 1.3, B.z);
      I.plEnter(B); await new Promise(r => setTimeout(r, 2500)); const A = I.FW.at; if (!A) return { noat: 1, kind: B.kind };
      // stand him a little way off, and look at it from there
      const p = I.player, gx = p.pos.x, gz = p.pos.z; return { kind: B.kind, name: B.name, at: [Math.round(A.lx), Math.round(A.lz), Math.round(A.y)] };
    }, id);
    out[id] = r; if (!r.at) continue;
    await page.evaluate(() => { const I = window.__icarus, G = I.FW.grp; const x = G.position.x, y = G.position.y, z = G.position.z; window.T.shot(x, y + 80, z + 300, x + 55, y + 26, z + 62, x, y + 9, z, 60); });
    await page.waitForTimeout(3500); await page.screenshot({ path: D + tag + id + '.png' });
  }
  await page.evaluate(() => window.T.free());
  return JSON.stringify({ out, errs });
}
