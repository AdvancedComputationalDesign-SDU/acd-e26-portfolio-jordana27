#! python 3
#r: numpy
"""Heightmap to Surface. Paste into a Grasshopper Python 3 Script component.

Inputs: width, depth, uv_spacing, height_scale.
Outputs: surface and lifted_points. Keep out for messages.
"""
import math

import numpy as np
import rhinoscriptsyntax as rs

MIN_POINTS = 4  # a degree-3 surface needs at least 4 points per direction


def grid_count(length, spacing):
    """Number of grid points along one side, never fewer than MIN_POINTS."""
    return max(MIN_POINTS, int(round(length / spacing)) + 1)


def height_field(s, t):
    """Deterministic height field on normalised coordinates s, t in [0, 1].

    Two Gaussian bumps plus a gentle wave, then rescaled to the range 0..1 so
    that height_scale is exactly the peak-to-valley height in model units.
    """
    bump_a = np.exp(-((s - 0.30) ** 2 + (t - 0.65) ** 2) / 0.020)
    bump_b = 0.6 * np.exp(-((s - 0.75) ** 2 + (t - 0.30) ** 2) / 0.045)
    wave = 0.25 * np.sin(2.0 * math.pi * s) * np.cos(math.pi * t)
    h = bump_a + bump_b + wave
    return (h - h.min()) / (h.max() - h.min())


def build_surface(width, depth, uv_spacing, height_scale):
    """Generate the height field, lift the XY grid, and interpolate a surface.

    Inputs: footprint dimensions, source point spacing in model units, and
    height scale. Return one dictionary with 'surface' (the NURBS surface ID)
    and 'lifted_points' (the Rhino point IDs for the lifted grid).
    """
    if width <= 0 or depth <= 0 or uv_spacing <= 0:
        raise ValueError("width, depth and uv_spacing must be positive.")

    nu = grid_count(width, uv_spacing)
    nv = grid_count(depth, uv_spacing)

    # indexing="ij": H[i, j] belongs to x[i], y[j] (U runs along X, V along Y).
    xs = np.linspace(0.0, width, nu)
    ys = np.linspace(0.0, depth, nv)
    s, t = np.meshgrid(xs / width, ys / depth, indexing="ij")
    heights = height_scale * height_field(s, t)

    # rs.AddSrfPtGrid expects U-major order: index = i * nv + j.
    points = [
        (float(xs[i]), float(ys[j]), float(heights[i, j]))
        for i in range(nu)
        for j in range(nv)
    ]
    lifted_points = rs.AddPoints(points)
    surface_id = rs.AddSrfPtGrid((nu, nv), points, degree=(3, 3))
    if surface_id is None:
        raise RuntimeError("rs.AddSrfPtGrid failed to build the surface.")

    # Check: one known height-to-Z sample.
    i, j = nu // 2, nv // 2
    print(f"Point grid: {nu} x {nv} ({nu * nv} points)")
    print(
        f"Sample [{i},{j}]: h = {heights[i, j] / height_scale:.4f} x "
        f"height_scale {height_scale} -> Z = {points[i * nv + j][2]:.4f}"
        if height_scale
        else f"Sample [{i},{j}]: Z = {points[i * nv + j][2]:.4f}"
    )
    return {"surface": surface_id, "lifted_points": lifted_points}


surface, lifted_points = None, []
try:
    result = build_surface(width, depth, uv_spacing, height_scale)
except NotImplementedError as error:
    print(error)
else:
    surface = result["surface"]
    lifted_points = result["lifted_points"]
