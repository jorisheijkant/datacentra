import json

import numpy as np
import rasterio.features
from PIL import Image
from shapely.geometry import shape
from shapely.ops import transform

from functions.geo import TO_RD, TO_WGS84
from functions.sites import load_excluded_ids


def save_preview(path, rgb):
    Image.fromarray(rgb).save(path, quality=88)


def save_overlay(path, features, scene):
    size = scene["valid"].shape
    overlay = np.zeros((*size, 4), np.uint8)
    if features:
        polygons = [transform(TO_RD.transform, shape(f["geometry"])) for f in features]
        kept = rasterio.features.rasterize(polygons, out_shape=size,
                                           transform=scene["transform"])
        overlay[kept > 0] = (255, 40, 40, 150)
    Image.fromarray(overlay).save(path)


def save_geojson(path, features):
    path.write_text(json.dumps({"type": "FeatureCollection", "features": features}))


def update_summary(path, site, results):
    summary = json.loads(path.read_text()) if path.exists() else {}
    for site_id in load_excluded_ids():
        summary.pop(site_id, None)
    left, bottom, right, top = site["bounds_rd"]
    corners = ((left, top), (right, top), (right, bottom), (left, bottom))
    summary[site["id"]] = {
        "name": site["name"], "operator": site["operator"],
        "lat": float(site["lat"]), "lon": float(site["lon"]),
        "bounds_rd": site["bounds_rd"],
        "corners_wgs84": [TO_WGS84.transform(x, y) for x, y in corners],
        **results,
    }
    path.write_text(json.dumps(summary, indent=2))
