"""
Spatial relationships, UTM cross-zone handling, and area calculations for GeoMoz.
"""

from typing import Dict, Optional, Tuple, Union
import warnings

import geopandas as gpd
import pandas as pd
from pyproj import Geod
from shapely.geometry import box

from .read_admin_post import read_admin_post
from .read_district import read_district
from .read_geology import read_geology
from .read_province import read_province
from .read_village import read_village

_WGS84_GEOD = Geod(ellps="WGS84")
_UTM_MERIDIAN = 36.0
_WEST_HALF_PLANE = box(-180.0, -90.0, _UTM_MERIDIAN, 90.0)
_EAST_HALF_PLANE = box(_UTM_MERIDIAN, -90.0, 180.0, 90.0)


def _get_utm_zone_for_mozambique(longitude: float) -> str:
    """Determine the appropriate southern UTM EPSG code for Mozambique.

    Mozambique spans two UTM zones separated by the 36°E meridian:
    - UTM Zone 36S (``EPSG:32736``): 30°E to 36°E
    - UTM Zone 37S (``EPSG:32737``): 36°E to 42°E

    Parameters
    ----------
    longitude : float
        Longitude in decimal degrees (WGS84).

    Returns
    -------
    str
        EPSG code string (``'EPSG:32736'`` or ``'EPSG:32737'``).
    """
    if 30.0 <= longitude < _UTM_MERIDIAN:
        return "EPSG:32736"
    if _UTM_MERIDIAN <= longitude <= 42.0:
        return "EPSG:32737"
    return "EPSG:32736"


def _check_cross_zone_boundary(gdf: gpd.GeoDataFrame) -> dict:
    """Check whether a GeoDataFrame crosses the 36°E UTM zone boundary.

    Parameters
    ----------
    gdf : geopandas.GeoDataFrame
        Input GeoDataFrame (converted internally to EPSG:4326 if projected).

    Returns
    -------
    dict
        Dictionary with keys ``crosses_boundary``, ``min_longitude``,
        ``max_longitude``, ``longitude_span``, ``primary_zone``,
        ``secondary_zone``, and ``recommendation``.
    """
    if len(gdf) == 0:
        return {
            "crosses_boundary": False,
            "min_longitude": None,
            "max_longitude": None,
            "longitude_span": 0.0,
            "primary_zone": "EPSG:32736",
            "secondary_zone": None,
            "recommendation": "primary",
        }

    gdf_geo = gdf
    if gdf.crs is not None and not gdf.crs.is_geographic:
        gdf_geo = gdf.to_crs("EPSG:4326")

    bounds = gdf_geo.total_bounds
    min_lon = float(bounds[0])
    max_lon = float(bounds[2])
    crosses_boundary = min_lon < _UTM_MERIDIAN < max_lon

    mid_lon = (min_lon + max_lon) / 2.0
    primary_zone = _get_utm_zone_for_mozambique(mid_lon)

    if crosses_boundary:
        secondary_zone = (
            "EPSG:32736" if primary_zone == "EPSG:32737" else "EPSG:32737"
        )
        recommendation = "split" if (max_lon - min_lon) > 2.0 else "primary"
    else:
        secondary_zone = None
        recommendation = "primary"

    return {
        "crosses_boundary": crosses_boundary,
        "min_longitude": min_lon,
        "max_longitude": max_lon,
        "longitude_span": max_lon - min_lon,
        "primary_zone": primary_zone,
        "secondary_zone": secondary_zone,
        "recommendation": recommendation,
    }


def _split_by_utm_meridian(
    gdf: gpd.GeoDataFrame,
) -> Tuple[gpd.GeoDataFrame, gpd.GeoDataFrame]:
    """Split geographic geometries along the 36°E UTM meridian.

    Returns two GeoDataFrames (in ``EPSG:4326``) corresponding to the western
    part (UTM 36S, ``< 36°E``) and eastern part (UTM 37S, ``>= 36°E``),
    preserving original index alignment so per-feature metrics can be
    recombined accurately.
    """
    gdf_geo = gdf if (gdf.crs is None or gdf.crs.is_geographic) else gdf.to_crs("EPSG:4326")
    if gdf_geo.crs is None:
        gdf_geo = gdf_geo.set_crs("EPSG:4326")

    west_geoms = gdf_geo.geometry.intersection(_WEST_HALF_PLANE)
    east_geoms = gdf_geo.geometry.intersection(_EAST_HALF_PLANE)

    west_gdf = gdf_geo.copy()
    west_gdf["geometry"] = west_geoms

    east_gdf = gdf_geo.copy()
    east_gdf["geometry"] = east_geoms

    return west_gdf, east_gdf


