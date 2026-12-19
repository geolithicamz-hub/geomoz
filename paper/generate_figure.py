"""
Generate Figure 1 for the GeoMoz JOSS manuscript (300 DPI).

Demonstrates three core capabilities of GeoMoz on real Mozambique data:
  (A) National administrative boundaries (INE 2017), the 36°E UTM 36S/37S
      zone boundary, and protected areas (WDPA via ``geomoz.load_wdpa`` or
      BIOFUND hosted layer).
  (B) Multi-domain spatial integration in Zambézia (straddling 36°E):
      DNGRH hydrographic basins & rivers + MISAU health facilities.
  (C) Quantitative area-accuracy benchmark comparing naive single-zone UTM
      (EPSG:32736) vs. GeoMoz 36°E meridian-split UTM against exact WGS 84
      geodesic area across all 11 provinces.

Usage
-----
    python paper/generate_figure.py
"""

import argparse
from pathlib import Path
import sys

import geopandas as gpd
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import geomoz  # noqa: E402


def _load_layer(name: str, filename: str, staging_dir: Path) -> gpd.GeoDataFrame:
    local_path = staging_dir / filename
    if local_path.exists():
        return gpd.read_file(local_path)
    return geomoz.read(name)


def generate_figure(
    output_path: Path,
    staging_dir: Path,
    wdpa_gdb: Path = None,
) -> dict:
    provinces = geomoz.read_province()
    zambezia = provinces[provinces["Provincia"] == "Zambézia"].copy()

    # Load Tier-1 multi-domain layers
    basins = _load_layer("basins", "basins_2015.gpkg", staging_dir)
    rivers = _load_layer("rivers", "rivers_2015.gpkg", staging_dir)
    health = _load_layer("health", "health_2020.gpkg", staging_dir)

    if wdpa_gdb is not None and wdpa_gdb.exists():
        protected = geomoz.load_wdpa(wdpa_gdb, desig_eng="National Park")
        pa_label = "National Parks (WDPA, n=10)"
    else:
        protected = _load_layer("protected_areas", "protected_areas_2021.gpkg", staging_dir)
        pa_label = "Protected Areas (BIOFUND)"

    # Clip basins & rivers to Zambézia; filter health to Zambézia
    basins_zamb = gpd.clip(basins, zambezia)
    rivers_zamb = gpd.clip(rivers, zambezia)
    if "RioOrdem" in rivers_zamb.columns:
        major_rivers = rivers_zamb[rivers_zamb["RioOrdem"] >= 11]
        if len(major_rivers) == 0:
            major_rivers = rivers_zamb
    else:
        major_rivers = rivers_zamb

    health_zamb = health[health["Provincia"].astype(str).str.lower() == "zambézia"].copy()

    # Benchmark: Geodesic vs Split-UTM vs Naive Single-Zone UTM (EPSG:32736)
    geo_df = geomoz.calculate_area(provinces, unit="km2", method="geodesic")
    split_df = geomoz.calculate_area(provinces, unit="km2", method="utm")
    naive_36s = provinces.to_crs("EPSG:32736").geometry.area / 1_000_000.0

    bench = geo_df[["Provincia", "area_km2"]].rename(columns={"area_km2": "geodesic_km2"})
    bench["split_utm_km2"] = split_df["area_km2"].values
    bench["naive_36s_km2"] = naive_36s.values
    bench["err_split_pct"] = (
        (bench["split_utm_km2"] - bench["geodesic_km2"]).abs()
        / bench["geodesic_km2"]
        * 100.0
    )
    bench["err_naive_pct"] = (
        (bench["naive_36s_km2"] - bench["geodesic_km2"]).abs()
        / bench["geodesic_km2"]
        * 100.0
    )
    bench = bench.sort_values("err_naive_pct", ascending=True).reset_index(drop=True)

    # ------------------------------------------------------------------
    # Create clean 3-panel 300 DPI publication figure
    # ------------------------------------------------------------------
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
        }
    )

    fig = plt.figure(figsize=(15.5, 5.8), dpi=300, facecolor="white")
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.15, 1.25], wspace=0.38)

    # Panel A: National map + 36°E UTM boundary + National Parks
    ax1 = fig.add_subplot(gs[0, 0])
    provinces.plot(ax=ax1, color="#ECEFF1", edgecolor="#546E7A", linewidth=0.7)
    zambezia.plot(ax=ax1, color="#FFE082", edgecolor="#E65100", linewidth=1.3, alpha=0.85)
    protected.plot(ax=ax1, color="#2E7D32", edgecolor="#1B5E20", linewidth=0.5, alpha=0.65)
    ax1.axvline(36.0, color="#C62828", linestyle="--", linewidth=1.3, zorder=5)
    ax1.text(32.9, -10.55, "UTM 36S\n(EPSG:32736)", color="#B71C1C", fontsize=8, ha="center", fontweight="bold")
    ax1.text(38.7, -10.55, "UTM 37S\n(EPSG:32737)", color="#B71C1C", fontsize=8, ha="center", fontweight="bold")
    ax1.set_xlim(29.8, 41.4)
    ax1.set_ylim(-27.3, -9.6)
    ax1.set_xlabel("Longitude (°E)")
    ax1.set_ylabel("Latitude (°S)")
    ax1.set_title("(A) Mozambique UTM Zones & Parks")
    ax1.grid(True, linestyle=":", alpha=0.4)
    ax1.legend(
        handles=[
            Patch(facecolor="#FFE082", edgecolor="#E65100", label="Zambézia (crosses 36°E)"),
            Patch(facecolor="#2E7D32", edgecolor="#1B5E20", alpha=0.65, label=pa_label),
            Line2D([0], [0], color="#C62828", linestyle="--", lw=1.3, label="36°E UTM meridian"),
        ],
        loc="lower right",
        fontsize=7.3,
        framealpha=0.92,
    )

    # Panel B: Multi-domain integration in Zambézia
    ax2 = fig.add_subplot(gs[0, 1])
    basins_zamb.plot(
        ax=ax2,
        column="Nome",
        cmap="Pastel2",
        edgecolor="#455A64",
        linewidth=0.65,
        alpha=0.85,
        legend=False,
    )
    major_rivers.plot(ax=ax2, color="#1565C0", linewidth=0.45, alpha=0.65)
    zambezia.boundary.plot(ax=ax2, color="#212121", linewidth=1.2)
    health_zamb.plot(
        ax=ax2,
        color="#D32F2F",
        edgecolor="white",
        linewidth=0.35,
        markersize=14,
        alpha=0.9,
        zorder=6,
    )
    ax2.axvline(36.0, color="#C62828", linestyle="--", linewidth=1.1, alpha=0.8, zorder=5)
    ax2.set_xlabel("Longitude (°E)")
    ax2.set_ylabel("Latitude (°S)")
    ax2.set_title(f"(B) Zambézia Multi-Domain (n={len(health_zamb)} clinics)")
    ax2.grid(True, linestyle=":", alpha=0.4)
    ax2.legend(
        handles=[
            Patch(facecolor="#B3E2CD", edgecolor="#455A64", label=f"DNGRH Basins (n={len(basins_zamb)})"),
            Line2D([0], [0], color="#1565C0", lw=1.1, label="DNGRH Rivers"),
            Line2D(
                [0],
                [0],
                marker="o",
                color="w",
                markerfacecolor="#D32F2F",
                markeredgecolor="white",
                markersize=6,
                label=f"MISAU Health Facilities (n={len(health_zamb)})",
            ),
            Line2D([0], [0], color="#C62828", linestyle="--", lw=1.1, label="36°E meridian"),
        ],
        loc="lower right",
        fontsize=7.3,
        framealpha=0.94,
    )

    # Panel C: Area distortion benchmark across all 11 provinces
    ax3 = fig.add_subplot(gs[0, 2])
    y = np.arange(len(bench))
    height = 0.36
    ax3.barh(
        y + height / 2,
        bench["err_naive_pct"],
        height=height,
        color="#EF6C00",
        alpha=0.85,
        label="Single-zone UTM 36S (naive)",
    )
    ax3.barh(
        y - height / 2,
        bench["err_split_pct"],
        height=height,
        color="#1565C0",
        alpha=0.9,
        label="GeoMoz Split-UTM (36S + 37S)",
    )
    ax3.set_yticks(y)
    ax3.set_yticklabels(bench["Provincia"], fontsize=8.3)
    ax3.set_xlabel("Relative Area Error vs. WGS 84 Geodesic (%)")
    ax3.set_title("(C) Provincial Area Error Benchmark")
    ax3.grid(axis="x", linestyle=":", alpha=0.5)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.legend(loc="lower right", fontsize=7.6, framealpha=0.92)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.subplots_adjust(left=0.055, right=0.985, top=0.90, bottom=0.12)
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Export reproducible tabular benchmark results alongside Figure 1
    from geomoz.catalog import DEFAULT_DATA_REVISION

    bench_export = bench.sort_values("geodesic_km2", ascending=False).copy()
    bench_export["data_revision"] = DEFAULT_DATA_REVISION
    csv_path = output_path.parent / "benchmark_results.csv"
    bench_export.to_csv(csv_path, index=False, float_format="%.6f")
    print(f"Benchmark CSV saved to: {csv_path}")

    stats = {
        "max_naive_err_pct": float(bench["err_naive_pct"].max()),
        "max_naive_prov": str(bench.iloc[-1]["Provincia"]),
        "max_split_err_pct": float(bench["err_split_pct"].max()),
        "zambezia_geo_km2": float(bench.loc[bench["Provincia"] == "Zambézia", "geodesic_km2"].iloc[0]),
        "zambezia_split_err_pct": float(bench.loc[bench["Provincia"] == "Zambézia", "err_split_pct"].iloc[0]),
        "zambezia_health_n": int(len(health_zamb)),
        "zambezia_basins_n": int(len(basins_zamb)),
        "total_geo_km2": float(bench["geodesic_km2"].sum()),
    }
    print("Benchmark summary:", stats)
    print(f"Figure saved to: {output_path}")
    return stats


def main():
    parser = argparse.ArgumentParser(description="Generate JOSS Figure 1 for GeoMoz.")
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_ROOT / "paper" / "figure1_geomoz_overview.png",
    )
    parser.add_argument(
        "--staging-dir",
        type=Path,
        default=REPO_ROOT / "data_staging",
    )
    parser.add_argument(
        "--wdpa-gdb",
        type=Path,
        default=Path(
            r"c:\Users\heltr\Downloads\WDPA_WDOECM_Dec2026_Public_MOZ\WDPA_WDOECM_Dec2026_Public_MOZ.gdb"
        ),
    )
    args = parser.parse_args()
    generate_figure(args.output, args.staging_dir, args.wdpa_gdb)


if __name__ == "__main__":
    main()
