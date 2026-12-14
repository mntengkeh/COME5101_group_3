"""
Task 3 - Scan-Line Polygon Fill (Edge Table + Active Edge Table)
Author: Ngwomeh Praise Forhnui (UBa23E0282)

Supports both the even-odd rule and the non-zero winding rule,
plus optional pattern functions pattern_fn(x, y) -> (R, G, B).
"""

import math


def scanline_fill(canvas, vertices, colour=(0, 120, 220), rule="even_odd", pattern_fn=None):
    """
    Fill a polygon defined by a list of (x, y) vertices using an Edge Table (ET)
    and Active Edge Table (AET).

    Parameters:
      - canvas: Canvas instance
      - vertices: list of (x, y) tuples in polygon order
      - colour: RGB tuple (used when pattern_fn is None)
      - rule: "even_odd" or "non_zero"
      - pattern_fn: optional callable pattern_fn(x, y) -> (r, g, b)
    """
    n = len(vertices)
    if n < 3:
        return

    # 1. Build the Edge Table (ET), indexed by starting integer scanline y
    edge_table = {}
    y_min_global = None
    y_max_global = None

    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]

        # Ignore horizontal edges
        if y1 == y2:
            continue

        # Record vertical direction for the non-zero winding rule
        if y2 > y1:
            direction = 1   # Edge goes upward
            y_low, y_high = y1, y2
            x_low = float(x1)
        else:
            direction = -1  # Edge goes downward
            y_low, y_high = y2, y1
            x_low = float(x2)

        inv_slope = (x2 - x1) / (y2 - y1)

        # First integer scanline at or above y_low
        start_y = math.ceil(y_low)
        if start_y >= y_high:
            continue

        # Advance x to exact intersection with scanline start_y
        x_start = x_low + inv_slope * (start_y - y_low)

        edge = {
            "y_max": y_high,
            "x": x_start,
            "inv_slope": inv_slope,
            "direction": direction,
        }
        edge_table.setdefault(start_y, []).append(edge)

        if y_min_global is None or start_y < y_min_global:
            y_min_global = start_y
        end_y = math.ceil(y_high)
        if y_max_global is None or end_y > y_max_global:
            y_max_global = end_y

    if y_min_global is None:
        return

    # 2. Sweep scanline y from y_min_global to y_max_global
    active_edges = []

    for y in range(y_min_global, y_max_global + 1):
        # Add newly starting edges from ET into AET
        if y in edge_table:
            active_edges.extend(edge_table[y])

        # Remove edges whose top endpoint has been reached (y >= y_max)
        active_edges = [e for e in active_edges if y < e["y_max"]]

        if not active_edges:
            continue

        # Sort AET by current x-intersection
        active_edges.sort(key=lambda e: e["x"])

        # Fill spans between consecutive active edges according to the fill rule
        if rule == "even_odd":
            for i in range(0, len(active_edges) - 1, 2):
                x_start = math.ceil(active_edges[i]["x"])
                x_end = math.floor(active_edges[i + 1]["x"])
                for x in range(x_start, x_end + 1):
                    pixel_colour = pattern_fn(x, y) if pattern_fn else colour
                    canvas.set_pixel(x, y, pixel_colour)

        elif rule == "non_zero":
            winding = 0
            for i in range(len(active_edges) - 1):
                winding += active_edges[i]["direction"]
                if winding != 0:
                    x_start = math.ceil(active_edges[i]["x"])
                    x_end = math.floor(active_edges[i + 1]["x"])
                    for x in range(x_start, x_end + 1):
                        pixel_colour = pattern_fn(x, y) if pattern_fn else colour
                        canvas.set_pixel(x, y, pixel_colour)
        else:
            raise ValueError(f"Unknown fill rule: {rule}")

        # Update x-intersections for the next scanline
        for e in active_edges:
            e["x"] += e["inv_slope"]


def ray_crossings_to_right(vertices, px, py):
    """
    Count edges crossed by a horizontal ray to the right from (px, py).
    Returns (crossing_count, winding_number) for verification and testing.
    """
    crossings = 0
    winding = 0
    n = len(vertices)

    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]
        if y1 == y2:
            continue

        y_low, y_high = min(y1, y2), max(y1, y2)
        if y_low <= py < y_high:
            x_intersect = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if x_intersect > px:
                crossings += 1
                winding += 1 if y2 > y1 else -1

    return crossings, winding
