"""
Task 4 - Tests and Output Generation
Tests matrix module, composite inverse (by reversing order of inverses),
reflection about y = x + 1, and 36-frame solar system animation.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from common.canvas import Canvas
from task1_lines.styled_lines import draw_styled_line
from task3_filling.scanline_fill import scanline_fill
from task4_transformations.matrices import (
    identity_matrix,
    multiply_matrices,
    build_composite_and_inverse,
    apply_matrix_to_point,
    apply_matrix_to_points,
    round_matrix,
)
from task4_transformations.reflection_and_solar import (
    reflect_about_line,
    generate_solar_system_animation,
)


def matrices_close(A, B, tol=1e-9):
    for i in range(3):
        for j in range(3):
            if abs(A[i][j] - B[i][j]) > tol:
                return False
    return True


def points_close(p1, p2, tol=1e-9):
    return abs(p1[0] - p2[0]) <= tol and abs(p1[1] - p2[1]) <= tol


def run_task4_tests(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    print("=== TASK 4: TRANSFORMATIONS & HIERARCHY ===")

    # 1. Test composite transformation & inverse by reversing order of inverses
    steps = [
        ("translate", 10, -5),
        ("rotate", 45),
        ("scale", 2, 3),
        ("shear", 0.5, 0.0),
    ]
    M, M_inv = build_composite_and_inverse(steps)
    product = multiply_matrices(M, M_inv)
    assert matrices_close(product, identity_matrix()), f"M * M_inv != I: {product}"

    test_pt = (3.0, 7.0)
    transformed = apply_matrix_to_point(M, test_pt)
    recovered = apply_matrix_to_point(M_inv, transformed)
    assert points_close(test_pt, recovered), f"Inverse failed: {test_pt} -> {transformed} -> {recovered}"
    print(f"[PASS] Composite inverse verified: {test_pt} -> ({transformed[0]:.2f}, {transformed[1]:.2f}) -> ({recovered[0]:.2f}, {recovered[1]:.2f})")

    # 2. Exact required reflection test case: line y = x + 1 (m=1, c=1), point (4, 1)
    R_line = reflect_about_line(1, 1)
    R_clean = round_matrix(R_line, digits=6)
    expected_matrix = [
        [0.0, 1.0, -1.0],
        [1.0, 0.0,  1.0],
        [0.0, 0.0,  1.0],
    ]
    print("Reflection matrix for y = x + 1:")
    for row in R_clean:
        print(" ", row)
    assert matrices_close(R_line, expected_matrix), f"Matrix mismatch!\nGot: {R_clean}\nExp: {expected_matrix}"

    p0 = (4, 1)
    p1 = apply_matrix_to_point(R_line, p0)
    p2 = apply_matrix_to_point(R_line, p1)
    print(f"Reflect {p0} about y = x + 1 -> ({p1[0]:.1f}, {p1[1]:.1f})")
    print(f"Reflect back                   -> ({p2[0]:.1f}, {p2[1]:.1f})")
    assert points_close(p1, (0, 5)), f"Expected (0, 5), got {p1}"
    assert points_close(p2, (4, 1)), f"Expected (4, 1), got {p2}"
    print("[PASS] Reflection about y = x + 1 matches exact matrix and point results.")

    # Save a visual diagram of reflection about y = x + 1 (scaled for display)
    c_ref = Canvas(320, 320, bg_colour=(255, 255, 255))
    # Map logical [-2, 8] -> canvas [20, 300] (scale 28, origin at (76, 76))
    def to_px(pt):
        return (int(round(76 + pt[0] * 28)), int(round(76 + pt[1] * 28)))

    # Axes
    draw_styled_line(c_ref, 20, 76, 300, 76, colour=(160, 160, 160), width=1)
    draw_styled_line(c_ref, 76, 20, 76, 300, colour=(160, 160, 160), width=1)
    # Mirror line y = x + 1 from x=-2 to x=7
    lx0, ly0 = to_px((-2, -1))
    lx1, ly1 = to_px((7, 8))
    draw_styled_line(c_ref, lx0, ly0, lx1, ly1, colour=(200, 40, 40), pattern="11110000", width=2)

    # Original triangle including (4, 1) and its reflection
    tri = [(4, 1), (6, 2), (5, 4)]
    tri_ref = apply_matrix_to_points(R_line, tri)
    scanline_fill(c_ref, [to_px(p) for p in tri], colour=(80, 150, 230))
    scanline_fill(c_ref, [to_px(p) for p in tri_ref], colour=(70, 185, 120))
    # Dashed line connecting (4, 1) and (0, 5)
    a0, a1 = to_px(p0), to_px(p1)
    draw_styled_line(c_ref, a0[0], a0[1], a1[0], a1[1], colour=(60, 60, 60), pattern="1010", width=1)
    ref_img = os.path.join(output_dir, "task4_reflection_demo.png")
    c_ref.save(ref_img)
    print(f"[PASS] Reflection visual diagram saved to {ref_img}")

    # 3. Solar system animation (36 frames)
    frames_dir, gif_path, strip_path = generate_solar_system_animation(output_dir, num_frames=36)
    frame_files = [f for f in os.listdir(frames_dir) if f.endswith(".png")]
    assert len(frame_files) == 36, f"Expected 36 frames, got {len(frame_files)}"
    print(f"[PASS] Solar system animation: 36 frames in {frames_dir}, GIF at {gif_path}\n")


if __name__ == "__main__":
    run_task4_tests(os.path.join(ROOT, "output"))
