"""
Pure Python + NumPy Mesh & UV Generator for WISH Pastry 3D Storefront.

Generates watertight, outward-CCW indexed triangle meshes:
  (positions (N,3) float32, normals (N,3) float32, uvs (N,2) float32, indices (M,) uint32)
used by BOTH the universal GLB/OBJ exporter AND the Blender native builder.

UV V-axis convention:
  v_gltf = 0.0 at TOP of PNG, v_gltf = 1.0 at BOTTOM of PNG (per glTF 2.0 spec).
  Blender & Wavefront OBJ convert via v_blender = 1.0 - v_gltf.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from scene_types import MeshItem, Vec2, Vec3

# Right-handed Blender Z-Up -> glTF Y-Up matrix (det = +1)
BL_TO_GLTF_MAT = np.array(
    [
        [1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0],
        [0.0, -1.0, 0.0],
    ],
    dtype=np.float64,
)


@dataclass
class MeshData:
    """Indexed triangle mesh in local coordinates (Blender Z-Up unless converted)."""

    positions: np.ndarray  # (N, 3) float32
    normals: np.ndarray  # (N, 3) float32
    uvs: np.ndarray  # (N, 2) float32 (glTF convention: v=0 top, v=1 bottom)
    indices: np.ndarray  # (M,) uint32


def euler_xyz_to_matrix(rot_deg: Vec3) -> np.ndarray:
    """Return 3x3 rotation matrix matching Blender Euler XYZ (R = Rz @ Ry @ Rx)."""
    rx, ry, rz = (math.radians(a) for a in rot_deg)
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)

    Rx = np.array([[1.0, 0.0, 0.0], [0.0, cx, -sx], [0.0, sx, cx]], dtype=np.float64)
    Ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float64)
    Rz = np.array([[cz, -sz, 0.0], [sz, cz, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
    return Rz @ Ry @ Rx


def rotation_matrix_to_quat_xyzw(R: np.ndarray) -> List[float]:
    """Convert proper 3x3 rotation matrix (det=+1) to glTF quaternion [x, y, z, w]."""
    tr = float(R[0, 0] + R[1, 1] + R[2, 2])
    if tr > 0.0:
        s = math.sqrt(tr + 1.0) * 2.0
        w = 0.25 * s
        x = (R[2, 1] - R[1, 2]) / s
        y = (R[0, 2] - R[2, 0]) / s
        z = (R[1, 0] - R[0, 1]) / s
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2.0
        w = (R[2, 1] - R[1, 2]) / s
        x = 0.25 * s
        y = (R[0, 1] + R[1, 0]) / s
        z = (R[0, 2] + R[2, 0]) / s
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2.0
        w = (R[0, 2] - R[2, 0]) / s
        x = (R[0, 1] + R[1, 0]) / s
        y = 0.25 * s
        z = (R[1, 2] + R[2, 1]) / s
    else:
        s = math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2.0
        w = (R[1, 0] - R[0, 1]) / s
        x = (R[0, 2] + R[2, 0]) / s
        y = (R[1, 2] + R[2, 1]) / s
        z = 0.25 * s
    norm = math.sqrt(x * x + y * y + z * z + w * w) or 1.0
    return [float(x / norm), float(y / norm), float(z / norm), float(w / norm)]


# ---------------------------------------------------------------------------
# Pure-Python 2D Ear-Clipping Triangulator (Handles Concave Stars, Hearts, Scallops)
# ---------------------------------------------------------------------------

def _dedup_polygon_2d(pts: Sequence[Vec2], tol: float = 1e-8) -> Tuple[List[Vec2], List[int]]:
    """Remove consecutive duplicate points and closing wrap duplicate, preserving original indices."""
    clean: List[Vec2] = []
    orig_indices: List[int] = []
    tol_sq = tol * tol
    for idx, (x, y) in enumerate(pts):
        fx, fy = float(x), float(y)
        if clean:
            dx = fx - clean[-1][0]
            dy = fy - clean[-1][1]
            if dx * dx + dy * dy <= tol_sq:
                continue
        clean.append((fx, fy))
        orig_indices.append(idx)
    while len(clean) > 2:
        dx = clean[0][0] - clean[-1][0]
        dy = clean[0][1] - clean[-1][1]
        if dx * dx + dy * dy <= tol_sq:
            clean.pop()
            orig_indices.pop()
        else:
            break
    return clean, orig_indices


def _signed_area_2d(pts: Sequence[Vec2]) -> float:
    n = len(pts)
    area = 0.0
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area += x0 * y1 - x1 * y0
    return 0.5 * area


def _cross2(a: Vec2, b: Vec2, c: Vec2) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _point_in_triangle_2d(p: Vec2, a: Vec2, b: Vec2, c: Vec2, eps: float = 1e-9) -> bool:
    c1 = _cross2(a, b, p)
    c2 = _cross2(b, c, p)
    c3 = _cross2(c, a, p)
    return c1 >= -eps and c2 >= -eps and c3 >= -eps


def triangulate_2d(pts: Sequence[Vec2]) -> List[Tuple[int, int, int]]:
    """Triangulate any simple 2D polygon (convex or concave) via ear clipping.

    Returns CCW triangle index tuples referencing `pts`.
    """
    clean, orig_idx = _dedup_polygon_2d(pts)
    n = len(clean)
    if n < 3:
        return []
    if n == 3:
        if _signed_area_2d(clean) >= 0.0:
            return [(orig_idx[0], orig_idx[1], orig_idx[2])]
        return [(orig_idx[0], orig_idx[2], orig_idx[1])]

    # Ensure CCW order for ear-clipping
    if _signed_area_2d(clean) < 0.0:
        clean = list(reversed(clean))
        orig_idx = list(reversed(orig_idx))

    # Strip strictly collinear vertices along flat runs to stabilize ear clipping
    filtered_pts: List[Vec2] = []
    filtered_orig: List[int] = []
    m = len(clean)
    for i in range(m):
        a = clean[(i - 1) % m]
        b = clean[i]
        c = clean[(i + 1) % m]
        ab = math.hypot(b[0] - a[0], b[1] - a[1])
        bc = math.hypot(c[0] - b[0], c[1] - b[1])
        if ab > 1e-10 and bc > 1e-10:
            sin_ang = abs(_cross2(a, b, c)) / (ab * bc)
            dot_ab_bc = (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])
            if sin_ang < 1e-7 and dot_ab_bc > 0.0:
                continue
        filtered_pts.append(b)
        filtered_orig.append(orig_idx[i])

    if len(filtered_pts) >= 3:
        work_pts = filtered_pts
        work_orig = filtered_orig
    else:
        work_pts = clean
        work_orig = orig_idx

    rem = list(range(len(work_pts)))
    tris: List[Tuple[int, int, int]] = []
    guard = 0
    max_iters = len(rem) * len(rem) + 16

    while len(rem) > 3 and guard < max_iters:
        guard += 1
        ear_found = False
        rlen = len(rem)
        for idx_pos in range(rlen):
            i_prev = rem[(idx_pos - 1) % rlen]
            i_curr = rem[idx_pos]
            i_next = rem[(idx_pos + 1) % rlen]
            a, b, c = work_pts[i_prev], work_pts[i_curr], work_pts[i_next]
            if _cross2(a, b, c) <= 1e-11:
                continue

            contains_other = False
            for j_pos in range(rlen):
                j = rem[j_pos]
                if j == i_prev or j == i_curr or j == i_next:
                    continue
                if _point_in_triangle_2d(work_pts[j], a, b, c):
                    contains_other = True
                    break

            if not contains_other:
                tris.append((work_orig[i_prev], work_orig[i_curr], work_orig[i_next]))
                rem.pop(idx_pos)
                ear_found = True
                break

        if not ear_found:
            # Fallback: pick convex ear with largest positive area to prevent stall on near-degenerate polygons
            best_pos = -1
            best_area = -1.0
            for idx_pos in range(rlen):
                i_prev = rem[(idx_pos - 1) % rlen]
                i_curr = rem[idx_pos]
                i_next = rem[(idx_pos + 1) % rlen]
                area = _cross2(work_pts[i_prev], work_pts[i_curr], work_pts[i_next])
                if area > best_area:
                    best_area = area
                    best_pos = idx_pos
            if best_pos >= 0 and best_area > 0.0:
                i_prev = rem[(best_pos - 1) % rlen]
                i_curr = rem[best_pos]
                i_next = rem[(best_pos + 1) % rlen]
                tris.append((work_orig[i_prev], work_orig[i_curr], work_orig[i_next]))
                rem.pop(best_pos)
            else:
                break

    if len(rem) == 3:
        i0, i1, i2 = rem[0], rem[1], rem[2]
        if _cross2(work_pts[i0], work_pts[i1], work_pts[i2]) >= 0.0:
            tris.append((work_orig[i0], work_orig[i1], work_orig[i2]))
        else:
            tris.append((work_orig[i0], work_orig[i2], work_orig[i1]))

    return tris


# ---------------------------------------------------------------------------
# Primitive Builders (Local Blender Z-Up Frame)
# ---------------------------------------------------------------------------

def _normalize_rows(arr: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    norms = np.where(norms > 1e-12, norms, 1.0)
    return arr / norms


def _build_box(size: Vec3) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    hx, hy, hz = float(size[0]) * 0.5, float(size[1]) * 0.5, float(size[2]) * 0.5
    faces = [
        # (4 corners CCW viewed from outside), normal
        ([(+hx, -hy, -hz), (+hx, +hy, -hz), (+hx, +hy, +hz), (+hx, -hy, +hz)], (1.0, 0.0, 0.0)),
        ([(-hx, +hy, -hz), (-hx, -hy, -hz), (-hx, -hy, +hz), (-hx, +hy, +hz)], (-1.0, 0.0, 0.0)),
        ([(+hx, +hy, -hz), (-hx, +hy, -hz), (-hx, +hy, +hz), (+hx, +hy, +hz)], (0.0, 1.0, 0.0)),
        ([(-hx, -hy, -hz), (+hx, -hy, -hz), (+hx, -hy, +hz), (-hx, -hy, +hz)], (0.0, -1.0, 0.0)),
        ([(-hx, -hy, +hz), (+hx, -hy, +hz), (+hx, +hy, +hz), (-hx, +hy, +hz)], (0.0, 0.0, 1.0)),
        ([(-hx, +hy, -hz), (+hx, +hy, -hz), (+hx, -hy, -hz), (-hx, -hy, -hz)], (0.0, 0.0, -1.0)),
    ]
    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    face_uv = [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)]
    for corners, norm in faces:
        base = len(positions)
        for k, pt in enumerate(corners):
            positions.append(pt)
            normals.append(norm)
            uvs.append(face_uv[k])
        indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        True,  # allow triplanar box UV remapping
    )


def _build_rounded_box(size: Vec3, radius: float, segments: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    sx, sy, sz = float(size[0]), float(size[1]), float(size[2])
    r = min(float(radius), sx * 0.48, sy * 0.48, sz * 0.48)
    if r <= 1e-6:
        return _build_box(size)

    segs = max(2, min(int(segments), 12))
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    ix, iy, iz = max(0.0, hx - r), max(0.0, hy - r), max(0.0, hz - r)

    # 1D bevel profile across a face: segs steps on [-1,-0.5], 1 span on [-0.5,+0.5], segs steps on [+0.5,+1]
    def axis_samples(c: float) -> List[Tuple[float, float]]:
        samples: List[Tuple[float, float]] = []
        for k in range(segs):
            t = 1.0 - (k / segs)  # 1 -> >0
            samples.append((-c, -math.tan(t * math.pi * 0.25)))
        samples.append((-c, 0.0))
        samples.append((+c, 0.0))
        for k in range(1, segs + 1):
            t = k / segs
            samples.append((+c, math.tan(t * math.pi * 0.25)))
        return samples

    xs = axis_samples(ix)
    ys = axis_samples(iy)
    zs = axis_samples(iz)
    nx_count = len(xs)

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    # 6 faces parameterized by (u_axis, v_axis, fixed_axis_sign_and_core)
    # Using tangent axes (u_dir, v_dir) such that cross(u_dir, v_dir) points OUTWARD!
    face_defs = [
        # +X: u=+Y, v=+Z -> (+Y)x(+Z) = +X
        ("y", "z", +1.0, ix, +1.0),
        # -X: u=-Y, v=+Z -> (-Y)x(+Z) = -X
        ("y", "z", -1.0, -ix, -1.0),
        # +Y: u=-X, v=+Z -> (-X)x(+Z) = +Y
        ("x", "z", -1.0, iy, +1.0),
        # -Y: u=+X, v=+Z -> (+X)x(+Z) = -Y
        ("x", "z", +1.0, -iy, -1.0),
        # +Z: u=+X, v=+Y -> (+X)x(+Y) = +Z
        ("x", "y", +1.0, iz, +1.0),
        # -Z: u=+X, v=-Y -> (+X)x(-Y) = -Z
        ("x", "y", +1.0, -iz, -1.0),
    ]

    axis_map = {"x": xs, "y": ys, "z": zs}

    for u_ax, v_ax, u_sign, w_core, w_off in face_defs:
        u_list = axis_map[u_ax] if u_sign > 0 else list(reversed(axis_map[u_ax]))
        v_list = axis_map[v_ax]
        if u_ax == "x" and v_ax == "y" and w_off < 0:
            v_list = list(reversed(v_list))

        nu = len(u_list)
        nv = len(v_list)
        base = len(positions)

        for iv, (vc, vo) in enumerate(v_list):
            for iu, (uc, uo) in enumerate(u_list):
                if u_ax == "y" and v_ax == "z":
                    cx, cy, cz = w_core, uc, vc
                    ox, oy, oz = w_off, uo, vo
                elif u_ax == "x" and v_ax == "z":
                    cx, cy, cz = uc, w_core, vc
                    ox, oy, oz = uo, w_off, vo
                else:
                    cx, cy, cz = uc, vc, w_core
                    ox, oy, oz = uo, vo, w_off

                olen = math.sqrt(ox * ox + oy * oy + oz * oz)
                nx, ny, nz = ox / olen, oy / olen, oz / olen
                positions.append((cx + r * nx, cy + r * ny, cz + r * nz))
                normals.append((nx, ny, nz))
                uvs.append((iu / (nu - 1), 1.0 - iv / (nv - 1)))

        for iv in range(nv - 1):
            for iu in range(nu - 1):
                a = base + iv * nu + iu
                b = base + iv * nu + (iu + 1)
                c = base + (iv + 1) * nu + (iu + 1)
                d = base + (iv + 1) * nu + iu
                indices.extend([a, b, c, a, c, d])

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        True,
    )


def _build_wedge(size: Vec3) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Right-triangular ramp wedge centered at (0,0,0), slope rising from -Y (low) to +Y (high)."""
    hx, hy, hz = float(size[0]) * 0.5, float(size[1]) * 0.5, float(size[2]) * 0.5
    # 5 faces: bottom (-Z), back (+Y), sloped top, left (-X triangle), right (+X triangle)
    slope_len = math.hypot(2.0 * hy, 2.0 * hz) or 1.0
    sn_y = -(2.0 * hz) / slope_len
    sn_z = (2.0 * hy) / slope_len

    quads = [
        ([(-hx, +hy, -hz), (+hx, +hy, -hz), (+hx, -hy, -hz), (-hx, -hy, -hz)], (0.0, 0.0, -1.0)),
        ([(+hx, +hy, -hz), (-hx, +hy, -hz), (-hx, +hy, +hz), (+hx, +hy, +hz)], (0.0, 1.0, 0.0)),
        ([(-hx, -hy, -hz), (+hx, -hy, -hz), (+hx, +hy, +hz), (-hx, +hy, +hz)], (0.0, sn_y, sn_z)),
    ]
    tris = [
        ([(-hx, +hy, -hz), (-hx, -hy, -hz), (-hx, +hy, +hz)], (-1.0, 0.0, 0.0)),
        ([(+hx, -hy, -hz), (+hx, +hy, -hz), (+hx, +hy, +hz)], (1.0, 0.0, 0.0)),
    ]
    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    for corners, norm in quads:
        base = len(positions)
        for k, pt in enumerate(corners):
            positions.append(pt)
            normals.append(norm)
            uvs.append([(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)][k])
        indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    for corners, norm in tris:
        base = len(positions)
        for k, pt in enumerate(corners):
            positions.append(pt)
            normals.append(norm)
            uvs.append([(0.0, 1.0), (1.0, 1.0), (0.5, 0.0)][k])
        indices.extend([base, base + 1, base + 2])

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        True,
    )


