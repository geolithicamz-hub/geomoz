# Data Provenance, Licensing Policy & Quality Control

GeoMoz implements a **license-aware data architecture** designed for scientific reproducibility and legal compliance with upstream data providers.

---

## 1. Two-Tier Distribution Policy

1. **Hosted Institutional Datasets (`geomoz.read(...)`):**
   Datasets with open institutional attribution terms are standardized to `EPSG:4326` GeoPackages (`.gpkg`) and hosted on Hugging Face (`geolithicamz/geomoz-data`) for automatic download and local caching.
2. **External User-Downloaded Datasets (`geomoz.load_wdpa(...)`):**
   Datasets whose upstream licenses prohibit third-party redistribution — notably the **World Database on Protected Areas (WDPA)** managed by UNEP-WCMC and IUCN — are **never** mirrored in GeoMoz repositories. Users download the official release directly from the provider and ingest it locally through dedicated GeoMoz loaders that validate geometry, harmonize CRS, and provide mandatory citations.

---

## 2. Dataset Provenance Registry

| Domain | Dataset | Year | Primary Institution | Official URL | Distribution |
| :--- | :--- | :---: | :--- | :--- | :--- |
| `admin` | `province`, `district`, `admin_post`, `village` | 2017 | Instituto Nacional de Estatística (INE), Moçambique | https://www.ine.gov.mz/ | Hosted (`.gpkg`) |
| `geoscience` | `geology` | 2006 | Ministério dos Recursos Minerais e Energia (MIREME) / Direcção Nacional de Geologia e Minas (DNGM) | https://mis.mireme.gov.mz/ | Hosted (`.gpkg`) |
| `geoscience` | `soils` | 1995 | Instituto Nacional de Investigação Agronómica (INIA / IIAM), via Data Portal Moçambique | https://dataportal.co.mz/dataset/116 | Hosted (`.gpkg`) |
| `geoscience` | `basins` | 2015 | Direcção Nacional de Gestão de Recursos Hídricos (DNGRH), via Data Portal Moçambique | https://dataportal.co.mz/dataset/118 | Hosted (`.gpkg`) |
| `geoscience` | `rivers` | 2015 | Direcção Nacional de Gestão de Recursos Hídricos (DNGRH), via Data Portal Moçambique | https://dataportal.co.mz/dataset/120 | Hosted (`.gpkg`) |
| `environment` | `protected_areas` | 2021 | BIOFUND — Fundação para a Conservação da Biodiversidade, via Data Portal Moçambique | https://dataportal.co.mz/dataset/8 | Hosted (`.gpkg`) |
| `environment` | `wdpa` | 2026 | UNEP-WCMC & IUCN — Protected Planet | https://www.protectedplanet.net/country/MOZ | Local (`load_wdpa`) |
| `infrastructure` | `health` | 2020 | Ministério da Saúde (MISAU), via Data Portal Moçambique | https://dataportal.co.mz/dataset/12 | Hosted (`.gpkg`) |
| `infrastructure` | `schools` | 2022 | Ministério da Educação e Cultura (MEC / MINEDH), via Data Portal Moçambique | https://dataportal.co.mz/dataset/32 | Hosted (`.gpkg`) |

---

## 3. Transparent Data Cleaning & ETL Pipeline

All transformations applied to raw institutional GeoJSON exports before packaging into GeoPackages are scripted and reproducible via [`scripts/prepare_datasets.py`](../scripts/prepare_datasets.py):

- **Topological repair (`make_valid()`):** Repaired 1 invalid polygon in `basins` and 14 invalid polygons in `soils` so spatial overlays and clipping never fail with `GEOSException`.
- **CRS standardization:** Verified and enforced `EPSG:4326` (WGS 84) across every layer.
- **Border integrity (`health`):** Removed 4 border facilities located outside Mozambique (`Country` in `{Zambia, Malawi, Zimbabwe}`), retaining all 1,573 Mozambican facilities; renamed GDAL-reserved primary key `FID` to `facility_id`.
- **Attribute normalization & encoding cleanup:** Normalized province labels (`Zamb??zia` → `Zambézia`, `Maputo Provincia` → `Maputo Província`), replaced corrupted repeated-character placeholders (`DDDDDD...` in `health`; 6,261 `EEEEEE...` school labels in `schools` reconstructed from official abbreviations `EP1`, `EP2`, `EPC`, `ESG1`, `ESG2`, `ET`, `CA`), and renamed `PROFUNDI>_` to `PROFUNDIDADE` in `soils`.
- **Storage optimization:** Converted 111.83 MB of raw GeoJSON exports into 30.83 MB of indexed GeoPackage files (~3.6x reduction).
