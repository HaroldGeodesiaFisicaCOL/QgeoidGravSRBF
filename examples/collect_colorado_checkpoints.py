"""Sample artifacts produced by an isolated Colorado run."""

import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio


def sample_indices(size):
    return np.unique(np.linspace(0, size - 1, min(size, 5), dtype=int))


def samples(values):
    array = np.atleast_2d(values)
    rows = sample_indices(array.shape[0])
    cols = sample_indices(array.shape[1])
    subset = array[np.ix_(rows, cols)]
    return {
        "shape": list(array.shape),
        "rows": rows.tolist(),
        "columns": cols.tolist(),
        "values": [[float(v) if np.isfinite(v) else None for v in row] for row in subset],
    }


def snapshot(path):
    if path.suffix == ".npy":
        return samples(np.load(path, mmap_mode="r"))
    if path.suffix == ".tif":
        with rasterio.open(path) as raster:
            return {
                **samples(raster.read(1)),
                "crs": str(raster.crs),
                "transform": tuple(raster.transform),
                "nodata": raster.nodata if raster.nodata is not None and np.isfinite(raster.nodata) else None,
            }
    if path.name.startswith(("Reporte_VCE", "Reporte_LC")):
        report = path.read_text(encoding="utf-8", errors="replace")
        return {"lambda": re.findall(r"(?:[Ll]ambda\s*:|Lambda óptimo.*?:)\s*([0-9.eE+-]+)", report)}
    if path.name.startswith(("parametros_", "errores_obs", "Normas", "pesos")):
        return samples(np.loadtxt(path, delimiter="," if path.suffix == ".csv" else None, ndmin=2))
    frame = pd.read_csv(path, sep="\t")
    values = frame.select_dtypes(include="number")
    return {"fields": values.columns.tolist(), **samples(values.to_numpy())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Legacy repository copy or isolated API run")
    parser.add_argument("output", type=Path, help="Checkpoint JSON destination")
    parser.add_argument("--source", type=Path, help="Repository with the untouched observation files")
    args = parser.parse_args()
    root = args.run.resolve()
    compute = root / "modules" / "Compute_module"
    if not compute.is_dir():
        compute = root
    candidates = set()
    for path in (compute / "3_Observaciones").glob("*_data.txt"):
        with path.open(encoding="utf-8-sig") as table:
            if "Perturbaciones_residuales" in table.readline().split():
                candidates.add(path)
    candidates.update(root.glob("terrestrial.tsv"))
    candidates.update(root.glob("airborne.tsv"))
    for pattern in ("Reuter_Grid*.txt", "matriz_*.npy", "pesos_*.csv", "Normas_*.txt",
                    "parametros_*.txt", "errores_obs_*.txt", "Restore*.txt", "*.tif",
                    "Reporte_VCE*.txt", "Reporte_LC*.txt"):
        candidates.update((compute / "6_Resultados").rglob(pattern))
    candidates.update((compute / "1_Modelos").rglob("*.tif"))
    source_hashes = {}
    if args.source:
        original = args.source / "modules" / "Remove_module" / "Initial_observation"
        for path in sorted(original.glob("*.txt")):
            with path.open("rb") as source:
                digest = hashlib.sha256()
                for chunk in iter(lambda: source.read(1024 * 1024), b""):
                    digest.update(chunk)
                source_hashes[path.name] = digest.hexdigest()
    checkpoints = {
        "original_observations_sha256": source_hashes,
        "artifacts": {path.relative_to(root).as_posix(): snapshot(path) for path in sorted(candidates)},
    }
    args.output.write_text(json.dumps(checkpoints, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
