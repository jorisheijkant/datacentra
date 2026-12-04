"""Step 0: fetch the ChangeFormer code (pinned commit) and the LEVIR-CD checkpoint."""
import shutil
import subprocess
import urllib.request
import zipfile

from variables import config


def main():
    if not config.CF_DIR.exists():
        subprocess.run(["git", "clone", "-q", config.CF_REPO, str(config.CF_DIR)], check=True)
        subprocess.run(["git", "-C", str(config.CF_DIR), "checkout", "-q", config.CF_COMMIT],
                       check=True)
    if not config.CHECKPOINT.exists():
        config.CHECKPOINT.parent.mkdir(parents=True, exist_ok=True)
        archive = config.CHECKPOINT.with_suffix(".zip")
        print("Downloading checkpoint (about 1 GB)...")
        urllib.request.urlretrieve(config.CHECKPOINT_URL, archive)
        with zipfile.ZipFile(archive) as z:
            name = next(n for n in z.namelist() if n.endswith("/best_ckpt.pt"))
            with z.open(name) as src, open(config.CHECKPOINT, "wb") as dst:
                shutil.copyfileobj(src, dst)
        archive.unlink()
    print("Model ready.")


if __name__ == "__main__":
    main()
