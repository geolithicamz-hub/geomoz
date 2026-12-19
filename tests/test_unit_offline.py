"""
Comprehensive offline unit tests for GeoMoz using synthetic GeoPackage fixtures.

These tests run completely offline (no network access) and exercise every
core module: dataset readers, parameter validation, cross-UTM-zone spatial
operations, geodesic/split-UTM area computation, GeoPackage caching,
provenance/citation utilities, and offline plotting helpers.
"""

import os
import sys

import geopandas as gpd
import pytest
from shapely.geometry import Point, Polygon

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import geomoz  # noqa: E402
from geomoz.citation import (  # noqa: E402
    cite,
    get_provenance,
)
from geomoz.spatial import (  # noqa: E402
    _check_cross_zone_boundary,
    _ensure_projected_crs,
    _get_utm_zone_for_mozambique,
    _split_by_utm_meridian,
    calculate_area,
    geology_by_admin_post,
    geology_by_area,
    geology_by_district,
    geology_by_province,
    get_hierarchical_data,
    link_admin_post_district,
    link_district_province,
    link_village_district,
)
from geomoz.utils import cache as cache_mod  # noqa: E402
from geomoz.utils.data import get_cache_dir  # noqa: E402


# ---------------------------------------------------------------------------
# Synthetic Mozambique GeoPackage fixtures (offline, deterministic)
# ---------------------------------------------------------------------------

