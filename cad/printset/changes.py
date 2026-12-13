"""Rebuild only the small replacement and addition packs."""

from argparse import ArgumentParser

from book import book
from build import build
from check import review
from selection import CHANGES

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "variant",
        nargs="?",
        choices=[*CHANGES, "rail350", "rail350-cut", "fitted", "fitted-cut"],
    )
    kind = parser.parse_args().variant
    for variant in [kind] if kind else CHANGES:
        build(variant)
        review(variant)
        book(variant)
