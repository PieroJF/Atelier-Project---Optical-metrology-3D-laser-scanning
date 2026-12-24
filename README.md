# Atelier · Optical metrology

**[Piero Flores López](https://www.linkedin.com/in/piero-jesus-flores-lopez/)** · MSc Robotics, University of Birmingham

I designed a laser inspection system for machined steel cylinders in SolidWorks and wrote its measurement pipeline in Python. A virtual scan revealed a blind spot inside the part while the outside still looked complete.

**[Explore the 3D viewer](https://pieroscv.com/projects/atelier-metrology/#synthetic-viewer)** · [Read the case study](https://pieroscv.com/projects/atelier-metrology/) · [Run the experiments](#run-the-experiments)

[![Cutaway of a synthetic point cloud. Cyan points trace the sleeve and amber rings reveal its bore. Open the interactive viewer on pieroscv.](docs/synthetic-sleeve.png)](https://pieroscv.com/projects/atelier-metrology/#synthetic-viewer)

*The viewer generates a fictional sleeve in your browser. Drag to rotate, adjust the cutaway, or choose Compare to line up the mesh and the points. The thesis used a different part.*

## What the scan missed

I tested the design in simulation. Three checks changed how I interpret a scan.

| Question | What I found |
| --- | --- |
| [Did the probe see the whole bore?](https://pieroscv.com/projects/atelier-metrology/#coverage) | Near the end of the fine mesh, the share of valid inner readings fell from 100% to zero between neighbouring stations. The outer surface still returned data at both. |
| [How close were the points to the intended shape?](https://pieroscv.com/projects/atelier-metrology/#mesh-study) | The points followed each mesh to about **2.5 µm RMS**. The mean absolute diameter error against the nominal solid fell from **143.0 to 1.8 µm** as I refined the mesh. |
| [Could I recover a known offset?](https://pieroscv.com/projects/atelier-metrology/#offset-test) | I shifted the virtual part by 50 µm. Fitting circles to four uninterrupted outer sections recovered **49.9–50.1 µm** of that shift. |

These checks address coverage, geometry and centre estimation. Physical validation remains open. [See the evidence and its limits](docs/case-study.md).

## Run the experiments

The examples below use generated geometry and noise. They illustrate the measurement problems without using the research scans.

### 1. Can every point lie on the mesh and still give the wrong diameter?

Run this example with Python alone.

```bash
python demos/mesh_reference.py
```

Take the midpoint of each side of a regular polygon inscribed in a circle 20 mm in diameter. The distance from every sample to its own edge rounds to zero. Yet the 12-sided polygon gives a fitted diameter of **19.3185 mm**. With 96 sides the fit reaches **19.9893 mm**.

[Geometry and derivation](docs/mesh-reference.md) · [Four resolutions](data/mesh-reference.csv) · [Tests](tests/test_mesh_reference.py)

### 2. Can a close fit hide an unstable diameter?

With the same noise level and 800 points per profile, the diameter varied over **40 times more** at 30° than at 180°. When I fixed the centre at its true location, most of that difference disappeared.

[![Synthetic circle fits. Both arcs have a mean radial RMS residual of 4.99 µm. Diameter standard deviation is 33.94 µm at 30 degrees and 0.80 µm at 180 degrees.](docs/arc-coverage.png)](https://pieroscv.com/projects/atelier-metrology/#arc-study)

**[Try all four angles](https://pieroscv.com/projects/atelier-metrology/#arc-study)** · [Calculation and controls](docs/engineering-notes.md) · [Results by seed](data/arc-study.csv)

From the repository root, use Python 3.12 in a virtual environment. The [reference environment](requirements.txt) includes NumPy for the fits and Matplotlib for the chart.

```bash
python -m pip install -r requirements.txt
python demos/circle_fit_monte_carlo.py
python demos/arc_study.py
python -m unittest discover -s tests -v
```

The [60° example](demos/circle_fit_monte_carlo.py) runs 2,000 fits. The [four-angle study](demos/arc_study.py) prints a CSV. Compare its `pooled` rows with the saved results. Each combines three seeds for a total of 6,000 trials. The [tests](tests/test_arc_study.py) also check the fitted diameters against a first-order prediction. To regenerate the chart, run [`python demos/render_arcs.py`](demos/render_arcs.py).

## Engineering notes

- [From SolidWorks to ROS 2 and CloudCompare](docs/case-study.md)
- [Laser triangulation and surface effects](foundations/laser-triangulation.md)
- [Measurement uncertainty and repeatability](foundations/measurement-uncertainty.md)
- [A worked uncertainty budget and decision near a limit](docs/uncertainty-primer.md)

## Scope and credit

The editable CAD, production drawings, sensor configuration, original point clouds and acquisition software remain private. The code and CSV files in this repository cover the independent examples only.

[How to cite this software](CITATION.cff) · [MIT licence](LICENSE) · [More of my work](https://pieroscv.com/projects/)

When citing a result, please include the revision and name the experiment you ran.
