# Assignment 2: Fractal Generation Documentation

A binary recursive tree, built with Shapely, whose growth is shaped by two spatial influences with different roles:

- **Influence A: attractor steering.** Each branch turns part of the way toward an attractor point. This changes the growth state that is passed on to the children.
- **Influence B: obstacle pruning.** A candidate segment that intersects an obstacle disc is rejected, and the whole subtree behind it is never grown. This is a geometric stopping condition.

![Combined result](images/combined.png)

## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Geometric Influences](#geometric-influences)
- [Parameters & Seeds](#parameters--seeds)
- [Appearance Mapping](#appearance-mapping)
- [Experiments](#experiments)
- [Challenges and Solutions](#challenges-and-solutions)
- [Development Record](#development-record)
- [AI Assistance Record](#ai-assistance-record)
- [References](#references)

---

## Pseudo-Code

### Algorithm Specification

- **Intention:** Grow a readable, tree-like branching structure, then show how two spatial rules can bend it toward a goal (attractor) and cut it where it would enter a forbidden region (obstacle).
- **Inputs and representation:** Planar coordinates `(x, y)` in drawing units. Headings in degrees, counterclockwise from +x (90° points up). Depth is an integer that counts upward from `0` at the root, and `max_depth` is inclusive. The scene holds a Shapely `Point` (attractor) and a Shapely `Polygon` (obstacle disc, made with `Point.buffer`). The output is a list of `{"geometry": LineString, "depth": int}` records.
- **Rules (per call):** stop check → random draws → jitter → influence A → candidate segment → influence B → record → two children.
- **Constraints:** Recursion must end even with the influences on: `depth` grows by 1 and `length` is multiplied by `length_scale < 1` on every call, and the settings wrapper caps `max_depth` at 10. The root is never rejected, so a design always exists. Every heading and length stays finite.
- **Evidence:** With jitter off and both influences off, `max_depth = 0, 1, 2` gives 1, 3 and 7 segments (the binary rule `2^(n+1) − 1`). Two runs with the same seed give identical records.

### Function contracts

| Function | Inputs | Expected return |
| --- | --- | --- |
| `generate_fractal` | Position, heading, length, depth, settings, scene, random generator | New list of `{"geometry": LineString, "depth": int}` records; `[]` when nothing is produced |
| `growth_rule` | Start point, heading, length, depth, settings, scene | Finite `(angle, length)` after attractor steering (unchanged if A is off) |
| `accept_segment` | Candidate LineString, depth, settings, scene | `False` if B is on and the candidate intersects the obstacle; otherwise `True` |
| `build_design` (supplied) | Settings, scene | A fresh run seeded with `random.Random(seed)` |
| `draw_result` | Axes, records, scene, settings, view | Draws segments (colour and width by depth) and the active reference geometry |

### Pseudo-code

```
function GENERATE_FRACTAL(start, angle, length, depth, params, scene, rng):
    # Base cases (progress: depth +1, length × scale < 1 every call)
    if depth > max_depth or length < min_length:
        return []

    # Random draws are always made, in the same order, before any spatial test
    jitter      ← rng.uniform(−angle_jitter, +angle_jitter)
    child_seeds ← [rng.getrandbits(32), rng.getrandbits(32)]

    angle ← angle + jitter
    (angle, length) ← GROWTH_RULE(start, angle, length, depth, params, scene)   # influence A
    if length < min_length: return []

    tip       ← ENDPOINT(start, angle, length)        # Shapely rotate + translate
    candidate ← LineString([start, tip])

    if not ACCEPT_SEGMENT(candidate, depth, params, scene):                     # influence B
        return []                                     # prune this branch and its subtree

    records ← [ {geometry: candidate, depth: depth} ]
    for side in (+1, −1):                             # left child, right child
        child_angle  ← angle + side × angle_change    # inherits the influenced heading
        child_length ← length × length_scale
        records ← records + GENERATE_FRACTAL(tip, child_angle, child_length, depth + 1,
                                             params, scene, Random(child_seed[side]))
    return records


function GROWTH_RULE(start, angle, length, depth, params, scene):      # influence A
    if not influence_a_on: return (angle, length)
    d       ← distance(start, attractor)               # Shapely Point.distance
    bearing ← atan2(attractor − start)
    diff    ← wrap_to_(−180,180](bearing − angle)
    falloff ← 1 / (1 + d / attract_radius)
    angle   ← angle + attract_strength × falloff × diff
    length  ← min(length, d)                           # do not overshoot the attractor
    return (angle, length)


function ACCEPT_SEGMENT(candidate, depth, params, scene):             # influence B
    if not influence_b_on or depth = 0: return True
    return not candidate.intersects(obstacle)          # Shapely intersection test
```

The four study cases come from the same `BASE_PARAMS` and `SCENE`. Only the flags `influence_a_on` and `influence_b_on` change: (off, off), (on, off), (off, on), (on, on).

---

## Technical Explanation

**One call creates one segment.** It starts at `start_point`, goes in direction `angle` and has length `length`. If that segment is accepted, the call then starts two recursive calls at its tip. The records are combined by list concatenation (parent first, then the left subtree, then the right subtree), and no global list is used.

**State passed to a child:** the tip of the parent (new start point), the parent's *final* heading ± `angle_change` (24°), the length multiplied by `length_scale` (0.74), the depth + 1, and a child-specific random generator. Because children branch from the heading *after* influence A, the steering adds up from one generation to the next. That is why the canopy visibly bends instead of just tilting.

**Why it stops:** there are three base cases:

1. `depth > max_depth`, the generation limit (with a hard cap of 10 in `build_design`).
2. `length < min_length`, a geometric limit: length shrinks geometrically, `L_n = 40 · 0.74^n`, so it always eventually drops below 2.
3. Rejection by the obstacle, a spatial stop that ends a whole subtree.

**Mathematical principles.** Without influences, this is a self-similar binary tree. Each subtree is a scaled (×0.74) and rotated (±24°) copy of the whole. The number of segments at depth `n` is `2^n`, so the total for an inclusive `max_depth = N` is `2^(N+1) − 1` (1023 for N = 9). The total height of the trunk path is bounded by the geometric series `40 · (1 − 0.74^10) / (1 − 0.74) ≈ 146` units. Influence A is a discrete version of turning toward a target with a gain that depends on distance. Influence B is a set-membership test (`LineString ∩ Polygon ≠ ∅`).

**Controlled randomness.** A single generator shared by the whole tree would make results depend on the *order* of the draws. Pruning one branch would then shift the random values of every branch that comes after it. To avoid this, each call draws its jitter and two child seeds *before* any spatial test, and gives each child its own `random.Random(child_seed)`. The random values of a branch therefore depend only on its path from the root. So in the four cases, the differences come from the influences, not from reshuffled randomness.

The supplied scaffold provided `endpoint`, `build_design` and the drawing setup. I designed the branching rule, the stop conditions, the seed-per-branch scheme and both influences. The scheme of a binary tree with ±angle and length scaling is the classic recursive tree from the course examples and L-system literature.

---

## Geometric Influences

### Influence A: attractor steering (changes growth parameters, in `growth_rule`)

- **Query:** `Point(start).distance(attractor)` and the bearing from the branch start to the attractor at `(85, 150)`.
- **Response:** turn the heading by `0.45 · falloff · diff`, with `falloff = 1 / (1 + d/60)`. At `d = 60` the pull is halved (22.5 % of the angular gap). Far away it fades out, and near the attractor it approaches 45 % of the gap. Length is capped at `d`, so tips do not overshoot the target.
- **Small expected result:** the root starts at `(0, 0)`, heading 90°. The bearing is `atan2(150, 85) ≈ 60.5°`, so `diff ≈ −29.5°` and `d ≈ 172`. Then `falloff ≈ 0.26` and the turn is about −3.4°: the trunk leans slightly right. Higher branches are closer, so they turn more and more toward the attractor. The canopy sweeps toward the upper right.
- **Role:** *where* the structure grows. It changes the direction of every branch but never removes any (A only keeps 1023 segments).

### Influence B: obstacle pruning (accepts or rejects, in `accept_segment`)

- **Query:** `candidate.intersects(obstacle)`, where the obstacle is `Point(40, 105).buffer(14)`, a disc polygon.
- **Response:** if it intersects, the segment is rejected. `generate_fractal` returns `[]` for that call, so no record is created and no children are grown: the entire subtree disappears. Depth 0 is always accepted.
- **Small expected result:** a segment from `(30, 100)` to `(50, 100)` passes 5 units from the centre, which is inside the 14-unit radius, so it is rejected. A segment from `(0, 0)` to `(0, 40)` is far from the disc, so it is kept.
- **Role:** *whether* the structure grows in a region. It never bends anything, it only cuts. Because it acts on whole subtrees, a cut near the trunk removes many more segments than a cut near the tips.

### Combined effect

The two influences have opposite kinds of effect: A gathers growth toward a target, while B carves an empty "shadow" behind the obstacle. The obstacle sits between the tree and the attractor. So when both are on, the attractor steers more branches *into* the obstacle, and more of them get pruned. B alone removes 221 segments (802 kept), while A + B removes 293 (730 kept). The result is a canopy that reaches for the attractor but is split around the obstacle, with an empty wedge behind it.

---

## Parameters & Seeds

The scene and all settings are shared by every case. Only the influence flags change. Each run also writes `images/<case>.json` with the full parameters, the scene WKT and the segment counts.

| Figure | Init | Depth | Angle Δ | Length L | Scale s | Active influences | Seed | Notes |
|---|---|---:|---:|---:|---:|---|---|---|
| Baseline | (0,0), 90° | 9 | ±24° | 40 | 0.74 | None | 26 | jitter ±6°, min_length 2 → 1023 segments |
| A only | (0,0), 90° | 9 | ±24° | 40 | 0.74 | A | 26 | attractor (85,150), strength 0.45, radius 60 → 1023 segments |
| B only | (0,0), 90° | 9 | ±24° | 40 | 0.74 | B | 26 | obstacle disc centre (40,105), r = 14 → 802 segments |
| A + B | (0,0), 90° | 9 | ±24° | 40 | 0.74 | A and B | 26 | same scene → 730 segments |

Common view limits for all four images: `x ∈ [−150, 150]`, `y ∈ [−5, 175]`.

```python
RUN = dict(seed=26, max_depth=9, angle_change=24.0, length_scale=0.74, angle_jitter=6.0,
           influence_a_on=True, influence_b_on=True)
```

---

## Appearance Mapping

- **Colour → recursion depth** (`viridis`, from dark purple at the trunk to yellow at the tips). The generations can be read directly, and in the pruned cases you can see *at which depth* the obstacle cut a branch: a missing patch of yellow means a late cut, a missing patch of green means an early one.
- **Line width → recursion depth** (`4.0 · (1 − depth/max_depth) + 0.4`). The trunk is thick and the twigs are thin, as in real trees, so the hierarchy stays readable even when 1000 segments overlap. Deeper segments are drawn first so the thick structure stays on top.
- **Reference geometry is drawn only when its influence is active:** a gold star for the attractor and a translucent red disc for the obstacle. This way each image shows exactly what affected its geometry.
- The export is clean: axes off, zero margins, `bbox_inches="tight"`, 300 dpi.

---

## Experiments

| Baseline (no influence) | A only (attractor) |
|---|---|
| ![Baseline](images/baseline.png) | ![A only](images/A_only.png) |
| *Self-similar binary tree, close to symmetric. Only the ±6° jitter breaks the symmetry. 1023 segments (2^10 − 1).* | *Same seed and segment count, but the steering adds up from generation to generation: the canopy sweeps toward the star and the tips gather on the upper-right side.* |

| B only (obstacle) | A + B (combined) |
|---|---|
| ![B only](images/B_only.png) | ![Combined](images/combined.png) |
| *The disc cuts a mid-level branch on the right. Its whole subtree disappears and leaves a gap in the canopy. 802 segments.* | *The attractor pulls branches into the obstacle, so more subtrees are pruned (730 segments) and the canopy splits into two lobes around the disc.* |

- **Prediction:** A alone would bend the tree without changing its segment count. B alone would remove a local patch. Combined, B would remove *more*, because A pushes growth toward the obstacle placed in front of the attractor.
- **Observation:** confirmed. Segments per depth for B only: `[1, 2, 4, 7, 13, 25, 50, 100, 200, 400]`; for A + B: `[1, 2, 4, 7, 12, 23, 46, 91, 182, 362]`. The first cut happens at depth 3 in both cases, and the extra losses in A + B appear from depth 4 on.
- **Random draws:** they are controlled by per-branch seeds (see Technical Explanation). That is why the unpruned branches in B only look exactly like those in the baseline.
- **Sensitivity:** with `attract_strength = 0.6` the whole canopy collapsed onto one side (see Development Record). The design is most sensitive to the strength of the attractor and to how close the obstacle is to the trunk: an obstacle that touches a depth-1 branch removes half the tree.
- **Final selection:** the combined case (A + B), shown at the top of this README.

---

## Challenges and Solutions

- **Challenge:** pruning changed the random values of unrelated branches, because one shared generator was consumed in a different order.
  - **Solution:** every call draws its values first and gives each child its own `random.Random(seed)`, so the randomness of a branch depends only on its path from the root.
- **Challenge:** the first attractor setting (strength 0.6, attractor at (70, 120)) was too strong. The tree collapsed into a one-sided fan and no longer read as a tree.
  - **Solution:** I reduced the strength to 0.45 and moved the attractor further away, to (85, 150), so the pull is gentle on the trunk and stronger only near the canopy.
- **Challenge:** the first obstacle (radius 22 at (−30, 75)) cut a depth-1 branch and removed half of the tree. In the combined case it was never touched, because the attractor steered growth away from it.
  - **Solution:** I made it smaller (r = 14) and placed it on the path between the tree and the attractor, so both influences interact.
- **Challenge:** the recursion had to be guaranteed to end even with spatial stopping.
  - **Solution:** three independent base cases (depth, minimum length, rejection), plus the `max_depth ≤ 10` cap in `build_design`.

---

## Development Record

- **Intention and prediction:** I investigated how a *steering* rule (changes direction, keeps all branches) and a *pruning* rule (keeps directions, removes branches) act on the same recursive tree, and expected their combination to remove more than pruning alone when the attractor lies behind the obstacle. The starting approach is the classic recursive binary tree; the branching values, stop conditions, seed-per-branch scheme and both influences are my design decisions.
- **Meaningful revision:** scene and attractor tuning.

  ```diff
  -    "attract_strength": 0.6,
  -    "attractor": Point(70.0, 120.0),
  -    "obstacle": Point(-30.0, 75.0).buffer(22.0),
  +    "attract_strength": 0.45,
  +    "attractor": Point(85.0, 150.0),
  +    "obstacle": Point(40.0, 105.0).buffer(14.0),
  ```

  Before: A only collapsed the canopy, B only removed 511 of 1023 segments by cutting a depth-1 branch, and A + B was not pruned at all (1023 segments), so the two influences did not interact. After: a visible lean, a local cut (802), and a real interaction (730).
- **Checks:**
  - *Recursion trace:* with jitter 0 and no influences, `max_depth` 0/1/2 gives 1/3/7 segments, as predicted by `2^(N+1) − 1`.
  - *Spatial queries:* the root (`depth 0`) is always accepted. A segment through the disc centre is rejected, and one far away is accepted. At the root, the attractor turn is about −3.4°, as computed above.
  - *Repeatability:* two runs with seed 26 give the same records and the same segment counts.
- **Study conclusion:** A changes the shape without changing the number of segments. B changes the number of segments without bending anything. Together, A sets *where* growth goes and B decides *what survives there*, so their effects add up. I selected strength 0.45, radius 60, and an obstacle of r = 14 at (40, 105).
- **Learning and limitations:** I now have a clearer grasp of how recursive growth terminates reliably through depth increments and length_scale decay, and how passing an independent random.Random(seed) to each child keeps the tree's randomness consistent across the four test cases even when branches are pruned. I also see the difference between modifying the growth state (steering the heading toward the attractor) and enforcing a geometric stopping condition (pruning a segment and its entire subtree on obstacle intersection). As a limitation, the obstacle rejects whole segments instead of trimming them at the boundary or steering around it, and clamping segment length to distance near the attractor can push branches below min_length and stop them prematurely. Finally, the attractor only affects heading and length rather than branching rate or spread angle, and tuning attract_strength, attract_radius, and angle_jitter together still feels empirical.

---

## AI Assistance Record

### Tools and Scope

- **Interface / model:** Claude (Anthropic), model Claude Opus 5.5, used in agent mode (chat with file access to the repository and code execution), 28 November 2026.
- **Purpose and affected parts:** explanation of the brief, implementation of `generate_fractal`, `growth_rule`, `accept_segment`, `draw_result` and the four-case `main()` in `fractal_generator.py`, tuning of the scene parameters, and the first draft of this `README.md`.

### Selected Interactions

1. **Implementation request.**
   - *Prompt:* "voici le sujet faisons le" ("here is the brief, let's do it"), with `BRIEF.md` attached and the starter `fractal_generator.py` read from the repository.
   - *Response:* a binary recursive tree, with an attractor in `growth_rule` and obstacle pruning in `accept_segment`, independent on/off flags, and an automatic export of the four cases.
   - *Contribution:* every TODO function in `fractal_generator.py`, and `main()`, which was rewritten to loop over `CASES`.
   - *Decision:* I accepted the direct recursive design with per-child RNG seeds so that untouched branches stay identical between baseline and B_only, as well as the depth == 0 guard keeping the trunk intact. I adapted the scene coordinates (attractor at (85, 150) and obstacle at (40, 105)), steering parameters (attract_strength = 0.45, attract_radius = 60.0), and distance clamping (min(length, distance)) so the branches clearly curve toward the attractor without overshooting it. I rejected clipping intersecting segments at the obstacle boundary and kept whole-segment boolean pruning (not candidate.intersects(...)) to keep the spatial stopping rule simple and deterministic.
2. **Per-branch seeding.**
   - The agent proposed giving each child its own `random.Random(seed)`, drawn before the spatial tests, so that pruning does not shift the random values of other branches (BRIEF: "Pruning can change later random draws").
   - *Decision / check:* I compared B_only against baseline using the exported PNGs and segments_per_depth counts to confirm that pruning removes intersecting branches and their subtrees while leaving untouched branches identical. I also checked A_only and combined against baseline to verify that steering bends branches toward the attractor without breaking reproducibility (seed = 26) and that the root segment (depth = 0) is preserved.
3. **Parameter tuning.**
   - The agent rendered the four cases, observed that the first attractor was too strong and that the obstacle did not interact with it, and revised the scene (see the diff in the Development Record).
   - *Check:* the segment counts went from 1023 / 1023 / 512 / 1023 to 1023 / 1023 / 802 / 730.

### Checks and learning

The agent ran the 1/3/7 segment check and the repeatability check. I ran python fractal_generator.py myself in the acd environment and got 1023 / 1023 / 802 / 730 segments, which matches the values reported above. I looked at the four images and confirmed that A bends the tree without removing branches, B removes a region, and A + B removes more because the attractor pushes branches into the obstacle. I still find the tuning of the attractor parameters somewhat empirical.

---

## References

- **Shapely Manual**: [https://shapely.readthedocs.io/en/stable/manual.html](https://shapely.readthedocs.io/en/stable/manual.html)
- **Matplotlib Pyplot Tutorial**: [https://matplotlib.org/stable/tutorials/introductory/pyplot.html](https://matplotlib.org/stable/tutorials/introductory/pyplot.html)
- **L-Systems**: [https://en.wikipedia.org/wiki/L-system](https://en.wikipedia.org/wiki/L-system)
- Course examples on recursive trees (Advanced Computational Design, SDU), for the basic ±angle / length-scaling branching scheme.
