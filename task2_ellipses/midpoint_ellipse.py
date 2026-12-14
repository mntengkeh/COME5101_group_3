"""
Task 2 - Midpoint Ellipse Algorithm, Circle Special Case, and Atom Picture
Author: Kfuh Briyan Yow (UBa23E0245)
"""

from common.canvas import Canvas
from task4_transformations.matrices import (
    translation_matrix,
    rotation_matrix,
    compose_matrices,
    apply_matrix_to_point,
)


def midpoint_ellipse_q1(rx, ry):
    """
    Compute first-quadrant points for an ellipse centred at (0, 0)
    with radii rx and ry using the midpoint ellipse algorithm.

    Returns (region1_points, region2_points, p1_initial, p2_initial).
    Note: The starting point (0, ry) is plotted separately on the canvas,
    while region1_points records the Region 1 loop points starting at x = 1.
    """
    rx2 = rx * rx
    ry2 = ry * ry
    two_rx2 = 2 * rx2
    two_ry2 = 2 * ry2

    x = 0
    y = ry
    px = 0
    py = two_rx2 * y

    # Region 1: slope magnitude < 1 (2*ry^2*x < 2*rx^2*y)
    p1 = ry2 - (rx2 * ry) + (0.25 * rx2)
    p1_initial = p1
    region1 = []

    while px < py:
        x += 1
        px += two_ry2
        if p1 < 0:
            p1 += ry2 + px
        else:
            y -= 1
            py -= two_rx2
            p1 += ry2 + px - py
        region1.append((x, y))

    # Region 2: slope magnitude >= 1 (y goes down to 0)
    p2 = (ry2 * (x + 0.5) * (x + 0.5)) + (rx2 * (y - 1) * (y - 1)) - (rx2 * ry2)
    p2_initial = p2
    region2 = []

    while y > 0:
        y -= 1
        py -= two_rx2
        if p2 > 0:
            p2 += rx2 - py
        else:
            x += 1
            px += two_ry2
            p2 += rx2 - py + px
        region2.append((x, y))

    return region1, region2, p1_initial, p2_initial


def midpoint_ellipse(xc, yc, rx, ry, canvas=None, colour=(0, 0, 0)):
    """
    Generate (and optionally draw) all integer points of an ellipse centred at (xc, yc)
    using the midpoint algorithm and 4-way symmetry.
    """
    region1, region2, _, _ = midpoint_ellipse_q1(rx, ry)
    q1_all = [(0, ry)] + region1 + region2

    all_points = []
    for x, y in q1_all:
        sym_points = [
            (xc + x, yc + y),
            (xc - x, yc + y),
            (xc + x, yc - y),
            (xc - x, yc - y),
        ]
        for pt in sym_points:
            all_points.append(pt)
            if canvas is not None:
                canvas.set_pixel(pt[0], pt[1], colour)

    return all_points


def fill_circle(canvas, xc, yc, radius, colour=(0, 0, 0)):
    """
    Fill a circle centred at (xc, yc) using midpoint_ellipse(rx=r, ry=r)
    and horizontal spans between the symmetric boundary points.
    """
    region1, region2, _, _ = midpoint_ellipse_q1(radius, radius)
    q1_all = [(0, radius)] + region1 + region2

    # For each y in [0, radius], keep the largest x on the boundary
    max_x_for_y = {}
    for x, y in q1_all:
        if y not in max_x_for_y or x > max_x_for_y[y]:
            max_x_for_y[y] = x

    for y, max_x in max_x_for_y.items():
        for x in range(-max_x, max_x + 1):
            canvas.set_pixel(xc + x, yc + y, colour)
            canvas.set_pixel(xc + x, yc - y, colour)


def draw_atom_picture(output_path):
    """
    Draw the "atom" picture:
      - Three ellipses rotated by 0, 60, and 120 degrees about the same centre
        (points rotated using Task 4's 3x3 homogeneous transformation matrices).
      - A filled circle as the nucleus at the centre.
    """
    canvas = Canvas(420, 420, bg_colour=(250, 250, 255))
    cx, cy = 210, 210
    rx, ry = 150, 52

    # Generate ellipse points around the origin (0, 0)
    base_points = midpoint_ellipse(0, 0, rx, ry)

    angles_and_colours = [
        (0, (30, 100, 210)),
        (60, (20, 160, 110)),
        (120, (180, 50, 170)),
    ]

    for angle, colour in angles_and_colours:
        # Rotate around origin, then translate to canvas centre (cx, cy)
        M = compose_matrices([
            translation_matrix(cx, cy),
            rotation_matrix(angle),
        ])
        for pt in base_points:
            rx_pt, ry_pt = apply_matrix_to_point(M, pt)
            # Draw a 2x2 pixel stamp so rotated discrete pixels have no tiny pinholes
            ix, iy = int(round(rx_pt)), int(round(ry_pt))
            canvas.set_pixel(ix, iy, colour)
            canvas.set_pixel(ix + 1, iy, colour)
            canvas.set_pixel(ix, iy + 1, colour)

    # Draw filled circle nucleus using midpoint ellipse with rx == ry
    fill_circle(canvas, cx, cy, 22, colour=(220, 50, 40))
    midpoint_ellipse(cx, cy, 22, 22, canvas=canvas, colour=(120, 20, 15))

    canvas.save(output_path)
    return canvas
