# Every number the Greece map is built from. Nothing else in tools/terrain/ holds a ratio, a distance or a target of
# its own: change it here, run `python3 tools/terrain/build.py slice`, and the build's manifest carries the whole of this
# file (constants()) so a build can always say what it was made with.
#
# Two spaces. REAL is the ground: WGS84 put on a flat plane (project.py), metres east and north. GAME is what is flown:
# metres, +x east, +z south, y up. A "ratio" is real metres to one game metre (10 = the doc's 1:10).
import os

# ---- what is built ---------------------------------------------------------------------------------------------------
REGIONS = {   # the box, in degrees; its real rectangle is the projected one through the mid-edges (project.box_rect).
              # size: the game world's (width, depth) in metres, multiples of SIZE_SNAP; None lets the fit find its own
              #   (for the slice it finds about 32 x 32 km whatever the sea's scale: see SEA_RATIO)
              # trim: the rectangle's east and west edges are drawn in to where the box is narrowest on the plane (its
              #   north corners), so it never reaches past the box's meridians
              # fine: (south, west, north, east) in whole degrees; squares inside these are read at 1 arc second, the
              #   rest at 3 (plenty for land drawn at 1:30). Absent: all at 1.
              # coarse: the fit's first grid is this many times coarser than config's spacings (default GRID_COARSE)
              # fit: passes on the first grid (default FIT_PASSES), passes_finer on each finer one (a number, or one
              #   per grid: default FIT_PASSES_FINER), hold_stages: the size is come to in this many steps (default 1),
              #   damp: each solve is asked to stay near where the map is (how hard at first, at least, at most)
              # south_edge_z: world z of the south edge (default SOUTH_EDGE_Z)
              # zones: per zone id, values that replace that zone's own for this region
              # mount, table, titans, scars, start, pictures: see MOUNT, TABLE, TITANS, SCARS, START, PICTURE_* below
    'slice': dict(south=34.70, north=38.00, west=23.30, east=27.40, size=(31200.0, 28800.0)),   # Crete and the Aegean north of it up to Ikaria
    'greece': dict(south=34.50, north=42.00, west=19.00, east=30.00, size=(44800.0, 44800.0), trim=True, coarse=4, graticule=(0.25, 1.0),
                   fit=dict(passes=160, passes_finer={2: 24, 1: 6}, hold_stages=6, damp=(1.0, 0.05, 64.0)), south_edge_z=-112000.0,
                   fine=[(34, 23, 38, 28), (38, 23, 39, 24)],       # the slice's squares, and the one Parnitha is in
                   zones=dict(land=dict(max_slope_deg=55.0)),
                   flights=[('knossos', 'athens', 19000.0, 26000.0), ('knossos', 'ikaria', None, None), ('athens', 'olympus', None, None)],
                   mount=True, table=True, titans=True, scars=True, start='knossos'),
}
CACHE = os.environ.get('ICARUS_TERRAIN_CACHE') or os.path.expanduser('~/.cache/icarus-terrain')
SOURCES = {   # Copernicus DEM in the AWS open-data buckets: samples to a degree, and where a square's elevation and water mask are
    3600: dict(name='GLO-30', stem='Copernicus_DSM_COG_10_{ns}{lat:02d}_00_{ew}{lon:03d}_00',
               dem='https://copernicus-dem-30m.s3.amazonaws.com/{stem}_DEM/{stem}_DEM.tif',
               wbm='https://copernicus-dem-30m.s3.amazonaws.com/{stem}_DEM/AUXFILES/{stem}_WBM.tif'),
    1200: dict(name='GLO-90', stem='Copernicus_DSM_COG_30_{ns}{lat:02d}_00_{ew}{lon:03d}_00',
               dem='https://copernicus-dem-90m.s3.amazonaws.com/{stem}_DEM/{stem}_DEM.tif',
               wbm='https://copernicus-dem-90m.s3.amazonaws.com/{stem}_DEM/AUXFILES/{stem}_WBM.tif'),
}
FETCH_THREADS = 6
FETCH_AGENT = 'terrain-build/1.0'       # (nothing about the machine or the project goes out with a request)
TILE_PX = 3600                          # samples to a degree in the mosaic, both ways, below 50 N (3 arc second squares are spread over it)
MIP_LEVELS = 5                          # the data is averaged down by twos this many times, for ground drawn smaller than it is sampled
SEAM_MAX_M = 60.0                       # neighbouring source files may differ by this much more than rows inside one do
DIA_CHECK = dict(lat=35.4533, lon=25.2236, metres=261.0, within_m=6.0, search_px=12)   # the reader's sanity check

