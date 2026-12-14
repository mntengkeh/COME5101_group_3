"""
Task 5 - Sutherland-Hodgman Polygon Clipping & Window-to-Viewport Transformation
Author: Talla Jones Muchuo (UBa23E0295)
"""

from task4_transformations.matrices import (
    translation_matrix,
    scaling_matrix,
    compose_matrices,
    apply_matrix_to_point,
)


def _clip_against_edge(polygon, edge_name, bound):
    """Clip a polygon against a single axis-aligned boundary edge."""
    if not polygon:
        return []

    def is_inside(pt):
        x, y = pt
        if edge_name == "LEFT":
            return x >= bound
        if edge_name == "RIGHT":
            return x <= bound
        if edge_name == "BOTTOM":
            return y >= bound
        if edge_name == "TOP":
            return y <= bound
        raise ValueError(edge_name)

    def intersect(p1, p2):
        x1, y1 = p1
        x2, y2 = p2
        if edge_name in ("LEFT", "RIGHT"):
            # Vertical boundary x = bound
            if x2 == x1:
                return (float(bound), float(y1))
            t = (bound - x1) / (x2 - x1)
            return (float(bound), y1 + t * (y2 - y1))
        else:
            # Horizontal boundary y = bound
            if y2 == y1:
                return (float(x1), float(bound))
            t = (bound - y1) / (y2 - y1)
            return (x1 + t * (x2 - x1), float(bound))

    output = []
    prev_pt = polygon[-1]
    prev_in = is_inside(prev_pt)

    for curr_pt in polygon:
        curr_in = is_inside(curr_pt)
        if curr_in:
            if not prev_in:
                # Outside -> Inside: emit intersection then current vertex
                output.append(intersect(prev_pt, curr_pt))
            output.append((float(curr_pt[0]), float(curr_pt[1])))
        elif prev_in:
            # Inside -> Outside: emit intersection only
            output.append(intersect(prev_pt, curr_pt))

        prev_pt = curr_pt
        prev_in = curr_in

    return output


def sutherland_hodgman_clip(polygon, xmin, ymin, xmax, ymax, verbose=False):
    """
    Clip a polygon sequentially against Left, Right, Bottom, and Top boundaries.
    When verbose=True, prints each intermediate polygon so steps can be checked.
    """
    clipped = [(float(x), float(y)) for (x, y) in polygon]
    edges = [
        ("LEFT", xmin),
        ("RIGHT", xmax),
        ("BOTTOM", ymin),
        ("TOP", ymax),
    ]

    if verbose:
        print("  Input polygon:", [(round(x, 2), round(y, 2)) for x, y in clipped])

    for edge_name, bound in edges:
        clipped = _clip_against_edge(clipped, edge_name, bound)
        if verbose:
            formatted = [(round(x, 2), round(y, 2)) for x, y in clipped]
            print(f"  After {edge_name:6s} clip ({bound}): {formatted}")

    return clipped


def window_to_viewport_matrix(window, viewport):
    """
    Build the 3x3 window-to-viewport transformation matrix:
        M = T(xv_min, yv_min) * S(sx, sy) * T(-xw_min, -yw_min)
    where window = (xw_min, yw_min, xw_max, yw_max)
    and viewport = (xv_min, yv_min, xv_max, yv_max).
    """
    xw_min, yw_min, xw_max, yw_max = window
    xv_min, yv_min, xv_max, yv_max = viewport

    sx = (xv_max - xv_min) / (xw_max - xw_min)
    sy = (yv_max - yv_min) / (yw_max - yw_min)

    return compose_matrices([
        translation_matrix(xv_min, yv_min),
        scaling_matrix(sx, sy),
        translation_matrix(-xw_min, -yw_min),
    ])


def map_point_to_viewport(point, window, viewport):
    """Map a single world point (x, y) from window coordinates to viewport coordinates."""
    M = window_to_viewport_matrix(window, viewport)
    return apply_matrix_to_point(M, point)
