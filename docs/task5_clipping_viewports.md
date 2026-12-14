# Task 5 — Clipping (Cohen–Sutherland, Sutherland–Hodgman, Point) & Dual Viewports

**Assigned Members:**
- **Awambeng Carlson Tanwieh (`UBa23E0216`):** Cohen–Sutherland line clipping + point clipping (printing region codes)
- **Talla Jones Muchuo (`UBa23E0295`):** Sutherland–Hodgman polygon clipping (printing intermediate polygons), window-to-viewport transformation, and interactive dual-viewport viewer (overview + arrow-key movable zoomed viewport)

**Files:**
- `task5_clipping/cohen_sutherland.py`
- `task5_clipping/sutherland_hodgman.py`
- `task5_clipping/dual_viewport_demo.py`
- `task5_clipping/test_task5.py`

---

## 1. Cohen–Sutherland Line Clipping & Point Clipping (`cohen_sutherland.py`)

### 1.1 4-Bit Region Codes (TBRL Layout)
The 2D plane is divided into 9 regions around the clipping window `[xmin, xmax] × [ymin, ymax]`. Each endpoint `(x, y)` gets a 4-bit code:

| Bit | Value | Binary | Condition |
| :---: | :---: | :---: | :--- |
| Bit 3 (`TOP`) | `8` | `1000` | `y > ymax` |
| Bit 2 (`BOTTOM`) | `4` | `0100` | `y < ymin` |
| Bit 1 (`RIGHT`) | `2` | `0010` | `x > xmax` |
| Bit 0 (`LEFT`) | `1` | `0001` | `x < xmin` |
| None (`INSIDE`) | `0` | `0000` | inside window |

### 1.2 Algorithm & Pseudocode
```text
ALGORITHM CohenSutherlandClip(x1, y1, x2, y2, xmin, ymin, xmax, ymax):
    code1 <- compute_outcode(x1, y1)
    code2 <- compute_outcode(x2, y2)

    loop:
        if (code1 | code2) == 0:
            return ((x1, y1), (x2, y2))        // Both inside -> trivially accept
        if (code1 & code2) != 0:
            return None                        // Share an outside side -> trivially reject

        out_code <- code1 if code1 != 0 else code2
        if out_code & TOP:
            x <- x1 + (x2 - x1) * (ymax - y1) / (y2 - y1);  y <- ymax
        else if out_code & BOTTOM:
            x <- x1 + (x2 - x1) * (ymin - y1) / (y2 - y1);  y <- ymin
        else if out_code & RIGHT:
            y <- y1 + (y2 - y1) * (xmax - x1) / (x2 - x1);  x <- xmax
        else:  // LEFT
            y <- y1 + (y2 - y1) * (xmin - x1) / (x2 - x1);  x <- xmin

        replace the chosen outside endpoint with (x, y) and recompute its outcode
```

### 1.3 Point Clipping (`clip_point`)
A point marker `(x, y)` is visible iff `xmin <= x <= xmax` and `ymin <= y <= ymax`.

### 1.4 Verification on Required Test Cases (Window `10 <= x <= 30, 10 <= y <= 25`)
1. **Segment `(5, 15)–(35, 30)`:**
   - Initial codes: `(5, 15) → 0001` (LEFT), `(35, 30) → 1010` (TOP + RIGHT).
   - `0001 & 1010 = 0000` → not trivially rejected.
   - Clip `(5, 15)` against LEFT `x = 10`: $y = 15 + 15 \cdot \frac{10 - 5}{35 - 5} = 17.5 \implies$ `(10, 17.5)`, code `0000`.
   - Clip `(35, 30)` against TOP `y = 25`: $x = 10 + 25 \cdot \frac{25 - 17.5}{30 - 17.5} = 25.0 \implies$ `(25, 25)`, code `0000`.
   - Both codes `0000` → **ACCEPTED: `(10, 17.5)–(25, 25)`**.
2. **Segment `(0, 0)–(8, 30)`:**
   - Initial codes: `(0, 0) → 0101` (BOTTOM + LEFT), `(8, 30) → 1001` (TOP + LEFT).
   - `0101 & 1001 = 0001 != 0` → **TRIVIALLY REJECTED** immediately (both endpoints lie left of `xmin = 10`).

---

## 2. Sutherland–Hodgman Polygon Clipping (`sutherland_hodgman.py`)

### 2.1 Pipeline Idea
Instead of clipping against all four window edges simultaneously, Sutherland–Hodgman clips the polygon vertex list against **one infinite boundary line at a time** in sequence: **LEFT → RIGHT → BOTTOM → TOP**. The output polygon from one stage feeds directly into the next stage.

