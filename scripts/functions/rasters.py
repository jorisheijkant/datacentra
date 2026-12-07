import json

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject

from variables import config


def resample_to_grid(rgba, origin, bounds_rd):
    left, bottom, right, top = bounds_rd
    resolution = config.RESOLUTION_M
    width, height = round((right - left) / resolution), round((top - bottom) / resolution)
    grid = np.zeros((4, height, width), np.uint8)
    grid_transform = from_origin(left, top, resolution, resolution)
    reproject(
        source=np.moveaxis(rgba, -1, 0), destination=grid,
        src_transform=from_origin(origin[0], origin[1], origin[2], origin[2]),
        dst_transform=grid_transform,
        src_crs="EPSG:28992", dst_crs="EPSG:28992",
        src_alpha=4, dst_alpha=4, resampling=Resampling.average,
    )
    return grid, grid_transform


def write_scene(path, data, geo_transform):
    with rasterio.open(path, "w", driver="GTiff", width=data.shape[2],
                       height=data.shape[1], count=4, dtype="uint8",
                       crs="EPSG:28992", transform=geo_transform,
                       compress="deflate", photometric="RGB", alpha="YES") as target:
        target.write(data)


def read_scene(site_id, year):
    path = config.SCENES_DIR / site_id / f"{year}.tif"
    with rasterio.open(path) as source:
        data = source.read()
        return {
            "rgb": np.moveaxis(data[:3], 0, -1),
            "valid": data[3] > 0,
            "transform": source.transform,
            "meta": json.loads(path.with_suffix(".json").read_text()),
        }
