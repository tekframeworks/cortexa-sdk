import os
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

project = "Cortexa Enterprise SDK"
copyright = "2026, Cortexa"
author = "Cortexa"
release = "2026.11.12"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.intersphinx",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

html_theme = "sphinx_rtd_theme"
html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "/")

html_theme_options = {
    "navigation_depth": 4,
    "collapse_navigation": False,
    "sticky_navigation": True,
}

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}

# Document only explicitly selected members.
autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "private-members": False,
    "special-members": False,
    "inherited-members": False,
    "show-inheritance": False,
}

# Keep API documentation focused on signatures and descriptions.
autodoc_typehints = "description"
autodoc_class_signature = "separated"

# Do not generate or display source-code pages.
html_show_sourcelink = False
html_copy_source = False
