---
title: 'GeoMoz: A Reproducible Python Library for Multi-Domain Geospatial Data and Cross-Zone Geodesic Area Measurement in Mozambique'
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
    orcid: 0009-0002-7567-5654
    affiliation: "1"
affiliations:
  - name: GEOLÍTHICA, Maputo, Mozambique
    index: 1
date: 19 December 2026
bibliography: paper.bib
---

# Summary

Researchers studying floods, geology, agriculture, biodiversity, or healthcare access in Mozambique routinely spend more time locating, cleaning, and reprojecting scattered map files than performing scientific analysis. Official national datasets reside across separate ministerial portals, arrive in inconsistent table schemas and coordinate reference systems, and often contain geometric or text-encoding defects that break automated workflows.

`GeoMoz` is an open-source Python library (with a companion R package, `GeoMozR`) that provides reproducible, programmatic access to curated geospatial datasets for Mozambique. Through a single concise interface (`geomoz.read()`), researchers can retrieve standardized vector layers as `GeoPandas` objects [@Fleischmann2026] spanning four domains—administrative divisions, Earth sciences, conservation, and public infrastructure—backed by pinned dataset versions, cryptographic checksums, and automatic source citations. Beyond unified data access, `GeoMoz` solves two recurring methodological pitfalls in Mozambique: accurate area measurement across the 36°E boundary separating Universal Transverse Mercator (UTM) Zones 36S and 37S, and license-compliant local ingestion of protected-area databases whose terms prohibit redistribution.

# Statement of Need

Mozambique spans roughly 786,239 km² of land across 11 provinces, 161 districts, 459 administrative posts, and over 11,500 settlements. Although the country is a high-priority region for climate-hazard, geological, and public-health research, reproducible Python workflows face four concrete obstacles documented during our audit of national spatial layers:

1. **Structural and topological defects in raw datasets:** Institutional exports frequently mix naming conventions across layers (`PROVINCIA`, `Admin1`, `Provincia`) and contain quality issues that disrupt automated pipelines. In our quality audit of six national layers prior to packaging, we identified 14 invalid polygons in the national soil map [@INIA1995], 1 invalid polygon in hydrographic basins [@DNGRH2015], 4 cross-border facilities located in Zambia, Malawi, and Zimbabwe inside the national health-facility file [@MISAU2020], and 6,261 corrupted placeholder classification strings (`EEEEEE...`) in the national schools dataset [@MEC2022].
2. **Cross-UTM-zone area distortion:** Mozambique stretches from 30.2°E to 40.9°E, straddling the 36°E meridian between UTM Zone 36S (`EPSG:32736`) and UTM Zone 37S (`EPSG:32737`). Projecting national or cross-meridian layers (such as Zambézia or Niassa) into a single planar UTM zone produces systematic area distortion reaching 1.13% in Cabo Delgado.
3. **Weak data provenance and version drift:** Informal sharing of local shapefiles strips primary institutional citations and makes it difficult to document original coordinate reference systems—such as the `EPSG:4130` (Moznet/ITRF94) datum declared by Mozambique's national geological service [@MIREME2006] relative to harmonized WGS 84 (`EPSG:4326`) outputs.
4. **Licensing conflicts with restricted global databases:** Conservation studies frequently combine open national boundaries with the World Database on Protected Areas (WDPA) [@UNEPWCMC2026], whose terms strictly prohibit third-party file redistribution.

`GeoMoz` serves geoscientists, hydrologists, ecologists, and spatial analysts requiring verified, citation-ready Mozambican geodata and distortion-free spatial measurements in Python.

# State of the Field

Several open-source libraries address related facets of spatial data access, yet none provide an integrated multi-domain Python toolkit tailored to Mozambique. `GeoMoz` is directly inspired by `geobr` [@Carabetta2020], which established an ergonomic standard for programmatic access to Brazilian official boundaries in Python and R. Global repositories such as `geoBoundaries` [@Runfola2020] deliver harmonized administrative polygons worldwide, but do not curate domain-specific Mozambican geoscience and infrastructure layers (lithostratigraphy, FAO/USDA soils, hydrographic basins, clinics, and schools) nor provide Mozambique-specific cross-meridian area benchmarking.

General-purpose fetchers like `Pooch` [@Uieda2020] provide clean file-download and checksum primitives, but are intentionally domain-agnostic and leave schema normalization, topological repair, and spatial joins to domain libraries. In conservation science, `wdpar` [@Hanson2022] demonstrated how research software in R can handle Protected Planet data while honoring UNEP-WCMC redistribution restrictions. `GeoMoz` brings a comparable license-aware philosophy to Python's `GeoPandas` ecosystem [@Fleischmann2026]—complementing R's `sf` stack [@Pebesma2018] through `GeoMozR`—while focusing specifically on Mozambique's multi-domain datasets, bilingual Portuguese/English documentation, and 36°E UTM zone geometry.

# Software Design

`GeoMoz` (`v0.2.0`) is organized around five architectural decisions designed for reproducibility, correctness, and ease of use:

