# QgeoidGravSRBF

QgeoidGravSRBF models regional gravity fields and gravimetric quasigeoids using spherical radial basis functions. Its Python API covers background model preparation, gravity reduction, variance component estimation, optional L-curve regularization, and restoration.

## Install

```bash
python -m pip install --pre QgeoidGravSRBF
```

The current release candidate provides Python dependencies through pip. The complete modeling workflow requires system GMT, MATLAB with GrafLab, a compatible NVIDIA GPU and driver, and the regional observations and model inputs.

## Example

```python
from qgeoidgravsrbf import spectral_weights

weights = spectral_weights(8, "shannon-bandpass:3,6")
```

See the [documentation](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/index.md) for the workflow API and the [Colorado example](https://github.com/HaroldGeodesiaFisicaCOL/QgeoidGravSRBF/blob/HEAD/docs/colorado.md) for the current numerical validation status.