@pytest.fixture
def synthetic_data_dir(tmp_path, monkeypatch):
    """Create deterministic synthetic Mozambique GeoPackages in a temp dir
    and monkeypatch get_data_path so all readers run 100% offline.
    """
    # Province 01: Tete (west of 36°E -> UTM 36S)
    # Province 02: Zambézia (crosses 36°E -> spans UTM 36S & 37S)
    # Province 03: Nampula (east of 36°E -> UTM 37S)
    provinces = gpd.GeoDataFrame(
        {
            "CodProv": ["01", "02", "03"],
            "Provincia": ["Tete", "Zambézia", "Nampula"],
            "geometry": [
                Polygon([(32.0, -16.5), (34.0, -16.5), (34.0, -15.0), (32.0, -15.0)]),
                Polygon([(35.0, -17.5), (37.0, -17.5), (37.0, -16.0), (35.0, -16.0)]),
                Polygon([(38.0, -15.5), (40.0, -15.5), (40.0, -14.0), (38.0, -14.0)]),
            ],
        },
        crs="EPSG:4326",
    )

    districts = gpd.GeoDataFrame(
        {
            "CodDist": ["0101", "0201", "0301"],
            "Distrito": ["Cidade de Tete", "Mocuba", "Cidade de Nampula"],
            "CodProv": ["01", "02", "03"],
            "Provincia": ["Tete", "Zambézia", "Nampula"],
            "geometry": [
                Polygon([(32.2, -16.2), (33.5, -16.2), (33.5, -15.3), (32.2, -15.3)]),
                Polygon([(35.5, -17.2), (36.8, -17.2), (36.8, -16.2), (35.5, -16.2)]),
                Polygon([(38.5, -15.2), (39.5, -15.2), (39.5, -14.3), (38.5, -14.3)]),
            ],
        },
        crs="EPSG:4326",
    )

    admin_posts = gpd.GeoDataFrame(
        {
            "CodPosto": ["010101", "020101", "030101"],
            "Posto": ["Tete Sede", "Mocuba Sede", "Nampula Sede"],
            "CodDist": ["0101", "0201", "0301"],
            "Distrito": ["Cidade de Tete", "Mocuba", "Cidade de Nampula"],
            "CodProv": ["01", "02", "03"],
            "Provincia": ["Tete", "Zambézia", "Nampula"],
            "geometry": [
                Polygon([(32.4, -16.0), (33.2, -16.0), (33.2, -15.5), (32.4, -15.5)]),
                Polygon([(35.7, -17.0), (36.5, -17.0), (36.5, -16.4), (35.7, -16.4)]),
                Polygon([(38.7, -15.0), (39.3, -15.0), (39.3, -14.5), (38.7, -14.5)]),
            ],
        },
        crs="EPSG:4326",
    )

    # Deliberately use raw uppercase source column names to test normalization
    villages = gpd.GeoDataFrame(
        {
            "ID": ["101", "201", "301"],
            "NAME": ["Moatize Vila", "Mocuba Centro", "Nampula Centro"],
            "POSTO": ["Tete Sede", "Mocuba Sede", "Nampula Sede"],
            "DISTRITO": ["Cidade de Tete", "Mocuba", "Cidade de Nampula"],
            "PROVINCIA": ["Tete", "Zambézia", "Nampula"],
            "LATITUDE": [-15.8, -16.7, -14.8],
            "LONGITUDE": [32.8, 36.1, 39.0],
            "geometry": [
                Point(32.8, -15.8),
                Point(36.1, -16.7),
                Point(39.0, -14.8),
            ],
        },
        crs="EPSG:4326",
    )

    geology = gpd.GeoDataFrame(
        {
            "code2006": ["001", "002", "003"],
            "Legend": ["Tete Gabbro-Anorthosite", "Mocuba Gneiss", "Malema Granite"],
            "ERA": ["MESOPROTEROZOIC", "PROTEROZOIC", "NEOPROTEROZOIC"],
            "SUITE": ["Tete", "Mocuba", "Malema"],
            "TYPE": ["Igneous", "Metamorphic", "Igneous"],
            "geometry": [
                Polygon([(32.3, -16.1), (33.6, -16.1), (33.6, -15.4), (32.3, -15.4)]),
                Polygon([(35.4, -17.1), (36.7, -17.1), (36.7, -16.3), (35.4, -16.3)]),
                Polygon([(38.4, -15.1), (39.6, -15.1), (39.6, -14.4), (38.4, -14.4)]),
            ],
        },
        crs="EPSG:4326",
    )

    file_map = {
        "province_2017.gpkg": tmp_path / "province_2017.gpkg",
        "district_2017.gpkg": tmp_path / "district_2017.gpkg",
        "adminpost_2017.gpkg": tmp_path / "adminpost_2017.gpkg",
        "village_2017.gpkg": tmp_path / "village_2017.gpkg",
        "geology_2006.gpkg": tmp_path / "geology_2006.gpkg",
    }

    provinces.to_file(file_map["province_2017.gpkg"], driver="GPKG")
    districts.to_file(file_map["district_2017.gpkg"], driver="GPKG")
    admin_posts.to_file(file_map["adminpost_2017.gpkg"], driver="GPKG")
    villages.to_file(file_map["village_2017.gpkg"], driver="GPKG")
    geology.to_file(file_map["geology_2006.gpkg"], driver="GPKG")

    # Tier-1 domain synthetic GeoPackages for geomoz.read() tests
    soils = gpd.GeoDataFrame(
        {
            "MOSOEQA": ["Rl", "Fa"],
            "AGRUP_SOLO": ["Solos rioliticos", "Ferralic Arenosols"],
            "CLASS_FAO": ["Eutric Leptosol", "Ferralic Arenosols"],
            "PROFUNDIDADE": ["Raso", "Profundo"],
            "geometry": [
                Polygon([(32.3, -16.1), (33.6, -16.1), (33.6, -15.4), (32.3, -15.4)]),
                Polygon([(35.4, -17.1), (36.7, -17.1), (36.7, -16.3), (35.4, -16.3)]),
            ],
        },
        crs="EPSG:4326",
    )
    basins = gpd.GeoDataFrame(
        {
            "Nome": ["ZAMBEZE", "LICUNGO"],
            "AreaKm2": [10000.0, 5000.0],
            "geometry": [
                Polygon([(32.1, -16.4), (33.8, -16.4), (33.8, -15.2), (32.1, -15.2)]),
                Polygon([(35.2, -17.4), (36.8, -17.4), (36.8, -16.1), (35.2, -16.1)]),
            ],
        },
        crs="EPSG:4326",
    )
    health = gpd.GeoDataFrame(
        {
            "facility_id": [1, 2],
            "Provincia": ["Tete", "Zambézia"],
            "Facility_n": ["Hospital Provincial de Tete", "Centro de Saúde Mocuba"],
            "Facility_t": ["Hospital Provincial", "Centro de Saúde Rural II"],
            "geometry": [Point(32.8, -15.8), Point(36.1, -16.7)],
        },
        crs="EPSG:4326",
    )

    file_map["soils_1995.gpkg"] = tmp_path / "soils_1995.gpkg"
    file_map["basins_2015.gpkg"] = tmp_path / "basins_2015.gpkg"
    file_map["health_2020.gpkg"] = tmp_path / "health_2020.gpkg"
    soils.to_file(file_map["soils_1995.gpkg"], driver="GPKG")
    basins.to_file(file_map["basins_2015.gpkg"], driver="GPKG")
    health.to_file(file_map["health_2020.gpkg"], driver="GPKG")

    def fake_get_data_path(filename: str, repo_id: str = "geolithicamz/geomoz-data") -> str:
        if filename not in file_map:
            raise FileNotFoundError(filename)
        return str(file_map[filename])

    # Patch every reader module via sys.modules (geomoz.<name> is shadowed by the function)
    for mod_name in (
        "geomoz.read",
        "geomoz.read_province",
        "geomoz.read_district",
        "geomoz.read_admin_post",
        "geomoz.read_village",
        "geomoz.read_geology",
        "geomoz.utils.data",
    ):
        monkeypatch.setattr(sys.modules[mod_name], "get_data_path", fake_get_data_path)

    return tmp_path


