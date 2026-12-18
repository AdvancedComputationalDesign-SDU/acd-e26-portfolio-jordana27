# Assignment 2: Exploring Fractals through Recursive Geometric Patterns

![Example Fractal](images/a2_brief_image.png)

## Objective

Implement a **recursive generator** in Python and use two geometric influences to shape how it grows. Construct lines or polylines with Shapely and render them with Matplotlib. Compare how each influence changes the pattern on its own and how the two interact.

You can start with L-system rewriting or use direct recursive branching. Attraction, repulsion, obstacles, and geometric stopping conditions are possible ways to connect your growth rule to its surroundings.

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

- Design a **recursive generator** and explain how its calls create geometry, pass state to children, and terminate.
- Use **spatial queries** such as distance or intersection to steer growth with two distinct influences.
- Use **seeded randomness** and explicit parameters to reproduce a run and compare the influences separately and together.
- Explain your results through **appearance mapping**, captions, and an account of how the spatial rules shaped the pattern.

## Tasks

### Implement Your Design

1. **Define your recursive rule.** Implement the baseline generator, branching rules and stopping conditions yourself in `fractal_generator.py`. Use Shapely lines or polylines. Specify the starting point, initial angle, angle change, length, length scaling factor and recursion depth. Let readers vary these parameters. Explain what one call creates, how children inherit state and why recursion terminates.
2. **Introduce bounded randomness.** Vary a geometric parameter within a chosen range. Set `params["seed"]` before calling `build_design(params, scene)` and use the supplied `rng` for random draws.
3. **Add two spatial influences.** Give each influence a distinct geometric role and its own on/off control. For example, one rule could steer branches toward a point while another clips them at an obstacle. Explain each query and response, then explain how the two rules work together. Keep a safe depth limit when a spatial rule also stops growth.

   - **Attractors and repulsors** steer growth toward or away from a point or region.
   - **Fields** use a scalar or vector value at the branch position to change its length or direction.
   - **Region-aware rules** keep growth inside a chosen region or outside it.
   - **Obstacles and clipping** stop, shorten or prune a branch where it intersects an obstacle.
   - **Self-avoidance** checks a new segment against existing branches to prevent crossings or overlap.
   - **Adaptive recursion** uses the local geometry to change the depth of recursion or how many children a branch produces.

4. **Map appearance to the geometry.** Use Matplotlib to map appearance attributes such as color and stroke thickness to signals such as recursion depth, curvature, or distance to an attractor. Choose colors or gradients that make the signal legible. Export clean, tightly cropped views with axes and margins hidden.

### Compare Results

Produce **four related outputs** from the same system. Run the baseline with both influences off, then A only, B only, and A + B. Keep the scene and other settings fixed. Compare each influence with the baseline, then explain their combined effect. Your selected final result may be one of the four.

### Document Your Work

In `README.md`, give pseudo-code for the recursion and a short technical account of the mathematical rules, geometric influences, and appearance mapping. Embed and caption the four figures. Explain what you predicted, what you observed, which result you selected, and how you addressed a challenge.

## Getting Started

<a id="prerequisites"></a>

### Environment and First Run

Clone your individual assignment repository using GitHub Desktop or the command line. Select the `acd` Python 3 environment in VS Code. A2 runs entirely in this environment using Shapely, Matplotlib and NumPy. From the repository folder, run the following commands.

```sh
conda activate acd
python -m pip install -r requirements.txt
python fractal_generator.py
```

The starter provides an endpoint helper, fresh seeded runs and basic drawing. The first run prints the next TODO. Implement the input and return contracts in `generate_fractal()`, `growth_rule()` and `accept_segment()` before expecting a result image. Start with both influence controls set to `False`. Choose your parameters, randomness bounds, reference geometries and appearance mapping. An unused hook can explicitly return unchanged growth or accept the candidate.

Once the generating TODOs are complete, the script writes `images/starter_tree.png` and `images/starter_tree.json`. **Each run overwrites both files.** Give the image and settings file matching names for each case, such as `baseline`, `A_only`, `B_only` and `combined`.

<a id="repository-structure"></a>

### Starter Files

| File or folder | Purpose |
| --- | --- |
| [`fractal_generator.py`](fractal_generator.py) | Recursive generator, geometric influences, drawing and export. |
| [`requirements.txt`](requirements.txt) | Python dependencies. |
| `README.md` | Your report and four captioned results. |
| `BRIEF.md` | Course brief. Keep this file and its supplied figure. |
| `images/` | The supplied brief figure and your four image/settings pairs. |

<a id="instructions"></a>

## Implementation Guidance

<a id="suggested-structure"></a>

### Workflow

#### From a Recursive Rule to Geometric Influence

Plan a small, unmodified baseline first. In the starter, `depth` counts upward from `0`; a branch is generated when `depth <= max_depth`. Identify the base case and the progress toward it before adding spatial rules.

Separate a **query** (for example, distance to an attractor or intersection with an obstacle) from its **response** (for example, adjusted branch length or rejection of a segment). The `growth_rule` and `accept_segment` function contracts identify the possible responses; you implement and connect them in your own recursion. Place your two influences in either or both hooks as appropriate, and explain their input/output contracts. Two copies of the same query/response at different locations do not automatically establish two distinct roles. The supplied `build_design(params, scene)` validates settings, creates a fresh random generator and calls your generating function.

