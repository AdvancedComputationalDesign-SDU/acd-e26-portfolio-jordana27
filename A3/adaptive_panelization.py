#! python 3
"""Surface to Panels. Paste into a Grasshopper Python 3 Script component.

Inputs: surface, u_count, v_count, pass_limit, fit_tolerance.
Outputs: panel_surfaces and panel_errors. Keep out for the summary.

Scoring rule: area x excess gap. Each panel contributes
area * max(0, gap - fit_tolerance); a strip's score is the sum over its
panels. Ties are broken by (1) the larger single excess gap in the strip,
(2) the wider UV interval, (3) U before V, (4) the lower strip index.
"""
import rhinoscriptsyntax as rs


# ---------------------------------------------------------------- geometry

def sample_grid(surface_id, grid):
    """Evaluate the reference surface at every normalised (u, v) grid value.

    Returns pts[i][j] for u index i and v index j.
    """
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
    """Sample the reference surface, build the quad panels, and measure fit.

    Inputs: the reference surface ID and a grid with sorted 'u' and 'v' lists.
    Return: {'grid': grid, 'panels': panels}. Each panel record has 'i', 'j',
    'surface_id', 'area', and 'gap'. Here i and j locate the U and V intervals,
    area is the panel surface area, and gap is the sampled fit distance.
    """
    pts = sample_grid(surface_id, grid)
    panels = []
    for i in range(len(grid["u"]) - 1):
        for j in range(len(grid["v"]) - 1):
            # Four corners in cyclic order around the cell.
            corners = [pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1]]
            panel_id = rs.AddSrfPt(corners)
            panels.append({
                "i": i,
                "j": j,
                "surface_id": panel_id,
                "area": rs.SurfaceArea(panel_id)[0],
                "gap": measure_gap(surface_id, panel_id),
            })
    return {"grid": grid, "panels": panels}


# ----------------------------------------------------------------- scoring

def score_strip(panels, fit_tolerance):
    """Return one score from a strip's panel gaps, areas, and fit tolerance.

    A higher score means the strip should be refined first.
    Score = sum(area * max(0, gap - fit_tolerance)). Panels at or below the
    tolerance contribute zero.
    """
    return sum(p["area"] * max(0.0, p["gap"] - fit_tolerance) for p in panels)


def insert_division(layout, fit_tolerance):
    """Group panels by U and V interval and choose one strip using score_strip.

    Return a new grid with one value inserted in U or V, or None if there is
    no strip to refine. Keep existing values and endpoints.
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
                # Tie-break: score, worst excess, wider interval, U first, low index.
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

    insert_division.last_choice = (
        f"{best['direction'].upper()} strip {best['index']} "
        f"[{lo:.4f}, {hi:.4f}] score {best['score']:.4f} -> insert {new_value:.4f}"
    )
    return new_grid


insert_division.last_choice = ""


# -------------------------------------------------------------------- main

if fit_tolerance is None or fit_tolerance < 0:
    raise ValueError("fit_tolerance must be a nonnegative number.")

panels_u, panels_v = int(u_count), int(v_count)
grid = {
    "u": [i / panels_u for i in range(panels_u + 1)],
    "v": [j / panels_v for j in range(panels_v + 1)],
}

panel_surfaces, panel_errors = [], []
passes_completed = 0
stop_reason = "pass limit reached"

try:
    layout = build_layout(surface, grid)
    for _ in range(int(pass_limit)):
        if all(panel["gap"] <= fit_tolerance for panel in layout["panels"]):
            stop_reason = "all panels within tolerance"
            break
        new_grid = insert_division(layout, fit_tolerance)
        if new_grid is None:
            stop_reason = "no strip to refine"
            break
        old_ids = [panel["surface_id"] for panel in layout["panels"]]
        layout = build_layout(surface, new_grid)
        rs.DeleteObjects(old_ids)  # drop superseded panels from the GH document
        passes_completed += 1
        print(f"Pass {passes_completed}: {insert_division.last_choice}")
    else:
        if all(panel["gap"] <= fit_tolerance for panel in layout["panels"]):
            stop_reason = "all panels within tolerance"
except NotImplementedError as error:
    print(error)
else:
    panel_surfaces = [panel["surface_id"] for panel in layout["panels"]]
    panel_errors = [panel["gap"] for panel in layout["panels"]]
    over_tolerance = sum(gap > fit_tolerance for gap in panel_errors)
    print(f"Passes completed: {passes_completed} ({stop_reason})")
    print(f"Grid: {len(layout['grid']['u']) - 1} x {len(layout['grid']['v']) - 1}")
    print(f"Quads: {len(panel_surfaces)} | Over tolerance: {over_tolerance}")
    print(f"Largest sampled gap: {max(panel_errors):.4f}")
    print("U:", [round(u, 4) for u in layout["grid"]["u"]])
    print("V:", [round(v, 4) for v in layout["grid"]["v"]])
