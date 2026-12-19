"""
GeoMoz — Geospatial Data Library for Mozambique.

Inspired by ``geobr`` (Brazil), GeoMoz provides programmatic access to
Mozambique's administrative boundaries (provinces, districts, administrative
posts, and villages), national geological mapping (MIREME / DNGM),
cross-UTM-zone spatial utilities, and reproducible dataset provenance.
"""

__version__ = "0.2.0"
__author__ = "Hélder Gonçalves Félix Traquinho"

# Unified universal reader, domain catalog, and license-compliant local loaders
from .catalog import list_datasets
from .read import read
from .wdpa import load_wdpa

# Dataset reader functions (geobr-style shortcuts)
from .read_province import read_province
from .read_district import read_district
from .read_admin_post import read_admin_post
from .read_village import read_village
from .read_geology import read_geology

# Metadata, provenance, and citation functions
from .list_geomoz import (
    list_geomoz,
    list_available_geographies,
    list_available_years,
    get_dataset_info,
)
from .citation import (
    cite,
    get_provenance,
)

# Concise aliases for metadata functions (v0.1.x names preserved for compatibility)
list_geographies = list_available_geographies
list_years = list_available_years

# Spatial relationship and area calculation functions
from .spatial import (
    link_district_province,
    link_village_district,
    link_admin_post_district,
    geology_by_province,
    geology_by_district,
    geology_by_admin_post,
    geology_by_area,
    get_hierarchical_data,
    calculate_area,
)

# Concise spatial alias
get_hierarchy = get_hierarchical_data

# Plotting utilities are imported lazily so that the core package works
# without the optional visualization dependencies (matplotlib, etc.).
# They are exposed via module-level __getattr__ (PEP 562).
_PLOT_FUNCTIONS = {
    "plot_provinces",
    "plot_districts",
    "plot_districts_by_province",
    "plot_hierarchy",
    "plot_administrative_hierarchy",
    "plot_villages",
    "plot_villages_with_names",
    "plot_geology",
    "plot_geology_by_area",
    "compare_maps",
    "create_comparison_plot",
    "quick_map",
}


def __getattr__(name):
    """Lazily import optional plotting helpers (PEP 562).

    Importing ``geomoz`` must not require matplotlib. The plotting helpers
    are only loaded when first accessed, and a clear, actionable error is
    raised if the visualization extras are missing.
    """
    if name in _PLOT_FUNCTIONS:
        try:
            from . import plot_utils
        except ImportError as exc:  # pragma: no cover - depends on environment
            raise ImportError(
                f"'{name}' requires the optional visualization dependencies. "
                "Install them with: pip install 'geomoz[viz]'"
            ) from exc
        return getattr(plot_utils, name)
    raise AttributeError(f"module 'geomoz' has no attribute '{name}'")


def __dir__():
    return sorted(list(globals().keys()) + list(_PLOT_FUNCTIONS))


__all__ = [
    # Universal reader, catalog, and local loaders
    "read",
    "list_datasets",
    "load_wdpa",
    # Main read functions
    "read_province",
    "read_district",
    "read_admin_post",
    "read_village",
    "read_geology",
    # Metadata, provenance, and citation functions
    "list_geomoz",
    "list_geographies",
    "list_years",
    "list_available_geographies",
    "list_available_years",
    "get_dataset_info",
    "get_provenance",
    "cite",
    # Spatial functions
    "link_district_province",
    "link_village_district",
    "link_admin_post_district",
    "geology_by_province",
    "geology_by_district",
    "geology_by_admin_post",
    "geology_by_area",
    "get_hierarchy",
    "get_hierarchical_data",
    "calculate_area",
    # Plot utilities (lazily imported)
    "plot_provinces",
    "plot_districts",
    "plot_districts_by_province",
    "plot_hierarchy",
    "plot_administrative_hierarchy",
    "plot_villages",
    "plot_villages_with_names",
    "plot_geology",
    "plot_geology_by_area",
    "compare_maps",
    "create_comparison_plot",
    "quick_map",
]
