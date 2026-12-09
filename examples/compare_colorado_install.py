"""Compare completed Colorado main.py outputs with an installed package."""

import argparse
import json
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

import qgeoidgravsrbf


def compare_arrays(reference, candidate):
    if reference.shape != candidate.shape:
        raise ValueError(f"Shape mismatch: {reference.shape} != {candidate.shape}")
    maximum = 0.0
    close = True
    for start in range(0, reference.shape[0], 128):
        a = reference[start:start + 128]
        b = candidate[start:start + 128]
        close &= bool(np.allclose(a, b, rtol=1e-8, atol=1e-10, equal_nan=True))
        valid = np.isfinite(a) & np.isfinite(b)
        if valid.any():
            maximum = max(maximum, float(np.max(np.abs(a[valid] - b[valid]))))
    return {"shape": list(reference.shape), "max_abs_difference": maximum, "within_tolerance": close}


def compare_file(reference, candidate):
    if reference.suffix == ".tif":
        with rasterio.open(reference) as a, rasterio.open(candidate) as b:
            result = compare_arrays(a.read(1), b.read(1))
            result["same_georeferencing"] = a.crs == b.crs and a.transform == b.transform
            return result
    if reference.suffix == ".npy":
        return compare_arrays(np.load(reference, mmap_mode="r"), np.load(candidate, mmap_mode="r"))
    if reference.name.startswith("Restore_"):
        a = pd.read_csv(reference, sep="\t").select_dtypes(include="number")
        b = pd.read_csv(candidate, sep="\t").select_dtypes(include="number")
        if not a.columns.equals(b.columns):
            raise ValueError(f"Column mismatch in {reference.name}")
        return compare_arrays(a.to_numpy(), b.to_numpy())
    delimiter = "," if reference.suffix == ".csv" else None
    return compare_arrays(np.loadtxt(reference, delimiter=delimiter, ndmin=2),
                          np.loadtxt(candidate, delimiter=delimiter, ndmin=2))


def colorado_input_configuration(root, workspace, degree=720):
    """Describe a regional run from prepared inputs in a Colorado checkout."""
    root = Path(root).resolve()
    compute = root / "modules/Compute_module"
    models = compute / "1_Modelos"
    observations = compute / "3_Observaciones"
    return dict(
        workspace=workspace,
        models={
            "srtm": models / "modelo_SRTM/SRTM.tif",
            "egm96": models / "modelo_EGM2008/EGM96.tif",
            "ggm": models / "modeloXGM2019/XGM2019.gfc",
            "topography": models / "modelo_dv_ell_Earth2014/dV_ELL_Earth2014_5480_plusGRS80.gfc",
            "ertm_height": models / "modeloERTM2160/Anomalias_Altura_ERTM_2160.tif",
        },
        graflab_path=root / "dependencies/Graflab",
        terrestrial={"residual_path": observations / "terrestrial_data.txt"},
        airborne={"residual_path": observations / "airborne_data.txt"},
        compute=dict(
            freqs=[degree], resol=1, apertura=1.1, cases=["1VCE", "1VCE_LC"],
            lat_min=35.99166666666667, lat_max=39.00833333333333,
            lon_min=-109.00833333333334, lon_max=-102.99166666666666,
            obs_lat_col="latitude_deg", obs_lon_col="longitude_deg", obs_alt_col="h",
            aero_lat_col="lat(deg)", aero_lon_col="lon(deg)", aero_alt_col="h(m)",
            si_no_terr="No", si_no_aero="No",
        ),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_root", type=Path)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--degree", type=int, default=2190)
    args = parser.parse_args()
    config = colorado_input_configuration(args.main_root, args.workspace, args.degree)
    reference = args.main_root.resolve() / "modules/Compute_module/6_Resultados" / f"f{args.degree}"
    for case in config["compute"]["cases"]:
        final = reference / case / f"Qgeoide_Gravimetrico_f{args.degree}.tif"
        if not final.is_file():
            raise FileNotFoundError(f"Complete main.py run required: {final}")
    candidate = qgeoidgravsrbf.modelar_cuasigeoide(**config)
    installed_results = candidate / "6_Resultados" / f"f{args.degree}"
    artifacts = []
    for pattern in ("*.tif", "Restore_*.txt", "matriz_*.npy", "parametros_*.txt",
                    "pesos_*.csv", "Normas_*.txt", "errores_obs_*.txt"):
        artifacts.extend(reference.rglob(pattern))
    results = {}
    for path in sorted(set(artifacts)):
        relative = path.relative_to(reference)
        results[relative.as_posix()] = compare_file(path, installed_results / relative)
    output = candidate / "comparison.json"
    output.write_text(json.dumps({
        "version": version("QgeoidGravSRBF"),
        "installed_module": qgeoidgravsrbf.__file__,
        "main_results": str(reference),
        "rtol": 1e-8,
        "atol": 1e-10,
        "artifacts": results,
    }, indent=2) + "\n", encoding="utf-8")
    print(output)
    if not all(item["within_tolerance"] and item.get("same_georeferencing", True)
               for item in results.values()):
        raise SystemExit("Colorado comparison differs. See comparison.json")


if __name__ == "__main__":
    main()
