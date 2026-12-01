# Data sources

What the Greece map (`world/greece/`, built by `tools/terrain/build.py`) is made from. Written by
`tools/terrain/fetch.py` from `tools/terrain/sources.lock.json`; edit that script, not this file.

## Copernicus DEM GLO-30 (elevation)

- **Data set:** Copernicus DEM, GLO-30 instance: a digital surface model at 1 arc second (about 30 m), with its
  water body mask (WBM). Public release, as cloud-optimised GeoTIFF.
- **From:** the AWS open data bucket `copernicus-dem-30m` (https://registry.opendata.aws/copernicus-dem/), whole files.
- **Downloaded:** 2026-12-01. 19 elevation files and 19 water masks, 127.4 MB; 2 asked for and not there (squares that are all sea).
  Each file's address, size, server tag and SHA-256 is in `tools/terrain/sources.lock.json`.
- **Licence:** the Copernicus DEM licence for GLO-30 and GLO-90: free of charge, worldwide, for any use including
  commercial use and the making of derived works, provided the notice below goes with what is distributed. The
  licence text is linked from the registry page above. **Before the game earns money, read the licence itself and
  check the notice word for word: it is written here from memory, not copied from the document.**
- **Where it is used:** every height in `world/greece/<build>/L*/` and the coastlines, after being rescaled (a
  different scale across and up for each zone), edited to 1400 BC (see `EDITS` in `tools/terrain/config.py`), given
  an invented seabed, and in the 1:1 cores given invented fine detail. Nothing of it ships unaltered.
- **Attribution to ship (in the game's credits and with the tiles; it is also in each build's `manifest.json`):**

  > Elevation: produced using Copernicus WorldDEM-30 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
  > The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
  > This map is a derived work: the ground is rescaled, edited to about 1400 BC and in places invented. It is not a survey.

## Not used

- **OpenStreetMap, or any map service:** nothing is traced. Zone shapes and period edits are authored by hand as
  discs, capsules, polygons and "the land inside this box" in `tools/terrain/config.py`.
- **Sea-floor data:** none. The seabed is made up from distance to shore.
- **Pleiades (ancient places):** named as the source to check site coordinates against; not downloaded yet. Site
  coordinates are the brief's and are marked approximate in the manifest.