# ---- the flat plane: Lambert conformal conic on WGS84 ----------------------------------------------------------------
WGS84_A = 6378137.0
WGS84_F = 1 / 298.257223563
LCC_LAT1, LCC_LAT2 = 35.75, 40.75       # standard parallels
LCC_LAT0, LCC_LON0 = 38.25, 24.5        # origin (0, 0)
PROJ_CHECKS = [   # (from, to, the doc's kilometres)
    ((35.298, 25.163), (37.972, 23.727), 324.0),   # Knossos to the Athens Acropolis
    ((35.298, 25.163), (37.600, 26.250), 274.0),   # Knossos to the Ikaria fall site
]
PROJ_TOL = 0.0015                       # the plane against the true distance on the ellipsoid: this is the test
PROJ_DOC_KM = 1.0                       # and against the doc's figures, which are rounded up (323.3 and 273.4 on WGS84)

# ---- the game's frame ------------------------------------------------------------------------------------------------
WATER = -38.0                           # the engine's sea level
DEEP = WATER - 60.0                     # the flat floor of the open sea; a tile that is all DEEP is not written
H_MIN, H_STEP = -158.0, 0.05            # a sample q in a tile means y = H_MIN + q * H_STEP
SPACING0 = 12.5                         # metres between samples at level 0; level L is 12.5 * 2^L
TILE_SAMPLES = 257                      # so a level-0 tile is 3200 m: 8 x 8 of the game's chunks
LEVELS = 5
TILE0_M = SPACING0 * (TILE_SAMPLES - 1)
ORIGIN_SNAP = 3200.0                    # the manifest's origin is a multiple of this
SIZE_SNAP = 800.0                       # the world's width and depth are multiples of this (whole samples, whole table cells): the fit is finished with the box held there
SOUTH_EDGE_Z = -110400.0                # world z of the map's south edge, to the nearest ORIGIN_SNAP of the north edge
SPLIT_Z = -40000.0                      # north of this the game asks Greece for its ground
CENTRE_X = 0.0                          # the rectangle is centred here east to west

# ---- scales: real metres to one game metre, across : up ---------------------------------------------------------------
# The sea, across (there is no "up" at sea: the seabed is made in game space). This is the scale the sea is ASKED to
# take; stretching it is cheap, so where the box is larger than the land in it needs, the sea is simply wider. The
# owner's figure was 16. Left free (size=None in REGIONS) the fit makes the slice about 32 x 32 km at any value here
# from 16 to 40, because its size is set by what is rigid in it (Crete at 1:10 is 26 km long; Crete, the Knossos road,
# Thera and Naxos stand one above the other and come to 25 km before any sea), and Knossos to Ikaria is then 22.5 to
# 24.5 km. So the slice's size is held instead (REGIONS), as small as the fit will take and still pass its tests with
# the islands near their places, and this is set to about what the sea then is between the islands.
SEA_RATIO = 24.0
SEA_MAX_RATIO = 60.0                    # the sea is cheap to stretch and stiff against being squeezed past this
BLEND_KM = 3.0                          # how far a zone's scale takes to ease into what lies under it, unless it says

