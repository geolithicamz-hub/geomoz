"""
Upload cleaned Tier-1 GeoPackages and BUILD_REPORT.md to Hugging Face Hub.

Prerequisites
-------------
Authenticate once locally with a Hugging Face Write token:

    hf auth login
    # or: python -c "from huggingface_hub import login; login()"

Then run:

    python scripts/upload_to_hf.py --staging-dir data_staging
"""

import argparse
from pathlib import Path
import sys

from huggingface_hub import HfApi

EXPECTED_FILES = [
    "basins_2015.gpkg",
    "rivers_2015.gpkg",
    "soils_1995.gpkg",
    "protected_areas_2021.gpkg",
    "health_2020.gpkg",
    "schools_2022.gpkg",
    "BUILD_REPORT.md",
]


def upload_staging(
    staging_dir: Path,
    repo_id: str = "geolithicamz/geomoz-data",
    dry_run: bool = False,
) -> None:
    missing = [f for f in EXPECTED_FILES if not (staging_dir / f).exists()]
    if missing:
        raise FileNotFoundError(
            f"Missing expected files in {staging_dir}: {missing}. "
            "Run scripts/prepare_datasets.py first."
        )

    api = HfApi()
    user_info = api.whoami()
    print(f"Authenticated on Hugging Face as: {user_info.get('name')}")

    if dry_run:
        print(f"[DRY RUN] Would upload {len(EXPECTED_FILES)} files to {repo_id}:")
        for f in EXPECTED_FILES:
            sz = (staging_dir / f).stat().st_size / (1024 * 1024)
            print(f"  - {f} ({sz:.2f} MB)")
        return

    print(f"Uploading {len(EXPECTED_FILES)} files to dataset '{repo_id}'...")
    commit_info = api.upload_folder(
        folder_path=str(staging_dir),
        repo_id=repo_id,
        repo_type="dataset",
        allow_patterns=EXPECTED_FILES,
        commit_message=(
            "Add cleaned Tier-1 Mozambique GeoPackages (basins, rivers, soils, "
            "protected_areas, health, schools) and ETL BUILD_REPORT.md for GeoMoz v0.2.0"
        ),
    )
    print(f"Upload complete! Commit URL: {commit_info.commit_url}")


def main():
    parser = argparse.ArgumentParser(description="Upload GeoMoz Tier-1 datasets to Hugging Face.")
    parser.add_argument("--staging-dir", type=Path, default=Path("data_staging"))
    parser.add_argument("--repo-id", type=str, default="geolithicamz/geomoz-data")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    try:
        upload_staging(args.staging_dir, args.repo_id, args.dry_run)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
