"""Regenerate the dataset pages and figures from the packaged tables."""

from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pygmt

from qgeoidgravsrbf import Data


DOCS = Path(__file__).resolve().parents[1] / "docs"
FIGURES = DOCS / "Imagenes" / "datasets"


def coverage(lon, lat, values, unit):
    """Render the complete point layer with a continuous GMT jet palette."""
    bounds = [np.floor(lon.min() - .1), np.ceil(lon.max() + .1),
              np.floor(lat.min() - .1), np.ceil(lat.max() + .1)]
    with TemporaryDirectory() as folder, pygmt.config(
        FONT_ANNOT_PRIMARY="10p,Times-Roman", FONT_LABEL="11p,Times-Roman",
        MAP_FRAME_TYPE="plain", FORMAT_GEO_MAP="dddF",
    ):
        plot = pygmt.Figure()
        plot.coast(region=bounds, projection="M12c", resolution="i",
                   land="gray95", water="aliceblue", shorelines="0.4p,gray40",
                   borders=["1/0.5p,gray40", "2/0.3p,gray60"], frame=["WSne", "af"])
        pygmt.makecpt(cmap="jet", series=[values.min(), values.max()])
        plot.plot(x=lon, y=lat, fill=values, cmap=True,
                  style="c0.028c" if len(values) > 10000 else "c0.065c")
        plot.colorbar(position="JBC+w10c/0.32c+h+o0c/0.85c",
                      frame=["xaf", "y+l" + unit.replace("\u00b2", "@+2@+")])
        image = Path(folder) / "map.png"
        plot.savefig(str(image), dpi=220)
        return plt.imread(image)


@plt.rc_context({"text.usetex": True, "font.family": "serif",
                 "font.serif": ["Computer Modern Roman"]})
def document(region, tables):
    """Plot the full spatial distribution and sample the original TSV rows."""
    FIGURES.mkdir(parents=True, exist_ok=True)
    (DOCS / "datasets").mkdir(exist_ok=True)
    slug = region.lower()
    lines = [f"# {region} observation samples", "",
             f"[Input conventions and processing](../{slug}.md) · "
             "[Radial operators](../api/design_matrix.md)", "",
             "Maps use PyGMT with a continuous jet scale fitted to each table. "
             "Histograms use 40 bins and LaTeX serif labels.", "",
             "Each figure uses all rows. Coordinates are in decimal degrees. "
             "Statistics describe the original observable before reduction. "
             "SD uses the sample denominator (rows minus one).", "",
             "```python", "import pandas as pd", "from qgeoidgravsrbf import Data", "",
             f'df = pd.read_csv(Data.{region}.terrestrial, sep="\\t")', "print(df.head())", "```", ""]
    for key, label, unit in tables:
        path = getattr(getattr(Data, region), key)
        df = pd.read_csv(path, sep="\t")
        if region == "Italy":
            lon, lat, value = "Lon", "Lat", df.columns[-1]
        elif key == "terrestrial":
            lon, lat, value = "longitude_deg", "latitude_deg", "gravity_mGal"
        else:
            lon, lat, value = "lon(deg)", "lat(deg)", "g(mGal)"
        z = df[value]
        image = coverage(df[lon], df[lat], z, unit)
        height = 5.5 * image.shape[0] / image.shape[1] + .8
        fig, (ax, hist) = plt.subplots(1, 2, figsize=(12, height), layout="constrained")
        title = {"goce": "GOCE", "grace_a": "GRACE-A", "grace_b": "GRACE-B"}.get(key, key.title())
        fig.suptitle(f"{region} --- {title} --- {len(df):,} observations", fontsize=16)
        ax.imshow(image)
        ax.set_axis_off()
        hist.set_box_aspect(.72)
        hist.hist(z, bins=40, color="lightblue", edgecolor="black", linewidth=.7)
        tex_unit = unit.replace("\u00b2", "$^2$")
        hist.set(xlabel=f"{label} ({tex_unit})", ylabel="Observations")
        hist.ticklabel_format(useOffset=False, axis="x")
        hist.tick_params(axis="x", labelrotation=25)
        name = f"{slug}-{key}.png"
        fig.savefig(FIGURES / name, dpi=180)
        print(name, flush=True)
        plt.close(fig)
        sample = path.read_text(encoding="utf-8-sig").splitlines()[:4]
        lines += [f"## `Data.{region}.{key}`", "", f"{label} ({unit}) · `{path.name}`", "",
                  "| Rows | Minimum | Mean | SD | Maximum |", "| ---: | ---: | ---: | ---: | ---: |",
                  f"| {len(df):,} | {z.min():.6f} | {z.mean():.6f} | {z.std():.6f} | {z.max():.6f} |",
                  "", f"![{key} coverage and histogram](../Imagenes/datasets/{name})", "",
                  "First three records", "", "```text", *sample, "```", ""]
    (DOCS / "datasets" / f"{slug}.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    document("Colorado", [(key, "Observed gravity", "mGal") for key in ("terrestrial", "airborne")])
    document("Italy", [
        ("terrestrial", "Gravity disturbance", "mGal"),
        ("airborne", "Gravity disturbance", "mGal"),
        ("altimetry", "Geoid height", "m"),
        ("goce", "Second radial derivative", "E"),
        ("grace_a", "Disturbing potential", "m²/s²"),
        ("grace_b", "Disturbing potential", "m²/s²"),
    ])
