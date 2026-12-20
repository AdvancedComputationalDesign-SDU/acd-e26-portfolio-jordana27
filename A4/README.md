# Assignment 4: Parametric Structural Canopy

![Complete canopy, reference settings](images/canopy_full.png)

*Complete canopy at the reference settings (Variation A): heightmap roof, 49 quad panels and three recursive supports. The small crosses are Grasshopper's point previews.*

## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Design Variations](#design-variations)
- [Challenges and Solutions](#challenges-and-solutions)
  - [Development Record](#development-record)
- [References and AI Acknowledgments](#references-and-ai-acknowledgments)
  - [AI Assistance Record](#ai-assistance-record)

---

## Pseudo-Code

The definition `parametric_canopy.gh` has three Python 3 components. The surface feeds both other components, and the panels pass their shared corners to the supports, so every support meets the roof at a panel corner.

```mermaid
flowchart LR
    S[Generate Surface] -->|surface| P[Generate Panels]
    S -->|surface| B[Generate Supports]
    P -->|attachment_targets| B
```

**Rhino version.** The definition was built and run in Rhino 9. I chose it because a free trial was available, and because I expected the latest version to be up to date and to run my work without bugs. The course's Rhino 8 starter file opened in it, and all three Python 3 components ran without changes to the starter's ports. The scripts rely on `rhinoscriptsyntax`, RhinoCommon and NumPy, and do not deliberately use any feature new in Rhino 9. The finished file has not been tested in Rhino 8. If it does not open there, the three `.py` files can be pasted into the original starter, with the `attachment_targets` wire and the settings listed under [Parameter Tables](#parameter-tables).

#### Generate Surface

[`surface_generation.py`](surface_generation.py)

- **Description:** builds a height field with NumPy, lifts a point grid and makes one NURBS surface.
- **Inputs:** `width`, `depth`, `uv_spacing`, `height_scale`. `base_height` is optional (default 3.0).
- **Outputs:** `surface`, `lifted_points`.
- **Assumptions:** the footprint starts at the world origin, with U along X and V along Y.

```text
nu, nv = number of grid points along width and depth (at least 4 each)
for each grid point (x, y):
    s = x / width, t = y / depth
    h = tall bump + wide low bump + gentle wave
rescale all h to the range 0..1
Z = base_height + height_scale * h
surface = degree-3 NURBS surface from the lifted grid
print expected Z and lifted point Z for one sample
```

#### Generate Panels

[`adaptive_panelization.py`](adaptive_panelization.py)

- **Description:** divides the roof into flat-edged quad panels and refines the strips that fit worst.
- **Inputs:** `surface`, `u_count`, `v_count`, `pass_limit`, `fit_tolerance`. The starter's `contact_points` input is not used.
- **Outputs:** `panel_surfaces`, `panel_errors`, `attachment_targets`.
- **Assumptions:** one sample per panel, at its centroid, represents its fit.

```text
grid = u_count x v_count equal divisions
build one panel per cell; gap = distance from panel centroid to roof
repeat up to pass_limit times:
    stop if every gap <= fit_tolerance
    score each U and V strip = sum(area * max(0, gap - fit_tolerance))
    split the strip with the highest score in half and rebuild
attachment_targets = all interior grid corners (each shared by 4 panels)
```

#### Generate Supports (OOP: `Branch` class)

[`branching_supports.py`](branching_supports.py)

- **Description:** grows recursive 3D supports whose tips attach to panel corners.
- **Inputs:** `surface`, `roots`, `length`, `angle`, `max_depth`, `seed`, `attachment_targets`, `program_volumes`. `attraction`, `tolerance` and `pipe_radius` are optional.
- **Outputs:** `support_curves`, `contact_points`. The script also calculates `branch_depths`, `contact_gaps` and `support_pipes`, which appear if ports with those names are added.
- **Assumptions:** with no `roots` connected, three roots are placed on the ground along the long axis. `program_volumes` was not used in this design.

```text
for each root:
    trunk = vertical Branch up to 45% of the roof height above the root
    trunk splits into 2 children with the given length

Branch.grow():                                   <-- class decision
    end    = start + direction * length
    reach  = 0.5 * length
    target = nearest free panel corner above the branch start
    if target is within reach:                        ATTACH
    else if end is above the roof or depth = max_depth:
        if target is within 2 * reach:                ATTACH
        else:                                         MISS
    else if end is outside the footprint:             MISS
    else:                                             SPLIT
        for each of 2 children:
            turn by angle (+/-15% random) in a seeded random direction
            lean toward the nearest free corner (attraction)
            child length = 0.75 * length
            child.grow()                         <-- recursion

ATTACH ends the branch on the corner and marks that corner as taken
prune every branch that does not lead to an attached tip
check each tip: gap to target and gap to roof must be <= tolerance
```

---

## Technical Explanation

Lengths are in model units.

1. **Heightmap generation.** The field adds two Gaussian bumps and a sine-cosine wave, then rescales the result to 0..1. Bump positions and widths are constants in `height_field()`. `height_scale` sets the exact height difference between the lowest and highest grid points.

2. **Point grid creation.** The 12 x 8 footprint with a spacing of 1 gives 13 x 9 = 117 points. Dividing x and y by the footprint size gives the field coordinates s and t in 0..1.

3. **Point grid manipulation.** Elevation is `Z = base_height + height_scale * h`. For sample [6, 4] at x = 6, y = 4:

   | h | Expected Z | Lifted point Z |
   | --- | --- | --- |
   | 0.3263 | 3.0 + 2.5 x 0.3263 = 3.8158 | 3.8158 |

   The grid's elevations run from 3.0 to 5.5, as the formula predicts.

4. **Surface construction.** `rs.AddSrfPtGrid` builds one degree-3 NURBS surface from the lifted grid.

5. **Tessellation.** The layout starts at 6 x 4 and gains one division per pass, wherever the area-weighted misfit is largest. Four passes give 7 x 7 = 49 panels. The 36 interior corners are passed to the supports. They are evaluated on the roof itself, so a tip on a corner is also on the roof.

6. **Support structure generation.** Each trunk starts a recursion in which every branch attaches, splits or misses. Taken corners cannot be reused, so later branches look for other corners. Two random values are used, the split direction and a small angle variation, and both come from `seed`.

### One traced instance

This is the first verified contact at the reference settings, as printed by the component:

| State or decision | Value |
| --- | --- |
| Depth, length | 2, 1.125 (= 1.5 x 0.75) |
| Start | (2.100, 4.393, 3.230) |
| Direction | (-0.320, -0.244, 0.915) |
| Decision | ATTACH to target #2: 0.433 away, within its reach of 0.562 |
| End | (1.996, 4.080, 3.914) |

Had the free corner been more than 0.562 away, this branch would not have attached in this way and could have split again. The result is visible on the left support:

![Contact detail](images/contact_detail.png)

*Contact detail from the Front view, with the smooth roof hidden. The yellow line and blue circle were added afterwards from the printed coordinates. The black outline is a helper rectangle drawn in Rhino.*

| Target | Gap to target | Gap to roof | Tolerance |
| --- | --- | --- | --- |
| Panel corner #2 | 0.000000 | 0.000000 | 0.01 |

The gap is zero because `grow()` ends an attached branch exactly on its target. The check is made separately, on the finished Rhino curve.

---

## Design Variations

The comparison changes only the branching `angle`.

### Parameter Tables

| Design | Height scale | Grid divisions | Branch length | Branch angle | Depth | Seed | Parameter being compared |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | 2.5 | 6 x 4, refined to 7 x 7 | 1.5 | **30** | 4 | 7 | angle (reference) |
| B | 2.5 | 6 x 4, refined to 7 x 7 | 1.5 | **45** | 4 | 7 | angle |

Fixed in both: `width` 12, `depth` 8, `uv_spacing` 1, `base_height` 3.0, `pass_limit` 4, `fit_tolerance` 0.05, `attraction` 0.4, `tolerance` 0.01, no pipes, default roots.

| Result | A: 30 degrees | B: 45 degrees |
| --- | --- | --- |
| Branches grown | 27 | 27 |
| Attached / split / missed | 13 / 12 / 2 | 13 / 12 / 2 |
| Kept after pruning | 25 | 25 |
| Verified contacts | 13 | 13 |
| Traced branch start | (2.100, 4.393, 3.230) | (2.010, 4.567, 3.147) |
| Traced branch end | (1.996, 4.080, 3.914) | (1.996, 4.080, 3.914) |

1. **Variation A, reference (30 degrees)**

   ![Variation A](images/canopy_A_angle30.png)

   The first branches stay fairly steep and the supports are narrow.

2. **Variation B, comparison (45 degrees)**

   ![Variation B](images/canopy_B_angle45.png)

   The first branches spread wider, most clearly on the right support. The roof, panels and trunks are unchanged.

**Observation.** The angle changed the shape of the supports but not the number of branches or contacts. The traced branch starts in a different place in each run and still attaches to the same corner. This fits the rule: the attraction pulls children toward free corners, and attached tips end exactly on a corner, so both reduce the effect of the angle.

---

## Challenges and Solutions

**Empty inputs.** On the first run, Generate Surface stopped with `TypeError: '<=' not supported between instances of 'NoneType' and 'int'`. The inputs had no sliders connected, so they arrived as `None`. The scripts now use a default value and print a note naming each empty input.

**Recursion that stopped too early.** In an early offline test, every first-level branch attached immediately, so changing the seed had no effect. The reach was as long as the branch itself. Reducing it to half the branch length made the branches split further before attaching.

**Panel fit.** After four passes, 27 of the 49 panels are still over the 0.05 tolerance, and the largest gap is 0.2406. Refinement stopped at `pass_limit`, not because the fit was reached. A higher limit would add divisions, and would also move the corners that the supports attach to.

### Development Record

- **Intention and prediction:** before trying 45 degrees, I thought the branches would look closer and cleaner. In the result they spread wider instead, and the number of branches and contacts stayed the same.
- **Meaningful revision:** the reach rule in `Branch.grow()`.

  ```python
  # before
  reach = self.length
  # after
  reach = CAPTURE_RATIO * self.length   # CAPTURE_RATIO = 0.5
  ```

  In the offline test with 3 roots and depth 3 at 30 degrees, this increased the branches grown from 9 to 13.
- **Checks:** expected and lifted Z agree at 3.8158, 13 of 13 attached tips are within tolerance, and the traced branch ends on target #2.
- **Study conclusion:** the angle controls how wide the supports spread, not how many contacts they make. I choose 45 degrees because the supports are easier to see in the views.
- **Learning and limitations:** I have a good grasp of the class concept: each `Branch` object stores its own data, such as its start point, direction, length and depth. I also understand the logic of the recursion: one branch generates two child branches, which repeat the process until they reach a stopping condition. The connection between the components is still a bit unclear to me. I am not entirely sure yet how to extract the panel corners automatically, match them to the right supports and make the branches snap onto them accurately.

---

## References and AI Acknowledgments

- Assignment 3 (own earlier work): height field, surface construction and panel refinement were reused in Generate Surface and Generate Panels.
- The course's Assignment 4 brief, report template and Grasshopper starter file.
- Claude Code, as described in the record below.

### AI Assistance Record

#### Tools and Scope

- **Tool:** Claude Code in the Claude desktop app, model Claude Opus 5.5, agent mode, 15 December 2026.
- **Written by the AI:** the new supports script with its `Branch` class, the changes to the two A3 scripts, the offline test, and the first draft of this README. It also worded the decision notes below from my short answers and from what we did in the session. It also proposed the overall design (panels pass corners to supports).
- **Done by me with AI guidance:** pasting the scripts, wiring the Grasshopper definition, setting the sliders, running it in Rhino and taking the screenshots. The AI cropped the screenshots and labelled the contact detail.

#### Selected Interactions

**1. Writing the components**

- **Request:** "Write all three", after the AI had described its suggested design.
- **Response and contribution:** all three `.py` files. The central new part is `Branch.grow()` in `branching_supports.py`:

  ```python
  if target and gap <= reach:
      self._attach(ctx, index, target, ...)
  ...
  else:
      self._split(ctx, end)
  ```

- **Check:** the AI ran an offline test with stand-in geometry. I then ran the definition in Rhino, where 13 contacts were verified.
- **Decision and learning:** I accepted the proposed design without changing its rules. I wired it in Grasshopper, ran it in Rhino at 30 and 45 degrees, and captured the views and printed results for both. The AI pointed out which output lines to compare.

**2. Fixing the empty-input error**

- **Request:** I pasted the `NoneType` error with "generate surface says this".
- **Response and contribution:** the AI explained that the inputs were not connected and added a `port()` function that supplies defaults:

  ```python
  value = globals().get(name)
  if value is None:
      print(f"Note: '{name}' has no input, using default {default}")
      return default
  ```

- **Check:** after pasting the new version, the component ran and its output showed the note for `base_height`.
- **Decision and learning:** I learned that a Grasshopper input needs valid data or a default value. Without one the component stops, and the components after it have nothing to work with.
