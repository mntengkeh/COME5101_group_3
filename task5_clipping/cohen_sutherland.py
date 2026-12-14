"""
Task 5 - Cohen-Sutherland Line Clipping & Point Clipping
Author: Awambeng Carlson Tanwieh (UBa23E0216)

Region code bit layout (TBRL):
  TOP    = 8 (1000) : y > ymax
  BOTTOM = 4 (0100) : y < ymin
  RIGHT  = 2 (0010) : x > xmax
  LEFT   = 1 (0001) : x < xmin
"""

INSIDE = 0  # 0000
LEFT   = 1  # 0001
RIGHT  = 2  # 0010
BOTTOM = 4  # 0100
TOP    = 8  # 1000


def compute_outcode(x, y, xmin, ymin, xmax, ymax):
    """Compute the 4-bit Cohen-Sutherland region code for point (x, y)."""
    code = INSIDE
    if x < xmin:
        code |= LEFT
    elif x > xmax:
        code |= RIGHT

    if y < ymin:
        code |= BOTTOM
    elif y > ymax:
        code |= TOP
    return code


def clip_point(x, y, xmin, ymin, xmax, ymax):
    """Point clipping: return True if (x, y) is inside or on the clipping window."""
    return (xmin <= x <= xmax) and (ymin <= y <= ymax)


def cohen_sutherland_clip(x1, y1, x2, y2, xmin, ymin, xmax, ymax, verbose=False):
    """
    Clip line segment (x1, y1)-(x2, y2) against window [xmin, xmax] x [ymin, ymax].
    Returns ((cx1, cy1), (cx2, cy2)) if visible, or None if rejected.
    When verbose=True, prints region codes at each step.
    """
    x1, y1, x2, y2 = float(x1), float(y1), float(x2), float(y2)
    code1 = compute_outcode(x1, y1, xmin, ymin, xmax, ymax)
    code2 = compute_outcode(x2, y2, xmin, ymin, xmax, ymax)

    if verbose:
        print(
            f"  Initial endpoints ({x1:.2f}, {y1:.2f})-({x2:.2f}, {y2:.2f}) | "
            f"codes: {code1:04b} and {code2:04b}"
        )

    while True:
        if (code1 | code2) == 0:
            # Both endpoints are inside -> trivially accept
            if verbose:
                print(f"  -> ACCEPTED: ({x1:.2f}, {y1:.2f}) to ({x2:.2f}, {y2:.2f})")
            return ((x1, y1), (x2, y2))

        if (code1 & code2) != 0:
            # Both endpoints share an outside region -> trivially reject
            if verbose:
                print(
                    f"  -> TRIVIALLY REJECTED (codes {code1:04b} & {code2:04b} = {code1 & code2:04b})"
                )
            return None

        # At least one endpoint is outside -> pick an outside endpoint
        out_code = code1 if code1 != 0 else code2

        if out_code & TOP:
            x = x1 + (x2 - x1) * (ymax - y1) / (y2 - y1)
            y = float(ymax)
        elif out_code & BOTTOM:
            x = x1 + (x2 - x1) * (ymin - y1) / (y2 - y1)
            y = float(ymin)
        elif out_code & RIGHT:
            y = y1 + (y2 - y1) * (xmax - x1) / (x2 - x1)
            x = float(xmax)
        else:  # LEFT
            y = y1 + (y2 - y1) * (xmin - x1) / (x2 - x1)
            x = float(xmin)

        # Replace the outside endpoint with the intersection point and recompute code
        if out_code == code1:
            x1, y1 = x, y
            code1 = compute_outcode(x1, y1, xmin, ymin, xmax, ymax)
        else:
            x2, y2 = x, y
            code2 = compute_outcode(x2, y2, xmin, ymin, xmax, ymax)

        if verbose:
            print(
                f"  After clip: ({x1:.2f}, {y1:.2f})-({x2:.2f}, {y2:.2f}) | "
                f"codes: {code1:04b} and {code2:04b}"
            )
