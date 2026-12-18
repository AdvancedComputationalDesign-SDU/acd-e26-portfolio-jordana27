# Assignment 4: Parametric Structural Canopy

![Example Canopy](images/a4_brief_image.jpg)

## Objective

Design a **parametric structural canopy** in Rhino 8 Grasshopper using Python 3 Script components. Use a 2D NumPy heightmap to shape a NURBS roof surface, tessellate it, and generate vertical supports with recursive branching. You may reuse rules from earlier assignments, adapt them, or develop your own.

Connect at least three components and implement at least one canopy component using object-oriented programming (OOP). Present the complete canopy, one controlled comparison, and a detail showing where a support meets its target.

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

- Generate a **parametric canopy surface** in Grasshopper by mapping a NumPy heightmap to elevations in model units with Python 3.
- Integrate **tessellation and recursive supports**. Use seeded randomness in the branching rules and rhinoscriptsyntax to construct, query and validate the geometry.
- Use **object-oriented programming** to model a geometric entity whose state informs a decision about the canopy.
- Explain a **controlled comparison** using recorded parameters, seeded variation and images of the resulting geometry.

## Tasks

<a id="implement-the-parametric-canopy"></a>

### Implement Your Design

Complete the three design tasks below, using at least one Grasshopper Python 3 component for each. You can add components and choose which geometry and parameters pass between them.

1. **Generate Surface**
   - Generate a heightmap, map its samples across the canopy footprint, and scale the heights to the intended elevations.
   - Use your footprint, grid spacing, vertical scale and field parameters as inputs. Output the NURBS reference surface. The lifted points can help you check one sample.

2. **Generate Supports**
   - Grow recursive 3D supports from chosen roots. Define the branching and stopping rules, including how a terminal branch meets its target and what happens if it misses.
   - Use the surface, root points and your branching parameters as inputs. You can also use attachment targets from the panels. Output the support curves and verified contact points.

3. **Generate Panels**
   - Tessellate the roof using the surface and your layout parameters. Choose a panel type and decide how to distribute it.
   - Output the panel geometry. You can also share fit measurements, panel edges or shared vertices if another component uses them.

Use **object-oriented programming (OOP) in at least one part of your canopy definition**. Choose where an object's decisions would affect your design. You may use OOP for both branching and panelization.

