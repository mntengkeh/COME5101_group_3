"""
Task 5 - Tests and Output Generation
Verifies Cohen-Sutherland, Sutherland-Hodgman, point clipping, and dual viewports.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from common.canvas import Canvas
from task1_lines.styled_lines import draw_styled_line
from task3_filling.scanline_fill import scanline_fill
from task5_clipping.cohen_sutherland import (
    compute_outcode,
    cohen_sutherland_clip,
    clip_point,
)
from task5_clipping.sutherland_hodgman import (
    sutherland_hodgman_clip,
    window_to_viewport_matrix,
)
from task4_transformations.matrices import apply_matrix_to_point, apply_matrix_to_points
from task5_clipping.dual_viewport_demo import render_dual_viewports


def points_close(a, b, tol=0.02):
    return abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol


def polygon_matches_cyclic(actual, expected, tol=0.02):
    if len(actual) != len(expected):
        return False
    n = len(expected)
    # Check both forward and reversed cyclic shifts
    for candidate in (expected, list(reversed(expected))):
        for shift in range(n):
            if all(points_close(actual[i], candidate[(i + shift) % n], tol) for i in range(n)):
                return True
    return False


def run_task5_tests(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    print("=== TASK 5: CLIPPING & VIEWPORTS ===")

    xmin, ymin, xmax, ymax = 10, 10, 30, 25

    # 1. Cohen-Sutherland Test 1: (5, 15)-(35, 30) -> (10, 17.5)-(25, 25)
    print("Test 1: Cohen-Sutherland segment (5, 15)-(35, 30):")
    c1 = compute_outcode(5, 15, xmin, ymin, xmax, ymax)
    c2 = compute_outcode(35, 30, xmin, ymin, xmax, ymax)
    assert f"{c1:04b}" == "0001" and f"{c2:04b}" == "1010"
    res1 = cohen_sutherland_clip(5, 15, 35, 30, xmin, ymin, xmax, ymax, verbose=True)
    assert res1 is not None
    assert points_close(res1[0], (10, 17.5)) and points_close(res1[1], (25, 25))
    print("[PASS] Segment (5, 15)-(35, 30) clipped to (10, 17.5)-(25, 25).")

    # 2. Cohen-Sutherland Test 2: (0, 0)-(8, 30) -> trivially rejected
    print("Test 2: Cohen-Sutherland segment (0, 0)-(8, 30):")
    c3 = compute_outcode(0, 0, xmin, ymin, xmax, ymax)
    c4 = compute_outcode(8, 30, xmin, ymin, xmax, ymax)
    assert f"{c3:04b}" == "0101" and f"{c4:04b}" == "1001"
    assert f"{(c3 & c4):04b}" == "0001"
    res2 = cohen_sutherland_clip(0, 0, 8, 30, xmin, ymin, xmax, ymax, verbose=True)
    assert res2 is None
    print("[PASS] Segment (0, 0)-(8, 30) trivially rejected (AND = 0001).")

    # 3. Point clipping check
    assert clip_point(20, 15, xmin, ymin, xmax, ymax) is True
    assert clip_point(5, 15, xmin, ymin, xmax, ymax) is False
    print("[PASS] Point clipping verified.")

    # 4. Sutherland-Hodgman Test 3: Triangle (15, 5), (35, 20), (20, 30) -> hexagon
    print("Test 3: Sutherland-Hodgman triangle (15, 5), (35, 20), (20, 30):")
    tri = [(15, 5), (35, 20), (20, 30)]
    clipped_hex = sutherland_hodgman_clip(tri, xmin, ymin, xmax, ymax, verbose=True)
    expected_hex = [
        (19, 25), (16, 10), (21.67, 10),
        (30, 16.25), (30, 23.33), (27.5, 25),
    ]
    assert polygon_matches_cyclic(clipped_hex, expected_hex), (
        f"Hexagon mismatch!\nGot: {clipped_hex}\nExp: {expected_hex}"
    )
    print("[PASS] Clipped triangle matches expected hexagon vertices.")

    # 5. Save visual diagram of the 3 clipping test cases
    c_test = Canvas(420, 360, bg_colour=(255, 255, 255))
    M = window_to_viewport_matrix((-2, -2, 38, 33), (20, 20, 400, 340))
    # Draw original triangle outline (light grey) and clipped hexagon (filled blue)
    vp_tri = apply_matrix_to_points(M, tri)
    vp_hex = apply_matrix_to_points(M, clipped_hex)
    scanline_fill(c_test, vp_hex, colour=(170, 210, 250))
    for i in range(3):
        a, b = vp_tri[i], vp_tri[(i + 1) % 3]
        draw_styled_line(c_test, a[0], a[1], b[0], b[1], colour=(180, 180, 180), pattern="1010", width=1)
    for i in range(len(vp_hex)):
        a, b = vp_hex[i], vp_hex[(i + 1) % len(vp_hex)]
        draw_styled_line(c_test, a[0], a[1], b[0], b[1], colour=(20, 80, 190), width=2)

    # Original segments (dashed grey) and clipped segment 1 (thick green)
    for (p_a, p_b) in [((5, 15), (35, 30)), ((0, 0), (8, 30))]:
        va, vb = apply_matrix_to_point(M, p_a), apply_matrix_to_point(M, p_b)
        draw_styled_line(c_test, va[0], va[1], vb[0], vb[1], colour=(190, 110, 110), pattern="1010", width=1)
    ca, cb = apply_matrix_to_point(M, res1[0]), apply_matrix_to_point(M, res1[1])
    draw_styled_line(c_test, ca[0], ca[1], cb[0], cb[1], colour=(20, 150, 60), width=3)

    # Clipping window rectangle (black)
    w_pts = [
        apply_matrix_to_point(M, (xmin, ymin)),
        apply_matrix_to_point(M, (xmax, ymin)),
        apply_matrix_to_point(M, (xmax, ymax)),
        apply_matrix_to_point(M, (xmin, ymax)),
    ]
    for i in range(4):
        a, b = w_pts[i], w_pts[(i + 1) % 4]
        draw_styled_line(c_test, a[0], a[1], b[0], b[1], colour=(20, 20, 20), width=2)

    clip_img = os.path.join(output_dir, "task5_clipping_tests.png")
    c_test.save(clip_img)
    print(f"[PASS] Clipping test diagram saved to {clip_img}")

    # 6. Dual viewport static screenshot (overview + zoomed window)
    dual_canvas = render_dual_viewports(zoom_window=(25, 25, 65, 65))
    dual_img = os.path.join(output_dir, "task5_dual_viewports.png")
    dual_canvas.save(dual_img)
    print(f"[PASS] Dual-viewport screenshot saved to {dual_img}\n")


if __name__ == "__main__":
    run_task5_tests(os.path.join(ROOT, "output"))
