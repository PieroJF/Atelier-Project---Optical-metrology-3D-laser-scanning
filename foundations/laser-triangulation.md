# Laser triangulation and surface effects

On a curved surface, the ends of a projected stripe can disappear from the
camera image. A circle may still fit the surviving points closely. How much
of the original arc did those points cover?

## From an image to a profile

A laser illuminates the surface and a detector observes the return from a
different position. As the surface moves in depth, the image of the illuminated
region moves across the detector. Calibration relates that image position to
coordinates in the sensor frame.

- A **point sensor** tracks a spot and reports a distance. To build a contour,
  the system also needs the positions at which it acquired those distances.
- A **line profiler** projects a sheet of light. Its intersection with the
  surface forms a stripe. In a geometric camera model, a ray through each
  detected stripe location intersects the calibrated laser plane to give a
  profile point. Combining profiles into a 3D surface requires their relative
  poses.

Some systems tilt the lens or detector to bring the laser plane into focus
across the field. In the idealised **Scheimpflug** arrangement, the extensions
of the object, lens and image planes meet along a common line.
[Álvarez and colleagues](https://doi.org/10.3390/s21030765) describe one
calibration method for this geometry.

## Reading a sensor specification

| Specification | What to establish for the intended measurement |
|---|---|
| Stand-off and depth range | Identify the housing datum and the near and far limits. Check where the manufacturer defines the nominal distance. |
| Profile width and pitch | Check how both vary with depth. Count usable points across the feature after masking and filtering. |
| Resolution and repeatability | Identify the axis, target, exposure, bandwidth and averaging used for each value. |
| Linearity | Identify the reference, interval and test surface. Convert any percentage of range to length before comparing it with observed deviations. |
| Acquisition rate | Check the rate at the required exposure. During motion, verify the spacing and timing of successive profiles. |

The choice between a spot and a line depends on the required contour, optical
access and how well the relative positions are known. A single stripe samples
only the visible portion of a section. Inferring roundness over the full
circumference requires additional coverage.

## Checks on reflective or machined surfaces

| Observation | Possible mechanism | Check |
|---|---|---|
| Missing points at one end of a profile | A specular return misses the receiver, saturates it or is blocked by the part | Inspect intensity and validity flags. Check both the illumination path and the viewing path. |
| Fine structure in the stripe shifts its apparent centre | Speckle from coherent light scattered by a rough surface | Compare repeat exposures at one position with scans after a small lateral displacement on a uniform reference. |
| Two stripe candidates at one image location | Secondary reflections in a groove or bore | Inspect the raw image and compare views from another angle. |
| A height step coincides with a finish change | Uneven illumination or reflectance shifts the detected stripe centre | Scan a reference with known geometry across the finish transition. |
| The profile changes slowly over time | Thermal drift in the optics, mounting or part | Log temperatures and measure a stable reference throughout the session. |

[Dorsch, Häusler and Herrmann](https://doi.org/10.1364/AO.33.001306) analyse
the dependence of speckle uncertainty on optical parameters.
[NIST experiments with a laser spot probe](https://www.nist.gov/publications/performance-evaluation-experiments-laser-spot-triangulation-probe)
illustrate how to investigate the influence of the target and the setup.

## What happens to a fitted diameter?

Record the angular span and gaps in the valid data before and after filtering.
If filtering removes the ends of an arc, the remaining points can have smaller
residuals while constraining the radius less tightly. Compare repeated diameter
estimates and deviations from a calibrated reference over the intended range
of surfaces and orientations.

The [Atelier arc study](../demos/arc_study.py) varies angular span at a fixed
point count. It isolates the effect of geometry under an assumed noise model.
Real dropouts can also change point count, spacing and which parts of a
surface contribute to the fit. Include those effects in the
[measurement review](measurement-uncertainty.md) when the evidence warrants it.
