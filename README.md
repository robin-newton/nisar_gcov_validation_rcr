# nisar_gcov_validation_rcr

Habitat-stratified validation of NISAR **L2 GCOV** products (and GCOV-derived
inundation) against drone/LiDAR reference data at the **Rachel Carson Reserve**
(RCR), Beaufort, NC. Sea to Stars Fellowship, 2026–2027.

This repo is the connective tissue for the fellowship: GCOV access → reference-layer
prep → two-tier validation → statistics → figures. It holds **code and a data
*manifest* only — never the data itself.**

---

## What lives where

| Thing                         | Home                                | Notes           |
|-------------------------------|-------------------------------------|-----------------|
| Code + manifest               | **this repo** (GitHub, public, MIT) | permanent       |
| Raw GCOV / LiDAR / drone data | local drives (see below)            | never committed |
| Long-term archive             | Zenodo/Dryad + NOAA NCEI            | at project end  |

**Data policy:** ASF is the archive for NISAR. Raw GCOV granules are *cache*, not
things to hoard — `data/manifest.csv` (which granules, over what dates) is the
reproducible record. The one exception: **pin the exact granules behind any
finished/published result**, because product versions get superseded
(BETA → PROVISIONAL → VALIDATED) and a re-download may hand you a different version.

## Machine roles

- **Mac** (M4 Pro laptop, 48 GB) — production workbench: field capture, writing,
  interactive analysis, and the Python pipeline. Native macOS — no WSL2.
- **PC** (Ryzen 9 5900X, 64 GB, RTX 3090, Win11) — SfM only (Metashape/Pix4D) and
  LiDAR point-cloud processing. Also hosts dissertation-only storage (Dales,
  Friesian, Exmoor — out of scope for Sea to Stars).
- **OpenScienceLab** — sandbox for the ASF Cookbook and in-region S3 prototyping.
  Nothing important lives only here (30-day wipe).
- **Duke Computing Cluster** — offsite nightly backup during the performance year;
  batch fallback (rarely needed — consuming GCOV isn't HPC-scale).

## Storage tiers (drives)

-Sea to Stars runs on a dedicated subset. Dales, Friesian, and Exmoor stay on the
PC for dissertation drone/imagery/SfM work and are out of scope here.

- **Konik** (T7 Shield 4TB, rugged) — Sea to Stars field capture + travelling
  working copy
- **Gelderlander** (2TB ext SSD) — Sea to Stars Mac-side secondary
- **Lipizzan** (5TB ext, on order) — Sea to Stars local backup

Not used for Sea to Stars (PC-side, dissertation only):
- **Dales** (990 PRO 4TB NVMe) — dissertation hot/compute scratch
- **Friesian** (8TB HDD, encrypted) — dissertation drone/imagery/processing backup
- **Exmoor** (1TB SATA) — utility/reference tiles

3-2-1 (Sea to Stars): working copy on Konik/Gelderlander → local backup on
Lipizzan → offsite on DCC.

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
src/            pipeline code (download, extract, validate)
analysis/       R + mgcv statistics (folded in from r_mgcv_nisar)
notebooks/      exploratory notebooks (modified Cookbook notebooks land here)
data/
  raw/          downloaded granules            (gitignored)
  interim/      subsets, reference layers      (gitignored)
  manifest.csv  the reproducible input record  (committed)
outputs/        figures, tables, products      (gitignored)
```

## Before first run — fill these in

1. **AOI** in `src/download.py` — replace the placeholder bounding box with the
   exact bounds of your LiDAR footprint.
2. **Collection short name** — confirm the current GCOV short name in Earthdata
   Search (search `NISAR_L2_GCOV_`). It shifts BETA → PROVISIONAL → VALIDATED.
3. **`r_mgcv_nisar`** — move its scripts into `analysis/`; archive the old repo.
4. **`NISAR_Cookbook` fork** — unfork; clone upstream read-only, and drop any
   notebooks you actually edit into `notebooks/`.
