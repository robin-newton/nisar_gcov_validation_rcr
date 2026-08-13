"""
Search and (optionally) download NISAR L2 GCOV granules over the Rachel Carson
Reserve AOI, and record what was found in data/manifest.csv.

Consuming finished L2 GCOV needs no ISCE3 — this is a plain Earthdata query.
ASF's own NISAR docs use earthaccess (asf_search currently has limited
attribute filtering for NISAR), so that's what this uses.

Usage:
    python src/download.py                # search only, update the manifest
    python src/download.py --download     # also fetch the granules to data/raw
"""

import argparse
import csv
from pathlib import Path

import earthaccess

# ---------------------------------------------------------------------------
# CONFIG — fill these in
# ---------------------------------------------------------------------------

# AOI as (west, south, east, north). PLACEHOLDER bounding box around the Rachel
# Carson Reserve / Beaufort NC — REPLACE with the exact bounds of your LiDAR
# footprint before real runs.
AOI_BBOX = (-76.68, 34.68, -76.60, 34.72)

# GCOV collection short name. CONFIRM the current one in Earthdata Search
# (search "NISAR_L2_GCOV_") — it moves BETA -> PROVISIONAL -> VALIDATED.
SHORT_NAME = "NISAR_L2_GCOV_BETA_V1"

# Time window (YYYY-MM-DD). Widen/narrow to your campaign seasons.
DATE_START = "2025-10-01"
DATE_END = "2026-12-31"

MAX_RESULTS = 200

# ---------------------------------------------------------------------------

REPO = Path(__file__).resolve().parents[1]
MANIFEST = REPO / "data" / "manifest.csv"
RAW_DIR = REPO / "data" / "raw"

MANIFEST_FIELDS = [
    "granule_ur", "short_name", "acquisition_date",
    "size_mb", "tide_stage", "tier", "pinned", "notes",
]


def _granule_ur(g):
    try:
        return g["umm"]["GranuleUR"]
    except Exception:
        return str(g)


def _acq_date(g):
    try:
        return g["umm"]["TemporalExtent"]["RangeDateTime"]["BeginningDateTime"][:10]
    except Exception:
        return ""


def _size_mb(g):
    try:
        return round(float(g.size()), 1)   # earthaccess DataGranule.size() -> MB
    except Exception:
        return ""


def search():
    earthaccess.login()  # uses ~/.netrc, env vars, or prompts
    results = earthaccess.search_data(
        short_name=SHORT_NAME,
        bounding_box=AOI_BBOX,
        temporal=(DATE_START, DATE_END),
        count=MAX_RESULTS,
    )
    print(f"Found {len(results)} {SHORT_NAME} granules over the AOI "
          f"({DATE_START} to {DATE_END}).")
    return results


def load_existing_urs():
    if not MANIFEST.exists():
        return set()
    urs = set()
    with open(MANIFEST, newline="") as f:
        for row in csv.DictReader(
            (line for line in f if not line.lstrip().startswith("#"))
        ):
            if row.get("granule_ur"):
                urs.add(row["granule_ur"])
    return urs


def update_manifest(results):
    existing = load_existing_urs()
    new_rows = []
    for g in results:
        ur = _granule_ur(g)
        if ur in existing:
            continue
        new_rows.append({
            "granule_ur": ur,
            "short_name": SHORT_NAME,
            "acquisition_date": _acq_date(g),
            "size_mb": _size_mb(g),
            "tide_stage": "",     # fill from your NOAA Beaufort overlay
            "tier": "exploratory",
            "pinned": "FALSE",
            "notes": "",
        })

    write_header = not MANIFEST.exists()
    with open(MANIFEST, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=MANIFEST_FIELDS)
        if write_header:
            writer.writeheader()
        for row in new_rows:
            writer.writerow(row)

    print(f"Manifest: +{len(new_rows)} new rows "
          f"({len(existing)} already recorded) -> {MANIFEST.relative_to(REPO)}")


def download(results):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {len(results)} granules to {RAW_DIR.relative_to(REPO)} ...")
    earthaccess.download(results, str(RAW_DIR))
    print("Done.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true",
                    help="also fetch the granules (default: search + manifest only)")
    args = ap.parse_args()

    results = search()
    update_manifest(results)
    if args.download:
        download(results)
    else:
        print("Search-only. Re-run with --download to fetch the granules.")


if __name__ == "__main__":
    main()