def _build_cylinder(
    radius: float,
    radius_top: Optional[float],
    height: float,
    segments: int,
    open_ends: bool = False,
    smooth: bool = True,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    rb = max(0.0, float(radius))
    rt = rb if radius_top is None else max(0.0, float(radius_top))
    h = float(height)
    segs = max(6, int(segments))
    hz = h * 0.5

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    # Side slope normal calculation
    dr = rb - rt
    slant = math.hypot(h, dr) or 1.0
    nr = h / slant
    nz = dr / slant

    if smooth and rt > 1e-6 and rb > 1e-6:
        # Smooth continuous side grid with duplicate UV seam at i == segs
        base = len(positions)
        for i in range(segs + 1):
            theta = (2.0 * math.pi * i) / segs
            ct, st = math.cos(theta), math.sin(theta)
            nx, ny = nr * ct, nr * st
            u = i / segs
            positions.append((rb * ct, rb * st, -hz))
            normals.append((nx, ny, nz))
            uvs.append((u, 1.0))
            positions.append((rt * ct, rt * st, +hz))
            normals.append((nx, ny, nz))
            uvs.append((u, 0.0))
        for i in range(segs):
            b0 = base + 2 * i
            t0 = b0 + 1
            b1 = b0 + 2
            t1 = b0 + 3
            indices.extend([b0, b1, t1, b0, t1, t0])
    else:
        # Faceted or cone (split edges cleanly)
        for i in range(segs):
            th0 = (2.0 * math.pi * i) / segs
            th1 = (2.0 * math.pi * (i + 1)) / segs
            th_mid = 0.5 * (th0 + th1)
            c0, s0 = math.cos(th0), math.sin(th0)
            c1, s1 = math.cos(th1), math.sin(th1)
            u0, u1 = i / segs, (i + 1) / segs

            if smooth:
                n0 = (nr * c0, nr * s0, nz)
                n1 = (nr * c1, nr * s1, nz)
                nm = (nr * math.cos(th_mid), nr * math.sin(th_mid), nz)
            else:
                nm = (nr * math.cos(th_mid), nr * math.sin(th_mid), nz)
                n0 = nm
                n1 = nm

            if rt <= 1e-6:
                base = len(positions)
                positions.extend([(rb * c0, rb * s0, -hz), (rb * c1, rb * s1, -hz), (0.0, 0.0, +hz)])
                normals.extend([n0, n1, nm])
                uvs.extend([(u0, 1.0), (u1, 1.0), (0.5 * (u0 + u1), 0.0)])
                indices.extend([base, base + 1, base + 2])
            elif rb <= 1e-6:
                base = len(positions)
                positions.extend([(0.0, 0.0, -hz), (rt * c1, rt * s1, +hz), (rt * c0, rt * s0, +hz)])
                normals.extend([nm, n1, n0])
                uvs.extend([(0.5 * (u0 + u1), 1.0), (u1, 0.0), (u0, 0.0)])
                indices.extend([base, base + 1, base + 2])
            else:
                base = len(positions)
                positions.extend([
                    (rb * c0, rb * s0, -hz),
                    (rb * c1, rb * s1, -hz),
                    (rt * c1, rt * s1, +hz),
                    (rt * c0, rt * s0, +hz),
                ])
                normals.extend([n0, n1, n1, n0])
                uvs.extend([(u0, 1.0), (u1, 1.0), (u1, 0.0), (u0, 0.0)])
                indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    if not open_ends:
        # Top cap (+Z)
        if rt > 1e-6:
            c_idx = len(positions)
            positions.append((0.0, 0.0, +hz))
            normals.append((0.0, 0.0, 1.0))
            uvs.append((0.5, 0.5))
            ring_start = len(positions)
            for i in range(segs):
                th = (2.0 * math.pi * i) / segs
                ct, st = math.cos(th), math.sin(th)
                positions.append((rt * ct, rt * st, +hz))
                normals.append((0.0, 0.0, 1.0))
                uvs.append((0.5 + 0.5 * ct, 0.5 - 0.5 * st))
            for i in range(segs):
                indices.extend([c_idx, ring_start + i, ring_start + ((i + 1) % segs)])

        # Bottom cap (-Z)
        if rb > 1e-6:
            c_idx = len(positions)
            positions.append((0.0, 0.0, -hz))
            normals.append((0.0, 0.0, -1.0))
            uvs.append((0.5, 0.5))
            ring_start = len(positions)
            for i in range(segs):
                th = (2.0 * math.pi * i) / segs
                ct, st = math.cos(th), math.sin(th)
                positions.append((rb * ct, rb * st, -hz))
                normals.append((0.0, 0.0, -1.0))
                uvs.append((0.5 + 0.5 * ct, 0.5 + 0.5 * st))
            for i in range(segs):
                indices.extend([c_idx, ring_start + ((i + 1) % segs), ring_start + i])

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        False,
    )


