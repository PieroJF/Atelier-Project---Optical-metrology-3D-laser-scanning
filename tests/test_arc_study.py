"""Run from the repository root: python -B -m unittest discover -s tests -v"""

import csv
import io
from itertools import islice
from pathlib import Path
import subprocess
import sys
import unittest

import numpy as np

from demos import arc_study, circle_fit_monte_carlo as demo

ROOT = Path(__file__).resolve().parents[1]


def run_demo(name):
    """Exercise the same entry points used to produce the published numbers."""
    return subprocess.check_output(
        [sys.executable, "-B", f"demos/{name}.py"], cwd=ROOT, text=True
    )


class TestCircleFit(unittest.TestCase):
    def test_original_60_degree_run(self):
        self.assertEqual((demo.SEED, demo.ARC_DEGREES), (20260703, 60))
        output = run_demo("circle_fit_monte_carlo")
        for value in ("152.4000 mm", "152.4003 mm", "+0.26 um", "5.0 um", "8.23 um", "16.47 um"):
            self.assertIn(value, output)

    def test_clean_translated_arcs(self):
        centre = np.array([3.5, -9.25])
        for angle in arc_study.ANGLES:
            with self.subTest(angle=angle):
                points = centre + 76.2 * demo.arc_directions(angle)
                np.testing.assert_allclose(
                    demo.fit_circle_geometric(points), [*centre, 76.2], rtol=0, atol=1e-10
                )

    def test_paired_coordinate_noise(self):
        for angle in arc_study.ANGLES:
            ideal = 76.2 * demo.arc_directions(angle)
            rng = np.random.default_rng(20260703)
            for points, _ in islice(demo.fitted_profiles(angle, 20260703), 3):
                expected = rng.normal(0, 0.005, (800, 2))
                np.testing.assert_allclose(points - ideal, expected, rtol=0, atol=1e-14)

    def test_known_centre_uses_mean_radius(self):
        points = np.array([[3, 4], [0, 2], [-8, 6]], dtype=float)
        self.assertAlmostEqual(arc_study.known_center_diameter_mm(points), 2 * (5 + 2 + 10) / 3)

    def test_linear_prediction_from_symmetric_arc(self):
        # By symmetry the x column is orthogonal to both z and the intercept.
        # The remaining two-column regression gives the radius variance directly.
        for angle in arc_study.ANGLES:
            with self.subTest(angle=angle):
                z = np.cos(np.deg2rad(np.linspace(-angle / 2, angle / 2, 800)))
                expected = 2 * 5 * np.sqrt(np.mean(z**2) / (800 * np.var(z)))
                self.assertAlmostEqual(arc_study.linearized_sd_um(angle), expected, places=9)


class TestPublishedStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated = list(csv.reader(io.StringIO(run_demo("arc_study"))))
        with (ROOT / "data" / "arc-study.csv").open(encoding="utf-8", newline="") as f:
            cls.published = list(csv.reader(f))

    def assert_matches_run(self, table):
        self.assertEqual(table[0], self.generated[0])
        self.assertEqual(len(table), len(self.generated))
        for actual, expected in zip(table[1:], self.generated[1:]):
            self.assertEqual(actual[:5], expected[:5])
            # Allow one unit in the last published decimal for numerical libraries.
            np.testing.assert_allclose(
                np.array(actual[5:], dtype=float), np.array(expected[5:], dtype=float),
                rtol=0, atol=1.00001e-7, equal_nan=False,
            )

    def test_all_sixteen_rows_reproduce(self):
        self.assertEqual(len(self.generated), 17)
        self.assert_matches_run(self.published)
        for index, angle in enumerate((30, 60, 120, 180)):
            start = 1 + 4 * index
            batch = self.generated[start:start + 4]
            self.assertEqual([row[1] for row in batch], ["20260703", "20260704", "20260705", "pooled"])
            for row in batch:
                count = "6000" if row[1] == "pooled" else "2000"
                self.assertEqual(row[:5], [str(angle), row[1], count, "800", "5"])
            _, _, _, _, _, _, fitted_sd, fixed_sd, prediction, _ = batch[-1]
            # In the known-centre case every point contributes one radial observation.
            self.assertAlmostEqual(float(fixed_sd), 2 * 5 / np.sqrt(800), delta=0.01)
            self.assertAlmostEqual(float(fitted_sd) / float(prediction), 1, delta=0.03)

    def test_changed_diameter_sd_is_detected(self):
        altered = [row.copy() for row in self.published]
        altered[4][6] = "0.0"  # Change only the pooled 30-degree SD in memory.
        with self.assertRaises(AssertionError):
            self.assert_matches_run(altered)


if __name__ == "__main__":
    unittest.main()
