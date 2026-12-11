"""Compatibility entry point for historical offline commands."""
import sys

from mark_core.legacy.cli import ask, compare, evaluate, main, read_cases, score
from mark_core.science.exact_math import double_point, hkdf_blocks, modexp


if __name__ == "__main__":
    sys.exit(main())
