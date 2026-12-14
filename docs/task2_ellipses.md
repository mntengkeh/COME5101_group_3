# Task 2 — Midpoint Ellipse Algorithm, Circle Case & Atom Picture

**Assigned Member:**
- **Kfuh Briyan Yow (`UBa23E0245`):** Midpoint ellipse algorithm (2 regions, 4-way symmetry), circle special case (`rx = ry`), and rotated "atom" picture

**Files:**
- `task2_ellipses/midpoint_ellipse.py`
- `task2_ellipses/test_task2.py`

---

## 1. Mathematical Foundation

An axis-aligned ellipse centred at the origin `(0, 0)` with horizontal radius $r_x$ and vertical radius $r_y$ is defined by the implicit function:

$$f_{\text{ellipse}}(x, y) = r_y^2 x^2 + r_x^2 y^2 - r_x^2 r_y^2 = 0$$

- If $f(x, y) < 0$, the point `(x, y)` is **inside** the ellipse.
- If $f(x, y) = 0$, the point is **on** the ellipse.
- If $f(x, y) > 0$, the point is **outside** the ellipse.

Because an ellipse is symmetric across both the `x`-axis and the `y`-axis, we only compute points in the **first quadrant** (`x >= 0, y >= 0`) and mirror every point `(x, y)` into all four quadrants (**4-way symmetry**):
- `(xc + x, yc + y)`
- `(xc - x, yc + y)`
- `(xc + x, yc - y)`
- `(xc - x, yc - y)`

---

## 2. Why Two Regions Are Needed

The slope of the ellipse boundary in the first quadrant is:

$$\frac{dy}{dx} = -\frac{2 r_y^2 x}{2 r_x^2 y}$$

- **Region 1** ($2 r_y^2 x < 2 r_x^2 y$, slope magnitude $< 1$): The curve is flatter, so we step `x` by `+1` every iteration and decide whether `y` stays the same or decrements by `1`.
  - Midpoint tested: $(x + 1, y - 0.5)$
  - Starting at $(0, r_y)$, initial decision parameter:
    $$p_1 = r_y^2 - r_x^2 r_y + \frac{1}{4} r_x^2$$
  - Maintain running gradient terms `px = 2 * ry^2 * x` and `py = 2 * rx^2 * y`:
    - Always increment `x += 1`, `px += 2 * ry^2`.
    - If `p1 < 0`: midpoint is inside, keep `y` unchanged → `p1 += ry^2 + px`.
    - If `p1 >= 0`: midpoint is on/outside, decrement `y -= 1`, `py -= 2 * rx^2` → `p1 += ry^2 + px - py`.

- **Region 2** ($2 r_y^2 x \ge 2 r_x^2 y$, slope magnitude $\ge 1$, until `y == 0`): The curve is steeper, so we step `y` by `-1` every iteration and decide whether `x` stays the same or increments by `1`.
  - Midpoint tested: $(x + 0.5, y - 1)$
  - Initial decision parameter computed at the last Region 1 point `(x, y)`:
    $$p_2 = r_y^2 (x + 0.5)^2 + r_x^2 (y - 1)^2 - r_x^2 r_y^2$$
  - Loop while `y > 0`:
    - Always decrement `y -= 1`, `py -= 2 * rx^2`.
    - If `p2 > 0`: midpoint is outside, keep `x` unchanged → `p2 += rx^2 - py`.
    - If `p2 <= 0`: midpoint is inside/on, increment `x += 1`, `px += 2 * ry^2` → `p2 += rx^2 - py + px`.

---

## 3. Pseudocode

```text
ALGORITHM MidpointEllipse(xc, yc, rx, ry):
    x <- 0;  y <- ry
    px <- 0;  py <- 2 * rx^2 * y
    plot_4way(xc, yc, x, y)

    // Region 1
    p1 <- ry^2 - rx^2 * ry + 0.25 * rx^2
    while px < py:
        x <- x + 1
        px <- px + 2 * ry^2
        if p1 < 0:
            p1 <- p1 + ry^2 + px
        else:
            y <- y - 1
            py <- py - 2 * rx^2
            p1 <- p1 + ry^2 + px - py
        plot_4way(xc, yc, x, y)

    // Region 2
    p2 <- ry^2 * (x + 0.5)^2 + rx^2 * (y - 1)^2 - rx^2 * ry^2
    while y > 0:
        y <- y - 1
        py <- py - 2 * rx^2
        if p2 > 0:
            p2 <- p2 + rx^2 - py
        else:
            x <- x + 1
            px <- px + 2 * ry^2
            p2 <- p2 + rx^2 - py + px
        plot_4way(xc, yc, x, y)
```

---

