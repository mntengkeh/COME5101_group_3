"""
Task 2 - Tests and Output Generation
Tests midpoint ellipse (rx=8, ry=6), circle special case (rx=ry), and atom picture.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from common.canvas import Canvas
from task2_ellipses.midpoint_ellipse import (
    midpoint_ellipse_q1,
    midpoint_ellipse,
    draw_atom_picture,
)


def run_task2_tests(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    print("=== TASK 2: ELLIPSES ===")

    # 1. Exact required test case: rx = 8, ry = 6, centre (0, 0), first quadrant
    r1, r2, p1_init, p2_init = midpoint_ellipse_q1(8, 6)
    expected_r1 = [(1, 6), (2, 6), (3, 6), (4, 5), (5, 5), (6, 4), (7, 3)]
    expected_r2 = [(8, 2), (8, 1), (8, 0)]

    print(f"rx = 8, ry = 6 -> p1_initial = {p1_init}, p2_initial = {p2_init}")
    print("Region 1 points:", r1)
    print("Region 2 points:", r2)
    assert p1_init == -332, f"Expected p1 = -332, got {p1_init}"
    assert r1 == expected_r1, f"Region 1 mismatch!\nGot: {r1}\nExp: {expected_r1}"
    assert r2 == expected_r2, f"Region 2 mismatch!\nGot: {r2}\nExp: {expected_r2}"
    print("[PASS] Midpoint ellipse (rx=8, ry=6) matches expected Region 1 & Region 2 points.")

    # 2. Circle special case when rx = ry
    circle_canvas = Canvas(300, 300, bg_colour=(255, 255, 255))
    radius = 90
    circle_pts = midpoint_ellipse(150, 150, radius, radius, canvas=circle_canvas, colour=(20, 90, 200))
    # Verify every plotted pixel lies within 1 pixel of radius
    for px, py in circle_pts:
        dist = ((px - 150) ** 2 + (py - 150) ** 2) ** 0.5
        assert abs(dist - radius) <= 1.0, f"Point {(px, py)} distance {dist} too far from {radius}"
    circle_path = os.path.join(output_dir, "task2_circle_special_case.png")
    circle_canvas.save(circle_path)
    print(f"[PASS] Circle special case (rx = ry = {radius}) verified and saved to {circle_path}")

    # 3. Atom picture (3 rotated ellipses + filled circle nucleus)
    atom_path = os.path.join(output_dir, "task2_atom.png")
    draw_atom_picture(atom_path)
    print(f"[PASS] Atom picture saved to {atom_path}\n")


if __name__ == "__main__":
    run_task2_tests(os.path.join(ROOT, "output"))
