"""
Read village/settlement data for Mozambique.
"""

from typing import Optional, Union

import geopandas as gpd

from .utils.data import get_data_path

_AVAILABLE_YEARS = (2017,)


def read_village(
    code_village: Union[str, int] = "all",
    name_village: Optional[str] = None,
    year: int = 2017,
    simplified: bool = True,
    verbose: bool = False,
) -> gpd.GeoDataFrame:
    """Download and load Mozambican village/settlement points as a GeoDataFrame.

    Data use the WGS 84 geodetic reference system (``EPSG:4326``), are
    automatically downloaded from Hugging Face, and are cached locally.
    Heterogeneous source column names are normalized to ``Povoacao``,
    ``Posto``, ``Distrito``, ``Provincia``, ``Latitude``, and ``Longitude``
    for consistency with the other administrative layers.

    Parameters
    ----------
    code_village : str or int, optional
        Village identifier (matched against ``ID`` or ``CODIGO_CEN``).
        Default ``"all"``.
    name_village : str, optional
        Village name (case-insensitive). Mutually exclusive with
        ``code_village``.
    year : int, optional
        Reference year of the dataset. Available years: ``2017`` (default).
    simplified : bool, optional
        Retained for ``geobr`` API compatibility (point layer is unsimplified).
    verbose : bool, optional
        Print progress diagnostics. Default ``False``.

    Returns
    -------
    geopandas.GeoDataFrame
        Village records with normalized administrative columns and geometry.
    """
    if code_village != "all" and name_village is not None:
        raise ValueError(
            "Cannot specify both code_village and name_village. Use one or the other."
        )

    if year not in _AVAILABLE_YEARS:
        raise ValueError(
            f"Year {year} is not available for village data. "
            f"Available years: {list(_AVAILABLE_YEARS)}"
        )

    filename = f"village_{year}.gpkg"

    if verbose:
        print(f"Loading village data from Hugging Face: {filename}")

    try:
        data_path = get_data_path(filename)
        if verbose:
            print(f"Data loaded from: {data_path}")
        gdf = gpd.read_file(data_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to load village data: {exc}") from exc

    rename_map = {
        "NAME": "Povoacao",
        "POSTO": "Posto",
        "DISTRITO": "Distrito",
        "PROVINCIA": "Provincia",
        "LATITUDE": "Latitude",
        "LONGITUDE": "Longitude",
    }
    for src, dst in rename_map.items():
        if src in gdf.columns and dst not in gdf.columns:
            gdf[dst] = gdf[src]

    preferred = [
        c
        for c in ["Povoacao", "Posto", "Distrito", "Provincia", "Latitude", "Longitude"]
        if c in gdf.columns
    ]
    rest = [c for c in gdf.columns if c not in preferred and c != "geometry"]
    gdf = gdf[preferred + rest + ["geometry"]]

    if code_village != "all":
        code_col = (
            "ID"
            if "ID" in gdf.columns
            else ("CODIGO_CEN" if "CODIGO_CEN" in gdf.columns else None)
        )
        if code_col is None:
            raise ValueError(
                "This dataset has no village code column to filter by; "
                "use name_village instead."
            )
        gdf = gdf[gdf[code_col].astype(str) == str(code_village)]
        if verbose:
            print(f"Filtered to village code: {code_village}")
    elif name_village is not None:
        mask = gdf["Povoacao"].astype(str).str.lower() == name_village.lower()
        gdf = gdf[mask]
        if verbose:
            print(f"Filtered to village name: {name_village}")

    if len(gdf) == 0:
        if code_village != "all":
            raise ValueError(f"No village found with code: {code_village}")
        if name_village is not None:
            raise ValueError(f"No village found with name: {name_village}")

    return gdf.reset_index(drop=True)
