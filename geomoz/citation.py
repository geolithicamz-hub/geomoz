"""
Dataset provenance and reproducible citation utilities for GeoMoz.
"""

import pandas as pd

from .utils.utils import load_metadata


def _resolve_dataset_rows(dataset: str) -> pd.DataFrame:
    """Resolve a dataset selector (``'all'``, name, geography, or function)."""
    metadata = load_metadata()
    key = dataset.strip().lower()

    if key == "all":
        return metadata

    mask = (
        (metadata["name"].str.lower() == key)
        | (metadata["geography"].str.lower() == key)
        | (metadata["function"].str.lower() == key)
    )
    matched = metadata[mask]
    if len(matched) == 0:
        valid = ", ".join(metadata["name"].tolist())
        raise ValueError(
            f"Unknown dataset '{dataset}'. Available datasets: {valid}, or 'all'."
        )
    return matched


def get_dataset_provenance(dataset: str = "all") -> pd.DataFrame:
    """Return a clean provenance table for one or all GeoMoz datasets.

    Parameters
    ----------
    dataset : str, optional
        Dataset name (e.g., ``"province"``, ``"geology"``), geography label
        (e.g., ``"Geology"``), reader function name, or ``"all"`` (default).

    Returns
    -------
    pandas.DataFrame
        DataFrame with columns ``name``, ``geography``, ``year``, ``crs``,
        ``source``, ``source_url``, and ``license``.
    """
    rows = _resolve_dataset_rows(dataset)
    cols = ["name", "geography", "year", "crs", "source", "source_url", "license"]
    return rows[cols].reset_index(drop=True)


def cite_dataset(dataset: str = "all", fmt: str = "apa") -> str:
    """Return reproducible APA or BibTeX citations for GeoMoz datasets.

    Parameters
    ----------
    dataset : str, optional
        Dataset identifier (``"province"``, ``"district"``, ``"admin_post"``,
        ``"village"``, ``"geology"``, or ``"all"``). Default ``"all"``.
    fmt : {"apa", "bibtex"}, optional
        Citation output format. Default ``"apa"``.

    Returns
    -------
    str
        Formatted citation string ready for scientific manuscripts.
    """
    fmt_norm = fmt.strip().lower()
    if fmt_norm not in ("apa", "bibtex"):
        raise ValueError("fmt must be 'apa' or 'bibtex'")

    rows = _resolve_dataset_rows(dataset)
    col = "citation_apa" if fmt_norm == "apa" else "citation_bibtex"
    separator = "\n\n"
    return separator.join(rows[col].tolist())


def cite_geomoz(fmt: str = "apa") -> str:
    """Return a formatted APA or BibTeX citation for the GeoMoz Python package.

    Parameters
    ----------
    fmt : {"apa", "bibtex"}, optional
        Citation output format. Default ``"apa"``.

    Returns
    -------
    str
        Formatted software citation string.
    """
    from . import __version__

    fmt_norm = fmt.strip().lower()
    if fmt_norm == "apa":
        return (
            f"Traquinho, H. G. F. (2026). GeoMoz: Geospatial data library for "
            f"Mozambique (Version {__version__}) [Computer software]. "
            "GEOLÍTHICA. https://github.com/geolithicamz-hub/geomoz"
        )
    if fmt_norm == "bibtex":
        return (
            "@software{traquinho_geomoz_2026,\n"
            "  author    = {Traquinho, H{\\'e}lder Gon{\\c{c}}alves F{\\'e}lix},\n"
            "  title     = {{GeoMoz: Geospatial Data Library for Mozambique}},\n"
            f"  version   = {{{__version__}}},\n"
            "  year      = {2026},\n"
            "  publisher = {GEOL{\\'I}THICA},\n"
            "  url       = {https://github.com/geolithicamz-hub/geomoz}\n"
            "}"
        )
    raise ValueError("fmt must be 'apa' or 'bibtex'")
