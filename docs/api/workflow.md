# Regional quasigeoid workflow

## `modelar_cuasigeoide(*, workspace, models, graflab_path, terrestrial, airborne, compute)`

Fit a regional gravimetric quasigeoid and return its run directory as a `pathlib.Path`. The function orchestrates Remove, Compute and Restore. Both observation groups are required. Each group can use raw observations or prepared residuals independently. See the [mathematical method](../method.md) for the equations behind these stages.

| Argument | Contract |
| --- | --- |
| `workspace` | Writable parent directory. Each call creates a new run directory beneath it. |
| `models` | Local model files. `srtm` and `egm96` are rasters in metres for pixel heights. `ggm` and `topography` are harmonic coefficient files and `ertm_height` is the ERTM height-anomaly raster in metres. Use optional `topography_low` to select a separate file for the lower topographic synthesis. |
| `graflab_path` | Directory containing `GrafLab.m`. |
| `terrestrial`, `airborne` | Each accepts `{"residual_path": path}` or [Remove-stage options](observations.md). The residual TSV must contain `Perturbaciones_residuales` in mGal, plus the coordinates and ellipsoidal height. |
| `compute` | Mapping of regional bounds, SRBF degrees, resolution and adjustment options. |

All geographic bounds and coordinate columns use decimal degrees. Ellipsoidal heights use metres. Choose consistent coordinate and height references for the observations and model grids before running the example.

```python
from qgeoidgravsrbf import modelar_cuasigeoide

result = modelar_cuasigeoide(
    workspace="runs",
    models={
        "srtm": "models/SRTM.tif",
        "egm96": "models/EGM96.tif",
        "ggm": "models/XGM2019.gfc",
        "topography": "models/Earth2014.gfc",
        "ertm_height": "models/ERTM2160_height.tif",
    },
    graflab_path="external/GrafLab",
    terrestrial={"residual_path": "data/terrestrial.tsv"},
    airborne={"residual_path": "data/airborne.tsv"},
    compute={
        "freqs": [720],
        "resol": 1,
        "lat_min": 35.9916666667,
        "lat_max": 39.0083333333,
        "lon_min": -109.0083333333,
        "lon_max": -102.9916666667,
        "apertura": 1.1,
        "obs_lat_col": "latitude_deg",
        "obs_lon_col": "longitude_deg",
        "obs_alt_col": "h",
        "aero_lat_col": "lat(deg)",
        "aero_lon_col": "lon(deg)",
        "aero_alt_col": "h(m)",
        "cases": ["1VCE", "1VCE_LC"],
        "diagnostics": False,
    },
)
print(result / "6_Resultados" / "f720")
```

### Compute options

| Keys | Meaning |
| --- | --- |
| `freqs`, `resol`, `apertura` | SRBF maximum degrees, pixel size in arc minutes, and Reuter-grid buffer in degrees |
| `lat_min`, `lat_max`, `lon_min`, `lon_max` | Output geographic bounds in decimal degrees |
| `obs_*_col`, `aero_*_col`, `pixel_*_col` | Latitude, longitude and ellipsoidal-height columns for each operator |
| `obs_filter`, `aero_filter`, `pixel_filter` | Per-operator [spectral kernels](kernels.md) |
| `si_no_terr`, `si_no_aero`, `sigma_file` | Project-level variance grouping and variance initialization file. Use `"Si"` for a table with the `Proyecto` column |
| `vce_options` | `sigma_mu2_init`, `max_iter`, `tol`, `num_trace_samples`, and `seed` |
| `lc_options` | `coarse_exponents`, `coarse_samples`, and `fine_samples` for the L-curve search |
| `synthesis_options` | Degree bands and reference model settings for Restore |
| `restore_tolerance`, `restore_max_iter` | Iteration tolerance in metres and maximum Restore iterations |
| `restore`, `qgeoid`, `zero_degree` | Request restoration, GeoTIFF generation and the zero-degree correction |
| `zero_degree_options` | Potentials `w0` and `u0` in m²/s² |
| `qgeoid_crs_epsg` | Geographic CRS of the Compute GeoTIFFs. The pixel coordinates must already be in this CRS. Omitting the option preserves the original raster CRS settings |
| `diagnostics` | Enable Compute-stage maps and parameter significance reports |
| `tam_bloque`, `kernel_block`, `legacy` | Observation block size, synthesis block size and optional materialized pixel matrix |
| `force_mode`, `force_steps` | Controls pipeline reuse. A fresh public API run starts in a new workspace. |

The cases `1VCE` and `1VCE_LC` initialize variances with ones. `SigmasVCE` and `SigmasVCE_LC` use project variance initialization where project grouping is enabled. The `_LC` suffix adds L-curve regularization. Existing case names remain valid inputs, and new products use the VCE names.

When the zero-degree correction is enabled, the workflow keeps the uncorrected height-anomaly raster beside the final product. The local map reads the final raster.

For a raw terrestrial input, replace its residual mapping with options including `ruta_datos_iniciales`, `col_lat`, `col_lon`, `col_h`, `col_valor`, `observation_kind`, the three harmonic files, and `Ruta_ERTM2160`. For airborne input, use `input_file` and optionally specify filtering and distance subsampling. Set `observation_kind="gravity"` for observed gravity or `"gravity_disturbance"` for a disturbance. Preparation uses independent working copies of the raw tables.

### Results and interpretation

| Relative output | Contents |
| --- | --- |
| `configuration.json` | Observation settings and effective pipeline arguments |
| `6_Resultados/f720/COMMON/` | Shared design matrices, parameter estimates, variance histories, and covariance products |
| `6_Resultados/f720/1VCE/Qgeoide_Gravimetrico_f720.tif` | Final gravimetric height anomaly in metres for VCE |
| `6_Resultados/f720/1VCE_LC/Qgeoide_Gravimetrico_f720.tif` | Final gravimetric height anomaly in metres for VCE and L-curve regularization |
| `Potencial_Perturbador_f720.tif` in each case directory | Residual disturbing potential in m²/s² |
| `Std_f720.tif` in each case directory | Propagated height-anomaly standard deviation in metres |

Replace `720` with the degree used in your run. The SRBF maximum degree sets the expansion bandwidth and affects the Reuter centre count. It is independent of the output pixel size and the harmonic synthesis bands of the reference models.

Missing input files raise `FileNotFoundError`. Unknown model roles raise `ValueError`. If the Compute subprocess exits unsuccessfully, the caller receives `subprocess.CalledProcessError`. Inspect the failing stage's message and the run directory before using partial outputs.
