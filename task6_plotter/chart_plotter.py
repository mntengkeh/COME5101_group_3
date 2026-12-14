"""
Task 6 - Integrated Data-Plotting Program
Author: Asanji Karl Nsoh (UBa23E0214)

Combines Tasks 1-5 to plot monthly rainfall data from a CSV file:
  - Axes with tick marks and dotted gridlines (Task 1)
  - Pattern-filled bar chart clipped via Sutherland-Hodgman (Tasks 3 & 5)
  - Dashed line graph with midpoint-circle point markers clipped via
    Cohen-Sutherland and point clipping (Tasks 1, 2 & 5)
  - Data mapped to plot area using window-to-viewport transformation (Tasks 4 & 5)
  - Legend box and pixel-drawn labels (no built-in drawing or text functions)
"""

import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from common.canvas import Canvas
from task1_lines.styled_lines import draw_styled_line
from task2_ellipses.midpoint_ellipse import midpoint_ellipse, fill_circle
from task3_filling.scanline_fill import scanline_fill
from task3_filling.pattern_and_seed import diagonal_hatch_pattern
from task4_transformations.matrices import apply_matrix_to_point, apply_matrix_to_points
from task5_clipping.cohen_sutherland import cohen_sutherland_clip, clip_point
from task5_clipping.sutherland_hodgman import (
    sutherland_hodgman_clip,
    window_to_viewport_matrix,
)
from task6_plotter.bitmap_font import draw_text


def read_rainfall_csv(csv_path):
    """Read (month, rainfall_mm) pairs from a CSV file."""
    months = []
    values = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            months.append(row["month"].strip())
            values.append(float(row["rainfall_mm"]))
    return months, values


def _draw_rect(canvas, x0, y0, x1, y1, colour, width=1):
    draw_styled_line(canvas, x0, y0, x1, y0, colour=colour, width=width)
    draw_styled_line(canvas, x1, y0, x1, y1, colour=colour, width=width)
    draw_styled_line(canvas, x1, y1, x0, y1, colour=colour, width=width)
    draw_styled_line(canvas, x0, y1, x0, y0, colour=colour, width=width)