## 4. Step-by-Step Trace of Required Test Case: `rx = 8, ry = 6`, centre `(0, 0)`

Here $r_x^2 = 64$, $r_y^2 = 36$, $2 r_x^2 = 128$, $2 r_y^2 = 72$.
Start at `(0, 6)` with `px = 0`, `py = 128 * 6 = 768`.

### Region 1
Initial $p_1 = 36 - 64(6) + 0.25(64) = 36 - 384 + 16 = -332$.

| Iter | `p1` (before) | Action | Plotted `(x, y)` | `px` | `py` | `p1` (after) |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | `-332` | `< 0`: keep `y` | `(1, 6)` | `72` | `768` | `-332 + 36 + 72 = -224` |
| 2 | `-224` | `< 0`: keep `y` | `(2, 6)` | `144` | `768` | `-224 + 36 + 144 = -44` |
| 3 | `-44` | `< 0`: keep `y` | `(3, 6)` | `216` | `768` | `-44 + 36 + 216 = 208` |
| 4 | `208` | `>= 0`: `y--` | `(4, 5)` | `288` | `640` | `208 + 36 + 288 - 640 = -108` |
| 5 | `-108` | `< 0`: keep `y` | `(5, 5)` | `360` | `640` | `-108 + 36 + 360 = 288` |
| 6 | `288` | `>= 0`: `y--` | `(6, 4)` | `432` | `512` | `288 + 36 + 432 - 512 = 244` |
| 7 | `244` | `>= 0`: `y--` | `(7, 3)` | `504` | `384` | `244 + 36 + 504 - 384 = 400` |

Now `px (504) >= py (384)`, so Region 1 terminates with `(1,6), (2,6), (3,6), (4,5), (5,5), (6,4), (7,3)`.

### Region 2
At `(7, 3)`: $p_2 = 36(7.5)^2 + 64(2)^2 - 64(36) = 2025 + 256 - 2304 = -23$.

| Iter | `p2` (before) | Action | Plotted `(x, y)` | `px` | `py` | `p2` (after) |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | `-23` | `<= 0`: `x++` | `(8, 2)` | `576` | `256` | `-23 + 64 - 256 + 576 = 361` |
| 2 | `361` | `> 0`: keep `x` | `(8, 1)` | `576` | `128` | `361 + 64 - 128 = 297` |
| 3 | `297` | `> 0`: keep `x` | `(8, 0)` | `576` | `0` | `297 + 64 - 0 = 361` |

Region 2 ends at `y = 0` with `(8,2), (8,1), (8,0)`. All points match the assignment exactly.

---

## 5. Circle Special Case & Atom Picture

### 5.1 Circle When `rx == ry`
When $r_x = r_y = r$, the ellipse equation reduces to $x^2 + y^2 = r^2$, and the region boundary $2 r^2 x = 2 r^2 y$ occurs at $x = y$ (45°). `test_task2.py` draws a circle with `rx = ry = 90` and verifies that every plotted pixel has Euclidean distance within `1.0` pixel of `90`.

### 5.2 Filled Circle (`fill_circle`)
`fill_circle(canvas, xc, yc, radius, colour)` calls `midpoint_ellipse_q1(radius, radius)`, records the maximum `x` for each row `y`, and draws horizontal spans from `-max_x` to `+max_x` at both `yc + y` and `yc - y`. This helper is reused for the atom nucleus, Task 5 markers, and Task 6 data points.

### 5.3 Atom Picture (`draw_atom_picture`)
1. Calls `midpoint_ellipse(0, 0, rx=150, ry=52)` to generate base points centred at the origin.
2. For each angle in `0°`, `60°`, and `120°`, composes a 3×3 matrix using **Task 4's matrix module**:
   `M = translation_matrix(210, 210) * rotation_matrix(angle)`.
3. Transforms every ellipse point with `apply_matrix_to_point(M, pt)` and plots it onto the canvas (using a tiny 2×2 stamp so discrete pixel rotation leaves no pinholes).
4. Draws the red filled circle nucleus (`radius = 22`) at `(210, 210)`.

---

## 6. Code Structure & How to Run

| File | Key Functions |
| :--- | :--- |
| `task2_ellipses/midpoint_ellipse.py` | `midpoint_ellipse_q1(rx, ry)`, `midpoint_ellipse(xc, yc, rx, ry, canvas, colour)`, `fill_circle(...)`, `draw_atom_picture(output_path)` |
| `task2_ellipses/test_task2.py` | `run_task2_tests(output_dir)` — verifies `rx=8, ry=6`, circle `rx=ry=90`, and saves `task2_circle_special_case.png` and `task2_atom.png` |

**Run Task 2 tests:**
```bash
python3 task2_ellipses/test_task2.py
```
