"""
Reproducible ETL & Data Quality Pipeline for GeoMoz Tier-1 Datasets.

Reads raw GeoJSON files exported from Data Portal Moçambique, applies
documented quality-control transformations, converts them to compact
EPSG:4326 GeoPackages (.gpkg) ready for publication on Hugging Face
(``geolithicamz/geomoz-data``), and writes a transparent ``BUILD_REPORT.md``.

Usage
-----
    python scripts/prepare_datasets.py --input-dir "C:\\Users\\heltr\\Downloads" --output-dir data_staging
"""

import argparse
import re
from pathlib import Path
from typing import List, Tuple

import geopandas as gpd
import pandas as pd


_REPEAT_GARBAGE_RE = re.compile(r"^(.)\1{5,}$")

_PROVINCE_NORMALIZATION = {
    "Zamb??zia": "Zambézia",
    "Zambezia": "Zambézia",
    "Maputo Provincia": "Maputo Província",
    "Maputo": "Maputo Província",
    "MAPUTO PROVINCIA": "Maputo Província",
    "MAPUTO CIDADE": "Maputo Cidade",
    "CABO DELGADO": "Cabo Delgado",
    "GAZA": "Gaza",
    "INHAMBANE": "Inhambane",
    "MANICA": "Manica",
    "NAMPULA": "Nampula",
    "NIASSA": "Niassa",
    "SOFALA": "Sofala",
    "TETE": "Tete",
    "ZAMBEZIA": "Zambézia",
    "ZAMBÉZIA": "Zambézia",
}

_SCHOOL_ABBREV_LABELS = {
    "EP1": "Escola Primária do 1.º Grau",
    "EP2": "Escola Primária do 2.º Grau",
    "EPC": "Escola Primária Completa",
    "ESG1": "Escola Secundária Geral do 1.º Ciclo",
    "ESG2": "Escola Secundária Geral do 2.º Ciclo",
    "ET": "Ensino Técnico",
    "CA": "Centro de Alfabetização",
    "IS": "Instituto Superior",
    "Esc": "Escola",
    "Orf": "Orfanato / Centro Infantil",
    "PC": "Posto / Centro Comunitário",
}


def _clean_text(val):
    if pd.isna(val):
        return None
    s = str(val).strip()
    if not s or _REPEAT_GARBAGE_RE.match(s):
        return None
    return s


def _ensure_wgs84_and_valid(gdf: gpd.GeoDataFrame) -> Tuple[gpd.GeoDataFrame, int]:
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    elif gdf.crs.to_epsg() != 4326:
        gdf = gdf.to_crs("EPSG:4326")

    invalid_count = int((~gdf.geometry.is_valid).sum())
    if invalid_count > 0:
        gdf = gdf.copy()
        gdf["geometry"] = gdf.geometry.make_valid()
    return gdf, invalid_count


def _drop_esri_junk(gdf: gpd.GeoDataFrame, extra: Tuple[str, ...] = ()) -> gpd.GeoDataFrame:
    drop_cols = [
        c
        for c in ("Shape_STAr", "Shape_STLe", "Shape_Leng", "Shape_Area", "Shape_Le_1", *extra)
        if c in gdf.columns
    ]
    return gdf.drop(columns=drop_cols)


def prepare_basins(src: Path, dst: Path) -> dict:
    gdf = gpd.read_file(src)
    n_raw = len(gdf)
    gdf, fixed = _ensure_wgs84_and_valid(gdf)
    gdf = _drop_esri_junk(gdf)
    gdf.to_file(dst, driver="GPKG")
    return {
        "dataset": "basins",
        "source_file": src.name,
        "output_file": dst.name,
        "rows_in": n_raw,
        "rows_out": len(gdf),
        "invalid_repaired": fixed,
        "size_in_mb": round(src.stat().st_size / (1024 * 1024), 2),
        "size_out_mb": round(dst.stat().st_size / (1024 * 1024), 2),
        "notes": "Repaired invalid geometry via make_valid(); removed redundant ESRI Shape_* fields.",
    }


