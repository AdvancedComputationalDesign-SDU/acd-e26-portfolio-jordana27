# Assignment 3: Adaptive Surface Panelization

## Run Instructions

[Download my Grasshopper definition](adaptive_panelization.gh)

1. Open Rhino. This was developed in Rhino 9 (evaluation); the brief targets Rhino 8, and the scripts use only `rhinoscriptsyntax` and NumPy, which are available in both. Type `Grasshopper` and open `adaptive_panelization.gh`.
2. **Heightmap to Surface** group: the sliders `width`, `depth`, `uv_spacing` and `height_scale` feed the **Surface Generation** Python 3 Script component (`surface_generation.py`). It outputs the reference `surface` and the `lifted_points`. NumPy is installed automatically on first run (`#r: numpy`).
3. **Surface to Panels** group: `surface` passes through a `Srf` parameter into **Adaptive Panelization** (`adaptive_panelization.py`), together with `panels_u` (u_count), `panels_v` (v_count), `pass_limit` and `fit_tolerance`. It outputs `panel_surfaces` and `panel_errors`, and its `out` panel prints one line per pass plus a summary.
4. `panel_errors` drives a Gradient (L0 = 0, L1 = `color_limit` = 0.6) whose colours go to the Custom Preview. The preview of both script components is turned off for the coloured views.
5. **To reproduce a checkpoint:** set `panels_u` / `panels_v` to 3 / 2 or 1 / 1, and `pass_limit` to 0, 2, 4, 8 or 16. Leave every other slider as listed under Settings. Images were captured from the Top view (`Zoom Extents`) with `ViewCaptureToFile`, scale 2.

## Algorithm

```text
build_surface(width, depth, spacing, height_scale)          # surface_generation.py
    nu = max(4, round(width / spacing) + 1); nv likewise for depth
    s, t = normalised meshgrid (indexing="ij")
    h = bump(0.30, 0.65, narrow) + 0.6·bump(0.75, 0.30, wide) + 0.25·sin(2πs)·cos(πt)
    h = (h − min) / (max − min)                    # 0..1
    Z = height_scale · h
    points in U-major order → rs.AddPoints, rs.AddSrfPtGrid((nu, nv), points, degree 3)

build_layout(surface, grid)                                  # adaptive_panelization.py
    sample_grid: rs.EvaluateSurface at every normalised (u, v) in the grid
    for each cell (i, j):
        corners = P[i][j], P[i+1][j], P[i+1][j+1], P[i][j+1]   # cyclic order
        panel = rs.AddSrfPt(corners)
        area  = rs.SurfaceArea(panel)
        gap   = |rs.SurfaceAreaCentroid(panel) − closest point on surface|   # measure_gap

score_strip(panels, tol) = Σ area · max(0, gap − tol)

insert_division(layout, tol)
    for every U strip i and V strip j: score, worst excess gap, interval width
    best = max by (score, worst excess, width, U before V, lower index)
    if best.score == 0: return None
    insert the midpoint of best's interval into that direction's sorted list

main loop
    layout = build_layout(start grid)
    repeat pass_limit times:
        stop if every gap ≤ tol
        grid = insert_division(layout); layout = build_layout(grid)
```

**What the score favours.** Area × excess gap measures roughly how much panel area is out of tolerance, weighted by how far out it is. Panels within tolerance contribute nothing, so the rule never spends lines on strips that already fit. Weighting by area favours strips where large panels are bad. Lines therefore go first where a big panel spans a bump, rather than where a tiny panel is slightly off. The rule is the same in U and V, with the same tolerance.

**Tie-break.** If scores are equal: larger single excess gap → wider interval → U before V → lower strip index.

**One decision (3 × 2 start, pass 1, tolerance 0.10).** At pass 0 the six panels have areas of about 400 units² each (20 × 20 footprint, slightly more because of the tilt). Two panels are over tolerance. The worst panel is (i = 2, j = 0), with gap 0.5197 (the orange panel bottom right in `3x2_pass00.png`).

