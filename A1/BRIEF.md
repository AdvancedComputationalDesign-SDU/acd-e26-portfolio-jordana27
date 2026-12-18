# Assignment 1: Parametric RGB Composition and 3D Surfaces

![Red, green and blue bands bending across a moiré pattern](images/a1_brief_image.png)

<a id="the-creative-challenge"></a>

## Objective

Design a **square RGB composition** whose larger visual structure emerges from interacting continuous mathematical functions. Explore how relatively simple rules can produce interference, distortion, apparent depth, or unexpected color relationships. Then represent the same composition as a colored 3D surface in Matplotlib.

Choose a visual question that interests you. Develop your own relationships between fields and channels, investigate a parameter, and explain what the image and surface reveal. The directions below are starting points: you may combine them or propose another approach that meets the same requirements.

<a id="contents"></a>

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

- Combine **continuous spatial functions** to define RGB channels with reproducible variation.
- Connect **array indices and spatial coordinates** so the image and its surface share the same orientation.
- Derive a **height field** from the composition and explain how the mapping and display scale affect the surface.
- Use a **controlled parameter study** and a finer sampling grid to explain which features come from your design.

## Tasks

### Implement Your Design

1. **Define a square coordinate domain and grid.** Use equal x/y coordinate spans and `N × N` samples. The RGB array must have shape `(N, N, 3)`. Distinguish spatial coordinates from array indices.
2. **Combine continuous spatial functions.** At least two components must have meaningful roles, and both x and y must influence the result. Gradients, waves, distance fields, smooth envelopes, and coordinate distortions are possible ingredients. A single unmodified wave or selected rows and columns alone is a starting exercise.
3. **Use controlled randomness.** Use a fixed seed to vary a parameter such as phase, amplitude, or center position. Record the seed and realized values. The spatial rule must remain continuous for each fixed set of parameters.
4. **Compose the channels deliberately.** Give red, green, and blue continuous mappings of your fields. Investigate a visible feature arising from their relationships. Use floating-point RGB values in `[0, 1]`.
5. **Create matching 2D and 3D representations.** Save the square image and derive a continuous scalar height field from the same composition. Render it with Matplotlib's `plot_surface()`, matching coordinates and RGB face colors, and labeled axes. Explain the mapping and displayed scale. The perspective figure itself need not be square.

### Compare Results

Compare three values of one parameter. Keep the other settings and random values fixed so you can identify what changed. Re-evaluate the same rule on a finer grid to check how sampling affects the result.

### Document Your Work

Explain how your rules produced the selected image and surface. Record a meaningful revision, your parameter study, and your numerical and sampling checks in `README.md`. Include selected AI evidence if you used AI tools.

## Getting Started

### Environment and First Run