W_SEA = 1.0                             # how hard each kind of ground holds its scale in the fit
W_SEA_STRETCH = 0.25                    # the sea, where it is being stretched (cheap)
W_SEA_STIFF = 60.0                      # the sea, held at its squeeze limit (all "stiff" weights are for a squeeze measured against the limit)
W_LAND = 40.0
W_CRETE = 120.0
W_HERO_ISLAND = 100000.0                # near rigid
W_VALLEY = 1500.0
W_CORE_RING = 60.0                      # the ground a core's scale eases through: softer than what is round it, so it gives first
W_SKIRT = 20.0                          # the water beside a shore, easing to the open sea's weight over the shore's blend distance
W_EASE_KM = 0.5                         # a zone's weight is gone this far past its edge (its scale eases over its blend distance)
LAND_SQUEEZE_MAX = 4.0                  # land squeezed past this many times its own ratio is stiffened the same way
LAND_STIFF = 5.0                        # (times the land's own weight)
FIT_STAGES = 8                          # the zones' scales are brought in over this many stages, from "all at the sea's scale"
FIT_PASSES = 80                         # solves on the coarse grid, at most (a stage is solved again when the map could not get all the way to it)
FIT_PASSES_FINER = 6                    # and on each finer grid, where the answer is only settled
FIT_FLOOR = 0.15                        # on the way no triangle may be thinner than this share of its squeeze limit (so never folded)
FIT_ASPECT_MAX = 6.0                    # nor may one be sheared thinner than this share of its own long way: a triangle's limit is the larger of the two
FIT_WATCH = 2.0                         # triangles thinner than this many times their limit are held where they are, or brought back,
FIT_HARDEN, FIT_HARDEN_MAX = 3.0, 10.0  # with a weight that grows as (limit / thinness) ^ this past the limit (up to this many times thinner)
FIT_FADE = 6.0                          # and fades as thinness ^ -this inside it
SIZE_SETTLE_M = 60.0                    # the box's far edges are free until its size moves less than this from one full step to the next
FIT_RELAX = 0.5                         # once the scales are all in and the box is at its size, it moves this share of the way each pass
FIT_SETTLE_M = 15.0                     # done when no node is further than this from where the next solve would put it
GRID_COARSE = 2                         # the stages are run on a grid this many times coarser (a power of two), then settled on the full one

# Pins: two sites asked to be this far apart in the game (along whatever line the fit leaves them on, or with
# true_bearing=True on their real bearing). Soft: w is per square metre of miss (the whole sea, a few per cent off its
# scale, weighs about 100 in the same units).
PINS = [dict(a='knossos', b='ikaria', metres=18500.0, w=400.0, true_bearing=True),   # (his crossing: four to five minutes)
        dict(a='knossos', b='athens', metres=21000.0, w=200.0, true_bearing=True)]

GRID_SEA_M = 2000.0                     # the fit's grid: spacing in real metres
GRID_ISLAND_M = 500.0
GRID_HERO_M = 100.0
GRID_BASIN_M = 200.0                    # a valley as wide as the Athens basin
GRID_GROW = 1.25                        # neighbouring grid lines differ by at most this factor
ZONE_RASTER_M = 100.0                   # the land's outline, for the zones, is worked on at this size in the real plane
TABLE_CELL = 32.0                       # the warp table G: game metres between its nodes
TABLE_SHIP = 128.0                      # what is shipped to the game (every 4th node)
TABLE_MEND_PASSES = 60                  # cells of G bent back by the fit's creases are eased straight in at most this many passes

