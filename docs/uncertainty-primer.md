# Measurement uncertainty for a fitted diameter

Two circles can follow the same short arc closely and still have very different
diameters. How much does a small residual tell us about the diameter we report?

The [Atelier examples](../README.md) let us answer that question for a particular
noise model. A measurement on a real part calls for more evidence. This guide
walks from the simulation to a small uncertainty budget and a decision near a
tolerance limit. The [working notes](../foundations/measurement-uncertainty.md)
give a shorter checklist.

## What the simulation measures

Each synthetic profile contains 800 points. The model adds independent noise
with a standard deviation of 5 µm per coordinate. Each profile yields one fitted
diameter. The [results table](../data/arc-study.csv) includes both the original
60° case and the pooled result for the same arc.

| Simulation | Profiles | Standard deviation of fitted diameters | Mean radial RMS residual |
|---|---:|---:|---:|
| [Single run](../demos/circle_fit_monte_carlo.py), seed `20260703` | 2,000 | 8.23 µm | 4.99 µm |
| [Arc study](../demos/arc_study.py), all three seeds pooled | 6,000 | 8.33 µm | 4.99 µm |

The pooled sample includes the first run. The two standard deviations estimate
the same quantity from different sample sizes. Pooling means computing the
standard deviation across all 6,000 diameters, including variation between runs.

The **radial residual** compares a point with its own fitted circle. We take
the root mean square (RMS) within each profile and then average across profiles.
The **diameter standard deviation** compares the estimates from different
profiles. With a short arc, a shift in the fitted centre can offset a change in
radius and leave the residuals almost unchanged.

As a check, the arc study uses a second estimator that knows the true centre.
The pooled diameter standard deviation at 60° then falls to 0.35 µm. This
calculation shows how much information the centre supplies. A centre estimated
from real data would carry its own uncertainty.

These simulations propagate assumed noise through a fit. More trials help
estimate the distribution under that model. A Type A evaluation of instrument
repeatability would require observations of the physical measurement process.
Doubling the simulated standard deviation alone cannot establish the expanded
uncertainty of a physical measurement.

## Define the result before collecting data

For a real part, specify the **measurand**, the quantity to be measured. For
example, a drawing might require a particular diameter in a defined section at a
reference temperature. Check that the sampling pattern, fitting criterion and
reference frame actually represent that quantity. A partial arc can miss form
deviations elsewhere on the section.

Document whether one profile or the mean of several complete measurements
produces the reported result. The display resolution describes the size of a
reading step. The measurement error is the difference between a measured value
and a reference value. Uncertainty characterises the dispersion of values that
the available information supports for the measurand.

## Evaluate the inputs

