"""
Task 4 - 3x3 Homogeneous Transformation Matrix Module
Author: Ngwa Frank Neba (UBa23E0280)

Uses plain Python 3x3 lists (no external linear algebra library) so every
operation is transparent and easy to follow.
"""

import math


def identity_matrix():
    """Return the 3x3 identity matrix."""
    return [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ]


def translation_matrix(tx, ty):
    """Return the 3x3 homogeneous translation matrix T(tx, ty)."""
    return [
        [1.0, 0.0, float(tx)],
        [0.0, 1.0, float(ty)],
        [0.0, 0.0, 1.0],
    ]


def rotation_matrix_rad(theta_rad):
    """Return the 3x3 homogeneous counter-clockwise rotation matrix R(theta_rad)."""
    c = math.cos(theta_rad)
    s = math.sin(theta_rad)
    return [
        [c, -s, 0.0],
        [s,  c, 0.0],
        [0.0, 0.0, 1.0],
    ]


def rotation_matrix(angle_deg):
    """Return the 3x3 homogeneous counter-clockwise rotation matrix for angle in degrees."""
    return rotation_matrix_rad(math.radians(angle_deg))


def scaling_matrix(sx, sy):
    """Return the 3x3 homogeneous scaling matrix S(sx, sy)."""
    return [
        [float(sx), 0.0, 0.0],
        [0.0, float(sy), 0.0],
        [0.0, 0.0, 1.0],
    ]


def shear_matrix(shx=0.0, shy=0.0):
    """Return the 3x3 homogeneous shear matrix Sh(shx, shy)."""
    return [
        [1.0, float(shx), 0.0],
        [float(shy), 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ]


def reflection_x_matrix():
    """Return the 3x3 reflection matrix across the x-axis (Ref_x)."""
    return [
        [1.0,  0.0, 0.0],
        [0.0, -1.0, 0.0],
        [0.0,  0.0, 1.0],
    ]


def reflection_y_matrix():
    """Return the 3x3 reflection matrix across the y-axis (Ref_y)."""
    return [
        [-1.0, 0.0, 0.0],
        [ 0.0, 1.0, 0.0],
        [ 0.0, 0.0, 1.0],
    ]


def multiply_matrices(A, B):
    """Multiply two 3x3 matrices A and B and return A * B."""
    result = [[0.0, 0.0, 0.0] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            total = 0.0
            for k in range(3):
                total += A[i][k] * B[k][j]
            result[i][j] = total
    return result


def compose_matrices(matrices):
    """Multiply a list of 3x3 matrices in order: M0 * M1 * ... * Mk."""
    result = identity_matrix()
    for M in matrices:
        result = multiply_matrices(result, M)
    return result


def elementary_matrix_and_inverse(step):
    """
    Given a transformation step tuple, return (M, M_inverse).

    Supported steps:
      ("translate", tx, ty)
      ("rotate", angle_deg)
      ("rotate_rad", theta_rad)
      ("scale", sx, sy)
      ("shear", shx, shy)    # requires 1 - shx * shy != 0
      ("reflect_x",)
      ("reflect_y",)
    """
    kind = step[0]

    if kind == "translate":
        tx, ty = step[1], step[2]
        return translation_matrix(tx, ty), translation_matrix(-tx, -ty)

    if kind == "rotate":
        angle = step[1]
        return rotation_matrix(angle), rotation_matrix(-angle)

    if kind == "rotate_rad":
        theta = step[1]
        return rotation_matrix_rad(theta), rotation_matrix_rad(-theta)

    if kind == "scale":
        sx, sy = step[1], step[2]
        if sx == 0 or sy == 0:
            raise ValueError("Cannot invert scaling matrix with zero scale factor.")
        return scaling_matrix(sx, sy), scaling_matrix(1.0 / sx, 1.0 / sy)

    if kind == "shear":
        shx, shy = step[1], step[2]
        det = 1.0 - shx * shy
        if det == 0:
            raise ValueError("Shear matrix is singular (1 - shx * shy == 0).")
        inv = [
            [1.0 / det, -shx / det, 0.0],
            [-shy / det, 1.0 / det, 0.0],
            [0.0, 0.0, 1.0],
        ]
        return shear_matrix(shx, shy), inv

    if kind == "reflect_x":
        ref = reflection_x_matrix()
        return ref, ref

    if kind == "reflect_y":
        ref = reflection_y_matrix()
        return ref, ref

    raise ValueError(f"Unknown transformation step: {kind}")


def build_composite_and_inverse(steps):
    """
    Given a sequence of transformation steps [S1, S2, ..., Sk]:
      - Forward composite matrix: M = M1 * M2 * ... * Mk
      - Inverse composite matrix: M_inv = Mk^-1 * ... * M2^-1 * M1^-1
        (computed by reversing the order of the elementary inverses).

    Returns (M, M_inv).
    """
    forward_list = []
    inverse_list = []

    for step in steps:
        M, M_inv = elementary_matrix_and_inverse(step)
        forward_list.append(M)
        inverse_list.append(M_inv)

    M_composite = compose_matrices(forward_list)
    # Reverse the order of inverses: (A * B * C)^-1 = C^-1 * B^-1 * A^-1
    M_inverse = compose_matrices(list(reversed(inverse_list)))
    return M_composite, M_inverse


def apply_matrix_to_point(M, point):
    """Apply a 3x3 homogeneous matrix M to a 2D point (x, y) and return (x', y')."""
    x, y = point
    nx = M[0][0] * x + M[0][1] * y + M[0][2]
    ny = M[1][0] * x + M[1][1] * y + M[1][2]
    w  = M[2][0] * x + M[2][1] * y + M[2][2]
    if w != 0 and w != 1:
        nx /= w
        ny /= w
    return (nx, ny)


def apply_matrix_to_points(M, points):
    """Apply a 3x3 homogeneous matrix M to a list of 2D points."""
    return [apply_matrix_to_point(M, pt) for pt in points]


def round_matrix(M, digits=6):
    """Helper to clean tiny floating-point noise (e.g. -0.0 or 1e-16) for display."""
    cleaned = []
    for row in M:
        new_row = []
        for v in row:
            rv = round(v, digits)
            if rv == 0:
                rv = 0.0
            new_row.append(rv)
        cleaned.append(new_row)
    return cleaned