# ---------------------------------------------------------------------------
# Package surface and __all__ integrity
# ---------------------------------------------------------------------------

def test_package_all_has_no_duplicates():
    assert len(geomoz.__all__) == len(set(geomoz.__all__))
    assert "read" in geomoz.__all__
    assert "list_datasets" in geomoz.__all__
    assert "cite" in geomoz.__all__
    assert "get_provenance" in geomoz.__all__
    assert "get_hierarchy" in geomoz.__all__
    assert geomoz.list_geographies is geomoz.list_available_geographies
    assert geomoz.list_years is geomoz.list_available_years
    assert geomoz.__version__ == "0.2.0"


def test_unified_read_and_catalog(synthetic_data_dir):
    all_ds = geomoz.list_datasets()
    assert len(all_ds) == 11
    assert set(all_ds["domain"]) == {"admin", "geoscience", "environment", "infrastructure"}

    geo_ds = geomoz.list_datasets("geoscience")
    assert set(geo_ds["name"]) == {"geology", "soils", "basins", "rivers"}

    with pytest.raises(ValueError, match="Unknown domain"):
        geomoz.list_datasets("astronomy")

    # Attribute-based province filtering on infrastructure layer
    h_tete = geomoz.read("health", province="Tete")
    assert len(h_tete) == 1
    assert h_tete.iloc[0]["Facility_n"] == "Hospital Provincial de Tete"

    # Spatial clipping by province on geoscience layer without Provincia column
    b_zamb = geomoz.read("basins", province="Zambézia")
    assert len(b_zamb) == 1
    assert b_zamb.iloc[0]["Nome"] == "LICUNGO"

    # Column keyword filter on soils
    s_lept = geomoz.read("soils", CLASS_FAO="Eutric Leptosol")
    assert len(s_lept) == 1
    assert s_lept.iloc[0]["MOSOEQA"] == "Rl"

    # Year & unknown dataset validation
    with pytest.raises(ValueError, match="Unknown dataset"):
        geomoz.read("nonexistent")
    with pytest.raises(ValueError, match="not available"):
        geomoz.read("soils", year=2024)


# ---------------------------------------------------------------------------
# Reader tests (offline)
# ---------------------------------------------------------------------------

def test_read_province_filters_and_validation(synthetic_data_dir):
    all_prov = geomoz.read_province()
    assert len(all_prov) == 3

    # Integer code should zero-pad and match "01"
    tete_int = geomoz.read_province(code_province=1)
    assert len(tete_int) == 1
    assert tete_int.iloc[0]["Provincia"] == "Tete"

    # Case-insensitive name filter
    nampula = geomoz.read_province(name_province="nampula")
    assert len(nampula) == 1
    assert nampula.iloc[0]["CodProv"] == "03"

    # Mutually exclusive parameters
    with pytest.raises(ValueError, match="Cannot specify both"):
        geomoz.read_province(code_province="01", name_province="Tete")

    # Unsupported year raises ValueError
    with pytest.raises(ValueError, match="not available"):
        geomoz.read_province(year=1999)

    # Non-positive simplify_tolerance raises ValueError
    with pytest.raises(ValueError, match="positive"):
        geomoz.read_province(simplify_tolerance=0.0)

    # Valid simplify_tolerance preserves valid geometries
    simplified = geomoz.read_province(simplify_tolerance=0.05)
    assert len(simplified) == 3
    assert simplified.geometry.is_valid.all()


