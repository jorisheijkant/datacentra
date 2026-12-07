from tqdm import tqdm

from functions.detection import build_feature, create_change_mask, extract_changes
from functions.outputs import save_geojson, save_overlay, save_preview, update_summary
from functions.rasters import read_scene
from variables import config


def analyse_site(detector, site):
    folder = config.OUTPUT_DIR / site["id"]
    folder.mkdir(parents=True, exist_ok=True)
    scenes = load_scenes(site["id"])
    for year, scene in scenes.items():
        save_preview(folder / f"{year}.jpg", scene["rgb"])

    features, totals = [], {}
    for years in list_year_pairs(sorted(scenes)):
        found = compare_years(detector, site, [scenes[year] for year in years], years)
        save_overlay(folder / f"change_{years[0]}_{years[1]}.png", found, scenes[years[1]])
        features += found
        label = f"{years[0]}-{years[1]}"
        totals[label] = {"count": len(found),
                         "area_m2": sum(f["properties"]["area_m2"] for f in found)}
        tqdm.write(f"{site['id']:>2} {label}: {totals[label]}")

    save_geojson(folder / "changes.geojson", features)
    images = {year: scene["meta"] for year, scene in scenes.items()}
    update_summary(config.OUTPUT_DIR / "summary.json", site,
                   {"images": images, "changes": totals})


def load_scenes(site_id):
    folder = config.SCENES_DIR / site_id
    return {year: read_scene(site_id, year) for year in config.YEARS
            if (folder / f"{year}.tif").exists()}


def list_year_pairs(years):
    pairs = list(zip(years, years[1:]))
    if len(years) > 2:
        pairs.append((years[0], years[-1]))
    return pairs


def compare_years(detector, site, scenes, years):
    before, after = scenes
    probability = detector.predict(before["rgb"], after["rgb"])
    mask = create_change_mask(probability, before["valid"] & after["valid"])
    changes = extract_changes(mask, probability, after["transform"])
    return [build_feature(change, site, years) for change in changes]
