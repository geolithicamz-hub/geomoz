"""
Unified, safe GeoPackage query cache for GeoMoz.

Caches ``GeoDataFrame`` query results as GeoPackage (``.gpkg``) files inside
``<GEOMOZ_CACHE_DIR>/query_cache`` (defaulting to
``~/.cache/geomoz/query_cache``), avoiding unsafe ``pickle`` serialization
and keeping all GeoMoz cache files under a single directory.
"""

import hashlib
import time
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Optional

import geopandas as gpd

from .data import get_cache_dir


def _query_cache_dir() -> Path:
    """Return (and ensure creation of) the query cache subdirectory."""
    cache_dir = get_cache_dir() / "query_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


# Kept for backward compatibility; prefer _query_cache_dir() at runtime.
CACHE_DIR = get_cache_dir() / "query_cache"

# Default cache expiration time in hours
DEFAULT_CACHE_HOURS = 24


def get_cache_path(cache_key: str) -> Path:
    """Return the GeoPackage cache file path for a given cache key."""
    return _query_cache_dir() / f"{cache_key}.gpkg"


def generate_cache_key(function_name: str, *args, **kwargs) -> str:
    """Generate a deterministic cache key from function name and arguments."""
    sorted_kwargs = sorted(kwargs.items())
    key_string = f"{function_name}_{repr(args)}_{repr(sorted_kwargs)}"
    return hashlib.sha256(key_string.encode("utf-8")).hexdigest()[:32]


def is_cache_valid(
    cache_path: Path, max_age_hours: float = DEFAULT_CACHE_HOURS
) -> bool:
    """Return True if ``cache_path`` exists and is newer than ``max_age_hours``."""
    if not cache_path.exists():
        return False

    file_age = time.time() - cache_path.stat().st_mtime
    return file_age < (max_age_hours * 3600)


def save_to_cache(data: gpd.GeoDataFrame, cache_path: Path) -> None:
    """Persist a GeoDataFrame safely to disk as a GeoPackage file."""
    if not isinstance(data, gpd.GeoDataFrame):
        raise TypeError("Only GeoDataFrame objects can be saved to the GeoMoz cache.")
    try:
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        data.to_file(cache_path, driver="GPKG")
    except Exception as exc:
        print(f"Error saving cache to {cache_path}: {exc}")


def load_from_cache(cache_path: Path) -> Optional[gpd.GeoDataFrame]:
    """Load a cached GeoDataFrame from a GeoPackage file."""
    try:
        return gpd.read_file(cache_path)
    except Exception as exc:
        print(f"Error loading cache from {cache_path}: {exc}")
        return None


