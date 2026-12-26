"""Load and clean PEMS03/04/07/08. The .npz holds the measurements
(time, sensor, feature). The .csv is only the road graph, not used here."""
import zipfile
from pathlib import Path
import numpy as np

def find_npz(source, dataset):
    """source = the zip file or any folder that contains the data."""
    source = Path(source)
    if source.suffix == ".zip":
        out = source.with_suffix("")
        if not out.exists():
            zipfile.ZipFile(source).extractall(out)
        source = out
    hits = [p for p in source.rglob("*.npz") if p.stem.lower() == dataset.lower()]
    if not hits:
        raise FileNotFoundError(f"{dataset}.npz not found under {source}")
    return hits[0]

def load(source, dataset):
    """Return (data, report). Features: 0=flow, then occupancy, speed if present."""
    x = np.load(find_npz(source, dataset))["data"].astype(float)
    if x.ndim != 3:
        raise ValueError(f"expected (time, sensor, feature), got {x.shape}")
    bad = ~np.isfinite(x) | (x < 0)
    if x.shape[2] > 1:
        bad[:, :, 1] |= x[:, :, 1] > 1          # occupancy is a ratio
    x[bad] = np.nan
    t = np.arange(x.shape[0])
    for j in range(x.shape[1]):                 # interpolate over time
        for k in range(x.shape[2]):
            miss = np.isnan(x[:, j, k])
            if miss.all():
                raise ValueError(f"sensor {j}, feature {k}: no valid value")
            if miss.any():
                x[miss, j, k] = np.interp(t[miss], t[~miss], x[~miss, j, k])
    report = dict(dataset=dataset, shape=x.shape, bad_values_fixed=int(bad.sum()),
                  zero_flow_pct=round(float((x[:, :, 0] == 0).mean() * 100), 2))
    return x, report
