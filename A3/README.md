# Assignment 3: Adaptive Surface Panelization

[View assignment on GitHub](https://github.com/AdvancedComputationalDesign-SDU/Assignment3_Template/tree/c7860984758b519f56afb856168db19746988b81)

![A surface panelized with a non-uniform UV grid](images/a3_brief_image.png)

## Objective

Build a heightmap-driven NURBS surface in Rhino 8 Grasshopper with Python 3. Start with a regular quad layout. Use the measured fit of the panels to decide where to add one whole U or V grid line per pass. Compare how different starting grids develop over successive refinement passes.

---

## Repository Structure

Replace this README with the completed report from your A3 repository. Save your finished `adaptive_panelization.gh` beside `README.md`.

```text
A3/
├── index.md                           # Assignment navigation
├── README.md                          # Your project documentation
├── BRIEF.md                           # Assignment brief
├── surface_generation.py              # Reference surface
├── adaptive_panelization.py           # Panel layout and refinement
├── adaptive_surface_panelization.gh   # Starter Grasshopper definition
└── images/                            # Layouts and refinement comparisons
    ├── a3_brief_image.png            # Example from the assignment brief
    └── ...
```

## Run Instructions

In your report, explain how to open the definition and reproduce your starting grids and refinement checkpoints. Paste this Markdown link into that section so readers can download your finished model.

```md
[Download my Grasshopper definition](adaptive_panelization.gh)
```