# Places. Fixed ones are (lat, lon); 'find' ones are read off the elevation data when the build runs. Ancient
# coordinates are the brief's and are approximate until they are checked against Pleiades (not downloaded yet).
SITES = {
    'knossos':  dict(name='ko-no-so', kind='palace', at=(35.298, 25.163)),
    'amnisos':  dict(name='a-mi-ni-so', kind='harbour', find='coast', near=(35.3319, 25.2064)),          # the harbour end of the road
    'juktas':   dict(name='Juktas', kind='peak', find='peak', box=(35.225, 25.125, 35.255, 25.160)),
    'dia':      dict(name='Dia', kind='island', find='peak', box=(35.42, 25.17, 35.48, 25.27)),
    'ikaria':   dict(name='Ikaria', kind='fall', find='south_cliff', near=(37.60, 26.25), within_km=4.0),   # where he fell
    'thera':    dict(name='Thera', kind='town', at=(36.3517, 25.4036)),                                  # the buried town at Akrotiri
    'naxos':    dict(name='Naxos', kind='town', at=(37.108, 25.376)),                                    # Grotta
    'delos':    dict(name='Delos', kind='sanctuary', at=(37.400, 25.267)),
    'paros':    dict(name='Paros', kind='town', at=(37.085, 25.150)),
    'levitha':  dict(name='Levitha', kind='island', find='peak', box=(36.98, 26.43, 37.03, 26.52)),
    'kalymnos': dict(name='Kalymnos', kind='town', at=(36.952, 26.983)),
    'phaistos': dict(name='pa-i-to', kind='palace', at=(35.051, 24.814)),
    'malia':    dict(name='Malia', kind='palace', at=(35.293, 25.492)),
    'zakros':   dict(name='Zakros', kind='palace', at=(35.098, 26.262)),
    'zominthos': dict(name='Zominthos', kind='villa', at=(35.24, 24.86)),
    'kydonia':  dict(name='ku-do-ni-ja', kind='town', at=(35.517, 24.02)),
    'psychro':  dict(name='Psychro cave', kind='cave', at=(35.162, 25.445)),
    'idaean':   dict(name='Idaean cave', kind='cave', at=(35.21, 24.81)),
    'lefka_ori': dict(name='Lefka Ori', kind='peak', find='peak', box=(35.20, 23.80, 35.40, 24.30)),    # Crete's three massifs,
    'ida':      dict(name='Ida', kind='peak', find='peak', box=(35.15, 24.65, 35.30, 24.95)),            # each at its highest
    'dikti':    dict(name='Dikti', kind='peak', find='peak', box=(35.00, 25.35, 35.20, 25.60)),          # point in the data
    # the whole country (only: the regions a place, a zone or an edit belongs to; absent: every region it falls in)
    'athens':   dict(name='Athens', kind='acropolis', at=(37.972, 23.727), only=('greece',)),
    'olympus':  dict(name='Olympus', kind='peak', find='peak', box=(38.15, 23.69, 38.20, 23.75), only=('greece',)),   # the gods' mountain stands on Parnitha: its highest sample
    'parnitha_foot': dict(name='Foot of Olympus', kind='foot', find='toward', of='olympus', toward='athens', km=9.0, only=('greece',)),   # where the mountain meets the plain on the city side
    'delphi':   dict(name='Delphi', kind='sanctuary', at=(38.482, 22.501), only=('greece',)),
    'tainaron': dict(name='Tainaron', kind='cape', find='coast', near=(36.386, 22.483), only=('greece',)),
    'acheron':  dict(name='Acheron', kind='river mouth', find='coast', near=(39.236, 20.48), only=('greece',)),
    'lemnos':   dict(name='Lemnos', kind='island', at=(39.92, 25.25), only=('greece',)),
    'kythera':  dict(name='Kythera', kind='island', at=(36.15, 23.0), only=('greece',)),
    'rhodes':   dict(name='Rhodes', kind='town', find='coast', near=(36.44, 28.22), only=('greece',)),
    'samos':    dict(name='Samos', kind='island', at=(37.75, 26.8), only=('greece',)),
    'mycenae':  dict(name='Mycenae', kind='citadel', at=(37.731, 22.756), only=('greece',)),
    'pylos':    dict(name='Pylos', kind='palace', at=(37.03, 21.69), only=('greece',)),
    'sparta':   dict(name='Sparta', kind='town', at=(37.08, 22.42), only=('greece',)),
    'thebes':   dict(name='Thebes', kind='citadel', at=(38.32, 23.32), only=('greece',)),
    'troy':     dict(name='Troy', kind='citadel', at=(39.957, 26.239), only=('greece',)),
    'real_olympus': dict(name='Mount Olympus (the real one)', kind='peak', at=(40.086, 22.358), only=('greece',)),
    'athos':    dict(name='Athos', kind='peak', at=(40.157, 24.327), only=('greece',)),
    'corinth_isthmus': dict(name='Isthmus of Corinth', kind='isthmus', at=(37.94, 22.98), only=('greece',)),
    'marathon': dict(name='Marathon', kind='plain', at=(38.15, 23.96), only=('greece',)),
    'sounion':  dict(name='Sounion', kind='cape', find='coast', near=(37.65, 24.02), only=('greece',)),
}
SITE_SNAP_KM = 1.5                      # a fixed site that the data puts in the sea is moved to the nearest land within this
SITE_SNAP_GAME_M = 400.0                # and one the game map puts in the sea (a shore lost at 1:30) to the nearest land within this
CLIFF_RISE_M = 400.0                    # 'south_cliff': the south-coast point with the most height this far inland

