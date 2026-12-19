# GeoMoz — Geospatial Data Library for Mozambique

*Read this in: **English** | [Português](README.pt.md)*

<p align="center">
  <a href="https://github.com/geolithicamz-hub/geomoz/actions/workflows/ci.yml"><img src="https://github.com/geolithicamz-hub/geomoz/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://pypi.org/project/geomoz/"><img src="https://img.shields.io/pypi/v/geomoz.svg" alt="PyPI"></a>
  <a href="https://pypi.org/project/geomoz/"><img src="https://img.shields.io/pypi/pyversions/geomoz.svg" alt="Python"></a>
  <img src="https://img.shields.io/badge/R-GeoMozR%20(companion)-blue.svg" alt="R Companion">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License">
</p>

**GeoMoz** is an open-source Python library that provides standardized, reproducible access to geospatial datasets for **Mozambique** — covering four official administrative boundary levels (provinces, districts, administrative posts, and villages) and national geological mapping — together with cross-UTM-zone spatial utilities, local GeoPackage caching, and automated dataset citation helpers.

Inspired by [`geobr`](https://github.com/ipeaGIT/geobr) (Brazil), GeoMoz lowers the barrier to reproducible GIS, geoscience, hazard modeling, and public-policy research in Mozambique.

> **Companion R package:** An R companion package (**GeoMozR**) is maintained in [`R/`](R/).

---

## Key Features

- **Standardized Geodata Access:** Download and load Mozambique administrative and geological layers directly as `geopandas.GeoDataFrame` objects in `EPSG:4326` (WGS 84), automatically cached locally via Hugging Face.
- **Cross-UTM-Zone Area Rigor (36S / 37S):** Mozambique spans UTM Zone 36S (`EPSG:32736`, 30°E–36°E) and UTM Zone 37S (`EPSG:32737`, 36°E–42°E). `calculate_area()` provides exact WGS 84 ellipsoidal geodesic area (`method="geodesic"`, default) and meridian-split planar UTM area (`method="utm"`), splitting geometries along 36°E before projecting.
- **Hierarchical & Geological Spatial Operations:** Link administrative tiers (`link_district_province`, `link_admin_post_district`, `link_village_district`, `get_hierarchy`) and clip lithostratigraphic units to administrative or custom study areas (`geology_by_province`, `geology_by_district`, `geology_by_admin_post`, `geology_by_area`).
- **License-Aware External Loaders:** Load user-downloaded datasets with redistribution restrictions locally — such as official Protected Planet / WDPA geodatabases via `geomoz.load_wdpa()` — with geometry validation, province clipping, and mandatory citations.
- **Reproducible Provenance & Citations:** Inspect primary institutional metadata with `get_provenance()` and generate APA or BibTeX references for GeoMoz or any dataset with `cite()`.
- **Safe Unified Local Cache:** All downloaded datasets and query caches live under `~/.cache/geomoz` (configurable via `GEOMOZ_CACHE_DIR`) using open GeoPackage (`.gpkg`) storage.

---

## Installation

Install the core package from PyPI:

```bash
pip install geomoz
```

With optional visualization dependencies (`matplotlib`, `folium`, `contextily`, `seaborn`):

```bash
pip install "geomoz[viz]"
```

For local development and testing:

```bash
git clone https://github.com/geolithicamz-hub/geomoz.git
cd geomoz
pip install -e ".[dev,viz]"
pytest -m "not network" -v
```

---

## Quick Start

```python
import geomoz

# 1. Discover datasets by domain ("admin", "geoscience", "environment", "infrastructure")
print(geomoz.list_datasets("geoscience"))

# 2. Load any layer with a single short call (EPSG:4326)
provinces = geomoz.read("province")
basins_zamb = geomoz.read("basins", province="Zambézia")
health_zamb = geomoz.read("health", province="Zambézia")

# 3. Compute accurate areas across Mozambique's UTM 36S/37S boundary
provinces_area = geomoz.calculate_area(provinces, unit="km2", method="geodesic")
print(provinces_area[["Provincia", "area_km2"]].sort_values("area_km2", ascending=False))

# 4. Generate reproducible BibTeX citations for primary data sources
print(geomoz.cite("soils", "bibtex"))
```

---

## Available Datasets & Provenance

| Domain | Dataset (`geomoz.read(...)`) | Records | Year | CRS | Primary Source |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `admin` | `province` / `read_province()` | 11 | 2017 | `EPSG:4326` | [INE Moçambique](https://www.ine.gov.mz/) |
| `admin` | `district` / `read_district()` | 161 | 2017 | `EPSG:4326` | [INE Moçambique](https://www.ine.gov.mz/) |
| `admin` | `admin_post` / `read_admin_post()` | 459 | 2017 | `EPSG:4326` | [INE Moçambique](https://www.ine.gov.mz/) |
| `admin` | `village` / `read_village()` | ~11,524 | 2017 | `EPSG:4326` | [INE Moçambique](https://www.ine.gov.mz/) |
| `geoscience` | `geology` / `read_geology()` | ~50,000 | 2006 | `EPSG:4326` | [MIREME / DNGM (MIS)](https://mis.mireme.gov.mz/) |
| `geoscience` | `soils` | 2,526 | 1995 | `EPSG:4326` | [INIA / IIAM (Data Portal MZ)](https://dataportal.co.mz/dataset/116) |
| `geoscience` | `basins` | 58 | 2015 | `EPSG:4326` | [DNGRH (Data Portal MZ)](https://dataportal.co.mz/dataset/118) |
| `geoscience` | `rivers` | 6,343 | 2015 | `EPSG:4326` | [DNGRH (Data Portal MZ)](https://dataportal.co.mz/dataset/120) |
| `environment` | `protected_areas` | 33 | 2021 | `EPSG:4326` | [BIOFUND (Data Portal MZ)](https://dataportal.co.mz/dataset/8) |
| `infrastructure` | `health` | 1,573 | 2020 | `EPSG:4326` | [MISAU (Data Portal MZ)](https://dataportal.co.mz/dataset/12) |
| `infrastructure` | `schools` | 9,535 | 2022 | `EPSG:4326` | [MEC / MINEDH (Data Portal MZ)](https://dataportal.co.mz/dataset/32) |

Use `geomoz.get_provenance()` to inspect full source URLs, years, and licensing notes programmatically.

---

## Documentation

### English
- **[Scientific Tutorials (English)](docs/tutorials-en.md)** — End-to-end workflows (cross-UTM area benchmark, multi-domain GIS, WDPA, citations)
- **[API Reference](docs/api-reference-en.md)** — Core API, `read()`, `load_wdpa()`, spatial tools, and caching
- **[Data Provenance & Licensing](docs/data-provenance.md)** — Institutional sources, license policy, and ETL cleaning log
- **[Contributing Guidelines](CONTRIBUTING.md)** — How to contribute, report issues, and run the test suite
- **[Code of Conduct](CODE_OF_CONDUCT.md)** — Community participation standards
- **[Changelog](CHANGELOG.md)** — Version history

### Português
- **[README em Português](README.pt.md)** — Visão geral em português
- **[Guia Completo](docs/guia-completo.md)** — Documentação detalhada
- **[Tutorial Educativo](docs/tutorial.md)** — Guia passo a passo
- **[Referência Rápida](docs/referencia-rapida.md)** — Folha de consulta rápida
- **[Mapeamento Geológico](docs/mapeamento-geologico.md)** — Fluxos de trabalho geológicos
- **[Exemplos](examples/)** — Scripts de exemplo

---

## Citation

If you use **GeoMoz** in scientific work, please cite both the software (see [CITATION.cff](CITATION.cff)) and the underlying institutional datasets:

```python
import geomoz

print(geomoz.cite("geomoz", "bibtex"))
print(geomoz.cite("all", "bibtex"))
```

---

## License

GeoMoz source code is released under the **MIT License** — see [LICENSE](LICENSE). Primary institutional datasets retain their respective attribution requirements as documented via `geomoz.get_provenance()`.
