import cv2
import numpy as np
from rasterio.features import shapes
from shapely.geometry import Point, mapping, shape
from shapely.ops import transform

from functions.geo import TO_RD, TO_WGS84
from variables import config


def create_change_mask(probability, valid):
    mask = ((probability >= config.THRESHOLD) & valid).astype(np.uint8)
    return cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))


def extract_changes(mask, probability, geo_transform):
    _, labels = cv2.connectedComponents(mask, connectivity=8)
    changes = []
    for geometry, label in shapes(labels.astype(np.int32), mask=mask > 0,
                                  connectivity=8, transform=geo_transform):
        polygon = shape(geometry)
        if polygon.area >= config.MIN_CHANGE_M2:
            confidence = float(probability[labels == int(label)].mean())
            changes.append((polygon, confidence))
    return changes


def build_feature(change, site, years):
    polygon, confidence = change
    centre = Point(TO_RD.transform(float(site["lon"]), float(site["lat"])))
    return {
        "type": "Feature",
        "geometry": mapping(transform(TO_WGS84.transform, polygon.simplify(0.5))),
        "properties": {
            "site_id": int(site["id"]), "from": years[0], "to": years[1],
            "area_m2": round(polygon.area),
            "confidence": round(confidence, 3),
            "distance_m": round(polygon.distance(centre)),
            "outline_rd": list_rings(polygon.simplify(0.5)),
        },
    }


def list_rings(polygon):
    rings = [polygon.exterior, *polygon.interiors]
    return [[[round(x, 1), round(y, 1)] for x, y in ring.coords] for ring in rings]
