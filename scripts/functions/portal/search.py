import os

import requests
from dotenv import load_dotenv
from shapely.geometry import shape
from shapely.ops import transform

from functions.geo import TO_RD, TO_WGS84
from functions.http import get_with_retry
from variables import config


def create_session():
    load_dotenv(config.ROOT / ".env")
    session = requests.Session()
    session.auth = (os.environ["PORTAL_USERNAME"], os.environ["PORTAL_PASSWORD"])
    return session


def search_scenes(session, bounds_rd, year):
    west, south = TO_WGS84.transform(bounds_rd[0], bounds_rd[1])
    east, north = TO_WGS84.transform(bounds_rd[2], bounds_rd[3])
    items = get_with_retry(session, f"{config.STAC_URL}/search", params={
        "bbox": f"{west},{south},{east},{north}",
        "datetime": f"{year}-01-01T00:00:00Z/{year}-12-31T23:59:59Z",
        "limit": 500,
    }).json()["features"]
    return [parse_scene(item) for item in items if is_usable_item(item)]


def find_rgb_layer(item):
    return next((link for link in item["links"] if link["rel"] == "wmts"
                 and link.get("href") and link["href"].rstrip("/").endswith("-RGB/service")), None)


def is_usable_item(item):
    return (item["collection"].startswith(("SuperView", "Pleiades"))
            and find_rgb_layer(item) is not None
            and max(asset["gsd"] for asset in item["assets"].values()) <= 2)


def parse_scene(item):
    layer, properties = find_rgb_layer(item), item["properties"]
    return {
        "id": item["id"],
        "date": properties["datetime"][:10],
        "sensor": properties["sensorname"],
        "cloud": properties.get("eo:cloud_cover_scene"),
        "offnadir": properties.get("offnadir"),
        "service": layer["href"],
        "layer": layer["wmts:layer"],
        "footprint": transform(TO_RD.transform, shape(item["geometry"])),
    }
