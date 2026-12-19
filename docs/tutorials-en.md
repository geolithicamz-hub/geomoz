# GeoMoz Scientific Tutorials (English)

This guide presents four complete, reproducible research workflows using **GeoMoz (`v0.2.0`)**.

---

## Tutorial 1: Administrative Boundaries & Cross-UTM-Zone Area Rigor

Mozambique spans **UTM Zone 36S (`EPSG:32736`, 30°E–36°E)** and **UTM Zone 37S (`EPSG:32737`, 36°E–42°E)**. Provinces such as **Zambézia** and **Niassa** straddle the **36°E meridian**, where projecting into a single UTM zone introduces systematic distortion.

```python
import geomoz

# Load all 11 provinces in EPSG:4326
provinces = geomoz.read("province")

# Compare exact WGS 84 ellipsoidal geodesic area vs. 36°E meridian-split UTM area
geo_area = geomoz.calculate_area(provinces, unit="km2", method="geodesic")
utm_area = geomoz.calculate_area(provinces, unit="km2", method="utm")

summary = geo_area[["Provincia", "area_km2"]].rename(columns={"area_km2": "geodesic_km2"})
summary["split_utm_km2"] = utm_area["area_km2"]
summary["rel_diff_pct"] = (
    (summary["split_utm_km2"] - summary["geodesic_km2"]).abs()
    / summary["geodesic_km2"]
    * 100
)

print(summary.sort_values("geodesic_km2", ascending=False).to_string(index=False))
```

On the official INE 2017 boundaries, WGS 84 geodesic and 36°E meridian-split UTM agree to within **0.0015%** for Zambézia (`103,165.56 km²` vs. `103,167.07 km²`) and within **< 0.08%** across all 11 provinces.

---

## Tutorial 2: Multi-Domain Geoscience & Infrastructure Integration

Using `geomoz.read()`, researchers can combine geoscience layers (`geology`, `soils`, `basins`, `rivers`) with public infrastructure (`health`, `schools`) in a few lines of Python:

```python
import geopandas as gpd
import geomoz

# Discover layers by scientific domain
print(geomoz.list_datasets("geoscience"))
print(geomoz.list_datasets("infrastructure"))

# Load and automatically clip/filter to Zambézia province
basins = geomoz.read("basins", province="Zambézia")
soils = geomoz.read("soils", province="Zambézia")
health = geomoz.read("health", province="Zambézia")
schools = geomoz.read("schools", province="Zambézia", Abreviacao="ESG1")

# Quantify health facilities per hydrographic basin in Zambézia
joined = gpd.sjoin(health, basins[["Nome", "geometry"]], predicate="within", how="inner")
counts = joined.groupby("Nome").size().sort_values(ascending=False)
print("Top basins by health facility count in Zambézia:")
print(counts.head(10))

# Compute geodesic area of each FAO soil class in Zambézia
soils_area = geomoz.calculate_area(soils, unit="km2", method="geodesic")
soil_summary = soils_area.groupby("CLASS_FAO")["area_km2"].sum().sort_values(ascending=False)
print(soil_summary.head(10))
```

---

## Tutorial 3: License-Compliant Integration of Protected Planet (WDPA)

Because **UNEP-WCMC and IUCN** prohibit third-party redistribution of raw WDPA files, GeoMoz never mirrors WDPA on Hugging Face. Instead, download the official Mozambique profile directly from [Protected Planet](https://www.protectedplanet.net/country/MOZ) and load it locally with `geomoz.load_wdpa()`:

```python
import geomoz

wdpa_gdb = "path/to/WDPA_WDOECM_Dec2026_Public_MOZ.gdb"

# Auto-detects the polygon layer inside the File Geodatabase, validates geometries,
# and enforces EPSG:4326
parks = geomoz.load_wdpa(wdpa_gdb, desig_eng="National Park")
parks = geomoz.calculate_area(parks, unit="km2", method="geodesic")

print(parks[["NAME", "IUCN_CAT", "STATUS_YR", "area_km2"]].sort_values("area_km2", ascending=False))

# Spatially clip all protected areas to a specific province
zamb_pa = geomoz.load_wdpa(wdpa_gdb, province="Zambézia")
print(f"Protected area polygons intersecting Zambézia: {len(zamb_pa)}")

# Print the mandatory UNEP-WCMC citation
print(geomoz.cite("wdpa", "apa"))
```

---

## Tutorial 4: Reproducible Provenance, Caching, and Citations

Every dataset supported by GeoMoz carries structured institutional provenance and ready-to-use academic citations:

```python
import geomoz

# Inspect source institutions, URLs, years, and license notes
print(geomoz.get_provenance()[["name", "year", "source", "source_url"]])

# Export BibTeX entries for a manuscript
print(geomoz.cite("geomoz", "bibtex"))
print(geomoz.cite("geology", "bibtex"))
print(geomoz.cite("soils", "bibtex"))
print(geomoz.cite("wdpa", "bibtex"))
```

To keep caches isolated in reproducible containers or HPC environments, set `GEOMOZ_CACHE_DIR`:

```bash
export GEOMOZ_CACHE_DIR="/scratch/geomoz_cache"
```
