# Installation

Install the published release candidate with Python 3.10 or newer.

```console
python -m pip install --upgrade --pre QgeoidGravSRBF
```

The bundled Colorado and Italy observations and radial design matrices require 0.1.0rc3 or later. To install directly from this checkout, run the following command from the repository root.

```console
python -m pip install .
```

The installation includes the Python dependencies for the modeling workflow. On supported x86-64 platforms it also installs CuPy and the CUDA 12 runtime packages.

```python
from qgeoidgravsrbf import spectral_weights

weights = spectral_weights(8, "shannon-bandpass:3,6")
```

The complete modeling workflow requires system GMT, a compatible NVIDIA GPU and driver, and MATLAB with a separate directory containing `GrafLab.m`. Supply a different MATLAB executable path through the stage's synthesis options when needed. Report generation uses Matplotlib and works without a system LaTeX installation.

To regenerate the dataset maps and histograms, run `python -m examples.document_datasets` from the checkout with PyGMT, GMT coastline data, Ghostscript, LaTeX and dvipng installed. Reading the tables and viewing the published figures require none of these external programs.

To build and inspect the distribution for PyPI, run the following commands from the checkout.

```console
python -m pip install build twine
python -m build
python -m twine check dist/*
```

Install the wheel in a clean environment and run `python -c "import qgeoidgravsrbf"` outside the checkout. See the [Colorado tutorial](colorado.md) for regional data, model requirements, and validation results.
