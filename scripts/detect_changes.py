import argparse

from tqdm import tqdm

from classes.change_detector import ChangeDetector
from functions.analysis import analyse_site
from functions.sites import load_sites


def parse_arguments():
    parser = argparse.ArgumentParser(description="Detect building changes between years.")
    parser.add_argument("--sites", nargs="*", help="site ids (default: all)")
    return parser.parse_args()


def main():
    arguments = parse_arguments()
    detector = ChangeDetector()
    for site in tqdm(load_sites(arguments.sites), desc="Sites", unit="site"):
        analyse_site(detector, site)


if __name__ == "__main__":
    main()