1. **Single-source catalog and concise API:** A declarative registry (`geomoz.catalog`) defines all 11 hosted datasets across four domains (`admin`: `province`, `district`, `admin_post`, `village` [@INE2017]; `geoscience`: `geology` [@MIREME2006], `soils` [@INIA1995], `basins` and `rivers` [@DNGRH2015]; `environment`: `protected_areas` [@BIOFUND2021]; `infrastructure`: `health` [@MISAU2020] and `schools` [@MEC2022]). This catalog drives dataset discovery (`list_datasets()`), universal loading (`read()`), `geobr`-compatible shortcuts (`read_province()`, `read_geology()`, etc.), provenance inspection (`get_provenance()`), and automated APA/BibTeX citation output (`cite()`). When filtering layers that lack a province attribute column, `read()` performs automatic spatial clipping against official provincial boundaries.
2. **Dual geodesic and meridian-split UTM area measurement:** `calculate_area()` preserves the input CRS and supports two verified methods: exact WGS 84 ellipsoidal geodesic area using Karney's algorithm [@Karney2013] via `pyproj.Geod` (default), and a meridian-split UTM method that automatically splits geometries crossing 36°E into western (`EPSG:32736`) and eastern (`EPSG:32737`) components before summing projected areas. Across all 11 provinces (Figure 1C; reproducible table in `paper/benchmark_results.csv`), naive single-zone `EPSG:32736` projection introduces up to 1.13% error in Cabo Delgado and 0.40% in Zambézia, whereas GeoMoz's split-UTM method stays within 0.076% of exact geodesic area nationwide and within 0.0015% for cross-meridian Zambézia (103,165.56 km² vs. 103,167.07 km²).
3. **Bitwise reproducibility and documented CRS provenance:** To prevent silent upstream drift, `GeoMoz v0.2.0` pins every hosted dataset read to a fixed Hugging Face commit SHA (`b0ed60c54baed8e530ac4fedded5ebd0277c6832`) and verifies downloaded files against registered SHA-256 digests. Both original source CRS (including MIREME's `EPSG:4130`) and harmonized `EPSG:4326` output CRS are recorded in the catalog and documented in `docs/data-provenance.md`.
4. **License-aware two-tier distribution:** Open institutional layers are processed through a transparent ETL script (`scripts/prepare_datasets.py`) that repairs invalid polygons (`make_valid()`), normalizes UTF-8 text and attributes, and converts 111.83 MB of raw GeoJSON into 30.83 MB of indexed GeoPackage files. Restricted datasets such as WDPA [@UNEPWCMC2026] are never redistributed; instead, `load_wdpa()` ingests the user's locally downloaded File Geodatabase (`.gdb`), auto-detects polygon layers, validates topology, and supports attribute or province filtering alongside `cite("wdpa")`.
5. **Offline-first GeoPackage caching and lightweight core:** Downloaded sources and query caches (`CachedGeoMoz`) reside under a single directory (`~/.cache/geomoz`, overridable via `GEOMOZ_CACHE_DIR`) using open `.gpkg` storage rather than `pickle`. Cached datasets resolve offline-first (`local_files_only=True`) for reliable fieldwork with zero network round-trips. Optional plotting helpers are lazily imported via PEP 562 so core headless pipelines do not require `matplotlib`. Continuous integration verifies 25 offline unit tests against synthetic GeoPackage fixtures across Python 3.10–3.12 alongside live integration tests.

![Demonstration of GeoMoz capabilities on verified Mozambique datasets (reproducible via `paper/generate_figure.py`). (A) Official INE provincial boundaries, the 36°E UTM 36S/37S boundary, Zambézia crossing 36°E, and 10 National Parks loaded locally from WDPA (December 2026) via `geomoz.load_wdpa()`. (B) Multi-domain integration in Zambézia combining 13 clipped DNGRH hydrographic basins, national rivers, and 227 MISAU health facilities. (C) Provincial relative area error comparing naive single-zone UTM 36S against GeoMoz's 36°E meridian-split UTM relative to exact WGS 84 geodesic area.](figure1_geomoz_overview.png){ width=100% }

# Research Impact Statement

`GeoMoz` is openly distributed on PyPI (`geomoz`) and GitHub under the MIT license and provides a reproducible software foundation for geospatial analysis in Mozambique. Verifiable outputs bundled in the repository include the multi-domain Zambézia integration workflow and provincial geodesic-vs.-UTM benchmark (`paper/generate_figure.py`, `paper/benchmark_results.csv`), the scripted data-quality ETL pipeline (`scripts/prepare_datasets.py`), bilingual Portuguese/English tutorials (`docs/tutorials-en.md`, `docs/guia-completo.md`), worked analytical examples (`examples/`), and the companion `GeoMozR` R package. Within GEOLÍTHICA's research workflows in Mozambique, `GeoMoz` standardizes baseline administrative, hydrological, pedological, and facility layers used in flood-exposure and lithological mapping pipelines while ensuring transparent source attribution.

# AI Usage Disclosure

During the development of `GeoMoz v0.2.0`, the author used generative AI assistants—specifically Google Antigravity (Gemini) and OpenAI ChatGPT—to assist with code refactoring, offline unit-test creation, documentation drafting, simulated peer-review auditing, and manuscript editing. All architectural decisions, domain priorities, institutional dataset selections, and licensing boundaries were defined by the author. Every code change, cryptographic checksum, numerical benchmark, visualization, and bibliographic reference was independently executed and verified by the author using automated test suites and real-data validation scripts.

# Acknowledgements

We gratefully acknowledge the primary institutional producers of the geospatial datasets referenced or supported by `GeoMoz`: the Instituto Nacional de Estatística (INE), the Ministério dos Recursos Minerais e Energia / Direcção Nacional de Geologia e Minas (MIREME/DNGM), the Instituto Nacional de Investigação Agronómica / Instituto de Investigação Agrária de Moçambique (INIA/IIAM), the Direcção Nacional de Gestão de Recursos Hídricos (DNGRH), BIOFUND, the Ministério da Saúde (MISAU), the Ministério da Educação e Cultura (MEC/MINEDH), and UNEP-WCMC/IUCN (Protected Planet). We also thank the open-data distribution platforms Data Portal Moçambique (Data4Moz) and Hugging Face Hub for facilitating public access to institutional datasets.

# References
