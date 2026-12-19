"""
Data utilities for GeoMoz - Hugging Face integration
"""

import hashlib
import os
from typing import Optional
import warnings
from pathlib import Path

from ..catalog import DEFAULT_DATA_REVISION, get_catalog

try:
    from huggingface_hub import hf_hub_download
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False
    warnings.warn(
        "huggingface_hub not installed. Install with: pip install huggingface_hub",
        ImportWarning
    )


def get_cache_dir() -> Path:
    """Return the active GeoMoz cache directory.

    Honors the ``GEOMOZ_CACHE_DIR`` environment variable when set,
    otherwise defaults to ``~/.cache/geomoz``.
    """
    env_dir = os.environ.get("GEOMOZ_CACHE_DIR")
    if env_dir:
        return Path(env_dir).expanduser()
    return CACHE_DIR


# Default cache directory for GeoMoz data
CACHE_DIR = Path.home() / ".cache" / "geomoz"


def compute_sha256(file_path: Path) -> str:
    """Compute the SHA-256 hex digest of a local file."""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_checksum(file_path: Path, filename: str) -> bool:
    """Verify a downloaded GeoPackage against its registered SHA-256 digest.

    Returns True when no reference hash is registered or when the digest matches.
    Raises ``RuntimeError`` if a registered digest does not match.
    """
    catalog = get_catalog()
    matched = catalog[catalog["filename"] == filename]
    if len(matched) == 0:
        return True
    expected = matched.iloc[0].get("sha256")
    if not expected:
        return True
    actual = compute_sha256(Path(file_path))
    if actual.lower() != str(expected).lower():
        raise RuntimeError(
            f"SHA-256 checksum mismatch for '{filename}': "
            f"expected {expected}, got {actual}."
        )
    return True


def get_data_path(
    filename: str,
    repo_id: str = "geolithicamz/geomoz-data",
    revision: Optional[str] = DEFAULT_DATA_REVISION,
    force_download: bool = False,
    verify: bool = True,
) -> str:
    """
    Get data path from Hugging Face with pinned revision, SHA-256 verification,
    and offline-first cache reuse.

    On first access, the dataset is downloaded from a pinned commit of the
    Hugging Face repository (``DEFAULT_DATA_REVISION``) and cached under
    ``~/.cache/geomoz`` (or ``GEOMOZ_CACHE_DIR``). Subsequent calls resolve
    directly from the local cache with zero network requests unless
    ``force_download=True``.

    Parameters
    ----------
    filename : str
        Name of the file to download (e.g., "province_2017.gpkg")
    repo_id : str, optional
        Hugging Face repository ID. Default is "geolithicamz/geomoz-data".
    revision : str, optional
        Pinned git commit SHA or branch on Hugging Face for reproducible reads.
        Defaults to ``DEFAULT_DATA_REVISION``.
    force_download : bool, optional
        If True, bypass the local cache and re-download from Hugging Face.
        Default is False.
    verify : bool, optional
        If True and ``revision == DEFAULT_DATA_REVISION``, verify the file's
        SHA-256 checksum against the registered catalog digest. Default True.

    Returns
    -------
    str
        Local path to the cached or downloaded file
    """
    if not HF_AVAILABLE:
        raise ImportError(
            "huggingface_hub is required but not installed. "
            "Install with: pip install huggingface_hub"
        )

    cache_dir = get_cache_dir()
    cache_dir.mkdir(parents=True, exist_ok=True)

    # Cache-first lookup: zero network round-trip and full offline support
    # once a dataset has been downloaded at least once.
    if not force_download:
        try:
            local_path = hf_hub_download(
                repo_id=repo_id,
                filename=filename,
                repo_type="dataset",
                revision=revision,
                cache_dir=cache_dir,
                local_files_only=True,
            )
            if verify and revision == DEFAULT_DATA_REVISION:
                verify_checksum(Path(local_path), filename)
            return local_path
        except Exception:
            pass

    try:
        file_path = hf_hub_download(
            repo_id=repo_id,
            filename=filename,
            repo_type="dataset",
            revision=revision,
            cache_dir=cache_dir,
            force_download=force_download,
        )
        if verify and revision == DEFAULT_DATA_REVISION:
            verify_checksum(Path(file_path), filename)
    except Exception as e:
        # Fallback robusto com mensagem clara
        error_msg = f"""
Erro ao baixar dados do Hugging Face!

Arquivo: {filename}
Repositório: {repo_id}
URL: https://huggingface.co/{repo_id}

Possíveis causas:
• Sem conexão com a internet
• Hugging Face temporariamente offline
• Nome do arquivo incorreto
• Problemas de rede/firewall

Soluções:
1. Verifique sua conexão com a internet
2. Tente novamente em alguns minutos
3. Verifique se o arquivo existe em: https://huggingface.co/{repo_id}
4. Desative firewall/proxy temporariamente

Se o problema persistir:
• Abra issue em: https://github.com/geolithicamz-hub/geomoz/issues
• Email: heltrakinho@gmail.com

Erro original: {str(e)}
"""
        raise RuntimeError(error_msg)

    return file_path