# Zones, in order: a later one is laid over the earlier ones. Shapes are authored by hand, never traced from a map:
#   ('land', (south, west, north, east) or None)    the land in the data inside that box (None: all of it); an island the
#                                                   box cuts through is left out whole
#   ('disc', where, radius_km)                      where = (lat, lon) or the name of a site
#   ('capsule', where, where, radius_km)
#   ('polygon', [(lat, lon), ...])
# h, v: ratio across and up. blend_km: how far its scale eases outward. w: its weight in the fit (for a rigid core, the
# weight of the ground it eases through, which holds out to wreach_km). grid: the fit's spacing over it. rigid: every
# grid node inside moves as one.
# hero: an island the similarity test is run on. core: a place the 1:1 tests and the made-up fine detail apply to.
# max_slope_deg: where this zone's scaled ground would be steeper, its vertical scale is eased down (default MAX_SLOPE_DEG).
# only: the regions the zone belongs to.
MAX_SLOPE_DEG = None                    # no cap on slope unless a zone, or a region for a zone, sets one
ZONES = [
    dict(id='land',    shape=('land', None), h=30, v=3, blend_km=BLEND_KM, w=W_LAND, grid=GRID_SEA_M),
    dict(id='crete',   shape=('land', (34.78, 23.45, 35.75, 26.40)), h=10, v=3, blend_km=4.0, w=W_CRETE, grid=GRID_ISLAND_M),
    dict(id='ikaria',  shape=('land', (37.48, 25.95, 37.75, 26.39)), h=5, v=3, blend_km=BLEND_KM, w=W_HERO_ISLAND, grid=GRID_ISLAND_M, hero=True),
    dict(id='naxos',   shape=('land', (36.905, 25.325, 37.215, 25.612)), h=5, v=3, blend_km=BLEND_KM, w=W_HERO_ISLAND, grid=GRID_ISLAND_M, hero=True),
    dict(id='thera',   shape=('disc', (36.407, 25.405), 8.8), h=5, v=3, blend_km=BLEND_KM, w=W_HERO_ISLAND, grid=GRID_ISLAND_M, hero=True),   # the ring of islands and the water inside it, as one
    dict(id='delos',   shape=('land', (37.36, 25.195, 37.445, 25.285)), h=5, v=3, blend_km=2.0, w=W_HERO_ISLAND, grid=GRID_ISLAND_M, hero=True),
    dict(id='knossos_valley', shape=('capsule', 'juktas', 'knossos', 2.5), h=3, v=2, blend_km=4.0, w=W_VALLEY, grid=GRID_HERO_M, debuild=True),
    dict(id='knossos', shape=('capsule', 'knossos', 'amnisos', 0.6), h=1, v=1, blend_km=2.0, wreach_km=1.5, w=W_CORE_RING, grid=GRID_HERO_M, rigid=True, core=True, debuild=True),
    dict(id='ikaria_fall', shape=('disc', 'ikaria', 0.5), h=1, v=1, blend_km=3.0, wreach_km=2.5, w=W_CORE_RING, grid=GRID_HERO_M, rigid=True, core=True),
    # Athens: the basin from the sea at Phaleron to Parnitha and all of that mountain (on which Olympus stands), the
    # Acropolis and the settlement round it at full size, and the top of Olympus at full size
    dict(id='athens_valley', shape=('capsule', (37.94, 23.71), 'olympus', 9.0), h=3, v=2, blend_km=4.0, w=W_VALLEY, grid=GRID_BASIN_M, debuild=True, only=('greece',)),
    dict(id='athens', shape=('disc', 'athens', 0.4), h=1, v=1, blend_km=1.5, wreach_km=1.0, w=W_CORE_RING, grid=GRID_HERO_M, rigid=True, core=True, debuild=True, only=('greece',)),
    dict(id='olympus', shape=('disc', 'olympus', 0.35), h=1, v=1, blend_km=1.5, wreach_km=1.0, w=W_CORE_RING, grid=GRID_HERO_M, rigid=True, core=True, only=('greece',)),
]

