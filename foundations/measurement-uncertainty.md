# Measurement uncertainty and repeatability

Use this checklist when reviewing a diameter measurement. The
[practical guide](../docs/uncertainty-primer.md) works through an example from
the fit to a decision near a specification limit.

## What does the reported diameter represent?

Record the section, reference temperature, sampling pattern, fitting criterion
and treatment of missing points. State whether the result comes from one
profile, a mean of fitted diameters or a single fit to merged profiles. These
procedures can yield different results on the same part.

Keep three observations separate.

| Observation | Question it answers |
|---|---|
| Radial RMS residual | How closely do the sampled points follow their fitted circle? |
| Standard deviation across repeated diameters | How much do estimates vary under the conditions repeated? |
| Difference from a calibrated reference | How far is this result from the assigned value, given the uncertainty of the comparison? |

The [arc study](../demos/arc_study.py) illustrates the first two with synthetic
profiles. At 30° and 180° the mean radial RMS residual rounds to 4.99 µm in
both cases. With the centre fitted, the corresponding diameter standard
deviations are 33.94 and 0.80 µm across 6,000 profiles per angle. These values
describe how the fit responds to the assumed noise.

## What evidence supports the uncertainty budget?

For each input, record its estimate, units, evidence, standard uncertainty,
sensitivity coefficient and any covariance with other inputs.

| Input or effect | Evidence to look for | Check before combining |
|---|---|---|
| Repeatability | Repeated complete measurements under defined conditions | Use `s/√n` only for a mean of `n` independent results with common variance. Use `s` for one such result. |
| Reference correction | Applicable certificate with `U` and `k` | Convert to `U/k`. A shared correction persists across repeats. |
| Rounding | Reading step `q` | Use `q/√12` for uniform rounding over one step. Check for overlap with observed scatter. |
| Temperature | Temperature records, expansion coefficients and reference conditions | Convert to diameter units. Check whether the part and reference share a temperature error. |
| Mounting and operator | Repeat measurements after remounting and across operators | Check which effects the repeatability study already captured. |
| Surface and geometry | Reference comparisons across finishes, positions and arc spans | Check for systematic changes in coverage or bias. |

**Type A** uses statistical analysis of observations. **Type B** uses other
information. The classification follows the evaluation method. For example,
remounting can be assessed statistically in a dedicated experiment or from
prior knowledge if that is the available evidence. Monte Carlo propagation
can use inputs evaluated by either method.

## How was the result combined and used?

1. Apply corrections for significant known systematic effects and carry
   their uncertainties through the measurement model.
2. For a locally linear model with uncorrelated inputs, combine the
   sensitivity-weighted contributions as `u_c = √(Σᵢ [cᵢ u(xᵢ)]²)`. Include
   covariance terms for correlated inputs. Check the linear approximation.
3. Report the result with units. If quoting expanded uncertainty `U = k u_c`,
   state `k` and justify any claimed coverage probability.
4. Record the full tolerance width `T` and the agreed decision rule. A target
   such as `U/T ≤ 10%` is application-specific. A gauge R&R percentage uses
   its own measure of variation and denominator. Check both definitions
   before making comparisons.

For the evaluation methods and propagation equations, see
[NIST Technical Note 1297](https://www.nist.gov/pml/nist-technical-note-1297).
For acceptance limits and decision risks, see
[JCGM 106:2012](https://www.bipm.org/en/doi/10.59161/JCGM106-2012).
