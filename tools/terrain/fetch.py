# The elevation data the map is made from: Copernicus DEM, one file per square degree plus its water mask, taken whole
# from the public AWS buckets into ~/.cache/icarus-terrain/ (ICARUS_TERRAIN_CACHE to put it elsewhere). GLO-30 (1 arc
# second) where a region needs the detail, GLO-90 (3 arc seconds) where its land is only ever drawn at 1:30. What was
# taken is written down in sources.lock.json (address, size, the server's tag, a hash, the date), and DATA_SOURCES.md at
# the top of the repo is written from that. A square that is all sea has no file: that is normal and is recorded too.
# With the ledger and the cache in place nothing is asked of the network again.
#   python3 tools/terrain/fetch.py slice [--refresh]
import datetime, hashlib, json, os, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import config as C, project as P

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = os.path.join(HERE, 'sources.lock.json')
SOURCES_MD = os.path.join(HERE, '..', '..', 'DATA_SOURCES.md')


def squares(region):
    """The square degrees (lat, lon of the south-west corner) the region's real rectangle touches."""
    E0, N0, E1, N1 = P.box_rect(C.REGIONS[region])
    s = np.linspace(0, 1, 200)
    E = np.r_[E0 + (E1 - E0) * s, E0 + (E1 - E0) * s, np.full(200, E0), np.full(200, E1)]
    N = np.r_[np.full(200, N0), np.full(200, N1), N0 + (N1 - N0) * s, N0 + (N1 - N0) * s]
    lat, lon = P.inverse(E, N)
    return [(a, o) for a in range(int(np.floor(lat.min())), int(np.floor(lat.max() - 1e-9)) + 1)
            for o in range(int(np.floor(lon.min())), int(np.floor(lon.max() - 1e-9)) + 1)]


def px(region, lat, lon):
    """Samples to a degree this region reads the square at: 3600 inside its 'fine' boxes (everywhere, if it gives none)."""
    fine = C.REGIONS[region].get('fine')
    return 3600 if fine is None or any(s <= lat < n and w <= lon < e for s, w, n, e in fine) else 1200


def stem(lat, lon, px=3600):
    return C.SOURCES[px]['stem'].format(ns='N' if lat >= 0 else 'S', lat=abs(lat), ew='E' if lon >= 0 else 'W', lon=abs(lon))


def _sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()


