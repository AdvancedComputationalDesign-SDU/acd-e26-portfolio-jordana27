"""Assignment 1: Parametric RGB Composition and 3D Surfaces.

This ramp demonstrates the field/image/surface workflow, not a finished design.
Replace it with your own interacting continuous fields and RGB channel rules.
A mathematical function can be written as sequential array calculations;
defining Python functions becomes a focus later in the course.
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# 1. Representation: rows correspond to y; columns correspond to x.
# One size for both axes keeps the image square; equal coordinate spans keep
# the preview, saved pixels, and surface consistent in their x/y proportions.
# Change canvas_size for resolution studies while keeping domain_size fixed.
canvas_size = 96
domain_size = 1.0
x_coords = np.linspace(0, domain_size, canvas_size)
y_coords = np.linspace(0, domain_size, canvas_size)
x, y = np.meshgrid(x_coords, y_coords)

# 2. Seeded parameters can vary a continuous rule reproducibly.
seed = 42
rng = np.random.default_rng(seed)
# phase = rng.uniform(0, 2 * np.pi)
# TODO: Use a seeded parameter in your own spatial rule and record its value.

# 3. A simple continuous ramp, sampled at the x/y coordinates above.
# Predict its values at (0, 0), the domain center, and the opposite corner.
field = 0.5 * (x / domain_size + y / domain_size)
# TODO: Replace this ramp with at least two interacting continuous components.
# Possible components to inspect separately before composing:
# wave = 0.5 + 0.5 * np.sin(2 * np.pi * 3 * x)
# distance = np.sqrt((x - domain_size / 2)**2 + (y - domain_size / 2)**2)
# Both coordinates should influence your composition. A single wave or sliced
# bands alone are not the target. Required RGB and height mappings must remain
# continuous across the domain. Save any discrete glitch experiments separately.

# 4. Square RGB has shape (canvas_size, canvas_size, 3).
# Each channel needs a deliberate, continuous spatial rule.
red = field.copy()
green = field.copy()
blue = field.copy()
# TODO: Develop different continuous channel rules, for example by evaluating
# related fields at shifted coordinates or with different phases.
canvas_rgb = np.stack((red, green, blue), axis=-1)
# Check the representation before display. Choose any remapping deliberately.
if canvas_rgb.shape != (canvas_size, canvas_size, 3):
    raise ValueError("Square RGB must have shape (canvas_size, canvas_size, 3)")
if not np.isfinite(canvas_rgb).all():
    raise ValueError("RGB values must be finite")
rgb_min = canvas_rgb.min()
rgb_max = canvas_rgb.max()
print("RGB range:", rgb_min, rgb_max)
if rgb_min < 0.0 or rgb_max > 1.0:
    raise ValueError(
        "RGB values must be in [0, 1]. Inspect your fields and choose an "
        "explicit remapping, or document deliberate clipping before this check."
    )

# 5. Derive height continuously from this same composition.
# This starting mapping uses red intensity. Update both the mapping and label
# if you choose a different channel, an average, or the tutorial's rgb2gray.
height_field = canvas_rgb[:, :, 0]
height_label = "Red channel intensity"
# None fits the height data. For comparisons, use one fixed (min, max) tuple
# that contains the heights of every variant, for example (0, 1).
height_limits = None
# An average can cancel variation: R=F, G=1-F, B=0.5 has mean 0.5 everywhere.
# TODO: Explain which features your height mapping preserves or loses.
if height_field.shape != x.shape:
    raise ValueError("Height must have the same shape as the coordinate arrays")
if not np.isfinite(height_field).all():
    raise ValueError("Height values must be finite; inspect your height mapping")
height_min = height_field.min()
height_max = height_field.max()
if height_limits is None:
    # Leave visible space around a flat surface as well as a varying one.
    padding = 0.05 * max(height_max - height_min, abs(height_min), abs(height_max), 1.0)
    height_limits = (height_min - padding, height_max + padding)
if (not np.isfinite(height_limits).all()
        or height_limits[0] >= height_limits[1]):
    raise ValueError("Height limits must be finite and ordered from low to high")
if height_min < height_limits[0] or height_max > height_limits[1]:
    raise ValueError("Height limits must contain all heights; widen the limits")
print("Coordinates / height:", x.shape, y.shape, height_field.shape)
print("Shape:", canvas_rgb.shape, "Range:", canvas_rgb.min(), canvas_rgb.max())
print("Height range:", height_min, height_max, "Display limits:", height_limits)
print("Seed:", seed)

# 6. View the RGB samples with row 0 at the bottom, matching increasing y.
image_fig, image_ax = plt.subplots(figsize=(5, 5))
image_ax.imshow(canvas_rgb, origin="lower",
                extent=(0, domain_size, 0, domain_size), aspect="equal")
image_ax.set_title("Starter ramp: develop your own field and RGB rules")
image_ax.axis("off")
image_fig.tight_layout()

# 7. Start with the full grid. A larger step can alias fine patterns into false
# broad ripples. Compare with the full grid before accepting a reduced view;
# also re-evaluate on a finer grid to check the field's original sampling.
# If reducing the view, select coordinates, heights, and colors identically.
sample_step = 1
plot_x = x[::sample_step, ::sample_step]
plot_y = y[::sample_step, ::sample_step]
plot_z = height_field[::sample_step, ::sample_step]
plot_rgb = canvas_rgb[::sample_step, ::sample_step]

surface_fig = plt.figure(figsize=(7, 5))
surface_ax = surface_fig.add_subplot(projection="3d")
surface_ax.plot_surface(plot_x, plot_y, plot_z, facecolors=plot_rgb,
                        rstride=1, cstride=1, shade=False, linewidth=0,
                        antialiased=False)
surface_ax.set(xlabel="x coordinate", ylabel="y coordinate",
               zlabel=height_label, zlim=height_limits)
# A shallow vertical display changes the appearance, not the stored heights.
# State this aspect ratio in your write-up; these heights have no physical units.
surface_ax.set_box_aspect((domain_size, domain_size, 0.4), zoom=0.85)
surface_fig.subplots_adjust(left=0.02, right=0.86, bottom=0.10, top=0.98)

# 8. Save both views beside this script. Replace the ramp with your own design
# before selecting outputs for submission. Later runs replace these two files.
# imsave saves RGB pixels; savefig saves the surface with its axes.
output_dir = Path(__file__).resolve().parent / "images"
output_dir.mkdir(exist_ok=True)
plt.imsave(output_dir / "my_pattern.png", canvas_rgb, origin="lower")
surface_fig.savefig(output_dir / "my_surface.png", dpi=180)
# Open both saved files and check that orientation and colors correspond.
plt.show()
plt.close(image_fig)
plt.close(surface_fig)
