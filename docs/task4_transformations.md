# Task 4 — 2D Transformations, Reflection About a Line & Solar System Hierarchy

**Assigned Members:**
- **Ngwa Frank Neba (`UBa23E0280`):** 3×3 homogeneous matrix module (translation, rotation, scaling, shear, matrix multiplication, inverse of composite by reversing order of inverses, applying matrices to points)
- **Tasha Maxwell Ntengkeh (`UBa23E0300`):** `reflect_about_line(m, c)` composite matrix and 36-frame hierarchical solar system animation

**Files:**
- `task4_transformations/matrices.py`
- `task4_transformations/reflection_and_solar.py`
- `task4_transformations/test_task4.py`

---

## 1. 3×3 Homogeneous Transformation Matrices (`task4_transformations/matrices.py`)

### 1.1 Why Homogeneous Coordinates?
In 2D Cartesian coordinates `(x, y)`, rotation, scaling, and shear are linear 2×2 matrix multiplications, **but translation `(x + tx, y + ty)` is an addition**. By representing each 2D point as a 3-element column vector $[x, y, 1]^T$, **every 2D affine transformation becomes a 3×3 matrix multiplication**, allowing arbitrary chains of transformations to be combined into a single 3×3 matrix!

### 1.2 Elementary 3×3 Matrices Implemented
All matrices are stored as plain Python 3×3 lists of floats (no NumPy required):

- **Identity:**
  $$I = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}$$
- **Translation $T(t_x, t_y)$:**
  $$T(t_x, t_y) = \begin{bmatrix} 1 & 0 & t_x \\ 0 & 1 & t_y \\ 0 & 0 & 1 \end{bmatrix}$$
- **Counter-Clockwise Rotation $R(\theta)$:**
  $$R(\theta) = \begin{bmatrix} \cos\theta & -\sin\theta & 0 \\ \sin\theta & \cos\theta & 0 \\ 0 & 0 & 1 \end{bmatrix}$$
- **Scaling $S(s_x, s_y)$:**
  $$S(s_x, s_y) = \begin{bmatrix} s_x & 0 & 0 \\ 0 & s_y & 0 \\ 0 & 0 & 1 \end{bmatrix}$$
- **Shear $\text{Sh}(sh_x, sh_y)$:**
  $$\text{Sh}(sh_x, sh_y) = \begin{bmatrix} 1 & sh_x & 0 \\ sh_y & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}$$
- **Reflection across x-axis ($\text{Ref}_x$) and y-axis ($\text{Ref}_y$):**
  $$\text{Ref}_x = \begin{bmatrix} 1 & 0 & 0 \\ 0 & -1 & 0 \\ 0 & 0 & 1 \end{bmatrix}, \qquad \text{Ref}_y = \begin{bmatrix} -1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}$$

### 1.3 Matrix Multiplication & Composition
`multiply_matrices(A, B)` computes $C = A \cdot B$ with three nested loops:
$$C[i][j] = \sum_{k=0}^{2} A[i][k] \cdot B[k][j]$$
`compose_matrices([M1, M2, ..., Mk])` multiplies left-to-right to produce $M = M_1 \cdot M_2 \cdot \dots \cdot M_k$. Remember that with column vectors $p' = (M_1 M_2) p = M_1 (M_2 p)$, the **rightmost matrix acts on the point first**.

### 1.4 Inverse of a Composite Transformation
Rather than running a generic matrix inversion algorithm, we use the algebraic identity:

$$(M_1 \cdot M_2 \cdot \dots \cdot M_k)^{-1} = M_k^{-1} \cdot \dots \cdot M_2^{-1} \cdot M_1^{-1}$$

Each elementary transform has a simple analytical inverse:
- $T(t_x, t_y)^{-1} = T(-t_x, -t_y)$
- $R(\theta)^{-1} = R(-\theta)$
- $S(s_x, s_y)^{-1} = S(1/s_x, 1/s_y)$ (for $s_x, s_y \ne 0$)
- $\text{Sh}(sh_x, sh_y)^{-1} = \frac{1}{1 - sh_x sh_y}\begin{bmatrix} 1 & -sh_x & 0 \\ -sh_y & 1 & 0 \\ 0 & 0 & 1 - sh_x sh_y \end{bmatrix}$
- $\text{Ref}_x^{-1} = \text{Ref}_x$

`build_composite_and_inverse(steps)` collects `(M_i, M_i_inv)` for each step, multiplies forward matrices in order, and multiplies the inverse matrices in **reversed order** (`reversed(inverse_list)`).

### 1.5 Applying a Matrix to Points
`apply_matrix_to_point(M, (x, y))` computes:
```text
nx = M[0][0] * x + M[0][1] * y + M[0][2]
ny = M[1][0] * x + M[1][1] * y + M[1][2]
w  = M[2][0] * x + M[2][1] * y + M[2][2]
return (nx / w, ny / w)
```

