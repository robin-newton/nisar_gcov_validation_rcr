"""
Open a NISAR L2 GCOV granule and pull the frequencyA backscatter / covariance
layers — the whole point being that L2 consumption is a plain HDF5 read, no
ISCE3 involved.

GCOV is an HDF5 datatree. The data lives under a path like
    /science/LSAR/GCOV/grids/frequencyA/<POL>
but the exact leaf names vary by version and acquisition mode (e.g. "HH" vs the
covariance-term name "HHHH"), so this DISCOVERS the available variables rather
than hardcoding them.

Usage:
    python src/extract_gcov.py data/raw/<granule>.h5
"""

import sys
from pathlib import Path

import xarray as xr

FREQ_A_GROUP = "/science/LSAR/GCOV/grids/frequencyA"


def open_gcov(path):
    # h5netcdf is the engine ASF's tutorials use for NISAR HDF5.
    return xr.open_datatree(
        path,
        engine="h5netcdf",
        decode_timedelta=False,
        phony_dims="access",
    )


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python src/extract_gcov.py <granule.h5>")
    path = Path(sys.argv[1])

    dt = open_gcov(path)

    # Navigate to the frequencyA grid group.
    try:
        freq_a = dt[FREQ_A_GROUP]
    except KeyError:
        print("Could not find", FREQ_A_GROUP)
        print("Available groups:")
        for node in dt.subtree:
            print("  ", node.path)
        return

    # Discover the raster variables (2-D arrays over the map grid).
    rasters = [name for name, da in freq_a.dataset.data_vars.items()
               if da.ndim >= 2]
    print(f"{path.name}")
    print(f"frequencyA raster layers: {rasters}")

    # Grab a co-pol and a cross-pol layer by name match, whatever they're called.
    def pick(*keys):
        for name in rasters:
            if any(k in name.upper() for k in keys):
                return name
        return None

    co = pick("HHHH", "HH")     # co-pol backscatter (diagonal covariance term)
    cross = pick("HVHV", "HV")  # cross-pol

    for label, name in (("co-pol", co), ("cross-pol", cross)):
        if name is None:
            print(f"{label}: not found in this granule")
            continue
        da = freq_a.dataset[name]
        print(f"{label} = {name}: shape {da.shape}, dtype {da.dtype}")

    # From here: attach CRS/transform via rioxarray and write GeoTIFFs, or clip
    # to the AOI and build the time series. (Left as the next step so this stays
    # a minimal, verifiable read demo.)


if __name__ == "__main__":
    main()