def _build_sphere(radius: float, segments: int, rings: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    r = float(radius)
    segs = max(8, int(segments))
    rgs = max(6, int(rings))

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    for k in range(rgs + 1):
        phi = -0.5 * math.pi + math.pi * (k / rgs)
        cp, sp = math.cos(phi), math.sin(phi)
        v = 1.0 - (k / rgs)
        for i in range(segs + 1):
            theta = (2.0 * math.pi * i) / segs
            ct, st = math.cos(theta), math.sin(theta)
            nx, ny, nz = cp * ct, cp * st, sp
            positions.append((r * nx, r * ny, r * nz))
            normals.append((nx, ny, nz))
            uvs.append((i / segs, v))

    stride = segs + 1
    for k in range(rgs):
        for i in range(segs):
            a = k * stride + i
            b = k * stride + (i + 1)
            c = (k + 1) * stride + (i + 1)
            d = (k + 1) * stride + i
            if k > 0:
                indices.extend([a, b, c])
            if k < rgs - 1:
                indices.extend([a, c, d])

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        False,
    )


def _build_dome(
    radius: float,
    height: Optional[float],
    segments: int,
    rings: int,
    closed: bool = True,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Upper hemisphere dome with flat circular base at local z = 0 (z in [0, h])."""
    r = float(radius)
    h = r if height is None else float(height)
    segs = max(8, int(segments))
    rgs = max(4, int(rings))

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    for k in range(rgs + 1):
        phi = 0.5 * math.pi * (k / rgs)
        cp, sp = math.cos(phi), math.sin(phi)
        v = 1.0 - (k / rgs)
        for i in range(segs + 1):
            theta = (2.0 * math.pi * i) / segs
            ct, st = math.cos(theta), math.sin(theta)
            px, py, pz = r * cp * ct, r * cp * st, h * sp
            # Gradient normal of ellipsoid (x/r)^2 + (y/r)^2 + (z/h)^2 = 1
            gx = (cp * ct) / r
            gy = (cp * st) / r
            gz = sp / max(h, 1e-6)
            glen = math.sqrt(gx * gx + gy * gy + gz * gz) or 1.0
            positions.append((px, py, pz))
            normals.append((gx / glen, gy / glen, gz / glen))
            uvs.append((i / segs, v))

    stride = segs + 1
    for k in range(rgs):
        for i in range(segs):
            a = k * stride + i
            b = k * stride + (i + 1)
            c = (k + 1) * stride + (i + 1)
            d = (k + 1) * stride + i
            indices.extend([a, b, c])
            if k < rgs - 1:
                indices.extend([a, c, d])

    if closed:
        c_idx = len(positions)
        positions.append((0.0, 0.0, 0.0))
        normals.append((0.0, 0.0, -1.0))
        uvs.append((0.5, 0.5))
        ring_start = len(positions)
        for i in range(segs):
            th = (2.0 * math.pi * i) / segs
            ct, st = math.cos(th), math.sin(th)
            positions.append((r * ct, r * st, 0.0))
            normals.append((0.0, 0.0, -1.0))
            uvs.append((0.5 + 0.5 * ct, 0.5 + 0.5 * st))
        for i in range(segs):
            indices.extend([c_idx, ring_start + ((i + 1) % segs), ring_start + i])

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        False,
    )


def _build_torus(
    major_radius: float,
    minor_radius: float,
    major_segments: int,
    minor_segments: int,
    arc_deg: float = 360.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    R = float(major_radius)
    r = float(minor_radius)
    M = max(8, int(major_segments))
    N = max(6, int(minor_segments))
    arc = math.radians(float(arc_deg))
    is_closed = abs(float(arc_deg) - 360.0) < 1e-3

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    for i in range(M + 1):
        u_frac = i / M
        u = arc * u_frac
        cu, su = math.cos(u), math.sin(u)
        for j in range(N + 1):
            v_frac = j / N
            v = 2.0 * math.pi * v_frac
            cv, sv = math.cos(v), math.sin(v)
            ring_r = R + r * cv
            px, py, pz = ring_r * cu, ring_r * su, r * sv
            nx, ny, nz = cv * cu, cv * su, sv
            positions.append((px, py, pz))
            normals.append((nx, ny, nz))
            uvs.append((u_frac, v_frac))

    stride = N + 1
    for i in range(M):
        for j in range(N):
            a = i * stride + j
            b = (i + 1) * stride + j
            c = (i + 1) * stride + (j + 1)
            d = i * stride + (j + 1)
            indices.extend([a, b, c, a, c, d])

    if not is_closed:
        # Cap start (u=0, normal -Y tangent = (0,-1,0)) and end (u=arc, normal +T)
        for end_u, sign in ((0.0, -1.0), (arc, +1.0)):
            cu, su = math.cos(end_u), math.sin(end_u)
            tx, ty = -su * sign, cu * sign
            c_idx = len(positions)
            positions.append((R * cu, R * su, 0.0))
            normals.append((tx, ty, 0.0))
            uvs.append((0.5, 0.5))
            ring_start = len(positions)
            for j in range(N):
                v = (2.0 * math.pi * j) / N
                cv, sv = math.cos(v), math.sin(v)
                ring_r = R + r * cv
                positions.append((ring_r * cu, ring_r * su, r * sv))
                normals.append((tx, ty, 0.0))
                uvs.append((0.5 + 0.5 * cv, 0.5 + 0.5 * sv))
            for j in range(N):
                j1 = (j + 1) % N
                if sign < 0:
                    indices.extend([c_idx, ring_start + j, ring_start + j1])
                else:
                    indices.extend([c_idx, ring_start + j1, ring_start + j])

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        False,
    )


def _build_prism_poly(
    points: Sequence[Vec2],
    depth: float,
    smooth_walls: bool = False,
    axis: str = "Z",
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Extrude 2D polygon in local XY along `axis` ('Z', 'Y', or 'X') centered at 0."""
    clean, _ = _dedup_polygon_2d(points, tol=1e-7)
    if len(clean) < 3:
        return _build_box((0.1, 0.1, depth))

    if _signed_area_2d(clean) < 0.0:
        clean = list(reversed(clean))

    cap_tris = triangulate_2d(clean)
    hz = float(depth) * 0.5

    xs = [p[0] for p in clean]
    ys = [p[1] for p in clean]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)
    dx = max(xmax - xmin, 1e-6)
    dy = max(ymax - ymin, 1e-6)

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    # Top cap (+Z)
    top_base = len(positions)
    for x, y in clean:
        positions.append((x, y, +hz))
        normals.append((0.0, 0.0, 1.0))
        uvs.append(((x - xmin) / dx, (ymax - y) / dy))
    for i0, i1, i2 in cap_tris:
        indices.extend([top_base + i0, top_base + i1, top_base + i2])

    # Bottom cap (-Z)
    bot_base = len(positions)
    for x, y in clean:
        positions.append((x, y, -hz))
        normals.append((0.0, 0.0, -1.0))
        uvs.append(((xmax - x) / dx, (ymax - y) / dy))
    for i0, i1, i2 in cap_tris:
        indices.extend([bot_base + i0, bot_base + i2, bot_base + i1])

    # Side walls (CCW polygon -> outward normal of edge p_i -> p_j is (+edy, -edx, 0))
    n = len(clean)
    edge_norms: List[Tuple[float, float]] = []
    edge_lens: List[float] = []
    for i in range(n):
        p0 = clean[i]
        p1 = clean[(i + 1) % n]
        edx = p1[0] - p0[0]
        edy = p1[1] - p0[1]
        elen = math.hypot(edx, edy) or 1.0
        edge_norms.append((edy / elen, -edx / elen))
        edge_lens.append(elen)

    perim = max(sum(edge_lens), 1e-6)
    cum_len = 0.0
    cos_sharp = math.cos(math.radians(35.0))

    for i in range(n):
        p0 = clean[i]
        p1 = clean[(i + 1) % n]
        enx, eny = edge_norms[i]
        prev_nx, prev_ny = edge_norms[(i - 1) % n]
        next_nx, next_ny = edge_norms[(i + 1) % n]

        if smooth_walls and (enx * prev_nx + eny * prev_ny) >= cos_sharp:
            sx0, sy0 = enx + prev_nx, eny + prev_ny
            slen0 = math.hypot(sx0, sy0) or 1.0
            n_start = (sx0 / slen0, sy0 / slen0, 0.0)
        else:
            n_start = (enx, eny, 0.0)

        if smooth_walls and (enx * next_nx + eny * next_ny) >= cos_sharp:
            sx1, sy1 = enx + next_nx, eny + next_ny
            slen1 = math.hypot(sx1, sy1) or 1.0
            n_end = (sx1 / slen1, sy1 / slen1, 0.0)
        else:
            n_end = (enx, eny, 0.0)

        u0 = cum_len / perim
        cum_len += edge_lens[i]
        u1 = cum_len / perim

        base = len(positions)
        positions.extend([
            (p0[0], p0[1], -hz),
            (p1[0], p1[1], -hz),
            (p1[0], p1[1], +hz),
            (p0[0], p0[1], +hz),
        ])
        normals.extend([n_start, n_end, n_end, n_start])
        uvs.extend([(u0, 1.0), (u1, 1.0), (u1, 0.0), (u0, 0.0)])
        indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    pos_arr = np.asarray(positions, dtype=np.float32)
    norm_arr = np.asarray(normals, dtype=np.float32)
    ax = str(axis).upper()
    if ax == "Y":
        # (x_2d, y_2d, z_ext) -> (x_2d, -z_ext, y_2d)  [det = +1]
        pos_arr = pos_arr[:, [0, 2, 1]].copy()
        pos_arr[:, 1] = -pos_arr[:, 1]
        norm_arr = norm_arr[:, [0, 2, 1]].copy()
        norm_arr[:, 1] = -norm_arr[:, 1]
    elif ax == "X":
        # (x_2d, y_2d, z_ext) -> (z_ext, x_2d, y_2d)  [det = +1]
        pos_arr = pos_arr[:, [2, 0, 1]].copy()
        norm_arr = norm_arr[:, [2, 0, 1]].copy()

    return (
        pos_arr,
        norm_arr,
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        True,
    )