# The Olympus exception, applied last to the heights: on the mountain named here the vertical scale is raised, most at
# the summit and by nothing at radius_km from it (eased, so there is no cliff at its edge), by just as much as makes the
# processed summit stand above_sea_m above the sea in the game. ring: the cloud ring, where a flier's wax starts to
# melt, is this share of the way from the sea to the summit.
MOUNT = dict(site='olympus', above_sea_m=2917.0, radius_km=9.0, ring=0.62)
# A table for the gods' house at the very top: an ellipse centred on the summit, level at the summit's height, eased into
# the slopes round it. A game-space edit, made after everything else.
TABLE = dict(site='olympus', east_west_m=460.0, north_south_m=380.0, ease_m=60.0)

SLOPE_CAP_PASSES = 8                    # the slope cap (max_slope_deg) is worked toward in this many passes at most,
SLOPE_CAP_SPREAD_M = 200.0              # each easing the vertical scale down over this far round every too-steep sample
SLOPE_CAP_SMOOTH_M = 150.0              # and smoothing it over this,
SLOPE_CAP_FLOOR = 0.15                  # never to less than this share of the zone's own vertical scale
SLOPE_CAP_DONE = 0.002                  # done when less than this share of capped land is still over the cap by 5%

# Twelve Titans turned to stone, standing about the country as landmarks: (id, lat, lon, wade). wade: it stands in the
# sea, in water no deeper than TITAN_WADE_MAX_M in the game (the point is moved to the nearest such water).
TITANS = [
    ('kronos', 35.9, 25.3, False),          # in the sea between Crete and Thera
    ('okeanos', 36.9, 20.9, False),         # open sea west of the Peloponnese
    ('hyperion', 36.3, 27.8, False),        # Rhodes's west shore
    ('iapetos', 39.5, 22.2, False),         # the plain of Thessaly
    ('koios', 37.38, 25.33, True),          # beside Delos
    ('krios', 37.93, 23.05, False),         # the Isthmus of Corinth
    ('themis', 38.45, 22.55, False),        # below Delphi
    ('rhea', 35.31, 25.6, True),            # north Crete near Malia, just offshore
    ('mnemosyne', 38.13, 24.02, True),      # the bay of Marathon
    ('phoibe', 37.55, 26.3, True),          # off Ikaria's south coast
    ('tethys', 40.2, 25.3, True),           # the Aegean north of Lemnos
    ('theia', 36.42, 22.5, False),          # Cape Tainaron
]
TITAN_WADE_MAX_M, TITAN_WADE_MIN_M = 40.0, 4.0
# Burnt country from the night before: a disc of land (its centre on land, a little way in from the shore where there is
# room) by each Titan that stands on land or within SCAR_NEAR_M of it, and these besides (name, lat, lon, radius).
SCAR_TITAN_R_M = 500.0
SCAR_NEAR_M = 1500.0
SCAR_INLAND_M = 150.0
SCARS = [
    ('north-west of Athens, between the city and Parnitha', 38.06, 23.67, 700.0),
    ('east of Knossos', 35.292, 25.215, 700.0),
    ("Naxos's west coast", 37.06, 25.385, 700.0),
]

