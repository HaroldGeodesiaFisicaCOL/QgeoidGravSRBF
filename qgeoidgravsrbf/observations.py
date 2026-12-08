"""Prepare gravity observations while preserving their source files."""

from pathlib import Path

import numpy as np


def normal_gravity(
    latitude, height, *,
    a=6378137, b=6356752.3141, f=0.00335281068118, m=0.00344978600308,
    gamma_equator=978032.67715, gamma_pole=983218.63685,
):
    """Evaluate Colorado's normal-gravity formula in mGal."""
    phi = np.radians(latitude)
    cos_phi, sin_phi = np.cos(phi), np.sin(phi)
    gamma = (
        (a * gamma_equator * cos_phi**2 + b * gamma_pole * sin_phi**2)
        / np.sqrt(a**2 * cos_phi**2 + b**2 * sin_phi**2)
    )
    return gamma * (
        1 - ((2/a) * (1 + f + m - (2*f*sin_phi**2)) * height)
        + ((3/(a**2)) * (height**2))
    )


def prepare_observations(
    source, destination, *, kind, value_column, latitude_column, height_column,
    normal_gravity_options=None,
):
    """Write a working TSV containing gravity disturbances.

    Parameters
    ----------
    source, destination : str or pathlib.Path
        Input and output TSV paths. They must identify different files.
    kind : {'gravity', 'gravity_disturbance'}
        Input observable. Normal gravity is subtracted for 'gravity'.
    value_column, latitude_column, height_column : str
        Columns for the observable in mGal, geodetic latitude in degrees
        and ellipsoidal height in metres.
    normal_gravity_options : mapping, optional
        Reference constants accepted by `normal_gravity`.

    Returns
    -------
    pathlib.Path
        Working TSV path.
    """
    from shutil import copyfile

    import pandas as pd

    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve() or (
        destination.exists() and source.samefile(destination)
    ):
        raise ValueError("Observations require a distinct destination file")
    if kind not in {"gravity", "gravity_disturbance"}:
        raise ValueError("kind must be 'gravity' or 'gravity_disturbance'")
    frame = pd.read_csv(source, sep="\t")
    values = frame[[value_column, latitude_column, height_column]].to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Gravity, latitude and height must contain finite values")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if kind == "gravity_disturbance":
        copyfile(source, destination)
    else:
        observed, latitude, height = values.T
        frame[value_column] = observed - normal_gravity(
            latitude, height, **(normal_gravity_options or {})
        )
        frame.to_csv(destination, sep="\t", index=False)
    return destination
