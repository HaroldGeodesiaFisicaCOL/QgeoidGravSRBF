import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from qgeoidgravsrbf import prepare_observations, spectral_weights
from qgeoidgravsrbf.cases import normalize_case
from qgeoidgravsrbf.observations import normal_gravity
from modules.Compute_module.Ejecutar_Pipeline_SRBF import ejecutar_pipeline_srbf


class SpectralWeightsTests(unittest.TestCase):
    def test_colorado_defaults(self):
        degree = np.arange(3601, dtype=np.float64)
        np.testing.assert_array_equal(spectral_weights(3600), np.ones(3601))
        np.testing.assert_array_equal(
            spectral_weights(3600, "CuP"),
            (1 - degree / 3601)**2 * (1 + 2 * degree / 3601),
        )

    def test_band_edges(self):
        np.testing.assert_array_equal(spectral_weights(4, "shannon-bandpass:1,3"), [0, 1, 1, 1, 0])
        np.testing.assert_allclose(spectral_weights(4, "blackman-lowpass:1,3"), [1, 1, 0.1156, 0, 0])
        np.testing.assert_allclose(
            spectral_weights(6, "blackman-bandpass:2,4,2,2"),
            [0, 0.8844, 1, 1, 1, 0.1156, 0],
        )
        self.assertEqual(spectral_weights(4, "cubic-polynomial")[-1], 0)
        np.testing.assert_allclose(spectral_weights(3, "abel-poisson-truncated:0.1,2"),
                                   [1, np.exp(-0.1), np.exp(-0.2), 0])
        np.testing.assert_allclose(spectral_weights(3, "abel-poisson:0.1"), np.exp(-0.1 * np.arange(4)))
        np.testing.assert_allclose(spectral_weights(2, "poisson-multipole:0.5,2"),
                                   [0, 0.25 * np.exp(-0.5), np.exp(-1)])

    def test_invalid_options(self):
        for kernel in ("Blackman", "shannon-bandpass:5,6", "blackman-lowpass:3,3", "abel-poisson:0"):
            with self.subTest(kernel=kernel), self.assertRaises(ValueError):
                spectral_weights(4, kernel)


class PrepareObservationsTests(unittest.TestCase):
    def test_reference_colorado_samples(self):
        reference = Path(__file__).resolve().parents[1] / "docs/reference/colorado-observation-samples.json"
        for name, data in json.loads(reference.read_text(encoding="utf-8")).items():
            with self.subTest(dataset=name):
                observed = np.array(data["gravity_mgal"])
                computed = observed - normal_gravity(
                    np.array(data["latitude_deg"]),
                    np.array(data["ellipsoidal_height_m"]),
                )
                np.testing.assert_allclose(
                    computed, data["legacy_gravity_disturbance_mgal"], atol=2e-9, rtol=0
                )

    def test_observation_kinds_and_repeatability(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            source, destination = root / "observed.tsv", root / "working.tsv"
            gravity = normal_gravity(np.array([0.0, 45.0]), np.array([0.0, 2000.0]))
            pd.DataFrame({"lat": [0.0, 45.0], "h": [0.0, 2000.0], "value": gravity + 10}).to_csv(
                source, sep="\t", index=False
            )
            original = source.read_bytes()
            columns = dict(value_column="value", latitude_column="lat", height_column="h")
            for _ in range(2):
                prepare_observations(source, destination, kind="gravity", **columns)
                np.testing.assert_allclose(pd.read_csv(destination, sep="\t")["value"], [10, 10])
                self.assertEqual(source.read_bytes(), original)
            prepare_observations(source, destination, kind="gravity_disturbance", **columns)
            self.assertEqual(destination.read_bytes(), original)
            with self.assertRaises(ValueError):
                prepare_observations(source, source, kind="gravity", **columns)

    def test_case_names(self):
        self.assertEqual(normalize_case("1VC"), "1VCE")
        self.assertEqual(normalize_case("1VCLC"), "1VCE_LC")
        self.assertEqual(normalize_case("SigmasVCLC"), "SigmasVCE_LC")


class LauncherTests(unittest.TestCase):
    def test_parameter_forwarding(self):
        project = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            run = Path(temp)
            observations = run / "residuals.tsv"
            observations.touch()
            with patch("modules.Compute_module.Ejecutar_Pipeline_SRBF.subprocess.run") as launch:
                ejecutar_pipeline_srbf(
                    project_root=project, workspace=run, freqs=[8], resol=1,
                    lat_min=36, lat_max=39, lon_min=-109, lon_max=-103, apertura=1.1,
                    puntos=observations, puntos_aero=observations, cases=["1VC"],
                    obs_filter="blackman-lowpass:2,8", zero_degree=False,
                    model_paths={"GGM": run / "background.gfc"},
                    synthesis_options={"min_degrees": [0, 0, 0], "nmax3": 2159},
                    lc_options={"fine_samples": 12}, diagnostics=False,
                )
            command = launch.call_args.args[0]
            options = {flag: command[command.index(flag) + 1]
                       for flag in ("--obs-filter", "--synthesis-options", "--lc-options")}
            self.assertEqual(options["--obs-filter"], "blackman-lowpass:2,8")
            self.assertEqual(json.loads(options["--synthesis-options"])["nmax3"], 2159)
            self.assertEqual(json.loads(options["--lc-options"]), {"fine_samples": 12})
            self.assertIn("--no-zero-degree", command)
            self.assertIn("--no-diagnostics", command)
            self.assertEqual(launch.call_args.kwargs["cwd"], str(run))


if __name__ == "__main__":
    unittest.main()
