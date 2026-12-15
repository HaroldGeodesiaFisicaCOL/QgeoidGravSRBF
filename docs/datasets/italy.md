# Italy observation samples

[Input conventions and processing](../italy.md) · [Radial operators](../api/design_matrix.md)

Maps use PyGMT with a continuous jet scale fitted to each table. Histograms use 40 bins and LaTeX serif labels.

Each figure uses all rows. Coordinates are in decimal degrees. Statistics describe the original observable before reduction. SD uses the sample denominator (rows minus one).

```python
import pandas as pd
from qgeoidgravsrbf import Data

df = pd.read_csv(Data.Italy.terrestrial, sep="\t")
print(df.head())
```

## `Data.Italy.terrestrial`

Gravity disturbance (mGal) · `Italy_terrestrial_data.txt`

| Rows | Minimum | Mean | SD | Maximum |
| ---: | ---: | ---: | ---: | ---: |
| 3,967 | -145.463248 | 42.617541 | 54.958284 | 211.238808 |

![terrestrial coverage and histogram](../Imagenes/datasets/italy-terrestrial.png)

First three records

```text
Lon	Lat	h	gravity disturbance(mGal)
10	44.083333	124.92078	34.94795698522
10	44.166667	192.24263	40.12743494108
10	44.25	168.15096	-8.161106958049
```

## `Data.Italy.airborne`

Gravity disturbance (mGal) · `Italy_airborne_data.txt`

| Rows | Minimum | Mean | SD | Maximum |
| ---: | ---: | ---: | ---: | ---: |
| 1,312 | -93.014185 | 10.758273 | 43.744616 | 161.557207 |

![airborne coverage and histogram](../Imagenes/datasets/italy-airborne.png)

First three records

```text
Lon	Lat	h	gravity disturbance(mGal)
15.308	44.992	2500	52.50767444878
15.377	44.948	2500	58.95392153068
15.446	44.904	2500	67.35009071068
```

## `Data.Italy.altimetry`

Geoid height (m) · `Italy_altimetry_data.txt`

| Rows | Minimum | Mean | SD | Maximum |
| ---: | ---: | ---: | ---: | ---: |
| 1,178 | 26.132339 | 41.936654 | 4.340948 | 48.063240 |

![altimetry coverage and histogram](../Imagenes/datasets/italy-altimetry.png)

First three records

```text
Lon	Lat	h	geoid height(m)
17.776089	42.768346	0	41.54767151117
17.753172	42.702895	0	41.26702864864
17.730294	42.63744	0	40.95591212855
```

## `Data.Italy.goce`

Second radial derivative (E) · `Italy_GOCE_data.txt`

| Rows | Minimum | Mean | SD | Maximum |
| ---: | ---: | ---: | ---: | ---: |
| 4,936 | 2724.556624 | 2734.186577 | 5.801355 | 2742.393388 |

![goce coverage and histogram](../Imagenes/datasets/italy-goce.png)

First three records

```text
Lon	Lat	h	second-order radial derivatives of the disturbing potential(E)
11.881269	44.951917	257364.17	2740.275918143
11.8617	44.885685	257352.67	2740.28040799
11.842167	44.819451	257341.19	2740.287318755
```

## `Data.Italy.grace_a`

Disturbing potential (m²/s²) · `Italy_GRACEA_data.txt`

| Rows | Minimum | Mean | SD | Maximum |
| ---: | ---: | ---: | ---: | ---: |
| 471 | 267.862716 | 314.093621 | 17.768795 | 344.062552 |

![grace_a coverage and histogram](../Imagenes/datasets/italy-grace_a.png)

First three records

```text
Lon	Lat	h	disturbing potential(m2/s2)
11.838373	44.953402	474606.88	339.9980405878
11.828411	44.6341	474555.51	339.5491476518
11.81833	44.314778	474504.03	339.0266488322
```

## `Data.Italy.grace_b`

Disturbing potential (m²/s²) · `Italy_GRACEB_data.txt`

| Rows | Minimum | Mean | SD | Maximum |
| ---: | ---: | ---: | ---: | ---: |
| 471 | 247.025243 | 310.816945 | 21.072956 | 344.755410 |

![grace_b coverage and histogram](../Imagenes/datasets/italy-grace_b.png)

First three records

```text
Lon	Lat	h	disturbing potential(m2/s2)
11.92444	43.03631	474839.04	335.3999701299
11.913798	42.716941	474789.92	334.4612981414
11.903051	42.397554	474740.74	333.4123152301
```
