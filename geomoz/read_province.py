"""
Read province boundary data for Mozambique.
"""

from typing import Optional, Union

import geopandas as gpd

from .utils.data import get_data_path

_AVAILABLE_YEARS = (2017,)


def _match_code(series, code: Union[str, int], pad: int = 2):
    """Match an administrative code as exact string or zero-padded numeric string."""
    code_str = str(code).strip()
    col_str = series.astype(str).str.strip()
    if code_str.isdigit():
        padded = code_str.zfill(pad)
        return (col_str == code_str) | (col_str.str.zfill(pad) == padded)
    return col_str.str.lower() == code_str.lower()


def read_province(
    code_province: Union[str, int] = "all",
    name_province: Optional[str] = None,
    year: int = 2017,
    simplified: bool = True,
    simplify_tolerance: Optional[float] = None,
    verbose: bool = False,
) -> gpd.GeoDataFrame:
    """Download and load Mozambican province boundaries as a GeoDataFrame.

    Data use the WGS 84 geodetic reference system (``EPSG:4326``), are
    automatically downloaded from Hugging Face, and are cached locally.

    Parameters
    ----------
    code_province : str or int, optional
        Province code (e.g., ``"01"`` or ``1``). Use ``"all"`` (default) to
        load all 11 provinces.
    name_province : str, optional
        Province name (e.g., ``"Maputo"``). Case-insensitive. Mutually
        exclusive with ``code_province``.
    year : int, optional
        Reference year of the dataset. Available years: ``2017`` (default).
    simplified : bool, optional
        Retained for ``geobr`` API compatibility. The hosted dataset provides
        a single canonical boundary resolution; pass ``simplify_tolerance``
        to apply on-the-fly topology-preserving simplification.
    simplify_tolerance : float, optional
        Optional geometry simplification tolerance in CRS units (degrees).
        When provided (must be > 0), applies topology-preserving simplification.
    verbose : bool, optional
        Print progress diagnostics. Default ``False``.

    Returns
    -------
    geopandas.GeoDataFrame
        Province boundaries with columns ``CodProv``, ``Provincia``, and
        ``geometry``.
    """
    if code_province != "all" and name_province is not None:
        raise ValueError(
            "Cannot specify both code_province and name_province. Use one or the other."
        )

    if year not in _AVAILABLE_YEARS:
        raise ValueError(
            f"Year {year} is not available for province data. "
            f"Available years: {list(_AVAILABLE_YEARS)}"
        )

    if simplify_tolerance is not None and simplify_tolerance <= 0:
        raise ValueError("simplify_tolerance must be a positive number.")

    filename = f"province_{year}.gpkg"

    if verbose:
        print(f"Loading province data from Hugging Face: {filename}")
        if not simplified and simplify_tolerance is None:
            print(
                "Note: GeoMoz hosts a single canonical resolution for provinces; "
                "use simplify_tolerance to simplify geometries."
            )

    try:
        data_path = get_data_path(filename)
        if verbose:
            print(f"Data loaded from: {data_path}")
        gdf = gpd.read_file(data_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to load province data: {exc}") from exc

    if code_province != "all":
        gdf = gdf[_match_code(gdf["CodProv"], code_province, pad=2)]
        if verbose:
            print(f"Filtered to province code: {code_province}")
    elif name_province is not None:
        mask = gdf["Provincia"].astype(str).str.lower() == name_province.lower()
        gdf = gdf[mask]
        if verbose:
            print(f"Filtered to province name: {name_province}")

    if len(gdf) == 0:
        if code_province != "all":
            raise ValueError(f"No province found with code: {code_province}")
        if name_province is not None:
            raise ValueError(f"No province found with name: {name_province}")

    gdf = gdf.reset_index(drop=True)

    if simplify_tolerance is not None:
        gdf = gdf.copy()
        gdf["geometry"] = gdf.geometry.simplify(
            simplify_tolerance, preserve_topology=True
        )

    return gdf
