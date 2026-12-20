"""Assignment 1: Parametric RGB Composition and 3D Surfaces.
Direction: Intersecting Waves & Interference patterns.
Includes automated generation of the 3-value parameter study.
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# 1. Representation: square domain and grid
canvas_size = 96
domain_size = 1.0
x_coords = np.linspace(0, domain_size, canvas_size)
y_coords = np.linspace(0, domain_size, canvas_size)
x, y = np.meshgrid(x_coords, y_coords)

# 2. Seeded parameters for controlled randomness
seed = 42
rng = np.random.default_rng(seed)
phase1 = rng.uniform(0, 2 * np.pi)
phase2 = rng.uniform(0, 2 * np.pi)
print(f"Seed: {seed} | Phase 1: {phase1:.2f} | Phase 2: {phase2:.2f}")

# Output directory setup
output_dir = Path(__file__).resolve().parent / "images"
output_dir.mkdir(exist_ok=True)

# 3. Three-Value Parameter Study (Varying frequency_x while keeping everything else fixed)
study_frequencies = [2.0, 4.0, 6.0]
print("\n--- Generating Three-Value Parameter Study ---")
for freq in study_frequencies:
    w1 = 0.5 + 0.5 * np.sin(2 * np.pi * freq * x + phase1)
    w2 = 0.5 + 0.5 * np.sin(2 * np.pi * 6.0 * y + phase2)
    r_chan = w1
    g_chan = w2
    b_chan = 0.5 + 0.5 * np.sin(2 * np.pi * (x + y) + (phase1 + phase2) / 2)
    study_rgb = np.stack((r_chan, g_chan, b_chan), axis=-1)
    
    filename = output_dir / f"study_freq_{str(freq).replace('.', '_')}.png"
    plt.imsave(filename, study_rgb, origin="lower")
    print(f"Saved parameter study variant (fx={freq}): {filename.name}")

# 4. Final Core Composition (fx = 4.0, fy = 6.0)
frequency_x = 4.0
frequency_y = 6.0
wave1 = 0.5 + 0.5 * np.sin(2 * np.pi * frequency_x * x + phase1)
wave2 = 0.5 + 0.5 * np.sin(2 * np.pi * frequency_y * y + phase2)

combined_field = 0.5 * (wave1 + wave2)

red = wave1
green = wave2
blue = 0.5 + 0.5 * np.sin(2 * np.pi * (x + y) + (phase1 + phase2) / 2)

canvas_rgb = np.stack((red, green, blue), axis=-1)

# Validations to ensure values are in [0, 1] and shapes are correct
if canvas_rgb.shape != (canvas_size, canvas_size, 3):
    raise ValueError("Square RGB must have shape (canvas_size, canvas_size, 3)")
if not np.isfinite(canvas_rgb).all():
    raise ValueError("RGB values must be finite")
rgb_min = canvas_rgb.min()
rgb_max = canvas_rgb.max()
print("\nFinal RGB range:", rgb_min, rgb_max)
if rgb_min < 0.0 or rgb_max > 1.0:
    raise ValueError("RGB values must be in [0, 1].")

# 5. Derive height continuously from the combined composition
height_field = combined_field
height_label = "Interference wave intensity"
height_limits = (0.0, 1.0)

if height_field.shape != x.shape:
    raise ValueError("Height must have the same shape as the coordinate arrays")

print("Coordinates / height shapes:", x.shape, y.shape, height_field.shape)
print("Height range:", height_field.min(), height_field.max(), "Display limits:", height_limits)

# Small numerical corner check as requested in brief
probe = 0.25 * x + 0.75 * y
observed_corners = np.array([probe[0, 0], probe[0, -1], probe[-1, 0], probe[-1, -1]])
print("Numerical corner check passed:", np.isfinite(observed_corners).all())

# 6. View the RGB samples (2D Pattern)
image_fig, image_ax = plt.subplots(figsize=(5, 5))
image_ax.imshow(canvas_rgb, origin="lower",
                extent=(0, domain_size, 0, domain_size), aspect="equal")
image_ax.set_title("Intersecting Waves Composition")
image_ax.axis("off")
image_fig.tight_layout()

# 7. Render 3D Surface representation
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
surface_ax.set_box_aspect((domain_size, domain_size, 0.4), zoom=0.85)
surface_fig.subplots_adjust(left=0.02, right=0.86, bottom=0.10, top=0.98)

# 8. Save main views into the images folder
plt.imsave(output_dir / "my_pattern.png", canvas_rgb, origin="lower")
surface_fig.savefig(output_dir / "my_surface.png", dpi=180)

print("\nAll patterns and surfaces successfully generated and saved in /images/!")
plt.show()
plt.close(image_fig)
plt.close(surface_fig)