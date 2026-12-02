#!/usr/bin/env python3
# The Greece map, from free elevation data to the tiles the game reads. One command:
#
#   python3 tools/terrain/build.py slice          (a region from config.REGIONS: slice, greece; nothing here knows which)
#   python3 tools/terrain/build.py slice --keep-latest      the same, without touching latest.json or expect.json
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


def landmarks(h, tab, zones, origin, say):
    """The stone Titans (config.TITANS) and the burnt country (config.SCARS) on the finished map.
    -> (titans, scars) for the manifest, in world coordinates."""
    sp0, (ox, oz) = C.SPACING0, origin
    y, land = h['y'], h['land']
    depth = C.WATER - y
    wade = ~land & (depth >= C.TITAN_WADE_MIN_M) & (depth <= C.TITAN_WADE_MAX_M)
    wj, wi = ndi.distance_transform_edt(~wade, return_distances=False, return_indices=True)       # nearest water to wade in
    to_land, (lj, li) = ndi.distance_transform_edt(~land, return_indices=True)                    # nearest land, and how far
    inland = land & (ndi.distance_transform_edt(land) * sp0 >= C.SCAR_INLAND_M)                   # land a little way in from the shore
    to_in, (ij, ii) = ndi.distance_transform_edt(~inland, return_indices=True)
    def place(lat, lon):
        E, N = P.forward(lat, lon)
        x, z, found = tab.real_to_game(E, N)
        return (int(round(float(z[0]) / sp0)), int(round(float(x[0]) / sp0))) if found[0] else None
    def scar(j, i, r, **more):      # a disc of land: its centre a little inland if there is such ground within reach, else on the nearest land
        if to_in[j, i] * sp0 <= C.SCAR_NEAR_M + r: j, i = int(ij[j, i]), int(ii[j, i])
        else: j, i = int(lj[j, i]), int(li[j, i])
        return dict(x=float(ox + i * sp0), z=float(oz + j * sp0), r=r, **more)
    titans, scars = [], []
    for tid, lat, lon, wading in C.TITANS:
        at = place(lat, lon)
        if at is None: say(f'  titan {tid}: not on this map'); continue
        j, i = at; moved = 0.0
        if wading and not wade[j, i]:
            j2, i2 = int(wj[j, i]), int(wi[j, i]); moved = float(np.hypot(j2 - j, i2 - i) * sp0); j, i = j2, i2
            E, N = tab.game_to_real(i * sp0, j * sp0); lat, lon = (float(v) for v in P.inverse(E, N))
        titans.append(dict(id=tid, x=float(ox + i * sp0), z=float(oz + j * sp0), y=round(float(y[j, i]), 2), lat=round(lat, 5), lon=round(lon, 5), wade=bool(wading)))
        near = float(to_land[j, i] * sp0)
        stands = 'on land' if land[j, i] else f'in {depth[j, i]:.0f} m of water, {near:,.0f} m from land'
        say(f"  titan {tid:10s} world x {ox + i * sp0:9.1f}  z {oz + j * sp0:10.1f}  y {y[j, i]:7.1f}  {stands}" + (f'; moved {moved:,.0f} game m to water it can wade in' if moved else ''))
        if near <= C.SCAR_NEAR_M:
            scars.append(scar(j, i, C.SCAR_TITAN_R_M, by=tid))
            say(f"    scar by {tid}: world x {scars[-1]['x']:.1f}  z {scars[-1]['z']:.1f}  r {scars[-1]['r']:g}")
    for name, lat, lon, r in C.SCARS:
        at = place(lat, lon)
        if at is None: say(f'  scar {name}: not on this map'); continue
        scars.append(scar(at[0], at[1], r, where=name))
        say(f"  scar {name}: world x {scars[-1]['x']:.1f}  z {scars[-1]['z']:.1f}  r {r:g}")
    return titans, scars