- Its contribution is about 400.6 × (0.5197 − 0.10) = **168.15**.
- **V strip 0** ([0, 0.5]) contains that panel plus two panels within tolerance, so it scores 168.15.
- **U strip 2** ([0.667, 1]) contains the same panel and one panel within tolerance, so it ties at 168.15.
- The worst excess gap is also equal (same panel), so the tie is decided by **interval width**: 0.5 > 0.333. V wins.
- Inserted value: (0 + 0.5) / 2 = **V = 0.25**. New V list `[0.0, 0.25, 0.5, 1.0]`: sorted, both endpoints kept, one row of 3 quads added (6 → 9).

**Checked in Grasshopper.** `panel_errors` read from a Panel, with 3 × 2 and `pass_limit = 0` (order i outer, j inner):

| (0,0) | (0,1) | (1,0) | (1,1) | (2,0) | (2,1) |
| --- | --- | --- | --- | --- | --- |
| 0.0340 | 0.1210 | 0.0133 | 0.0843 | **0.5197** | 0.0644 |

Only two panels are over 0.10: (2,0) and (0,1), which is the top-left panel at 0.121. (0,1) adds only about 400 × (0.121 − 0.10) ≈ 8.4 to U strip 0 and V strip 1. That is far below 168.15, so the decision is unchanged:

| Strip | Score |
| --- | --- |
| U0 | ≈ 8.4 |
| U1 | 0 |
| U2 | **168.15** |
| V0 | **168.15** |
| V1 | ≈ 8.4 |

The tie between U2 and V0 is broken by width, and V = 0.25 is inserted.

## Settings

| Setting | Value |
| --- | --- |
| Height field, amplitude and XY footprint | Two Gaussian bumps (narrow at (0.30, 0.65), wider at (0.75, 0.30)) plus a sine/cosine wave, rescaled to 0..1; amplitude `height_scale = 2.0`; footprint 60 × 40 model units |
| Source point spacing and resulting sample counts | `uv_spacing = 1.0` → 61 × 41 = 2501 lifted points; degree-3 NURBS via `rs.AddSrfPtGrid` |
| Starting U and V quad counts for each run | 3 × 2 and 1 × 1 |
| Fit tolerance (model units) | 0.10 |
| Grasshopper gradient bounds | 0 to 0.6 (fixed for every image; gaps ≥ 0.6 are fully red) |
| Strip ranking and tie-break | Σ area · max(0, gap − 0.10); ties → larger worst excess gap → wider interval → U before V → lower index |

## Comparison

Same surface, rule, tolerance, Top viewpoint and colour scale (green = 0, red = 0.6) in every image. White patches in the denser images are viewport lighting highlights, not data.

### 3 × 2 start

| Pass limit | Passes completed | Quad count | Panels over tolerance | Largest sampled gap |
| --- | --- | --- | --- | --- |
| 0 | 0 | 6 | 2 | 0.5197 |
| 2 | 2 | 12 | 7 | 0.2593 |
| 4 | 4 | 20 | 8 | 0.3865 |
| 8 | 8 | 42 | 7 | 0.4571 |
| 16 | 16 | 110 | 2 | 0.1146 |

| Pass 0 | Pass 2 | Pass 4 |
| --- | --- | --- |
| ![](images/3x2_pass00.png) | ![](images/3x2_pass02.png) | ![](images/3x2_pass04.png) |
| **Pass 8** | **Pass 16** | |
| ![](images/3x2_pass08.png) | ![](images/3x2_pass16.png) | |

### 1 × 1 start

| Pass limit | Passes completed | Quad count | Panels over tolerance | Largest sampled gap |
| --- | --- | --- | --- | --- |
| 0 | 0 | 1 | 1 | 0.1760 |
| 2 | 2 | 4 | 4 | 0.5930 |
| 4 | 4 | 8 | 6 | 1.2323 |
| 8 | 8 | 24 | 12 | 0.8835 |
| 16 | 16 | 80 | 2 | 0.1160 |

