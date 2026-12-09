"""Run the regional Remove–Compute–Restore workflow."""

import json
from inspect import signature
from pathlib import Path
from tempfile import mkdtemp

from .cases import normalize_case


def modelar_cuasigeoide(
    *,
    workspace,
    models,
    graflab_path,
    terrestrial,
    airborne,
    compute,
):
    """Fit and synthesize a regional gravimetric quasigeoid.

    Parameters
    ----------
    workspace : str or pathlib.Path
        Parent directory for a new, isolated run directory.
    models : mapping
        Local files keyed by `srtm`, `egm96`, `ggm`, `topography`,
        `ertm_height`, and optionally `topography_low`. The first two
        are the elevation and geoid grids used to construct pixel heights.
    graflab_path : str or pathlib.Path
        Directory containing GrafLab.m.
    terrestrial, airborne : mapping
        Each group accepts a residual table via `residual_path` or
        supplies raw-observation options for its Remove stage.
    compute : mapping
        Pass `freqs` for inclusive SRBF maximum degrees, `resol` for
        pixel size in arc minutes, `lat_min`, `lat_max`, `lon_min`,
        `lon_max` for geographic bounds in degrees, and `apertura` for
        the Reuter buffer in degrees. See the workflow reference for
        observation columns, spectral filters, and restoration options.

    Returns
    -------
    pathlib.Path
        Isolated run directory containing the effective configuration,
        residuals, rasters, and reports.

    Raises
    ------
    FileNotFoundError
        A required model, residual table, or GrafLab file is missing.
    ValueError
        A background model role is missing or unrecognized.
    subprocess.CalledProcessError
        The Compute pipeline exits unsuccessfully.

    Notes
    -----
    Input residual gravity disturbances are in mGal. Use metres for
    ellipsoidal heights. The final quasigeoid GeoTIFF represents the
    gravimetric height anomaly in metres.
    """
    from modules.Compute_module.Ejecutar_Pipeline_SRBF import ejecutar_pipeline_srbf
    from modules.Remove_module.Aereal_processing.Main_Procesamiento_aereos import procesamiento_aereos
    from modules.Remove_module.Terrestrial_processing.Main_Procesamiento_terrestres import procesamiento_terrestres

    model_keys = {
        "srtm": "srtm30",
        "egm96": "EGM2008",
        "ggm": "GGM",
        "topography": "Topo",
        "topography_low": "TopoLow",
        "ertm_height": "ERTM",
    }
    required_models = model_keys.keys() - {"topography_low"}
    missing = required_models - models.keys()
    unknown = models.keys() - model_keys.keys()
    if missing or unknown:
        raise ValueError(f"Model keys missing={sorted(missing)}, unknown={sorted(unknown)}")
    model_paths = {model_keys[key]: Path(path).resolve() for key, path in models.items()}
    for path in (*model_paths.values(), Path(graflab_path).resolve() / "GrafLab.m"):
        if not path.is_file():
            raise FileNotFoundError(path)

    workspace = Path(workspace).resolve()
    workspace.mkdir(parents=True, exist_ok=True)
    run = Path(mkdtemp(prefix="qgeoid-", dir=workspace))
    compute = dict(compute)
    compute["cases"] = [normalize_case(case) for case in compute.get("cases", ["1VCE"])]
    def residuals(group, remove, name, columns):
        if "residual_path" in group:
            path = Path(group["residual_path"]).resolve()
            if not path.is_file():
                raise FileNotFoundError(path)
            return path
        settings = dict(group)
        for option, column in zip(columns, ("col_lat", "col_lon", "col_h")):
            compute.setdefault(option, settings[column])
        output = run / f"{name}.tsv"
        remove(**settings, ruta_obs_final=output, graflab_path=graflab_path,
               work_dir=run / name)
        return output

    points = residuals(terrestrial, procesamiento_terrestres, "terrestrial",
                       ("obs_lat_col", "obs_lon_col", "obs_alt_col"))
    airborne_points = residuals(airborne, procesamiento_aereos, "airborne",
                                ("aero_lat_col", "aero_lon_col", "aero_alt_col"))
    arguments = signature(ejecutar_pipeline_srbf).bind(
        project_root=Path(__file__).resolve().parent.parent,
        workspace=run,
        model_paths=model_paths,
        graflab_path=graflab_path,
        puntos=points,
        puntos_aero=airborne_points,
        **compute,
    )
    arguments.apply_defaults()
    run_config = {
        "terrestrial": terrestrial,
        "airborne": airborne,
        "pipeline": arguments.arguments,
    }
    (run / "configuration.json").write_text(
        json.dumps(run_config, indent=2, default=str) + "\n", encoding="utf-8"
    )
    ejecutar_pipeline_srbf(**arguments.arguments)
    return run