For each directed edge `prev_pt -> curr_pt`, there are 4 cases relative to the current boundary:
1. **Inside → Inside:** Emit `curr_pt`.
2. **Inside → Outside:** Emit `intersection(prev_pt, curr_pt)`.
3. **Outside → Outside:** Emit nothing.
4. **Outside → Inside:** Emit `intersection(prev_pt, curr_pt)` AND `curr_pt`.

### 2.2 Pseudocode
```text
ALGORITHM SutherlandHodgmanClip(polygon, xmin, ymin, xmax, ymax):
    for boundary in [LEFT(xmin), RIGHT(xmax), BOTTOM(ymin), TOP(ymax)]:
        output <- []
        prev <- polygon[-1]
        for curr in polygon:
            if is_inside(curr, boundary):
                if not is_inside(prev, boundary):
                    append intersect(prev, curr, boundary) to output
                append curr to output
            else if is_inside(prev, boundary):
                append intersect(prev, curr, boundary) to output
            prev <- curr
        polygon <- output
        print intermediate polygon
    return polygon
```

### 2.3 Verification on Required Triangle Test Case
Input triangle: `(15, 5), (35, 20), (20, 30)` against window `[10, 30] × [10, 25]`:
- **After LEFT (`x >= 10`):** `[(15.0, 5.0), (35.0, 20.0), (20.0, 30.0)]`
- **After RIGHT (`x <= 30`):** `[(15.0, 5.0), (30.0, 16.25), (30.0, 23.33), (20.0, 30.0)]`
- **After BOTTOM (`y >= 10`):** `[(16.0, 10.0), (21.67, 10.0), (30.0, 16.25), (30.0, 23.33), (20.0, 30.0)]`
- **After TOP (`y <= 25`):** `[(19.0, 25.0), (16.0, 10.0), (21.67, 10.0), (30.0, 16.25), (30.0, 23.33), (27.5, 25.0)]`

Exact match with the assignment's 6-vertex hexagon!

---

## 3. Window-to-Viewport Transformation & Dual Viewports

### 3.1 Window-to-Viewport Matrix (`window_to_viewport_matrix`)
Maps any world point $(x_w, y_w) \in [xw_{\min}, xw_{\max}] \times [yw_{\min}, yw_{\max}]$ proportionally into screen viewport $[xv_{\min}, xv_{\max}] \times [yv_{\min}, yv_{\max}]$:

$$s_x = \frac{xv_{\max} - xv_{\min}}{xw_{\max} - xw_{\min}}, \qquad s_y = \frac{yv_{\max} - yv_{\min}}{yw_{\max} - yw_{\min}}$$

$$M_{w \to v} = T(xv_{\min}, yv_{\min}) \cdot S(s_x, s_y) \cdot T(-xw_{\min}, -yw_{\min})$$

Built directly using Task 4's `translation_matrix`, `scaling_matrix`, and `compose_matrices`.

### 3.2 Dual-Viewport Interactive Demo (`dual_viewport_demo.py`)
`render_dual_viewports(zoom_window)` draws the same world scene (`[0, 100] × [0, 100]` containing polygons, styled lines, and point markers) into two side-by-side viewports on a single `760 × 400` pixel `Canvas`:
- **Left Viewport (`[30, 360] × [30, 360]`):** Overview of the entire world scene plus a red dashed box showing the current `zoom_window`.
- **Right Viewport (`[400, 730] × [30, 360]`):** Every polygon is clipped to `zoom_window` with Sutherland–Hodgman, every line with Cohen–Sutherland, and every marker with `clip_point`, then mapped via `window_to_viewport_matrix` and rasterized pixel-by-pixel.

When run directly (`python3 task5_clipping/dual_viewport_demo.py`), `run_interactive_viewer()` displays `canvas.image` via `matplotlib.pyplot.imshow` (display only) and binds `key_press_event` so the **Up / Down / Left / Right arrow keys** pan `zoom_window` and re-render live.

---

## 4. Code Structure & How to Run

| File | Key Functions |
| :--- | :--- |
| `task5_clipping/cohen_sutherland.py` | `compute_outcode(...)`, `clip_point(...)`, `cohen_sutherland_clip(..., verbose=False)` |
| `task5_clipping/sutherland_hodgman.py` | `sutherland_hodgman_clip(..., verbose=False)`, `window_to_viewport_matrix(window, viewport)`, `map_point_to_viewport(...)` |
| `task5_clipping/dual_viewport_demo.py` | `get_sample_scene()`, `render_dual_viewports(zoom_window)`, `run_interactive_viewer()` |
| `task5_clipping/test_task5.py` | `run_task5_tests(output_dir)` — verifies all 3 clipping tests + saves `task5_clipping_tests.png` and `task5_dual_viewports.png` |

**Run Task 5 tests & interactive viewer:**
```bash
python3 task5_clipping/test_task5.py
python3 task5_clipping/dual_viewport_demo.py   # Arrow keys move zoomed window
```