---

## 2. Reflection About an Arbitrary Line `y = m*x + c` (`reflect_about_line`)

### 2.1 Five-Step Geometric Derivation
To reflect points across $y = mx + c$ (which crosses the y-axis at $(0, c)$ with angle $\theta = \arctan(m)$):
1. **$T(0, -c)$:** Translate the line downward so it passes through the origin.
2. **$R(-\theta)$:** Rotate clockwise by $\theta$ so the line lies directly along the x-axis.
3. **$\text{Ref}_x$:** Reflect across the x-axis.
4. **$R(+\theta)$:** Rotate back counter-clockwise by $\theta$.
5. **$T(0, +c)$:** Translate back upward by $c$.

Composite matrix (applied right-to-left):
$$M_{\text{ref}} = T(0, c) \cdot R(\theta) \cdot \text{Ref}_x \cdot R(-\theta) \cdot T(0, -c)$$

### 2.2 Verification on Required Test Case: `y = x + 1`, Point `(4, 1)`
Here $m = 1, c = 1$, so $\theta = \arctan(1) = 45^\circ$ ($\cos\theta = \sin\theta = \frac{\sqrt{2}}{2}$):

1. $R(45^\circ) \cdot \text{Ref}_x \cdot R(-45^\circ) = \begin{bmatrix} \cos^2 45^\circ - \sin^2 45^\circ & 2\sin 45^\circ\cos 45^\circ & 0 \\ 2\sin 45^\circ\cos 45^\circ & \sin^2 45^\circ - \cos^2 45^\circ & 0 \\ 0 & 0 & 1 \end{bmatrix} = \begin{bmatrix} 0 & 1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix}$
2. $T(0, 1) \cdot \begin{bmatrix} 0 & 1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix} \cdot T(0, -1) = \begin{bmatrix} 0 & 1 & -1 \\ 1 & 0 & 1 \\ 0 & 0 & 1 \end{bmatrix}$
3. Apply to `(4, 1)`: $x' = 0(4) + 1(1) - 1 = 0$, $y' = 1(4) + 0(1) + 1 = 5 \implies$ **`(0, 5)`**.
4. Apply again to `(0, 5)`: $x'' = 0(0) + 1(5) - 1 = 4$, $y'' = 1(0) + 0(5) + 1 = 1 \implies$ **`(4, 1)`**.

---

## 3. Hierarchical Solar System Animation (`generate_solar_system_animation`)

### 3.1 Transformation Hierarchy
Each celestial body is defined in its own local space centred at `(0, 0)` and positioned in world space by multiplying its local orbit transform onto its parent's world matrix:

```text
M_sun    = T(200, 200)
M_planet = M_sun    * R(planet_angle) * T(120, 0)
M_moon   = M_planet * R(moon_angle)   * T(36, 0)
```
For frame $k \in \{0, 1, \dots, 35\}$ (`num_frames = 36`):
- `planet_angle = k * (360 / 36) = 10k` degrees (1 full orbit around the Sun).
- `moon_angle = k * (3 * 360 / 36) = 30k` degrees (3 full orbits around the Planet per Planet year).
- World coordinates are obtained directly by applying each matrix to local origin `(0, 0)`:
  `sun_pos = apply_matrix_to_point(M_sun, (0, 0))`, etc.

### 3.2 Drawing Bodies with Our Own Toolkit
- Orbit paths are drawn with Task 2's `midpoint_ellipse` (skipping pixels inside the planet/moon circles so the orbit ring never blocks seed filling).
- The Sun (`r=28`), Planet (`r=13`), and Moon (`r=6`) are drawn by `draw_filled_body` using Task 2's `midpoint_ellipse` for the circle outline followed by Task 3's non-recursive `span_seed_fill` for the interior.
- Outputs: 36 individual PNGs (`output/solar_system_frames/frame_00.png` .. `frame_35.png`), an animated GIF (`output/task4_solar_system.gif`), and a 4-frame keyframe strip (`output/task4_solar_system_strip.png`).

---

## 4. Code Structure & How to Run

| File | Key Functions |
| :--- | :--- |
| `task4_transformations/matrices.py` | `identity_matrix`, `translation_matrix`, `rotation_matrix`, `rotation_matrix_rad`, `scaling_matrix`, `shear_matrix`, `reflection_x_matrix`, `multiply_matrices`, `compose_matrices`, `build_composite_and_inverse`, `apply_matrix_to_point`, `apply_matrix_to_points` |
| `task4_transformations/reflection_and_solar.py` | `reflect_about_line(m, c)`, `draw_filled_body(...)`, `generate_solar_system_animation(output_dir, num_frames=36)` |
| `task4_transformations/test_task4.py` | `run_task4_tests(output_dir)` — verifies composite inverse, `y = x + 1` reflection, and 36 solar system frames |

**Run Task 4 tests:**
```bash
python3 task4_transformations/test_task4.py
```
