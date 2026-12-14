"""
Task 1 - Bresenham's Line Algorithm (All 8 Octants, Integer Arithmetic Only)
Author: Feteh Mireille Lareine (UBa23E0235)
"""


def bresenham_line(x0, y0, x1, y1, canvas=None, colour=(0, 0, 0), record_p=False):
    """
    Compute all integer pixels on the line from (x0, y0) to (x1, y1)
    using Bresenham's algorithm with integer arithmetic only.

    Works for all 8 octants (including horizontal and vertical lines).
    If canvas is provided, each pixel is drawn with canvas.set_pixel().
    If record_p is True, returns (points, decision_params).
    Otherwise returns points.
    """
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)

    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x1 >= x0 else -1
    sy = 1 if y1 >= y0 else -1

    x, y = x0, y0
    points = [(x, y)]
    decision_params = []

    if canvas is not None:
        canvas.set_pixel(x, y, colour)

    if dx >= dy:
        # Gentle slope (|m| <= 1): x is the major axis
        p = 2 * dy - dx
        two_dy = 2 * dy
        two_dy_minus_dx = 2 * (dy - dx)

        for _ in range(dx):
            decision_params.append(p)
            x += sx
            if p >= 0:
                y += sy
                p += two_dy_minus_dx
            else:
                p += two_dy
            points.append((x, y))
            if canvas is not None:
                canvas.set_pixel(x, y, colour)
    else:
        # Steep slope (|m| > 1): y is the major axis
        p = 2 * dx - dy
        two_dx = 2 * dx
        two_dx_minus_dy = 2 * (dx - dy)

        for _ in range(dy):
            decision_params.append(p)
            y += sy
            if p >= 0:
                x += sx
                p += two_dx_minus_dy
            else:
                p += two_dx
            points.append((x, y))
            if canvas is not None:
                canvas.set_pixel(x, y, colour)

    if record_p:
        return points, decision_params
    return points
