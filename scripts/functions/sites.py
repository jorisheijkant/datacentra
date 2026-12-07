import csv
import json

from functions.geo import TO_RD
from variables import config


def load_sites(ids=None):
    with open(config.SITES_CSV, newline="") as file:
        sites = list(csv.DictReader(file))
    excluded = load_excluded_ids()
    return [add_bounds(site) for site in sites
            if site["id"] not in excluded and (not ids or site["id"] in ids)]


def load_excluded_ids():
    return set(json.loads(config.EXCLUDED_SITES_JSON.read_text()))


def add_bounds(site):
    half = config.HALF_SIZE_M.get(site["id"], config.DEFAULT_HALF_SIZE_M)
    x, y = (round(value) for value in TO_RD.transform(float(site["lon"]), float(site["lat"])))
    return {**site, "bounds_rd": (x - half, y - half, x + half, y + half)}
