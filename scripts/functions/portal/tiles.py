import io
import math
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests
from PIL import Image

from functions.http import get_with_retry
from variables import config

GRID_LEFT, GRID_TOP = -285401.92, 903401.92
LEVEL0_RESOLUTION = 3440.64
TILE_PIXELS = 256


def fetch_area(parts, bounds_rd):
    resolution = LEVEL0_RESOLUTION / 2 ** config.TILE_MATRIX
    span = resolution * TILE_PIXELS
    columns, rows = find_tile_ranges(bounds_rd, span)
    canvas = Image.new("RGBA", (len(columns) * TILE_PIXELS, len(rows) * TILE_PIXELS))
    client = requests.Session()
    jobs = [(part, column, row) for part in parts for column in columns for row in rows]

    with ThreadPoolExecutor(max_workers=8) as pool:
        for (_, column, row), tile in zip(jobs, pool.map(lambda job: fetch_tile(client, job), jobs)):
            offset = ((column - columns[0]) * TILE_PIXELS, (row - rows[0]) * TILE_PIXELS)
            canvas.alpha_composite(tile, offset)

    origin = (GRID_LEFT + columns[0] * span, GRID_TOP - rows[0] * span, resolution)
    return np.array(canvas), origin


def find_tile_ranges(bounds_rd, span):
    left, bottom, right, top = bounds_rd
    columns = range(math.floor((left - GRID_LEFT) / span),
                    math.floor((right - GRID_LEFT) / span) + 1)
    rows = range(math.floor((GRID_TOP - top) / span),
                 math.floor((GRID_TOP - bottom) / span) + 1)
    return columns, rows


def fetch_tile(client, job):
    part, column, row = job
    response = get_with_retry(client, part["service"], params={
        "SERVICE": "WMTS", "REQUEST": "GetTile", "VERSION": "1.0.0",
        "LAYER": part["layer"], "STYLE": "default", "FORMAT": "image/png",
        "TILEMATRIXSET": "EPSG:28992", "TILEMATRIX": f"{config.TILE_MATRIX:02d}",
        "TILECOL": column, "TILEROW": row,
    })
    if "image" not in response.headers.get("content-type", ""):
        raise RuntimeError(f"No image for {part['layer']}: {response.text[:300]}")
    return Image.open(io.BytesIO(response.content)).convert("RGBA")
