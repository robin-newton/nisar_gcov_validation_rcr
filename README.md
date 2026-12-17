# nisar_gcov_validation_rcr

Habitat-stratified validation of NISAR **L2 GCOV** products (and GCOV-derived inundation) against drone/LiDAR reference data at the **Rachel Carson Reserve** (RCR), Beaufort, NC. Sea to Stars Fellowship, 2026–2027.

This repo organizes the code and resources that support the fellowship: GCOV access → reference-layer prep → two-tier validation → statistics → figures. It holds **code and a data *manifest* only — never the data itself.**

---

## What lives where

| Thing | Home | Notes |
| --- | --- | --- |
| Code + manifest | **this repo** (GitHub, public, MIT) | permanent |
| Raw GCOV / LiDAR / drone data | local drives (see below) | never committed |
| Long-term archive | Duke University's Research Data Repository | at project end |

**Data policy:** ASF is the archive for NISAR. Raw GCOV granules are *cache* — `data/manifest.csv` (which granules, over what dates) is the reproducible record.  
- The one exception: **pin the exact granules behind any finished/published result**, because product versions are sometimes superseded (BETA → PROVISIONAL → VALIDATED) and a re-download may introduce a different version.

## Machine roles

- **Mac** (M4 Pro laptop, 48 GB) — production workbench: field capture, writing, interactive analysis, and the Python pipeline. Native macOS — no Windows Subsystem for Linux 2 (WSL2).
- **PC** (Ryzen 9 5900X, 64 GB, RTX 3090, Win11) — SfM only (DJI Terra/Pix4D) and LiDAR point-cloud processing.
- **OpenScienceLab** — sandbox for the ASF Cookbook. Nothing important lives only here (15-day wipe).
- **Duke Computing Cluster** — offsite nightly backup during the performance year; batch fallback (rarely needed — consuming GCOV isn't High-Performance Computing (HPC)-scale).

---

## Setup

```bash
# 1. get the code
git clone <this-repo-url>
cd nisar_gcov_validation_rcr

# 2. build the environment (mamba recommended; conda works)
mamba env create -f environment.yml
mamba activate nisar-rcr

# 3. authenticate to NASA Earthdata (one time; writes ~/.netrc)
python -c "import earthaccess; earthaccess.login(persist=True)"
```

## Rebuild-anywhere runbook

Any wiped OSL session or lapsed DCC account comes back in four steps:

```bash
git clone <this-repo-url> && cd nisar_gcov_validation_rcr
mamba env create -f environment.yml && mamba activate nisar-rcr
python src/download.py            # re-pulls granules named in data/manifest.csv
# back to work
```

## Layout

```
src/            source pipeline code (download, extract, validate)
analysis/       R + mgcv statistics (folded in from r_mgcv_nisar)
notebooks/      exploratory notebooks (modified Cookbook notebooks land here)
data/
  raw/          downloaded granules            (gitignored)
  interim/      subsets, reference layers      (gitignored)
  manifest.csv  the reproducible input record  (committed)
outputs/        figures, tables, products      (gitignored)
```