def list_available_files(repo_id: str = "geolithicamz/geomoz-data") -> list:
    """
    List all available files in the Hugging Face dataset

    Parameters
    ----------
    repo_id : str, optional
        Hugging Face repository ID

    Returns
    -------
    list
        List of available filenames

    Examples
    --------
    >>> from geomoz.utils.data import list_available_files
    >>> files = list_available_files()
    >>> print("Available files:", files)
    """
    if not HF_AVAILABLE:
        return []

    try:
        from huggingface_hub import list_repo_files

        files = list_repo_files(
            repo_id=repo_id,
            repo_type="dataset"
        )

        # Filter for geopackage files
        gpkg_files = [f for f in files if f.endswith('.gpkg')]
        return gpkg_files

    except Exception:
        # Fallback to registered catalog files
        from ..catalog import get_catalog

        return get_catalog()["filename"].tolist()


def clear_cache() -> None:
    """
    Clear the GeoMoz cache directory

    This removes all downloaded files from the local cache.
    Next time a file is requested, it will be downloaded again.

    Examples
    --------
    >>> from geomoz.utils.data import clear_cache
    >>> clear_cache()
    >>> print("Cache cleared")
    """
    try:
        cache_dir = get_cache_dir()
        if cache_dir.exists():
            import shutil
            shutil.rmtree(cache_dir)
            print(f"GeoMoz cache cleared: {cache_dir}")
        else:
            print("No cache directory found")
    except Exception as e:
        print(f"Error clearing cache: {e}")


def get_cache_info() -> dict:
    """
    Get information about the current cache

    Returns
    -------
    dict
        Dictionary with cache information including size and file count

    Examples
    --------
    >>> from geomoz.utils.data import get_cache_info
    >>> info = get_cache_info()
    >>> print(f"Cache size: {info['size_mb']:.2f} MB")
    >>> print(f"Cached files: {info['file_count']}")
    """
    cache_dir = get_cache_dir()
    info = {
        'cache_dir': str(cache_dir),
        'exists': cache_dir.exists(),
        'size_bytes': 0,
        'size_mb': 0.0,
        'file_count': 0,
        'files': []
    }

    if cache_dir.exists():
        try:
            total_size = 0
            file_count = 0
            files = []

            for root, _dirs, filenames in os.walk(cache_dir):
                for filename in filenames:
                    if filename.endswith('.gpkg'):
                        file_path = Path(root) / filename
                        file_size = file_path.stat().st_size
                        total_size += file_size
                        file_count += 1
                        files.append({
                            'name': filename,
                            'path': str(file_path),
                            'size_bytes': file_size,
                            'size_mb': file_size / (1024 * 1024)
                        })

            info.update({
                'size_bytes': total_size,
                'size_mb': total_size / (1024 * 1024),
                'file_count': file_count,
                'files': files
            })

        except Exception as e:
            info['error'] = str(e)

    return info


def validate_data_file(filename: str) -> bool:
    """
    Validate if a data file exists and is accessible

    Parameters
    ----------
    filename : str
        Name of the file to validate

    Returns
    -------
    bool
        True if file is accessible, False otherwise

    Examples
    --------
    >>> from geomoz.utils.data import validate_data_file
    >>> if validate_data_file("province_2017.gpkg"):
    ...     print("File is accessible")
    """
    try:
        path = get_data_path(filename)
        return Path(path).exists() and Path(path).is_file()
    except Exception:
        return False
