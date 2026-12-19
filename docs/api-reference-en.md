# GeoMoz API Reference & Scientific Workflows

This guide documents the public Python API of **GeoMoz (`v0.2.0`)**, focusing on reproducible research workflows, cross-UTM-zone area calculation, local caching, and dataset provenance.

---

## 1. Unified Reader & Domain Catalog

GeoMoz organizes all 11 official datasets across four scientific domains (`admin`, `geoscience`, `environment`, `infrastructure`) and provides a single universal reader:

```python
import geomoz

geomoz.list_datasets()                      # Full 11-dataset catalog
geomoz.list_datasets("geoscience")          # geology, soils, basins, rivers

soils  = geomoz.read("soils", province="Tete")
basins = geomoz.read("basins", province="Zambézia")
health = geomoz.read("health", province="Zambézia")
schools = geomoz.read("schools", province="Maputo Cidade", Abreviacao="ESG1")
```

All `geobr`-style shortcut functions remain supported and delegate through the same standardized pipeline (`EPSG:4326`, local Hugging Face caching):

| Function | Primary Parameters | Available Years |
| :--- | :--- | :--- |
| `read_province` | `code_province="all"`, `name_province=None`, `year=2017`, `simplify_tolerance=None` | `2017` |
| `read_district` | `code_district="all"`, `name_district=None`, `year=2017`, `simplify_tolerance=None` | `2017` |
| `read_admin_post` | `code_admin_post="all"`, `name_admin_post=None`, `year=2017`, `simplify_tolerance=None` | `2017` |
| `read_village` | `code_village="all"`, `name_village=None`, `year=2017` | `2017` |
| `read_geology` | `code_geology="all"`, `name_geology=None`, `year=2006`, `simplify_tolerance=None`, plus lithostratigraphic filters (`ERA`, `PERIOD`, `SUITE`, `COMPLEX`, `Formation`, `TYPE`, etc.) | `2006` |

### Parameter Notes
- `code_*` and `name_*` are mutually exclusive; passing both raises `ValueError`.
- Numeric codes (e.g., `code_province=1` or `code_geology=3`) are automatically matched against zero-padded institutional codes (`"01"`, `"003"`).
- Requesting an unsupported `year` raises an explicit `ValueError` listing available years.
- `simplify_tolerance` (in CRS degrees, `> 0`) applies topology-preserving simplification (`preserve_topology=True`) on demand for lighter cartographic rendering.

---

## 2. Cross-UTM-Zone Spatial Utilities & Area Calculation

Mozambique extends from approximately **30.2°E to 40.9°E**, straddling the **36°E meridian** that separates **UTM Zone 36S (`EPSG:32736`)** and **UTM Zone 37S (`EPSG:32737`)**. Projecting national or central-Mozambique layers (e.g., Zambézia or Niassa) into a single UTM zone introduces systematic area distortion.

### `calculate_area(gdf, unit="km2", method="geodesic")`

- **`method="geodesic"` (default):** Computes exact ellipsoidal areas on the WGS 84 ellipsoid using `pyproj.Geod(ellps="WGS84")`. Distortion-free at any scale or meridian crossing.
- **`method="utm"`:** Detects whether the layer crosses 36°E. When it does, geometries are split along the 36°E meridian into western (`EPSG:32736`) and eastern (`EPSG:32737`) halves before computing and summing projected areas.
- Preserves the input `GeoDataFrame` CRS and appends `"area_km2"` (`unit="km2"`) or `"area_m2"` (`unit="m2"`).

### Hierarchical & Geological Spatial Functions

- `link_district_province(code_province="all", name_province=None, how="left", spatial=False)`
- `link_admin_post_district(code_district="all", name_district=None, how="left", spatial=False)`
- `link_village_district(code_district="all", name_district=None, how="left", spatial=False)`
- `get_hierarchy(code_province=None, name_province=None, include_villages=False, spatial=False)` (alias of `get_hierarchical_data`)
- `geology_by_province(code_province=None, name_province=None, how="intersection", **geology_filters)`
- `geology_by_district(code_district=None, name_district=None, how="intersection", **geology_filters)`
- `geology_by_admin_post(code_admin_post=None, name_admin_post=None, how="intersection", **geology_filters)`
- `geology_by_area(area, how="intersection", **geology_filters)`

---

## 3. License-Compliant Local Loaders (`load_wdpa`)

Datasets whose upstream licenses restrict third-party redistribution (such as UNEP-WCMC's Protected Planet / WDPA) are supported via local loaders rather than mirrored on Hugging Face:

```python
import geomoz

parks = geomoz.load_wdpa(
    "WDPA_WDOECM_Dec2026_Public_MOZ.gdb",
    desig_eng="National Park",
    province="Zambézia",
)
print(geomoz.cite("wdpa", "bibtex"))
```

See [Data Provenance & Licensing Policy](data-provenance.md) for full details.

---

## 4. Provenance & Reproducible Citations

Every built-in dataset carries structured institutional provenance:

```python
import geomoz

# Tabular provenance summary (source, URL, year, CRS, license)
prov = geomoz.get_provenance()
print(prov[["name", "year", "source", "source_url"]])

# Citations ready for manuscripts
print(geomoz.cite())                      # GeoMoz software (APA)
print(geomoz.cite("geology", "apa"))      # MIREME/DNGM geology (APA)
print(geomoz.cite("geology", "bibtex"))   # MIREME/DNGM geology (BibTeX)
print(geomoz.cite("all", "bibtex"))       # All datasets (BibTeX)
```

Primary institutional sources:
- **Administrative layers (2017):** Instituto Nacional de Estatística (INE), Moçambique (`https://www.ine.gov.mz/`).
- **Geological mapping (2006):** Ministério dos Recursos Minerais e Energia (MIREME) / Direcção Nacional de Geologia e Minas (DNGM), Mineral Information System (`https://mis.mireme.gov.mz/`).

---

## 5. Unified Local Cache

GeoMoz stores downloaded source GeoPackages and cached query results under a single root directory (`~/.cache/geomoz`), which can be overridden for reproducible or containerized environments via:

```bash
export GEOMOZ_CACHE_DIR="/path/to/cache"
```

Query caches (`geomoz.utils.cache.CachedGeoMoz` and `@cached`) serialize `GeoDataFrame` results as standard GeoPackage (`.gpkg`) files rather than `pickle`, ensuring safety and cross-version compatibility.

---

## 6. Visualization Helpers (`geomoz[viz]`)

Plotting helpers (`plot_provinces`, `plot_districts`, `plot_hierarchy`, `plot_villages`, `plot_geology`, `compare_maps`, `quick_map`, plus legacy full names) are lazily loaded via PEP 562 so importing `geomoz` never requires `matplotlib`.
