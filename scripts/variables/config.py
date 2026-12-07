from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SITES_CSV = DATA / "datacenters.csv"
SCENES_DIR = DATA / "imagery"
OUTPUT_DIR = DATA / "output"
OVERRIDES_JSON = ROOT / "variables" / "scene_overrides.json"
EXCLUDED_SITES_JSON = ROOT / "variables" / "excluded_sites.json"

STAC_URL = "https://api.satellietdataportaal.nl/v2/stac"
YEARS = [2021, 2022, 2023, 2024, 2025]

DEFAULT_HALF_SIZE_M = 1000
HALF_SIZE_M = {"3": 1250, "4": 1500}

RESOLUTION_M = 0.5
TILE_MATRIX = 13
MIN_COVERAGE = 0.98
MAX_SCENE_CLOUD = 30
PREFERRED_MONTHS = [5, 6, 7, 8, 9, 4]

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
MIN_CHANGE_M2 = 200