def _handle_cross_zone_area(
    gdf: gpd.GeoDataFrame, zone_info: dict
) -> gpd.GeoDataFrame:
    """Project a GeoDataFrame that crosses the 36°E UTM zone boundary.

    Because a single GeoDataFrame can hold only one active CRS, this helper
    selects the zone covering the larger share of the dataset's total area
    (computed via exact meridian splitting) and projects the GeoDataFrame to
    that dominant zone. For distortion-free area calculations across 36°E,
    use :func:`calculate_area`.
    """
    if len(gdf) == 0:
        return gdf.to_crs(zone_info["primary_zone"])

    west_gdf, east_gdf = _split_by_utm_meridian(gdf)
    west_area = float(west_gdf.to_crs("EPSG:32736").geometry.area.sum())
    east_area = float(east_gdf.to_crs("EPSG:32737").geometry.area.sum())
    dominant_zone = "EPSG:32736" if west_area >= east_area else "EPSG:32737"
    return gdf.to_crs(dominant_zone)


def _ensure_projected_crs(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Ensure a GeoDataFrame is in a projected CRS appropriate for Mozambique.

    Converts geographic CRS inputs (e.g., ``EPSG:4326``) to either UTM Zone 36S
    (``EPSG:32736``) or UTM Zone 37S (``EPSG:32737``). Inputs already in a
    projected CRS are returned unchanged.
    """
    if gdf.crs and gdf.crs.is_projected:
        return gdf

    if not gdf.crs:
        gdf = gdf.set_crs("EPSG:4326")

    if gdf.crs.is_geographic:
        zone_info = _check_cross_zone_boundary(gdf)
        if zone_info["crosses_boundary"]:
            return _handle_cross_zone_area(gdf, zone_info)
        return gdf.to_crs(zone_info["primary_zone"])

    return gdf


def _calculate_geodesic_area_m2(gdf: gpd.GeoDataFrame) -> pd.Series:
    """Compute exact WGS84 ellipsoidal geodesic area (m²) for every geometry."""
    if len(gdf) == 0:
        return pd.Series(dtype=float, index=gdf.index)

    gdf_geo = gdf
    if gdf.crs is None:
        gdf_geo = gdf.set_crs("EPSG:4326")
    elif not gdf.crs.is_geographic:
        gdf_geo = gdf.to_crs("EPSG:4326")

    areas = []
    for geom in gdf_geo.geometry:
        if geom is None or geom.is_empty:
            areas.append(0.0)
        else:
            area_m2, _ = _WGS84_GEOD.geometry_area_perimeter(geom)
            areas.append(abs(float(area_m2)))

    return pd.Series(areas, index=gdf.index, dtype=float)


def _calculate_utm_area_m2(gdf: gpd.GeoDataFrame) -> pd.Series:
    """Compute projected UTM area (m²), splitting polygons along 36°E when needed."""
    if len(gdf) == 0:
        return pd.Series(dtype=float, index=gdf.index)

    if gdf.crs is not None and gdf.crs.is_projected:
        return gdf.geometry.area.astype(float)

    gdf_geo = gdf if gdf.crs is not None else gdf.set_crs("EPSG:4326")
    zone_info = _check_cross_zone_boundary(gdf_geo)

    if zone_info["crosses_boundary"]:
        west_gdf, east_gdf = _split_by_utm_meridian(gdf_geo)
        west_areas = west_gdf.to_crs("EPSG:32736").geometry.area.fillna(0.0)
        east_areas = east_gdf.to_crs("EPSG:32737").geometry.area.fillna(0.0)
        return (west_areas + east_areas).astype(float)

    return gdf_geo.to_crs(zone_info["primary_zone"]).geometry.area.astype(float)


def _clean_right_attributes(
    left: gpd.GeoDataFrame,
    right: gpd.GeoDataFrame,
    columns: list,
    join_keys: list,
) -> pd.DataFrame:
    """Select non-geometry columns from ``right`` without colliding with ``left``."""
    selected = []
    for col in columns:
        if col == "geometry" or col not in right.columns:
            continue
        if col in join_keys or col not in left.columns:
            selected.append(col)
    return pd.DataFrame(right[selected])


def link_district_province(
    code_province: Union[str, int] = "all",
    name_province: Optional[str] = None,
    how: str = "left",
    spatial: bool = False,
) -> gpd.GeoDataFrame:
    """Link districts with provinces using an attribute or spatial join.

    Parameters
    ----------
    code_province : str or int, optional
        Province code to filter provinces. Default ``"all"``.
    name_province : str, optional
        Province name to filter provinces.
    how : str, optional
        Join type (``"left"``, ``"right"``, ``"inner"``, ``"outer"``). Default ``"left"``.
    spatial : bool, optional
        Use spatial join (``within``) instead of attribute join. Default ``False``.

    Returns
    -------
    geopandas.GeoDataFrame
        Districts linked with province attributes while preserving district geometries.
    """
    districts = read_district(code_district="all")
    if code_province != "all":
        provinces = read_province(code_province=code_province)
    elif name_province is not None:
        provinces = read_province(name_province=name_province)
    else:
        provinces = read_province(code_province="all")

    if spatial:
        if districts.crs != provinces.crs:
            provinces = provinces.to_crs(districts.crs)
        result = gpd.sjoin(districts, provinces, predicate="within", how=how)
    else:
        right_df = _clean_right_attributes(
            districts, provinces, ["CodProv", "Provincia"], ["CodProv"]
        )
        merged = districts.merge(right_df, on="CodProv", how=how)
        result = gpd.GeoDataFrame(merged, geometry=districts.geometry.name, crs=districts.crs)

    return result.reset_index(drop=True)


def link_village_district(
    code_district: Union[str, int] = "all",
    name_district: Optional[str] = None,
    how: str = "left",
    spatial: bool = False,
) -> gpd.GeoDataFrame:
    """Link villages with districts using an attribute or spatial join.

    Parameters
    ----------
    code_district : str or int, optional
        District code to filter districts. Default ``"all"``.
    name_district : str, optional
        District name to filter districts.
    how : str, optional
        Join type. Default ``"left"``.
    spatial : bool, optional
        Use spatial join instead of attribute join. Default ``False``.

    Returns
    -------
    geopandas.GeoDataFrame
        Villages linked with district attributes while preserving village geometries.
    """
    villages = read_village(code_village="all")
    if code_district != "all":
        districts = read_district(code_district=code_district)
    elif name_district is not None:
        districts = read_district(name_district=name_district)
    else:
        districts = read_district(code_district="all")

    if spatial:
        if villages.crs != districts.crs:
            districts = districts.to_crs(villages.crs)
        result = gpd.sjoin(villages, districts, predicate="within", how=how)
    else:
        left_key = (
            "Distrito"
            if "Distrito" in villages.columns
            else ("DISTRITO" if "DISTRITO" in villages.columns else None)
        )
        if left_key is not None and "Distrito" in districts.columns:
            right_cols = ["CodDist", "Distrito", "CodProv", "Provincia"]
            right_df = _clean_right_attributes(
                villages, districts, right_cols, ["Distrito"]
            )
            merged = villages.merge(
                right_df, left_on=left_key, right_on="Distrito", how=how
            )
            result = gpd.GeoDataFrame(
                merged, geometry=villages.geometry.name, crs=villages.crs
            )
        else:
            warnings.warn(
                "Attribute join columns not found, falling back to spatial join",
                UserWarning,
            )
            if villages.crs != districts.crs:
                districts = districts.to_crs(villages.crs)
            result = gpd.sjoin(villages, districts, predicate="within", how=how)

    return result.reset_index(drop=True)


def link_admin_post_district(
    code_district: Union[str, int] = "all",
    name_district: Optional[str] = None,
    how: str = "left",
    spatial: bool = False,
) -> gpd.GeoDataFrame:
    """Link administrative posts with districts using an attribute or spatial join.

    Parameters
    ----------
    code_district : str or int, optional
        District code to filter districts. Default ``"all"``.
    name_district : str, optional
        District name to filter districts.
    how : str, optional
        Join type. Default ``"left"``.
    spatial : bool, optional
        Use spatial join instead of attribute join. Default ``False``.

    Returns
    -------
    geopandas.GeoDataFrame
        Administrative posts linked with district attributes.
    """
    admin_posts = read_admin_post(code_admin_post="all")
    if code_district != "all":
        districts = read_district(code_district=code_district)
    elif name_district is not None:
        districts = read_district(name_district=name_district)
    else:
        districts = read_district(code_district="all")

    if spatial:
        if admin_posts.crs != districts.crs:
            districts = districts.to_crs(admin_posts.crs)
        result = gpd.sjoin(admin_posts, districts, predicate="within", how=how)
    else:
        right_df = _clean_right_attributes(
            admin_posts,
            districts,
            ["CodDist", "Distrito", "CodProv", "Provincia"],
            ["CodDist"],
        )
        merged = admin_posts.merge(right_df, on="CodDist", how=how)
        result = gpd.GeoDataFrame(
            merged, geometry=admin_posts.geometry.name, crs=admin_posts.crs
        )

    return result.reset_index(drop=True)


def geology_by_province(
    code_province: Optional[Union[str, int]] = None,
    name_province: Optional[str] = None,
    how: str = "intersection",
    **geology_filters,
) -> gpd.GeoDataFrame:
    """Clip geological units to the boundaries of a Mozambican province.

    Parameters
    ----------
    code_province : str or int, optional
        Province code. Either this or ``name_province`` must be provided.
    name_province : str, optional
        Province name. Either this or ``code_province`` must be provided.
    how : str, optional
        Spatial overlay mode (default ``"intersection"``).
    **geology_filters : optional
        Additional keyword filters forwarded to :func:`read_geology`.

    Returns
    -------
    geopandas.GeoDataFrame
        Geological units clipped to the specified province.
    """
    if code_province is None and name_province is None:
        raise ValueError("Either 'code_province' or 'name_province' must be provided")

    if code_province is not None:
        province = read_province(code_province=code_province)
    else:
        province = read_province(name_province=name_province)

    geology = (
        read_geology(**geology_filters)
        if geology_filters
        else read_geology(code_geology="all")
    )

    if province.crs != geology.crs:
        geology = geology.to_crs(province.crs)

    result = gpd.overlay(geology, province, how=how)
    return result.reset_index(drop=True)


def geology_by_district(
    code_district: Optional[Union[str, int]] = None,
    name_district: Optional[str] = None,
    how: str = "intersection",
    **geology_filters,
) -> gpd.GeoDataFrame:
    """Clip geological units to the boundaries of a Mozambican district."""
    if code_district is None and name_district is None:
        raise ValueError("Either 'code_district' or 'name_district' must be provided")

    if code_district is not None:
        district = read_district(code_district=code_district)
    else:
        district = read_district(name_district=name_district)

    geology = (
        read_geology(**geology_filters)
        if geology_filters
        else read_geology(code_geology="all")
    )

    if district.crs != geology.crs:
        geology = geology.to_crs(district.crs)

    result = gpd.overlay(geology, district, how=how)
    return result.reset_index(drop=True)


def geology_by_admin_post(
    code_admin_post: Optional[Union[str, int]] = None,
    name_admin_post: Optional[str] = None,
    how: str = "intersection",
    **geology_filters,
) -> gpd.GeoDataFrame:
    """Clip geological units to the boundaries of an administrative post."""
    if code_admin_post is None and name_admin_post is None:
        raise ValueError(
            "Either 'code_admin_post' or 'name_admin_post' must be provided"
        )

    if code_admin_post is not None:
        admin_post = read_admin_post(code_admin_post=code_admin_post)
    else:
        admin_post = read_admin_post(name_admin_post=name_admin_post)

    geology = (
        read_geology(**geology_filters)
        if geology_filters
        else read_geology(code_geology="all")
    )

    if admin_post.crs != geology.crs:
        geology = geology.to_crs(admin_post.crs)

    result = gpd.overlay(geology, admin_post, how=how)
    return result.reset_index(drop=True)


def geology_by_area(
    area: gpd.GeoDataFrame,
    how: str = "intersection",
    **geology_filters,
) -> gpd.GeoDataFrame:
    """Clip geological units to a user-supplied study area GeoDataFrame."""
    if not isinstance(area, gpd.GeoDataFrame):
        raise TypeError("area must be a GeoDataFrame")

    geology = (
        read_geology(**geology_filters)
        if geology_filters
        else read_geology(code_geology="all")
    )

    if area.crs != geology.crs:
        geology = geology.to_crs(area.crs)

    result = gpd.overlay(geology, area, how=how)
    return result.reset_index(drop=True)


def calculate_area(
    gdf: gpd.GeoDataFrame,
    unit: str = "km2",
    method: str = "geodesic",
) -> gpd.GeoDataFrame:
    """Compute accurate geometry areas for Mozambique datasets.

    Mozambique spans two UTM zones (36S and 37S, separated by 36°E). Two
    scientifically rigorous area computation methods are provided:

    * ``"geodesic"`` (default): Computes exact ellipsoidal area on the WGS84
      ellipsoid via ``pyproj.Geod``, avoiding projection distortion entirely
      even for national-scale or cross-meridian polygons.
    * ``"utm"``: Computes planar UTM area; polygons crossing the 36°E meridian
      are split along 36°E so western parts are projected to ``EPSG:32736``
      and eastern parts to ``EPSG:32737`` before summing.

    Parameters
    ----------
    gdf : geopandas.GeoDataFrame
        Input GeoDataFrame (returned in its original CRS).
    unit : {"km2", "m2"}, optional
        Output area unit. Adds column ``"area_km2"`` or ``"area_m2"``.
        Default ``"km2"``.
    method : {"geodesic", "utm"}, optional
        Area calculation method. Default ``"geodesic"``.

    Returns
    -------
    geopandas.GeoDataFrame
        Copy of ``gdf`` in its original CRS with the ``area_km2`` or
        ``area_m2`` column appended.
    """
    if not isinstance(gdf, gpd.GeoDataFrame):
        raise TypeError("gdf must be a GeoDataFrame")

    if unit not in ("km2", "m2"):
        raise ValueError("unit must be 'km2' or 'm2'")

    if method not in ("geodesic", "utm"):
        raise ValueError("method must be 'geodesic' or 'utm'")

    gdf_copy = gdf.copy()

    if method == "geodesic":
        areas_m2 = _calculate_geodesic_area_m2(gdf_copy)
    else:
        areas_m2 = _calculate_utm_area_m2(gdf_copy)

    if unit == "km2":
        gdf_copy["area_km2"] = areas_m2 / 1_000_000.0
    else:
        gdf_copy["area_m2"] = areas_m2

    return gdf_copy


def _filter_by_province_columns(
    gdf: gpd.GeoDataFrame,
    code_province: Optional[Union[str, int]],
    name_province: Optional[str],
) -> gpd.GeoDataFrame:
    """Filter a spatially joined GeoDataFrame safely despite suffixed columns."""
    if name_province is not None:
        for col in ("Provincia", "Provincia_right", "Provincia_left"):
            if col in gdf.columns:
                return gdf[gdf[col].astype(str).str.lower() == name_province.lower()]
    if code_province is not None:
        code_str = str(code_province).strip()
        padded = code_str.zfill(2) if code_str.isdigit() else code_str
        for col in ("CodProv", "CodProv_right", "CodProv_left"):
            if col in gdf.columns:
                col_vals = gdf[col].astype(str).str.strip()
                return gdf[(col_vals == code_str) | (col_vals.str.zfill(2) == padded)]
    return gdf


def get_hierarchical_data(
    code_province: Optional[Union[str, int]] = None,
    name_province: Optional[str] = None,
    include_villages: bool = False,
    spatial: bool = False,
) -> Dict[str, gpd.GeoDataFrame]:
    """Retrieve complete hierarchical administrative layers for a province.

    Parameters
    ----------
    code_province : str or int, optional
        Province code. Either this or ``name_province`` must be provided.
    name_province : str, optional
        Province name. Either this or ``code_province`` must be provided.
    include_villages : bool, optional
        Whether to include the village layer. Default ``False``.
    spatial : bool, optional
        Use spatial joins instead of attribute joins. Default ``False``.

    Returns
    -------
    dict
        Mapping with keys ``'province'``, ``'districts'``, ``'admin_posts'``,
        and optionally ``'villages'``.
    """
    if code_province is None and name_province is None:
        raise ValueError("Either 'code_province' or 'name_province' must be provided")

    if code_province is not None:
        province = read_province(code_province=code_province)
    else:
        province = read_province(name_province=name_province)

    districts = link_district_province(
        code_province=code_province if code_province is not None else "all",
        name_province=name_province,
        how="inner",
        spatial=spatial,
    )

    admin_posts = link_admin_post_district(spatial=spatial)
    if spatial:
        admin_posts = _filter_by_province_columns(
            admin_posts, code_province, name_province
        ).reset_index(drop=True)
    else:
        province_districts = districts["CodDist"].unique()
        admin_posts = admin_posts[
            admin_posts["CodDist"].isin(province_districts)
        ].reset_index(drop=True)

    result = {
        "province": province,
        "districts": districts,
        "admin_posts": admin_posts,
    }

    if include_villages:
        villages = link_village_district(spatial=spatial)
        if spatial:
            villages = _filter_by_province_columns(
                villages, code_province, name_province
            ).reset_index(drop=True)
        else:
            province_districts = districts["CodDist"].unique()
            villages = villages[
                villages["CodDist"].isin(province_districts)
            ].reset_index(drop=True)
        result["villages"] = villages

    return result
