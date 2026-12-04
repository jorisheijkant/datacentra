"""Step 1: download the best image per site per year as a 0.5 m RD New GeoTIFF."""
import argparse
import json

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject

from functions import portal
from functions.sites import load_sites
from variables import config


def to_grid(rgba, origin, bounds_rd):
    """Resample the tile mosaic onto the exact 0.5 m grid shared by all years."""
    left, bottom, right, top = bounds_rd
    res = config.RESOLUTION_M
    width, height = round((right - left) / res), round((top - bottom) / res)
    out = np.zeros((4, height, width), np.uint8)
    reproject(
        source=np.moveaxis(rgba, -1, 0), destination=out,
        src_transform=from_origin(origin[0], origin[1], origin[2], origin[2]),
        dst_transform=from_origin(left, top, res, res),
        src_crs="EPSG:28992", dst_crs="EPSG:28992",
        src_alpha=4, dst_alpha=4, resampling=Resampling.average,
    )
    return out, from_origin(left, top, res, res)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sites", nargs="*", help="site ids (default: all)")
    ap.add_argument("--years", nargs="*", type=int, default=config.YEARS)
    ap.add_argument("--force", action="store_true", help="download again")
    args = ap.parse_args()

    s = portal.session()
    overrides = json.loads(config.OVERRIDES_JSON.read_text())

    for site in load_sites(args.sites):
        folder = config.SCENES_DIR / site["id"]
        folder.mkdir(parents=True, exist_ok=True)
        for year in args.years:
            tif, meta_file = folder / f"{year}.tif", folder / f"{year}.json"
            if meta_file.exists() and not args.force:
                continue
            ranked = portal.rank_dates(portal.search_year(s, site["bounds_rd"], year),
                                       site["bounds_rd"])
            wanted = overrides.get(site["id"], {}).get(str(year))
            if wanted:
                ranked = [g for g in ranked if g["date"] == wanted]

            for group in ranked:
                try:
                    rgba, origin = portal.fetch_area(group["parts"], site["bounds_rd"])
                except RuntimeError as exc:
                    print(f"  {site['id']} {year} {group['date']}: {exc}")
                    continue
                data, transform = to_grid(rgba, origin, site["bounds_rd"])
                coverage = float((data[3] > 0).mean())
                if coverage >= config.MIN_COVERAGE:
                    break
                print(f"  {site['id']} {year} {group['date']}: only {coverage:.0%} filled, next")
            else:
                print(f"MISSING {site['id']} {year}: no usable scene")
                continue

            with rasterio.open(tif, "w", driver="GTiff", width=data.shape[2],
                               height=data.shape[1], count=4, dtype="uint8",
                               crs="EPSG:28992", transform=transform,
                               compress="deflate", photometric="RGB", alpha="YES") as dst:
                dst.write(data)
            meta_file.write_text(json.dumps({
                "date": group["date"], "sensor": group["sensor"],
                "cloud_scene_pct": group["cloud"], "offnadir_deg": group["offnadir"],
                "coverage": round(coverage, 4),
                "layers": [p["layer"] for p in group["parts"]],
                "alternatives": [g["date"] for g in ranked if g is not group],
            }, indent=2))
            print(f"{site['id']:>2} {year}: {group['date']} {group['sensor']} "
                  f"cloud {group['cloud']:.0f}% off-nadir {group['offnadir']:.0f}°", flush=True)


if __name__ == "__main__":
    main()
