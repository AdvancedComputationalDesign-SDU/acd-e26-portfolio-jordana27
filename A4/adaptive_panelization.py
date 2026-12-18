#! python 3
# Generate Panels | Grasshopper Python 3
#
# Suggested inputs from A3
#   surface            — the reference roof to panelize.
#   u_count, v_count   — starting panel counts in the two surface directions.
#   pass_limit, fit_tolerance — controls if you reuse A3 refinement.
# Optional input when support locations guide the layout
#   contact_points     — verified support ends you want the layout to respond to.
# Outputs
#   panel_surfaces     — the panels of the final layout.
#   panel_errors       — optional panel-fit measurements in model units.
#   attachment_targets — optional panel-edge curves or shared vertex points for supports.
#
# TODO Panelize your canopy surface and choose which geometry to share.
