# Colorado validation examples

## Run the public workflow at degree 720

Prepare the Colorado models and both residual observation tables in a local checkout. The runner expects the folder layout produced by `main.py`, including `dependencies/Graflab/GrafLab.m`. The run folder you pass as the second argument can be anywhere writable.

```console
python examples/run_colorado_model.py PATH_TO_PREPARED_COLORADO runs --degree 720
```

The example calls `modelar_cuasigeoide` and prints the final paths for `1VCE` and `1VCE_LC`. It uses the one-arc-minute grid, the Colorado bounds and a 1.1-degree Reuter buffer. It also recomputes the pixel Restore expansions from the prepared background models. The [published comparison](../docs/colorado.md#full-area-comparison-at-srbf-degree-720) reused identical expansions in both runs to isolate the SRBF adjustment and restoration.

Run the script by absolute path from outside the checkout to exercise a pip-installed package in an isolated environment.

## Inspect the reduced comparison

The [reduced comparison report](../docs/reference/colorado-reduced-package-comparison.json) contains 18 artifact checks for `1VCE` and `1VCE_LC`. The [Colorado tutorial](../docs/colorado.md#published-wheel-validation) describes the input subsets and the reduced Restore bands.

```console
python -m json.tool docs/reference/colorado-reduced-package-comparison.json
```

## Compare the full model with the published wheel

Run `main.py` in an isolated copy of the checkout and keep its complete outputs. The comparison requires the two final GeoTIFFs under `modules/Compute_module/6_Resultados/f2190/`, the original run's residual tables and background models, and the [external modeling dependencies](../docs/installation.md).

In PowerShell, set the path to the completed local run and use a separate environment outside the checkout. Replace `C:/path/to/completed-colorado-run` with the directory containing that run's `main.py`.

```powershell
$repo = (Get-Location).Path
$mainRun = 'C:/path/to/completed-colorado-run'
$validation = Join-Path $env:TEMP 'qgeoid-wheel-validation'
New-Item -ItemType Directory -Force $validation | Out-Null
Set-Location $validation
py -m venv .venv
& ./.venv/Scripts/python.exe -m pip install QgeoidGravSRBF==0.1.0rc1
& ./.venv/Scripts/python.exe "$repo/examples/compare_colorado_install.py" $mainRun "$validation/runs" --degree 2190
```

Run this block starting from the repository root. The script prints the path to `comparison.json` in the installed package's run directory. The report contains array shapes, maximum absolute differences, and checks at absolute tolerance `1e-10` and relative tolerance `1e-8`. For the GeoTIFFs, it also compares the CRS and affine transform. A failed check exits with a nonzero status.

## Collect numerical checkpoints

From the repository root, sample the outputs of an isolated run for later inspection.

```console
python examples/collect_colorado_checkpoints.py PATH_TO_ISOLATED_RUN checkpoints.json --source .
```
