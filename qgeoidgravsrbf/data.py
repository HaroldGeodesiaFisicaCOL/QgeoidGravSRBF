"""Offline observation tables distributed with QgeoidGravSRBF."""

from pathlib import Path


_observations = (Path(__file__).resolve().parents[1] / "modules"
                 / "Remove_module" / "Initial_observation")


class Colorado:
    """Observed gravity inputs for the Colorado experiment.

    Attributes
    ----------
    terrestrial : pathlib.Path
        Tab-separated ground observations. Use h for ellipsoidal height.
    airborne : pathlib.Path
        Tab-separated GRAV-D MS05 observations at 1 Hz.

    Notes
    -----
    Treat both files as read-only. Gravity is in mGal, before Remove.
    """

    terrestrial = _observations / "Colorado_gravity_data.txt"
    airborne = _observations / "GRAVD_ms05_median_debiased_1hz.txt"

    @classmethod
    def observation_options(cls):
        """Return fresh terrestrial and airborne settings for the Remove stage.

        Returns
        -------
        tuple of dict
            Source paths, column mappings and Colorado flight processing
            options. Add the model paths before calling the workflow.
        """
        ground = dict(
            ruta_datos_iniciales=cls.terrestrial, observation_kind="gravity",
            col_lat="latitude_deg", col_lon="longitude_deg", col_h="h",
            col_valor="gravity_mGal",
        )
        flight = dict(
            input_file=cls.airborne, observation_kind="gravity",
            col_lat="lat(deg)", col_lon="lon(deg)", col_h="h(m)",
            col_valor="g(mGal)", col_valor_filtrado="g(mGal)_filtrado",
            filter_data=True,
            filter_kwargs=dict(
                project_column="block", line_column="line", lat_column="lat(deg)",
                lon_column="lon(deg)", input_column="g(mGal)",
                output_column="g(mGal)_filtrado",
            ),
            subsampling=True,
            subsampling_kwargs=dict(
                sample_distance=1000, col_group="block", col_lat="lat(deg)",
                col_lon="lon(deg)", Num_line="line",
            ),
        )
        return ground, flight


class Italy:
    """Paths to six Italian TSV tables in their original units."""

    _root = _observations / "Italy"
    terrestrial = _root / "Italy_terrestrial_data.txt"
    airborne = _root / "Italy_airborne_data.txt"
    altimetry = _root / "Italy_altimetry_data.txt"
    goce = _root / "Italy_GOCE_data.txt"
    grace_a = _root / "Italy_GRACEA_data.txt"
    grace_b = _root / "Italy_GRACEB_data.txt"

    @classmethod
    def observation_options(cls):
        """Return ground and flight column mappings for gravity disturbances.

        Add model paths and region-specific outlier settings before Remove.
        The airborne table has no flight-line or block identifiers.
        """
        columns = dict(col_lat="Lat", col_lon="Lon", col_h="h",
                       col_valor="gravity disturbance(mGal)",
                       observation_kind="gravity_disturbance")
        ground = dict(ruta_datos_iniciales=cls.terrestrial, **columns)
        flight = dict(input_file=cls.airborne, filter_data=False,
                      subsampling=False, **columns)
        return ground, flight
