# How much of a circle do you need?

[Atelier](../README.md) · [Numerical results](../data/arc-study.csv) · [Python implementation](../demos/arc_study.py)

A short arc can fit several circles whose centres and diameters are quite different. This experiment changes the visible angle while keeping the number of points and the noise model fixed. It tests how the estimator behaves under those assumptions. A minimum acceptable angle for an instrument would require separate evidence.

![At 30 and 180 degrees the mean radial RMS residual rounds to 4.99 µm. The fitted diameter standard deviation falls from 33.94 to 0.80 µm.](arc-coverage.png)

*Matplotlib plot of the [pooled results](../data/arc-study.csv). The two arcs are schematic. The values come from 6,000 synthetic profiles per angle.*

## What stays fixed

The reference circle is 152.4 mm in diameter. Each profile samples 800 equally spaced angles, including the endpoints. Independent Gaussian noise with zero mean and a standard deviation of 5 µm is added to each of two Cartesian coordinates.

For each arc the generator starts from the same three seeds, `20260703`, `20260704` and `20260705`. Each produces 2,000 profiles. Reusing the draws across angles pairs the perturbations. There are **24,000 fits across four angles**, with 6,000 profiles per angle. Holding the point count fixed means that wider arcs have lower angular sampling density.

## Two checks on the fit

1. **Estimate the centre.** An algebraic circle gives the starting estimate. Geometric least squares then fits two centre coordinates and a radius to the noisy points. The diameter is twice the fitted radius.
2. **Supply the true centre.** For the same noisy points, estimate the diameter as twice the mean distance to the true centre. This leaves only the radius to estimate. In practice any external centre would have its own error.

Each fitted profile also gives a radial root mean square (RMS) residual. For each point, take its distance from the fitted centre, subtract the fitted radius, square the difference, average over the profile and take the square root. Average the resulting RMS values over profiles. This statistic and the sample standard deviation of the fitted diameters answer different questions.

## An independent calculation

For small, isotropic perturbations, a first-order approximation predicts the parameter covariance from the geometry alone. With coordinates ordered as sine and cosine, one row of the design matrix J is `[sin θ, cos θ, 1]`. For the fitted diameter, take twice the coordinate noise standard deviation times the Euclidean norm of the last row of the pseudoinverse of J.

| Arc | Simulated diameter SD | First-order prediction | Known-centre control |
| --- | ---: | ---: | ---: |
| 30° | 33.943 µm | 34.293 µm | 0.355 µm |
| 60° | 8.327 µm | 8.410 µm | 0.354 µm |
| 120° | 1.946 µm | 1.962 µm | 0.351 µm |
| 180° | 0.804 µm | 0.810 µm | 0.350 µm |

On a short arc, translating the centre along the symmetry axis can compensate for a change of radius. The fit can therefore remain close to the points while the fitted diameter moves. With the true centre supplied, the first-order prediction simplifies to `2 × 5 / √800 ≈ 0.354 µm` for every angle.

The 30° to 180° ratio of diameter standard deviations is 42.24 from the unrounded pooled results. The three single-seed ratios are 41.30, 42.03 and 43.42. These are estimates for the stated noise model and geometry. They are not improvement factors for a physical scanner.

## Reading the output

The [CSV](../data/arc-study.csv) has 12 seed-level rows and four pooled rows. The pooled rows summarise the underlying profile results and must not be counted as new trials. Report diameter SD in micrometres. The mean diameter error is signed relative to the reference. A residual close to zero is insufficient evidence of an unbiased diameter.

The original 60° demonstration reports one standard deviation of about 8.23 µm and twice that value, 16.47 µm. A multiplier of two is a reporting convention here. It cannot turn this noise-only calculation into a complete uncertainty budget or establish 95% coverage for every distribution.

## Repeat the checks

The reference environment used Python 3.12.10 and NumPy 2.4.3. Matplotlib 3.10.8 was used for the figure. Run the commands from the repository root.

```bash
python -B demos/circle_fit_monte_carlo.py
python -B demos/arc_study.py
python -B -m unittest discover -s tests -v
python -B demos/render_arcs.py
```

The study prints CSV to standard output. The [figure generator](../demos/render_arcs.py) reads the saved results and writes [the comparison image](arc-coverage.png). Numerical rounding and font rendering can vary by environment.

## Sources and limits

- [Al-Sharadqah and Chernov, *Error analysis for circle fitting algorithms*, equation 51](https://arxiv.org/pdf/0907.0421#page=15) gives the leading-order covariance used to check the free-centre fit.
- [Hopp, NISTIR 5501, *The Sensitivity of Three-Point Circle Fitting*](https://www.nist.gov/publications/sensitivity-three-point-circle-fitting) treats the three-point problem. The figures above come from the many-point calculation in this repository.
- [NIST, Algorithm Testing](https://www.nist.gov/pml/sensor-science/dimensional-metrology/algorithm-testing) describes reference testing with simulated data. This demonstration has not undergone NIST evaluation.

A full instrument study would also require an uncertainty model for calibration, reference geometry, surface response, environment and other influences. The independent example does not reproduce the thesis mesh comparison.