# ---- heights -----------------------------------------------------------------------------------------------------------
# Period edits, made on the real ground before it is warped. (shape, operation, why). Kept short and honest: only what is
# plainly later than 1400 BC and plainly visible from the air.
#   inpaint: the ground inside is filled in from its rim.   to_sea: it becomes sea.   drain: a lake becomes its valley.
EDITS = [
    (('polygon', [(35.3452, 25.1640), (35.3452, 25.1880), (35.3420, 25.1930), (35.3350, 25.1915), (35.3330, 25.1800), (35.3340, 25.1640)]),
     'inpaint', "Heraklion airport: the runway's platform, cut into the slope and built out over the shore"),
    (('polygon', [(35.3426, 25.1330), (35.3462, 25.1330), (35.3558, 25.1550), (35.3540, 25.1595), (35.3462, 25.1595), (35.3432, 25.1500)]),
     'to_sea', "Heraklion's modern port: the long breakwater and the filled quays"),
    (('disc', (36.4049, 25.3984), 1.5), 'to_sea', 'Nea Kameni: lava of the last 450 years inside the caldera of Thera'),
    (('disc', (36.3970, 25.3790), 0.85), 'to_sea', 'Palea Kameni: lava of Roman times'),
    (('disc', (35.2765, 24.5765), 1.6), 'drain', 'Potami reservoir, Amari (dam of 2008)'),
    (('disc', (35.1005, 24.8610), 1.6), 'drain', 'Faneromeni reservoir, Mesara (dam of 2005)'),
    (('disc', (35.0418, 25.6988), 1.2), 'drain', 'Bramiana reservoir, Ierapetra (dam of 1986)'),
    (('disc', (35.2471, 25.4046), 0.8), 'drain', 'Aposelemis reservoir (dam of 2012)'),
]
DRAIN_SLOPE = 0.04                      # a drained lake's floor falls this steeply from its shore

SEA_LOWER_M = 3.0                       # the sea stood about this much lower against central and eastern Crete
SEA_LOWER_BOX = (34.80, 24.75, 35.70, 26.40)   # (south, west, north, east)
SEA_LOWER_EASE_KM = 30.0                # eased to nothing over this distance
SHELF_SLOPE = 0.02                      # the shore gained by it: the made-up seabed's slope in real space

DEBUILD_OPEN_M = 90.0                   # hero zones: buildings are taken off the surface model by an opening this wide,
DEBUILD_SMOOTH_M = 45.0                 # then a smoothing,
DEBUILD_T0, DEBUILD_T1 = 1.0, 4.0       # blended in where the surface stood this many metres proud of the opening
DEBUILD_SLOPE0, DEBUILD_SLOPE1 = 0.35, 0.7   # and not at all where the ground itself is this steep (a crag is not a building)
DEBUILD_EASE_M = 500.0                  # eased to nothing this far outside the zone

SEABED_SLOPE_MIN = 0.03                 # the made-up seabed, in game space (the game samples about 32 m of depth near shores): its slope off a flat shore at 1:1 (times across/up elsewhere),
SEABED_SLOPE_MAX = 0.60                 # off the steepest,
SEABED_SLOPE_GAIN = 0.8                 # and how much of the coast's own slope it takes
SEABED_COAST_M = 150.0                  # the coast's slope is read over this much land behind the shore (game metres)
SEABED_BLEND_M = 300.0                  # one shore's seabed slope eases into its neighbour's over this distance
COAST_MIN_M = 0.3                       # land is never lower than this above the water
SEA_MIN_DEPTH_M = 0.5                   # nor the sea shallower than this
EDGE_SEA_M = 400.0                      # the map's rim is sea: land is let down to nothing this close to the box's edge,
EDGE_FADE_M = 1600.0                    # starting this far in,
EDGE_DEEP_M = 300.0                     # and the last of the rim is the deep floor exactly

