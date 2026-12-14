"""
Task 1 - Tests and Output Generation
Tests Bresenham's algorithm (exact test case + all 8 octants), styled lines, and graph paper.
"""

import os
import sys

# Allow running directly from inside task1_lines/ or from project root
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from common.canvas import Canvas
from task1_lines.bresenham import bresenham_line
from task1_lines.styled_lines import draw_styled_line, draw_graph_paper


def run_task1_tests(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    print("=== TASK 1: STYLED LINES ===")

    # 1. Exact required Bresenham test case: (5, 5) to (17, 12)
    points, params = bresenham_line(5, 5, 17, 12, record_p=True)
    expected = [
        (5, 5), (6, 6), (7, 6), (8, 7), (9, 7), (10, 8), (11, 9),
        (12, 9), (13, 10), (14, 10), (15, 11), (16, 11), (17, 12),
    ]
    print(f"dx = {17 - 5}, dy = {12 - 5}, p0 = {params[0]}")
    print("Decision parameters:", params)
    print("Plotted pixels:     ", points)
    assert params[0] == 2, f"Expected p0=2, got {params[0]}"
    assert points == expected, f"Mismatch!\nGot:      {points}\nExpected: {expected}"
    print("[PASS] Bresenham (5, 5) -> (17, 12) matches expected pixels exactly.")

    # 2. Verify all 8 octants (start and end points + continuity)
    octant_canvas = Canvas(400, 400, bg_colour=(255, 255, 255))
    cx, cy = 200, 200
    octant_ends = [
        (340, 260), (260, 340), (140, 340), (60, 260),
        (60, 140),  (140, 60),  (260, 60),  (340, 140),
    ]
    colours = [
        (220, 40, 40), (230, 130, 20), (40, 160, 60), (20, 160, 170),
        (40, 80, 210), (130, 50, 200), (200, 50, 140), (60, 60, 60),
    ]
    styles = [
        ("1", 1), ("11110000", 2), ("1010", 2), ("1111110000", 3),
        ("1", 3), ("11110000", 1), ("1000", 2), ("1110001000", 3),
    ]
    for (ex, ey), col, (pat, w) in zip(octant_ends, colours, styles):
        pts = bresenham_line(cx, cy, ex, ey)
        assert pts[0] == (cx, cy) and pts[-1] == (ex, ey)
        # Every consecutive pixel must be at most 1 step apart in x and y
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            assert abs(bx - ax) <= 1 and abs(by - ay) <= 1
        draw_styled_line(octant_canvas, cx, cy, ex, ey, colour=col, pattern=pat, width=w)

    octant_path = os.path.join(output_dir, "task1_octants_and_styles.png")
    octant_canvas.save(octant_path)
    print(f"[PASS] All 8 octants + line styles verified and saved to {octant_path}")

    # 3. Graph paper: 20 x 20 dotted grid + solid 3px axes
    graph_path = os.path.join(output_dir, "task1_graph_paper.png")
    draw_graph_paper(graph_path)
    print(f"[PASS] 20x20 graph paper saved to {graph_path}\n")


if __name__ == "__main__":
    run_task1_tests(os.path.join(ROOT, "output"))
