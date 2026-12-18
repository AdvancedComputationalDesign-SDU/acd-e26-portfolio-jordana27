# Assignment 3: Adaptive Surface Panelization

![A surface panelized with a non-uniform UV grid](images/a3_brief_image.png)

## Objective

Build a **heightmap-driven NURBS surface** in Rhino 8 Grasshopper with Python 3. Start with a regular quad layout. Use the measured fit of the panels to decide where to add one whole U or V grid line per pass. Compare how different starting grids develop over successive refinement passes.

## Table of Contents

- [Learning Goals](#learning-goals)
- [Tasks](#tasks)
- [Getting Started](#getting-started)
- [Implementation Guidance](#implementation-guidance)
- [Submission Guidelines](#submission-guidelines)
- [Resources](#resources)
- [Academic Integrity and AI Tool Use](#academic-integrity-and-ai-tool-use)
- [Contact](#contact)

## Learning Goals

- Map a **height field** onto a grid of points and interpolate a NURBS reference surface.
- Measure **panel fit** from the gap between a quad’s area centroid and the closest point on the reference surface.
- Trace how **strip scores** determine where to insert a U or V grid line.
- Compare **refinement from different starting grids** using the largest sampled gap and the panel count.

## Tasks

### Implement Your Design

1. <a id="1-build-the-reference-surface-and-coarse-layout"></a>**Build the reference surface and coarse layout.**
   - Generate a height field with NumPy. Lift a flat XY point grid along Z and interpolate one NURBS reference surface through the lifted points with `rs.AddSrfPtGrid`.
   - Sample the surface at regular UV intervals. Use each cell's four corners in cyclic order to create an individual NURBS quad with `rs.AddSrfPt`. Start with a small regular grid, such as the starter’s 3 × 2 layout.
   - Measure each quad's fit. Find the panel surface's area centroid with `rs.SurfaceAreaCentroid` and measure its distance to the closest point on the reference surface. Record the gap in model units and the panel area. Use `rs.SurfaceArea` for the area.
2. <a id="2-choose-where-to-insert-one-grid-line"></a>**Choose where to insert one grid line.**
   - Group the panels into U strips and V strips. Choose one rule that scores a whole strip from its panel gaps and, if useful, its panel areas. Choose a fit tolerance in model units. Use the same scoring rule and tolerance in both directions.
   - A starting point is **area × excess gap**. For each panel, multiply its area by the part of its gap above `fit_tolerance`. Panels at or below tolerance contribute zero. Add those contributions to score the strip. You may use a different rule. Explain what your score favors and how you break ties.
   - Find the highest-scoring strip across both directions. Insert the midpoint of that strip’s UV interval. For example, if the winning U interval is 0.50 to 0.75, insert U = 0.625.
   - Each pass adds one line across the full grid. Keep the existing UV values, then rebuild and score the quads on the same reference surface. Stop when every panel meets the fit tolerance.

<a id="3-compare-pass-limits-and-starting-grids"></a>

### Compare Results

Test at least two regular starting grids. Include a single quad (`u_count = 1`, `v_count = 1`) and one denser grid, such as the starter’s 3 × 2 grid. Show each starting grid at pass 0 and choose later checkpoints that reveal how your rule behaves as refinement progresses. For example, you could compare pass limits 0, 2, 4, 8, and 16. Use shared checkpoints where they help compare the grids.

Keep the reference surface, scoring rule, fit tolerance, viewpoint, and color scale fixed across the comparison. If refinement stops early, show the last layout and explain why it stopped.

### Document Your Work

In `README.md`, record the passes actually completed, total quad count, number of panels over tolerance, and largest sampled gap at each checkpoint. Explain how the starting grid affected where your rule inserted lines, where gaps remained, and how much fit improved as the panel count grew.

<a id="starter-and-grasshopper-setup"></a>

## Getting Started

### Environment and First Run

Open the supplied `adaptive_surface_panelization.gh` definition in Rhino 8 Grasshopper. Both Python 3 Script components contain their starter code. Use item access for the inputs and read the TODO messages from `out` on the first run. Keep the code in each component in sync with its matching `.py` file.

### Starter Files

| File or folder | Purpose |
| --- | --- |
| [`adaptive_surface_panelization.gh`](adaptive_surface_panelization.gh) | Starter definition with the surface and panelization components wired together. |
| [`surface_generation.py`](surface_generation.py) | Lift the point grid and construct the reference surface. |
| [`adaptive_panelization.py`](adaptive_panelization.py) | Generate quads, measure fit and refine the layout. |
| `README.md` | Your report and checkpoint comparisons. |
| `BRIEF.md` | Course brief. Keep this file and its supplied figure. |
| `images/` | The supplied brief figure and your layout and refinement views. |

## Implementation Guidance

### Workflow

| Component and starter | Inputs | Outputs |
| --- | --- | --- |
| [Surface Generation](surface_generation.py) | `width`, `depth`, `uv_spacing`, `height_scale` | `surface`, `lifted_points` |
| [Adaptive Panelization](adaptive_panelization.py) | `surface`, `u_count`, `v_count`, `pass_limit`, `fit_tolerance` | `panel_surfaces`, `panel_errors` |

1. Complete `build_surface` and check the lifted points and reference surface. The `uv_spacing` input controls the starting point grid in model units.
2. The reference `surface` is already wired to the second component. Complete `build_layout` and check that `u_count = 3`, `v_count = 2`, and `pass_limit = 0` give six quads.
3. Keep a number slider wired to `fit_tolerance`. The supplied slider is set to 0.10 model units. The script requires a nonnegative value from Grasshopper. Write one rule in `score_strip` and use it in `insert_division`. Use `pass_limit` to select each checkpoint.
4. Use the wired Gradient and Custom Preview to color panels by `panel_errors`. Keep the Gradient bounds fixed across all comparison views. Turn off the Script component's preview for the colored views.
5. Save your completed definition as `adaptive_panelization.gh` for submission.

### Checks

- **Surface and coarse layout.** Verify one known height-to-Z sample and the coarse quad count. Four U and three V samples give 3 × 2 quads.
- **Strip decision.** Trace one decision from the panel gaps to the inserted UV value. Check that the new list is sorted, keeps both endpoints, and adds one quad row or column per inserted line.
- **Refinement cost.** Re-score the rebuilt layout and compare the remaining gaps with the cost in added panels. A 3 × 2 grid goes from 6 to 8 to 12 panels if you insert U first and V second.

### Optional Explorations

You may add helper functions or extra inputs and outputs to either Python 3 Script component. For example, outputting the selected strip and its score can help you inspect a refinement decision.

## Submission Guidelines

### What to Submit

- `surface_generation.py`, `adaptive_panelization.py`, and your finished `adaptive_panelization.gh` with both scripts in their matching components.
- Your completed `README.md` with the settings, scoring rule, checkpoint comparison, Development Record, source credits and AI Assistance Record or a statement of non-use.
- The comparison views in `images/`.

### Development Record

Trace one strip decision from the panel gaps to the chosen U or V value. Use your checkpoint measurements to explain how the starting grids affected the fit and the number of panels. If a run stopped early, refer to its last layout and explain why.

<a id="submission-checklist"></a>

### Before You Submit

- [ ] Reopen the finished Grasshopper definition and verify that the component code matches the two submitted scripts.
- [ ] Reproduce both starting grids and their checkpoint layouts using the settings in your report.
- [ ] Check that the figures display in `README.md` and that the report includes your Development Record, sources and AI disclosure.
- [ ] Push the report, scripts, finished definition and figures to your individual repository before the deadline.

## Resources

- [Original A3 assignment brief](https://github.com/AdvancedComputationalDesign-SDU/Assignment3_Template/blob/c7860984758b519f56afb856168db19746988b81/BRIEF.md)
- [RhinoScriptSyntax reference](https://developer.rhino3d.com/api/RhinoScriptSyntax/)
- [Grasshopper Python scripting](https://developer.rhino3d.com/guides/scripting/scripting-gh-python/)

## Academic Integrity and AI Tool Use

AI assistance is optional; no paid service is required. Explanations, feedback, debugging, refactoring, and implementation assistance are permitted. You remain responsible for submitted code, tests, figures, mathematics, and writing, including adapted or manually retyped generated material.

In your **AI Assistance Record**:

1. **Tools and scope:** Name each interface, model/version where known, approximate date, mode (chat, autocomplete, or agent), and affected parts of the submission.
2. **Selected interactions:** Include two or three consequential interactions where available: actual prompts or agent instructions, relevant response/code excerpts, and enough context to interpret them. Report fewer if fewer occurred. Summarize routine autocomplete with a representative accepted change when there was no prompt.
3. **Contribution and decision:** Identify the affected file/block and a before/after excerpt, diff, or commit. Explain what you accepted, adapted, or rejected and why. If assistance was conceptual only, say so. Credit an AI-supplied initial approach and explain how you developed it. An AI error or rejected suggestion is not required.
4. **Checks and learning:** State an expectation you can explain, a result you personally inspected, your conclusion, and what you learned or still question. Distinguish agent-written tests or agent-executed commands from your own interpretation. For agents, identify affected files or the relevant diff and retained changes. Reuse Development Record evidence where relevant.

A complete conversation history is not routinely required. Remove credentials and private personal information from excerpts. If you used no AI, state that explicitly and complete the same Development Record.

Permitted AI use itself attracts no penalty; students using no AI can meet every criterion. Prompt quantity or an AI-generated reflection alone does not establish understanding. Describe the actual development process and credit generated contributions. Cite original sources as well as acknowledging AI, and respect licenses.

Conceptual discussion and feedback are welcome. Your individual submission must represent your decisions and understanding; do not copy another student's solution or share a complete solution for others to submit. The [SDU generative AI rules](https://sdunet.dk/en/undervisning-og-eksamen/uddannelse/vejledning/gai) and course examination rules apply.

## Contact

Email the instructor or use the course forum for questions about the brief. For help with your implementation, include the relevant file or code excerpt, what you tried, and what you observed.
