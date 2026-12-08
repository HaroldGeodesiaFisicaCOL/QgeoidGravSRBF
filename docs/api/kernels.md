# Spectral kernels

## `spectral_weights(max_degree, kernel="Shannon", *, xp=numpy)`

Return a sequence of (B_n) coefficients from degree zero through `max_degree`, inclusive. The output is a float64 array of shape `(max_degree + 1,)`. Use `xp=cupy` to receive a GPU array. The gravity and potential operators apply their respective degree factors and radial continuation separately.

![Degree response of five supported SRBF kernels](../Imagenes/spectral-kernels.png)

The figure shows raw spectral coefficients on degrees 0–450. The legacy CuP uses 451 as its denominator on this interval.

| Kernel specification | Parameters and support |
| --- | --- |
| `Shannon` | Unit weights over the entire modeled degree interval |
| `shannon-bandpass:150,250` | Inclusive lower and upper band limits |
| `CuP` | Colorado cubic polynomial with denominator `max_degree + 1` |
| `cubic-polynomial` | Article's cubic polynomial with denominator `max_degree`. Its value at the last degree is zero for positive maximum degree |
| `blackman-lowpass:250,450` | Start and end of the taper. The article's Type II example uses `200,400` |
| `blackman-bandpass:150,250,110,110` | Start and end of the unit plateau, then lower and upper transition widths |
| `poisson-multipole:0.08,16` | Positive shape parameter and nonnegative integer order |
| `abel-poisson:0.009` | Positive depth parameter. The returned array evaluates the infinite kernel's coefficients over a finite degree range |
| `abel-poisson-truncated:0.009,250` | Positive depth and inclusive cutoff degree |

The degree bounds and any Blackman transitions must fit inside the modeled interval. Invalid names or parameter values raise `ValueError`. The Colorado settings are `obs_filter="Shannon"`, `aero_filter="CuP"`, and `pixel_filter="CuP"`. The pixel filter is shared by potential evaluation and covariance propagation.

```python
from qgeoidgravsrbf import spectral_weights

weights = spectral_weights(6, "shannon-bandpass:2,4")
assert weights.tolist() == [0, 0, 1, 1, 1, 0, 0]
```

The kernel definitions are based on equations 35–42 of Bentel, Schmidt and Gerlach (2013). For Blackman, the printed cosine signs in equations 37–38 give the opposite endpoint values from the transitions described in the text and shown in Figure 1. The implementation follows the continuous transitions in Figure 1. The Poisson multipole returns the coefficients from equation 40 without peak normalization. [Different radial basis functions and their applicability for regional gravity field representation on the sphere](https://doi.org/10.1007/s13137-012-0046-1)
