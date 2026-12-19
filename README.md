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
- **Hierarchical & Geological Spatial Operations:** Link administrative tiers (`link_district_province`, `link_admin_post_district`, `link_village_district`, `get_hierarchical_data`) and clip lithostratigraphic units to administrative or custom study areas (`geology_by_province`, `geology_by_district`, `geology_by_admin_post`, `geology_by_area`).
- **Reproducible Provenance & Citations:** Inspect primary institutional metadata with `get_dataset_provenance()` and generate APA or BibTeX references with `cite_dataset()` and `cite_geomoz()`.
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

# 1. Load administrative boundaries (EPSG:4326)
provinces = geomoz.read_province()
tete = geomoz.read_province(name_province="Tete")

# 2. Compute accurate areas across Mozambique's UTM 36S/37S boundary
provinces_area = geomoz.calculate_area(provinces, unit="km2", method="geodesic")
print(provinces_area[["Provincia", "area_km2"]].sort_values("area_km2", ascending=False))

# 3. Clip national geology (MIREME / DNGM) to a province
geo_tete = geomoz.geology_by_province(name_province="Tete")
print(f"Geological polygons in Tete: {len(geo_tete)}")

# 4. Generate reproducible BibTeX citations for primary data sources
print(geomoz.cite_dataset("geology", fmt="bibtex"))
```

---

## Available Datasets & Provenance

| Dataset | Function | Records | Year | CRS | Primary Source |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Provinces** | `read_province()` | 11 | 2017 | `EPSG:4326` | [INE Moçambique](https://www.ine.gov.mz/) |
| **Districts** | `read_district()` | 161 | 2017 | `EPSG:4326` | [INE Moçambique](https://www.ine.gov.mz/) |
| **Administrative Posts** | `read_admin_post()` | 459 | 2017 | `EPSG:4326` | [INE Moçambique](https://www.ine.gov.mz/) |
| **Villages / Settlements** | `read_village()` | ~11,524 | 2017 | `EPSG:4326` | [INE Moçambique](https://www.ine.gov.mz/) |
| **National Geology** | `read_geology()` | ~50,000 | 2006 | `EPSG:4326` | [MIREME / DNGM (MIS)](https://mis.mireme.gov.mz/) |

Use `geomoz.get_dataset_provenance()` to inspect full source URLs, years, and licensing notes programmatically.

---

## Documentation

### English
- **[API Reference & Scientific Workflows](docs/api-reference-en.md)** — Core API, cross-UTM area computation, caching, and provenance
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

print(geomoz.cite_geomoz("bibtex"))
print(geomoz.cite_dataset("all", fmt="bibtex"))
```

---

## License

GeoMoz source code is released under the **MIT License** — see [LICENSE](LICENSE). Primary institutional datasets retain their respective attribution requirements as documented via `geomoz.get_dataset_provenance()`.
