"""
Read administrative post boundary data for Mozambique.
"""

from typing import Optional, Union

import geopandas as gpd

from .read_province import _match_code
from .utils.data import get_data_path

_AVAILABLE_YEARS = (2017,)


def read_admin_post(
    code_admin_post: Union[str, int] = "all",
    name_admin_post: Optional[str] = None,
    year: int = 2017,
    simplified: bool = True,
    simplify_tolerance: Optional[float] = None,
    verbose: bool = False,
) -> gpd.GeoDataFrame:
    """Download and load Mozambican administrative posts as a GeoDataFrame.

    Data use the WGS 84 geodetic reference system (``EPSG:4326``), are
    automatically downloaded from Hugging Face, and are cached locally.

    Parameters
    ----------
    code_admin_post : str or int, optional
        Administrative post code. Use ``"all"`` (default) to load all 459 posts.
    name_admin_post : str, optional
        Administrative post name. Case-insensitive. Mutually exclusive with
        ``code_admin_post``.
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
        Administrative post boundaries with columns ``CodPosto``, ``Posto``,
        ``CodDist``, ``Distrito``, ``CodProv``, ``Provincia``, and ``geometry``.
    """
    if code_admin_post != "all" and name_admin_post is not None:
        raise ValueError(
            "Cannot specify both code_admin_post and name_admin_post. "
            "Use one or the other."
        )

    if year not in _AVAILABLE_YEARS:
        raise ValueError(
            f"Year {year} is not available for administrative post data. "
            f"Available years: {list(_AVAILABLE_YEARS)}"
        )

    if simplify_tolerance is not None and simplify_tolerance <= 0:
        raise ValueError("simplify_tolerance must be a positive number.")

    filename = f"adminpost_{year}.gpkg"

    if verbose:
        print(f"Loading administrative post data from Hugging Face: {filename}")

    try:
        data_path = get_data_path(filename)
        if verbose:
            print(f"Data loaded from: {data_path}")
        gdf = gpd.read_file(data_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to load administrative post data: {exc}") from exc

    if code_admin_post != "all":
        gdf = gdf[_match_code(gdf["CodPosto"], code_admin_post, pad=2)]
        if verbose:
            print(f"Filtered to administrative post code: {code_admin_post}")
    elif name_admin_post is not None:
        mask = gdf["Posto"].astype(str).str.lower() == name_admin_post.lower()
        gdf = gdf[mask]
        if verbose:
            print(f"Filtered to administrative post name: {name_admin_post}")

    if len(gdf) == 0:
        if code_admin_post != "all":
            raise ValueError(
                f"No administrative post found with code: {code_admin_post}"
            )
        if name_admin_post is not None:
            raise ValueError(
                f"No administrative post found with name: {name_admin_post}"
            )

    gdf = gdf.reset_index(drop=True)

    if simplify_tolerance is not None:
        gdf = gdf.copy()
        gdf["geometry"] = gdf.geometry.simplify(
            simplify_tolerance, preserve_topology=True
        )

    return gdf
