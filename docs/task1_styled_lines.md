# Task 1 — Shared Canvas & Styled Lines

**Assigned Members:**
- **Feteh Mireille Lareine (`UBa23E0235`):** Shared `y`-up Canvas module + 8-octant integer-only Bresenham line algorithm
- **Ndong Joseph Scripture Fang (`UBa23E0275`):** Dashed/dotted bit-pattern lines, thick lines (width `w`), and 20×20 graph paper

**Files:**
- `common/canvas.py`
- `task1_lines/bresenham.py`
- `task1_lines/styled_lines.py`
- `task1_lines/test_task1.py`

---

## 1. How the Shared Canvas Works (`common/canvas.py`)

In mathematics and in our COME5101 course notes, the origin `(0, 0)` is at the **bottom-left** and **`y` increases upwards**. However, image files in memory (like Pillow RGB images) store row `0` at the **top** and increase downwards.

To bridge this cleanly across the whole group toolkit, every drawing function calls `canvas.set_pixel(x, y, colour)`:

1. Coordinates are rounded to integers: `ix = int(round(x))`, `iy = int(round(y))`.
2. Bounds check ensures `0 <= ix < width` and `0 <= iy < height` so out-of-bounds pixels never crash the program.
3. The `y`-coordinate is flipped into image memory coordinates:
   ```text
   image_row = height - 1 - iy
   ```
   - `iy = 0` maps to `height - 1` (the bottom row of the image).
   - `iy = height - 1` maps to `0` (the top row of the image).

Pillow (`PIL.Image`) is used **only** to allocate a blank RGB image (`Image.new`), access single pixels (`image.load()`), and save the final file (`image.save`). No built-in drawing functions (`ImageDraw`) are used anywhere.

---

## 2. Bresenham's Line Algorithm (All 8 Octants, Integer-Only)

### 2.1 Idea Behind the Algorithm
Drawing a line from `(x0, y0)` to `(x1, y1)` using floats (`y = mx + c`) requires floating-point multiplications and rounding at every pixel. Bresenham's algorithm replaces all floating-point operations with **integer addition and subtraction** using an integer **decision parameter `p`**.

Consider first a line in **Octant 1** (`dx >= dy >= 0`, moving right and up):
- At each step we always move `x` by `+1` (so `x` is the **major axis**).
- For `y`, we choose between staying at `y` (East pixel `E`) or stepping up to `y + 1` (North-East pixel `NE`).
- The midpoint between `E` and `NE` lies at `(x + 1, y + 0.5)`.
- Evaluating the implicit line equation $F(x, y) = \Delta y \cdot x - \Delta x \cdot y + C$ at this midpoint and multiplying by `2` to eliminate the `0.5` gives the integer decision parameter:
  - **Initial value:** $p_0 = 2\Delta y - \Delta x$
  - **If $p < 0$:** The true line passes *below* the midpoint, so keep `y` unchanged and update:
    $$p_{\text{next}} = p + 2\Delta y$$
  - **If $p \ge 0$:** The true line passes *on or above* the midpoint, so step `y` by `+1` and update:
    $$p_{\text{next}} = p + 2(\Delta y - \Delta x)$$

### 2.2 Extending to All 8 Octants
Instead of writing 8 separate functions, we use two simple observations:
1. **Direction signs:** Let `dx = abs(x1 - x0)` and `dy = abs(y1 - y0)`. Record the step directions:
   - `sx = +1` if `x1 >= x0` else `-1`
   - `sy = +1` if `y1 >= y0` else `-1`
2. **Major axis selection:**
   - **Gentle slope (`dx >= dy`, octants 1, 4, 5, 8):** Step `x` by `sx` every iteration; conditionally step `y` by `sy` using `p = 2*dy - dx`.
   - **Steep slope (`dy > dx`, octants 2, 3, 6, 7):** Swap the roles of `x` and `y` — step `y` by `sy` every iteration; conditionally step `x` by `sx` using `p = 2*dx - dy`.

This handles all 8 octants plus horizontal (`dy = 0`), vertical (`dx = 0`), and single-pixel (`dx = dy = 0`) cases with integer arithmetic only.

### 2.3 Pseudocode
```text
ALGORITHM BresenhamLine(x0, y0, x1, y1):
    dx <- abs(x1 - x0)
    dy <- abs(y1 - y0)
    sx <- +1 if x1 >= x0 else -1
    sy <- +1 if y1 >= y0 else -1
    x <- x0;  y <- y0
    plot(x, y)

    if dx >= dy:                          // x is major axis
        p <- 2 * dy - dx
        for step = 1 to dx:
            x <- x + sx
            if p >= 0:
                y <- y + sy
                p <- p + 2 * (dy - dx)
            else:
                p <- p + 2 * dy
            plot(x, y)
    else:                                 // y is major axis
        p <- 2 * dx - dy
        for step = 1 to dy:
            y <- y + sy
            if p >= 0:
                x <- x + sx
                p <- p + 2 * (dx - dy)
            else:
                p <- p + 2 * dx
            plot(x, y)
```

