# Task 6 — Integrated Chart Plotter & Pixel Bitmap Font

**Assigned Member:**
- **Asanji Karl Nsoh (`UBa23E0214`):** Integrating Tasks 1–5 into a single data-plotting program, README, final report & deliverables assembly

**Files:**
- `task6_plotter/rainfall_bamenda.csv`
- `task6_plotter/bitmap_font.py`
- `task6_plotter/chart_plotter.py`
- `task6_plotter/test_task6.py`
- `main.py`

---

## 1. How All 5 Toolkit Tasks Combine in the Chart Plotter

`chart_plotter.py` reads 12 months of Bamenda rainfall data (`JAN` through `DEC`, in millimetres) from `task6_plotter/rainfall_bamenda.csv` and renders a combined **bar chart + dashed line graph** entirely pixel-by-pixel using every earlier task:

| Chart Element | Toolkit Module Used |
| :--- | :--- |
| Pixel canvas (`860 × 540`, `y`-up) | **Task 1** (`common/canvas.py`: `Canvas`) |
| 3px solid X & Y axes, 2px ticks, dotted horizontal gridlines, dashed line graph (`"11110000"`) | **Task 1** (`task1_lines/styled_lines.py`: `draw_styled_line`) |
| Circular point markers on each month's data point + legend marker | **Task 2** (`task2_ellipses/midpoint_ellipse.py`: `fill_circle`, `midpoint_ellipse`) |
| Diagonal-hatched rainfall bars, plot background, white legend box & swatch | **Task 3** (`task3_filling/scanline_fill.py`, `pattern_and_seed.py`: `scanline_fill`, `diagonal_hatch_pattern`) |
| Transforming world coordinates to viewport coordinates | **Task 4** (`task4_transformations/matrices.py`: `apply_matrix_to_point`, `apply_matrix_to_points`) |
| Window-to-viewport mapping (`[0, 13] × [0, 450]` → `[90, 810] × [80, 450]`) | **Task 5** (`task5_clipping/sutherland_hodgman.py`: `window_to_viewport_matrix`) |
| Clipping every bar polygon, line segment, and point marker to the plot window | **Task 5** (`sutherland_hodgman_clip`, `cohen_sutherland_clip`, `clip_point`) |
| Chart title, Y-axis values (`0`–`450`), X-axis months (`JAN`–`DEC`), legend labels | **Task 6** (`task6_plotter/bitmap_font.py`: `draw_text` using `set_pixel` only) |

No built-in drawing or text-rendering library (`PIL.ImageDraw`, Matplotlib plotting, etc.) is called anywhere.

---

## 2. Step-by-Step Rendering Pipeline (`plot_rainfall_chart`)

### Pseudocode
```text
ALGORITHM PlotRainfallChart(csv_path, output_path):
    (months, values) <- ReadCSV(csv_path)
    canvas <- Canvas(860, 540, bg=WHITE)

    world_window  <- (0.0, 0.0, len(months) + 1, 450.0)
    plot_viewport <- (90.0, 80.0, 810.0, 450.0)
    M_vp <- window_to_viewport_matrix(world_window, plot_viewport)

    1. Fill plot viewport background with light blue-white using scanline_fill
    2. For y_val in 0, 50, 100, ..., 450:
           map (0, y_val) through M_vp -> screen vy
           draw horizontal dotted gridline (pattern="1000") across plot width
           draw 2px Y-axis tick mark and pixel-font numeric label
    3. For each month index i (cx = i + 1) and rainfall value val:
           construct bar rectangle [(cx - 0.32, 0), (cx + 0.32, 0),
                                    (cx + 0.32, val), (cx - 0.32, val)]
           clipped_bar <- sutherland_hodgman_clip(bar, world_window)
           vp_bar <- apply_matrix_to_points(M_vp, clipped_bar)
           scanline_fill(canvas, vp_bar, pattern_fn=diagonal_hatch_pattern)
           draw bar outline + X-axis tick + month label
    4. For consecutive data points (p1, p2):
           seg <- cohen_sutherland_clip(p1, p2, world_window)
           if seg is not None:
               map endpoints via M_vp and draw red dashed line (pattern="11110000", width=2)
    5. For each data point p:
           if clip_point(p, world_window):
               map p via M_vp and draw filled red circle (radius=5) with dark border
    6. Draw solid 3px X and Y axes
    7. Draw legend box (top-left inside plot area) with:
           - diagonal-hatched bar swatch + "BAR CHART (RAINFALL)"
           - red dashed line + circle marker + "LINE GRAPH + MARKERS"
    8. Draw chart title and axis titles using pixel bitmap font
    9. canvas.save(output_path)
```

---

## 3. How the Pixel Bitmap Font Works (`task6_plotter/bitmap_font.py`)

Because the assignment rules forbid built-in text-drawing functions, `bitmap_font.py` defines a compact dictionary `FONT_5X7` where each character (`A–Z`, `0–9`, space, `-`, `+`, `(`, `)`, `:`, `.`) is stored as 7 strings of 5 bits (`"1"` = draw pixel, `"0"` = skip).

`draw_text(canvas, text, x, y, colour, scale=1)`:
- Starts at bottom-left pixel `(x, y)` in `y`-up coordinates.
- For each character, iterates over `row_idx` (`0..6`) and `col_idx` (`0..4`).
- Because row `0` in the string list is the **top** of the letter, its `y`-up offset is `(6 - row_idx) * scale`.
- Whenever a bit is `"1"`, draws a `scale × scale` block of pixels with `canvas.set_pixel(...)`.
- Advances `cursor_x` by `6 * scale` pixels (5 glyph pixels + 1 spacing pixel).

---

## 4. Dataset (`task6_plotter/rainfall_bamenda.csv`)

Realistic 12-month Bamenda rainfall profile (mm), showing the dry season (Nov–Feb) and rainy season peak in July–September (`SEP = 420 mm`):

| Month | JAN | FEB | MAR | APR | MAY | JUN | JUL | AUG | SEP | OCT | NOV | DEC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Rainfall (mm)** | 15 | 38 | 145 | 215 | 230 | 285 | 380 | 410 | 420 | 290 | 75 | 20 |

---

## 5. How to Run

**Run Task 6 alone:**
```bash
python3 task6_plotter/chart_plotter.py
python3 task6_plotter/test_task6.py
```

**Run the entire Group 3 test suite (Tasks 1–6):**
```bash
python3 main.py
```

Output image is saved to `output/task6_bamenda_rainfall_chart.png`.
