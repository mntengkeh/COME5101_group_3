"""
Task 3 - Tests and Output Generation
Tests 5-pointed star (even-odd vs non-zero winding), pattern fills, and span seed fill.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from common.canvas import Canvas
from task1_lines.styled_lines import draw_styled_line
from task3_filling.scanline_fill import scanline_fill, ray_crossings_to_right
from task3_filling.pattern_and_seed import (
    solid_pattern,
    checkerboard_pattern,
    diagonal_hatch_pattern,
    span_seed_fill,
)


def draw_polygon_outline(canvas, vertices, colour=(0, 0, 0)):
    n = len(vertices)
    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]
        draw_styled_line(canvas, x1, y1, x2, y2, colour=colour, pattern="1", width=1)


def run_task3_tests(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    print("=== TASK 3: POLYGON FILLING ===")

    # 1. Exact required test case: 5-pointed star
    star_raw = [(10, 0), (16, 18), (1, 7), (19, 7), (4, 18)]
    crossings, winding = ray_crossings_to_right(star_raw, 10, 9)
    print(f"5-pointed star at centre (10, 9): crossings = {crossings}, winding = {winding}")
    assert crossings == 2, f"Expected 2 crossings, got {crossings}"
    assert abs(winding) == 2, f"Expected |winding| == 2, got {winding}"

    # Scale by 20 for display (with small margin so star fits comfortably)
    scale = 20
    margin = 20
    star_scaled = [(x * scale + margin, y * scale + margin) for (x, y) in star_raw]
    centre_scaled = (10 * scale + margin, 9 * scale + margin)

    # Even-odd star: centre pentagon must be EMPTY (background colour)
    bg = (255, 255, 255)
    fill_col = (50, 130, 210)
    c_evenodd = Canvas(440, 420, bg_colour=bg)
    scanline_fill(c_evenodd, star_scaled, colour=fill_col, rule="even_odd")
    draw_polygon_outline(c_evenodd, star_scaled, colour=(20, 40, 80))
    assert c_evenodd.get_pixel(*centre_scaled) == bg, "Even-odd centre should be empty!"
    p_evenodd = os.path.join(output_dir, "task3_star_even_odd.png")
    c_evenodd.save(p_evenodd)

    # Non-zero star: centre pentagon must be FILLED
    c_nonzero = Canvas(440, 420, bg_colour=bg)
    scanline_fill(c_nonzero, star_scaled, colour=(220, 90, 50), rule="non_zero")
    draw_polygon_outline(c_nonzero, star_scaled, colour=(80, 20, 10))
    assert c_nonzero.get_pixel(*centre_scaled) == (220, 90, 50), "Non-zero centre should be filled!"
    p_nonzero = os.path.join(output_dir, "task3_star_non_zero.png")
    c_nonzero.save(p_nonzero)
    print(f"[PASS] Star even-odd (centre empty) saved to {p_evenodd}")
    print(f"[PASS] Star non-zero (centre filled) saved to {p_nonzero}")

    # 2. Pattern fills showcase: solid, checkerboard, diagonal hatching
    c_pat = Canvas(520, 220, bg_colour=bg)
    boxes = [
        ([(30, 40), (160, 40), (160, 180), (30, 180)], solid_pattern((60, 140, 210))),
        ([(195, 40), (325, 40), (325, 180), (195, 180)], checkerboard_pattern((40, 150, 90), (225, 245, 230), cell_size=4)),
        ([(360, 40), (490, 40), (490, 180), (360, 180)], diagonal_hatch_pattern((190, 50, 60), (255, 240, 240), spacing=6, thickness=2)),
    ]
    for poly, pat in boxes:
        scanline_fill(c_pat, poly, pattern_fn=pat, rule="even_odd")
        draw_polygon_outline(c_pat, poly, colour=(30, 30, 30))
    p_pat = os.path.join(output_dir, "task3_pattern_fills.png")
    c_pat.save(p_pat)
    print(f"[PASS] Pattern fills (solid, checkerboard, diagonal hatch) saved to {p_pat}")

    # 3. Span-based seed fill (non-recursive) on a concave polygon
    c_seed = Canvas(320, 260, bg_colour=bg)
    concave = [(40, 40), (280, 40), (280, 220), (190, 220), (190, 120), (130, 120), (130, 220), (40, 220)]
    draw_polygon_outline(c_seed, concave, colour=(20, 20, 20))
    filled = span_seed_fill(c_seed, 80, 80, fill_colour=(245, 190, 50))
    assert filled > 0
    assert c_seed.get_pixel(240, 180) == (245, 190, 50), "Right arm of U-shape should be seed-filled!"
    assert c_seed.get_pixel(160, 180) == bg, "Outside notch should remain untouched!"
    p_seed = os.path.join(output_dir, "task3_span_seed_fill.png")
    c_seed.save(p_seed)
    print(f"[PASS] Span-based seed fill filled {filled} pixels and saved to {p_seed}\n")


if __name__ == "__main__":
    run_task3_tests(os.path.join(ROOT, "output"))
