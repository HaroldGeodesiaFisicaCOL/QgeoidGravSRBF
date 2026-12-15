"""Radial SRBF design operators in SI units."""

import numpy as np

from .kernels import spectral_weights


def _radial_terms(n, weights, functional):
    """Return the radial denominator offset and signed spectral factors."""
    orders = {"T": 0, "gravity_disturbance": 1, "Trr": 2, "Trrr": 3}
    if functional not in orders:
        raise ValueError(f"functional must be one of {tuple(orders)}")
    order = orders[functional]
    base = 2*n + 1
    for k in range(1, order + 1):
        base = base * (n + k)
    if order == 3:
        base = -base
    return order + 1, base * weights


def design_matrix(observations, centers, nmax, *, functional, kernel="Shannon",
                  block_size=256):
    """Evaluate a dense SRBF design matrix on the CPU.

    Parameters
    ----------
    observations : array_like, shape (m, 3)
        Geodetic latitude and longitude in degrees, ellipsoidal height in metres.
    centers : array_like, shape (k, 2)
        Centre latitude and longitude in degrees.
    nmax : int
        Inclusive maximum degree.
    functional : {'T', 'gravity_disturbance', 'Trr', 'Trrr'}
        Potential, negative first radial derivative, second or third derivative.
    kernel : str, optional
        Spectral filter accepted by spectral_weights.
    block_size : int, optional
        Maximum observation rows per working block.

    Returns
    -------
    numpy.ndarray, shape (m, k)
        Float64 operator. With potential coefficients in m²/s² the respective
        predictions are in m²/s², m/s², 1/s² and 1/(m s²).
    """
    if (isinstance(block_size, bool) or not isinstance(block_size, (int, np.integer))
            or block_size <= 0):
        raise ValueError("block_size must be a positive integer")
    obs = np.asarray(observations, dtype=float)
    grid = np.asarray(centers, dtype=float)
    for points, width in ((obs, 3), (grid, 2)):
        if (points.ndim != 2 or points.shape[1] != width or not len(points)
                or not np.isfinite(points).all() or np.any(abs(points[:, 0]) > 90)):
            raise ValueError(f"Expected nonempty finite rows of width {width} with latitude in [-90, 90]")
    weights = spectral_weights(nmax, kernel)
    n = np.arange(len(weights), dtype=float)
    offset, factors = _radial_terms(n, weights, functional)
    a, b = 6378137.0, 6356752.314140356
    lat, lon = np.radians(obs[:, :2]).T
    radius = a*b / np.hypot(a*np.sin(lat), b*np.cos(lat)) + obs[:, 2]
    if np.any(radius <= 0):
        raise ValueError("Evaluation radii must be positive")
    glat, glon = np.radians(grid).T
    glat = np.arctan((b/a)**2 * np.tan(glat))
    lat = np.arctan((b/a)**2 * np.tan(lat))
    result = np.empty((len(obs), len(grid)))
    for start in range(0, len(obs), block_size):
        rows = slice(start, start + block_size)
        phi = lat[rows, None]
        x = (np.sin(phi)*np.sin(glat) + np.cos(phi)*np.cos(glat)
             * np.cos(lon[rows, None] - glon))
        r = radius[rows, None]
        coeff = factors * (a/r)**(n+1) / r**(offset-1)
        result[rows] = np.polynomial.legendre.legval(
            x.clip(-1, 1), coeff.T[:, :, None], tensor=False
        ) / (4*np.pi)
    return result
