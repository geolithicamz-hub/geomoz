"""
Dataset metadata, provenance records, and utility helpers for GeoMoz.
"""

from typing import Optional

import geopandas as gpd
import pandas as pd


def load_metadata() -> pd.DataFrame:
    """Load canonical metadata and provenance records for GeoMoz datasets.

    Returns
    -------
    pandas.DataFrame
        Table describing every built-in dataset, including ``name``,
        ``function``, ``geography``, ``filename``, ``year``, ``crs``,
        ``source``, ``source_url``, ``license``, ``citation_apa``, and
        ``citation_bibtex``.
    """
    metadata = pd.DataFrame(
        [
            {
                "name": "province",
                "function": "read_province",
                "geography": "Province",
                "filename": "province_2017.gpkg",
                "year": 2017,
                "crs": "EPSG:4326",
                "code_column": "CodProv",
                "name_column": "Provincia",
                "source": "Instituto Nacional de Estatística (INE), Moçambique",
                "source_url": "https://www.ine.gov.mz/",
                "license": "Public institutional data — attribution required",
                "description": "Provincial boundaries of Mozambique (11 provinces)",
                "citation_apa": (
                    "Instituto Nacional de Estatística (INE). (2017). "
                    "Divisão Político-Administrativa de Moçambique — Províncias "
                    "[Dataset]. Maputo: INE Moçambique. https://www.ine.gov.mz/"
                ),
                "citation_bibtex": (
                    "@misc{ine_mozambique_province_2017,\n"
                    "  author       = {{Instituto Nacional de Estat{\\'\\i}stica (INE)}},\n"
                    "  title        = {{Divis{\\~a}o Pol{\\'\\i}tico-Administrativa de Mo{\\c{c}}ambique -- Prov{\\'\\i}ncias}},\n"
                    "  year         = {2017},\n"
                    "  publisher    = {INE Mo{\\c{c}}ambique},\n"
                    "  url          = {https://www.ine.gov.mz/},\n"
                    "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
                    "}"
                ),
            },
            {
                "name": "district",
                "function": "read_district",
                "geography": "District",
                "filename": "district_2017.gpkg",
                "year": 2017,
                "crs": "EPSG:4326",
                "code_column": "CodDist",
                "name_column": "Distrito",
                "source": "Instituto Nacional de Estatística (INE), Moçambique",
                "source_url": "https://www.ine.gov.mz/",
                "license": "Public institutional data — attribution required",
                "description": "District boundaries of Mozambique (161 districts)",
                "citation_apa": (
                    "Instituto Nacional de Estatística (INE). (2017). "
                    "Divisão Político-Administrativa de Moçambique — Distritos "
                    "[Dataset]. Maputo: INE Moçambique. https://www.ine.gov.mz/"
                ),
                "citation_bibtex": (
                    "@misc{ine_mozambique_district_2017,\n"
                    "  author       = {{Instituto Nacional de Estat{\\'\\i}stica (INE)}},\n"
                    "  title        = {{Divis{\\~a}o Pol{\\'\\i}tico-Administrativa de Mo{\\c{c}}ambique -- Distritos}},\n"
                    "  year         = {2017},\n"
                    "  publisher    = {INE Mo{\\c{c}}ambique},\n"
                    "  url          = {https://www.ine.gov.mz/},\n"
                    "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
                    "}"
                ),
            },
            {
                "name": "admin_post",
                "function": "read_admin_post",
                "geography": "Administrative Post",
                "filename": "adminpost_2017.gpkg",
                "year": 2017,
                "crs": "EPSG:4326",
                "code_column": "CodPosto",
                "name_column": "Posto",
                "source": "Instituto Nacional de Estatística (INE), Moçambique",
                "source_url": "https://www.ine.gov.mz/",
                "license": "Public institutional data — attribution required",
                "description": (
                    "Administrative post boundaries of Mozambique (459 posts)"
                ),
                "citation_apa": (
                    "Instituto Nacional de Estatística (INE). (2017). "
                    "Divisão Político-Administrativa de Moçambique — Postos "
                    "Administrativos [Dataset]. Maputo: INE Moçambique. "
                    "https://www.ine.gov.mz/"
                ),
                "citation_bibtex": (
                    "@misc{ine_mozambique_adminpost_2017,\n"
                    "  author       = {{Instituto Nacional de Estat{\\'\\i}stica (INE)}},\n"
                    "  title        = {{Divis{\\~a}o Pol{\\'\\i}tico-Administrativa de Mo{\\c{c}}ambique -- Postos Administrativos}},\n"
                    "  year         = {2017},\n"
                    "  publisher    = {INE Mo{\\c{c}}ambique},\n"
                    "  url          = {https://www.ine.gov.mz/},\n"
                    "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
                    "}"
                ),
            },
            {
                "name": "village",
                "function": "read_village",
                "geography": "Village",
                "filename": "village_2017.gpkg",
                "year": 2017,
                "crs": "EPSG:4326",
                "code_column": "CodPov",
                "name_column": "Povoacao",
                "source": "Instituto Nacional de Estatística (INE), Moçambique",
                "source_url": "https://www.ine.gov.mz/",
                "license": "Public institutional data — attribution required",
                "description": (
                    "Village and settlement locations of Mozambique (~11,524 records)"
                ),
                "citation_apa": (
                    "Instituto Nacional de Estatística (INE). (2017). "
                    "Povoações e Aldeias de Moçambique [Dataset]. "
                    "Maputo: INE Moçambique. https://www.ine.gov.mz/"
                ),
                "citation_bibtex": (
                    "@misc{ine_mozambique_village_2017,\n"
                    "  author       = {{Instituto Nacional de Estat{\\'\\i}stica (INE)}},\n"
                    "  title        = {{Povoa{\\c{c}}{\\~o}es e Aldeias de Mo{\\c{c}}ambique}},\n"
                    "  year         = {2017},\n"
                    "  publisher    = {INE Mo{\\c{c}}ambique},\n"
                    "  url          = {https://www.ine.gov.mz/},\n"
                    "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
                    "}"
                ),
            },
            {
                "name": "geology",
                "function": "read_geology",
                "geography": "Geology",
                "filename": "geology_2006.gpkg",
                "year": 2006,
                "crs": "EPSG:4326",
                "code_column": "code2006",
                "name_column": "Legend",
                "source": (
                    "Ministério dos Recursos Minerais e Energia (MIREME) / "
                    "Direcção Nacional de Geologia e Minas (DNGM), Moçambique"
                ),
                "source_url": "https://mis.mireme.gov.mz/",
                "license": "Public institutional data — attribution required",
                "description": (
                    "National geological units and lithostratigraphy of Mozambique"
                ),
                "citation_apa": (
                    "Ministério dos Recursos Minerais e Energia (MIREME) / "
                    "Direcção Nacional de Geologia e Minas (DNGM). (2006). "
                    "Carta Geológica de Moçambique [Dataset]. Mineral Information "
                    "System (MIS). https://mis.mireme.gov.mz/"
                ),
                "citation_bibtex": (
                    "@misc{mireme_dngm_geology_2006,\n"
                    "  author       = {{Minist{\\'e}rio dos Recursos Minerais e Energia (MIREME) / Direc{\\c{c}}{\\~a}o Nacional de Geologia e Minas (DNGM)}},\n"
                    "  title        = {{Carta Geol{\\'o}gica de Mo{\\c{c}}ambique}},\n"
                    "  year         = {2006},\n"
                    "  publisher    = {Mineral Information System (MIS), MIREME},\n"
                    "  url          = {https://mis.mireme.gov.mz/},\n"
                    "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
                    "}"
                ),
            },
        ]
    )

    return metadata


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