Use the existing **`acd` course environment** and select its interpreter in VS Code. If needed, follow the [ACD-Tutorials setup](https://github.com/AdvancedComputationalDesign-SDU/ACD-Tutorials/blob/main/README.md) and shared [environment.yml](https://github.com/AdvancedComputationalDesign-SDU/ACD-Tutorials/blob/main/environment.yml).

Clone your individual assignment repository using the course access instructions. From its folder, run:

```sh
conda activate acd
python pattern_generator.py
```

The starter produces a simple ramp and saves `images/my_pattern.png` and `images/my_surface.png`. It demonstrates the workflow; your composition must develop its fields and channel rules. Later runs overwrite those filenames, so preserve variants under distinct names.

The starter and guidance below cover the core workflow within this repository. Course tutorials provide further practice; additional libraries are optional.

### Starter Files

| File or folder | Purpose |
| --- | --- |
| [`pattern_generator.py`](pattern_generator.py) | Generate the RGB composition and its matching surface. |
| `README.md` | Your report and captioned figures. |
| `BRIEF.md` | Course brief. Keep this file and its supplied figure. |
| `images/` | The supplied brief figure and your outputs and comparisons. |

## Implementation Guidance

### Workflow

<a id="design-and-numerical-guidance"></a>

**Continuity concerns the underlying functions.** A function `f(x, y)` assigns a value throughout the domain; small coordinate changes produce small value changes. Arrays store discrete samples. You can write the mathematics as sequential NumPy calculations: a Python `def` is not required. The required spatial functions, RGB mappings, and height mapping must remain continuous throughout the square domain. Explain this through your rules; visual smoothness alone is not proof.

**Treat boundaries deliberately.** Slicing, shifting, and cropping are useful when the resulting composition still samples continuous functions over a square domain. A wrapped seam or zero-filled edge that introduces a jump does not qualify. Evaluating fields over a larger domain and cropping is one option. Keep coordinate displacements fixed when changing resolution; a fixed pixel shift changes its spatial distance on a finer grid.

#### Partial NumPy Examples

<details markdown="1">
<summary>Expand coordinate setup, field building blocks, and a worked numerical check</summary>

These are partial ingredients to inspect and adapt. Develop your own combination and channel relationships in `pattern_generator.py`.

##### An Algorithm Outline

Your pseudo-code can follow this sequence. Expand it with your actual mathematical rules and parameters:

```text
Choose a square domain, sample resolution, parameters, and random seed.
Evaluate the continuous component fields at the coordinate samples.
Combine or transform those fields to define red, green, and blue.
Stack the channels and inspect shapes, finite values, and ranges.
Derive height from the same composition and check its values and display limits.
Render and save the image and matching colored surface.
Repeat a controlled parameter comparison and a finer-resolution check.
```

##### Coordinates and Samples

Rows store samples at y coordinates; columns store samples at x coordinates. This square grid represents the continuous domain `[0, 1] × [0, 1]`:

```python
import numpy as np

canvas_size = 96
coords = np.linspace(0, 1, canvas_size)
x, y = np.meshgrid(coords, coords)
```

Both arrays have shape `(96, 96)`. `x[0, -1]` is `1`, while `y[0, -1]` is `0`. Changing `canvas_size` changes the sampling, not the domain. Run this setup before trying the following independent building blocks.


##### An Oriented Wave

```python
seed = 26
rng = np.random.default_rng(seed)
phase = rng.uniform(0, 2 * np.pi)
wave = 0.5 + 0.5 * np.sin(2 * np.pi * (2 * x + y) + phase)
print("Phase:", phase)
```

The phase is one random parameter fixed across the image. The coefficients of x and y control direction and repetition. This component alone is not the completed assignment: investigate its relationship with another field and with the channels. For a moiré investigation, consider how a second orientation or frequency changes the combined structure.

##### A Smooth Influence

```python
width = 0.2
center_x, center_y = 0.35, 0.65
influence = np.exp(-((x - center_x)**2 + (y - center_y)**2) / (2 * width**2))
```

This Gaussian influence is strongest near its center and decays continuously. Keep `width` positive. It can concentrate a wave in one region, influence a coordinate displacement, or contribute to a blend between territories. Seeded center positions offer controlled variation. For several territories, normalize positive influence weights by their sum; assigning a color by the winning center creates hard boundaries instead.

##### A Coordinate Distortion

```python
strength = 0.08
u = x + strength * np.sin(2 * np.pi * y)
v = y + strength * np.sin(2 * np.pi * x)
```

These are new coordinates, not RGB values. Evaluate a chosen field at `(u, v)` to see the effect of bending its coordinate system. Analytic functions can often be evaluated outside the original bounds; do not silently wrap or clamp displaced coordinates. For chromatic lenses, explore how different continuous displacement rules affect the three channels.

##### A Distance Field

```python
distance = np.sqrt((x - 0.35)**2 + (y - 0.65)**2)
```

Distance changes continuously across the domain, including at its center; continuity does not require a derivative everywhere. Distance can drive rings, a smooth falloff, or relationships among multiple centers. A sum, product, or continuous blend can combine components, but explain the role of each rather than adding an ingredient only to meet a count.

##### A Small Check and a Model Explanation

Use an asymmetric rule to detect swapped axes even on a square grid:

```python
probe = 0.25 * x + 0.75 * y
observed = np.array([probe[0, 0], probe[0, -1], probe[-1, 0], probe[-1, -1]])
expected = np.array([0.0, 0.25, 0.75, 1.0])
print("Corner values:", observed)
print("Matches prediction:", np.allclose(observed, expected))
```

An example of useful reasoning is: "I predicted 0.25 at `(1, 0)` and 0.75 at `(0, 1)` because y has three times the weight of x. The reported corner values matched. This checked the coordinate calculation; I also inspected the exported image because numerical values alone do not establish its display orientation."

Your own check should target your composition. Possible questions include a value at a field center, a known wave phase, a boundary match, or whether a height mapping removes variation. In the Development Record, connect intention → prediction → change → observation → decision. One experiment may also support your parameter study and AI record.

</details>

### Checks

- **Inspect values before rendering.** Check shapes, finite values, and ranges. Choose any remapping explicitly; independently rescaling each variant by its own min/max can conceal amplitude differences. Value clipping preserves continuity of a continuous field but flattens values beyond the retained interval; quantization can introduce jumps. Explain either operation where used.
- **Choose and inspect the height mapping.** One channel, a continuous channel combination, or grayscale intensity are possible choices. For `R = F`, `G = 1 - F`, `B = 0.5`, the mean is always `0.5`: a colorful composition can produce a flat surface. Explain your reason for retaining or changing such a mapping. The starter fits height-axis limits to the data; use common fixed limits when comparing surface variants. State the vertical aspect ratio and any scale change. Heights have no physical units unless you define them.
- **Check sampling.** Re-evaluate the same rule on the same domain at a finer square resolution, keeping random parameters fixed. Inspect new or changed features. Using `2 * N - 1` samples places the original samples at every second location. Regenerating random pixels on the new grid changes the field even with the same seed. Start with a full-grid surface; justify any reduction by comparing it with the full view. Select coordinates, height, and color samples identically, and keep display/export orientations consistent.

### Optional Explorations

#### Directions to Explore

Choose one direction, combine ideas, or develop your own. You are not expected to complete every direction. Each project must meet the tasks above; seeded variation can be introduced into any route. The further-reading links offer visual and conceptual background.

##### Moiré Worlds

**Can two regular patterns create an unexpected third pattern?** Combine continuous grids or wave fields with slightly different orientations, scales, or centers. Give the channels different relationships to those layers. Explore relative angle, frequency difference, phase, or blending strength, and look for broad rhythms emerging from fine structure.

**Further reading:** [Moiré patterns on Wikipedia](https://en.wikipedia.org/wiki/Moir%C3%A9_pattern).

##### Chromatic Lenses

**What if red, green, and blue experience different distortions?** Use a smooth influence field to displace coordinates differently for each channel, then evaluate another pattern at those coordinates. Explore lens position, radius, displacement strength, and channel differences. Investigate when a recognizable structure appears to bend, separate, or fold.

**Further reading:** [Chromatic aberration on Wikipedia](https://en.wikipedia.org/wiki/Chromatic_aberration) (optical inspiration).

##### Soft Territories

**How can regions compete and merge without hard boundaries?** Place seeded centers across the domain and assign each a smoothly decreasing influence. Blend colors according to their relative influence, or use the influences to modulate another field. Explore center positions, influence widths, strengths, and palettes. Avoid assigning a fixed color only to the winning region.

**Further reading:** [Gaussian functions on Wikipedia](https://en.wikipedia.org/wiki/Gaussian_function).

##### Signals Meeting

**What happens where localized patterns overlap?** Multiply waves by smooth envelopes so their influence is concentrated in selected areas. Combine packets with different orientations, positions, or phases. Explore separation, envelope width, wavelength, and relative strength. Look for places where local interactions change the reading of the whole image.

**Further reading:** [Wave packets on Wikipedia](https://en.wikipedia.org/wiki/Wave_packet).

##### Invented Topographies

**Can your composition suggest hills, folds, craters, or strata?** Combine continuous hills, depressions, ridges, or distance fields, and map their relationships into RGB. Derive height from those channels and examine what survives the mapping. Explore feature widths, amplitudes, positions, and color relationships. The surface is a visual encoding, not necessarily a physical landscape.

**Further reading:** [Heightmaps on Wikipedia](https://en.wikipedia.org/wiki/Heightmap).

##### Seamless Worlds

**Can one square belong to an apparently endless composition?** Combine functions that match continuously at opposite edges. Explore periodic components, phase offsets, and channel combinations, and show neighboring copies if useful. A square image is required for everyone; seamless tiling is an optional additional challenge. Check the boundary values rather than relying on wrapping alone.

**Further reading:** [Periodic functions on Wikipedia](https://en.wikipedia.org/wiki/Periodic_function).

The [partial NumPy examples](#partial-numpy-examples) provide mathematical building blocks and a worked check. Further optional investigations include coherent noise, smooth color-space transformations, and filters or warps applied to your own fields. Hard masks, quantization, dithering, or discrete simulations may appear as separately labeled extras; they cannot replace the required continuous image, surface, or parameter study.

#### Optional Tools and Further Exploration

<details markdown="1">
<summary>Expand library references and additional routes</summary>


NumPy and Matplotlib are sufficient for the suggested directions. scikit-image is already included in the shared course environment; OpenCV is optional and would need its own environment setup. Libraries should support an explained rule, not obscure the core field and channel relationships.

| Route | Useful starting reference | What to investigate |
| --- | --- | --- |
| Geometric warps | [scikit-image swirl](https://scikit-image.org/docs/stable/auto_examples/transform/plot_swirl.html) | Coordinate maps, interpolation, and boundary handling. |
| Color relationships | [scikit-image color examples](https://scikit-image.org/docs/stable/auto_examples/color_exposure/plot_rgb_to_hsv.html) | How smoothly varying color components change the RGB result; check any hue wrap. |
| Filtering | [scikit-image filters](https://scikit-image.org/docs/stable/api/skimage.filters.html) | How filtering changes your generated fields, their scale, and their boundaries. |
| Coherent noise | [Ken Perlin's reference implementation](https://mrl.cs.nyu.edu/~perlin/noise/) | A function evaluated at coordinates, with fixed random parameters. Gaussian-filtered pixel noise is not Perlin noise. |
| Coordinate and color ideas | [The Book of Shaders: transforms](https://thebookofshaders.com/08/) and [color](https://thebookofshaders.com/06/) | Visual ideas expressed in GLSL; adapt the relevant continuous mathematics to NumPy. |
| Further image tools | [OpenCV Python tutorials](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html) | Selected transformations or processing operations, including any BGR/RGB conversion. |

Discrete references such as cellular automata or dithering can inform separately labeled additional experiments. For example, cell positions could locate smooth influences in a new continuous field; a discrete raster alone would not satisfy the core task. Numerical simulations and advanced methods are optional. Credit sources and explain how any adapted approach meets the assignment.

Array processing requires an explanation of the continuous spatial function or interpolation being sampled. Use the same spatial rule for your finer-resolution comparison.

</details>

## Submission Guidelines

### What to Submit

Present your completed project in `README.md`. You may reorganize or combine sections while retaining all required evidence.

Submit through your individual assignment repository. Check the course announcement for the deadline, access details and any additional submission instructions. Include the following items.

- Runnable `pattern_generator.py` and supporting files, with environment, parameters, seed, and realized random values.
- Pseudo-code, mathematical expressions, or a precise algorithm, plus a technical explanation of **at most 300 words**.
- The selected square RGB image, matching colored surface, and labeled three-value comparison, embedded with captions from `images/`.
- The Development Record, including numerical and finer-resolution checks.
- Selected AI evidence or an explicit no-AI statement, and references crediting all borrowed material.

The algorithm, parameter table, captions, development evidence, AI record, and references are outside the 300-word explanation limit. Keep them concise and cross-reference shared evidence.

<a id="development-evidence"></a>

### Development Record

Every student includes a compact **Development Record**. One focused investigation can provide several kinds of evidence; reuse figures, code excerpts, and checks across the report and AI record.

| Evidence | What to include |
| --- | --- |
| Intention and prediction | Your visual question and an expected effect before a chosen experiment. Credit the source of an initial approach. |
| Meaningful revision | One before/after expression, code excerpt, diff, or commit showing a change to a spatial rule or channel relationship; explain why you made it. |
| Parameter study | Three labeled values of one meaningful parameter, shown together. Keep domain, resolution, other settings, seed, and other realized random parameters fixed. Record settings, prediction, observation, and final selection. |
| Checks and reflection | One small numerical or intermediate-field check, plus the finer-resolution comparison above. State expectations, observations, conclusions, and what you learned or still question. |

The selected final composition may be one of your parameter-study variants. A change to filenames or styling alone does not establish algorithm development. Your code and recorded settings must reproduce the final outputs.

### Before You Submit

- [ ] The code runs and reproduces the recorded outputs and settings.
- [ ] Square images, continuous functions, meaningful components, channel rules, and matching surface meet the tasks.
- [ ] Required figures display in the completed `README.md`; remove example code fences around image links.
- [ ] The revision, parameter study, numerical check, and finer-grid comparison are documented.
- [ ] Sources and AI assistance or non-use are disclosed.
- [ ] Meaningful development commits and all final files are pushed; the latest report and figures display on GitHub.

#### Git Checkpoints

Use Git throughout your work in the individual repository. GitHub Desktop is sufficient. A **commit** records a version locally; a **push** uploads committed versions to GitHub.

- Commit after meaningful steps: a new field, a revised channel relationship, a fix, a completed comparison, or a report update. Save a checkpoint before a substantial experiment you may want to undo.
- At the end of each work session, commit and push your progress. Describe unfinished work honestly in the message. Push the final submission before the deadline.
- Use descriptive messages, such as `Compare three lens strengths` or `Explain channel cancellation`. There is no required commit count or fixed time interval.

In GitHub Desktop, review **Changes**, select relevant files, enter a summary, commit to the current branch, then **Push origin**. See the [commit and push guide](https://github.com/AdvancedComputationalDesign-SDU/ACD-Reference/blob/main/dev_tools/github_desktop/README.md#review-and-commit-changes).

Include code, the report, and the required generated figures. Keep temporary outputs and local environments out of commits. After the final push, open GitHub and verify the latest files and rendered report. History supports your explanations; commit quantity alone does not demonstrate learning.

## Resources

- [Original A1 assignment brief](https://github.com/AdvancedComputationalDesign-SDU/Assignment1_Template/blob/8c5c2dde33efdc8ada960a5eaef2698d3b72498d/BRIEF.md)
- [Week 5 tutorial on turning an RGB composition into a surface](https://github.com/AdvancedComputationalDesign-SDU/ACD-Tutorials/blob/eed69231f65d2c366c5b2cda90d24563bbb96362/Week05/tutorial/05_2d_and_3d_visualization.py)
- [ACD-Tutorials setup and course exercises](https://github.com/AdvancedComputationalDesign-SDU/ACD-Tutorials)
- [Development tools](https://github.com/AdvancedComputationalDesign-SDU/ACD-Reference/blob/main/dev_tools/README.md), [Markdown guide](https://github.com/AdvancedComputationalDesign-SDU/ACD-Reference/blob/main/dev_tools/markdown/README.md), and [GitHub Desktop guide](https://github.com/AdvancedComputationalDesign-SDU/ACD-Reference/blob/main/dev_tools/github_desktop/README.md)
- [NumPy documentation](https://numpy.org/doc/) and [Matplotlib surface plots](https://matplotlib.org/stable/api/_as_gen/mpl_toolkits.mplot3d.axes3d.Axes3D.plot_surface.html)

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
