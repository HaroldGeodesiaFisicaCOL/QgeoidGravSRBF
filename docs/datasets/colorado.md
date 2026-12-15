# Colorado observation samples

[Input conventions and processing](../colorado.md) · [Radial operators](../api/design_matrix.md)

Maps use PyGMT with a continuous jet scale fitted to each table. Histograms use 40 bins and LaTeX serif labels.

Each figure uses all rows. Coordinates are in decimal degrees. Statistics describe the original observable before reduction. SD uses the sample denominator (rows minus one).

```python
import pandas as pd
from qgeoidgravsrbf import Data

df = pd.read_csv(Data.Colorado.terrestrial, sep="\t")
print(df.head())
```

## `Data.Colorado.terrestrial`

Observed gravity (mGal) · `Colorado_gravity_data.txt`

| Rows | Minimum | Mean | SD | Maximum |
| ---: | ---: | ---: | ---: | ---: |
| 58,138 | 978784.257000 | 979307.675987 | 153.776099 | 979846.265000 |

![terrestrial coverage and histogram](../Imagenes/datasets/colorado-terrestrial.png)

First three records

```text
latitude_deg	longitude_deg	height_m	gravity_mGal	survey_ID	year	xGEOID17RefB	h
37.065	-106.94833	2221.1	979220.342	746	9999	-18.6224565817	2202.4775434183
37.05717	-107.03667	2129.0	979239.468	746	9999	-19.03987802136	2109.96012197864
37.03167	-106.81833	2261.3	979223.899	746	9999	-18.10999884481	2243.19000115519
```

## `Data.Colorado.airborne`

Observed gravity (mGal) · `GRAVD_ms05_median_debiased_1hz.txt`

| Rows | Minimum | Mean | SD | Maximum |
| ---: | ---: | ---: | ---: | ---: |
| 283,716 | 977245.250000 | 977985.765134 | 270.412711 | 978513.170000 |

![airborne coverage and histogram](../Imagenes/datasets/colorado-airborne.png)

First three records

```text
block	line	time(YYYYMMDDHHMMSS.SSS)	lat(deg)	lon(deg)	h(m)	g(mGal)
MS05	103	20170823150118400	38.20304581	-105.65179298	5376.261	978431.7755
MS05	103	20170823150119400	38.20307974	-105.65081569	5375.812	978431.229
MS05	103	20170823150120400	38.2031136	-105.64983868	5375.367	978430.6835
```
