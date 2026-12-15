# SRBF computation

See the [mathematical method](../method.md) for the geographic and radial operators, the VCE normal system, the L-curve criterion, and height-anomaly restoration.

Import stage functions from `qgeoidgravsrbf.compute`. Model geometry and units must be consistent across stages.

| Function | Parameters and result |
| --- | --- |
| `generate_reuter_grid(n_max)` | Maximum modeled degree. Returns global candidate centres in a DataFrame with latitude and longitude in degrees |
| `build_design_matrix(...)` | Observation and centre TSVs, column names, maximum degree, observable selector, GPU block size and [spectral weights](kernels.md). Writes a float64 NumPy matrix and returns its path |
| `estimate_variance_components(...)` | Lists of design matrices and observation vectors, prior mean, initial variance components and iteration settings. Returns the coefficients, normal matrix, final components, regularization ratio and diagnostic histories |
| `restore_height_anomaly(df, tolerancia, max_iter)` | Pixel table with coordinates, height, residual and reference potentials and the ERTM height correction. Returns a copy with the iterative height anomaly in metres |

## Evaluate the design matrix

See [radial design matrices](design_matrix.md) for the NumPy API and the CUDA `functional` keyword, including `Trr` and `Trrr`.

For a perturbation-of-gravity observation, set `para_pixeles=0`. For potential evaluation, set it to `1`. Rows follow the source TSV order and columns follow the centre TSV order. The maximum degree is inclusive. The observation fit uses disturbances converted from mGal to m/s², and the pixel potential is in m²/s².

```python
from qgeoidgravsrbf.compute import build_design_matrix

matrix_path = build_design_matrix(
    ruta_puntos="residuals.tsv",
    col_lat="latitude_deg",
    col_lon="longitude_deg",
    col_alt="h",
    ruta_malla="centres.tsv",
    col_lat_malla="Latitud",
    col_lon_malla="Longitud",
    num_filas=3600,
    para_pixeles=0,
    ruta_salida="work/design.npy",
    filtro="Shannon",
    tam_bloque=500,
)
```

## Restore potential and propagate uncertainty

The regional estimate $B\hat{d}$ is combined with the synthesized global and topographic disturbing potentials. The iterative Bruns relation evaluates normal gravity at $h-\zeta$ and adds the ERTM height anomaly. Pixel uncertainty comes from the diagonal of $B C_d B^\mathsf{T}$, followed by a conversion from potential units to metres with normal gravity.

![Archived Colorado uncertainty field](../Imagenes/QgeoidCOLO2026_STD.png)