def _get(url, path):
    """Download one whole file. -> ledger entry, or None when the bucket has no such file (sea)."""
    req = urllib.request.Request(url, headers={'User-Agent': C.FETCH_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            tmp = path + '.part'
            with open(tmp, 'wb') as f:
                for chunk in iter(lambda: r.read(1 << 20), b''): f.write(chunk)
            want = int(r.headers.get('Content-Length') or 0)
            if want and os.path.getsize(tmp) != want: raise IOError(f'{url}: got {os.path.getsize(tmp)} of {want} bytes')
            os.replace(tmp, path)
            return dict(url=url, bytes=os.path.getsize(path), etag=(r.headers.get('ETag') or '').strip('"'),
                        modified=r.headers.get('Last-Modified') or '', sha256=_sha(path), fetched=datetime.date.today().isoformat())
    except urllib.error.HTTPError as e:
        if e.code in (403, 404): return None
        raise


def fetch(region, refresh=False, say=print):
    """Make sure every file the region needs is in the cache. -> (ledger, bytes downloaded this time)."""
    os.makedirs(C.CACHE, exist_ok=True)
    lock = json.load(open(LOCK)) if os.path.exists(LOCK) else {}
    files, absent = lock.get('files', {}), set(lock.get('absent', []))
    jobs = []
    for lat, lon in squares(region):
        src = C.SOURCES[px(region, lat, lon)]
        st = stem(lat, lon, px(region, lat, lon))
        for kind, tpl in (('DEM', src['dem']), ('WBM', src['wbm'])):
            name = f'{st}_{kind}.tif'
            path = os.path.join(C.CACHE, name)
            have = files.get(name)
            if not refresh and (name in absent or (have and os.path.exists(path) and os.path.getsize(path) == have['bytes'])): continue
            jobs.append((name, tpl.format(stem=st), path))
    got = 0
    if jobs:
        say(f'  fetching {len(jobs)} files into {C.CACHE}')
        with ThreadPoolExecutor(C.FETCH_THREADS) as pool:
            for (name, url, path), entry in zip(jobs, pool.map(lambda j: _get(j[1], j[2]), jobs)):
                if entry is None: absent.add(name); files.pop(name, None)
                else: files[name] = entry; absent.discard(name); got += entry['bytes']
    lock = dict(dataset='Copernicus DEM GLO-30 and GLO-90 (DSM, cloud-optimised GeoTIFF), AWS open data buckets copernicus-dem-30m and copernicus-dem-90m',
                files=dict(sorted(files.items())), absent=sorted(absent))
    with open(LOCK, 'w') as f: json.dump(lock, f, indent=1); f.write('\n')
    write_sources(lock)
    return lock, got


def paths(region, lock):
    """{(lat, lon): (dem path or None, wbm path or None)} for the region's squares."""
    out = {}
    for lat, lon in squares(region):
        st = stem(lat, lon, px(region, lat, lon))
        p = [os.path.join(C.CACHE, f'{st}_{k}.tif') if f'{st}_{k}.tif' in lock['files'] else None for k in ('DEM', 'WBM')]
        out[(lat, lon)] = tuple(p)
    return out


def write_sources(lock):
    """DATA_SOURCES.md: what the shipped map is made from and what has to be said about it."""
    fs = lock['files']
    dates = sorted({v['fetched'] for v in fs.values()})
    def count(tag):
        dem = [v for n, v in fs.items() if tag in n and n.endswith('_DEM.tif')]
        wbm = [v for n, v in fs.items() if tag in n and n.endswith('_WBM.tif')]
        return f'{len(dem)} elevation files and {len(wbm)} water masks, {sum(v["bytes"] for v in dem + wbm) / 1e6:.1f} MB'
    lines = [
        '# Data sources', '',
        'What the Greece map (`world/greece/`, built by `tools/terrain/build.py`) is made from. Written by',
        '`tools/terrain/fetch.py` from `tools/terrain/sources.lock.json`; edit that script, not this file.', '',
        '## Copernicus DEM, GLO-30 and GLO-90 (elevation)', '',
        '- **Data set:** Copernicus DEM, a digital surface model, with its water body masks (WBM). Public release, as',
        '  cloud-optimised GeoTIFF. Two instances of it: GLO-30 at 1 arc second (about 30 m), read wherever the map is',
        '  drawn larger than 1:30 (Crete, the hero islands, the Athens basin, the cores); GLO-90 at 3 arc seconds (about',
        '  90 m), read for the rest, where land is drawn at 1:30 and the finer data would be averaged away.',
        '- **From:** the AWS open data buckets `copernicus-dem-30m` and `copernicus-dem-90m`',
        '  (https://registry.opendata.aws/copernicus-dem/), whole files.',
        f'- **Downloaded:** {", ".join(dates) if dates else "not yet"}. GLO-30: {count("_COG_10_")}. GLO-90: {count("_COG_30_")}.',
        f'  {len(lock["absent"])} files asked for and not there (squares that are all sea). Each file\'s address, size,',
        '  server tag and SHA-256 is in `tools/terrain/sources.lock.json`.',
        '- **Licence:** the Copernicus DEM licence for GLO-30 and GLO-90: free of charge, worldwide, for any use including',
        '  commercial use and the making of derived works, provided the notice below goes with what is distributed. The',
        '  licence text is linked from the registry page above. **Before the game earns money, read the licence itself and',
        '  check the notice word for word: it is written here from memory, not copied from the document.**',
        '- **Where it is used:** every height in `world/greece/<build>/L*/` and the coastlines, after being rescaled (a',
        '  different scale across and up for each zone), edited to 1400 BC (see `EDITS` in `tools/terrain/config.py`), given',
        '  an invented seabed, and in the 1:1 cores given invented fine detail. Mount Parnitha is raised to stand for',
        '  Olympus and its top is levelled. Nothing of it ships unaltered.',
        '- **Attribution to ship (in the game\'s credits and with the tiles; it is also in each build\'s `manifest.json`):**', '',
    ] + [f'  > {c}' for c in C.CREDITS] + [
        '', '## Not used', '',
        '- **OpenStreetMap, or any map service:** nothing is traced. Zone shapes and period edits are authored by hand as',
        '  discs, capsules, polygons and "the land inside this box" in `tools/terrain/config.py`.',
        '- **Sea-floor data:** none. The seabed is made up from distance to shore.',
        '- **Pleiades (ancient places):** named as the source to check site coordinates against; not downloaded yet. Site',
        '  coordinates are the brief\'s and are marked approximate in the manifest.', '',
    ]
    with open(SOURCES_MD, 'w') as f: f.write('\n'.join(lines))


if __name__ == '__main__':
    region = next((a for a in sys.argv[1:] if not a.startswith('-')), 'slice')
    lock, got = fetch(region, '--refresh' in sys.argv)
    print(f"  {len(lock['files'])} files in the ledger, {len(lock['absent'])} absent, {got / 1e6:.1f} MB downloaded now")
