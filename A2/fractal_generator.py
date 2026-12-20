"""Assignment 2: Recursive Spatial Systems with Shapely.

A binary branching tree grown by direct recursion, modulated by two spatial
influences with different roles:

  A. ATTRACTOR (steering, in growth_rule): every branch reads its distance
     and bearing to an attractor point and turns part of the way toward it.
     The turn is stronger close to the attractor. Influence A changes the
     *growth state* (heading) that is passed on to all descendants.

  B. OBSTACLE (pruning, in accept_segment): every candidate segment is tested
     for intersection with an obstacle disc. A segment that touches the
     obstacle is rejected, and because children only grow from accepted
     segments, the whole subtree behind it disappears. Influence B is a
     geometric *stopping condition*.

Coordinates are planar (x, y), headings are degrees counterclockwise from +x,
and depth counts upward: max_depth=0 includes only the root segment.
Each record contains a Shapely LineString and its recursion depth.

Running this file exports the four study cases (baseline, A only, B only,
A + B) as PNG/JSON pairs in images/.
"""

from pathlib import Path
import copy
import json
import math
import random

import matplotlib.pyplot as plt
import matplotlib
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def wrap_angle(degrees):
    """Return the equivalent angle in the range (-180, 180]."""
    wrapped = (degrees + 180.0) % 360.0 - 180.0
    return 180.0 if wrapped == -180.0 else wrapped


# ---------------------------------------------------------------------------
# Spatial influences
# ---------------------------------------------------------------------------

def growth_rule(start_point, angle, length, depth, params, scene):
    """Return (angle, length) after reading the local environment.

    Influence A - attractor steering.
      Query   : distance d and bearing from start_point to scene["attractor"].
      Response: rotate the heading toward the attractor by
                    turn = strength * falloff * (bearing - angle)
                where falloff = 1 / (1 + d / attract_radius) is close to 1
                near the attractor and fades with distance.
                The length is kept unchanged, except that a branch is never
                longer than the remaining distance to the attractor, so tips
                gather at the attractor instead of overshooting it.
    When influence A is off, (angle, length) is returned unchanged.
    """
    if not params["influence_a_on"]:
        return angle, length

    attractor = scene["attractor"]
    here = Point(start_point)
    distance = here.distance(attractor)              # Shapely distance query
    if distance < 1e-9:                              # already on the attractor
        return angle, length

    bearing = math.degrees(math.atan2(attractor.y - here.y,
                                      attractor.x - here.x))
    difference = wrap_angle(bearing - angle)          # shortest signed turn
    falloff = 1.0 / (1.0 + distance / params["attract_radius"])
    turn = params["attract_strength"] * falloff * difference

    new_angle = angle + turn
    new_length = min(length, distance)
    return new_angle, new_length


def accept_segment(candidate, depth, params, scene):
    """Return True to keep this candidate segment.

    Influence B - obstacle pruning.
      Query   : does the candidate LineString intersect scene["obstacle"]
                (a Shapely Polygon)?
      Response: reject the segment if it does. In generate_fractal a rejected
                segment produces no record and no children, so rejection
                prunes the whole subtree that would have grown from it.
    The root segment (depth 0) is always kept so the design never vanishes.
    When influence B is off, every candidate is accepted.
    """
    if not params["influence_b_on"] or depth == 0:
        return True
    return not candidate.intersects(scene["obstacle"])  # Shapely intersection query


def endpoint(start_point, angle, length):
    """Return an XY tuple using Shapely rotation and translation (degrees)."""
    step = rotate(Point(length, 0), angle, origin=(0, 0))
    return translate(step, xoff=start_point[0], yoff=start_point[1]).coords[0]


# ---------------------------------------------------------------------------
# Recursive generator
# ---------------------------------------------------------------------------

def generate_fractal(start_point, angle, length, depth, params, scene, rng):
    """Return a NEW list of generated segment/depth records.

    One call = one branch segment plus (recursively) everything that grows
    from its tip.

      1. Stop if depth > max_depth or length < min_length (base cases).
      2. Draw this branch's random values from rng FIRST: an angle jitter and
         one seed per child. Each child gets its own random.Random(seed), so
         a branch's random values depend only on its position in the tree,
         not on whether other branches were pruned (clean A/B comparisons).
      3. Apply the jitter, then growth_rule (influence A) -> (angle, length).
      4. Build the candidate LineString from start_point to its endpoint.
      5. accept_segment (influence B); if rejected, return [] (prune).
      6. Children start at the tip, with heading angle +/- angle_change,
         length * length_scale and depth + 1. Their record lists are
         concatenated after this segment's record.
    """
    # 1. Base cases: progress is guaranteed because depth grows by 1 and
    #    length shrinks by length_scale < 1 on every recursive call.
    if depth > params["max_depth"] or length < params["min_length"]:
        return []

    # 2. Per-branch random draws (always made, in the same order).
    jitter = rng.uniform(-params["angle_jitter"], params["angle_jitter"])
    child_seeds = [rng.getrandbits(32) for _ in range(2)]

    # 3. Bounded randomness, then spatial influence A.
    angle = angle + jitter
    angle, length = growth_rule(start_point, angle, length, depth, params, scene)
    if length < params["min_length"]:          # A can shorten near the attractor
        return []

    # 4. Candidate geometry.
    tip = endpoint(start_point, angle, length)
    candidate = LineString([start_point, tip])

    # 5. Spatial influence B: rejection prunes this branch and its subtree.
    if not accept_segment(candidate, depth, params, scene):
        return []

    records = [{"geometry": candidate, "depth": depth}]

    # 6. Branching: two children inherit the tip, the (influenced) heading,
    #    a scaled length and the next depth.
    child_length = length * params["length_scale"]
    for side, seed in zip((+1, -1), child_seeds):
        child_angle = angle + side * params["angle_change"]
        records += generate_fractal(tip, child_angle, child_length, depth + 1,
                                    params, scene, random.Random(seed))
    return records


