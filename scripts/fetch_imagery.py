import argparse

from tqdm import tqdm

from functions.downloading import download_year
from functions.portal.search import create_session
from functions.sites import load_sites
from variables import config


def parse_arguments():
    parser = argparse.ArgumentParser(description="Download the best image per site per year.")
    parser.add_argument("--sites", nargs="*", help="site ids (default: all)")
    parser.add_argument("--years", nargs="*", type=int, default=config.YEARS)
    parser.add_argument("--force", action="store_true", help="download again")
    return parser.parse_args()


def main():
    arguments = parse_arguments()
    session = create_session()
    for site in tqdm(load_sites(arguments.sites), desc="Sites", unit="site"):
        folder = config.SCENES_DIR / site["id"]
        folder.mkdir(parents=True, exist_ok=True)
        for year in tqdm(arguments.years, desc="Years", unit="year", leave=False):
            is_downloaded = (folder / f"{year}.json").exists()
            if arguments.force or not is_downloaded:
                download_year(session, site, year)


if __name__ == "__main__":
    main()