def prepare_rivers(src: Path, dst: Path) -> dict:
    gdf = gpd.read_file(src)
    n_raw = len(gdf)
    gdf, fixed = _ensure_wgs84_and_valid(gdf)
    gdf = _drop_esri_junk(gdf)
    gdf.to_file(dst, driver="GPKG")
    return {
        "dataset": "rivers",
        "source_file": src.name,
        "output_file": dst.name,
        "rows_in": n_raw,
        "rows_out": len(gdf),
        "invalid_repaired": fixed,
        "size_in_mb": round(src.stat().st_size / (1024 * 1024), 2),
        "size_out_mb": round(dst.stat().st_size / (1024 * 1024), 2),
        "notes": "Converted 75+ MB GeoJSON to compact GeoPackage; dropped Shape_* fields.",
    }


def prepare_soils(src: Path, dst: Path) -> dict:
    gdf = gpd.read_file(src)
    n_raw = len(gdf)
    gdf, fixed = _ensure_wgs84_and_valid(gdf)
    if "PROFUNDI>_" in gdf.columns:
        gdf = gdf.rename(columns={"PROFUNDI>_": "PROFUNDIDADE"})
    gdf = _drop_esri_junk(gdf)
    gdf.to_file(dst, driver="GPKG")
    return {
        "dataset": "soils",
        "source_file": src.name,
        "output_file": dst.name,
        "rows_in": n_raw,
        "rows_out": len(gdf),
        "invalid_repaired": fixed,
        "size_in_mb": round(src.stat().st_size / (1024 * 1024), 2),
        "size_out_mb": round(dst.stat().st_size / (1024 * 1024), 2),
        "notes": "Repaired 14 invalid polygons via make_valid(); renamed column 'PROFUNDI>_' to 'PROFUNDIDADE'.",
    }


def prepare_protected_areas(src: Path, dst: Path) -> dict:
    gdf = gpd.read_file(src)
    n_raw = len(gdf)
    gdf, fixed = _ensure_wgs84_and_valid(gdf)
    if "PROVINCE" in gdf.columns:
        gdf["Provincia"] = (
            gdf["PROVINCE"].astype(str).str.strip().replace(_PROVINCE_NORMALIZATION)
        )
    gdf = _drop_esri_junk(gdf, extra=("OBJECTID_1", "layer", "path"))
    gdf.to_file(dst, driver="GPKG")
    return {
        "dataset": "protected_areas",
        "source_file": src.name,
        "output_file": dst.name,
        "rows_in": n_raw,
        "rows_out": len(gdf),
        "invalid_repaired": fixed,
        "size_in_mb": round(src.stat().st_size / (1024 * 1024), 2),
        "size_out_mb": round(dst.stat().st_size / (1024 * 1024), 2),
        "notes": "Added normalized 'Provincia' column; removed QGIS/ESRI export fields (layer, path, Shape_*).",
    }


def prepare_health(src: Path, dst: Path) -> dict:
    gdf = gpd.read_file(src)
    n_raw = len(gdf)
    gdf, fixed = _ensure_wgs84_and_valid(gdf)

    # Filter strictly to Mozambique (source includes 4 border clinics in Zambia/Malawi/Zimbabwe)
    if "Country" in gdf.columns:
        gdf = gdf[gdf["Country"].astype(str).str.strip().str.lower() == "mozambique"].copy()

    # Rename reserved GeoPackage primary-key field 'FID' -> 'facility_id'
    if "FID" in gdf.columns:
        gdf = gdf.rename(columns={"FID": "facility_id"})

    # Normalize province name and clean corrupted placeholders
    if "Admin1" in gdf.columns:
        gdf["Provincia"] = (
            gdf["Admin1"].astype(str).str.strip().replace(_PROVINCE_NORMALIZATION)
        )
    if "Facility_n" in gdf.columns:
        gdf["Facility_n"] = gdf["Facility_n"].map(_clean_text)

    gdf = gdf.reset_index(drop=True)
    gdf.to_file(dst, driver="GPKG")
    return {
        "dataset": "health",
        "source_file": src.name,
        "output_file": dst.name,
        "rows_in": n_raw,
        "rows_out": len(gdf),
        "invalid_repaired": fixed,
        "size_in_mb": round(src.stat().st_size / (1024 * 1024), 2),
        "size_out_mb": round(dst.stat().st_size / (1024 * 1024), 2),
        "notes": (
            f"Filtered {n_raw - len(gdf)} non-Mozambique border records (Zambia/Malawi/Zimbabwe); "
            "normalized 'Provincia' (Zamb??zia -> Zambézia, Maputo Provincia -> Maputo Província); "
            "replaced repeated-character placeholders (DDDDDD...) with null."
        ),
    }


