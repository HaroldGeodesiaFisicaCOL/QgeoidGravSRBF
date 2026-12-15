# Radial design matrices

Use `design_matrix(observations, centers, nmax, *, functional, kernel="Shannon", block_size=256)` for a dense NumPy matrix. Use [build_design_matrix](compute.md) for blockwise CUDA output to a NumPy file. Both use the same [spectral weights](kernels.md) and degree factors.

## From potential to observations

For fixed angular separation $\theta_{ij}$, let $q_n(r)=(a/r)^{n+1}$. Each outward radial derivative adds one inverse length and reverses the sign.

$$
\frac{d^p q_n}{dr^p}=(-1)^p\frac{q_n(r)}{r^p}
\prod_{k=1}^{p}(n+k).
$$

The empty product is one. The first derivative changes sign once more for the gravity disturbance convention $\delta g=-T_r$. For the [geometry of the regional model](../method.md#2-construct-the-srbf-operators), the matrix for functional $F$ is

$$
A^F_{ij}=\frac{1}{4\pi}\sum_{n=0}^{N}(2n+1)B_n
q_n(r_i)P_n(\cos\theta_{ij})\,M_F(n,r_i).
$$

| `functional` | Multiplier $M_F(n,r)$ | Unit of the prediction $A^F d$ |
| --- | --- | --- |
| `T` | $1$ | m²/s² |
| `gravity_disturbance` | $(n+1)/r$ | m/s² |
| `Trr` | $(n+1)(n+2)/r^2$ | s⁻² |
| `Trrr` | $-(n+1)(n+2)(n+3)/r^3$ | m⁻¹ s⁻² |

The coefficients $d$ have units m²/s². The matrix entries alone have units m⁻ᵖ. The filter $B_n$ remains fixed during differentiation. A filter controls the degree weighting independently of the observable.

[Liu, Schmidt, Pail & Willberg (2020), Table 1](https://doi.org/10.3390/rs12101617) describes the adapted functions through the second derivative. The third derivative here follows by differentiating the second derivative once more. It is an additional operator. The Italian GOCE table contains only the second derivative.

## Example with Italian GOCE positions

```python
import pandas as pd
from qgeoidgravsrbf import Data, design_matrix

df = pd.read_csv(Data.Italy.goce, sep="\t")
observations = df[["Lat", "Lon", "h"]].to_numpy()
centers = df.iloc[[0, 1200, 3200]][["Lat", "Lon"]].to_numpy()
A = design_matrix(observations, centers, 720, functional="Trr", kernel="CuP")
assert A.shape == (4936, 3)
gradient_si = df["second-order radial derivatives of the disturbing potential(E)"].to_numpy() * 1e-9
```

Columns must be ordered **latitude, longitude, height** even when the input file starts with longitude. Use decimal degrees and metres. The example treats `h` as ellipsoidal height for a numerical demonstration. Confirm the datum and the reduction of the supplied observable before estimation. The three sample centres illustrate the operator, not a fitted regional grid.

One Eötvös equals $10^{-9}\,\mathrm{s}^{-2}$. Converting units alone does not remove background signals. Do not apply the gravity pipeline's mGal conversion to these gradients. The two-group workflow still fits terrestrial and airborne disturbances only.

## GPU equivalent

```python
import numpy as np
from qgeoidgravsrbf.compute import build_design_matrix

pd.DataFrame(centers, columns=["Lat", "Lon"]).to_csv("centers.tsv", sep="\t", index=False)
path = build_design_matrix(
    Data.Italy.goce, "Lat", "Lon", "h", "centers.tsv", "Lat", "Lon",
    num_filas=720, para_pixeles=0, ruta_salida="goce_trr.npy",
    filtro="CuP", tam_bloque=512, functional="Trr",
)
gpu = np.load(path, mmap_mode="r")
print(np.linalg.norm(gpu - A) / np.linalg.norm(A))
```

An explicit `functional` overrides `para_pixeles`. Omitting it preserves the original choices 0 for gravity disturbance and 1 for potential. The CLI accepts `--functional`. Each output path is overwritten on reuse. CPU blocking limits intermediate arrays, while the full output still requires $8mk$ bytes for $m$ rows and $k$ centres.

## Numerical checks

The example above gave the following differences. For the second row, change both calls to `functional="Trrr"` and use a separate output path. The third derivative uses the same coordinates without treating GOCE measurements as third derivatives.

| Operator | Maximum absolute entry difference | Relative Frobenius norm |
| --- | ---: | ---: |
| `Trr` | 1.2674 × 10⁻²⁰ m⁻² | 3.2949 × 10⁻¹³ |
| `Trrr` | 2.8293 × 10⁻²⁵ m⁻³ | 5.0115 × 10⁻¹³ |

Run `python -m unittest discover -s tests` from the checkout. Tests cover the degree-zero solution, centred differences of the potential with Richardson extrapolation, a direct SciPy Legendre sum at degree 720 and CUDA agreement when available. The direct sum uses zero absolute tolerance so small third derivatives cannot pass simply by rounding them to zero. These checks assess numerical implementation, not the physical accuracy of a fitted field.