def main(region, keep_latest=False):
    if region not in C.REGIONS: sys.exit(f'usage: python3 tools/terrain/build.py <{" | ".join(C.REGIONS)}> [--keep-latest]')
    R = C.REGIONS[region]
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
    sites = Z.find_sites(mos, rect, say, region)
    heights.debuild(mos, sites, say, region)
    for k, box in C.PICTURE_EDITS.items():
        after = heights.crop(mos, box)
        if after['elev'].size < 100: continue
        dy, dx = mos.metres((box[0] + box[2]) / 2)
        for when, crop in (('before', before[k]), ('after', after)):
            pictures.real_relief(pic(f'{k}-{when}.png'), crop['elev'], crop['land'], dy, dx, edits, sites, crop['corner'], mos.px,
                                 f"{k}, {when} the period edits (real space; yellow: filled in from its rim, cyan: made sea, pink: drained)")
    mos.pyramid(C.MIP_LEVELS)

    # ---- the warp ------------------------------------------------------------------------------------------------------
    zones = Z.Zones(rect, mos, sites, say, region)
    fit = warp.fit(rect, zones, say, R.get('size'), R.get('coarse'), opts=R.get('fit'))
    tab = warp.Table(fit, say)
    ok &= bool(fit.arrived) or check._line(say, False, 'fit      did not arrive at its last stage')
    ok &= check.folds(fit, tab, say)
    ok &= check.cores(zones, tab, say)
    ok &= check.heroes(zones, tab, say)
    ok &= check.round_trips(tab, say)
    inside, flight_m, flight_brg = check.flight(sites, tab, say)
    flights = []
    for a, b, lo, hi in R.get('flights', []):      # the region's own flights (some with a distance wanted, some only reported)
        if a not in sites or b not in sites: continue
        good, metres, bearing = check.flight(sites, tab, say, a, b, lo, hi)
        flights.append({'from': a, 'to': b, 'metres': metres, 'bearing': bearing, 'wanted': [lo, hi] if lo else None, 'inside_target': bool(good)})
    for s in sites.values():
        x, z, found = tab.real_to_game(s['E'], s['N'])
        s['lx'], s['lz'], s['on_map'] = float(x[0]), float(z[0]), bool(found[0])
    title = f"{build}: {fit.W / 1000:g} x {fit.D / 1000:g} km; sea asked 1:{C.SEA_RATIO:g}; {C.FLIGHT_FROM} to {C.FLIGHT_TO} {flight_m / 1000:.1f} km"
    pictures.grid(pic('grid.png'), tab, zones, sites, mos, title, R.get('graticule'))
    say('  picture: grid.png')
    if not ok: return finish(work, build, False, say, log, t0, keep_latest)

    # ---- heights, tiles -----------------------------------------------------------------------------------------------
    h = heights.compose(mos, zones, tab, say, R)
    mount = h['mount']
    if mount:      # (the mountain's site is its summit as it now stands: the middle of the table)
        ok &= check._line(say, abs(float(h['y'].max()) - mount['summitY']) < 1e-3,
                          f"mountain summit y {mount['summitY']:.2f} = sea {C.WATER:g} + {C.MOUNT['above_sea_m']:g}; highest sample on the map {float(h['y'].max()):.2f}")
        sites[C.MOUNT['site']].update(lx=mount['lx'], lz=mount['lz'])
    lv = tiles.levels(h['y'], h['land'])
    written, nbytes = tiles.write(work, lv, say)
    ok &= check.tiles(work, lv, written, say)
    ox = round((C.CENTRE_X - fit.W / 2) / C.ORIGIN_SNAP) * C.ORIGIN_SNAP
    oz = round((R.get('south_edge_z', C.SOUTH_EDGE_Z) - fit.D) / C.ORIGIN_SNAP) * C.ORIGIN_SNAP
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

    titans, scars = landmarks(h, tab, zones, (ox, oz), say) if R.get('titans') or R.get('scars') else ([], [])
    if mount and 'athens' in sites:
        s = sites['athens']; far = float(np.hypot(mount['lx'] - s['lx'], mount['lz'] - s['lz']))
        mount['from_athens_m'], mount['above_horizon_deg'] = round(far), round(float(np.degrees(np.arctan2(mount['summitY'] - s['y'], far))), 1)
        say(f"  the mountain from the Acropolis: {far:,.0f} m away, its summit {mount['above_horizon_deg']:.1f} degrees above the horizon")

    # ---- pictures -------------------------------------------------------------------------------------------------------
    L = next(L for L in range(1, C.LEVELS) if max(fit.W, fit.D) / (C.SPACING0 * 2 ** L) <= C.PICTURE_MAX_PX or L == C.LEVELS - 1)
    sp = C.SPACING0 * 2 ** L
    pictures.relief(pic('relief.png'), lv[L]['y'][:int(fit.D / sp) + 1, :int(fit.W / sp) + 1], lv[L]['land'][:int(fit.D / sp) + 1, :int(fit.W / sp) + 1],
                    sp, sites, title=title + ' (shaded relief of the game map)')
    def reach(E, N):      # the box in game space that these real points fall in, with a margin
        x, zz, found = tab.real_to_game(E, N)
        m = C.PICTURE_MARGIN_M
        return (x[found].min() - m, zz[found].min() - m, x[found].max() + m, zz[found].max() + m)
    for name, ids in C.PICTURE_CLOSEUPS.items():
        pts = []
        for z in zones.zones:
            if z['id'] not in ids: continue
            if z['shape'][0] == 'land':
                jj, ii = np.nonzero(z['mask'] & ~np.roll(z['mask'], 1, 0))
                pts.append((rect[0] + (ii[::7] + 0.5) * C.ZONE_RASTER_M, rect[1] + (jj[::7] + 0.5) * C.ZONE_RASTER_M))
            else: pts.append(Z.outline(z['shape'], sites))
        if 'mount' in ids and mount: pts.append(Z.outline(('disc', C.MOUNT['site'], C.MOUNT['radius_km']), sites))
        if not pts: continue
        pictures.relief(pic(f'relief-{name}.png'), h['y'], h['land'], C.SPACING0, sites, crop=reach(np.concatenate([p[0] for p in pts]), np.concatenate([p[1] for p in pts])),
                        title=f'{name}: shaded relief at {C.SPACING0:g} m a sample')
    if h['cap'] is not None:      # the slope cap, with and without, over the same stretch
        s, w, n, e = C.PICTURE_CAP['box']
        crop = reach(*Z.outline(('box', (s, w, n, e)), sites))
        bare = np.where(h['land'], C.WATER + (h['y'] - C.WATER) / np.maximum(h['cap'], 1e-6), h['y'])
        for kind, yy in (('capped', h['y']), ('uncapped', bare)):
            pictures.relief(pic(f"relief-{C.PICTURE_CAP['name']}-{kind}.png"), yy, h['land'], C.SPACING0, sites, crop=crop,
                            title=f"{C.PICTURE_CAP['name']}, slopes {kind}" + (' (as built)' if kind == 'capped' else ' (not built: for comparison)'))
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
    # what a region adds: the mountain, where the game starts, the Titans, the burnt country, its own flights, the slope cap's tally
    if mount: manifest['mount'] = dict(x=round(ox + mount['lx'], 2), z=round(oz + mount['lz'], 2), summitY=mount['summitY'], R=mount['R'], ringY=mount['ringY'],
                                       **{k: mount[k] for k in ('factor', 'from_athens_m', 'above_horizon_deg') if k in mount})
    if R.get('start'): manifest['start'] = R['start']
    if R.get('titans'): manifest['titans'] = titans
    if R.get('scars'): manifest['scars'] = scars
    if flights: manifest['flights'] = [dict(f, metres=round(f['metres']), bearing=round(f['bearing'], 1)) for f in flights]
    if h['cap_stats']: manifest['slope_cap'] = {k: round(v, 4) for k, v in h['cap_stats'].items()}
    with open(os.path.join(work, 'manifest.json'), 'w') as f: json.dump(manifest, f, indent=1)
    if not keep_latest:
        with open(os.path.join(HERE, 'expect.json'), 'w') as f: json.dump(dict(build=build, hMin=C.H_MIN, step=C.H_STEP, samples=tiles.expect(lv, written)), f, indent=1); f.write('\n')
    counts = ', '.join(f'L{L}: {len(n)}' for L, n in written.items())
    say(f'  world {fit.W:,.0f} x {fit.D:,.0f} m, origin [{ox:g}, {oz:g}] (x {ox:g} to {ox + fit.W:g}, z {oz:g} to {oz + fit.D:g}); tiles {counts}; {nbytes / 1e6:.2f} MB of tiles')
    return finish(work, build, ok, say, log, t0, keep_latest)


def finish(work, build, ok, say, log, t0, keep_latest=False):
    final = os.path.join(OUT, build if ok else build + '.failed')
    say(f"{'done' if ok else 'FAILED'}: {os.path.relpath(final, os.path.join(OUT, '..', '..'))} in {time.time() - t0:.0f} s" + ('' if ok and not keep_latest else '; latest.json not touched'))
    log.close()
    shutil.rmtree(final, ignore_errors=True); os.replace(work, final)
    if ok and not keep_latest:
        with open(os.path.join(OUT, 'latest.json'), 'w') as f: json.dump(dict(build=build), f); f.write('\n')
    return 0 if ok else 1


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    sys.exit(main(args[0] if args else '', '--keep-latest' in sys.argv))
