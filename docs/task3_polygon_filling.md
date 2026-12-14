# Task 3 — Polygon Filling (Even–Odd, Non-Zero Winding, Patterns & Span Seed Fill)

**Assigned Members:**
- **Ngwomeh Praise Forhnui (`UBa23E0282`):** Scan-line polygon fill with Edge Table (ET) + Active Edge Table (AET) supporting both even–odd and non-zero winding rules
- **Yosimbi Shalom Bonjeh (`UBa23E0311`):** Pattern fills (solid, checkerboard, diagonal hatching) + non-recursive span-based seed fill

**Files:**
- `task3_filling/scanline_fill.py`
- `task3_filling/pattern_and_seed.py`
- `task3_filling/test_task3.py`

---

## 1. Scan-Line Polygon Fill with ET and AET (`task3_filling/scanline_fill.py`)

### 1.1 Data Structures
Instead of testing every pixel on the canvas against every polygon edge, scan-line filling sweeps one horizontal row `y` at a time from bottom (`y_min`) to top (`y_max`):

1. **Edge Table (ET):** A dictionary mapping each starting integer scanline `start_y` to a list of non-horizontal edges that begin there. Each edge stores:
   - `y_max`: upper y-endpoint of the edge
   - `x`: x-coordinate where the edge intersects the current scanline
   - `inv_slope`: $1/m = (x_2 - x_1)/(y_2 - y_1)$, the amount `x` changes when `y` increases by `1`
   - `direction`: `+1` if the original polygon edge points upward (`y2 > y1`), `-1` if it points downward (`y2 < y1`)
   - *Note:* Horizontal edges (`y1 == y2`) are skipped because they contribute no scanline crossings.
   - *Float-vertex support:* Using `start_y = math.ceil(y_low)` and advancing `x_start = x_low + inv_slope * (start_y - y_low)` ensures clipped polygons with fractional coordinates (from Tasks 5 and 6) fill accurately.

2. **Active Edge Table (AET):** The list of edges that cross the current scanline `y`.

### 1.2 Handling Shared Vertices
Every edge is active for scanlines `start_y <= y < y_max` (bottom endpoint included, top endpoint excluded — we remove edges once `y >= edge["y_max"]`). This guarantees that at a shared vertex where one edge ends and another begins, the vertex is counted **once** rather than twice, preventing horizontal streak artifacts.

### 1.3 Even–Odd Rule vs Non-Zero Winding Rule
After sorting the `AET` by increasing `x`:
- **Even–Odd Rule:** Pairs consecutive intersections `(AET[0], AET[1])`, `(AET[2], AET[3])`, ... and fills pixels between them. A point is inside iff a ray crosses an **odd** number of edges.
- **Non-Zero Winding Rule:** Maintains a running `winding = 0`. Passing edge `AET[i]` adds `AET[i]["direction"]` (`+1` or `-1`) to `winding`. Whenever `winding != 0`, the span from `AET[i].x` to `AET[i+1].x` is filled. Self-overlapping regions where edges wind in the same direction stay filled!

### 1.4 Pseudocode
```text
ALGORITHM ScanlineFill(vertices, rule, pattern_fn):
    Build EdgeTable ET from all non-horizontal edges:
        store (y_max, x_start, inv_slope, direction) under start_y = ceil(y_low)
    AET <- empty list

    for y from y_min_global to y_max_global:
        if y in ET: add all edges in ET[y] to AET
        remove edges from AET where y >= edge.y_max
        sort AET by edge.x

        if rule == "even_odd":
            for i = 0, 2, 4, ... while i + 1 < len(AET):
                fill pixels x in [ceil(AET[i].x) .. floor(AET[i+1].x)] at row y
        else if rule == "non_zero":
            winding <- 0
            for i = 0 to len(AET) - 2:
                winding <- winding + AET[i].direction
                if winding != 0:
                    fill pixels x in [ceil(AET[i].x) .. floor(AET[i+1].x)] at row y

        for each edge in AET:
            edge.x <- edge.x + edge.inv_slope
```

### 1.5 Walkthrough of Required 5-Pointed Star Test Case
Vertices in order: `(10, 0) → (16, 18) → (1, 7) → (19, 7) → (4, 18) → (10, 0)`.

