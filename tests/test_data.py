import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from qgeoidgravsrbf import Data


class ItalyTests(unittest.TestCase):
    def test_tables(self):
        for name, count in (("terrestrial", 3967), ("airborne", 1312),
                            ("altimetry", 1178), ("goce", 4936),
                            ("grace_a", 471), ("grace_b", 471)):
            with self.subTest(name=name):
                table = pd.read_csv(getattr(Data.Italy, name), sep="\t")
                self.assertEqual(table.shape, (count, 4))
                self.assertEqual(list(table.columns[:3]), ["Lon", "Lat", "h"])
                self.assertTrue(np.isfinite(table.to_numpy()).all())

    def test_disturbances_preserved(self):
        from tempfile import TemporaryDirectory
        from qgeoidgravsrbf import prepare_observations

        ground, flight = Data.Italy.observation_options()
        for options, key in ((ground, "ruta_datos_iniciales"), (flight, "input_file")):
            with TemporaryDirectory() as folder:
                source = options[key]
                output = prepare_observations(
                    source, Path(folder) / "working.tsv", kind=options["observation_kind"],
                    value_column=options["col_valor"], latitude_column=options["col_lat"],
                    height_column=options["col_h"],
                )
                self.assertEqual(output.read_bytes(), source.read_bytes())


class ColoradoTests(unittest.TestCase):
    def test_observed_gravity(self):
        reference = Path(__file__).resolve().parents[1] / "docs/reference/colorado-observation-samples.json"
        samples = json.loads(reference.read_text(encoding="utf-8"))
        ground, flight = Data.Colorado.observation_options()
        for path, options, count in (
            (Data.Colorado.terrestrial, ground, 58138),
            (Data.Colorado.airborne, flight, 283716),
        ):
            with self.subTest(table=path.name):
                self.assertEqual(options["observation_kind"], "gravity")
                table = pd.read_csv(path, sep="\t")
                self.assertEqual(len(table), count)
                sample = samples[path.name]
                for key, field in (("col_valor", "gravity_mgal"), ("col_lat", "latitude_deg"),
                                   ("col_h", "ellipsoidal_height_m")):
                    values = table[options[key]].iloc[sample["row_indices"]]
                    np.testing.assert_allclose(values, sample[field], rtol=0, atol=1e-8)

    def test_independent_settings(self):
        ground, flight = Data.Colorado.observation_options()
        self.assertEqual(ground["ruta_datos_iniciales"], Data.Colorado.terrestrial)
        self.assertEqual(flight["input_file"], Data.Colorado.airborne)
        flight["subsampling_kwargs"]["sample_distance"] = 500
        _, fresh = Data.Colorado.observation_options()
        self.assertEqual(fresh["subsampling_kwargs"]["sample_distance"], 1000)
