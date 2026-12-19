"""
Dataset metadata, provenance records, and utility helpers for GeoMoz.
"""

from typing import Optional

import geopandas as gpd
import pandas as pd

from ..catalog import get_catalog


def load_metadata() -> pd.DataFrame:
    """Load canonical metadata and provenance records for all GeoMoz datasets.

    Returns
    -------
    pandas.DataFrame
        Catalog DataFrame from :func:`geomoz.catalog.get_catalog`.
    """
    return get_catalog()


def select_metadata(
    data_type: str, year: Optional[int] = None, simplified: bool = True
) -> pd.Series:
    """Select metadata row for a specific dataset type."""
    metadata = load_metadata()

    if data_type not in metadata["name"].values:
        raise ValueError(f"Unknown data type: {data_type}")

    row = metadata[metadata["name"] == data_type].iloc[0]

    if year is not None and row["year"] != year:
        raise ValueError(f"Year {year} not available for {data_type}")

    return row


def download_gpkg(metadata: pd.Series, code: Optional[str] = None) -> gpd.GeoDataFrame:
    """Download and load a GeoPackage dataset described by ``metadata``."""
    from .data import get_data_path

    data_path = get_data_path(metadata["filename"])
    gdf = gpd.read_file(data_path)

    if code is not None:
        code_col = metadata["code_column"]
        if code_col in gdf.columns:
            gdf = gdf[gdf[code_col].astype(str) == str(code)]

    return gdf


def validate_code(code: str, metadata: pd.Series) -> str:
    """Validate and zero-pad a numeric dataset code."""
    code_str = str(code).strip()
    if not code_str.isdigit():
        return code_str
    if metadata["name"] in ("province", "district", "admin_post"):
        return code_str.zfill(2)
    if metadata["name"] == "village":
        return code_str.zfill(3)
    return code_str


def validate_name(name: str, metadata: pd.Series) -> str:
    """Validate a dataset feature name as a stripped string."""
    return str(name).strip()


def advanced_download_gpkg(metadata: pd.Series, **filters) -> gpd.GeoDataFrame:
    """Download and filter a GeoPackage dataset using column keyword filters."""
    from .data import get_data_path

    data_path = get_data_path(metadata["filename"])
    gdf = gpd.read_file(data_path)

    for column, value in filters.items():
        if column in gdf.columns and value is not None:
            if isinstance(value, str):
                mask = gdf[column].astype(str).str.lower() == value.lower()
            else:
                mask = gdf[column] == value
            gdf = gdf[mask]

    return gdf
