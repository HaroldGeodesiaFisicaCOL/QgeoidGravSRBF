# QgeoidGravSRBF

**Regional gravimetric quasigeoid modeling with spherical radial basis functions.**

QgeoidGravSRBF fits terrestrial and airborne gravity disturbances on a regional Reuter grid. It restores the reference gravity field and delivers the gravimetric height anomaly, residual disturbing potential and propagated standard deviation as GeoTIFFs. Use the Python API to run the whole workflow or call individual stages for research and numerical validation.

| Stage | What it does |
| --- | --- |
| **Remove** | Converts observed gravity to disturbances when requested, removes the configured global and topographic signals, and writes the residual observations. |
| **Compute** | Builds the design matrices, estimates SRBF coefficients and variance components, and optionally selects Tikhonov regularization by the L-curve. |
| **Restore** | Evaluates the residual potential, restores the reference contributions, iterates the height anomaly and propagates coefficient uncertainty. |

## Installation

```bash
python -m pip install --pre QgeoidGravSRBF
```

The package requires Python 3.10 or later. The full workflow uses system GMT, MATLAB with GrafLab, external background models and a compatible NVIDIA GPU and driver. See the [installation guide](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/installation.md).

## Explore Italian observations offline

Build [radial design matrices](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/api/design_matrix.md) for potential, gravity disturbances, `Trr` and `Trrr`. The Italian GOCE example uses `Trr`. Explore [Italian samples](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/datasets/italy.md) and [Colorado samples](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/datasets/colorado.md) with coverage maps and histograms.

Access six [Italy datasets](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/italy.md) through `Data.Italy`. The terrestrial and airborne tables already contain gravity disturbances in mGal.

```python
import pandas as pd
from qgeoidgravsrbf import Data

ground = pd.read_csv(Data.Italy.terrestrial, sep="\t")
flight = pd.read_csv(Data.Italy.airborne, sep="\t")
print(ground.head(), flight.head())
```

## Explore Colorado gravity offline

The package includes 58,138 terrestrial and 283,716 airborne observations from the [NOAA NGS Colorado experiment](https://www.ngs.noaa.gov/GEOID/research/co-cm-experiment/). Reading the tables requires no modeling software.

```python
import pandas as pd
import qgeoidgravsrbf as QgeoidGravSRBF

colorado = QgeoidGravSRBF.Data.Colorado
ground = pd.read_csv(colorado.terrestrial, sep="\t")
flight = pd.read_csv(colorado.airborne, sep="\t")
print(ground["gravity_mGal"].describe(), flight["g(mGal)"].describe())
```

These are observed gravity values in mGal. Use [the Colorado tutorial](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/colorado.md) to run Remove before fitting the model.

## Run a regional model

`modelar_cuasigeoide(...)` accepts raw gravity observations or prepared residuals. This example starts with residual TSVs and prepared background grids. Replace the paths and column names with those for your project.

```python
from qgeoidgravsrbf import modelar_cuasigeoide

run = modelar_cuasigeoide(
    workspace="runs",
    models={
        "srtm": "models/SRTM.tif",
        "egm96": "models/EGM96.tif",
        "ggm": "models/XGM2019.gfc",
        "topography": "models/Earth2014.gfc",
        "ertm_height": "models/ERTM2160_height.tif",
    },
    graflab_path="external/GrafLab",
    terrestrial={"residual_path": "observations/terrestrial.tsv"},
    airborne={"residual_path": "observations/airborne.tsv"},
    compute={
        "freqs": [720],
        "resol": 1,
        "apertura": 1.1,
        "lat_min": 35.99166666666667,
        "lat_max": 39.00833333333333,
        "lon_min": -109.00833333333334,
        "lon_max": -102.99166666666666,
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
print(run / "6_Resultados" / "f720")
```

The function returns the run directory. It contains the configuration, matrices, estimated parameters, covariance products, and results for each case. See the [API reference](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/api/workflow.md) for raw observation inputs, harmonic synthesis bands, units and output filenames.

## Mathematical model

Each observation group is fitted with an SRBF design matrix using its own spectral coefficients and variance weight. The fitted coefficients are evaluated on the pixel grid with the potential operator. The Restore stage adds the global and topographic potentials and uses the iterative Bruns relation to convert them to height anomaly. The [mathematical method](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/method.md) gives the implemented equations, sign conventions, regularization and covariance propagation.

## Colorado validation

| Configuration | Numerical comparison |
| --- | --- |
| Full-area SRBF degree 720 | 65,341 pixels at one arc minute and 549 SRBF centres. The checkout and the published `0.1.0rc1` wheel matched exactly on 22 artifacts for `1VCE` and `1VCE_LC`, including the GeoTIFF georeferencing. Both runs used the same prepared residuals and Restore terms. |
| Reduced diagnostic at SRBF degree 2190 | 18 matching artifacts on a 4 × 4 grid with reduced inputs and harmonic bands. |
| Full-area SRBF degree 2190 | The full comparison remains pending. |

These results measure reproducibility across the checkout and installed package. See the [Colorado tutorial and verification reports](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/colorado.md).

## Documentation and support

- [Documentation index](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/index.md)
- [Runnable examples](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/examples/README.md)
- [Source and citation information](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF)
- [Issue tracker](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/issues)

Released under the BSD 3-Clause license.