Consider scanline `y = 9` passing through the central pentagon at `(10, 9)`:
- Edge `(10, 0) → (16, 18)` goes **up** (`dir = +1`), crosses `y = 9` at `x = 13.00`.
- Edge `(16, 18) → (1, 7)` goes **down** (`dir = -1`), crosses `y = 9` at `x = 3.73`.
- Edge `(1, 7) → (19, 7)` is horizontal (ignored).
- Edge `(19, 7) → (4, 18)` goes **up** (`dir = +1`), crosses `y = 9` at `x = 16.27`.
- Edge `(4, 18) → (10, 0)` goes **down** (`dir = -1`), crosses `y = 9` at `x = 7.00`.

Sorted AET at `y = 9`:
1. `x = 3.73` (`dir = -1`) → parity = odd (**fill**), winding = `-1` (**fill**)
2. `x = 7.00` (`dir = -1`) → parity = even (**EMPTY** at `x = 10`!), winding = `-2` (**FILLED** at `x = 10`!)
3. `x = 13.00` (`dir = +1`) → parity = odd (**fill**), winding = `-1` (**fill**)
4. `x = 16.27` (`dir = +1`) → parity = even (**empty**), winding = `0` (**empty**)

Equivalently, a ray to the right from `(10, 9)` crosses 2 edges (`x = 13.00` and `x = 16.27`), both upward, giving `crossings = 2` and `winding = +2`. Therefore **even–odd leaves the central pentagon empty**, while **non-zero fills it**.

---

## 2. Pattern Fills (`task3_filling/pattern_and_seed.py`)

Each pattern factory returns a simple function `pattern(x, y) -> (R, G, B)` that determines pixel colour purely from screen coordinates `(x, y)`:

1. **Solid (`solid_pattern`):** Always returns `colour`.
2. **Checkerboard (`checkerboard_pattern`):** Returns `colour1` when `((x // cell_size) + (y // cell_size)) % 2 == 0` else `colour2` (default `cell_size = 4`, matching the assignment's `floor(x/4) + floor(y/4)` rule).
3. **Diagonal Hatching (`diagonal_hatch_pattern`):** Checks `((x + y) % spacing) < thickness` for `/` hatches (or `(x - y)` for `\`), returning `line_colour` on stripes and `bg_colour` between them.

---

## 3. Non-Recursive Span-Based Seed Fill (`span_seed_fill`)

Recursive 4-connected flood fill overflows Python's call stack on large regions. Span-based seed fill avoids recursion completely by using an explicit list `stack` and filling an entire horizontal row segment at once:

### Pseudocode
```text
ALGORITHM SpanSeedFill(canvas, seed_x, seed_y, fill_colour):
    target <- canvas.get_pixel(seed_x, seed_y)
    if target is None or target == fill_colour: return
    stack <- [(seed_x, seed_y)]

    while stack is not empty:
        (x, y) <- stack.pop()
        if canvas.get_pixel(x, y) != target: continue

        x_left <- x
        while x_left > 0 and canvas.get_pixel(x_left - 1, y) == target:
            x_left <- x_left - 1

        x_right <- x
        while x_right < width - 1 and canvas.get_pixel(x_right + 1, y) == target:
            x_right <- x_right + 1

        for px from x_left to x_right:
            canvas.set_pixel(px, y, fill_colour)

        for next_y in {y + 1, y - 1}:
            if next_y out of bounds: continue
            in_run <- False
            for px from x_left to x_right:
                if canvas.get_pixel(px, next_y) == target:
                    if not in_run:
                        stack.append((px, next_y))   // push ONE seed per run
                        in_run <- True
                else:
                    in_run <- False
```

Because only **one seed per contiguous horizontal run** is pushed on the rows above and below, stack usage stays tiny even on concave shapes like the U-shaped test polygon (`36,681` pixels filled cleanly).

---

## 4. Code Structure & How to Run

| File | Key Functions |
| :--- | :--- |
| `task3_filling/scanline_fill.py` | `scanline_fill(canvas, vertices, colour, rule, pattern_fn)`, `ray_crossings_to_right(vertices, px, py)` |
| `task3_filling/pattern_and_seed.py` | `solid_pattern(...)`, `checkerboard_pattern(...)`, `diagonal_hatch_pattern(...)`, `span_seed_fill(canvas, seed_x, seed_y, fill_colour)` |
| `task3_filling/test_task3.py` | `run_task3_tests(output_dir)` — verifies star even-odd & non-zero, patterns, and U-shape span seed fill |

**Run Task 3 tests:**
```bash
python3 task3_filling/test_task3.py
```
