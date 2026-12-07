from shapely.geometry import box
from shapely.ops import unary_union

from variables import config


def rank_dates(scenes, bounds_rd):
    area = box(*bounds_rd)
    groups = {}
    for scene in scenes:
        if scene["footprint"].intersects(area):
            groups.setdefault((scene["date"], scene["sensor"]), []).append(scene)

    described = [describe_group(parts, area) for parts in groups.values()]
    usable = [group for group in described if is_usable_group(group)]
    return sorted(usable, key=score_group)


def describe_group(parts, area):
    footprint = unary_union([part["footprint"] for part in parts])
    return {
        "date": parts[0]["date"],
        "sensor": parts[0]["sensor"],
        "coverage": footprint.intersection(area).area / area.area,
        "cloud": max(100 if part["cloud"] is None else part["cloud"] for part in parts),
        "offnadir": max(abs(part["offnadir"] or 30) for part in parts),
        "parts": parts,
    }


def is_usable_group(group):
    return (group["coverage"] >= config.MIN_COVERAGE
            and group["cloud"] <= config.MAX_SCENE_CLOUD)


def score_group(group):
    month = int(group["date"][5:7])
    season = (config.PREFERRED_MONTHS.index(month)
              if month in config.PREFERRED_MONTHS else 12)
    return group["cloud"] * 1.0 + season * 3.0 + group["offnadir"] * 0.5
