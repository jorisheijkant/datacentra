"""Satellietdataportaal: scene search (STAC, needs login) and tiles (WMTS)."""
import io
import math
import os
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests
from dotenv import load_dotenv
from PIL import Image
from shapely.geometry import box, shape
from shapely.ops import transform, unary_union

from functions.sites import TO_RD, TO_WGS84
from variables import config

# RD New tile grid, from the service's GetCapabilities
GRID_LEFT, GRID_TOP = -285401.92, 903401.92
LEVEL0_RES = 3440.64
TILE_PX = 256


def session():
    load_dotenv(config.ROOT / ".env")
    s = requests.Session()
    s.auth = (os.environ["PORTAL_USERNAME"], os.environ["PORTAL_PASSWORD"])
    return s


def get_with_retry(client, url, **kwargs):
    error = None
    for attempt in range(6):
        try:
            r = client.get(url, timeout=120, **kwargs)
            if r.status_code < 500:
                r.raise_for_status()
                return r
            error = f"{r.status_code} {r.text[:300]}"
        except (requests.ConnectionError, requests.Timeout) as exc:
            error = str(exc)
        time.sleep(2 ** attempt)
    raise RuntimeError(f"Giving up on {url}: {error}")


def search_year(s, bounds_rd, year):
    """All scenes with an RGB map layer that touch the area in one year."""
    w, sth = TO_WGS84.transform(bounds_rd[0], bounds_rd[1])
    e, n = TO_WGS84.transform(bounds_rd[2], bounds_rd[3])
    items = get_with_retry(s, f"{config.STAC_URL}/search", params={
        "bbox": f"{w},{sth},{e},{n}",
        "datetime": f"{year}-01-01T00:00:00Z/{year}-12-31T23:59:59Z",
        "limit": 500,
    }).json()["features"]

    scenes = []
    for item in items:
        if not item["collection"].startswith(("SuperView", "Pleiades")):
            continue
        layer = next((l for l in item["links"] if l["rel"] == "wmts"
                      and l.get("href") and l["href"].rstrip("/").endswith("-RGB/service")), None)
        if layer is None or max(a["gsd"] for a in item["assets"].values()) > 2:
            continue
        props = item["properties"]
        scenes.append({
            "id": item["id"],
            "date": props["datetime"][:10],
            "sensor": props["sensorname"],
            "cloud": props.get("eo:cloud_cover_scene"),
            "offnadir": props.get("offnadir"),
            "service": layer["href"],
            "layer": layer["wmts:layer"],
            "footprint": transform(TO_RD.transform, shape(item["geometry"])),
        })
    return scenes


def rank_dates(scenes, bounds_rd):
    """Group scene parts per sensor and date, drop unusable ones, best first."""
    area = box(*bounds_rd)
    groups = {}
    for sc in scenes:
        if sc["footprint"].intersects(area):
            groups.setdefault((sc["date"], sc["sensor"]), []).append(sc)

    ranked = []
    for (date, sensor), parts in groups.items():
        coverage = unary_union([p["footprint"] for p in parts]).intersection(area).area / area.area
        cloud = max(100 if p["cloud"] is None else p["cloud"] for p in parts)
        offnadir = max(abs(p["offnadir"] or 30) for p in parts)
        if coverage < config.MIN_COVERAGE or cloud > config.MAX_SCENE_CLOUD:
            continue
        month = int(date[5:7])
        season = (config.PREFERRED_MONTHS.index(month)
                  if month in config.PREFERRED_MONTHS else 12)
        # lower is better: clouds weigh most, then season, then viewing angle
        score = cloud * 1.0 + season * 3.0 + offnadir * 0.5
        ranked.append({"date": date, "sensor": sensor, "cloud": cloud,
                       "offnadir": offnadir, "score": score, "parts": parts})
    return sorted(ranked, key=lambda g: g["score"])


def fetch_area(parts, bounds_rd):
    """Download and mosaic WMTS tiles. Returns RGBA array and its (left, top, res)."""
    res = LEVEL0_RES / 2 ** config.TILE_MATRIX
    span = res * TILE_PX
    left, bottom, right, top = bounds_rd
    cols = range(math.floor((left - GRID_LEFT) / span), math.floor((right - GRID_LEFT) / span) + 1)
    rows = range(math.floor((GRID_TOP - top) / span), math.floor((GRID_TOP - bottom) / span) + 1)
    canvas = Image.new("RGBA", (len(cols) * TILE_PX, len(rows) * TILE_PX))
    http = requests.Session()  # tiles need no login

    def tile(job):
        part, col, row = job
        r = get_with_retry(http, part["service"], params={
            "SERVICE": "WMTS", "REQUEST": "GetTile", "VERSION": "1.0.0",
            "LAYER": part["layer"], "STYLE": "default", "FORMAT": "image/png",
            "TILEMATRIXSET": "EPSG:28992", "TILEMATRIX": f"{config.TILE_MATRIX:02d}",
            "TILECOL": col, "TILEROW": row,
        })
        if "image" not in r.headers.get("content-type", ""):
            raise RuntimeError(f"No image for {part['layer']}: {r.text[:300]}")
        return col, row, Image.open(io.BytesIO(r.content)).convert("RGBA")

    jobs = [(p, c, r) for p in parts for c in cols for r in rows]
    with ThreadPoolExecutor(max_workers=8) as pool:
        for col, row, img in pool.map(tile, jobs):
            canvas.alpha_composite(img, ((col - cols[0]) * TILE_PX, (row - rows[0]) * TILE_PX))

    origin = (GRID_LEFT + cols[0] * span, GRID_TOP - rows[0] * span, res)
    return np.array(canvas), origin
