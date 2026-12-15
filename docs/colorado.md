# Colorado example

[View Colorado sample records, coverage maps and histograms](datasets/colorado.md).

## Bundled observations

Starting with 0.1.0rc3, both input tables ship with the package. The paths point to the same TSV inputs used by the repository's main script. Accessing a path does not load the table into memory. Treat the installed files as read-only.

```python
from qgeoidgravsrbf import Data
import pandas as pd

for path in (Data.Colorado.terrestrial, Data.Colorado.airborne):
    print(pd.read_csv(path, sep="\t", nrows=3))

terrestrial, airborne = Data.Colorado.observation_options()
```

| Table | Rows | Latitude, longitude (degrees) | Ellipsoidal height (m) | Observed gravity (mGal) |
| --- | ---: | --- | --- | --- |
| Ground | 58,138 | `latitude_deg`, `longitude_deg` | `h` | `gravity_mGal` |
| GRAV-D MS05, 1 Hz | 283,716 | `lat(deg)`, `lon(deg)` | `h(m)` | `g(mGal)` |

Source and research context: [NOAA National Geodetic Survey, Colorado 1 cm Geoid Experiment](https://www.ngs.noaa.gov/GEOID/research/co-cm-experiment/). The project tables use the column layout shown above. In particular, use the ground column `h` instead of `height_m`.

Each call returns independent [Remove settings](api/observations.md) with `observation_kind="gravity"`, airborne filtering by block and line, and 1,000 m subsampling. Remove subtracts normal gravity once. Do not pass these inputs as `residual_path`.

To run the [workflow](api/workflow.md) from observed gravity, supply a root with the external model files and GrafLab in the example directory layout. The example adds the model paths to both dictionaries. Ground processing also needs `dV_ELL_Earth2014_plusGRS80.gfc` and `Perturbaciones_Gravedad_ERTM_2160.tif` alongside the corresponding airborne coefficients and height-anomaly grid.

```console
python examples/run_colorado_model.py . runs/colorado --degree 720 --bundled
```

Omit `--bundled` to reuse prepared residuals. The published degree-720 comparison below used prepared inputs.

## Reference maps and checkpoints

![Colorado quasigeoid](Imagenes/QgeoidCOLO2026.png)
![Colorado quasigeoid standard deviation](Imagenes/QgeoidCOLO2026_STD.png)

Archived Colorado height-anomaly and standard-deviation maps. The checkpoint collector uses numerical arrays and GeoTIFF georeferencing.

From the repository root, with the [modeling dependencies](installation.md) available:

```console
python main.py
```

The example retrieves XGM2019, Earth2014, ERTM2160, SRTM and EGM96 inputs and calls the terrestrial and airborne Remove stages. The SRBF calculation covers approximately 36°–39° N and 109°–103° W. The current `main.py` uses a one-arc-minute grid, SRBF degree 2190, and a 1.1° Reuter-grid buffer. The cases are `1VCE` with unit initial variances and `1VCE_LC` with the same initialization and L-curve optimization.

## Numerical checkpoints

The [input-grid snapshot](reference/colorado-input-grids.json) records the original observation hashes and samples from the SRTM, ERTM2160, and EGM96 GeoTIFFs produced by the legacy run. The [observation samples](reference/colorado-observation-samples.json) record pointwise normal-gravity subtraction from the original terrestrial and airborne routines. These references cover input grids and conversion to disturbances. The full reference also requires the residual disturbances, both adjustment cases, and the restored products.

The current EGM96 wrapper was checked against the original GrafLab run using the same EGM96 coefficients and the same Earth2014 terrain model. The CRS, affine transform, and all 219,697 GeoTIFF pixel values matched exactly.

## Published wheel validation

The [reduced comparison report](reference/colorado-reduced-package-comparison.json) records 18 numerical artifacts compared between the checkout and `QgeoidGravSRBF==0.1.0rc1` installed from PyPI. The maximum absolute difference was zero across the compared arrays. For both `1VCE` and `1VCE_LC`, the quasigeoid, disturbing-potential, and standard-deviation GeoTIFFs matched pixel for pixel and had the same CRS and affine transform.

The diagnostic used a 4 × 4 grid at three arc minutes and SRBF degree 2190. The two adjustment groups were disjoint subsets of 98 and 97 terrestrial residuals, with the second subset exercising the airborne branch. The prepared Restore syntheses used upper degrees 10, 10, and 20. The [diagnostic report](reference/colorado-reduced-package-comparison.json) contains the bounds and the list of artifacts.

## Full-area comparison at SRBF degree 720

The [degree-720 comparison](reference/colorado-n720-comparison.json) covers the full Colorado grid of 65,341 pixels at one arc minute. Both the checkout and the published `0.1.0rc1` wheel used the same prepared terrestrial and airborne residuals and the same Restore expansions. The SRBF system used 549 centres. The maximum absolute difference was zero across 22 numerical artifacts, including both final quasigeoids and their uncertainty rasters. GeoTIFF georeferencing also matched.

The degree-720 run keeps the original Remove and Restore bands and the original pixel grid. Its smaller SRBF system completed the L-curve search after the degree-2190 run encountered a memory allocation failure. Optional diagnostic maps were disabled during this comparison.

## Full Colorado regression at SRBF degree 2190

**Status: pending.** The original run produced terrestrial residuals and 30,302 airborne residuals. The full comparison requires the Restore expansions for 65,341 pixels, followed by both adjustment cases and their final products. The archived maps above illustrate the Colorado experiment.

After `main.py` writes both final GeoTIFFs, run the [comparison example](../examples/README.md#compare-the-full-model-with-the-published-wheel). It feeds the same residual tables and background models to the installed API so the comparison measures the adjustment and restoration. Report the installed version, tolerance, maximum differences, and georeferencing checks from its JSON output when the full run is available.

Run the original analysis in an isolated copy with the original gravity files. The original preprocessing rewrites its input tables, so an independent repeat starts from untouched observations. Record the runtime versions, input hashes, and original case names along with the checkpoints.

```console
python examples/collect_colorado_checkpoints.py PATH_TO_ISOLATED_RUN checkpoints.json --source .
```

The collector records sampled residuals, Reuter centers, matrices, parameters, covariances, variance histories, restored heights, and raster georeferencing whenever the corresponding artifacts exist. Check that both cases produced results before using the output for a full numerical regression. Check matrices and values with tolerances appropriate to the backend and data type. Check row correspondence, shape, raster orientation and CRS independently.
