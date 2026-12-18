#! python 3
# Generate Supports | Grasshopper Python 3
#
# Suggested inputs
#   surface            — the reference roof.
#   roots              — one or more points where supports begin.
#   length, angle, max_depth, seed — example controls for recursive 3D growth.
#   program_volumes    — optional 3D regions such as a clear entrance or passage.
#   attachment_targets — optional panel-edge curves or shared vertex points.
# Outputs
#   support_curves     — the 3D branches that make up the supports.
#   contact_points     — terminal points with verified contact on the chosen geometry.
#
# TODO Design the recursive growth of your 3D supports and decide where each branch stops.
# Consider how attraction or repulsion could serve the space beneath the canopy.