def plot_rainfall_chart(csv_path, output_path):
    """Render the complete Bamenda rainfall bar + line chart and save to output_path."""
    months, values = read_rainfall_csv(csv_path)
    n = len(months)

    canvas = Canvas(860, 540, bg_colour=(255, 255, 255))

    # World data window: x in [0, n+1], y in [0, 450] mm
    world_window = (0.0, 0.0, float(n + 1), 450.0)
    # Plot viewport inside the canvas (leaving room for title and axis labels)
    plot_viewport = (90.0, 80.0, 810.0, 450.0)
    M_vp = window_to_viewport_matrix(world_window, plot_viewport)

    xw_min, yw_min, xw_max, yw_max = world_window
    xv_min, yv_min, xv_max, yv_max = plot_viewport

    # 1. Light background for the plot area
    plot_bg_poly = [(xv_min, yv_min), (xv_max, yv_min), (xv_max, yv_max), (xv_min, yv_max)]
    scanline_fill(canvas, plot_bg_poly, colour=(248, 250, 254))

    # 2. Horizontal dotted gridlines + Y-axis tick marks and labels (0 to 450 step 50)
    for y_val in range(0, 451, 50):
        _, vy = apply_matrix_to_point(M_vp, (0.0, float(y_val)))
        ivy = int(round(vy))
        if y_val > 0:
            draw_styled_line(canvas, xv_min, ivy, xv_max, ivy,
                             colour=(195, 205, 220), pattern="1000", width=1)
        # Tick mark
        draw_styled_line(canvas, xv_min - 6, ivy, xv_min, ivy, colour=(30, 30, 30), width=2)
        # Numeric label (right-aligned)
        label = str(y_val)
        label_x = xv_min - 12 - len(label) * 6
        draw_text(canvas, label, label_x, ivy - 3, colour=(30, 30, 30), scale=1)

    # 3. Pattern-filled bar chart (clipped with Sutherland-Hodgman & viewport-mapped)
    bar_half_w = 0.32
    bar_pattern = diagonal_hatch_pattern(
        line_colour=(35, 110, 195),
        bg_colour=(175, 215, 250),
        spacing=6,
        thickness=2,
        direction=1,
    )
    bar_outline = (25, 75, 145)

    for idx, val in enumerate(values):
        cx = float(idx + 1)
        bar_world = [
            (cx - bar_half_w, 0.0),
            (cx + bar_half_w, 0.0),
            (cx + bar_half_w, val),
            (cx - bar_half_w, val),
        ]
        # Clip bar polygon to the world plot window
        clipped_bar = sutherland_hodgman_clip(bar_world, xw_min, yw_min, xw_max, yw_max)
        if len(clipped_bar) >= 3:
            bar_vp = apply_matrix_to_points(M_vp, clipped_bar)
            scanline_fill(canvas, bar_vp, pattern_fn=bar_pattern, rule="even_odd")
            for i in range(len(bar_vp)):
                a = bar_vp[i]
                b = bar_vp[(i + 1) % len(bar_vp)]
                draw_styled_line(canvas, a[0], a[1], b[0], b[1], colour=bar_outline, width=1)

        # X-axis tick mark + month label
        vx, _ = apply_matrix_to_point(M_vp, (cx, 0.0))
        ivx = int(round(vx))
        draw_styled_line(canvas, ivx, yv_min - 6, ivx, yv_min, colour=(30, 30, 30), width=2)
        draw_text(canvas, months[idx], ivx - 9, yv_min - 20, colour=(30, 30, 30), scale=1)

    # 4. Dashed line graph of the same data (clipped with Cohen-Sutherland)
    line_colour = (210, 45, 40)
    data_points = [(float(idx + 1), val) for idx, val in enumerate(values)]

    for i in range(len(data_points) - 1):
        p1, p2 = data_points[i], data_points[i + 1]
        clipped_seg = cohen_sutherland_clip(
            p1[0], p1[1], p2[0], p2[1], xw_min, yw_min, xw_max, yw_max
        )
        if clipped_seg is not None:
            vp1 = apply_matrix_to_point(M_vp, clipped_seg[0])
            vp2 = apply_matrix_to_point(M_vp, clipped_seg[1])
            draw_styled_line(
                canvas, vp1[0], vp1[1], vp2[0], vp2[1],
                colour=line_colour, pattern="11110000", width=2,
            )

    # 5. Point markers (clipped with clip_point, drawn with midpoint circle)
    for px, py in data_points:
        if clip_point(px, py, xw_min, yw_min, xw_max, yw_max):
            vx, vy = apply_matrix_to_point(M_vp, (px, py))
            ivx, ivy = int(round(vx)), int(round(vy))
            fill_circle(canvas, ivx, ivy, 5, colour=(220, 45, 40))
            midpoint_ellipse(ivx, ivy, 5, 5, canvas=canvas, colour=(95, 15, 15))

    # 6. Solid 3-pixel-thick X and Y axes + subtle top/right border
    draw_styled_line(canvas, xv_min, yv_min, xv_max, yv_min, colour=(20, 20, 20), width=3)
    draw_styled_line(canvas, xv_min, yv_min, xv_min, yv_max, colour=(20, 20, 20), width=3)
    draw_styled_line(canvas, xv_max, yv_min, xv_max, yv_max, colour=(170, 175, 185), width=1)
    draw_styled_line(canvas, xv_min, yv_max, xv_max, yv_max, colour=(170, 175, 185), width=1)

    # 7. Legend box (top-left inside plot area)
    lx0, ly0, lx1, ly1 = 110, 365, 335, 435
    legend_poly = [(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)]
    scanline_fill(canvas, legend_poly, colour=(255, 255, 255))
    _draw_rect(canvas, lx0, ly0, lx1, ly1, colour=(40, 40, 40), width=2)

    # Legend item 1: Pattern-filled bar swatch
    swatch_poly = [(lx0 + 14, ly1 - 28), (lx0 + 44, ly1 - 28), (lx0 + 44, ly1 - 12), (lx0 + 14, ly1 - 12)]
    scanline_fill(canvas, swatch_poly, pattern_fn=bar_pattern)
    _draw_rect(canvas, lx0 + 14, ly1 - 28, lx0 + 44, ly1 - 12, colour=bar_outline, width=1)
    draw_text(canvas, "BAR CHART (RAINFALL)", lx0 + 54, ly1 - 24, colour=(20, 20, 20), scale=1)

    # Legend item 2: Dashed line + circle marker swatch
    draw_styled_line(canvas, lx0 + 14, ly0 + 20, lx0 + 44, ly0 + 20,
                     colour=line_colour, pattern="11110000", width=2)
    fill_circle(canvas, lx0 + 29, ly0 + 20, 4, colour=(220, 45, 40))
    midpoint_ellipse(lx0 + 29, ly0 + 20, 4, 4, canvas=canvas, colour=(95, 15, 15))
    draw_text(canvas, "LINE GRAPH + MARKERS", lx0 + 54, ly0 + 16, colour=(20, 20, 20), scale=1)

    # 8. Chart title & axis titles (drawn pixel-by-pixel with bitmap_font)
    draw_text(canvas, "BAMENDA MONTHLY RAINFALL (MM) - GROUP 3", 170, 490, colour=(20, 35, 70), scale=2)
    draw_text(canvas, "MONTH", 425, 28, colour=(30, 30, 30), scale=2)
    draw_text(canvas, "MM", 22, 460, colour=(30, 30, 30), scale=2)

    canvas.save(output_path)
    return canvas


if __name__ == "__main__":
    csv_file = os.path.join(ROOT, "task6_plotter", "rainfall_bamenda.csv")
    out_file = os.path.join(ROOT, "output", "task6_bamenda_rainfall_chart.png")
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    plot_rainfall_chart(csv_file, out_file)
    print(f"Chart saved to {out_file}")
