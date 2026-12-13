"""Rebuild only the small replacement and addition packs."""

from book import book
from build import build
from check import review
from selection import CHANGES

if __name__ == "__main__":
    for variant in CHANGES:
        build(variant)
        review(variant)
        book(variant)
