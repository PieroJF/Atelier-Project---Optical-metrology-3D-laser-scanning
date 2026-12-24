# Inside the inspection study

[Atelier](../README.md) · [Interactive viewer](https://pieroscv.com/projects/atelier-metrology/#synthetic-viewer) · [Thesis figures](https://pieroscv.com/projects/atelier-metrology/#figures)

I designed an inspection system for machined steel cylinders as my MSc project at the University of Birmingham. My work covered the mechanical assembly, the Python measurement pipeline and the evaluation in simulation. The design still needs physical validation.

[![A synthetic reference mesh and its simulated points aligned in the viewer. The divider separates the two representations.](synthetic-comparison.png)](https://pieroscv.com/projects/atelier-metrology/#synthetic-viewer)

*Illustration from the web viewer. The browser generates the sleeve. The observations below refer to a separate research part.*

## Could the system see the whole surface?

I ran the virtual inspection at 62 axial positions. On the fine mesh, all the inner probe directions returned data at one station. At the next, the bore had widened beyond the range of that probe setting. The inside returned nothing over the last four stations.

| Valid observations | Station A | Neighbouring station B |
| --- | ---: | ---: |
| Inside, coarse mesh | 100% | 30.8% |
| Inside, medium mesh | 100% | 0% |
| Inside, fine mesh | 100% | 0% |
| Outside, all three meshes | 100% | 100% |

The inside percentages count probe directions. The outside percentages count surface points. They answer a coverage question. The change at station B also shows why I kept the mesh resolution attached to each result.

In the fine sweep, 452 of 7,310,365 evaluated points lay more than 10 µm from their reference mesh. The RMS distance was 2.49 µm, close to the injected noise standard deviation of 2.5 µm. Most of the points came from the outside. That aggregate could look good while sections of the bore went unobserved.

[Compare the three resolutions](https://pieroscv.com/projects/atelier-metrology/#coverage) · [Watch the recorded cutaway](https://pieroscv.com/projects/atelier-metrology/#thesis-scan)

## Which geometry did the fit recover?

I checked a separate simulation using three resolutions of the same CAD solid. The virtual scanner followed the surface provided to it, including the facets of the coarser meshes. To check dimensional agreement, I compared the fitted diameters with the nominal CAD dimensions.

| Resolution | RMS distance to the corresponding mesh | Mean absolute diameter error against CAD |
| --- | ---: | ---: |
| Coarse | ≈ 2.5 µm | 143.0 µm |
| Medium | ≈ 2.5 µm | 16.4 µm |
| Fine | ≈ 2.5 µm | 1.8 µm |

The first metric uses six stations. The second uses four uninterrupted outer sections. Each resolution had one run with its own noise seed. These observations cannot isolate every contribution or certify the performance of a scanner.

To check centre estimation, I applied a 50 µm offset to the virtual part and fitted the four uninterrupted outer profiles. The fitted centres recovered shifts of 49.9–50.1 µm. This was a control with a known answer, independent of the full-length coverage check.

[Inspect the offset comparison](https://pieroscv.com/projects/atelier-metrology/#offset-test) · [Try a noiseless reference experiment](mesh-reference.md)

## What did the engineering review catch?

**SolidWorks.** The simplified assembly made a support appear seated. The mating surfaces revealed a gap and a misalignment. After I moved the supports, I checked their contact and alignment while preserving volume and the overall envelope. Six CAD checks passed for that change.

**ROS 2.** I checked the data arriving at each station during motion replay. A completed trajectory could leave a station empty. I recorded those gaps separately so a missing reading could never be mistaken for zero error.

**CloudCompare.** Comparing points with their mesh helped check whether the simulated sampling followed that surface. For the diameter question I needed a second reference, the nominal solid.

[View the engineering screenshots](https://pieroscv.com/projects/atelier-metrology/#screenshots)

## What a reader can verify

The [mesh example](../demos/mesh_reference.py) tests reference choice. The [arc experiment](engineering-notes.md) tests estimator spread. Both run with independently generated data. The repository contains no original research point coordinates, manufacturing drawings, machine model or acquisition code.