def prepare_schools(src: Path, dst: Path) -> dict:
    gdf = gpd.read_file(src)
    n_raw = len(gdf)
    gdf, fixed = _ensure_wgs84_and_valid(gdf)

    if "Provincia" in gdf.columns:
        gdf["Provincia"] = (
            gdf["Provincia"].astype(str).str.strip().replace(_PROVINCE_NORMALIZATION)
        )

    # Repair corrupted 'Classifi_1' values (6,261 rows containing 'EEEEEEE...')
    if "Classifi_1" in gdf.columns and "Abreviacao" in gdf.columns:
        cleaned = []
        for cls_val, abbr in zip(gdf["Classifi_1"], gdf["Abreviacao"]):
            c = _clean_text(cls_val)
            if c is None:
                a = _clean_text(abbr)
                c = _SCHOOL_ABBREV_LABELS.get(a, a)
            cleaned.append(c)
        gdf["Classifi_1"] = cleaned

    gdf = gdf.reset_index(drop=True)
    gdf.to_file(dst, driver="GPKG")
    return {
        "dataset": "schools",
        "source_file": src.name,
        "output_file": dst.name,
        "rows_in": n_raw,
        "rows_out": len(gdf),
        "invalid_repaired": fixed,
        "size_in_mb": round(src.stat().st_size / (1024 * 1024), 2),
        "size_out_mb": round(dst.stat().st_size / (1024 * 1024), 2),
        "notes": (
            "Repaired corrupted 'Classifi_1' placeholders ('EEEEEE...') using official "
            "Mozambican school abbreviations (EP1, EP2, EPC, ESG1, ESG2, ET, CA); "
            "normalized 'Provincia' names."
        ),
    }


def build_all(input_dir: Path, output_dir: Path) -> List[dict]:
    output_dir.mkdir(parents=True, exist_ok=True)
    jobs = [
        (prepare_basins, "vista-mapa (13).geojson", "basins_2015.gpkg"),
        (prepare_rivers, "vista-mapa (14).geojson", "rivers_2015.gpkg"),
        (prepare_soils, "vista-mapa (6).geojson", "soils_1995.gpkg"),
        (prepare_protected_areas, "vista-mapa (4).geojson", "protected_areas_2021.gpkg"),
        (prepare_health, "vista-mapa (2).geojson", "health_2020.gpkg"),
        (prepare_schools, "vista-mapa (18).geojson", "schools_2022.gpkg"),
    ]

    reports = []
    for fn, src_name, dst_name in jobs:
        src = input_dir / src_name
        dst = output_dir / dst_name
        if not src.exists():
            print(f"[SKIP] Missing input file: {src}")
            continue
        rep = fn(src, dst)
        reports.append(rep)
        print(
            f"[OK] {rep['dataset']:16s} | {rep['rows_in']} -> {rep['rows_out']} rows | "
            f"{rep['size_in_mb']:.2f} MB -> {rep['size_out_mb']:.2f} MB | "
            f"repaired={rep['invalid_repaired']}"
        )

    # Write transparent BUILD_REPORT.md
    lines = [
        "# GeoMoz Tier-1 Dataset Cleaning & GeoPackage Build Report",
        "",
        "| Dataset | Output GPKG | Rows (In -> Out) | Invalid Repaired | Size (GeoJSON -> GPKG) | Transformations |",
        "| :--- | :--- | :---: | :---: | :---: | :--- |",
    ]
    for r in reports:
        lines.append(
            f"| `{r['dataset']}` | `{r['output_file']}` | "
            f"{r['rows_in']} -> {r['rows_out']} | {r['invalid_repaired']} | "
            f"{r['size_in_mb']:.2f} MB -> {r['size_out_mb']:.2f} MB | {r['notes']} |"
        )
    report_path = output_dir / "BUILD_REPORT.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nReport written to: {report_path}")
    return reports


def main():
    parser = argparse.ArgumentParser(description="Clean and package GeoMoz Tier-1 GeoPackages.")
    parser.add_argument("--input-dir", type=Path, required=True, help="Directory containing raw GeoJSON files.")
    parser.add_argument("--output-dir", type=Path, default=Path("data_staging"), help="Output directory for .gpkg files.")
    args = parser.parse_args()
    build_all(args.input_dir, args.output_dir)


if __name__ == "__main__":
    main()
