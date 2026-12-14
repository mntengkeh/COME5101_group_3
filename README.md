# COME5101 Computer Graphics Systems — Group 3
## Building a 2D Graphics Toolkit from First Principles

**University of Bamenda — National Higher Polytechnic Institute (NAHPI)**  
**Department of Computer Engineering | Level 500 (Year 4) | Academic Year 2026/2027**  
**Instructor:** Kunde N. Godfrey

---

## 1. Overview & Compliance with Rules
This repository implements a complete 2D graphics toolkit in **Python 3** from first principles and uses it to build a monthly rainfall chart plotter.

- **Pixel-by-pixel rendering:** Every line, ellipse, polygon fill, seed fill, transformation, clip, and text label is computed and drawn by our own code via `Canvas.set_pixel(x, y, colour)`.
- **Library usage:** Pillow (`PIL.Image`) is used *only* to allocate a blank RGB image, set/read individual pixels, and save PNG/GIF files. Matplotlib (`pyplot.imshow`) is used *only* to display the interactive dual-viewport image in Task 5. No `PIL.ImageDraw`, OpenCV drawing, or Matplotlib plotting functions are used anywhere.
- **Coordinate convention:** Integer `(x, y)` coordinates with **`y` increasing upwards** (`(0, 0)` at bottom-left).

---

## 2. Requirements
- Python 3.8+
- Install dependencies with:
  ```bash
  pip install -r requirements.txt
  ```
  (`pillow` is required for the pixel canvas; `matplotlib` is only needed for the interactive arrow-key viewer in Task 5.)

---

## 3. Project Structure
```
COME5101_Group3/
├── README.md
├── requirements.txt
├── main.py                                # Runs all tests (Tasks 1-6) and regenerates all outputs
├── COME5101_Group3_Report.docx            # Group 3 Report (DOCX, plain black-on-white)
├── COME5101_Group3_Report.pdf             # Group 3 Report (PDF)
├── common/
│   └── canvas.py                          # Shared y-up Canvas (set_pixel, get_pixel, save)
├── task1_lines/
│   ├── bresenham.py                       # 8-octant integer-only Bresenham line algorithm
│   ├── styled_lines.py                    # Bit-pattern dashed/dotted, thick lines, 20x20 graph paper
│   └── test_task1.py
├── task2_ellipses/
│   ├── midpoint_ellipse.py                # Midpoint ellipse (2 regions, 4-way symmetry), circle, atom
│   └── test_task2.py
├── task3_filling/
│   ├── scanline_fill.py                   # ET + AET scan-line fill (even-odd & non-zero winding)
│   ├── pattern_and_seed.py                # Solid, checkerboard, diagonal hatch + non-recursive span seed fill
│   └── test_task3.py
├── task4_transformations/
│   ├── matrices.py                        # 3x3 homogeneous matrices, multiply, composite inverse, apply
│   ├── reflection_and_solar.py            # reflect_about_line(m, c) & 36-frame solar system animation
│   └── test_task4.py
├── task5_clipping/
│   ├── cohen_sutherland.py                # Cohen-Sutherland line clipping & point clipping
│   ├── sutherland_hodgman.py              # Sutherland-Hodgman polygon clipping & window-to-viewport
│   ├── dual_viewport_demo.py              # Two side-by-side viewports (overview + arrow-key zoom)
│   └── test_task5.py
├── task6_plotter/
│   ├── bitmap_font.py                     # 5x7 pixel bitmap font drawn via set_pixel()
│   ├── rainfall_bamenda.csv               # 12 months Bamenda rainfall data (mm)
│   ├── chart_plotter.py                   # Integrated bar chart + dashed line graph + legend plotter
│   └── test_task6.py
├── docs/                                  # Detailed algorithm & code explanations for each task
│   ├── task1_styled_lines.md
│   ├── task2_ellipses.md
│   ├── task3_polygon_filling.md
│   ├── task4_transformations.md
│   ├── task5_clipping_viewports.md
│   └── task6_chart_plotter.md
└── output/                                # Generated PNGs, animated GIF, and 36 solar system frames
```

---

## 4. How to Run Each Program

### Run all tests & regenerate all output images and animation frames
```bash
python3 main.py
```

### Run individual tasks
- **Task 1 (Styled Lines & Graph Paper):**
  ```bash
  python3 task1_lines/test_task1.py
  ```
- **Task 2 (Midpoint Ellipse, Circle & Atom Picture):**
  ```bash
  python3 task2_ellipses/test_task2.py
  ```
- **Task 3 (Scan-Line Polygon Fill, Patterns & Span Seed Fill):**
  ```bash
  python3 task3_filling/test_task3.py
  ```
- **Task 4 (3×3 Matrices, Line Reflection & 36-Frame Solar System Animation):**
  ```bash
  python3 task4_transformations/test_task4.py
  ```
- **Task 5 (Clipping Tests & Static Dual-Viewport Output):**
  ```bash
  python3 task5_clipping/test_task5.py
  ```
- **Task 5 (Interactive Dual-Viewport Viewer — Move Zoom Window with Arrow Keys):**
  ```bash
  python3 task5_clipping/dual_viewport_demo.py
  ```
- **Task 6 (Bamenda Rainfall Chart Plotter):**
  ```bash
  python3 task6_plotter/chart_plotter.py
  python3 task6_plotter/test_task6.py
  ```

---

## 5. Documentation
See the `docs/` folder for detailed explanations of the algorithms, hand-traced test cases, and code walkthroughs for every task:
- `docs/task1_styled_lines.md`
- `docs/task2_ellipses.md`
- `docs/task3_polygon_filling.md`
- `docs/task4_transformations.md`
- `docs/task5_clipping_viewports.md`
- `docs/task6_chart_plotter.md`

---

## 6. Group 3 Members & Task Distribution

| Member | Matriculation No. | Task & Responsibility | Cross-Review |
| :--- | :--- | :--- | :--- |
| Feteh Mireille Lareine | UBa23E0235 | Task 1: Shared canvas (`y`-up) + 8-octant integer Bresenham | Reviews Task 2 |
| Ndong Joseph Scripture Fang | UBa23E0275 | Task 1: Bit-pattern dashed/dotted, thick lines, 20×20 graph paper | Reviews Task 2 |
| Kfuh Briyan Yow | UBa23E0245 | Task 2: Midpoint ellipse, circle case, rotated atom picture | Reviews Task 3 |
| Ngwomeh Praise Forhnui | UBa23E0282 | Task 3: Scan-line fill (ET + AET), even-odd & non-zero winding | Reviews Task 4 |
| Yosimbi Shalom Bonjeh | UBa23E0311 | Task 3: Pattern fills (solid/checkerboard/hatch) & span seed fill | Reviews Task 4 |
| Ngwa Frank Neba | UBa23E0280 | Task 4: 3×3 matrix module, multiplication, composite inverse, apply | Reviews Task 5 |
| Tasha Maxwell Ntengkeh | UBa23E0300 | Task 4: `reflect_about_line(m, c)` & 36-frame solar system animation | Reviews Task 5 |
| Awambeng Carlson Tanwieh | UBa23E0216 | Task 5: Cohen–Sutherland line clipping & point clipping | Reviews Task 1 |
| Talla Jones Muchuo | UBa23E0295 | Task 5: Sutherland–Hodgman polygon clipping & dual viewports | Reviews Task 1 |
| Asanji Karl Nsoh | UBa23E0214 | Task 6: Final chart plotter integration, README, report & ZIP | Reviews Integration |