| Pass 0 | Pass 2 | Pass 4 |
| --- | --- | --- |
| ![](images/1x1_pass00.png) | ![](images/1x1_pass02.png) | ![](images/1x1_pass04.png) |
| **Pass 8** | **Pass 16** | |
| ![](images/1x1_pass08.png) | ![](images/1x1_pass16.png) | |

**Where the lines went.** Both starts concentrated lines in the same places: U ≈ 0.25–0.375 with V ≈ 0.625–0.875, and V ≈ 0.25–0.375. These are the tall narrow bump at (0.30, 0.65) and the wider bump at (0.75, 0.30). Flat regions kept large panels, for example U > 0.5 in the 1 × 1 run, which only ever has lines at 0.5 and 0.75.

**Where gaps remain.** No run met the tolerance everywhere. Every run stopped because it reached its pass limit, not because it converged. At 16 passes, both layouts still have 2 panels over 0.10. They sit at the narrow bump near (0.30, 0.65), the steepest part of the field: the lime cell in `3x2_pass16.png`, about one third across and two thirds up.

**How fit changed with panel count.** The largest gap doesn't fall steadily. For 1 × 1 it went 0.176 → 0.593 → 1.232 → 0.884 → 0.116, and the over-tolerance count rose before it fell. The gap is sampled at a single point, the area centroid. One huge panel averages the bumps out, so its centroid happens to land close to the surface, even though the panel is far from it elsewhere. Splitting reveals the real local mismatch. Scores behave the same way: after 1 × 1 pass 1 (score 182), the next winner scored 843. The sampled gap is only a reliable fit measure once panels are small compared with the features.

**Effect of the starting grid.** The 1 × 1 start reached the same final fit with fewer panels: 80 quads and a largest gap of 0.116, against 110 quads and 0.115 for 3 × 2. The 3 × 2 grid's initial lines (U = 1/3, 2/3; V = 0.5) were not placed by the rule. Because every line crosses the whole grid, those lines multiply the panel cost of every later insertion. The 1 × 1 start places every line where the score asks for it.

**Layout to keep.** 1 × 1 after 16 passes: practically the same worst gap as 3 × 2 after 16 passes, with 27 % fewer panels.

## Development Record

- **Prediction.** I expected the panels over the tall narrow bump at (0.30, 0.65) (top left of centre) to fit worst because it is the steepest peak in the height field. In fact, at 3 × 2 pass 0, the worst panel was bottom right (i = 2, j = 0, gap 0.5197) over the wider bump at (0.75, 0.30), while the top-left panel (0, 1) was only slightly over tolerance at 0.1210. It surprised me that the wider bump produced the larger gap first, because on a coarse 20 × 20 quad the narrow peak sits inside the cell without lifting its corners or centroid as strongly as the broader bump does.
- **Revision.**
  - The gradient upper bound started at 0.5, but the largest pass-0 gap was 0.5197, so the worst panels couldn't be told apart. I raised it to 0.6 and kept it fixed for all images.
  - The script component previews were initially drawn over the Custom Preview colours, tinting every panel red. I turned them off.
  - After the captures, I attached a Grasshopper Panel to `panel_errors` to check the six pass-0 values against the traced strip decision.
