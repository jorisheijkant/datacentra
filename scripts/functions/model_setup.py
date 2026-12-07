import shutil
import subprocess
import urllib.request
import zipfile

from variables import config


def clone_model_code():
    subprocess.run(["git", "clone", "-q", config.CF_REPO, str(config.CF_DIR)], check=True)
    subprocess.run(["git", "-C", str(config.CF_DIR), "checkout", "-q", config.CF_COMMIT],
                   check=True)


def download_checkpoint():
    config.CHECKPOINT.parent.mkdir(parents=True, exist_ok=True)
    archive = config.CHECKPOINT.with_suffix(".zip")
    print("Downloading checkpoint (about 1 GB)...")
    urllib.request.urlretrieve(config.CHECKPOINT_URL, archive)
    extract_checkpoint(archive)
    archive.unlink()


def extract_checkpoint(archive):
    with zipfile.ZipFile(archive) as bundle:
        name = next(n for n in bundle.namelist() if n.endswith("/best_ckpt.pt"))
        with bundle.open(name) as source, open(config.CHECKPOINT, "wb") as target:
            shutil.copyfileobj(source, target)