def build_design(params, scene):
    """Start a fresh reproducible run; importing this file does not run it."""
    if type(params["max_depth"]) is not int or not 0 <= params["max_depth"] <= 10:
        raise ValueError("Use integer max_depth from 0 to 10 (start small).")
    if not all(math.isfinite(params[key]) for key in ("angle", "length")):
        raise ValueError("Initial angle and length must be finite.")
    if len(params["start_point"]) != 2 or not all(
            math.isfinite(value) for value in params["start_point"]):
        raise ValueError("start_point must contain two finite coordinates.")
    if params["length"] <= 0:
        raise ValueError("Use a positive initial length.")
    rng = random.Random(params["seed"])
    return generate_fractal(params["start_point"], params["angle"],
                            params["length"], 0, params, scene, rng)


# ---------------------------------------------------------------------------
# Drawing
# ---------------------------------------------------------------------------

def draw_result(ax, records, scene, params, view=None):
    """Draw segment records on ax; scene holds your references. Return None.

    Appearance mapping:
      - colour    : recursion depth (colormap from dark trunk to light tips),
                    so generations can be read at a glance;
      - linewidth : recursion depth (thick trunk, thin twigs), like a tree
                    whose branch thickness follows its generation.
    The attractor and obstacle are drawn only when their influence is on,
    so each image shows exactly what affects the geometry.
    """
    max_depth = max(params["max_depth"], 1)
    colormap = matplotlib.colormaps["viridis"]
    # Draw deepest segments first so the trunk sits on top.
    for record in sorted(records, key=lambda r: -r["depth"]):
        fraction = record["depth"] / max_depth
        x, y = record["geometry"].xy
        ax.plot(x, y, color=colormap(fraction),
                linewidth=4.0 * (1.0 - fraction) + 0.4,
                solid_capstyle="round")

    if params["influence_b_on"]:
        ox, oy = scene["obstacle"].exterior.xy
        ax.fill(ox, oy, color="#d9534f", alpha=0.18, linewidth=0)
        ax.plot(ox, oy, color="#d9534f", linewidth=1.0)
    if params["influence_a_on"]:
        a = scene["attractor"]
        ax.plot(a.x, a.y, marker="*", markersize=14, color="#e8a317",
                markeredgecolor="#7a5200")

    if view is not None:                       # common view limits
        ax.set_xlim(view[0], view[2])
        ax.set_ylim(view[1], view[3])
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")


# ---------------------------------------------------------------------------
# Study cases
# ---------------------------------------------------------------------------

BASE_PARAMS = {
    # Growth state of the root
    "start_point": (0.0, 0.0),
    "angle": 90.0,            # initial heading (degrees, pointing up)
    "length": 40.0,           # initial segment length
    # Branching rules
    "angle_change": 24.0,     # +/- turn of the two children (degrees)
    "length_scale": 0.74,     # child length = parent length * scale
    "max_depth": 9,           # inclusive deepest generation
    "min_length": 2.0,        # geometric stop: shorter branches are not grown
    # Bounded randomness
    "seed": 26,
    "angle_jitter": 6.0,      # uniform jitter in [-6, +6] degrees per branch
    # Influence A: attractor steering
    "influence_a_on": False,
    "attract_strength": 0.45, # fraction of the turn applied at the attractor
    "attract_radius": 60.0,   # distance at which the pull is halved
    # Influence B: obstacle pruning
    "influence_b_on": False,
}

SCENE = {
    "attractor": Point(85.0, 150.0),
    "obstacle": Point(40.0, 105.0).buffer(14.0),   # disc polygon
}

CASES = {
    "baseline": (False, False),
    "A_only": (True, False),
    "B_only": (False, True),
    "combined": (True, True),
}

VIEW = (-150.0, -5.0, 150.0, 175.0)   # xmin, ymin, xmax, ymax shared by all cases


def run_case(name, a_on, b_on, output_dir):
    """Build, draw and export one study case as a PNG/JSON pair."""
    params = copy.deepcopy(BASE_PARAMS)
    params["influence_a_on"] = a_on
    params["influence_b_on"] = b_on
    records = build_design(params, SCENE)

    fig, ax = plt.subplots(figsize=(6, 6 * (VIEW[3] - VIEW[1]) / (VIEW[2] - VIEW[0])))
    draw_result(ax, records, SCENE, params, VIEW)
    plt.margins(0)
    fig.savefig(output_dir / f"{name}.png", dpi=300,
                bbox_inches="tight", pad_inches=0)
    plt.close(fig)

    metadata = {
        "case": name,
        "parameters": params,
        "scene_wkt": {key: geom.wkt for key, geom in SCENE.items()},
        "segments": len(records),
        "segments_per_depth": [sum(r["depth"] == d for r in records)
                               for d in range(params["max_depth"] + 1)],
        "status": ("Binary recursive tree; influence A (attractor steering) "
                   f"{'on' if a_on else 'off'}, influence B (obstacle pruning) "
                   f"{'on' if b_on else 'off'}."),
    }
    (output_dir / f"{name}.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(f"{name:9s} segments={len(records):4d}  per depth={metadata['segments_per_depth']}")
    return records


def main():
    output_dir = Path(__file__).resolve().parent / "images"
    output_dir.mkdir(exist_ok=True)
    print("Run:", {k: BASE_PARAMS[k] for k in ("seed", "max_depth", "angle_change",
                                              "length_scale", "angle_jitter")})
    for name, (a_on, b_on) in CASES.items():
        run_case(name, a_on, b_on, output_dir)


if __name__ == "__main__":
    main()