- **Checks.**
  - *Height-to-Z:* sample [30, 20] has h = 0.3099 → Z = 0.3099 × 2.0 = 0.6198, and the printed Z is 0.6199 (rounding of the printed h).
  - *Coarse quad count:* 3 × 2 with `pass_limit = 0` gives 6 quads (4 U × 3 V samples).
  - *Strip decision:* 3 × 2 pass 1, traced above. V = 0.25 inserted, list sorted with endpoints kept, 6 → 9 → 12 quads after pass 2 (V first both times, not the brief's U-then-V 6 → 8 → 12).
- **Conclusion.** I would keep the 1 × 1 layout after 16 passes because it reaches essentially the same maximum gap (0.1160 vs. 0.1146) with 80 quads instead of 110. I learned two main lessons from this: first, because every inserted UV line crosses the entire surface, starting with arbitrary coarse divisions (3 × 2) forces every later adaptive cut to subdivide extra panels in already-flat regions; second, measuring fit at a single point (the area centroid) can mask severe curvature on large panels until early splits expose the true local gap.

## AI Assistance Record

### Tools and Scope

- **Claude Code** (Anthropic desktop app, model Claude Opus 5.5), 3–4 December 2026, **agent mode** (it could read and write files on my computer and run commands).
- **Purpose:** writing the code, guidance on Rhino/Grasshopper, analysing my results, and drafting this README.
- **Affected parts:**
  - `surface_generation.py` and `adaptive_panelization.py`: written by the agent.
  - The Comparison analysis and this README: drafted by the agent from my results.
  - Running Grasshopper, choosing checkpoints, capturing images and reading results: done by me.

### Selected Interactions

**1. Writing both scripts.**

- *Prompt:* I attached the brief, both starter files and the `.gh` file, and wrote: "help me do this".
- *Response:* the agent wrote both scripts, including the area × excess gap score and the tie-break order (worst excess → width → U before V → index). It checked `score_strip` and `insert_division` with a plain-Python test using made-up panels, since Rhino can't run outside the app. That test crashed on a strip with no panels, so the agent added a guard.
- *Contribution:* all functions in both `.py` files (starter `raise NotImplementedError` → full implementations).
- *Decision and check:* I accepted the generated `surface_generation.py` and `adaptive_panelization.py` without code changes, but I reviewed the `score_strip` formula and tie-break logic before trusting the ranking. To check it in Rhino, I inspected the Z sample at [30, 20] (0.6199), verified the 6 quads at 3 × 2 pass 0, and read the six `panel_errors` values (0.5197 at (2, 0) and 0.1210 at (0, 1)), which matched the predicted tie at 168.15 and were consistent with V = 0.25 being inserted first. I concluded the pipeline matched the specification, though I still question how much a multi-point or maximum-deviation gap metric would change the early pass choices.

**2. Analysing the ten checkpoint runs.**

- *Prompt:* I pasted the `out` text of all ten runs ("voici les valeurs que j'ai obtenu").
- *Response:* the agent built the comparison tables. It pointed out that the lines cluster over the two bumps, and that the 1 × 1 gap rising before falling comes from measuring at the centroid only. It also noticed the exact tie in the first 3 × 2 decision.
- *Decision and check:* I checked the clustering and centroid-gap explanations directly against the captured Top-view images: the dense grid bands over (0.30, 0.65) and (0.75, 0.30), the large green panels left in flat regions (U > 0.5), and the green-to-red jump from `1x1_pass00.png` to `1x1_pass04.png` as the single panel split over the bumps. I still wonder how many additional passes past 16 would be needed for the last two lime cells at (0.30, 0.65) to drop below 0.10.

**3. Checking the captures.**

- The agent opened my images and counted the panels. It found that several files were mislabelled, and that some were empty because my disk was full. It renamed three files at my request; I redid the others.
- *Decision and check:* the mislabelling happened because I didn't check the `Quads:` line before capturing, and the empty files because my disk was full. I freed space and redid the six missing captures, and the agent checked the new images against the expected quad counts.
- *Learning:* always verify outputs against what Rhino actually shows rather than trusting them on paper; here, that means checking the quad count before each capture. Cross-checking the real `panel_errors` values confirmed that strip scores, tie-breaks and UV insertions behave as intended. Single-point gap checks match the spec, though multi-point or worst-case sampling might shift which strips get split early on.

---

## References

- RhinoScriptSyntax reference: `AddSrfPtGrid`, `AddSrfPt`, `EvaluateSurface`, `SurfaceClosestPoint`, `SurfaceArea`, `SurfaceAreaCentroid`, `SurfaceDomain`. https://developer.rhino3d.com/api/rhinoscriptsyntax/
- Grasshopper Python scripting guide. https://developer.rhino3d.com/guides/scripting/scripting-gh-python/
- NumPy: `meshgrid` (`indexing="ij"`), `linspace`, `exp`, `sin`, `cos`.
- Claude Code (Anthropic), see AI Assistance Record.
