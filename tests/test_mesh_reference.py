import math
import subprocess
import sys
import unittest
from pathlib import Path

from demos.mesh_reference import fit_diameter, measure, segment_distance


ROOT = Path(__file__).resolve().parents[1]


class MeshReferenceTests(unittest.TestCase):
    def test_distance_uses_finite_segment(self):
        start, end = (1, 2), (5, 2)
        self.assertEqual(segment_distance((3, 5), start, end), 3)
        self.assertEqual(segment_distance((-2, 6), start, end), 5)
        self.assertEqual(segment_distance((8, 6), start, end), 5)
        self.assertEqual(segment_distance((4, 6), start, start), 5)

    def test_degenerate_inputs_cannot_define_a_circle(self):
        with self.assertRaises(ValueError):
            measure(2)
        with self.assertRaises(ValueError):
            fit_diameter([(0, 0), (1, 0)])
        with self.assertRaises(ValueError):
            fit_diameter([(0, 0), (1, 1), (2, 2)])

    def test_fit_recovers_a_translated_unevenly_sampled_circle(self):
        # Radius 5 about (2, 3). The sample mean differs from the center.
        points = [(7, 3), (2, 8), (-1, 7), (2, -2)]
        self.assertAlmostEqual(fit_diameter(points), 10, places=12)

    def test_midpoint_circle_has_twice_the_apothem_as_diameter(self):
        for n in (3, 7, 12, 24, 48, 96):
            with self.subTest(sides=n):
                distance, diameter = measure(n)
                self.assertLess(distance, 1e-12)
                self.assertAlmostEqual(diameter, 20 * math.cos(math.pi / n), places=12)

    def test_doubling_side_count_approximately_quarters_the_error(self):
        errors = [20 - measure(n)[1] for n in (12, 24, 48, 96)]
        for coarse, fine in zip(errors, errors[1:]):
            self.assertGreater(fine, 0)
            self.assertAlmostEqual(coarse / fine, 4, delta=0.02)

    def test_cli_reproduces_published_csv(self):
        output = subprocess.check_output(
            [sys.executable, "-B", "demos/mesh_reference.py"], cwd=ROOT, text=True
        )
        expected = (ROOT / "data/mesh-reference.csv").read_text(encoding="utf-8")
        self.assertEqual(output, expected)