| Parameter | Meaning in the recursive rule |
| --- | --- |
| Starting point | Coordinates of the root. |
| Initial angle | Heading of the first segment. |
| Angle change | Change in heading at each recursive step. |
| Length | Length of the first segment. |
| Length scaling factor | Change in segment length between generations. |
| Recursion depth | Generation along a branch, starting at 0. `max_depth` is the highest included level. |

Keep the recursive state (position, heading, length and depth) separate from drawing. Specify where each child starts and how its state changes. Use Shapely to build lines and to query intersections, distances or containment.

#### Seeded Variation

For angular variation, add an `angle_jitter` setting. The wrapper supplies the local random generator to your generating functions.

```python
params["seed"] = 42  # choose and record the seed for this run
params["angle_jitter"] = 3.0  # example bound in degrees; choose your own
# Inside your generating functions, use their supplied rng argument:
variation = rng.uniform(-params["angle_jitter"], params["angle_jitter"])
```

#### Exporting a Figure

Keep an equal aspect ratio and use the same view limits for all four cases. The following example hides the axes and exports a tight image.

```python
import matplotlib.pyplot as plt
fig, ax = plt.subplots()
# ... draw your geometry on ax ...
ax.set_aspect('equal', adjustable='box')
ax.axis('off')
plt.margins(0)
plt.savefig('images/output.png', bbox_inches='tight', pad_inches=0, dpi=300)
plt.close(fig)
```

### Checks

- **Recursion depth.** Predict a small case for your rule. A binary rule with one segment per accepted call, no rejections and no length stop produces 1, 3 and 7 segments at inclusive maximum depths 0, 1 and 2. The wrapper limits `max_depth` to 0–10. Implement the stopping condition and progress toward it in your recursion.
- **Influence on geometry.** Switch each influence on by itself. Point to a branch where the query changed its direction, length or acceptance. For a drawn obstacle, for example, show which branch it stopped or clipped.
- **Repeatability.** Pruning can change the order of random draws. Disable jitter for the controlled comparison and show seeded variation in a small repeatability check, or explain how you control per-branch random values. You can use the four required presentation images for these checks.

<a id="advanced-challenges-optional"></a>

### Optional Explorations

Keep the required study two-dimensional. The following ideas are optional extensions of the four-case comparison. Extensions carry no automatic bonus.

#### Extending to 3D Space

- **Implement 3D Fractals**:
  - Introduce a Z-axis and modify your recursive function to handle 3D coordinates.
  - Adjust geometric transformations to include rotations around X, Y, and Z axes.
  - Handle position and orientation in 3D space.

- **Visualizing in 3D**:
  - Use `mpl_toolkits.mplot3d` in Matplotlib:

    ```python
    from mpl_toolkits.mplot3d import Axes3D
    import matplotlib.pyplot as plt

    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')
    ax.plot(xs, ys, zs)
    plt.show()
    ```

  - Or use `plotly` for interactive 3D plots:

    ```python
    import plotly.graph_objects as go

    fig = go.Figure(data=[go.Scatter3d(x=xs, y=ys, z=zs, mode='lines')])
    fig.show()
    ```

#### Custom Color Schemes

- **Color Based on Depth**:

  ```python
  import matplotlib.pyplot as plt

  def get_color(depth, max_depth):
      fraction = depth / max_depth if max_depth > 0 else 0.0
      return plt.cm.viridis(fraction)

  # Plot using the color
  color = get_color(current_depth, max_depth)
  ```

- **Color Gradients**:
  - Use color maps to apply gradients along the lines.
  - Consider using libraries like `matplotlib.colors` for advanced color manipulations.

#### Advanced Base Cases for Recursion

- Explore alternative termination conditions beyond fixed recursion depth, such as:
  - Proximity to a goal/attractor (terminate when distance < ε).
  - Local density threshold (terminate when nearby segments exceed a count or length per area).
  - Curvature/turn-limit based termination (stop when cumulative bend exceeds a budget).
  - Proximity to obstacles or boundaries (terminate or reroute when within a buffer).

## Submission Guidelines

### What to Submit

- Your runnable `fractal_generator.py` and any supporting scripts.
- Four distinctly named PNG/JSON pairs in `images/`, with the parameters, active influences, scene and seed for each case.
- Your completed `README.md` with pseudo-code, the short report, four captioned images, the Development Record, source credits and the AI Assistance Record or a statement of non-use.

### Development Record

Use the four cases to show what you expected, what each influence changed on its own, and what happened when you combined them. Explain your final selection and any difficulty you encountered. Refer to the settings and figures already in your report.

### Before You Submit

- [ ] Run the generator and check that the code, names and comments make your recursive rule and stopping conditions clear.
- [ ] Verify that the two influences change the geometry and that the appearance mapping communicates the chosen signal.
- [ ] Open all four image/settings pairs and check that each image displays with its caption in `README.md`.
- [ ] Check that the report contains the Development Record, source credits and AI disclosure.
- [ ] Commit regularly with meaningful messages and push the final code, figures and report to your individual repository.

## Resources

- [Original A2 assignment brief](https://github.com/AdvancedComputationalDesign-SDU/Assignment2_Template/blob/4880d27a7683f8699421512c0705171325dcdb6a/BRIEF.md)
- [Python documentation](https://docs.python.org/3/)
- [Shapely documentation](https://shapely.readthedocs.io)
- [Matplotlib documentation](https://matplotlib.org/stable/contents.html)
- [NumPy documentation](https://numpy.org/doc/)
- [Plotly documentation for optional interactive plots](https://plotly.com/python/)
- [L-systems](https://en.wikipedia.org/wiki/L-system)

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
