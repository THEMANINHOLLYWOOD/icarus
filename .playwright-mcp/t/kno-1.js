async (page) => {
  const D = '/private/tmp/claude-501/-Users-andres-Desktop-Coding-Icarus/3f63a95c-b4e2-4aea-b1e2-cbd24635cda4/scratchpad/kno/shots/', tag = (page.viewportSize().width < 900 ? 'ph-' : 'dk-');
  const errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  await page.evaluate(() => { const I = window.__icarus; I.setStorm?.(0); I.setDay?.(0.36); });
  const info = await page.evaluate(async () => { const I = window.__icarus, K = I.KNO; if (!K) return { none: true };
    await I.grwGo('knossos'); await new Promise(r => setTimeout(r, 4000));
    const its = I.knoItems(), h = (dx, dz) => +I.terrainAt(K.x + dx, K.z + dz).toFixed(2);
    // what was built: chunks round the palace with a town mesh, and their solids
    let towns = 0, sol = 0; for (const [k, g] of I.chunks) { const [cx, cz] = k.split(',').map(Number); if (Math.abs(cx * 400 + 200 - K.x) < 600 && Math.abs(cz * 400 + 200 - K.z) < 600) { if (g.userData.town) towns++; sol += (g.userData.solids || []).filter(s => /palace|Knossos|column|pier|pillar|gateway/.test(s.what)).length; } }
    return { items: its.length, y: K.y, pad: [h(0, 0), h(60, 30), h(-90, 20), h(0, -100)], ring: [h(150, 0), h(0, 200)], towns, sol, road: K.road && K.road.map(v => Math.round(v)) };
  });
  const shot = async (name, b, c, l, fov = 55, wait = 5000) => { await page.evaluate(([b, c, l, fov]) => { const I = window.__icarus, K = I.KNO, y = K.y; const R = (v) => { const r = 0.17, x = v[0] * Math.cos(r) + v[2] * Math.sin(r), z = -v[0] * Math.sin(r) + v[2] * Math.cos(r); return [K.x + x, y + v[1], K.z + z]; };
      const B = R(b), C = R(c), L = R(l); window.T.shot(B[0], B[1], B[2], C[0], C[1], C[2], L[0], L[1], L[2], fov); }, [b, c, l, fov]); await page.waitForTimeout(wait); await page.screenshot({ path: D + tag + name + '.png' }); };
  await shot('1-air-se', [0, 160, 0], [150, 120, 170], [0, 0, 0], 50);          // the whole palace from the air, from the south-east
  await shot('2-air-nw', [0, 160, 0], [-170, 110, -160], [0, 0, 0], 50);        // from the north-west, over the theatral steps
  await shot('3-court', [0, 1.7, 0], [6, 1.8, 20], [-20, 3, -10], 70);          // standing in the central court, looking at the throne room
  await shot('4-north-gate', [0, 1.7, 0], [0, 4, -110], [0, 3, -40], 60);       // from the pillar hall, up the north ramp
  await shot('5-east-loggia', [0, 1.7, 0], [80, 10, 20], [30, 5, 5], 60);       // the east wing from below the slope
  await shot('6-town', [0, 1.7, 0], [-220, 90, 260], [0, 5, 0], 55);            // the town and the palace from the south-west
  await page.evaluate(() => window.T.free());
  return JSON.stringify({ info, errs });
}
