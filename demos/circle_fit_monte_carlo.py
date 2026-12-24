"""Fit a circle to synthetic 2D arcs with independent Gaussian coordinate noise.

Run with Python and NumPy: python demos/circle_fit_monte_carlo.py
"""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np

TRUE_RADIUS_MM = 76.2
ARC_DEGREES = 60.0
POINTS_PER_PROFILE = 800
NOISE_SIGMA_MM = 0.005  # Per coordinate, independent across coordinates and points.
N_MONTE_CARLO = 2000
SEED = 20260703


def arc_directions(angle: float) -> np.ndarray:
    """Uniform angular sampling in the x-z plane, including both endpoints."""
    half = np.deg2rad(angle) / 2
    theta = np.linspace(-half, half, POINTS_PER_PROFILE)
    return np.column_stack((np.sin(theta), np.cos(theta)))


def synthetic_profile(rng: np.random.Generator, ideal_mm: np.ndarray | None = None) -> np.ndarray:
    """Draw one noisy profile in millimetres. The default arc spans 60 degrees."""
    if ideal_mm is None:
        ideal_mm = TRUE_RADIUS_MM * arc_directions(ARC_DEGREES)
    return ideal_mm + rng.normal(0, NOISE_SIGMA_MM, size=ideal_mm.shape)


def fit_circle_kasa(pts: np.ndarray) -> tuple[float, float, float]:
    """Algebraic initial estimate from x^2 + z^2 + a*x + b*z + c = 0."""
    x, z = pts.T
    design = np.column_stack((x, z, np.ones_like(x)))
    a, b, c = np.linalg.lstsq(design, -(x*x + z*z), rcond=None)[0]
    cx, cz = -a / 2, -b / 2
    radius = np.sqrt(cx*cx + cz*cz - c)
    return float(cx), float(cz), float(radius)


def fit_circle_geometric(pts: np.ndarray, iterations: int = 20) -> tuple[float, float, float]:
    """Minimise squared radial residuals over centre and radius by Gauss-Newton."""
    cx, cz, radius = fit_circle_kasa(pts)
    x, z = pts.T
    for _ in range(iterations):
        dx, dz = x - cx, z - cz
        distance = np.hypot(dx, dz)
        jacobian = np.column_stack((-dx / distance, -dz / distance, -np.ones_like(x)))
        step = np.linalg.lstsq(jacobian, radius - distance, rcond=None)[0]
        cx, cz, radius = cx + step[0], cz + step[1], radius + step[2]
        if np.linalg.norm(step) < 1e-12:
            return float(cx), float(cz), float(radius)
    raise RuntimeError("Circle fit did not converge")


def fitted_profiles(angle: float, seed: int) -> Iterator[tuple[np.ndarray, tuple[float, float, float]]]:
    """Restart the noise stream for each angle to pair profiles by seed and index."""
    ideal_mm = TRUE_RADIUS_MM * arc_directions(angle)
    rng = np.random.default_rng(seed)
    for _ in range(N_MONTE_CARLO):
        points = synthetic_profile(rng, ideal_mm)
        yield points, fit_circle_geometric(points)


def main() -> None:
    diameters = np.fromiter(
        (2 * radius for _, (_, _, radius) in fitted_profiles(ARC_DEGREES, SEED)),
        dtype=float,
    )
    true_d = 2 * TRUE_RADIUS_MM
    mean_d = diameters.mean()
    sd_um = 1000 * diameters.std(ddof=1)
    print(f"true diameter          : {true_d:10.4f} mm")
    print(f"mean fitted diameter   : {mean_d:10.4f} mm   (mean error {1000 * (mean_d - true_d):+.2f} um)")
    print(f"noise SD per axis      : {1000 * NOISE_SIGMA_MM:10.1f} um")
    print(f"fitted diameter SD     : {sd_um:10.2f} um")
    print(f"twice the SD (k=2)     : {2 * sd_um:10.2f} um   [simulated noise only]")
    print()
    print("Over a short arc, changes in the fitted centre can offset changes in radius.")
    print("This spread describes one simulated profile at a time. The model excludes")
    print("calibration, linearity, thermal and fixturing effects.")


if __name__ == "__main__":
    main()
