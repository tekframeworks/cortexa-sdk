"""
_version.py

Purpose:
    Single source of truth for the SDK's version number.
    Keeping the version in its own tiny file (instead of hardcoding it in
    pyproject.toml AND __init__.py) means you only ever update it in one
    place when you cut a new release.

Used by:
    - cortexa/__init__.py  -> exposes `cortexa.__version__`
    - pyproject.toml       -> can read this dynamically if configured to do so
"""

__version__ = "0.1.0"