def _rodrigues_rotate(vec: np.ndarray, axis: np.ndarray, cos_a: float, sin_a: float) -> np.ndarray:
    """Rotate `vec` around unit `axis` by angle with given cos and sin."""
    return vec * cos_a + np.cross(axis, vec) * sin_a + axis * np.dot(axis, vec) * (1.0 - cos_a)


def _build_tube_curve(
    points: Sequence[Vec3],
    radius: float,
    radius_end: Optional[float] = None,
    segments: int = 10,
    closed: bool = False,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Sweep a circular cross-section along 3D polyline using Parallel Transport frames."""
    clean_pts: List[np.ndarray] = []
    for pt in points:
        arr = np.asarray(pt, dtype=np.float64)
        if clean_pts and np.linalg.norm(arr - clean_pts[-1]) < 1e-7:
            continue
        clean_pts.append(arr)

    if len(clean_pts) < 2:
        return _build_cylinder(radius, radius_end, max(radius * 2.0, 0.05), segments)

    segs = max(6, int(segments))
    r0 = float(radius)
    r1 = r0 if radius_end is None else float(radius_end)

    n_pts = len(clean_pts)
    arc_dists = [0.0]
    for i in range(1, n_pts):
        arc_dists.append(arc_dists[-1] + float(np.linalg.norm(clean_pts[i] - clean_pts[i - 1])))
    total_len = max(arc_dists[-1], 1e-6)

    # Compute smooth station tangents
    tangents: List[np.ndarray] = []
    for i in range(n_pts):
        if closed:
            t = clean_pts[(i + 1) % n_pts] - clean_pts[(i - 1) % n_pts]
        elif i == 0:
            t = clean_pts[1] - clean_pts[0]
        elif i == n_pts - 1:
            t = clean_pts[-1] - clean_pts[-2]
        else:
            d0 = clean_pts[i] - clean_pts[i - 1]
            d1 = clean_pts[i + 1] - clean_pts[i]
            n0 = np.linalg.norm(d0)
            n1 = np.linalg.norm(d1)
            t = (d0 / (n0 or 1.0)) + (d1 / (n1 or 1.0))
            if np.linalg.norm(t) < 1e-8:
                t = d1
        t_len = float(np.linalg.norm(t))
        tangents.append(t / (t_len if t_len > 1e-12 else 1.0))

    # Parallel Transport (Bishop) frames
    t0 = tangents[0]
    up = np.array([0.0, 0.0, 1.0]) if abs(t0[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    b0 = np.cross(t0, up)
    b0 = b0 / (np.linalg.norm(b0) or 1.0)
    n0 = np.cross(b0, t0)
    frames: List[Tuple[np.ndarray, np.ndarray, np.ndarray]] = [(n0, b0, t0)]

    for i in range(1, n_pts):
        prev_n, _, prev_t = frames[-1]
        cur_t = tangents[i]
        cross_t = np.cross(prev_t, cur_t)
        sin_a = float(np.linalg.norm(cross_t))
        cos_a = float(np.clip(np.dot(prev_t, cur_t), -1.0, 1.0))
        if sin_a > 1e-7:
            axis = cross_t / sin_a
            cur_n = _rodrigues_rotate(prev_n, axis, cos_a, sin_a)
        elif cos_a < -0.9999:
            cur_n = -prev_n
        else:
            cur_n = prev_n.copy()
        # Re-orthogonalize
        cur_n = cur_n - np.dot(cur_n, cur_t) * cur_t
        cur_n = cur_n / (np.linalg.norm(cur_n) or 1.0)
        cur_b = np.cross(cur_t, cur_n)
        frames.append((cur_n, cur_b, cur_t))

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    station_count = n_pts + (1 if closed else 0)
    for si in range(station_count):
        pi = si % n_pts
        pos_c = clean_pts[pi]
        N, B, _ = frames[pi]
        u_frac = 1.0 if (closed and si == n_pts) else (arc_dists[pi] / total_len)
        rad = max(1e-5, r0 + (r1 - r0) * u_frac)
        for j in range(segs + 1):
            v_frac = j / segs
            ang = 2.0 * math.pi * v_frac
            dir_vec = math.cos(ang) * N + math.sin(ang) * B
            p = pos_c + rad * dir_vec
            positions.append((float(p[0]), float(p[1]), float(p[2])))
            normals.append((float(dir_vec[0]), float(dir_vec[1]), float(dir_vec[2])))
            uvs.append((u_frac, v_frac))

    stride = segs + 1
    for i in range(station_count - 1):
        for j in range(segs):
            a = i * stride + j
            b = (i + 1) * stride + j
            c = (i + 1) * stride + (j + 1)
            d = i * stride + (j + 1)
            # Outward CCW verified via (-sin*N + cos*B) x T = +(cos*N + sin*B)
            indices.extend([a, c, b, a, d, c])

    if not closed:
        # Start cap (-T0) and End cap (+T_last)
        for is_end in (False, True):
            pi = n_pts - 1 if is_end else 0
            pos_c = clean_pts[pi]
            N, B, T = frames[pi]
            rad = max(1e-5, r1 if is_end else r0)
            cap_n = T if is_end else -T
            c_idx = len(positions)
            positions.append((float(pos_c[0]), float(pos_c[1]), float(pos_c[2])))
            normals.append((float(cap_n[0]), float(cap_n[1]), float(cap_n[2])))
            uvs.append((0.5, 0.5))
            ring_start = len(positions)
            for j in range(segs):
                ang = (2.0 * math.pi * j) / segs
                ca, sa = math.cos(ang), math.sin(ang)
                p = pos_c + rad * (ca * N + sa * B)
                positions.append((float(p[0]), float(p[1]), float(p[2])))
                normals.append((float(cap_n[0]), float(cap_n[1]), float(cap_n[2])))
                uvs.append((0.5 + 0.5 * ca, 0.5 + 0.5 * sa))
            for j in range(segs):
                j1 = (j + 1) % segs
                if is_end:
                    indices.extend([c_idx, ring_start + j, ring_start + j1])
                else:
                    indices.extend([c_idx, ring_start + j1, ring_start + j])

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        False,
    )


# ---------------------------------------------------------------------------
# UV Projection Engine (glTF 2.0 Top-to-Bottom Convention)
# ---------------------------------------------------------------------------

def _apply_uv_projection(
    pos: np.ndarray,
    norm: np.ndarray,
    uv_raw: np.ndarray,
    uv_mode: str,
    uv_scale: Vec2,
    supports_box_uv: bool,
) -> np.ndarray:
    """Compute final (N, 2) float32 UVs per glTF 2.0 (v=0 top, v=1 bottom)."""
    su, sv = float(uv_scale[0]), float(uv_scale[1])

    if uv_mode == "box" and not supports_box_uv:
        uv = uv_raw.copy()
        uv[:, 0] *= su
        uv[:, 1] *= sv
        return uv.astype(np.float32)

    pmin = pos.min(axis=0)
    pmax = pos.max(axis=0)
    span = np.maximum(pmax - pmin, 1e-6)

    n = len(pos)
    uv = np.zeros((n, 2), dtype=np.float32)

    if uv_mode in ("box", "tile"):
        # Metric triplanar projection based on dominant normal axis
        ax = np.abs(norm[:, 0])
        ay = np.abs(norm[:, 1])
        az = np.abs(norm[:, 2])

        dom_x = (ax >= ay) & (ax >= az)
        dom_y = (~dom_x) & (ay >= az)
        dom_z = ~(dom_x | dom_y)

        # +/-X faces: horizontal along Y, vertical along Z
        nx_pos = dom_x & (norm[:, 0] >= 0.0)
        nx_neg = dom_x & (norm[:, 0] < 0.0)
        uv[nx_pos, 0] = (pos[nx_pos, 1] - pmin[1]) * su
        uv[nx_neg, 0] = (pmax[1] - pos[nx_neg, 1]) * su
        uv[dom_x, 1] = (pmax[2] - pos[dom_x, 2]) * sv

        # +/-Y faces: horizontal along X, vertical along Z
        ny_neg = dom_y & (norm[:, 1] <= 0.0)
        ny_pos = dom_y & (norm[:, 1] > 0.0)
        uv[ny_neg, 0] = (pos[ny_neg, 0] - pmin[0]) * su
        uv[ny_pos, 0] = (pmax[0] - pos[ny_pos, 0]) * su
        uv[dom_y, 1] = (pmax[2] - pos[dom_y, 2]) * sv

        # +/-Z faces: horizontal along X, vertical along Y
        uv[dom_z, 0] = (pos[dom_z, 0] - pmin[0]) * su
        uv[dom_z, 1] = (pmax[1] - pos[dom_z, 1]) * sv
        return uv

    if uv_mode == "fit_front":
        # Defined in local frame BEFORE rot_deg:
        # Local -Y face maps local -X..+X -> u=0..1, local +Z..-Z -> v_gltf=0..1.
        # Back +Y face reverses u so freestanding signs aren't mirrored.
        ax = np.abs(norm[:, 0])
        ay = np.abs(norm[:, 1])
        az = np.abs(norm[:, 2])
        dom_x = (ax > ay) & (ax >= az)
        dom_z = (az > ay) & (az > ax)
        dom_y = ~(dom_x | dom_z)

        ny_pos = dom_y & (norm[:, 1] > 0.0)
        ny_neg = dom_y & (norm[:, 1] <= 0.0)
        uv[ny_neg, 0] = (pos[ny_neg, 0] - pmin[0]) / span[0]
        uv[ny_pos, 0] = (pmax[0] - pos[ny_pos, 0]) / span[0]
        uv[dom_y, 1] = (pmax[2] - pos[dom_y, 2]) / span[2]

        nx_pos = dom_x & (norm[:, 0] >= 0.0)
        nx_neg = dom_x & (norm[:, 0] < 0.0)
        uv[nx_pos, 0] = (pos[nx_pos, 1] - pmin[1]) / span[1]
        uv[nx_neg, 0] = (pmax[1] - pos[nx_neg, 1]) / span[1]
        uv[dom_x, 1] = (pmax[2] - pos[dom_x, 2]) / span[2]

        uv[dom_z, 0] = (pos[dom_z, 0] - pmin[0]) / span[0]
        uv[dom_z, 1] = (pmax[1] - pos[dom_z, 1]) / span[1]

        uv[:, 0] *= su
        uv[:, 1] *= sv
        return uv

    if uv_mode == "planar_y":
        ny_pos = norm[:, 1] > 0.0
        uv[~ny_pos, 0] = (pos[~ny_pos, 0] - pmin[0]) * su
        uv[ny_pos, 0] = (pmax[0] - pos[ny_pos, 0]) * su
        uv[:, 1] = (pmax[2] - pos[:, 2]) * sv
        return uv

    if uv_mode == "planar_x":
        nx_neg = norm[:, 0] < 0.0
        uv[~nx_neg, 0] = (pos[~nx_neg, 1] - pmin[1]) * su
        uv[nx_neg, 0] = (pmax[1] - pos[nx_neg, 1]) * su
        uv[:, 1] = (pmax[2] - pos[:, 2]) * sv
        return uv

    if uv_mode == "planar_z":
        uv[:, 0] = (pos[:, 0] - pmin[0]) * su
        uv[:, 1] = (pmax[1] - pos[:, 1]) * sv
        return uv

    if uv_mode == "fit_top":
        uv[:, 0] = ((pos[:, 0] - pmin[0]) / span[0]) * su
        uv[:, 1] = ((pmax[1] - pos[:, 1]) / span[1]) * sv
        return uv

    return uv_raw.astype(np.float32)


# ---------------------------------------------------------------------------
# Public Entry Points
# ---------------------------------------------------------------------------

def build_local_mesh(item: MeshItem, *, convert_to_gltf_yup: bool = False) -> MeshData:
    """Build local indexed triangle mesh for a `MeshItem` with `item.scale` applied.

    Args:
        item: Scene MeshItem specification.
        convert_to_gltf_yup: When True, transforms local positions & normals by the
            det=+1 Blender Z-Up -> glTF Y-Up basis matrix `(x, z, -y)`.
    """
    p = item.params or {}
    k = item.kind

    if k == "box":
        pos, norm, uv_raw, idx, box_uv = _build_box(p.get("size", (1.0, 1.0, 1.0)))
    elif k == "rounded_box":
        pos, norm, uv_raw, idx, box_uv = _build_rounded_box(
            p.get("size", (1.0, 1.0, 1.0)),
            float(p.get("radius", 0.02)),
            int(p.get("segments", 6)),
        )
    elif k == "wedge":
        pos, norm, uv_raw, idx, box_uv = _build_wedge(p.get("size", (1.0, 1.0, 1.0)))
    elif k == "cylinder":
        pos, norm, uv_raw, idx, box_uv = _build_cylinder(
            float(p.get("radius", 0.5)),
            p.get("radius_top"),
            float(p.get("height", 1.0)),
            int(p.get("segments", 24)),
            open_ends=bool(p.get("open_ends", False)),
            smooth=item.smooth,
        )
    elif k == "sphere":
        pos, norm, uv_raw, idx, box_uv = _build_sphere(
            float(p.get("radius", 0.5)),
            int(p.get("segments", 20)),
            int(p.get("rings", 12)),
        )
    elif k == "dome":
        pos, norm, uv_raw, idx, box_uv = _build_dome(
            float(p.get("radius", 0.5)),
            p.get("height"),
            int(p.get("segments", 24)),
            int(p.get("rings", 12)),
            closed=bool(p.get("closed", True)),
        )
    elif k == "torus":
        pos, norm, uv_raw, idx, box_uv = _build_torus(
            float(p.get("major_radius", p.get("major_r", p.get("radius", 0.5)))),
            float(p.get("minor_radius", p.get("minor_r", p.get("tube_radius", 0.1)))),
            int(p.get("major_segments", 24)),
            int(p.get("minor_segments", 12)),
            arc_deg=float(p.get("arc_deg", 360.0)),
        )
    elif k == "prism_poly":
        pts = p.get("points", p.get("points_2d"))
        pos, norm, uv_raw, idx, box_uv = _build_prism_poly(
            pts,
            float(p.get("depth", p.get("height", p.get("thickness", 0.05)))),
            smooth_walls=item.smooth,
            axis=str(p.get("axis", "Z")),
        )
    elif k == "tube_curve":
        pos, norm, uv_raw, idx, box_uv = _build_tube_curve(
            p["points"],
            float(p.get("radius", 0.02)),
            radius_end=p.get("radius_end"),
            segments=int(p.get("segments", 8)),
            closed=bool(p.get("closed", False)),
        )
    else:
        raise ValueError(f"Unsupported MeshItem.kind '{k}' on {item.name}")

    # Apply item.scale in local frame before rotation/translation & metric UV projection
    sx, sy, sz = (float(s) for s in item.scale)
    if abs(sx - 1.0) > 1e-7 or abs(sy - 1.0) > 1e-7 or abs(sz - 1.0) > 1e-7:
        scale_vec = np.array([sx, sy, sz], dtype=np.float64)
        inv_scale = np.array(
            [
                1.0 / sx if abs(sx) > 1e-9 else 1.0,
                1.0 / sy if abs(sy) > 1e-9 else 1.0,
                1.0 / sz if abs(sz) > 1e-9 else 1.0,
            ],
            dtype=np.float64,
        )
        pos = (pos.astype(np.float64) * scale_vec).astype(np.float32)
        norm = _normalize_rows(norm.astype(np.float64) * inv_scale).astype(np.float32)
        if sx * sy * sz < 0.0:
            idx = idx.reshape(-1, 3)[:, [0, 2, 1]].reshape(-1)

    uvs = _apply_uv_projection(pos, norm, uv_raw, item.uv_mode, item.uv_scale, box_uv)

    if convert_to_gltf_yup:
        pos = (pos.astype(np.float64) @ BL_TO_GLTF_MAT.T).astype(np.float32)
        norm = _normalize_rows(norm.astype(np.float64) @ BL_TO_GLTF_MAT.T).astype(np.float32)

    return MeshData(positions=pos, normals=norm, uvs=uvs, indices=idx)


def build_world_mesh(item: MeshItem, *, convert_to_gltf_yup: bool = True) -> MeshData:
    """Build fully transformed world-space mesh (scale -> rot_deg XYZ -> loc -> optional Y-Up)."""
    local = build_local_mesh(item, convert_to_gltf_yup=False)
    R_bl = euler_xyz_to_matrix(item.rot_deg)
    loc_bl = np.asarray(item.loc, dtype=np.float64)

    pos_bl = local.positions.astype(np.float64) @ R_bl.T + loc_bl
    norm_bl = _normalize_rows(local.normals.astype(np.float64) @ R_bl.T)

    if convert_to_gltf_yup:
        pos_out = (pos_bl @ BL_TO_GLTF_MAT.T).astype(np.float32)
        norm_out = _normalize_rows(norm_bl @ BL_TO_GLTF_MAT.T).astype(np.float32)
    else:
        pos_out = pos_bl.astype(np.float32)
        norm_out = norm_bl.astype(np.float32)

    return MeshData(positions=pos_out, normals=norm_out, uvs=local.uvs, indices=local.indices)
