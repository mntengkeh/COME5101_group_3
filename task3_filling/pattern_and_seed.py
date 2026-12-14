"""
Task 3 - Pattern Fills & Non-Recursive Span-Based Seed Fill
Author: Yosimbi Shalom Bonjeh (UBa23E0311)
"""


def solid_pattern(colour):
    """Return a pattern function that always gives a single solid colour."""
    def pattern(x, y):
        return colour
    return pattern


def checkerboard_pattern(colour1, colour2, cell_size=4):
    """
    Return a checkerboard pattern function based on pixel coordinates.
    Example from assignment: colour1 when (floor(x/4) + floor(y/4)) is even.
    """
    def pattern(x, y):
        if ((x // cell_size) + (y // cell_size)) % 2 == 0:
            return colour1
        return colour2
    return pattern


def diagonal_hatch_pattern(line_colour, bg_colour, spacing=6, thickness=1, direction=1):
    """
    Return a diagonal hatching pattern function based on pixel coordinates.
    direction = 1 gives '/' diagonals; direction = -1 gives '\\' diagonals.
    """
    def pattern(x, y):
        val = (x + y) if direction == 1 else (x - y)
        if (val % spacing) < thickness:
            return line_colour
        return bg_colour
    return pattern


def span_seed_fill(canvas, seed_x, seed_y, fill_colour):
    """
    Non-recursive span-based seed fill (flood fill).
    Fills an entire horizontal run of matching pixels at a time and
    pushes only ONE seed per contiguous run on the rows directly above and below.
    """
    sx = int(round(seed_x))
    sy = int(round(seed_y))

    target_colour = canvas.get_pixel(sx, sy)
    if target_colour is None or target_colour == fill_colour:
        return 0

    stack = [(sx, sy)]
    filled_pixels = 0

    while stack:
        x, y = stack.pop()

        # Skip if already filled or outside bounds
        if canvas.get_pixel(x, y) != target_colour:
            continue

        # 1. Expand left to find the start of this horizontal span
        x_left = x
        while x_left > 0 and canvas.get_pixel(x_left - 1, y) == target_colour:
            x_left -= 1

        # 2. Expand right to find the end of this horizontal span
        x_right = x
        while x_right < canvas.width - 1 and canvas.get_pixel(x_right + 1, y) == target_colour:
            x_right += 1

        # 3. Fill the entire horizontal span [x_left, x_right]
        for px in range(x_left, x_right + 1):
            canvas.set_pixel(px, y, fill_colour)
            filled_pixels += 1

        # 4. Scan the rows immediately above (y + 1) and below (y - 1)
        #    and push only the first pixel of each contiguous target run
        for next_y in (y + 1, y - 1):
            if not (0 <= next_y < canvas.height):
                continue

            in_run = False
            for px in range(x_left, x_right + 1):
                is_target = (canvas.get_pixel(px, next_y) == target_colour)
                if is_target and not in_run:
                    stack.append((px, next_y))
                    in_run = True
                elif not is_target:
                    in_run = False

    return filled_pixels
