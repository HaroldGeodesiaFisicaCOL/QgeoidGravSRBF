"""Spectral weights for the SRBF Legendre expansion."""

import numpy as np


def spectral_weights(max_degree, kernel="Shannon", *, xp=np):
    """Evaluate the coefficients B_n on degrees zero through max_degree.

    Parameters
    ----------
    max_degree : int
        Inclusive upper degree of the finite Legendre expansion.
    kernel : str, optional
        Kernel name with optional comma-separated parameters following
        a colon. See the kernel reference for the accepted forms.
    xp : module, optional
        NumPy or CuPy array namespace.

    Returns
    -------
    ndarray
        Float64 weights ordered by degree, with shape (max_degree + 1,).

    Raises
    ------
    ValueError
        If the kernel name, arguments or degree limits are invalid.

    Examples
    --------
    >>> spectral_weights(4, "shannon-bandpass:1,3")
    array([0., 1., 1., 1., 0.])
    """
    if isinstance(max_degree, bool) or not isinstance(max_degree, (int, np.integer)) or max_degree < 0:
        raise ValueError("max_degree must be a nonnegative integer")

    name, separator, arguments = kernel.strip().lower().partition(":")
    parameters = arguments.split(",") if separator else []
    parameter_counts = {
        "shannon": 0,
        "none": 0,
        "cup": 0,
        "cubic-polynomial": 0,
        "shannon-bandpass": 2,
        "blackman-lowpass": 2,
        "blackman-bandpass": 4,
        "poisson-multipole": 2,
        "abel-poisson": 1,
        "abel-poisson-truncated": 2,
    }
    if name not in parameter_counts or len(parameters) != parameter_counts[name]:
        raise ValueError(f"Invalid spectral kernel or parameter count: {kernel!r}")

    degree = xp.arange(max_degree + 1, dtype=xp.float64)

    def band(start, end):
        if not 0 <= start <= end <= max_degree:
            raise ValueError(f"Degree band must lie within [0, {max_degree}]")

    def cubic(x):
        return ((1 - x)**2) * (1 + 2*x)

    def blackman(x):
        x = xp.clip(x, 0.0, 1.0)
        return (21/50 + xp.cos(xp.pi*x)/2 + 2*xp.cos(2*xp.pi*x)/25)**2

    if name in {"shannon", "none"}:
        return xp.ones_like(degree)
    if name == "cup":
        return cubic(degree / (max_degree + 1))
    if name == "cubic-polynomial":
        return cubic(degree / max_degree) if max_degree else xp.ones_like(degree)
    if name == "shannon-bandpass":
        start, stop = map(int, parameters)
        band(start, stop)
        return ((degree >= start) & (degree <= stop)).astype(xp.float64)
    if name == "blackman-lowpass":
        start, stop = map(int, parameters)
        band(start, stop)
        if start == stop:
            raise ValueError("Blackman transition must have positive width")
        return xp.where(degree >= stop, 0.0, blackman((degree - start) / (stop - start)))
    if name == "blackman-bandpass":
        start, stop, rise, fall = map(int, parameters)
        band(start, stop)
        if rise <= 0 or fall <= 0:
            raise ValueError("Blackman transitions must have positive widths")
        band(start - rise, stop + fall)
        weights = xp.where(
            degree < start,
            1 - blackman((start - degree) / rise),
            blackman((degree - stop) / fall),
        )
        return xp.where((degree <= start - rise) | (degree >= stop + fall), 0.0, weights)
    if name == "poisson-multipole":
        shape, order = float(parameters[0]), int(parameters[1])
        if not np.isfinite(shape) or shape <= 0 or order < 0:
            raise ValueError("Poisson multipole requires a > 0 and a nonnegative order")
        scaled = shape * degree
        if order == 0:
            return xp.exp(-scaled)
        positive = xp.where(scaled > 0, scaled, 1.0)
        return xp.where(degree > 0, xp.exp(order * xp.log(positive) - scaled), 0.0)

    depth = float(parameters[0])
    if not np.isfinite(depth) or depth <= 0:
        raise ValueError("Abel–Poisson requires p > 0")
    weights = xp.exp(-depth * degree)
    if name == "abel-poisson-truncated":
        cutoff = int(parameters[1])
        band(0, cutoff)
        return xp.where(degree <= cutoff, weights, 0.0)
    return weights
