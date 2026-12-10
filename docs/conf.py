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
exclude_patterns = [
    "_build/**",
    "Thumbs.db",
    ".DS_Store",
]

# HTML configuration
html_theme = "sphinx_rtd_theme"
html_baseurl = os.environ.get("READTHEDOCS_CANONICAL_URL", "")

html_theme_options = {
    "navigation_depth": 4,
    "collapse_navigation": False,
    "sticky_navigation": True,
}

# External documentation references
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}

# Autodoc configuration
autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "private-members": False,
    "special-members": False,
    "inherited-members": False,
    "show-inheritance": False,
}

autodoc_typehints = "description"
autodoc_class_signature = "separated"
autodoc_inherit_docstrings = True

# Documentation output configuration
html_show_sourcelink = False
html_copy_source = False

# Treat documentation warnings as build errors.
nitpicky = True

# Ignore unresolved references to internal and external base classes.
nitpick_ignore = [
    (
        "py:class",
        "cortexa_enterprise_sdk._base_client.BaseClient",
    ),
    (
        "py:class",
        "cortexa_enterprise_sdk._base_client.AsyncBaseClient",
    ),
    (
        "py:class",
        "pydantic.main.BaseModel",
    ),
]
