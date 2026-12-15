import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import eval_legendre

from qgeoidgravsrbf import Data, design_matrix, spectral_weights


def goce_sample():
    table = pd.read_csv(Data.Italy.goce, sep="\t").iloc[[0, 1200, 3200, -1]]
    return table[["Lat", "Lon", "h"]].to_numpy(), table[["Lat", "Lon"]].to_numpy()[:3]


class DesignTests(unittest.TestCase):
    def test_radial_finite_differences(self):
        # Differentiate potential alone with independent centred stencils.
        obs = np.array([[0., 0., 250000.]])
        centers = [[0., 0.], [0., 32.]]

        def evaluate(functional, dh=0):
            return design_matrix(obs + [0, 0, dh], centers, 8, functional=functional)

        def stencil(step, order):
            a, b, c, d, e = [evaluate("T", k*step) for k in range(-2, 3)]
            if order == 2:
                return (b - 2*c + d)/step**2
            return (e - 2*d + 2*b - a)/(2*step**3)

        for name, order in (("Trr", 2), ("Trrr", 3)):
            estimate = (4*stencil(5000, order) - stencil(10000, order))/3
            np.testing.assert_allclose(evaluate(name), estimate, rtol=2e-7, atol=0)

    def test_degree_zero(self):
        a = 6378137.
        for name, multiplier in (("T", 1), ("gravity_disturbance", 1/a),
                                 ("Trr", 2/a**2), ("Trrr", -6/a**3)):
            value = design_matrix([[0, 0, 0]], [[0, 0]], 0, functional=name)
            np.testing.assert_allclose(value, multiplier/(4*np.pi), rtol=1e-14, atol=0)

    def test_direct_sum(self):
        obs, centers = goce_sample()
        a, b = 6378137., 6356752.314140356
        lat, lon = np.radians(obs[:, :2]).T
        r = a*b / np.sqrt((a*np.sin(lat))**2 + (b*np.cos(lat))**2) + obs[:, 2]
        phi = np.arctan((b/a)**2 * np.tan(lat))
        xyz = np.column_stack((np.cos(phi)*np.cos(lon), np.cos(phi)*np.sin(lon), np.sin(phi)))
        x = (xyz @ xyz[:3].T).clip(-1, 1)
        n = np.arange(721, dtype=float)[:, None, None]
        for kernel in ("Shannon", "CuP", "shannon-bandpass:12,42"):
            terms = ((2*n+1)*spectral_weights(720, kernel)[:, None, None]
                     * (a/r[:, None])**(n+1)*eval_legendre(n, x)/(4*np.pi))
            for name, factor in (("T", 1), ("gravity_disturbance", (n+1)/r[:, None]),
                                 ("Trr", (n+1)*(n+2)/r[:, None]**2),
                                 ("Trrr", -(n+1)*(n+2)*(n+3)/r[:, None]**3)):
                expected = (terms*factor).sum(axis=0)
                actual = design_matrix(obs, centers, 720, functional=name, kernel=kernel, block_size=3)
                np.testing.assert_allclose(actual, expected, rtol=2e-9, atol=0)

    def test_invalid(self):
        for kwargs in (dict(functional="Tr"), dict(functional="Trr", block_size=0)):
            with self.assertRaises(ValueError):
                design_matrix([[0, 0, 0]], [[0, 0]], 1, **kwargs)

    def test_cuda(self):
        try:
            import cupy as cp
        except ImportError:
            self.skipTest("CuPy unavailable")
        try:
            if not cp.cuda.runtime.getDeviceCount():
                self.skipTest("No GPU")
        except cp.cuda.runtime.CUDARuntimeError:
            self.skipTest("CUDA runtime unavailable")
        from qgeoidgravsrbf.compute import build_design_matrix
        obs, centers = goce_sample()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            pd.DataFrame(centers, columns=["Lat", "Lon"]).to_csv(path/"grid", sep="\t", index=False)
            pd.DataFrame(obs, columns=["Lat", "Lon", "h"]).to_csv(path/"obs", sep="\t", index=False)
            for name in ("T", "gravity_disturbance", "Trr", "Trrr"):
                selector = int(name == "T")
                args = (path/"obs", "Lat", "Lon", "h", path/"grid", "Lat", "Lon",
                        720, selector, path/"out.npy", "CuP", 3)
                actual = np.load(build_design_matrix(*args, functional=name))
                expected = design_matrix(obs, centers, 720, functional=name, kernel="CuP")
                np.testing.assert_allclose(actual, expected, rtol=2e-9, atol=0)
                if name in ("T", "gravity_disturbance"):
                    np.testing.assert_array_equal(actual, np.load(build_design_matrix(*args)))
