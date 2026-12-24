"""Print the synthetic arc study as CSV: python -B demos/arc_study.py

Each angle uses the same noise draws for a given seed and profile index.
The known-centre control uses the true origin on the same noisy points.

Based on the public Atelier demo, revision 46d8dc7, by Piero Flores López.
MIT License

Copyright (c) 2026 Piero Flores López

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import csv
import sys

import numpy as np

if __package__:
    from . import circle_fit_monte_carlo as demo
else:
    import circle_fit_monte_carlo as demo

ANGLES = (30, 60, 120, 180)
SEEDS = (demo.SEED, 20260704, 20260705)
SIGMA_UM = 1000 * demo.NOISE_SIGMA_MM
HEADER = (
    "arc_degrees", "seed", "profiles", "points_per_profile", "noise_sd_per_axis_um",
    "mean_radial_rms_um", "sd_fitted_diameter_um", "sd_known_center_diameter_um",
    "linearized_sd_diameter_um", "mean_diameter_error_um",
)


def linearized_sd_um(angle):
    """Predict diameter SD for independent isotropic noise at the ideal geometry."""
    directions = demo.arc_directions(angle)
    jacobian = np.column_stack((directions, np.ones(len(directions))))
    # The last row maps radial perturbations to a radius change, up to sign.
    return 2 * SIGMA_UM * np.linalg.norm(np.linalg.pinv(jacobian)[2])


def known_center_diameter_mm(points):
    """Least-squares diameter with the centre fixed at (0, 0)."""
    return 2 * np.hypot(*points.T).mean()


def trials(angle, seed):
    """Return fitted diameter, radial RMS and known-centre diameter in micrometres."""
    values = np.empty((demo.N_MONTE_CARLO, 3))
    for index, (points, (cx, cz, radius)) in enumerate(demo.fitted_profiles(angle, seed)):
        residual = np.hypot(points[:, 0] - cx, points[:, 1] - cz) - radius
        rms = np.sqrt(np.mean(residual**2))
        values[index] = 2 * radius, rms, known_center_diameter_mm(points)
    return values * 1000


def results():
    for angle in ANGLES:
        prediction = linearized_sd_um(angle)
        batches = [trials(angle, seed) for seed in SEEDS]
        # Pool individual fits so between-seed differences in the means are retained.
        for seed, data in zip((*SEEDS, "pooled"), [*batches, np.vstack(batches)]):
            diameter, rms, fixed = data.T
            stats = (rms.mean(), diameter.std(ddof=1), fixed.std(ddof=1),
                     prediction, diameter.mean() - 2000 * demo.TRUE_RADIUS_MM)
            if not np.isfinite(stats).all():
                raise ArithmeticError(f"Nonfinite statistic at {angle} degrees")
            yield [angle, seed, len(data), demo.POINTS_PER_PROFILE, f"{SIGMA_UM:g}",
                   *(round(float(v), 7) for v in stats)]


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(results())
