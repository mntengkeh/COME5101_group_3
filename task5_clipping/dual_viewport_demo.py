"""
Task 5 - Dual Viewport Interactive Demo
Author: Talla Jones Muchuo (UBa23E0295)

Displays the same 2D world scene in TWO side-by-side viewports:
  - Left viewport:  Full overview of the world scene (showing the red zoom box)
  - Right viewport: Zoomed window clipped with Cohen-Sutherland, Sutherland-Hodgman,
                    and point clipping, then mapped via window-to-viewport.

Run directly (`python3 task5_clipping/dual_viewport_demo.py`) to open
an interactive Matplotlib display window where ARROW KEYS move the zoomed window.
Matplotlib is used ONLY to display the pixel canvas (never to draw shapes).
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from common.canvas import Canvas
from task1_lines.styled_lines import draw_styled_line
from task2_ellipses.midpoint_ellipse import fill_circle
from task3_filling.scanline_fill import scanline_fill
from task3_filling.pattern_and_seed import diagonal_hatch_pattern
from task4_transformations.matrices import apply_matrix_to_point, apply_matrix_to_points
from task5_clipping.cohen_sutherland import cohen_sutherland_clip, clip_point
from task5_clipping.sutherland_hodgman import (
    sutherland_hodgman_clip,
    window_to_viewport_matrix,
)


def get_sample_scene():
    """Return a world scene in [0, 100] x [0, 100] with polygons, lines, and markers."""
    polygons = [
        # Large triangle (mountain / roof)
        ([(15, 10), (55, 85), (88, 22)], (95, 175, 235), None),
        # Overlapping diamond with diagonal hatch
        ([(40, 25), (65, 50), (40, 75), (15, 50)],
         None,
         diagonal_hatch_pattern((220, 80, 60), (255, 225, 215), spacing=6, thickness=2)),
        # Small pentagon in upper-right
        ([(68, 62), (82, 58), (90, 72), (80, 88), (64, 78)], (100, 195, 125), None),
    ]
    lines = [
        ((5, 15), (95, 80), (20, 40, 120), "1"),
        ((10, 90), (90, 10), (160, 40, 160), "11110000"),
        ((5, 50), (95, 50), (90, 90, 90), "1010"),
    ]
    markers = [
        (25, 35), (40, 50), (55, 65), (72, 42),
        (30, 72), (62, 28), (80, 75), (48, 38),
    ]
    return polygons, lines, markers


def _draw_rect_outline(canvas, x0, y0, x1, y1, colour, pattern="1", width=1):
    draw_styled_line(canvas, x0, y0, x1, y0, colour=colour, pattern=pattern, width=width)
    draw_styled_line(canvas, x1, y0, x1, y1, colour=colour, pattern=pattern, width=width)
    draw_styled_line(canvas, x1, y1, x0, y1, colour=colour, pattern=pattern, width=width)
    draw_styled_line(canvas, x0, y1, x0, y0, colour=colour, pattern=pattern, width=width)


def _render_scene_in_viewport(canvas, world_window, viewport, polygons, lines, markers):
    """Clip all scene primitives to world_window and render them into viewport."""
    xw_min, yw_min, xw_max, yw_max = world_window
    xv_min, yv_min, xv_max, yv_max = viewport
    M = window_to_viewport_matrix(world_window, viewport)

    # Viewport background & border
    bg_poly = [(xv_min, yv_min), (xv_max, yv_min), (xv_max, yv_max), (xv_min, yv_max)]
    scanline_fill(canvas, bg_poly, colour=(250, 252, 255))

    # 1. Polygons (clipped with Sutherland-Hodgman, filled with scanline_fill)
    for poly, col, pat in polygons:
        clipped_poly = sutherland_hodgman_clip(poly, xw_min, yw_min, xw_max, yw_max)
        if len(clipped_poly) >= 3:
            vp_poly = apply_matrix_to_points(M, clipped_poly)
            scanline_fill(canvas, vp_poly, colour=col, pattern_fn=pat)
            # Draw clipped polygon outline
            for i in range(len(vp_poly)):
                p1 = vp_poly[i]
                p2 = vp_poly[(i + 1) % len(vp_poly)]
                draw_styled_line(canvas, p1[0], p1[1], p2[0], p2[1], colour=(40, 40, 40), width=1)

    # 2. Lines (clipped with Cohen-Sutherland, drawn with draw_styled_line)
    for (x1, y1), (x2, y2), col, pat in lines:
        clipped = cohen_sutherland_clip(x1, y1, x2, y2, xw_min, yw_min, xw_max, yw_max)
        if clipped is not None:
            p1 = apply_matrix_to_point(M, clipped[0])
            p2 = apply_matrix_to_point(M, clipped[1])
            draw_styled_line(canvas, p1[0], p1[1], p2[0], p2[1], colour=col, pattern=pat, width=2)

    # 3. Point markers (clipped with clip_point, drawn with midpoint circle inside viewport)
    for mx, my in markers:
        if clip_point(mx, my, xw_min, yw_min, xw_max, yw_max):
            vx, vy = apply_matrix_to_point(M, (mx, my))
            ivx, ivy = int(round(vx)), int(round(vy))
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    if dx * dx + dy * dy <= 16:
                        px, py = ivx + dx, ivy + dy
                        if xv_min <= px <= xv_max and yv_min <= py <= yv_max:
                            canvas.set_pixel(px, py, (220, 30, 30))

    # Viewport frame
    _draw_rect_outline(canvas, xv_min, yv_min, xv_max, yv_max, colour=(30, 30, 30), width=2)


def render_dual_viewports(zoom_window=(25, 25, 65, 65)):
    """Render both the overview viewport (left) and zoomed viewport (right) onto a Canvas."""
    canvas = Canvas(760, 400, bg_colour=(235, 238, 244))
    world_full = (0, 0, 100, 100)
    vp_left = (30, 30, 360, 360)
    vp_right = (400, 30, 730, 360)

    polygons, lines, markers = get_sample_scene()

    # Left viewport: full overview
    _render_scene_in_viewport(canvas, world_full, vp_left, polygons, lines, markers)

    # Highlight the zoomed window inside the left overview viewport
    M_overview = window_to_viewport_matrix(world_full, vp_left)
    zx0, zy0 = apply_matrix_to_point(M_overview, (zoom_window[0], zoom_window[1]))
    zx1, zy1 = apply_matrix_to_point(M_overview, (zoom_window[2], zoom_window[3]))
    _draw_rect_outline(canvas, zx0, zy0, zx1, zy1, colour=(220, 30, 30), pattern="11110000", width=2)

    # Right viewport: zoomed & clipped view
    _render_scene_in_viewport(canvas, zoom_window, vp_right, polygons, lines, markers)

    return canvas


def run_interactive_viewer():
    """
    Open an interactive Matplotlib display window.
    Use Up / Down / Left / Right arrow keys to move the zoomed window.
    """
    import matplotlib.pyplot as plt

    state = {"xmin": 25.0, "ymin": 25.0, "size": 40.0, "step": 5.0}

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.axis("off")

    def current_window():
        return (
            state["xmin"],
            state["ymin"],
            state["xmin"] + state["size"],
            state["ymin"] + state["size"],
        )

    canvas = render_dual_viewports(current_window())
    img_display = ax.imshow(canvas.image)
    ax.set_title("Left: Overview | Right: Zoomed Viewport (Use Arrow Keys to Move Zoom Box)")

    def on_key(event):
        s = state["step"]
        max_pos = 100.0 - state["size"]
        if event.key == "left":
            state["xmin"] = max(0.0, state["xmin"] - s)
        elif event.key == "right":
            state["xmin"] = min(max_pos, state["xmin"] + s)
        elif event.key == "down":
            state["ymin"] = max(0.0, state["ymin"] - s)
        elif event.key == "up":
            state["ymin"] = min(max_pos, state["ymin"] + s)
        else:
            return

        new_canvas = render_dual_viewports(current_window())
        img_display.set_data(new_canvas.image)
        fig.canvas.draw_idle()

    fig.canvas.mpl_connect("key_press_event", on_key)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    run_interactive_viewer()
