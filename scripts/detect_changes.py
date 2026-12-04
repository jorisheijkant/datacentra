"""Step 2: run ChangeFormer on year pairs and write polygons, masks and previews."""
import argparse
import json

import cv2
import numpy as np
import rasterio
import rasterio.features
from PIL import Image
from rasterio.features import shapes
from shapely.geometry import Point, mapping, shape
from shapely.ops import transform

from classes.change_detector import ChangeDetector
from functions.sites import TO_RD, TO_WGS84, load_sites
from variables import config


def read(site_id, year):
    path = config.SCENES_DIR / site_id / f"{year}.tif"
    if not path.exists():
        return None
    with rasterio.open(path) as src:
        data = src.read()
        return np.moveaxis(data[:3], 0, -1), data[3] > 0, src.transform


def clean(prob, valid):
    mask = ((prob >= config.THRESHOLD) & valid).astype(np.uint8)
    return cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))


def polygons(mask, prob, geo_transform, site, pair):
    centre = Point(TO_RD.transform(float(site["lon"]), float(site["lat"])))
    count, labels = cv2.connectedComponents(mask, connectivity=8)
    features = []
    for geom, value in shapes(labels.astype(np.int32), mask=mask > 0,
                              connectivity=8, transform=geo_transform):
        poly = shape(geom)
        if poly.area < config.MIN_CHANGE_M2:
            continue
        features.append({
            "type": "Feature",
            "geometry": mapping(transform(TO_WGS84.transform, poly.simplify(0.5))),
            "properties": {
                "site_id": int(site["id"]), "from": pair[0], "to": pair[1],
                "area_m2": round(poly.area),
                "confidence": round(float(prob[labels == int(value)].mean()), 3),
                "distance_m": round(poly.distance(centre)),
            },
        })
    return features


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sites", nargs="*", help="site ids (default: all)")
    args = ap.parse_args()

    years = config.YEARS
    pairs = list(zip(years, years[1:])) + [(years[0], years[-1])]
    detector = ChangeDetector()
    summary_file = config.OUTPUT_DIR / "summary.json"
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = json.loads(summary_file.read_text()) if summary_file.exists() else {}

    for site in load_sites(args.sites):
        out = config.OUTPUT_DIR / site["id"]
        out.mkdir(exist_ok=True)
        images, metas = {}, {}
        for year in years:
            loaded = read(site["id"], year)
            if loaded is None:
                continue
            images[year] = loaded
            Image.fromarray(loaded[0]).save(out / f"{year}.jpg", quality=88)
            metas[year] = json.loads(
                (config.SCENES_DIR / site["id"] / f"{year}.json").read_text())

        features, totals = [], {}
        for a, b in pairs:
            if a not in images or b not in images:
                continue
            prob = detector.predict(images[a][0], images[b][0])
            mask = clean(prob, images[a][1] & images[b][1])
            found = polygons(mask, prob, images[b][2], site, (a, b))
            features += found
            totals[f"{a}-{b}"] = {"count": len(found),
                                  "area_m2": sum(f["properties"]["area_m2"] for f in found)}
            # red overlay on the later image, only for blobs that made the size cut
            kept = rasterio.features.rasterize(
                [transform(TO_RD.transform, shape(f["geometry"])) for f in found],
                out_shape=mask.shape, transform=images[b][2]) if found else np.zeros_like(mask)
            overlay = np.zeros((*mask.shape, 4), np.uint8)
            overlay[kept > 0] = (255, 40, 40, 150)
            Image.fromarray(overlay).save(out / f"change_{a}_{b}.png")
            print(f"{site['id']:>2} {a}-{b}: {totals[f'{a}-{b}']}", flush=True)

        (out / "changes.geojson").write_text(
            json.dumps({"type": "FeatureCollection", "features": features}))
        left, bottom, right, top = site["bounds_rd"]
        summary[site["id"]] = {
            "name": site["name"], "operator": site["operator"],
            "lat": float(site["lat"]), "lon": float(site["lon"]),
            "bounds_rd": site["bounds_rd"],
            "corners_wgs84": [TO_WGS84.transform(x, y) for x, y in
                              ((left, top), (right, top), (right, bottom), (left, bottom))],
            "images": metas, "changes": totals,
        }
        summary_file.write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