The [Guide to the expression of uncertainty in measurement](https://www.bipm.org/en/doi/10.59161/JCGM100-2008E)
uses **Type A** and **Type B** to describe how an uncertainty component was
evaluated. Either method can apply to the uncertainty of a correction.

**Type A** uses statistical analysis of a series of observations. Suppose
repeated, independent measurements under stable conditions give a sample
standard deviation `s`. The repeatability contribution is estimated by `s` for a
single result and by `s/√n` for a mean of `n` such measurements. Here `n` counts
independent measurements of the diameter. The 800 points in one fit do not
constitute 800 repeat measurements of diameter.

If all runs use one mounting, they say little about remounting. If all share a
calibration offset, averaging preserves that offset. Investigate significant
systematic effects, apply appropriate corrections and evaluate the uncertainty
of each correction.

**Type B** draws on other information, such as a calibration certificate,
physical bounds or prior knowledge. The following conversions depend on the
stated assumptions.

| Evidence | Interpretation | Standard uncertainty |
|---|---|---:|
| Certificate giving expanded uncertainty `U` and factor `k` | Same quantity and applicable conditions | `U/k` |
| Bounds `±a` | Uniform distribution across the interval | `a/√3` |
| Bounds `±a` | Symmetric triangular distribution with its peak at zero | `a/√6` |
| Reading rounded to a step `q` | Uniform rounding error between `−q/2` and `q/2` | `q/√12` |

Justify the distribution. A manufacturer's limit alone rarely describes how
values vary within that limit. Check whether the observed scatter already
includes rounding or mounting effects before adding separate terms.

## Combine contributions in the units of the result

Write the measurement model as `y = f(x₁, …, xₘ)`. For each input, calculate
its sensitivity coefficient `cᵢ = ∂f/∂xᵢ` at the estimated input values. The
first-order propagation formula for combined standard uncertainty is

```text
u_c²(y) = Σᵢ [cᵢ u(xᵢ)]² + 2 Σ_{i<j} cᵢ cⱼ cov(xᵢ, xⱼ)
```

For example, a temperature uncertainty in kelvin needs a sensitivity in µm/K
before it contributes to a diameter in µm. The thermal change of a length `L`
is approximately `α L ΔT` for a constant expansion coefficient `α` over a small
temperature range. The sign of the correction depends on how the model refers
the result to the reference temperature.

For uncorrelated inputs the covariance terms vanish. Otherwise their signs and
the sensitivities determine whether they increase or decrease the total.
If linearisation is inadequate, [Monte Carlo propagation](https://www.bipm.org/en/doi/10.59161/JCGM101-2008)
can carry a joint distribution through the full calculation. Its usefulness
still depends on the evidence for the inputs and their dependence.

### A two-term example

Consider a **hypothetical** result formed by averaging four independent readings
and applying a common additive calibration correction. Assume unit sensitivities,
uncorrelated inputs and negligible other effects for this calculation.

| Contribution | Evidence | Standard uncertainty in diameter |
|---|---|---:|
| Mean of four readings | A separate repeatability study gives `s = 6 µm` | `6/√4 = 3 µm` |
| Common correction | Certificate gives `U = 8 µm` at `k = 2` | `8/2 = 4 µm` |

The combined standard uncertainty is `u_c = √(3² + 4²) = 5 µm`. Only the first
term decreases with the number of readings. For an actual instrument, check
the [optical and surface effects](../foundations/laser-triangulation.md) and
test the assumptions behind any omitted terms.

The expanded uncertainty is `U = k u_c`. With a chosen coverage factor of 2,
this example gives `U = 10 µm`. A report could read **D = (50.045 ± 0.010) mm,
k = 2**, identifying the procedure and the four-reading mean. A coverage
probability near 95% requires an approximately normal output distribution and
a sufficiently reliable estimate of `u_c`. See [NIST Technical Note 1297,
section 6 and Appendix B](https://www.nist.gov/pml/nist-technical-note-1297).

## Decide what to do near a limit

Suppose the allowable diameter ranges from 49.950 to 50.050 mm. The full
tolerance width `T` is 100 µm. Our illustrative `U/T` is 10%. An organisation
can set this ratio as a design target. The ratio alone establishes neither
conformity of a part nor fitness of a gauge for every application.

Consider a rule that requires the entire coverage interval to lie inside the
specification to declare conformity. It declares nonconformity if the interval
lies wholly outside. Other results remain inconclusive under this rule.

- With constant symmetric `U = 10 µm`, a guard band of 10 µm at each end
  places the acceptance limits at 49.960 and 50.040 mm. The acceptance width
  is `T − 2U = 80 µm`.
- The reported 50.045 mm lies within specification, but its interval runs from
  50.035 to 50.055 mm. It crosses the upper limit, so the result is inconclusive.

A binary accept/reject procedure needs an explicit rule for these cases.
Agree on the rule, the consequences of each decision and the risks of false
acceptance and false rejection before inspection. [JCGM 106:2012](https://www.bipm.org/en/doi/10.59161/JCGM106-2012)
discusses the role of uncertainty in conformity assessment.

## Check the measurement process

A crossed [gauge repeatability and reproducibility study](https://itl.nist.gov/div898/handbook/mpc/section4/mpc41.htm)
can have several operators measure the same parts repeatedly in randomised
order. Estimate within-operator variation and differences among operators,
and check for part-by-operator interactions. Use calibrated references to
investigate bias and repeat checks over time to assess drift.

When reporting a percentage from a gauge study, give the variation measure,
multiplier and denominator. A percentage of total study variation and a
percentage of tolerance answer different questions. Neither can be substituted
directly for `U/T`.
