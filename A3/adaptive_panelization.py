#! python 3
"""Surface to Panels. Paste into a Grasshopper Python 3 Script component.

Inputs: surface, u_count, v_count, pass_limit, fit_tolerance.
Outputs: panel_surfaces and panel_errors. Keep out for the summary.
"""

def build_layout(surface_id, grid):
    """Sample the reference surface, build the quad panels, and measure fit.

    Inputs: the reference surface ID and a grid with sorted 'u' and 'v' lists.
    Return: {'grid': grid, 'panels': panels}. Each panel record has 'i', 'j',
    'surface_id', 'area', and 'gap'. Here i and j locate the U and V intervals,
    area is the panel surface area, and gap is the sampled fit distance.
    """
    raise NotImplementedError("TODO: build and score one NURBS quad per grid cell.")


def score_strip(panels, fit_tolerance):
    """Return one score from a strip's panel gaps, areas, and fit tolerance.

    A higher score means the strip should be refined first.
    """
    raise NotImplementedError("TODO: score one strip of panels.")


def insert_division(layout, fit_tolerance):
    """Group panels by U and V interval and choose one strip using score_strip.

    Return a new grid with one value inserted in U or V, or None if there is
    no strip to refine. Keep existing values and endpoints.
    """
    raise NotImplementedError("TODO: choose a strip and insert one UV value.")


panels_u, panels_v = int(u_count), int(v_count)
grid = {
    "u": [i / panels_u for i in range(panels_u + 1)],
    "v": [j / panels_v for j in range(panels_v + 1)],
}

panel_surfaces, panel_errors = [], []
passes_completed = 0

try:
    layout = build_layout(surface, grid)
    for _ in range(int(pass_limit)):
        if all(panel["gap"] <= fit_tolerance for panel in layout["panels"]):
            break
        new_grid = insert_division(layout, fit_tolerance)
        if new_grid is None:
            break
        layout = build_layout(surface, new_grid)
        passes_completed += 1
except NotImplementedError as error:
    print(error)
else:
    panel_surfaces = [panel["surface_id"] for panel in layout["panels"]]
    panel_errors = [panel["gap"] for panel in layout["panels"]]
    over_tolerance = sum(gap > fit_tolerance for gap in panel_errors)
    print(f"Passes completed: {passes_completed}")
    print(f"Quads: {len(panel_surfaces)} | Over tolerance: {over_tolerance}")
    print(f"Largest sampled gap: {max(panel_errors):.4f}")
