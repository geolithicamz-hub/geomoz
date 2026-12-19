"""
Unified dataset reader for GeoMoz.

Provides a single concise entry point, :func:`read`, capable of loading any
registered Mozambique layer across administrative, geoscience, environment,
and infrastructure domains, with optional province filtering/clipping and
attribute filtering.
"""

from typing import Optional

import geopandas as gpd

from .catalog import get_catalog
from .read_admin_post import read_admin_post
from .read_district import read_district
from .read_geology import read_geology
from .read_province import read_province
from .read_village import read_village
from .utils.data import get_data_path

_LEGACY_READERS = {
    "province": read_province,
    "district": read_district,
    "admin_post": read_admin_post,
    "village": read_village,
    "geology": read_geology,
}


def read(
    dataset: str,
    *,
    year: Optional[int] = None,
    province: Optional[str] = None,
    simplify_tolerance: Optional[float] = None,
    verbose: bool = False,
    **filters,
) -> gpd.GeoDataFrame:
    """Load any registered Mozambique geospatial dataset as a GeoDataFrame.

    Parameters
    ----------
    dataset : str
        Dataset identifier from :func:`geomoz.list_datasets` (e.g.,
        ``"province"``, ``"geology"``, ``"soils"``, ``"basins"``, ``"rivers"``,
        ``"protected_areas"``, ``"health"``, ``"schools"``).
    year : int, optional
        Reference year. Defaults to the latest available year for ``dataset``.
    province : str, optional
        Optional Mozambican province name (case-insensitive) to filter or
        spatially clip the dataset to (e.g., ``province="Zambézia"``).
        Layers with a ``Provincia`` column are filtered by attribute; layers
        without one (such as ``soils``, ``basins``, ``rivers``, ``geology``)
        are clipped spatially to the province boundary.
    simplify_tolerance : float, optional
        Optional topology-preserving simplification tolerance in degrees (> 0).
    verbose : bool, optional
        Print loading diagnostics. Default ``False``.
    **filters : optional
        Exact attribute filters (case-insensitive for strings), e.g.
        ``Abreviacao="ESG1"`` or ``CLASS_FAO="Ferric Lixisols"``.

    Returns
    -------
    geopandas.GeoDataFrame
        Requested dataset in ``EPSG:4326``.

    Examples
    --------
    >>> import geomoz
    >>> basins = geomoz.read("basins")
    >>> health_zamb = geomoz.read("health", province="Zambézia")
    >>> soils_tete = geomoz.read("soils", province="Tete")
    """
    catalog = get_catalog()
    key = dataset.strip().lower()
    matched = catalog[catalog["name"].str.lower() == key]

    if len(matched) == 0:
        available = ", ".join(catalog["name"].tolist())
        raise ValueError(
            f"Unknown dataset '{dataset}'. Available datasets: {available}"
        )

    row = matched.iloc[0]
    expected_year = int(row["year"])

    if year is not None and int(year) != expected_year:
        raise ValueError(
            f"Year {year} is not available for '{key}'. "
            f"Available years: [{expected_year}]"
        )

    if simplify_tolerance is not None and simplify_tolerance <= 0:
        raise ValueError("simplify_tolerance must be a positive number.")

    # Delegate built-in legacy readers so specialized normalization (e.g. villages)
    # and geology kwargs work identically through geomoz.read().
    if key in _LEGACY_READERS:
        reader = _LEGACY_READERS[key]
        if key == "province" and province is not None:
            gdf = reader(
                name_province=province,
                year=expected_year,
                simplify_tolerance=simplify_tolerance,
                verbose=verbose,
            )
            province = None
        elif key == "village":
            gdf = reader(year=expected_year, verbose=verbose)
        elif key == "geology":
            gdf = reader(
                year=expected_year,
                simplify_tolerance=simplify_tolerance,
                verbose=verbose,
                **filters,
            )
            filters = {}
        else:
            gdf = reader(
                year=expected_year,
                simplify_tolerance=simplify_tolerance,
                verbose=verbose,
            )
    else:
        filename = row["filename"]
        if verbose:
            print(f"Loading '{key}' from Hugging Face: {filename}")
        try:
            data_path = get_data_path(filename)
            gdf = gpd.read_file(data_path)
        except Exception as exc:
            raise RuntimeError(f"Failed to load '{key}' data: {exc}") from exc

        if simplify_tolerance is not None:
            gdf = gdf.copy()
            gdf["geometry"] = gdf.geometry.simplify(
                simplify_tolerance, preserve_topology=True
            )

    # Apply attribute filters
    for col, val in filters.items():
        if col not in gdf.columns:
            raise ValueError(
                f"Filter column '{col}' not found in '{key}'. "
                f"Available columns: {[c for c in gdf.columns if c != 'geometry']}"
            )
        if val is not None:
            if isinstance(val, str):
                gdf = gdf[gdf[col].astype(str).str.lower() == val.lower()]
            else:
                gdf = gdf[gdf[col] == val]

    # Apply province filter (by attribute if available, otherwise spatial clip)
    if province is not None:
        prov_col = row["province_column"]
        if prov_col and prov_col in gdf.columns:
            gdf = gdf[gdf[prov_col].astype(str).str.lower() == province.lower()]
        else:
            prov_geom = read_province(name_province=province)
            if gdf.crs != prov_geom.crs:
                prov_geom = prov_geom.to_crs(gdf.crs)
            gdf = gpd.clip(gdf, prov_geom)

    return gdf.reset_index(drop=True)
