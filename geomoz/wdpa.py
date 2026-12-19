"""
License-compliant local loader for Protected Planet (WDPA) Mozambique data.

UNEP-WCMC and IUCN Terms and Conditions prohibit third-party redistribution
of raw WDPA files. Rather than redistributing WDPA on Hugging Face, GeoMoz
provides :func:`load_wdpa` to ingest, validate, filter, and spatially clip
the official File Geodatabase (``.gdb``), GeoPackage, or Shapefile downloaded
directly by the user from https://www.protectedplanet.net/country/MOZ.
"""

from pathlib import Path
from typing import Optional, Union

import geopandas as gpd

from .read_province import read_province


def _detect_wdpa_polygon_layer(path: Path) -> Optional[str]:
    """Identify the polygon layer inside a WDPA File Geodatabase (.gdb)."""
    try:
        import pyogrio

        layers = pyogrio.list_layers(path)
    except Exception:
        return None

    # Prefer the official WDPA polygon layer (e.g. WDPA_WDOECM_poly_*_MOZ)
    for layer_name, geom_type in layers:
        if "poly" in str(layer_name).lower() and geom_type is not None:
            return str(layer_name)

    # Fallback: first spatial layer with non-null geometry type
    for layer_name, geom_type in layers:
        if geom_type is not None:
            return str(layer_name)

    return None


def load_wdpa(
    path: Union[str, Path],
    *,
    province: Optional[str] = None,
    iucn_cat: Optional[str] = None,
    desig_eng: Optional[str] = None,
    layer: Optional[str] = None,
    simplify_tolerance: Optional[float] = None,
) -> gpd.GeoDataFrame:
    """Load and validate a user-downloaded WDPA Mozambique dataset locally.

    Parameters
    ----------
    path : str or pathlib.Path
        Local path to the official WDPA File Geodatabase (``.gdb`` directory),
        ``.gpkg``, ``.geojson``, or ``.shp`` downloaded from
        https://www.protectedplanet.net/country/MOZ.
    province : str, optional
        Optional Mozambican province name (case-insensitive) to spatially clip
        protected areas to (e.g., ``province="Zambézia"``).
    iucn_cat : str, optional
        Filter by IUCN management category (e.g., ``"II"``, ``"IV"``, ``"VI"``).
    desig_eng : str, optional
        Filter by English designation (case-insensitive, e.g.,
        ``"National Park"``, ``"National Reserve"``, ``"Hunting Reserve"``).
    layer : str, optional
        Explicit OGR layer name (auto-detected for ``.gdb`` when omitted).
    simplify_tolerance : float, optional
        Optional topology-preserving simplification tolerance in degrees (> 0).

    Returns
    -------
    geopandas.GeoDataFrame
        Validated protected areas in ``EPSG:4326``.

    Notes
    -----
    Use ``geomoz.cite("wdpa")`` or ``geomoz.cite("wdpa", "bibtex")`` to obtain
    the mandatory UNEP-WCMC / IUCN citation.
    """
    src = Path(path).expanduser()
    if not src.exists():
        raise FileNotFoundError(
            f"WDPA path not found: {src}. Download the official Mozambique "
            "dataset from https://www.protectedplanet.net/country/MOZ"
        )

    if simplify_tolerance is not None and simplify_tolerance <= 0:
        raise ValueError("simplify_tolerance must be a positive number.")

    selected_layer = layer
    if selected_layer is None and src.suffix.lower() == ".gdb":
        selected_layer = _detect_wdpa_polygon_layer(src)

    gdf = (
        gpd.read_file(src, layer=selected_layer)
        if selected_layer is not None
        else gpd.read_file(src)
    )

    if not isinstance(gdf, gpd.GeoDataFrame) or "geometry" not in gdf.columns:
        raise ValueError(
            f"Selected layer '{selected_layer}' in {src} contains no spatial geometries."
        )

    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    elif gdf.crs.to_epsg() != 4326:
        gdf = gdf.to_crs("EPSG:4326")

    # Repair any invalid geometries transparently
    invalid_mask = ~gdf.geometry.is_valid
    if invalid_mask.any():
        gdf = gdf.copy()
        gdf.loc[invalid_mask, "geometry"] = gdf.loc[invalid_mask, "geometry"].make_valid()

    if iucn_cat is not None:
        if "IUCN_CAT" not in gdf.columns:
            raise ValueError("Column 'IUCN_CAT' not found in WDPA dataset.")
        gdf = gdf[gdf["IUCN_CAT"].astype(str).str.upper() == iucn_cat.strip().upper()]

    if desig_eng is not None:
        if "DESIG_ENG" not in gdf.columns:
            raise ValueError("Column 'DESIG_ENG' not found in WDPA dataset.")
        gdf = gdf[
            gdf["DESIG_ENG"].astype(str).str.lower() == desig_eng.strip().lower()
        ]

    if province is not None:
        prov_geom = read_province(name_province=province)
        if gdf.crs != prov_geom.crs:
            prov_geom = prov_geom.to_crs(gdf.crs)
        gdf = gpd.clip(gdf, prov_geom)

    gdf = gdf.reset_index(drop=True)

    if simplify_tolerance is not None:
        gdf = gdf.copy()
        gdf["geometry"] = gdf.geometry.simplify(
            simplify_tolerance, preserve_topology=True
        )

    return gdf
