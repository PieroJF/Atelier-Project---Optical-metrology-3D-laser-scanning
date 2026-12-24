# A zero residual against the wrong reference

[Atelier](../README.md) · [Run the example](../demos/mesh_reference.py) · [Results](../data/mesh-reference.csv)

A circle and an inscribed polygon touch at the vertices. Halfway along any edge, the gap is greatest. A point exactly on that edge is therefore a useful test of what a distance statistic actually checks.

## Experiment

I chose a circle with radius **10 mm** and regular polygons with 12, 24, 48 and 96 sides. For each polygon the program computes the midpoint of every edge. It measures each midpoint against its own finite segment and fits a circle to the complete set of midpoints with a free centre.

| Sides | Maximum distance to edge (mm) | Fitted diameter (mm) | Signed diameter error (µm) |
| ---: | ---: | ---: | ---: |
| 12 | 0.000000 | 19.318517 | −681.483 |
| 24 | 0.000000 | 19.828897 | −171.103 |
| 48 | 0.000000 | 19.957178 | −42.822 |
| 96 | 0.000000 | 19.989292 | −10.708 |

The distance in the second column is zero to the displayed precision. The last column is the fitted diameter minus the nominal 20 mm diameter. Every fit is undersized.

## Check it by hand

Draw a line from the centre to one vertex and a second line to the midpoint of the adjacent edge. The second line is perpendicular to that edge. The angle between the two lines is π / n for an n-sided polygon. The midpoint radius is the adjacent side of the right triangle.

- Midpoint radius = R cos(π / n)
- Fitted diameter = 2R cos(π / n)
- Signed diameter error = 2R [cos(π / n) − 1]

For a large n, the first nonzero term of the error is −Rπ² / n². Doubling the number of sides therefore reduces its magnitude by roughly a factor of four.

The program obtains the fit from the coordinates. The [tests](../tests/test_mesh_reference.py) check the result against the formula, exercise finite-segment projection and check that moving the centre does not change the diameter.

## What changes in the thesis study?

This construction is planar, noiseless and deliberately samples midpoints. All samples share the same radius. Real surface sampling can hit any point along a facet, and the choice of projection, fit and reference affects the result.

My [three-mesh study](https://pieroscv.com/projects/atelier-metrology/#mesh-study) used a virtual sensor and different geometry. Its point-to-mesh statistic was an RMS across six stations. Its diameter statistic was a mean **absolute** error across four outer sections. The toy example isolates the reference issue. It does not reproduce the numerical values in the thesis.

## Reproduce

Run from the repository root. This experiment uses only the Python standard library.

```bash
python demos/mesh_reference.py
python -B -m unittest discover -s tests -p test_mesh_reference.py -v
```

For a separate question about diameter variability when the visible portion of a circle changes, see [the arc study](engineering-notes.md).
