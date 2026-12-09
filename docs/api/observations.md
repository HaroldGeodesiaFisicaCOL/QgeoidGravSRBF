# Gravity observations

See the [gravity reduction equations](../method.md#1-reduce-the-gravity-observations) for Somigliana normal gravity, continuation to the observation height, and the sign of the model corrections.

## `prepare_observations(source, destination, *, kind, value_column, latitude_column, height_column, normal_gravity_options=None)`

Prepare a tab-separated working table. The input columns contain the value in mGal, geodetic latitude in decimal degrees, and ellipsoidal height in metres. The function returns the destination path and preserves the source file. Use `kind="gravity"` to subtract normal gravity at the observation height. Use `kind="gravity_disturbance"` to preserve the supplied table byte for byte. Required numerical values must be finite.

```python
from qgeoidgravsrbf import prepare_observations

prepared = prepare_observations(
    "survey.tsv",
    "work/survey_disturbances.tsv",
    kind="gravity",
    value_column="gravity_mGal",
    latitude_column="latitude_deg",
    height_column="h",
)
```

`normal_gravity_options` accepts `a`, `b`, `f`, `m`, `gamma_equator`, and `gamma_pole`. The semi-axes use metres and the gravity constants use mGal. The defaults reproduce the Colorado Remove formula. When selecting a reference system for a regional run, use consistent constants in the reference models and the restoration.

## `remove_terrestrial` and `remove_airborne`

Import the functions from `qgeoidgravsrbf.remove`. Each writes the tab-separated residual observations to `ruta_obs_final`. Select the source observable using `observation_kind` and pass a private `work_dir` for intermediate files and diagnostic plots.

| Options | Meaning |
| --- | --- |
| `ruta_datos_iniciales` or `input_file` | Source table for terrestrial or airborne observations |
| `col_lat`, `col_lon`, `col_h`, `col_valor` | Source column names |
| `path_gfc_model1`, `path_gfc_model2`, `path_gfc_model3` | Coefficients for the global model and the two topographic syntheses |
| `Ruta_ERTM2160` | Terrestrial gridded gravity contribution in mGal |
| `synthesis_options` | Harmonic degree bands, reference constants and MATLAB executable |
| `outlier_options` | Local-neighborhood size, distance, NMAD multiplier, and the `crs_from` and `crs_to` projection pair |
| `filter_data`, `filter_kwargs` | Airborne Gaussian filtering and its options, including line and project columns and the half width in km |
| `subsampling`, `subsampling_kwargs` | Airborne along-track subsampling and its interval in metres |

The topographic contribution is the difference between the third and second syntheses. Colorado uses XGM2019 at degrees 0–719 for both techniques. Its topographic contribution spans degrees 720–2159 on the ground, with ERTM2160 for the remaining high-frequency component, and 720–5480 in flight. The final observation tables contain `Perturbaciones_residuales` in mGal.