You may choose any geometric object for your class. Show what one instance remembers, what its method decides, and where that decision appears in your canopy. See the [optional examples](#optional-explorations) for possible objects.

<a id="generate-and-compare-outputs"></a>

### Compare Results

Present **one controlled comparison**. Change one parameter and keep the other settings and random seed fixed. You can also compare an initial and refined panel layout, or compare procedural and OOP versions of the same A4 branching rule at identical inputs. One of the views can show the complete canopy.

<a id="visualization"></a>

Use clear preview styles. For example, map thickness or color to panel fit or branch depth. Export clean images and include a close-up of one terminal contact with its target.

<a id="documentation"></a>

### Document Your Work

In `README.md`, give pseudo-code, explain your method and include a parameter table with any random seeds. Use your results to show a decision made by your class, how the support meets its target, and how you addressed a challenge.

<a id="instructions"></a>

## Getting Started

### Environment and First Run

Clone your individual assignment repository. Open `parametric_canopy.gh` in Rhino 8 Grasshopper, or adapt an earlier definition. The starter connects the surface output to both Generate Supports and Generate Panels. Its three Python 3 Script components contain the same comments and TODOs as the supplied scripts. Geometry appears as you implement them. Adjust inputs, outputs and connections to suit your canopy.

<a id="repository-structure"></a>

### Starter Files

| File or folder | Purpose |
| --- | --- |
| [`parametric_canopy.gh`](parametric_canopy.gh) | Grasshopper definition with the three starter components. |
| [`surface_generation.py`](surface_generation.py) | Generate the canopy surface. |
| [`branching_supports.py`](branching_supports.py) | Generate recursive supports. |
| [`adaptive_panelization.py`](adaptive_panelization.py) | Generate the roof panels. |
| `README.md` | Your report and documented results. |
| `BRIEF.md` | Course brief. Keep this file and its supplied figure. |
| `images/` | The supplied brief figure and your canopy, comparison and attachment views. |

Keep one matching `.py` file for each Grasshopper Python 3 component, including any you add. You can also add Python modules for shared classes or helper functions.

## Implementation Guidance

### Workflow

1. **Connect the components.** Preview the surface, panels and supports together. To attach supports to panel seams or shared vertices, generate the panels first and pass the targets to the supports. The dotted connection shows this option. You can also generate supports first and use their contact points to guide the panel layout.

   ```mermaid
   flowchart LR
       accTitle: Canopy component connections
       accDescr: The surface feeds the panels and supports. The panels can also supply attachment targets to the supports.
       S[Generate Surface] -->|surface| P[Generate Panels]
       S -->|surface| B[Generate Supports]
       P -. optional attachment targets .-> B
   ```

2. **Set the parameters.** Use Grasshopper sliders and value lists. Record the settings and random seed for each comparison run.
3. **Export the views.** Use the same viewpoint for the comparison and save the images in `images/` with descriptive filenames.

<a id="integration-challenges"></a>

### Checks

- **Heightmap scaling.** Explain how field samples map onto the footprint and how a height value becomes an elevation. Compare one expected elevation with the lifted point’s Z coordinate in model units.
- **Support attachment.** Identify the roof surface, panel edge or shared vertex in your close-up. Compare the gap between the branch endpoint and its target with your tolerance in model units. Functions such as `rs.CurveSurfaceIntersection`, `rs.CurveEndPoint` and `rs.CurveClosestPoint` can help check the intended contact.
- **Object decision.** Trace one decision made by an instance of your class to its effect on the canopy. Check that you can reproduce it with the settings recorded in your report.

<a id="explore-advanced-concepts-optional"></a>

### Optional Explorations

#### Possible Objects for the Canopy

The OOP component can use one of the following objects or a different object that fits your design.

- A **branch agent** owns its start, heading, length and depth. Its method can decide when to produce children, stop or attach. To spread support contacts more evenly, it could use the points where other branches already meet the roof to steer a new tip toward a gap.
- A **shared grid vertex agent** owns one position used by neighboring panels. It can use their fit to decide whether to move their common corner.
- A **panel agent** owns a surface region and its fit measurement. It can keep or subdivide that region, taking account of how its edges meet neighboring panels.

#### Branching Rules and Thickness

You may explore one of these ideas or choose another geometric relationship that serves your canopy.

- **Attraction and repulsion** are ideas you might draw on from A2. A repulsion rule might keep an entrance or circulation volume clear, or an attraction rule might guide tips toward the roof, a seam or a shared vertex.
- **Pruning** can remove terminal branches that reach their growth limit without making contact. Keep branches that still lead to an attached tip.
- **Geometry thickness.** Give panels or supports physical thickness. For example, use `rs.AddPipe` with a radius that varies by branch depth or `rs.OffsetSurface` for a NURBS panel.

## Submission Guidelines

### What to Submit

- Your working Grasshopper definition (`.gh`) and one matching `.py` file for every Python 3 component. Include any extra modules or data files your definition uses.
- Your completed `README.md` with pseudo-code, explanations, settings, an example of an object’s decision, the Development Record, source credits and the AI Assistance Record or a statement of non-use.
- Images of the complete canopy, the controlled comparison and the checked attachment in `images/`. One figure can serve more than one purpose.

### Development Record

Use your controlled comparison to explain a design decision. Record what you varied, which settings and seed you kept fixed, and how the canopy changed. Refer to your object decision or attachment detail where it helps explain the result.

### Before You Submit

- [ ] Check that each component runs without errors, has readable code with clearly defined parameters, and matches its `.py` file.
- [ ] Reopen your Grasshopper definition and reproduce the canopy with the settings in your report.
- [ ] Check that `README.md` displays the complete canopy, the controlled comparison and the checked attachment.
- [ ] Check that the report includes the object decision, Development Record, sources and AI disclosure.
- [ ] Make regular commits with meaningful messages and push the final definition, scripts, report and figures to your individual repository.

## Resources

- [Original A4 assignment brief](https://github.com/AdvancedComputationalDesign-SDU/Assignment4_Template/blob/cd7d270eedc507fc9d2212c90302a074e73ba541/BRIEF.md)
- [Rhino.Python guides](https://developer.rhino3d.com/guides/rhinopython/)
- [rhinoscriptsyntax reference](https://developer.rhino3d.com/api/RhinoScriptSyntax/)
- [Voronoi diagrams](https://en.wikipedia.org/wiki/Voronoi_diagram) and [Delaunay triangulation](https://en.wikipedia.org/wiki/Delaunay_triangulation)
- [Python tutorial on classes](https://docs.python.org/3/tutorial/classes.html)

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
