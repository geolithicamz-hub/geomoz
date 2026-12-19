---
title: 'GeoMoz: A Reproducible Python Library for Multi-Domain Geospatial Data and Cross-UTM Spatial Analysis in Mozambique'
tags:
  - Python
  - geospatial
  - GIS
  - Mozambique
  - geoscience
  - open science
  - reproducible research
authors:
  - name: Hélder Gonçalves Félix Traquinho
    corresponding: true
    affiliation: 1
affiliations:
  - name: GEOLÍTHICA, Mozambique
    index: 1
date: 19 December 2026
bibliography: paper.bib
---

# Summary

Geospatial research in Mozambique—spanning flood hazard assessment, geological mapping, hydrology, biodiversity conservation, and public-service accessibility—routinely stalls at data preparation rather than scientific analysis. Authoritative national datasets are dispersed across separate institutional portals, delivered in heterogeneous schemas and projections, and frequently affected by invalid polygon topologies, character-encoding corruption, or ambiguous redistribution terms.

`GeoMoz` is an open-source Python library (accompanied by a companion R package, `GeoMozR`) that provides unified, reproducible programmatic access to multi-domain geospatial datasets for Mozambique. Through a concise API centered on `geomoz.read()`, researchers can load standardized `geopandas.GeoDataFrame` layers [@Fleischmann2026] across four scientific domains—administrative boundaries (`admin`), Earth sciences (`geoscience`), conservation (`environment`), and public facilities (`infrastructure`)—all harmonized to WGS 84 (`EPSG:4326`) and cached locally as GeoPackage files. Beyond data retrieval, `GeoMoz` addresses two methodological challenges specific to national-scale geospatial workflows in Mozambique: distortion-free area calculation across the 36°E UTM Zone 36S/37S meridian, and license-compliant ingestion of third-party protected-area databases such as the World Database on Protected Areas (WDPA).

# Statement of Need

Mozambique covers approximately 786,239 km² of land surface across 11 provinces, 161 districts, 459 administrative posts, and over 11,500 settlements. Despite acute exposure to tropical cyclones, riverine flooding, coastal erosion, and rapid urbanization, researchers studying Mozambique still rely on ad-hoc manual downloads from national ministries and humanitarian aggregators. This manual workflow creates four recurring scientific bottlenecks:

1. **Fragmented schemas and hidden data defects:** Raw institutional shapefiles and GeoJSON exports commonly exhibit inconsistent administrative column names (`PROVINCIA` vs. `Admin1` vs. `Provincia`), invalid polygon rings that break spatial overlays, mojibake in Portuguese place names, corrupted placeholder strings, and occasional cross-border records outside national boundaries.
2. **Cross-UTM-zone geometric distortion:** Mozambique spans longitude 30.2°E to 40.9°E, straddling the 36°E meridian that separates UTM Zone 36S (`EPSG:32736`) and UTM Zone 37S (`EPSG:32737`). Applying a single planar UTM projection across the country—or across central provinces such as Zambézia and Niassa that physically cross 36°E—introduces systematic area errors exceeding 1.1% in northern provinces.
3. **Weak provenance and citation hygiene:** When analysts share local shapefiles informally, primary institutional sources—such as the Instituto Nacional de Estatística (INE), the Ministry of Mineral Resources and Energy (MIREME/DNGM), the National Directorate of Water Resources Management (DNGRH), and the Agricultural Research Institute (INIA/IIAM)—lose traceability in published studies.
4. **Licensing conflicts in open repositories:** Combining redistributable national layers with globally maintained conservation databases like Protected Planet (WDPA), whose terms strictly prohibit third-party redistribution, often leads researchers either to violate upstream licenses or to abandon reproducible scripts.

`GeoMoz` is designed for geoscientists, GIS analysts, hydrologists, environmental planners, and public-health researchers who need a dependable, citation-ready foundation for spatial analysis in Mozambique.

# State of the Field

Several established tools address subsets of geospatial data distribution, yet none solve Mozambique's multi-domain research requirements in Python. The design of `GeoMoz` draws direct inspiration from `geobr` [@Pereira2020], which pioneered programmatic access to official Brazilian geospatial boundaries in R and Python. Unlike Brazil, however, Mozambique lacks a dedicated Python library integrating official administrative divisions with national geological mapping, soil surveys, hydrographic basins, and social infrastructure.

Global administrative boundary repositories such as `geoBoundaries` [@Runfola2020] provide valuable standardized political boundaries worldwide, but do not bundle domain-specific national geoscience datasets (e.g., lithostratigraphy from MIREME/DNGM or FAO/USDA pedological units from INIA/IIAM) nor Mozambique-specific cross-meridian utilities. General-purpose data-fetching frameworks such as `Pooch` [@Uieda2020] handle file downloading and checksum verification cleanly, but are intentionally domain-agnostic and leave schema normalization, spatial joins, and CRS-aware area calculation to downstream packages. In conservation science, `wdpar` [@Hanson2022] sets an important precedent in R for automated cleaning and legal compliance when working with Protected Planet datasets; `GeoMoz` adopts a similar license-respecting philosophy within Python's `GeoPandas` ecosystem [@Fleischmann2026], while complementing R's `sf` stack [@Pebesma2018] through the companion `GeoMozR` package.

Building `GeoMoz` as a focused national package—rather than adding Mozambique-specific geoscience layers to a global boundary repository—enables curated quality control, domain-tailored spatial functions, and explicit Portuguese/English bilingual documentation serving both local Mozambican institutions and international researchers.

# Software Design

`GeoMoz` (`v0.2.0`) is structured around five core architectural choices engineered for scientific reliability, ergonomics, and maintainability:

1. **Single-source declarative catalog and concise reader API:** All 11 hosted datasets across four domains (`admin`: `province`, `district`, `admin_post`, `village`; `geoscience`: `geology`, `soils`, `basins`, `rivers`; `environment`: `protected_areas`; `infrastructure`: `health`, `schools`) are registered in `geomoz.catalog`. Users can explore layers via `geomoz.list_datasets(domain=...)` and load any dataset through one universal function, `geomoz.read(dataset, province=..., **filters)`, while preserving `geobr`-style shortcuts (`read_province()`, `read_geology()`, etc.). When `province` is supplied for a layer lacking an administrative attribute column (e.g., `basins`, `soils`, `geology`), `GeoMoz` automatically clips the dataset spatially against the official province boundary.
2. **Cross-UTM-zone area rigor:** `geomoz.calculate_area(gdf, unit="km2", method="geodesic" | "utm")` implements two verified algorithms while preserving the caller's original CRS. The default `"geodesic"` method computes exact ellipsoidal areas on WGS 84 using Karney's geodesic algorithm [@Karney2013] via `pyproj.Geod`. The `"utm"` method detects whether input geometries cross the 36°E meridian; when they do, polygons are split along 36°E into western (`EPSG:32736`) and eastern (`EPSG:32737`) components before summing projected areas. Across all 11 Mozambican provinces (Figure 1C), naive single-zone projection (`EPSG:32736`) incurs up to 1.13% error in Cabo Delgado, whereas GeoMoz's split-UTM method stays within 0.076% of exact WGS 84 geodesic area everywhere—and within 0.0015% for Zambézia (103,165.56 km² vs. 103,167.07 km²), which physically straddles 36°E.
3. **License-aware two-tier data architecture:** Hosted datasets undergo a transparent, scripted ETL pipeline (`scripts/prepare_datasets.py`) that repairs invalid polygons via `make_valid()`, standardizes UTF-8 text and province names, removes out-of-country border artifacts, and packages GeoJSON exports into compact GeoPackage files (reducing 111.83 MB of raw GeoJSON across six Tier-1 layers to 30.83 MB). Conversely, datasets whose terms forbid third-party redistribution—specifically the UNEP-WCMC/IUCN Protected Planet WDPA geodatabase—are never redistributed; instead, `geomoz.load_wdpa(path, province=..., iucn_cat=..., desig_eng=...)` ingests the user's locally downloaded `.gdb` directly with automatic polygon-layer detection, geometry validation, and spatial clipping.
4. **Built-in provenance and reproducible citations:** Every hosted and external dataset carries structured metadata accessible through `geomoz.get_provenance()` and formatted academic citations via `geomoz.cite(target, fmt="apa" | "bibtex")`, making institutional attribution effortless in scientific workflows.
5. **Safe unified caching and minimal core dependencies:** Source GeoPackages and query caches (`CachedGeoMoz`) are stored as standard `.gpkg` files (avoiding unsafe `pickle` deserialization) under a single root configurable via `GEOMOZ_CACHE_DIR`. Visualization utilities (`plot_provinces`, `plot_geology`, `quick_map`, etc.) are imported lazily via PEP 562 so headless analytical pipelines never require `matplotlib`. Continuous integration runs 24 offline unit tests against synthetic GeoPackage fixtures across Python 3.9–3.12 alongside live integration checks.

![Overview of GeoMoz capabilities on real Mozambique datasets. (A) Official INE provincial boundaries, the 36°E UTM 36S/37S meridian, Zambézia highlighted across the zone boundary, and 10 National Parks loaded locally from WDPA (December 2026) via `geomoz.load_wdpa()`. (B) Multi-domain spatial integration in Zambézia combining 13 clipped DNGRH hydrographic basins, national rivers, and 227 MISAU health facilities. (C) Provincial area accuracy benchmark comparing naive single-zone UTM 36S against GeoMoz's 36°E meridian-split UTM relative to exact WGS 84 geodesic area.](figure1_geomoz_overview.png){ width=100% }

# Research Impact Statement

`GeoMoz` is publicly distributed on PyPI (`geomoz`) and GitHub under the MIT license and underpins ongoing applied geoscience and climate-resilience research at GEOLÍTHICA in Mozambique—including multi-temporal flood hazard and infrastructure exposure assessments in Zambézia, urban heat-island mapping in Maputo, and lithological mapping across central and northern Mozambique. By eliminating repetitive geospatial wrangling, preventing cross-meridian area distortion, and automating primary-source citations, `GeoMoz` lowers technical barriers for Mozambican universities, public agencies, and international collaborators conducting reproducible spatial research.

# AI Usage Disclosure

During the development of `GeoMoz v0.2.0`, the author used an AI coding and writing assistant (Google Antigravity / Gemini) to assist with code refactoring, offline unit-test generation, bilingual documentation expansion, and manuscript drafting. All architectural choices, domain scope decisions, institutional dataset curation, and licensing boundaries were directed by the author. Every software modification, numerical benchmark, visualization, and bibliographic reference was independently executed, inspected, and verified by the author through automated pytest suites and real-data validation scripts.

# Acknowledgements

We gratefully acknowledge the Mozambican and international institutions responsible for producing and stewarding the primary geospatial datasets accessible through or compatible with `GeoMoz`: the Instituto Nacional de Estatística (INE), the Ministério dos Recursos Minerais e Energia / Direcção Nacional de Geologia e Minas (MIREME/DNGM), the Instituto Nacional de Investigação Agronómica / Instituto de Investigação Agrária de Moçambique (INIA/IIAM), the Direcção Nacional de Gestão de Recursos Hídricos (DNGRH), BIOFUND, the Ministério da Saúde (MISAU), the Ministério da Educação e Cultura (MEC), Data Portal Moçambique, and UNEP-WCMC/IUCN (Protected Planet).

# References
