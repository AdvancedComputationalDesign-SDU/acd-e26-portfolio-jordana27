#! python 3
#r: numpy
"""Heightmap to Surface. Paste into a Grasshopper Python 3 Script component.

Inputs: width, depth, uv_spacing, height_scale.
Outputs: surface and lifted_points. Keep out for messages.
"""

def build_surface(width, depth, uv_spacing, height_scale):
    """Generate the height field, lift the XY grid, and interpolate a surface.

    Inputs: footprint dimensions, source point spacing in model units, and
    height scale. Return one dictionary with 'surface' (the NURBS surface ID)
    and 'lifted_points' (the Rhino point IDs for the lifted grid).
    """
    raise NotImplementedError("TODO: build the heightmap, lift the grid, and interpolate the surface.")

surface, lifted_points = None, []
try:
    result = build_surface(width, depth, uv_spacing, height_scale)
except NotImplementedError as error:
    print(error)
else:
    surface = result["surface"]
    lifted_points = result["lifted_points"]
