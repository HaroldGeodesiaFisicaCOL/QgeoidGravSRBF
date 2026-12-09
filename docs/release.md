# Publish a release

Build from a clean checkout of the intended revision. In a fresh build environment, run:

```bash
python -m pip install build twine
python -m build
python -m twine check --strict dist/*
```

Install the wheel in a separate environment and run `python -m pip check`. Run the import check from outside the checkout.

```bash
python -c "from qgeoidgravsrbf import spectral_weights; print(spectral_weights(8, 'shannon-bandpass:3,6'))"
```

When authorized to make this version public, upload the verified artifacts with a PyPI account authorized to publish the project. For this release candidate, use exactly these two artifacts.

```bash
python -m twine upload dist/qgeoidgravsrbf-0.1.0rc2-py3-none-any.whl dist/qgeoidgravsrbf-0.1.0rc2.tar.gz
```

After the upload, check the project page and install the exact uploaded release using `python -m pip install QgeoidGravSRBF==0.1.0rc2`. The published `0.1.0rc1` remains the wheel used in the [Colorado degree-720 comparison](colorado.md#full-area-comparison-at-srbf-degree-720). The full-area degree-2190 regression remains pending.
