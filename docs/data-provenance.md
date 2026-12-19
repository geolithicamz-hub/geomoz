# Data Provenance, CRS Harmonization, Licensing & Quality Audit

GeoMoz implements a **license-aware, bitwise-reproducible data architecture** for scientific workflows in Mozambique.

---

## 1. Reproducibility Controls (Pinned Revision & SHA-256)

Every release of `GeoMoz` pins a specific commit SHA on Hugging Face (`geolithicamz/geomoz-data`) rather than tracking a mutable branch:

- **Pinned dataset revision (`v0.2.0`):** `b0ed60c54baed8e530ac4fedded5ebd0277c6832` (`geomoz.catalog.DEFAULT_DATA_REVISION`)
- **Cryptographic integrity:** Every hosted `.gpkg` file is registered with its verified **SHA-256** digest in `geomoz/catalog.py` and checked automatically by `geomoz.utils.data.verify_checksum()` on read/download.
- **Offline-first local cache:** Once downloaded and verified, datasets resolve directly from `~/.cache/geomoz` (or `GEOMOZ_CACHE_DIR`) with zero network calls.

---

## 2. Two-Tier Distribution & Licensing Policy

1. **Hosted Institutional Datasets (`geomoz.read(...)`):**
   Datasets with open institutional attribution terms are standardized to `EPSG:4326` GeoPackages (`.gpkg`) and hosted on Hugging Face (`geolithicamz/geomoz-data`).
2. **External User-Downloaded Datasets (`geomoz.load_wdpa(...)`):**
   Datasets whose upstream licenses prohibit third-party redistribution—specifically the **World Database on Protected Areas (WDPA)** managed by UNEP-WCMC and IUCN—are **never** mirrored in GeoMoz repositories. Users download the official release directly from `https://www.protectedplanet.net/country/MOZ` and ingest it locally via `geomoz.load_wdpa(path)`.

---

## 3. Dataset Provenance & CRS Harmonization Registry

| Domain | Dataset | Year | Source CRS | GeoMoz CRS | Primary Institution | Official URL |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `admin` | `province`, `district`, `admin_post`, `village` | 2017 | `EPSG:4326` | `EPSG:4326` | Instituto Nacional de Estatística (INE) | https://www.ine.gov.mz/ |
| `geoscience` | `geology` | 2006 | **`EPSG:4130`** (Moznet / ITRF94) | `EPSG:4326` | MIREME / Direcção Nacional de Geologia e Minas (DNGM) | https://mis.mireme.gov.mz/ |
| `geoscience` | `soils` | 1995 | `EPSG:4326` | `EPSG:4326` | INIA / IIAM (via Data Portal Moçambique) | https://dataportal.co.mz/dataset/116 |
| `geoscience` | `basins` | 2015 | `EPSG:4326` | `EPSG:4326` | DNGRH (via Data Portal Moçambique) | https://dataportal.co.mz/dataset/118 |
| `geoscience` | `rivers` | 2015 | `EPSG:4326` | `EPSG:4326` | DNGRH (via Data Portal Moçambique) | https://dataportal.co.mz/dataset/120 |
| `environment` | `protected_areas` | 2021 | `EPSG:4326` | `EPSG:4326` | BIOFUND (via Data Portal Moçambique) | https://dataportal.co.mz/dataset/8 |
| `environment` | `wdpa` *(local loader)* | 2026 | `EPSG:4326` | `EPSG:4326` | UNEP-WCMC & IUCN (Protected Planet) | https://www.protectedplanet.net/country/MOZ |
| `infrastructure` | `health` | 2020 | `EPSG:4326` | `EPSG:4326` | MISAU (via Data Portal Moçambique) | https://dataportal.co.mz/dataset/12 |
| `infrastructure` | `schools` | 2022 | `EPSG:4326` | `EPSG:4326` | MEC / MINEDH (via Data Portal Moçambique) | https://dataportal.co.mz/dataset/32 |

### Geological CRS Note (`EPSG:4130` → `EPSG:4326`)
The official MIREME *Seamless Geology 250K* service declares `EPSG:4130` (**Moznet / ITRF94**, Mozambique's official national geodetic datum, aligned with WGS 84 at the decimeter level). Rather than conflating `EPSG:4130` and `EPSG:4326`, GeoMoz records `source_crs="EPSG:4130"` explicitly in its provenance catalog while serving the harmonized `geology_2006.gpkg` in `EPSG:4326` for consistent multi-layer overlays.

---

## 4. Quantitative ETL Data-Quality Audit (`scripts/prepare_datasets.py`)

All cleaning operations on the six Tier-1 datasets integrated in `v0.2.0` are fully scripted and audited:

| Dataset | Rows (In → Out) | Invalid Geom (Before → After) | Null/Empty Geom | Out-of-Country Removed | Attribute / Encoding Fixes | Size (GeoJSON → GPKG) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| `basins` | 58 → 58 | 1 → 0 | 0 | 0 | Dropped redundant ESRI `Shape_*` fields | 14.65 → 2.90 MB |
| `rivers` | 6,343 → 6,343 | 0 → 0 | 0 | 0 | Dropped ESRI `Shape_*` fields; spatial-indexed GPKG | 75.41 → 20.88 MB |
| `soils` | 2,526 → 2,526 | 14 → 0 | 0 | 0 | Renamed `PROFUNDI>_` → `PROFUNDIDADE` | 9.54 → 3.11 MB |
| `protected_areas` | 33 → 33 | 0 → 0 | 0 | 0 | Normalized `Provincia`; dropped QGIS export fields | 3.24 → 0.91 MB |
| `health` | 1,577 → 1,573 | 0 → 0 | 0 | 4 (ZM/MW/ZW) | `FID` → `facility_id`; `Zamb??zia` → `Zambézia`; cleaned `DDDDDD...` | 0.73 → 0.44 MB |
| `schools` | 9,535 → 9,535 | 0 → 0 | 0 | 0 | Restored 6,261 `EEEEEE...` labels via official taxonomy (`EP1`, `EPC`, `ESG1`…); normalized `Provincia` | 8.26 → 2.59 MB |

*Total storage reduction:* **111.83 MB** raw GeoJSON → **30.83 MB** verified GeoPackage files (~3.6× smaller, 0 invalid geometries).