def test_read_district_and_admin_post(synthetic_data_dir):
    dist = geomoz.read_district(name_district="mocuba")
    assert len(dist) == 1
    assert dist.iloc[0]["CodDist"] == "0201"

    post = geomoz.read_admin_post(code_admin_post="010101")
    assert len(post) == 1
    assert post.iloc[0]["Posto"] == "Tete Sede"

    with pytest.raises(ValueError, match="not available"):
        geomoz.read_district(year=2025)

    with pytest.raises(ValueError, match="not available"):
        geomoz.read_admin_post(year=2025)


def test_read_village_normalization_and_filters(synthetic_data_dir):
    villages = geomoz.read_village()
    for col in ("Povoacao", "Posto", "Distrito", "Provincia", "Latitude", "Longitude"):
        assert col in villages.columns

    v_by_code = geomoz.read_village(code_village=201)
    assert len(v_by_code) == 1
    assert v_by_code.iloc[0]["Povoacao"] == "Mocuba Centro"

    v_by_name = geomoz.read_village(name_village="moatize vila")
    assert len(v_by_name) == 1
    assert v_by_name.iloc[0]["Provincia"] == "Tete"

    with pytest.raises(ValueError, match="not available"):
        geomoz.read_village(year=2020)


def test_read_geology_filters_and_validation(synthetic_data_dir):
    geo_all = geomoz.read_geology()
    assert len(geo_all) == 3

    # Integer code zero-padded to 3 digits -> "003"
    geo_code = geomoz.read_geology(code_geology=3)
    assert len(geo_code) == 1
    assert geo_code.iloc[0]["SUITE"] == "Malema"

    geo_suite = geomoz.read_geology(SUITE="malema", TYPE="igneous")
    assert len(geo_suite) == 1
    assert geo_suite.iloc[0]["code2006"] == "003"

    with pytest.raises(ValueError, match="not available"):
        geomoz.read_geology(year=2017)


# ---------------------------------------------------------------------------
# Spatial, UTM cross-zone, and area calculation tests
# ---------------------------------------------------------------------------

def test_utm_zone_detection_and_meridian_split():
    assert _get_utm_zone_for_mozambique(33.0) == "EPSG:32736"
    assert _get_utm_zone_for_mozambique(36.0) == "EPSG:32737"
    assert _get_utm_zone_for_mozambique(39.5) == "EPSG:32737"

    # Cross-meridian polygon: 35°E to 37°E, -17.5°S to -16.0°S
    cross = gpd.GeoDataFrame(
        {"name": ["CrossMeridian"]},
        geometry=[Polygon([(35.0, -17.5), (37.0, -17.5), (37.0, -16.0), (35.0, -16.0)])],
        crs="EPSG:4326",
    )
    info = _check_cross_zone_boundary(cross)
    assert info["crosses_boundary"] is True
    assert info["secondary_zone"] is not None

    west, east = _split_by_utm_meridian(cross)
    assert west.total_bounds[2] == pytest.approx(36.0)
    assert east.total_bounds[0] == pytest.approx(36.0)

    proj = _ensure_projected_crs(cross)
    assert proj.crs.is_projected


def test_calculate_area_geodesic_and_split_utm_agree():
    # Polygon crossing 36°E meridian in central Mozambique (~35,400 km²)
    cross = gpd.GeoDataFrame(
        {"name": ["ZambeziaBox"]},
        geometry=[Polygon([(35.0, -17.5), (37.0, -17.5), (37.0, -16.0), (35.0, -16.0)])],
        crs="EPSG:4326",
    )

    res_geo = calculate_area(cross, unit="km2", method="geodesic")
    res_utm = calculate_area(cross, unit="km2", method="utm")
    res_m2 = calculate_area(cross, unit="m2", method="geodesic")

    # Original CRS preserved
    assert res_geo.crs.to_epsg() == 4326
    assert res_utm.crs.to_epsg() == 4326

    # m2 and km2 consistency
    assert res_m2["area_m2"].iloc[0] == pytest.approx(
        res_geo["area_km2"].iloc[0] * 1_000_000.0, rel=1e-9
    )

    # Geodesic and meridian-split UTM must agree within 0.25%
    area_geo = res_geo["area_km2"].iloc[0]
    area_utm = res_utm["area_km2"].iloc[0]
    assert 34_000 < area_geo < 37_000
    assert abs(area_geo - area_utm) / area_geo < 0.0025


