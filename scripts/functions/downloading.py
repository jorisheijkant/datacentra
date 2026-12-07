import json

from tqdm import tqdm

from functions.portal.search import search_scenes
from functions.portal.tiles import fetch_area
from functions.ranking import rank_dates
from functions.rasters import resample_to_grid, write_scene
from variables import config


def download_year(session, site, year):
    folder = config.SCENES_DIR / site["id"]
    ranked = find_candidates(session, site, year)

    for group in ranked:
        scene = try_download(site, group)
        if scene:
            data, geo_transform, coverage = scene
            write_scene(folder / f"{year}.tif", data, geo_transform)
            write_metadata(folder / f"{year}.json", group, coverage, ranked)
            tqdm.write(f"{site['id']:>2} {year}: {group['date']} {group['sensor']} "
                  f"cloud {group['cloud']:.0f}% off-nadir {group['offnadir']:.0f}°")
            return

    tqdm.write(f"MISSING {site['id']} {year}: no usable scene")


def find_candidates(session, site, year):
    ranked = rank_dates(search_scenes(session, site["bounds_rd"], year), site["bounds_rd"])
    overrides = json.loads(config.OVERRIDES_JSON.read_text())
    wanted_date = overrides.get(site["id"], {}).get(str(year))
    return [group for group in ranked if not wanted_date or group["date"] == wanted_date]


def try_download(site, group):
    label = f"  {site['id']} {group['date']}"
    try:
        rgba, origin = fetch_area(group["parts"], site["bounds_rd"])
    except RuntimeError as exception:
        tqdm.write(f"{label}: {exception}")
        return None
    data, geo_transform = resample_to_grid(rgba, origin, site["bounds_rd"])
    coverage = float((data[3] > 0).mean())
    if coverage >= config.MIN_COVERAGE:
        return data, geo_transform, coverage
    tqdm.write(f"{label}: only {coverage:.0%} filled, next")
    return None


def write_metadata(path, group, coverage, ranked):
    path.write_text(json.dumps({
        "date": group["date"], "sensor": group["sensor"],
        "cloud_scene_pct": group["cloud"], "offnadir_deg": group["offnadir"],
        "coverage": round(coverage, 4),
        "layers": [part["layer"] for part in group["parts"]],
        "alternatives": [other["date"] for other in ranked if other is not group],
    }, indent=2))
