# Italy observation tables

[View Italian sample records, coverage maps and histograms](datasets/italy.md). The [radial matrix example](api/design_matrix.md) uses all GOCE positions.

Each attribute returns a local `pathlib.Path` in the installed package. The tab-separated files retain their original headers, row order and values. Treat the installed tables as read-only.

| Attribute | Rows | Observable | Unit |
| --- | ---: | --- | --- |
| `Data.Italy.terrestrial` | 3,967 | Gravity disturbance | mGal |
| `Data.Italy.airborne` | 1,312 | Gravity disturbance | mGal |
| `Data.Italy.altimetry` | 1,178 | Geoid height | m |
| `Data.Italy.goce` | 4,936 | Second radial derivative of disturbing potential | E |
| `Data.Italy.grace_a` | 471 | Disturbing potential | m²/s² |
| `Data.Italy.grace_b` | 471 | Disturbing potential | m²/s² |

```python
import pandas as pd
from qgeoidgravsrbf import Data

goce = pd.read_csv(Data.Italy.goce, sep="\t")
print(goce.describe())
ground, flight = Data.Italy.observation_options()
print(ground["col_valor"])
```

## Using ground and flight data

Both mappings select `Lon`, `Lat`, `h` and `gravity disturbance(mGal)`. The [Remove stage](api/observations.md) skips normal-gravity subtraction for `gravity_disturbance`. Background signals still need to be removed before fitting. Flight filtering and subsampling are disabled because the table lacks block and line identifiers.

Before [modeling](api/workflow.md), confirm the horizontal datum and height reference with the data provider. Supply model paths, regional bounds and appropriate source and projected coordinate systems in each group's `outlier_options` (`crs_from`, `crs_to`). The file headers alone do not establish the reference systems.

Altimetry, GOCE and GRACE are available for independent analysis. The two-group gravity workflow does not assimilate those observables.
