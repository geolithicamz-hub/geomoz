"""
Dataset provenance and reproducible citation utilities for GeoMoz.
"""

import pandas as pd

from .catalog import get_catalog


def _resolve_dataset_rows(dataset: str) -> pd.DataFrame:
    """Resolve a dataset selector (``'all'``, name, geography, or function)."""
    key = dataset.strip().lower()

    if key == "all":
        return get_catalog(include_external=False)

    metadata = get_catalog(include_external=True)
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


def get_provenance(dataset: str = "all") -> pd.DataFrame:
    """Return a provenance table for one or all GeoMoz datasets.

    Parameters
    ----------
    dataset : str, optional
        Dataset name (e.g., ``"province"``, ``"geology"``), geography label,
        reader function name, or ``"all"`` (default).

    Returns
    -------
    pandas.DataFrame
        DataFrame with columns ``name``, ``geography``, ``year``, ``crs``,
        ``source``, ``source_url``, and ``license``.
    """
    rows = _resolve_dataset_rows(dataset)
    cols = [
        "name",
        "geography",
        "year",
        "source_crs",
        "crs",
        "sha256",
        "source",
        "source_url",
        "license",
    ]
    return rows[cols].reset_index(drop=True)


def cite(target: str = "geomoz", fmt: str = "apa") -> str:
    """Return a reproducible APA or BibTeX citation for GeoMoz or its datasets.

    Parameters
    ----------
    target : str, optional
        What to cite: ``"geomoz"`` (default, cites the software package),
        a dataset name (``"province"``, ``"district"``, ``"admin_post"``,
        ``"village"``, ``"geology"``), or ``"all"`` (all datasets).
    fmt : {"apa", "bibtex"}, optional
        Citation output format. Default ``"apa"``.

    Returns
    -------
    str
        Formatted citation string ready for scientific manuscripts.

    Examples
    --------
    >>> import geomoz
    >>> print(geomoz.cite())
    >>> print(geomoz.cite("geology", "bibtex"))
    >>> print(geomoz.cite("all", "bibtex"))
    """
    fmt_norm = fmt.strip().lower()
    if fmt_norm not in ("apa", "bibtex"):
        raise ValueError("fmt must be 'apa' or 'bibtex'")

    if target.strip().lower() == "geomoz":
        from . import __version__

        if fmt_norm == "apa":
            return (
                f"Traquinho, H. G. F. (2026). GeoMoz: Geospatial data library for "
                f"Mozambique (Version {__version__}) [Computer software]. "
                "GEOLÍTHICA. https://github.com/geolithicamz-hub/geomoz"
            )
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

    rows = _resolve_dataset_rows(target)
    col = "citation_apa" if fmt_norm == "apa" else "citation_bibtex"
    return "\n\n".join(rows[col].tolist())
