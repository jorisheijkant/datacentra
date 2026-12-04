"""Settings shared by all scripts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SITES_CSV = DATA / "datacenters.csv"
SCENES_DIR = DATA / "imagery"          # one GeoTIFF per site per year
OUTPUT_DIR = DATA / "output"           # change maps, previews, GeoJSON
OVERRIDES_JSON = ROOT / "variables" / "scene_overrides.json"

STAC_URL = "https://api.satellietdataportaal.nl/v2/stac"
YEARS = [2021, 2022, 2023, 2024, 2025]

# Square area around each site: half the side length, in metres.
DEFAULT_HALF_SIZE_M = 1000
HALF_SIZE_M = {"3": 1250, "4": 1500}   # these two have imprecise coordinates

RESOLUTION_M = 0.5                     # LEVIR-CD, which the model was trained on, is 0.5 m
TILE_MATRIX = 13                       # RD New WMTS level, 0.42 m/pixel
MIN_COVERAGE = 0.98                    # share of the area a scene date must fill
MAX_SCENE_CLOUD = 30                   # percent, as reported for the whole scene
PREFERRED_MONTHS = [5, 6, 7, 8, 9, 4]  # best first; the rest rank lower

# ChangeFormer
CF_REPO = "https://github.com/wgcban/ChangeFormer"
CF_COMMIT = "afd1b7ed640aa265a2c730de958416ae7356a2f9"
CF_DIR = DATA / "ChangeFormer"
CHECKPOINT = DATA / "models" / "levir" / "best_ckpt.pt"
CHECKPOINT_URL = (
    "https://github.com/wgcban/ChangeFormer/releases/download/v0.1.0/"
    "CD_ChangeFormerV6_LEVIR_b16_lr0.0001_adamw_train_test_200_linear_ce_"
    "multi_train_True_multi_infer_False_shuffle_AB_False_embed_dim_256.zip"
)
PATCH = 256
STRIDE = 128
BATCH = 8
THRESHOLD = 0.5
MIN_CHANGE_M2 = 200                    # smaller blobs are mostly noise
