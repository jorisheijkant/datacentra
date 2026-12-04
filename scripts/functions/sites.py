import csv

from pyproj import Transformer

from variables import config

TO_RD = Transformer.from_crs("EPSG:4326", "EPSG:28992", always_xy=True)
TO_WGS84 = Transformer.from_crs("EPSG:28992", "EPSG:4326", always_xy=True)


def load_sites(ids=None):
    """Read the data centre list and add each site's area of interest in RD New."""
    with open(config.SITES_CSV, newline="") as f:
        sites = list(csv.DictReader(f))
    for site in sites:
        half = config.HALF_SIZE_M.get(site["id"], config.DEFAULT_HALF_SIZE_M)
        x, y = TO_RD.transform(float(site["lon"]), float(site["lat"]))
        x, y = round(x), round(y)
        site["bounds_rd"] = (x - half, y - half, x + half, y + half)
    return [s for s in sites if not ids or s["id"] in ids]
