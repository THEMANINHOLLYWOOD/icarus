#!/usr/bin/env python3
# The Greece map, from free elevation data to the tiles the game reads. One command:
#
#   python3 tools/terrain/build.py slice          (a region from config.REGIONS; nothing here knows which)
#
# It fetches what it needs (once: after that it works offline), edits the ground to about 1400 BC, fits the warp from
# real geography to the game's mixed scales, tests it, draws it, makes the heights, cuts the tiles and writes the
# manifest, into world/greece/<build-id>/ (git-ignored). If any test fails it exits 1 and world/greece/latest.json is
# left pointing at the last good build; what it had made is kept beside it as <build-id>.failed, pictures and log, so
# the failure can be looked at. Needs numpy, Pillow and scipy (tools/terrain/requirements.txt). Not deployed.
import datetime, json, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import config as C, fetch, cog, project as P, zones as Z, warp, heights, tiles, check, pictures

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'world', 'greece'))


def main(region):
    if region not in C.REGIONS: sys.exit(f'usage: python3 tools/terrain/build.py <{" | ".join(C.REGIONS)}>')
    t0 = time.time()
    build = f"{region}-{datetime.datetime.now():%Y%m%d-%H%M}"
    work = os.path.join(OUT, f'.building-{build}')
    shutil.rmtree(work, ignore_errors=True); os.makedirs(os.path.join(work, 'pictures'))
    log = open(os.path.join(work, 'build.log'), 'w')
    def say(text=''):
        line = f'[{time.time() - t0:6.1f}s] {text}'
        print(line, flush=True); log.write(line + '\n'); log.flush()
    pic = lambda name: os.path.join(work, 'pictures', name)
    ok = True
    say(f'build {build}')

    # ---- the data ---------------------------------------------------------------------------------------------------
    lock, got = fetch.fetch(region, say=say)
    say(f"  sources: {len(lock['files'])} files in the ledger ({sum(v['bytes'] for v in lock['files'].values()) / 1e6:.1f} MB), {len(lock['absent'])} absent (sea), {got / 1e6:.1f} MB fetched now")
    mos = cog.Mosaic(fetch.paths(region, lock), C.TILE_PX, say)
    d = C.DIA_CHECK
    r, c = (int(round(float(v))) for v in mos.rc(d['lat'], d['lon']))
    top = float(mos.elev[r - d['search_px']:r + d['search_px'] + 1, c - d['search_px']:c + d['search_px'] + 1].max())
    ok &= check._line(say, abs(top - d['metres']) <= d['within_m'], f"reader   Dia's summit near {d['lat']} N {d['lon']} E reads {top:.1f} m (expected about {d['metres']:g})")
    ok &= mos.seams(say, C.SEAM_MAX_M)
    ok &= P.check(say)
    rect = P.box_rect(C.REGIONS[region])
    say(f'  real box: {(rect[2] - rect[0]) / 1000:.1f} km east-west by {(rect[3] - rect[1]) / 1000:.1f} km north-south')

    # ---- the ground, in real space -------------------------------------------------------------------------------------
    before = {k: heights.crop(mos, box) for k, box in C.PICTURE_EDITS.items()}
    edits = heights.edit(mos, None, say)
    heights.lower_sea(mos, say)
    sites = Z.find_sites(mos, rect, say)
    heights.debuild(mos, sites, say)
    for k, box in C.PICTURE_EDITS.items():
        after = heights.crop(mos, box)
        if after['elev'].size < 100: continue
        dy, dx = mos.metres((box[0] + box[2]) / 2)
        for when, crop in (('before', before[k]), ('after', after)):
            pictures.real_relief(pic(f'{k}-{when}.png'), crop['elev'], crop['land'], dy, dx, edits, sites, crop['corner'], mos.px,
                                 f"{k}, {when} the period edits (real space; yellow: filled in from its rim, cyan: made sea, pink: drained)")
    mos.pyramid(C.MIP_LEVELS)

    # ---- the warp ------------------------------------------------------------------------------------------------------
    zones = Z.Zones(rect, mos, sites, say)
    fit = warp.fit(rect, zones, say, C.REGIONS[region].get('size'))
    tab = warp.Table(fit, say)
    ok &= bool(fit.arrived) or check._line(say, False, 'fit      did not arrive at its last stage')
    ok &= check.folds(fit, tab, say)
    ok &= check.cores(zones, tab, say)
    ok &= check.heroes(zones, tab, say)
    ok &= check.round_trips(tab, say)
    inside, flight_m, flight_brg = check.flight(sites, tab, say)
    for s in sites.values():
        x, z, found = tab.real_to_game(s['E'], s['N'])
        s['lx'], s['lz'], s['on_map'] = float(x[0]), float(z[0]), bool(found[0])
    title = f"{build}: {fit.W / 1000:g} x {fit.D / 1000:g} km; sea asked 1:{C.SEA_RATIO:g}; {C.FLIGHT_FROM} to {C.FLIGHT_TO} {flight_m / 1000:.1f} km"
    pictures.grid(pic('grid.png'), tab, zones, sites, mos, title)
    say('  picture: grid.png')
    if not ok: return finish(work, build, False, say, log, t0)

    # ---- heights, tiles -----------------------------------------------------------------------------------------------
    h = heights.compose(mos, zones, tab, say)
    lv = tiles.levels(h['y'], h['land'])
    written, nbytes = tiles.write(work, lv, say)
    ok &= check.tiles(work, lv, written, say)
    ox = round((C.CENTRE_X - fit.W / 2) / C.ORIGIN_SNAP) * C.ORIGIN_SNAP
    oz = round((C.SOUTH_EDGE_Z - fit.D) / C.ORIGIN_SNAP) * C.ORIGIN_SNAP
    out_sites = {}
    off, (nj, ni) = ndi.distance_transform_edt(~h['land'], return_indices=True)
    for sid, s in sites.items():
        if not s['on_map']: continue
        s['y'] = heights.at(h, s['lx'], s['lz'])
        j, i = int(round(s['lz'] / C.SPACING0)), int(round(s['lx'] / C.SPACING0))
        if s['y'] <= C.WATER and off[j, i] * C.SPACING0 <= C.SITE_SNAP_GAME_M:      # in the water on the game map (a shore lost at this scale): onto the nearest land sample
            x, z = float(ni[j, i] * C.SPACING0), float(nj[j, i] * C.SPACING0)
            s['source'] += f"; in the water on the game map, moved {np.hypot(x - s['lx'], z - s['lz']):.0f} game m onto the nearest land"
            s['lx'], s['lz'] = x, z
            s['y'] = heights.at(h, x, z)
        out_sites[sid] = dict(x=round(ox + s['lx'], 2), z=round(oz + s['lz'], 2), y=round(s['y'], 2), lat=round(s['lat'], 6), lon=round(s['lon'], 6),
                              name=s['name'], kind=s['kind'], approximate=bool(s['approx']), source=s['source'])
        say(f"  site {sid:10s} world x {ox + s['lx']:10.1f}  z {oz + s['lz']:11.1f}  y {s['y']:7.1f}   ({s['lat']:.4f} N {s['lon']:.4f} E)")

    # ---- pictures -------------------------------------------------------------------------------------------------------
    pictures.relief(pic('relief.png'), lv[1]['y'][:int(fit.D / 25) + 1, :int(fit.W / 25) + 1], lv[1]['land'][:int(fit.D / 25) + 1, :int(fit.W / 25) + 1],
                    C.SPACING0 * 2, sites, title=title + ' (shaded relief of the game map)')
    for name, ids in C.PICTURE_CLOSEUPS.items():
        pts = []
        for z in zones.zones:
            if z['id'] not in ids: continue
            if z['shape'][0] == 'land':
                jj, ii = np.nonzero(z['mask'] & ~np.roll(z['mask'], 1, 0))
                E, N = rect[0] + (ii[::7] + 0.5) * C.ZONE_RASTER_M, rect[1] + (jj[::7] + 0.5) * C.ZONE_RASTER_M
            else: E, N = Z.outline(z['shape'], sites)
            x, zz, found = tab.real_to_game(E, N)
            pts.append((x[found], zz[found]))
        if not pts: continue
        x, zz = np.concatenate([p[0] for p in pts]), np.concatenate([p[1] for p in pts])
        m = C.PICTURE_MARGIN_M
        pictures.relief(pic(f'relief-{name}.png'), h['y'], h['land'], C.SPACING0, sites, crop=(x.min() - m, zz.min() - m, x.max() + m, zz.max() + m),
                        title=f'{name}: shaded relief at {C.SPACING0:g} m a sample')
    say('  pictures: ' + ', '.join(sorted(os.listdir(os.path.join(work, 'pictures')))))
    big = [f for f in os.listdir(os.path.join(work, 'pictures')) if os.path.getsize(pic(f)) > C.PICTURE_MAX_BYTES]
    ok &= check._line(say, not big, f'pictures all under {C.PICTURE_MAX_BYTES / 1e6:g} MB' + (f' (not: {big})' if big else ''))

    # ---- what the game reads ---------------------------------------------------------------------------------------------
    ship = tab.shipped()
    ship.tofile(os.path.join(work, 'warp.bin'))
    Image.fromarray(np.clip(np.rint(h['synthetic'][::2, ::2] * 255), 0, 255).astype(np.uint8)).save(os.path.join(work, 'synthetic.png'), optimize=True)
    manifest = dict(
        version=1, build=build, origin=[ox, oz], size=[fit.W, fit.D], split=C.SPLIT_Z, water=C.WATER, deep=C.DEEP, hMin=C.H_MIN, step=C.H_STEP,
        spacing0=C.SPACING0, tileSamples=C.TILE_SAMPLES, levels=C.LEVELS, tiles={str(L): names for L, names in written.items()}, sites=out_sites,
        warp=dict(file='warp.bin', cell=C.TABLE_SHIP, nx=int(ship.shape[1]), nz=int(ship.shape[0]),
                  note='float32 little-endian pairs (E, N) of projected metres, row-major from the north-west; node [row, column] is at local z = row * cell, '
                       'x = column * cell, and the last row and column may lie past the edge of the world (they carry the slope on)'),
        projection=P.describe(),
        masks=dict(synthetic=dict(file='synthetic.png', cell=C.SPACING0 * 2, note='8-bit grey, row 0 north; how much of the ground here is made-up fine detail in a 1:1 core (255: all of it), to be replaced by hand-built ground')),
        flight={'from': C.FLIGHT_FROM, 'to': C.FLIGHT_TO, 'metres': round(flight_m), 'bearing': round(flight_brg, 1), 'minutes_at_cruise': round(flight_m / C.CRUISE / 60, 2), 'inside_target': bool(inside)},
        constants=C.constants(), credits=C.CREDITS)
    with open(os.path.join(work, 'manifest.json'), 'w') as f: json.dump(manifest, f, indent=1)
    with open(os.path.join(HERE, 'expect.json'), 'w') as f: json.dump(dict(build=build, hMin=C.H_MIN, step=C.H_STEP, samples=tiles.expect(lv, written)), f, indent=1); f.write('\n')
    counts = ', '.join(f'L{L}: {len(n)}' for L, n in written.items())
    say(f'  world {fit.W:,.0f} x {fit.D:,.0f} m, origin [{ox:g}, {oz:g}] (x {ox:g} to {ox + fit.W:g}, z {oz:g} to {oz + fit.D:g}); tiles {counts}; {nbytes / 1e6:.2f} MB of tiles')
    return finish(work, build, ok, say, log, t0)


def finish(work, build, ok, say, log, t0):
    final = os.path.join(OUT, build if ok else build + '.failed')
    say(f"{'done' if ok else 'FAILED'}: {os.path.relpath(final, os.path.join(OUT, '..', '..'))} in {time.time() - t0:.0f} s" + ('' if ok else '; latest.json not touched'))
    log.close()
    shutil.rmtree(final, ignore_errors=True); os.replace(work, final)
    if ok:
        with open(os.path.join(OUT, 'latest.json'), 'w') as f: json.dump(dict(build=build), f); f.write('\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ''))
