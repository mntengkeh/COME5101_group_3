"""
Task 1 - Styled Lines (Dashed/Dotted, Thick Lines) & Graph Paper
Author: Ndong Joseph Scripture Fang (UBa23E0275)
"""

from common.canvas import Canvas
from task1_lines.bresenham import bresenham_line


def draw_styled_line(canvas, x0, y0, x1, y1, colour=(0, 0, 0), pattern="1", width=1):
    """
    Draw a line from (x0, y0) to (x1, y1) with:
      - pattern: bit string such as "1" (solid), "11110000" (dashed), "1000" (dotted)
      - width: thickness in pixels (draws 'width' parallel spans perpendicular to major axis)
    """
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    points = bresenham_line(x0, y0, x1, y1)

    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    half_low = -(width // 2)
    half_high = half_low + width  # Total of 'width' parallel offsets

    pattern_len = len(pattern)
    for i, (px, py) in enumerate(points):
        if pattern[i % pattern_len] != "1":
            continue

        if width <= 1:
            canvas.set_pixel(px, py, colour)
        elif dx >= dy:
            # Major axis is x -> draw parallel spans vertically (perpendicular to x)
            for offset in range(half_low, half_high):
                canvas.set_pixel(px, py + offset, colour)
        else:
            # Major axis is y -> draw parallel spans horizontally (perpendicular to y)
            for offset in range(half_low, half_high):
                canvas.set_pixel(px + offset, py, colour)


def draw_graph_paper(output_path, cell_size=20, grid_cells=20, margin=30):
    """
    Draw a 20 x 20 grid of dotted lines with solid, 3-pixel-thick x and y axes.
    """
    grid_span = cell_size * grid_cells
    size = grid_span + 2 * margin
    canvas = Canvas(size, size, bg_colour=(255, 255, 255))

    grid_colour = (150, 175, 210)
    axis_colour = (20, 20, 20)
    border_colour = (100, 120, 150)

    # 1. Draw the 20 x 20 dotted grid (21 vertical and 21 horizontal lines)
    for i in range(grid_cells + 1):
        pos = margin + i * cell_size
        # Vertical dotted line
        draw_styled_line(canvas, pos, margin, pos, margin + grid_span,
                         colour=grid_colour, pattern="1000", width=1)
        # Horizontal dotted line
        draw_styled_line(canvas, margin, pos, margin + grid_span, pos,
                         colour=grid_colour, pattern="1000", width=1)

    # Subtle outer frame
    draw_styled_line(canvas, margin, margin, margin + grid_span, margin, colour=border_colour)
    draw_styled_line(canvas, margin + grid_span, margin, margin + grid_span, margin + grid_span, colour=border_colour)
    draw_styled_line(canvas, margin + grid_span, margin + grid_span, margin, margin + grid_span, colour=border_colour)
    draw_styled_line(canvas, margin, margin + grid_span, margin, margin, colour=border_colour)

    # 2. Draw solid, 3-pixel-thick x and y axes through the centre of the grid
    mid = margin + (grid_cells // 2) * cell_size
    draw_styled_line(canvas, margin, mid, margin + grid_span, mid,
                     colour=axis_colour, pattern="1", width=3)
    draw_styled_line(canvas, mid, margin, mid, margin + grid_span,
                     colour=axis_colour, pattern="1", width=3)

    canvas.save(output_path)
    return canvas