def test_calculate_area_edge_cases():
    empty = gpd.GeoDataFrame({"a": []}, geometry=[], crs="EPSG:4326")
    out = calculate_area(empty)
    assert "area_km2" in out.columns
    assert len(out) == 0

    with pytest.raises(ValueError, match="unit"):
        calculate_area(empty, unit="ha")

    with pytest.raises(ValueError, match="method"):
        calculate_area(empty, method="planar")

    with pytest.raises(TypeError, match="GeoDataFrame"):
        calculate_area({"not": "a gdf"})


def test_spatial_links_preserve_geometry(synthetic_data_dir):
    # Attribute joins must preserve active geometry (no geometry_x/geometry_y bug)
    dp = link_district_province(name_province="Tete", how="inner", spatial=False)
    assert isinstance(dp, gpd.GeoDataFrame)
    assert "geometry" in dp.columns
    assert "geometry_x" not in dp.columns
    assert len(dp) == 1

    ap = link_admin_post_district(name_district="Mocuba", how="inner", spatial=False)
    assert isinstance(ap, gpd.GeoDataFrame)
    assert "geometry" in ap.columns
    assert len(ap) == 1

    vd = link_village_district(name_district="Cidade de Nampula", how="inner", spatial=False)
    assert isinstance(vd, gpd.GeoDataFrame)
    assert "geometry" in vd.columns
    assert len(vd) == 1


def test_geology_spatial_clips_and_hierarchy(synthetic_data_dir):
    geo_tete = geology_by_province(name_province="Tete")
    assert len(geo_tete) == 1
    assert geo_tete.iloc[0]["SUITE"] == "Tete"

    geo_dist = geology_by_district(name_district="Mocuba")
    assert len(geo_dist) == 1

    geo_post = geology_by_admin_post(name_admin_post="Nampula Sede")
    assert len(geo_post) == 1

    custom_area = gpd.GeoDataFrame(
        {"site": ["AreaA"]},
        geometry=[Polygon([(32.5, -15.9), (33.1, -15.9), (33.1, -15.5), (32.5, -15.5)])],
        crs="EPSG:4326",
    )
    geo_custom = geology_by_area(custom_area)
    assert len(geo_custom) == 1

    # Hierarchical data (both attribute and spatial modes, including villages)
    hier_attr = get_hierarchical_data(
        name_province="Zambézia", include_villages=True, spatial=False
    )
    assert len(hier_attr["province"]) == 1
    assert len(hier_attr["districts"]) == 1
    assert len(hier_attr["admin_posts"]) == 1
    assert len(hier_attr["villages"]) == 1

    hier_spatial = get_hierarchical_data(
        name_province="Tete", include_villages=True, spatial=True
    )
    assert len(hier_spatial["districts"]) == 1
    assert len(hier_spatial["admin_posts"]) == 1
    assert len(hier_spatial["villages"]) == 1


# ---------------------------------------------------------------------------
# Provenance and citation utilities
# ---------------------------------------------------------------------------

def test_provenance_and_citations():
    prov = get_provenance()
    assert len(prov) == 11
    geo_row = prov[prov["name"] == "geology"].iloc[0]
    assert geo_row["source_url"] == "https://mis.mireme.gov.mz/"
    assert "MIREME" in geo_row["source"]

    soils_row = prov[prov["name"] == "soils"].iloc[0]
    assert soils_row["source_url"] == "https://dataportal.co.mz/dataset/116"

    apa_geo = cite("geology", fmt="apa")
    assert "https://mis.mireme.gov.mz/" in apa_geo
    assert "2006" in apa_geo

    bib_soils = cite("soils", fmt="bibtex")
    assert "@misc{inia_mozambique_soils_1995" in bib_soils

    bib_all = cite("all", fmt="bibtex")
    assert "@misc{ine_mozambique_province_2017" in bib_all
    assert "@misc{mireme_dngm_geology_2006" in bib_all
    assert "@misc{dngrh_mozambique_basins_2015" in bib_all
    assert "@misc{misau_mozambique_health_2020" in bib_all
    assert "@misc{mec_mozambique_schools_2022" in bib_all

    assert "Traquinho" in cite()
    assert "@software{traquinho_geomoz_2026" in cite("geomoz", "bibtex")

    with pytest.raises(ValueError, match="Unknown dataset"):
        cite("nonexistent")

    with pytest.raises(ValueError, match="fmt must be"):
        cite("geology", fmt="ris")