### 2.4 Step-by-Step Trace of Required Test Case: `(5, 5)` to `(17, 12)`
- $\Delta x = 17 - 5 = 12$, $\Delta y = 12 - 5 = 7$
- $2\Delta y = 14$, $2(\Delta y - \Delta x) = 2(7 - 12) = -10$
- Initial decision parameter: $p_0 = 2(7) - 12 = 2$

| Step | Decision $p_k$ | Condition | Next Pixel $(x, y)$ | Next $p_{k+1}$ |
| :---: | :---: | :---: | :---: | :---: |
| Start | — | — | `(5, 5)` | $p_0 = 2$ |
| 1 | `2` | $p \ge 0$ (`y++`) | `(6, 6)` | $2 + (-10) = -8$ |
| 2 | `-8` | $p < 0$ (keep `y`) | `(7, 6)` | $-8 + 14 = 6$ |
| 3 | `6` | $p \ge 0$ (`y++`) | `(8, 7)` | $6 - 10 = -4$ |
| 4 | `-4` | $p < 0$ (keep `y`) | `(9, 7)` | $-4 + 14 = 10$ |
| 5 | `10` | $p \ge 0$ (`y++`) | `(10, 8)` | $10 - 10 = 0$ |
| 6 | `0` | $p \ge 0$ (`y++`) | `(11, 9)` | $0 - 10 = -10$ |
| 7 | `-10` | $p < 0$ (keep `y`) | `(12, 9)` | $-10 + 14 = 4$ |
| 8 | `4` | $p \ge 0$ (`y++`) | `(13, 10)` | $4 - 10 = -6$ |
| 9 | `-6` | $p < 0$ (keep `y`) | `(14, 10)` | $-6 + 14 = 8$ |
| 10 | `8` | $p \ge 0$ (`y++`) | `(15, 11)` | $8 - 10 = -2$ |
| 11 | `-2` | $p < 0$ (keep `y`) | `(16, 11)` | $-2 + 14 = 12$ |
| 12 | `12` | $p \ge 0$ (`y++`) | `(17, 12)` | $12 - 10 = 2$ |

Every plotted pixel matches the assignment specification exactly.

---

## 3. Styled Lines & Graph Paper (`task1_lines/styled_lines.py`)

### 3.1 Dashed and Dotted Lines (Bit Pattern Masking)
`draw_styled_line` first generates the ordered list of centreline pixels `points` using `bresenham_line`. It then loops over each pixel with index `i`:
```python
if pattern[i % len(pattern)] != "1":
    continue
```
- `"1"` → solid line (every pixel drawn)
- `"11110000"` → dashed line (4 pixels on, 4 pixels off, repeated)
- `"1000"` → dotted line (1 pixel on, 3 pixels off, repeated)

### 3.2 Thick Lines (Width `w` Pixels)
For each active pixel `(px, py)`, we draw `w` parallel pixels **perpendicular to the major axis**:
- Compute centered offsets: `half_low = -(w // 2)` up to `half_low + w - 1` (for `w = 3`, offsets are `-1, 0, +1`).
- If `dx >= dy` (mostly horizontal), spread vertically: `(px, py + offset)`.
- If `dy > dx` (mostly vertical), spread horizontally: `(px + offset, py)`.

### 3.3 20×20 Graph Paper (`draw_graph_paper`)
1. Creates a `460 × 460` white canvas (`20` cells × `20 px/cell` + `30 px` margin on each side).
2. Draws `21` vertical and `21` horizontal dotted lines (`pattern="1000"`, `width=1`) to form the 20×20 grid.
3. Draws a solid 1px outer frame.
4. Draws solid 3-pixel-thick `x` and `y` axes (`pattern="1"`, `width=3`) through the centre of the grid.

---

## 4. Code Structure & How to Run

| File | Key Functions |
| :--- | :--- |
| `common/canvas.py` | `Canvas.set_pixel(x, y, colour)`, `Canvas.get_pixel(x, y)`, `Canvas.clear()`, `Canvas.save(filename)` |
| `task1_lines/bresenham.py` | `bresenham_line(x0, y0, x1, y1, canvas=None, colour=..., record_p=False)` |
| `task1_lines/styled_lines.py` | `draw_styled_line(canvas, x0, y0, x1, y1, colour, pattern, width)`, `draw_graph_paper(output_path)` |
| `task1_lines/test_task1.py` | `run_task1_tests(output_dir)` — verifies `(5,5)→(17,12)` + all 8 octants + saves `task1_octants_and_styles.png` and `task1_graph_paper.png` |

**Run Task 1 tests:**
```bash
python3 task1_lines/test_task1.py
```
