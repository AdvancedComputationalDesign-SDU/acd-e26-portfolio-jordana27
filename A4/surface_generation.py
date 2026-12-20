#! python 3
# r: numpy
"""Generate Surface | Grasshopper Python 3

Inputs
  width, depth  — canopy footprint in model units (float).
  uv_spacing    — spacing of the source XY grid in model units (float).
  height_scale  — peak-to-valley height of the roof field in model units (float).
  base_height   — elevation of the lowest roof point above the ground (float, default 3.0).
Outputs
  surface       — one NURBS reference surface for the canopy.
  lifted_points — the lifted grid points, for checking elevations.

Mapping: the field h(s, t) is evaluated on normalised coordinates s = x / width,
t = y / depth and rescaled to 0..1, so

    Z = base_height + height_scale * h

The lowest grid point sits exactly at base_height and the highest exactly at
base_height + height_scale. One sample is printed so the expected Z can be
compared with the Z coordinate of its lifted point.
"""
import math

import numpy as np
import rhinoscriptsyntax as rs

MIN_POINTS = 4  # a degree-3 surface needs at least 4 points per direction
DEFAULT_BASE_HEIGHT = 3.0


def grid_count(length, spacing):
    """Number of grid points along one side, never fewer than MIN_POINTS."""
    return max(MIN_POINTS, int(round(length / spacing)) + 1)


def height_field(s, t):
    """Deterministic height field on normalised coordinates s, t in [0, 1].

    Two Gaussian bumps plus a gentle wave (reused from A3), rescaled to 0..1 so
    height_scale is exactly the peak-to-valley height in model units.
    """
    bump_a = np.exp(-((s - 0.30) ** 2 + (t - 0.65) ** 2) / 0.020)
    bump_b = 0.6 * np.exp(-((s - 0.75) ** 2 + (t - 0.30) ** 2) / 0.045)
    wave = 0.25 * np.sin(2.0 * math.pi * s) * np.cos(math.pi * t)
    h = bump_a + bump_b + wave
    return (h - h.min()) / (h.max() - h.min())


def build_surface(width, depth, uv_spacing, height_scale, base_height):
    """Generate the height field, lift the XY grid and fit a NURBS surface.

    Return {'surface': surface ID, 'lifted_points': point IDs}.
    """
    if width <= 0 or depth <= 0 or uv_spacing <= 0:
        raise ValueError("width, depth and uv_spacing must be positive.")

    nu = grid_count(width, uv_spacing)
    nv = grid_count(depth, uv_spacing)

    # indexing="ij": H[i, j] belongs to x[i], y[j] (U runs along X, V along Y).
    xs = np.linspace(0.0, width, nu)
    ys = np.linspace(0.0, depth, nv)
    s, t = np.meshgrid(xs / width, ys / depth, indexing="ij")
    field = height_field(s, t)
    elevations = base_height + height_scale * field

    # rs.AddSrfPtGrid expects U-major order: index = i * nv + j.
    points = [
        (float(xs[i]), float(ys[j]), float(elevations[i, j]))
        for i in range(nu)
        for j in range(nv)
    ]
    lifted = rs.AddPoints(points)
    surface_id = rs.AddSrfPtGrid((nu, nv), points, degree=(3, 3))
    if surface_id is None:
        raise RuntimeError("rs.AddSrfPtGrid failed to build the surface.")

    # Check one known sample: expected Z from the formula vs. the lifted point.
    i, j = nu // 2, nv // 2
    expected = base_height + height_scale * field[i, j]
    observed = rs.PointCoordinates(lifted[i * nv + j]).Z
    print(f"Point grid: {nu} x {nv} ({nu * nv} points)")
    print(
        f"Sample [{i},{j}] at x={xs[i]:.3f}, y={ys[j]:.3f}: h = {field[i, j]:.4f}; "
        f"expected Z = {base_height} + {height_scale} x {field[i, j]:.4f} = {expected:.4f}; "
        f"lifted point Z = {observed:.4f}"
    )
    print(f"Roof range: Z {elevations.min():.3f} .. {elevations.max():.3f}")
    return {"surface": surface_id, "lifted_points": lifted}


def port(name, default):
    """Read an input port; use the default (and say so) when it is missing or unconnected."""
    value = globals().get(name)
    if value is None:
        print(f"Note: '{name}' has no input, using default {default}")
        return default
    return value


result = build_surface(
    float(port("width", 12.0)),
    float(port("depth", 8.0)),
    float(port("uv_spacing", 1.0)),
    float(port("height_scale", 2.5)),
    float(port("base_height", DEFAULT_BASE_HEIGHT)),
)
surface = result["surface"]
lifted_points = result["lifted_points"]
