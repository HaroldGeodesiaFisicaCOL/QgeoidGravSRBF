# Colorado example

![Colorado quasigeoid](Imagenes/QgeoidCOLO2026.png)
![Colorado quasigeoid standard deviation](Imagenes/QgeoidCOLO2026_STD.png)

Archived Colorado height-anomaly and standard-deviation maps. The checkpoint collector uses numerical arrays and GeoTIFF georeferencing.

From the repository root, with the [modeling dependencies](installation.md) available:

```console
python main.py
```

The example retrieves XGM2019, Earth2014, ERTM2160, SRTM and EGM96 inputs and calls the terrestrial and airborne Remove stages. The SRBF calculation covers approximately 36°–39° N and 109°–103° W. The output uses an arc-minute grid, degree 3600 and a 1.1° Reuter-grid buffer. The two estimation cases are VCE with unit initial variances and the same VCE initialization with L-curve optimization.

## Numerical checkpoints

The [input-grid snapshot](reference/colorado-input-grids.json) records the original observation hashes and samples from the SRTM, ERTM2160, and EGM96 GeoTIFFs produced by the legacy run. The [observation samples](reference/colorado-observation-samples.json) record pointwise normal-gravity subtraction from the original terrestrial and airborne routines. These references cover input grids and conversion to disturbances. The full reference also requires the residual disturbances, both adjustment cases, and the restored products.

The current EGM96 wrapper was checked against the original GrafLab run using the same EGM96 coefficients and the same Earth2014 terrain model. The CRS, affine transform, and all 219,697 GeoTIFF pixel values matched exactly.

Run the original analysis in an isolated copy with the original gravity files. The original preprocessing rewrites its input tables, so an independent repeat starts from untouched observations. Record the runtime versions, input hashes, and original case names along with the checkpoints.

```console
python examples/collect_colorado_checkpoints.py PATH_TO_ISOLATED_RUN checkpoints.json --source .
```

The collector records sampled residuals, Reuter centers, matrices, parameters, covariances, variance histories, restored heights, and raster georeferencing whenever the corresponding artifacts exist. Check that both cases produced results before using the output for a full numerical regression. Check matrices and values with tolerances appropriate to the backend and data type. Check row correspondence, shape, raster orientation and CRS independently.
