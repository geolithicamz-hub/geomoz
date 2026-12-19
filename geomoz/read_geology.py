"""
Read geological mapping data for Mozambique (MIREME / DNGM, 2006).
"""

from typing import Optional, Union

import geopandas as gpd

from .read_province import _match_code
from .utils.data import get_data_path

_AVAILABLE_YEARS = (2006,)


def read_geology(
    code_geology: Union[str, int] = "all",
    name_geology: Optional[str] = None,
    year: int = 2006,
    simplified: bool = True,
    simplify_tolerance: Optional[float] = None,
    verbose: bool = False,
    # Geology-specific attribute filters
    code2006: Optional[str] = None,
    Legend: Optional[str] = None,
    Legenda: Optional[str] = None,
    Mapping: Optional[str] = None,
    EON: Optional[str] = None,
    ERA: Optional[str] = None,
    PERIOD: Optional[str] = None,
    COMPLEX: Optional[str] = None,
    SUITE: Optional[str] = None,
    GrstBelt: Optional[str] = None,
    Supergroup: Optional[str] = None,
    Group_: Optional[str] = None,
    Formation: Optional[str] = None,
    Member: Optional[str] = None,
    Label: Optional[str] = None,
    Parent: Optional[str] = None,
    age: Optional[str] = None,
    TYPE: Optional[str] = None,
) -> gpd.GeoDataFrame:
    """Download and load Mozambican geological units as a GeoDataFrame.

    Geological mapping originates from the Mineral Information System of the
    Ministry of Mineral Resources and Energy of Mozambique (MIREME / DNGM;
    https://mis.mireme.gov.mz/). Data use WGS 84 (``EPSG:4326``).

    Parameters
    ----------
    code_geology : str or int, optional
        Geological unit code (``code2006``). Default ``"all"``.
    name_geology : str, optional
        Geological legend description (``Legend``). Case-insensitive.
    year : int, optional
        Survey reference year. Available years: ``2006`` (default).
    simplified : bool, optional
        Retained for ``geobr`` API compatibility. Pass ``simplify_tolerance``
        for on-the-fly topology-preserving simplification.
    simplify_tolerance : float, optional
        Optional geometry simplification tolerance in CRS units (degrees).
    verbose : bool, optional
        Print progress diagnostics. Default ``False``.
    code2006, Legend, Legenda, Mapping, EON, ERA, PERIOD, COMPLEX, SUITE,
    GrstBelt, Supergroup, Group_, Formation, Member, Label, Parent, age, TYPE
        Optional exact (case-insensitive for strings) attribute filters.

    Returns
    -------
    geopandas.GeoDataFrame
        Geological units with lithostratigraphic attributes and geometries.
    """
    if code_geology != "all" and name_geology is not None:
        raise ValueError(
            "Cannot specify both code_geology and name_geology. Use one or the other."
        )

    if year not in _AVAILABLE_YEARS:
        raise ValueError(
            f"Year {year} is not available for geology data. "
            f"Available years: {list(_AVAILABLE_YEARS)}"
        )

    if simplify_tolerance is not None and simplify_tolerance <= 0:
        raise ValueError("simplify_tolerance must be a positive number.")

    filename = f"geology_{year}.gpkg"

    if verbose:
        print(f"Loading geology data from Hugging Face: {filename}")

    try:
        data_path = get_data_path(filename)
        if verbose:
            print(f"Data loaded from: {data_path}")
        gdf = gpd.read_file(data_path)
    except Exception as exc:
        raise RuntimeError(f"Failed to load geology data: {exc}") from exc

    if code_geology != "all":
        gdf = gdf[_match_code(gdf["code2006"], code_geology, pad=3)]
        if verbose:
            print(f"Filtered to geology code: {code_geology}")
    elif name_geology is not None:
        mask = gdf["Legend"].astype(str).str.lower() == name_geology.lower()
        gdf = gdf[mask]
        if verbose:
            print(f"Filtered to geology name: {name_geology}")

    geology_filters = {
        "code2006": code2006,
        "Legend": Legend,
        "Legenda": Legenda,
        "Mapping": Mapping,
        "EON": EON,
        "ERA": ERA,
        "PERIOD": PERIOD,
        "COMPLEX": COMPLEX,
        "SUITE": SUITE,
        "GrstBelt": GrstBelt,
        "Supergroup": Supergroup,
        "Group_": Group_,
        "Formation": Formation,
        "Member": Member,
        "Label": Label,
        "Parent": Parent,
        "age": age,
        "TYPE": TYPE,
    }

    for column, value in geology_filters.items():
        if value is not None and column in gdf.columns:
            if verbose:
                print(f"Filtering by {column}: {value}")
            if isinstance(value, str):
                mask = gdf[column].astype(str).str.lower() == value.lower()
            else:
                mask = gdf[column] == value
            gdf = gdf[mask]

    if len(gdf) == 0:
        if code_geology != "all":
            raise ValueError(f"No geology found with code: {code_geology}")
        if name_geology is not None:
            raise ValueError(f"No geology found with name: {name_geology}")

    gdf = gdf.reset_index(drop=True)

    if simplify_tolerance is not None:
        gdf = gdf.copy()
        gdf["geometry"] = gdf.geometry.simplify(
            simplify_tolerance, preserve_topology=True
        )

    return gdf
