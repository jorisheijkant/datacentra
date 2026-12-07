from functions.model_setup import clone_model_code, download_checkpoint
from variables import config


def main():
    if not config.CF_DIR.exists():
        clone_model_code()
    if not config.CHECKPOINT.exists():
        download_checkpoint()
    print("Model ready.")


if __name__ == "__main__":
    main()
