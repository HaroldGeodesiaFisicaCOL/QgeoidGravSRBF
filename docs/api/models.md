# Background models and harmonic synthesis

The reference synthesis bands and the SRBF maximum degree are independent settings. The Colorado degree-720 run retained these reference bands.

| Process | Global model | Topographic contribution |
| --- | --- | --- |
| Terrestrial Remove | XGM2019, degrees 0–719 | Earth2014, degrees 720–2159, plus ERTM2160 gravity disturbances |
| Airborne Remove | XGM2019, degrees 0–719 | Earth2014, degrees 720–5480 |
| Pixel Restore | XGM2019, degrees 0–719 | Earth2014, degrees 720–2159, plus ERTM2160 height anomaly |

Functions in `qgeoidgravsrbf.models` prepare the inputs consumed by [the modeling workflow](workflow.md).

| Function | Inputs and result |
| --- | --- |
| `download_icgem` | ICGEM model name, requested degree, output folder, and model category. Returns the downloaded coefficient path |
| `download_ertm_tiles` | Geographic bounds in degrees, source URL and local directory. Downloads tiles intersecting the selected region |
| `build_ertm_grid` | Functional, bounds, interpolation factors and tile directory. Can export a GeoTIFF with gravity disturbances in mGal or height anomalies in metres |
| `build_srtm_grid` | Longitude and latitude bounds, resolution in degrees, tile cache and output path. Exports terrain heights in metres |
| `expand_egm96` | Geographic bounds, coefficient file, Earth surface model and GrafLab paths. Exports geoid undulations in metres |

```python
from qgeoidgravsrbf.models import download_icgem

gfc = download_icgem(
    modelo="XGM2019",
    grado=760,
    ruta="models/xgm",
    tipo="global",
    sobrescribir=False,
)
```

The downloaded coefficient file and a synthesis degree band are separate settings. Use the actual returned file path when configuring Remove or Restore. Within each `synthesis_options` mapping, `min_degrees` contains three inclusive lower degrees and `nmax1`, `nmax2`, and `nmax3` set their upper degrees. The model roles are global, lower topographic synthesis, and upper topographic synthesis. The older `nmin` setting applies one lower limit to all three when `min_degrees` is omitted. Options also accept `ellipsoid`, `gm_values`, `radius_values`, `matlab_bin`, and `matlab_timeout` in seconds.

The workflow uses GrafLab for the current harmonic synthesis. [vc-gshtools](https://github.com/xdSAMUbx/vc-gshtools) is a candidate for a future backend comparison with the same degree ranges, coordinates, reference systems, and functionals.
