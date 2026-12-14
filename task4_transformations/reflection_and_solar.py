"""
Task 4 - Reflection About a Line & Solar System Animation
Author: Tasha Maxwell Ntengkeh (UBa23E0300)
"""

import math
import os
from PIL import Image

from common.canvas import Canvas
from task2_ellipses.midpoint_ellipse import midpoint_ellipse
from task3_filling.pattern_and_seed import span_seed_fill
from task4_transformations.matrices import (
    translation_matrix,
    rotation_matrix_rad,
    reflection_x_matrix,
    compose_matrices,
    apply_matrix_to_point,
)


def reflect_about_line(m, c):
    """
    Build the 3x3 reflection matrix about the line y = m*x + c as the composite:
        T(0, c) * R(theta) * Ref_x * R(-theta) * T(0, -c)
    where tan(theta) = m.
    """
    theta = math.atan(m)
    return compose_matrices([
        translation_matrix(0, c),
        rotation_matrix_rad(theta),
        reflection_x_matrix(),
        rotation_matrix_rad(-theta),
        translation_matrix(0, -c),
    ])


def draw_filled_body(canvas, cx, cy, radius, outline_colour, fill_colour):
    """Draw a planet/sun/moon using our own midpoint ellipse + span seed fill."""
    midpoint_ellipse(cx, cy, radius, radius, canvas=canvas, colour=outline_colour)
    span_seed_fill(canvas, cx, cy, fill_colour)


def generate_solar_system_animation(output_dir, num_frames=36):
    """
    Generate a solar system animation of at least 36 frames:
      - Sun at the centre
      - Planet orbiting the sun
      - Moon orbiting the planet
    Positions are computed by a hierarchy of 3x3 transformation matrices,
    and bodies are drawn using our own midpoint ellipse and span seed fill.
    """
    frames_dir = os.path.join(output_dir, "solar_system_frames")
    os.makedirs(frames_dir, exist_ok=True)

    width, height = 400, 400
    sun_x, sun_y = 200, 200
    planet_orbit_r = 120
    moon_orbit_r = 36

    space_bg = (12, 16, 34)
    orbit_col = (55, 65, 95)
    moon_orbit_col = (70, 85, 115)

    # Tiny background stars (fixed coordinates)
    stars = [
        (35, 360), (85, 320), (340, 355), (370, 280), (50, 60),
        (130, 45), (310, 50), (360, 110), (270, 370), (25, 210),
    ]

    frame_images = []
    strip_indices = [0, 9, 18, 27]
    strip_frames = []

    for frame in range(num_frames):
        canvas = Canvas(width, height, bg_colour=space_bg)

        # Draw background stars
        for sx, sy in stars:
            canvas.set_pixel(sx, sy, (220, 225, 250))

        # Angles for this frame
        planet_angle_rad = math.radians(frame * (360.0 / num_frames))
        moon_angle_rad = math.radians(frame * (3 * 360.0 / num_frames))

        # --- Hierarchy of 3x3 Transformation Matrices ---
        # 1. Sun world transform: at centre of canvas
        M_sun = translation_matrix(sun_x, sun_y)

        # 2. Planet world transform: child of Sun
        #    M_planet = M_sun * R(planet_angle) * T(planet_orbit_r, 0)
        M_planet = compose_matrices([
            M_sun,
            rotation_matrix_rad(planet_angle_rad),
            translation_matrix(planet_orbit_r, 0),
        ])

        # 3. Moon world transform: child of Planet
        #    M_moon = M_planet * R(moon_angle) * T(moon_orbit_r, 0)
        M_moon = compose_matrices([
            M_planet,
            rotation_matrix_rad(moon_angle_rad),
            translation_matrix(moon_orbit_r, 0),
        ])

        # Extract world positions by applying each matrix to local origin (0, 0)
        sun_pos = apply_matrix_to_point(M_sun, (0, 0))
        planet_pos = apply_matrix_to_point(M_planet, (0, 0))
        moon_pos = apply_matrix_to_point(M_moon, (0, 0))

        sx, sy = int(round(sun_pos[0])), int(round(sun_pos[1]))
        px, py = int(round(planet_pos[0])), int(round(planet_pos[1]))
        mx, my = int(round(moon_pos[0])), int(round(moon_pos[1]))

        # Draw orbit paths using our own midpoint ellipse (skipping pixels inside bodies
        # so span_seed_fill fills each planet/moon cleanly on all 36 frames)
        planet_r, moon_r = 13, 6
        for ox, oy in midpoint_ellipse(sx, sy, planet_orbit_r, planet_orbit_r):
            in_planet = (ox - px) ** 2 + (oy - py) ** 2 <= (planet_r + 1) ** 2
            in_moon = (ox - mx) ** 2 + (oy - my) ** 2 <= (moon_r + 1) ** 2
            if not in_planet and not in_moon:
                canvas.set_pixel(ox, oy, orbit_col)
        for ox, oy in midpoint_ellipse(px, py, moon_orbit_r, moon_orbit_r):
            if (ox - mx) ** 2 + (oy - my) ** 2 > (moon_r + 1) ** 2:
                canvas.set_pixel(ox, oy, moon_orbit_col)

        # Draw Sun, Planet, and Moon with own ellipse + span seed fill
        draw_filled_body(canvas, sx, sy, 28, outline_colour=(255, 220, 60), fill_colour=(255, 195, 30))
        draw_filled_body(canvas, px, py, planet_r, outline_colour=(80, 180, 255), fill_colour=(45, 135, 230))
        draw_filled_body(canvas, mx, my, moon_r, outline_colour=(225, 225, 235), fill_colour=(195, 195, 210))

        frame_path = os.path.join(frames_dir, f"frame_{frame:02d}.png")
        canvas.save(frame_path)
        frame_images.append(canvas.image.copy())

        if frame in strip_indices:
            strip_frames.append(canvas.image.copy())

    # Save an animated GIF of all 36 frames
    gif_path = os.path.join(output_dir, "task4_solar_system.gif")
    frame_images[0].save(
        gif_path,
        save_all=True,
        append_images=frame_images[1:],
        duration=90,
        loop=0,
    )

    # Save a 4-frame strip (frames 0, 9, 18, 27) for the PDF report
    strip_w = width * len(strip_frames)
    strip_img = Image.new("RGB", (strip_w, height), space_bg)
    for idx, im in enumerate(strip_frames):
        strip_img.paste(im, (idx * width, 0))
    strip_path = os.path.join(output_dir, "task4_solar_system_strip.png")
    strip_img.save(strip_path)

    return frames_dir, gif_path, strip_path
