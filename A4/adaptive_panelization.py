#! python 3
"""Generate Panels | Grasshopper Python 3

Inputs
  surface            — the reference roof to panelize (from Generate Surface).
  u_count, v_count   — starting panel counts in the two surface directions (int).
  pass_limit         — maximum number of refinement passes (int).
  fit_tolerance      — allowed centroid-to-surface gap per panel, model units (float).
Outputs
  panel_surfaces     — the quad panels of the final layout.
  panel_errors       — centroid-to-surface gap of each panel, model units.
  attachment_targets — interior shared panel vertices (Point3d), for Generate Supports.

Layout rule (reused from A3): start from a u_count x v_count quad grid on the
surface's UV domain. Each pass scores every U and V strip as
sum(area * max(0, gap - fit_tolerance)) and halves the worst strip, until all
panels are within tolerance, nothing scores, or pass_limit is reached.

Shared output: every interior grid vertex is a corner shared by four panels and
lies on the reference surface. These are passed to the supports as the places
where branch tips may attach, so each support meets the roof at a panel node.
"""
import rhinoscriptsyntax as rs


# ---------------------------------------------------------------- geometry

def sample_grid(surface_id, grid):
    """Evaluate the surface at every normalised (u, v) grid value: pts[i][j]."""
    u_dom = rs.SurfaceDomain(surface_id, 0)
    v_dom = rs.SurfaceDomain(surface_id, 1)
    us = [u_dom[0] + u * (u_dom[1] - u_dom[0]) for u in grid["u"]]
    vs = [v_dom[0] + v * (v_dom[1] - v_dom[0]) for v in grid["v"]]
    return [[rs.EvaluateSurface(surface_id, u, v) for v in vs] for u in us]


def measure_gap(surface_id, panel_id):
    """Distance from the panel's area centroid to the reference surface."""
    centroid = rs.SurfaceAreaCentroid(panel_id)[0]
    uv = rs.SurfaceClosestPoint(surface_id, centroid)
    closest = rs.EvaluateSurface(surface_id, uv[0], uv[1])
    return centroid.DistanceTo(closest)


def build_layout(surface_id, grid):
    """Build one quad panel per grid cell and measure its fit.

    Return {'grid', 'points', 'panels'}; each panel has i, j, surface_id, area, gap.
    """
    pts = sample_grid(surface_id, grid)
    panels = []
    for i in range(len(grid["u"]) - 1):
        for j in range(len(grid["v"]) - 1):
            corners = [pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1]]
            panel_id = rs.AddSrfPt(corners)
            panels.append({
                "i": i,
                "j": j,
                "surface_id": panel_id,
                "area": rs.SurfaceArea(panel_id)[0],
                "gap": measure_gap(surface_id, panel_id),
            })
    return {"grid": grid, "points": pts, "panels": panels}


def interior_vertices(points):
    """Grid vertices shared by four panels (boundary rows and columns excluded)."""
    return [
        points[i][j]
        for i in range(1, len(points) - 1)
        for j in range(1, len(points[i]) - 1)
    ]


# ----------------------------------------------------------------- scoring

def score_strip(panels, fit_tolerance):
    """sum(area * max(0, gap - fit_tolerance)); higher means refine first."""
    return sum(p["area"] * max(0.0, p["gap"] - fit_tolerance) for p in panels)


def insert_division(layout, fit_tolerance):
    """Choose the worst U or V strip and return a grid with it halved, or None.

    Ties: score, largest single excess, wider interval, U before V, lower index.
    """
    grid = layout["grid"]
    candidates = []
    for direction, key, order in (("u", "i", 0), ("v", "j", 1)):
        values = grid[direction]
        for index in range(len(values) - 1):
            strip = [p for p in layout["panels"] if p[key] == index]
            if not strip:
                continue
            score = score_strip(strip, fit_tolerance)
            worst = max(p["gap"] - fit_tolerance for p in strip)
            width = values[index + 1] - values[index]
            candidates.append({
                "direction": direction,
                "index": index,
                "score": score,
                "rank": (score, worst, width, -order, -index),
            })

    if not candidates:
        return None
    best = max(candidates, key=lambda c: c["rank"])
    if best["score"] <= 0.0:
        return None

    values = grid[best["direction"]]
    lo, hi = values[best["index"]], values[best["index"] + 1]
    new_value = 0.5 * (lo + hi)
    new_grid = {"u": list(grid["u"]), "v": list(grid["v"])}
    new_grid[best["direction"]] = sorted(values + [new_value])
    print(
        f"  {best['direction'].upper()} strip {best['index']} [{lo:.4f}, {hi:.4f}] "
        f"score {best['score']:.4f} -> insert {new_value:.4f}"
    )
    return new_grid


# -------------------------------------------------------------------- main

def panelize(surface_id, panels_u, panels_v, passes, tolerance):
    """Run the layout and refinement loop; return the final layout and stop reason."""
    grid = {
        "u": [i / panels_u for i in range(panels_u + 1)],
        "v": [j / panels_v for j in range(panels_v + 1)],
    }
    layout = build_layout(surface_id, grid)
    stop_reason = "pass limit reached"
    for pass_number in range(1, passes + 1):
        if all(p["gap"] <= tolerance for p in layout["panels"]):
            stop_reason = "all panels within tolerance"
            break
        print(f"Pass {pass_number}:")
        new_grid = insert_division(layout, tolerance)
        if new_grid is None:
            stop_reason = "no strip to refine"
            break
        old_ids = [p["surface_id"] for p in layout["panels"]]
        layout = build_layout(surface_id, new_grid)
        rs.DeleteObjects(old_ids)  # drop superseded panels from the GH document
    else:
        if all(p["gap"] <= tolerance for p in layout["panels"]):
            stop_reason = "all panels within tolerance"
    return layout, stop_reason


def port(name, default):
    """Read an input port; use the default (and say so) when it is missing or unconnected."""
    value = globals().get(name)
    if value is None:
        print(f"Note: '{name}' has no input, using default {default}")
        return default
    return value


fit_tolerance = float(port("fit_tolerance", 0.05))
if fit_tolerance < 0:
    raise ValueError("fit_tolerance must be a nonnegative number.")
if globals().get("surface") is None:
    raise ValueError("Connect the surface output of Generate Surface to 'surface'.")

layout, stop_reason = panelize(
    surface,
    int(port("u_count", 6)),
    int(port("v_count", 6)),
    int(port("pass_limit", 4)),
    fit_tolerance,
)
panel_surfaces = [p["surface_id"] for p in layout["panels"]]
panel_errors = [p["gap"] for p in layout["panels"]]
attachment_targets = interior_vertices(layout["points"])

over = sum(gap > fit_tolerance for gap in panel_errors)
print(f"Stopped: {stop_reason}")
print(f"Grid: {len(layout['grid']['u']) - 1} x {len(layout['grid']['v']) - 1} "
      f"= {len(panel_surfaces)} quads | over tolerance: {over}")
print(f"Largest sampled gap: {max(panel_errors):.4f}")
print(f"Attachment targets (interior shared vertices): {len(attachment_targets)}")
