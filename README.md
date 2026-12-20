# Bessy Jordana — ACD-E26 Portfolio

[Open my portfolio website][portfolio-site]

[portfolio-site]: https://advancedcomputationaldesign-sdu.github.io/acd-e26-portfolio-jordana27/

## Overview

This portfolio documents four computational design studies developed for Advanced Computational Design at SDU. Across the series, I investigate how simple rules and continuous fields generate form: wave fields that become colour and topography, a recursive tree shaped by spatial influences, and heightmap surfaces that are panelized and carried by branching supports. I worked in Python with NumPy, Shapely and Matplotlib, and in Grasshopper with Python 3 components. In every study I changed one parameter at a time, kept seeds fixed, and compared the results side by side.

## Assignments

### [A1: Parametric RGB Composition and 3D Surfaces](A1/)

![A1 RGB composition](A1/images/my_pattern.png)

In A1, I combine two perpendicular sine waves with different frequencies into an RGB composition, with a third diagonal wave in the blue channel. The average of the two waves becomes the height of a matching coloured surface, so peaks show where the waves reinforce each other. I varied the horizontal frequency (2, 4 and 6) and selected 4, which gives the most balanced interference grid.

### [A2: Exploring Fractals through Recursive Geometric Patterns](A2/)

![A2 combined tree](A2/images/combined.png)

In A2, I grow a binary recursive tree with Shapely and shape it with two influences that work differently. An attractor steers the branches, changing where the tree grows without removing anything (1023 segments). An obstacle disc prunes whole subtrees, changing what survives (802 segments). Combined, they remove even more (730), because the attractor pulls branches into the obstacle. Each branch has its own random seed, so the four cases stay directly comparable.

### [A3: Adaptive Surface Panelization](A3/)

![A3 panel layout after 16 passes](A3/images/1x1_pass16.png)

In A3, I panelize a heightmap-driven NURBS surface in Grasshopper. My rule adds a grid line through the strip with the largest area-weighted misfit. Starting from a single panel reached the same worst gap as a 3 × 2 start (0.116 vs 0.115) with 27 % fewer panels (80 vs 110). I also found that measuring the gap at one point per panel hides how badly large panels fit, until they are split.

### [A4: Parametric Structural Canopy](A4/)

![A4 complete canopy](A4/images/canopy_full.png)

In A4, I design a canopy driven by a heightmap and built from three Python 3 components in Grasshopper. The roof is refined into 49 quad panels, and recursive supports, written as a `Branch` class, grow up from the ground and attach to shared panel corners. All 13 contacts were verified within tolerance. Comparing branch angles of 30° and 45° showed that the angle controls how wide the supports spread, not how many contacts they make.

## Highlights

- **Technique:** controlled comparisons, with one parameter changed per study and fixed seeds so the differences come from the design, not from randomness.
- **Best result:** the A4 canopy, which reuses the A3 surface and panel refinement and connects it to recursive supports.
- **Next step:** measure panel fit at several points instead of only the centroid, which would make the A3 refinement, and the A4 roof built on it, more reliable.
