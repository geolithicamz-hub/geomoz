"""
Read district boundary data for Mozambique.
"""

from typing import Optional, Union

import geopandas as gpd

from .read_province import _match_code
from .utils.data import get_data_path

_AVAILABLE_YEARS = (2017,)


def read_district(
    code_district: Union[str, int] = "all",
    name_district: Optional[str] = None,
    year: int = 2017,
    simplified: bool = True,
    simplify_tolerance: Optional[float] = None,
    verbose: bool = False,
) -> gpd.GeoDataFrame:
    """Download and load Mozambican district boundaries as a GeoDataFrame.

    Data use the WGS 84 geodetic reference system (``EPSG:4326``), are
    automatically downloaded from Hugging Face, and are cached locally.

    Parameters
    ----------
    code_district : str or int, optional
        District code. Use ``"all"`` (default) to load all 161 districts.
    name_district : str, optional
        District name (e.g., ``"Lichinga"``). Case-insensitive. Mutually
        exclusive with ``code_district``.
    year : int, optional
        Reference year of the dataset. Available years: ``2017`` (default).
    simplified : bool, optional
        Retained for ``geobr`` API compatibility. Pass ``simplify_tolerance``
        for on-the-fly topology-preserving simplification.
    simplify_tolerance : float, optional
        Optional geometry simplification tolerance in CRS units (degrees).
    verbose : bool, optional
        Print progress diagnostics. Default ``False``.

    Returns
    -------
    geopandas.GeoDataFrame
        District boundaries with columns ``CodDist``, ``Distrito``,
        ``CodProv``, ``Provincia``, and ``geometry``.
    """
    if code_district != "all" and name_district is not None:
        raise ValueError(
            "Cannot specify both code_district and name_district. Use one or the other."
        )

    if year not in _AVAILABLE_YEARS:
        raise ValueError(
            f"Year {year} is not available for district data. "
            f"Available years: {list(_AVAILABLE_YEARS)}"
        )

    if simplify_tolerance is not None and simplify_tolerance <= 0:
        raise ValueError("simplify_tolerance must be a positive number.")

    filename = f"district_{year}.gpkg"

    if verbose:
        print(f"Loading district data from Hugging Face: {filename}")

    try:
        data_path = get_data_path(filename)
        if verbose:
            print(f"Data loaded from: {data_path}")
        gdf = gpd.read_file(data_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to load district data: {exc}") from exc

    if code_district != "all":
        gdf = gdf[_match_code(gdf["CodDist"], code_district, pad=2)]
        if verbose:
            print(f"Filtered to district code: {code_district}")
    elif name_district is not None:
        mask = gdf["Distrito"].astype(str).str.lower() == name_district.lower()
        gdf = gdf[mask]
        if verbose:
            print(f"Filtered to district name: {name_district}")

    if len(gdf) == 0:
        if code_district != "all":
            raise ValueError(f"No district found with code: {code_district}")
        if name_district is not None:
            raise ValueError(f"No district found with name: {name_district}")

    gdf = gdf.reset_index(drop=True)

    if simplify_tolerance is not None:
        gdf = gdf.copy()
        gdf["geometry"] = gdf.geometry.simplify(
            simplify_tolerance, preserve_topology=True
        )

    return gdf