CORE_DENOISE_M = 45.0                   # 1:1 cores: flats are smoothed over this distance
CORE_FLAT_SLOPE0, CORE_FLAT_SLOPE1 = 0.06, 0.20   # (flat below the first, left alone above the second)
NOISE_WAVE_M = 50.0                     # made-up detail: the longest wave, under the 60 m the data cannot show
NOISE_OCTAVES = 2
NOISE_FLAT_M, NOISE_CLIFF_M = 0.3, 3.0  # its height on flats and on cliffs
NOISE_SLOPE0, NOISE_SLOPE1 = 0.1, 1.0
NOISE_SHORE_M = 4.0                     # and it is nothing at the waterline, full this far above it
NOISE_SEED = 1400

LOD_MAX_BIAS = 0.6                      # coarser levels: how far toward the highest of the samples a land sample leans
LOD_LAND_SHARE = 0.25                   # and how much of its neighbourhood must be land for it to be land

# ---- tests -----------------------------------------------------------------------------------------------------------
CORE_SV_MIN, CORE_SV_MAX = 0.98, 1.02   # a core's Jacobian
CORE_PAIRS, CORE_PAIR_TOL = 2000, 0.02  # random pairs in a core: game distance against the ellipsoid
HERO_FIT_MAX = 0.005                    # a hero island's coast against a plain scaled copy: RMS over its length
HERO_PIECE_MIN = 0.1                    # (the pieces of it at least this share of its largest piece: Delos and Rheneia both, not a rock offshore)
ROUND_REAL_M, ROUND_GAME_M = 30.0, 10.0
ROUND_POINTS = 20000
FLIGHT_FROM, FLIGHT_TO = 'knossos', 'ikaria'
FLIGHT_MIN_M, FLIGHT_MAX_M = 15400.0, 19200.0   # four to five minutes at the bird's 64 m/s
CRUISE = 64.0
TILE_DECODE_TOL = 0.025                 # a tile read back is within this of what was put in (half a step)

# ---- pictures ----------------------------------------------------------------------------------------------------------
PICTURE_MAX_BYTES = 2_000_000
PICTURE_EDITS = {'heraklion': (35.315, 25.105, 35.365, 25.225), 'thera': (36.32, 25.31, 36.49, 25.50)}   # before and after, in real space (south, west, north, east)
PICTURE_CLOSEUPS = {'knossos': ('knossos_valley', 'knossos'), 'ikaria': ('ikaria', 'ikaria_fall'),       # close-ups of these zones (or the mountain), in game space
                    'athens': ('athens_valley', 'athens'), 'olympus': ('mount',)}
PICTURE_CAP = dict(name='mainland', box=(36.35, 21.55, 38.35, 23.25))   # the slope cap, with and without: this stretch (the Peloponnese)
PICTURE_MAX_PX = 1800                   # the whole-map relief is drawn from the finest level that fits in this
PICTURE_MARGIN_M = 700.0
GRATICULE_DEG = 0.25
SCALE_BAR_M = 5000.0
SUN_AZIMUTH, SUN_ALTITUDE = 315.0, 42.0

CREDITS = [
    'Elevation: produced using Copernicus WorldDEM-30 and WorldDEM-90 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH '
    '2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.',
    'The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any '
    'use of the Copernicus WorldDEM-30 and WorldDEM-90.',
    'This map is a derived work: the ground is rescaled, edited to about 1400 BC and in places invented. It is not a survey.',
]


def constants():
    """Every constant above, as plain data for the manifest."""
    return {k: v for k, v in globals().items() if k.isupper() and k != 'CACHE'}
