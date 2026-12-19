"""
Single-source-of-truth dataset catalog and provenance registry for GeoMoz.

Organizes Mozambique's geospatial datasets into four scientific domains:
``admin``, ``geoscience``, ``environment``, and ``infrastructure``.
"""

from typing import Optional

import pandas as pd

DATASET_CATALOG = [
    # ------------------------------------------------------------------
    # Domain: admin (INE Moçambique, 2017)
    # ------------------------------------------------------------------
    {
        "name": "province",
        "domain": "admin",
        "function": "read_province",
        "geography": "Province",
        "filename": "province_2017.gpkg",
        "year": 2017,
        "crs": "EPSG:4326",
        "geometry_type": "Polygon",
        "code_column": "CodProv",
        "name_column": "Provincia",
        "province_column": "Provincia",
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
        "domain": "admin",
        "function": "read_district",
        "geography": "District",
        "filename": "district_2017.gpkg",
        "year": 2017,
        "crs": "EPSG:4326",
        "geometry_type": "Polygon",
        "code_column": "CodDist",
        "name_column": "Distrito",
        "province_column": "Provincia",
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
        "domain": "admin",
        "function": "read_admin_post",
        "geography": "Administrative Post",
        "filename": "adminpost_2017.gpkg",
        "year": 2017,
        "crs": "EPSG:4326",
        "geometry_type": "Polygon",
        "code_column": "CodPosto",
        "name_column": "Posto",
        "province_column": "Provincia",
        "source": "Instituto Nacional de Estatística (INE), Moçambique",
        "source_url": "https://www.ine.gov.mz/",
        "license": "Public institutional data — attribution required",
        "description": "Administrative post boundaries of Mozambique (459 posts)",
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
        "domain": "admin",
        "function": "read_village",
        "geography": "Village",
        "filename": "village_2017.gpkg",
        "year": 2017,
        "crs": "EPSG:4326",
        "geometry_type": "Point",
        "code_column": "CodPov",
        "name_column": "Povoacao",
        "province_column": "Provincia",
        "source": "Instituto Nacional de Estatística (INE), Moçambique",
        "source_url": "https://www.ine.gov.mz/",
        "license": "Public institutional data — attribution required",
        "description": "Village and settlement locations of Mozambique (~11,524 records)",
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
    # ------------------------------------------------------------------
    # Domain: geoscience (MIREME/DNGM, INIA/IIAM, DNGRH)
    # ------------------------------------------------------------------
    {
        "name": "geology",
        "domain": "geoscience",
        "function": "read_geology",
        "geography": "Geology",
        "filename": "geology_2006.gpkg",
        "year": 2006,
        "crs": "EPSG:4326",
        "geometry_type": "Polygon",
        "code_column": "code2006",
        "name_column": "Legend",
        "province_column": None,
        "source": (
            "Ministério dos Recursos Minerais e Energia (MIREME) / "
            "Direcção Nacional de Geologia e Minas (DNGM), Moçambique"
        ),
        "source_url": "https://mis.mireme.gov.mz/",
        "license": "Public institutional data — attribution required",
        "description": "National geological units and lithostratigraphy of Mozambique",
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
    {
        "name": "soils",
        "domain": "geoscience",
        "function": "read",
        "geography": "Soils",
        "filename": "soils_1995.gpkg",
        "year": 1995,
        "crs": "EPSG:4326",
        "geometry_type": "Polygon",
        "code_column": "MOSOEQA",
        "name_column": "AGRUP_SOLO",
        "province_column": None,
        "source": (
            "Instituto Nacional de Investigação Agronómica (INIA / IIAM), "
            "via Data Portal Moçambique"
        ),
        "source_url": "https://dataportal.co.mz/dataset/116",
        "license": "Open institutional data — attribution required",
        "description": (
            "National Soil Map of Mozambique (2,526 polygons; FAO & USDA "
            "classifications, texture, drainage, depth, pH, salinity, limitations)"
        ),
        "citation_apa": (
            "INIA. (1995). Tipos de Solo (Carta Nacional de Solos de Moçambique) "
            "[Dataset]. Data Portal Moçambique. https://dataportal.co.mz/dataset/116"
        ),
        "citation_bibtex": (
            "@misc{inia_mozambique_soils_1995,\n"
            "  author       = {{Instituto Nacional de Investiga{\\c{c}}{\\~a}o Agron{\\'o}mica (INIA / IIAM)}},\n"
            "  title        = {{Tipos de Solo -- Carta Nacional de Solos de Mo{\\c{c}}ambique}},\n"
            "  year         = {1995},\n"
            "  publisher    = {Data Portal Mo{\\c{c}}ambique},\n"
            "  url          = {https://dataportal.co.mz/dataset/116},\n"
            "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
            "}"
        ),
    },
    {
        "name": "basins",
        "domain": "geoscience",
        "function": "read",
        "geography": "Hydrographic Basins",
        "filename": "basins_2015.gpkg",
        "year": 2015,
        "crs": "EPSG:4326",
        "geometry_type": "Polygon",
        "code_column": "Nome",
        "name_column": "Nome",
        "province_column": None,
        "source": (
            "Direcção Nacional de Gestão de Recursos Hídricos (DNGRH), "
            "via Data Portal Moçambique"
        ),
        "source_url": "https://dataportal.co.mz/dataset/118",
        "license": "Open institutional data — attribution required",
        "description": (
            "Hydrographic basins of Mozambique (58 basins with morphometric, "
            "elevation, slope, and drainage length attributes)"
        ),
        "citation_apa": (
            "DNGRH. (2015). Bacias Hidrográficas [Dataset]. Data Portal Moçambique. "
            "https://dataportal.co.mz/dataset/118"
        ),
        "citation_bibtex": (
            "@misc{dngrh_mozambique_basins_2015,\n"
            "  author       = {{Direc{\\c{c}}{\\~a}o Nacional de Gest{\\~a}o de Recursos H{\\'\\i}dricos (DNGRH)}},\n"
            "  title        = {{Bacias Hidrogr{\\'a}ficas de Mo{\\c{c}}ambique}},\n"
            "  year         = {2015},\n"
            "  publisher    = {Data Portal Mo{\\c{c}}ambique},\n"
            "  url          = {https://dataportal.co.mz/dataset/118},\n"
            "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
            "}"
        ),
    },
    {
        "name": "rivers",
        "domain": "geoscience",
        "function": "read",
        "geography": "Rivers",
        "filename": "rivers_2015.gpkg",
        "year": 2015,
        "crs": "EPSG:4326",
        "geometry_type": "LineString",
        "code_column": "RioOrdem",
        "name_column": "Rio",
        "province_column": None,
        "source": (
            "Direcção Nacional de Gestão de Recursos Hídricos (DNGRH), "
            "via Data Portal Moçambique"
        ),
        "source_url": "https://dataportal.co.mz/dataset/120",
        "license": "Open institutional data — attribution required",
        "description": (
            "National river network of Mozambique (6,343 river segments with "
            "stream order and type)"
        ),
        "citation_apa": (
            "DNGRH. (2015). Rios [Dataset]. Data Portal Moçambique. "
            "https://dataportal.co.mz/dataset/120"
        ),
        "citation_bibtex": (
            "@misc{dngrh_mozambique_rivers_2015,\n"
            "  author       = {{Direc{\\c{c}}{\\~a}o Nacional de Gest{\\~a}o de Recursos H{\\'\\i}dricos (DNGRH)}},\n"
            "  title        = {{Rios de Mo{\\c{c}}ambique}},\n"
            "  year         = {2015},\n"
            "  publisher    = {Data Portal Mo{\\c{c}}ambique},\n"
            "  url          = {https://dataportal.co.mz/dataset/120},\n"
            "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
            "}"
        ),
    },
    # ------------------------------------------------------------------
    # Domain: environment (BIOFUND, 2021)
    # ------------------------------------------------------------------
    {
        "name": "protected_areas",
        "domain": "environment",
        "function": "read",
        "geography": "Protected Areas",
        "filename": "protected_areas_2021.gpkg",
        "year": 2021,
        "crs": "EPSG:4326",
        "geometry_type": "Polygon",
        "code_column": "PA_Name",
        "name_column": "PA_Name",
        "province_column": "Provincia",
        "source": (
            "BIOFUND — Fundação para a Conservação da Biodiversidade, "
            "via Data Portal Moçambique"
        ),
        "source_url": "https://dataportal.co.mz/dataset/8",
        "license": "Open institutional data — attribution required",
        "description": (
            "National Parks and Buffer Zones of Mozambique (33 polygons; BIOFUND)"
        ),
        "citation_apa": (
            "BIOFUND. (2021). Parques Nacionais [Dataset]. Data Portal Moçambique. "
            "https://dataportal.co.mz/dataset/8"
        ),
        "citation_bibtex": (
            "@misc{biofund_mozambique_parks_2021,\n"
            "  author       = {{BIOFUND -- Funda{\\c{c}}{\\~a}o para a Conserva{\\c{c}}{\\~a}o da Biodiversidade}},\n"
            "  title        = {{Parques Nacionais de Mo{\\c{c}}ambique}},\n"
            "  year         = {2021},\n"
            "  publisher    = {Data Portal Mo{\\c{c}}ambique},\n"
            "  url          = {https://dataportal.co.mz/dataset/8},\n"
            "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
            "}"
        ),
    },
    # ------------------------------------------------------------------
    # Domain: infrastructure (MISAU 2020, MEC 2022)
    # ------------------------------------------------------------------
    {
        "name": "health",
        "domain": "infrastructure",
        "function": "read",
        "geography": "Health Facilities",
        "filename": "health_2020.gpkg",
        "year": 2020,
        "crs": "EPSG:4326",
        "geometry_type": "Point",
        "code_column": "facility_id",
        "name_column": "Facility_n",
        "province_column": "Provincia",
        "source": (
            "Ministério da Saúde (MISAU), via Data Portal Moçambique"
        ),
        "source_url": "https://dataportal.co.mz/dataset/12",
        "license": "Open institutional data — attribution required",
        "description": (
            "Health facilities of Mozambique (1,573 geocoded health centers and "
            "hospitals within national borders)"
        ),
        "citation_apa": (
            "MISAU. (2020). Unidades Sanitárias [Dataset]. Data Portal Moçambique. "
            "https://dataportal.co.mz/dataset/12"
        ),
        "citation_bibtex": (
            "@misc{misau_mozambique_health_2020,\n"
            "  author       = {{Minist{\\'e}rio da Sa{\\'u}de (MISAU)}},\n"
            "  title        = {{Unidades Sanit{\\'a}rias de Mo{\\c{c}}ambique}},\n"
            "  year         = {2020},\n"
            "  publisher    = {Data Portal Mo{\\c{c}}ambique},\n"
            "  url          = {https://dataportal.co.mz/dataset/12},\n"
            "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
            "}"
        ),
    },
    {
        "name": "schools",
        "domain": "infrastructure",
        "function": "read",
        "geography": "Schools",
        "filename": "schools_2022.gpkg",
        "year": 2022,
        "crs": "EPSG:4326",
        "geometry_type": "Point",
        "code_column": "Classifica",
        "name_column": "Nome",
        "province_column": "Provincia",
        "source": (
            "Ministério da Educação e Cultura (MEC / MINEDH), "
            "via Data Portal Moçambique"
        ),
        "source_url": "https://dataportal.co.mz/dataset/32",
        "license": "Open institutional data — attribution required",
        "description": (
            "Schools of Mozambique (9,535 geocoded educational facilities across "
            "primary, secondary, and technical levels)"
        ),
        "citation_apa": (
            "Ministério da Educação e Cultura. (2022). Escolas [Dataset]. "
            "Data Portal Moçambique. https://dataportal.co.mz/dataset/32"
        ),
        "citation_bibtex": (
            "@misc{mec_mozambique_schools_2022,\n"
            "  author       = {{Minist{\\'e}rio da Educa{\\c{c}}{\\~a}o e Cultura (MEC)}},\n"
            "  title        = {{Escolas de Mo{\\c{c}}ambique}},\n"
            "  year         = {2022},\n"
            "  publisher    = {Data Portal Mo{\\c{c}}ambique},\n"
            "  url          = {https://dataportal.co.mz/dataset/32},\n"
            "  note         = {Accessed via GeoMoz (EPSG:4326)}\n"
            "}"
        ),
    },
]

VALID_DOMAINS = ("admin", "geoscience", "environment", "infrastructure")

# External datasets supported via local user-downloaded loaders (not redistributed
# on Hugging Face due to upstream license restrictions, e.g. UNEP-WCMC WDPA terms).
EXTERNAL_SOURCES = {
    "wdpa": {
        "name": "wdpa",
        "domain": "environment",
        "function": "load_wdpa",
        "geography": "Protected Areas (WDPA)",
        "filename": "WDPA_WDOECM_*_Public_MOZ.gdb",
        "year": 2026,
        "crs": "EPSG:4326",
        "geometry_type": "MultiPolygon",
        "code_column": "SITE_ID",
        "name_column": "NAME",
        "province_column": None,
        "source": "UNEP-WCMC and IUCN — Protected Planet (WDPA)",
        "source_url": "https://www.protectedplanet.net/country/MOZ",
        "license": "Non-commercial; no third-party redistribution (user downloads locally)",
        "description": (
            "World Database on Protected Areas (WDPA) profile for Mozambique "
            "(64 sites across IUCN categories II–VI; loaded locally via load_wdpa)"
        ),
        "citation_apa": (
            "UNEP-WCMC. (2026). Protected Area Profile for Mozambique from the "
            "World Database on Protected Areas, December 2026. Available at: "
            "www.protectedplanet.net"
        ),
        "citation_bibtex": (
            "@misc{unep_wcmc_wdpa_moz_2026,\n"
            "  author       = {{UNEP-WCMC and IUCN}},\n"
            "  title        = {{Protected Area Profile for Mozambique from the World Database on Protected Areas, December 2026}},\n"
            "  year         = {2026},\n"
            "  publisher    = {UNEP-WCMC and IUCN, Cambridge, UK},\n"
            "  url          = {https://www.protectedplanet.net/country/MOZ},\n"
            "  note         = {Loaded locally via GeoMoz load\\_wdpa(); subject to Protected Planet Terms and Conditions}\n"
            "}"
        ),
    }
}


def get_catalog(include_external: bool = False) -> pd.DataFrame:
    """Return the GeoMoz dataset catalog as a DataFrame."""
    records = list(DATASET_CATALOG)
    if include_external:
        records.extend(EXTERNAL_SOURCES.values())
    return pd.DataFrame(records)


def list_datasets(domain: Optional[str] = None) -> pd.DataFrame:
    """List available GeoMoz datasets, optionally filtered by scientific domain.

    Parameters
    ----------
    domain : {"admin", "geoscience", "environment", "infrastructure"}, optional
        Filter datasets to a specific domain. If ``None``, returns all datasets.

    Returns
    -------
    pandas.DataFrame
        Summary table with columns ``name``, ``domain``, ``geography``,
        ``year``, ``geometry_type``, ``source``, and ``description``.
    """
    df = get_catalog()
    if domain is not None:
        dom = domain.strip().lower()
        if dom not in VALID_DOMAINS:
            raise ValueError(
                f"Unknown domain '{domain}'. Valid domains: {list(VALID_DOMAINS)}"
            )
        df = df[df["domain"] == dom]

    cols = [
        "name",
        "domain",
        "geography",
        "year",
        "geometry_type",
        "source",
        "description",
    ]
    return df[cols].reset_index(drop=True)