def cached(
    max_age_hours: float = DEFAULT_CACHE_HOURS, verbose: bool = False
) -> Callable:
    """Decorator that caches ``GeoDataFrame`` return values on disk as GeoPackages.

    Parameters
    ----------
    max_age_hours : float, optional
        Maximum cache validity in hours. Default is 24.
    verbose : bool, optional
        Print cache hit/miss diagnostics. Default is False.

    Returns
    -------
    Callable
        Wrapped function with GeoPackage caching.
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = generate_cache_key(func.__name__, *args, **kwargs)
            cache_path = get_cache_path(cache_key)

            if is_cache_valid(cache_path, max_age_hours):
                if verbose:
                    print(f"Cache: loading {func.__name__} from {cache_path}")
                cached_data = load_from_cache(cache_path)
                if cached_data is not None:
                    return cached_data

            if verbose:
                print(f"Cache: executing {func.__name__}...")

            start_time = time.time()
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time

            if verbose:
                print(f"Cache: {func.__name__} finished in {elapsed:.2f}s")

            if isinstance(result, gpd.GeoDataFrame) and len(result) > 0:
                save_to_cache(result, cache_path)
                if verbose:
                    print(f"Cache: saved to {cache_path}")

            return result

        return wrapper

    return decorator


def clear_cache(older_than_hours: Optional[float] = None) -> int:
    """Remove cached GeoPackage query files.

    Parameters
    ----------
    older_than_hours : float, optional
        If provided, only delete cache files older than this threshold.
        If None, delete all query cache files.

    Returns
    -------
    int
        Number of cache files removed.
    """
    cache_dir = _query_cache_dir()
    removed = 0

    for pattern in ("*.gpkg", "*.pkl"):
        for cache_file in cache_dir.glob(pattern):
            if older_than_hours is not None:
                file_age = time.time() - cache_file.stat().st_mtime
                if file_age < older_than_hours * 3600:
                    continue

            try:
                cache_file.unlink()
                removed += 1
            except Exception as exc:
                print(f"Error removing {cache_file}: {exc}")

    return removed


def get_cache_info() -> dict:
    """Return summary metadata about the GeoMoz query cache."""
    cache_dir = _query_cache_dir()
    cache_files = list(cache_dir.glob("*.gpkg"))

    total_size = sum(f.stat().st_size for f in cache_files)
    total_size_mb = total_size / (1024 * 1024)

    recent_files = sorted(
        cache_files, key=lambda f: f.stat().st_mtime, reverse=True
    )[:10]

    return {
        "total_files": len(cache_files),
        "total_size_mb": round(total_size_mb, 2),
        "cache_dir": str(cache_dir),
        "recent_files": [f.name for f in recent_files],
    }


def print_cache_info() -> None:
    """Print formatted summary information about the query cache."""
    info = get_cache_info()

    print("GeoMoz Query Cache Information")
    print("=" * 50)
    print(f"Directory: {info['cache_dir']}")
    print(f"Files: {info['total_files']}")
    print(f"Total size: {info['total_size_mb']:.2f} MB")

    if info["recent_files"]:
        print("\nMost recent files:")
        for fname in info["recent_files"][:5]:
            print(f"  - {fname}")


class CachedGeoMoz:
    """Cached wrappers around the main GeoMoz dataset reader functions."""

    @staticmethod
    @cached(max_age_hours=24, verbose=False)
    def read_village(code_village="all", name_village=None, year=2017):
        """Read Mozambique villages with local GeoPackage caching."""
        from ..read_village import read_village as _read_village

        return _read_village(
            code_village=code_village, name_village=name_village, year=year
        )

    @staticmethod
    @cached(max_age_hours=24, verbose=False)
    def read_admin_post(code_admin_post="all", name_admin_post=None, year=2017):
        """Read Mozambique administrative posts with local GeoPackage caching."""
        from ..read_admin_post import read_admin_post as _read_admin_post

        return _read_admin_post(
            code_admin_post=code_admin_post,
            name_admin_post=name_admin_post,
            year=year,
        )

    @staticmethod
    @cached(max_age_hours=24, verbose=False)
    def read_district(code_district="all", name_district=None, year=2017):
        """Read Mozambique districts with local GeoPackage caching."""
        from ..read_district import read_district as _read_district

        return _read_district(
            code_district=code_district, name_district=name_district, year=year
        )

    @staticmethod
    @cached(max_age_hours=24, verbose=False)
    def read_province(code_province="all", name_province=None, year=2017):
        """Read Mozambique provinces with local GeoPackage caching."""
        from ..read_province import read_province as _read_province

        return _read_province(
            code_province=code_province, name_province=name_province, year=year
        )

    @staticmethod
    @cached(max_age_hours=24, verbose=False)
    def read_geology(code_geology="all", name_geology=None, year=2006):
        """Read Mozambique geological units with local GeoPackage caching."""
        from ..read_geology import read_geology as _read_geology

        return _read_geology(
            code_geology=code_geology, name_geology=name_geology, year=year
        )


# Backward-compatible aliases
cache_info = get_cache_info
print_cache = print_cache_info
clear_old_cache = clear_cache