# ---------------------------------------------------------------------------
# Unified GeoPackage cache tests (offline, isolated via GEOMOZ_CACHE_DIR)
# ---------------------------------------------------------------------------

def test_geopackage_cache_hit_and_clear(tmp_path, monkeypatch):
    monkeypatch.setenv("GEOMOZ_CACHE_DIR", str(tmp_path))
    assert get_cache_dir() == tmp_path

    calls = {"count": 0}

    @cache_mod.cached(max_age_hours=1)
    def load_sample(tag: str) -> gpd.GeoDataFrame:
        calls["count"] += 1
        return gpd.GeoDataFrame(
            {"tag": [tag]},
            geometry=[Polygon([(32.0, -16.0), (33.0, -16.0), (33.0, -15.0), (32.0, -15.0)])],
            crs="EPSG:4326",
        )

    first = load_sample("tete")
    second = load_sample("tete")

    assert calls["count"] == 1
    assert len(first) == 1
    assert len(second) == 1
    assert second.crs.to_epsg() == 4326

    info = cache_mod.get_cache_info()
    assert info["total_files"] == 1
    assert info["recent_files"][0].endswith(".gpkg")

    removed = cache_mod.clear_cache()
    assert removed == 1
    assert cache_mod.get_cache_info()["total_files"] == 0


# ---------------------------------------------------------------------------
# Offline plotting tests (Agg backend) — all 7 plot helpers
# ---------------------------------------------------------------------------

