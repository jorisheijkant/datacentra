# Scripts

Downloads satellite images of data centre sites and detects new buildings between years.

## Running

Use the conda environment `geo`. Put your Satellietdataportaal login in `.env` (see `.env.example`).

```sh
conda activate geo
python setup_model.py      # model code and checkpoint, once
python fetch_imagery.py    # --sites 1 2, --years 2024, --force
python detect_changes.py   # --sites 1 2
```

The site list is `data/datacenters.csv`. All data and results stay in `data/`, which is not committed.

## Imagery

- Source: SuperView and Pleiades RGB layers of the Satellietdataportaal (search needs a login, tiles do not).
- Each site is a square around its coordinates: 2 x `DEFAULT_HALF_SIZE_M`, wider for sites in `HALF_SIZE_M` because their coordinates are imprecise.
- Tiles are taken at RD New level 13 (0.42 m) and resampled to a 0.5 m grid shared by all years. The model was trained on 0.5 m images (LEVIR-CD).
- One date is chosen per year. Lower score wins: cloud cover weighs most, then season (`PREFERRED_MONTHS`, best first), then viewing angle.
- To force a date, add it to `variables/scene_overrides.json`: `{"3": {"2023": "2023-05-01"}}`.

- Sites listed in `variables/excluded_sites.json` (with the reason) are skipped and kept out of the results.

## Detection

- Model: ChangeFormerV6, LEVIR-CD checkpoint, at a pinned commit.
- Images are processed in overlapping, mirror-padded patches that are blended to avoid seams.
- Compared pairs: each year with the next, plus the first with the last available year.
- Blobs smaller than `MIN_CHANGE_M2` are dropped as noise.

## Output (`data/output/`)

- `summary.json`: per site the position, image dates and totals per year pair.
- `<site>/changes.geojson`: one polygon per detected change, with area, confidence, distance to the site and the outline in RD New (`outline_rd`, used by the dashboard).
- `<site>/<year>.jpg` and `<site>/change_<from>_<to>.png`: preview and red overlay.