def test_plot_helpers_offline(synthetic_data_dir, tmp_path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    provs = geomoz.read_province()

    # 1. quick_map
    out_png = tmp_path / "quick.png"
    ax = geomoz.quick_map(provs, column="Provincia", save_path=str(out_png), show=False)
    assert ax is not None
    assert out_png.exists()

    # 2. plot_provinces
    ax_p = geomoz.plot_provinces(show_names=True, show=False)
    assert ax_p is not None

    # 3. plot_districts (short alias for plot_districts_by_province)
    ax_d = geomoz.plot_districts("Tete", show_names=True)
    assert ax_d is not None

    # 4. plot_hierarchy (short alias for plot_administrative_hierarchy)
    axes_h = geomoz.plot_hierarchy("Tete")
    assert axes_h is not None

    # 5. plot_villages (short alias for plot_villages_with_names)
    ax_v = geomoz.plot_villages("Tete Sede")
    assert ax_v is not None

    # 6. plot_geology (short alias for plot_geology_by_area)
    ax_g = geomoz.plot_geology(provs.iloc[[0]], column="SUITE")
    assert ax_g is not None

    # 7. compare_maps (short alias for create_comparison_plot)
    axes_c = geomoz.compare_maps(
        [provs.iloc[[0]], provs.iloc[[1]]], ["Tete", "Zambézia"]
    )
    assert axes_c is not None

    # Invalid lazy attribute raises AttributeError
    with pytest.raises(AttributeError):
        _ = geomoz.nonexistent_plot_helper

    plt.close("all")


# ---------------------------------------------------------------------------
# License-compliant local WDPA loader tests (offline)
# ---------------------------------------------------------------------------

def test_load_wdpa_offline_and_citation(synthetic_data_dir, tmp_path):
    wdpa_gdf = gpd.GeoDataFrame(
        {
            "SITE_ID": [1001, 1002],
            "NAME": ["Gorongosa", "Gilé"],
            "DESIG_ENG": ["National Park", "National Reserve"],
            "IUCN_CAT": ["II", "IV"],
            "STATUS_YR": [1960, 1932],
            "geometry": [
                Polygon([(32.5, -16.1), (33.4, -16.1), (33.4, -15.4), (32.5, -15.4)]),
                Polygon([(35.5, -17.1), (36.5, -17.1), (36.5, -16.2), (35.5, -16.2)]),
            ],
        },
        crs="EPSG:4326",
    )
    wdpa_path = tmp_path / "wdpa_moz.gpkg"
    wdpa_gdf.to_file(wdpa_path, driver="GPKG")

    all_pa = geomoz.load_wdpa(wdpa_path)
    assert len(all_pa) == 2
    assert all_pa.crs.to_epsg() == 4326

    cat_ii = geomoz.load_wdpa(wdpa_path, iucn_cat="ii")
    assert len(cat_ii) == 1
    assert cat_ii.iloc[0]["NAME"] == "Gorongosa"

    parks = geomoz.load_wdpa(wdpa_path, desig_eng="national reserve")
    assert len(parks) == 1
    assert parks.iloc[0]["NAME"] == "Gilé"

    zamb_pa = geomoz.load_wdpa(wdpa_path, province="Zambézia", simplify_tolerance=0.01)
    assert len(zamb_pa) == 1
    assert zamb_pa.iloc[0]["NAME"] == "Gilé"

    with pytest.raises(FileNotFoundError):
        geomoz.load_wdpa(tmp_path / "does_not_exist.gdb")

    with pytest.raises(ValueError, match="positive"):
        geomoz.load_wdpa(wdpa_path, simplify_tolerance=-1.0)

    # WDPA provenance and citation
    wdpa_prov = geomoz.get_provenance("wdpa")
    assert len(wdpa_prov) == 1
    assert "protectedplanet.net" in wdpa_prov.iloc[0]["source_url"]
    assert "UNEP-WCMC" in geomoz.cite("wdpa", "apa")
    assert "@misc{unep_wcmc_wdpa_moz_2026" in geomoz.cite("wdpa", "bibtex")


# ---------------------------------------------------------------------------
# Full coverage: CachedGeoMoz, legacy utils, and all geomoz.read() branches
# ---------------------------------------------------------------------------

def test_read_all_delegation_branches(synthetic_data_dir):
    assert len(geomoz.read("province", province="Tete")) == 1
    assert len(geomoz.read("district", province="Zambézia")) == 1
    assert len(geomoz.read("admin_post", province="Nampula")) == 1
    assert len(geomoz.read("village", province="Tete")) == 1
    assert len(geomoz.read("geology", SUITE="Malema")) == 1

    with pytest.raises(ValueError, match="not found"):
        geomoz.read("soils", INVALID_COLUMN="foo")


def test_cached_geomoz_and_utils(synthetic_data_dir, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("GEOMOZ_CACHE_DIR", str(tmp_path))

    assert len(cache_mod.CachedGeoMoz.read_province(name_province="Tete")) == 1
    assert len(cache_mod.CachedGeoMoz.read_district(name_district="Mocuba")) == 1
    assert len(cache_mod.CachedGeoMoz.read_admin_post(name_admin_post="Tete Sede")) == 1
    assert len(cache_mod.CachedGeoMoz.read_village(name_village="Moatize Vila")) == 1
    assert len(cache_mod.CachedGeoMoz.read_geology(code_geology=1)) == 1

    cache_mod.print_cache_info()
    out = capsys.readouterr().out
    assert "GeoMoz Query Cache Information" in out

    # Legacy metadata utilities
    from geomoz.utils import (
        advanced_download_gpkg,
        download_gpkg,
        select_metadata,
        validate_code,
        validate_name,
    )

    meta = select_metadata("province", year=2017)
    assert validate_code("1", meta) == "01"
    assert validate_name("  Tete  ", meta) == "Tete"
    assert len(download_gpkg(meta, code="01")) == 1
    assert len(advanced_download_gpkg(meta, Provincia="Tete")) == 1

    with pytest.raises(ValueError):
        select_metadata("province", year=1900)


def test_every_public_export_is_callable_and_importable():
    for name in geomoz.__all__:
        obj = getattr(geomoz, name)
        assert callable(obj), f"Export '{name}' is not callable"


def test_pinned_revision_and_sha256_verification(tmp_path):
    from geomoz.catalog import DEFAULT_DATA_REVISION, get_catalog
    from geomoz.utils.data import compute_sha256, verify_checksum

    assert len(DEFAULT_DATA_REVISION) == 40
    cat = get_catalog()
    assert cat["sha256"].notna().all()
    assert cat.loc[cat["name"] == "geology", "source_crs"].iloc[0] == "EPSG:4130"

    # Tampered file must fail registered SHA-256 verification
    fake_file = tmp_path / "province_2017.gpkg"
    fake_file.write_bytes(b"corrupted-geopackage-bytes")
    assert len(compute_sha256(fake_file)) == 64

    with pytest.raises(RuntimeError, match="SHA-256 checksum mismatch"):
        verify_checksum(fake_file, "province_2017.gpkg")

    # Unregistered filenames pass without raising
    assert verify_checksum(fake_file, "custom_unregistered.gpkg") is True
