"""
Pure Python + NumPy Mesh & UV Generator for WISH Pastry 3D Storefront (V2 AAA).

Generates watertight, outward-CCW indexed triangle meshes:
  (positions (N,3) float32, normals (N,3) float32, uvs (N,2) float32, indices (M,) uint32)
used by BOTH the universal GLB/OBJ exporter AND the Blender native builder.

Supports 21 primitives:
  box, bevel_box, rounded_box, wedge, cylinder, sphere, dome, torus, prism_poly
  (with multi-hole Bezier polygon bridging), tube_curve, lathe, fluted_dome,
  drip_crown, tufted_cushion, croissant_horn, spiral_roll, ruffled_cup,
  wave_sheet, cherry_fruit, bow_ribbon, botanical_shrub.

UV V-axis convention:
  v_gltf = 0.0 at TOP of PNG, v_gltf = 1.0 at BOTTOM of PNG (per glTF 2.0 spec).
  Blender & Wavefront OBJ convert via v_blender = 1.0 - v_gltf.
"""

from __future__ import annotations

import math
import random
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from scene_types import MeshItem, Vec2, Vec3, build_default_materials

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
# Pure-Python 2D Ear-Clipping Triangulator with Multi-Hole Mutual-Visibility Bridging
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


def _point_in_triangle_2d(p: Vec2, a: Vec2, b: Vec2, c: Vec2, eps: float = 1e-10) -> bool:
    c1 = _cross2(a, b, p)
    c2 = _cross2(b, c, p)
    c3 = _cross2(c, a, p)
    return c1 >= -eps and c2 >= -eps and c3 >= -eps


def _pts_close_2d(a: Vec2, b: Vec2, tol_sq: float = 1e-20) -> bool:
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx * dx + dy * dy <= tol_sq


def _point_on_segment_2d(p: Vec2, a: Vec2, b: Vec2, tol: float = 1e-10) -> bool:
    abx, aby = b[0] - a[0], b[1] - a[1]
    apx, apy = p[0] - a[0], p[1] - a[1]
    ab_len = math.hypot(abx, aby)
    if ab_len <= tol:
        return False
    cross = abs(abx * apy - aby * apx) / ab_len
    if cross > tol:
        return False
    dot = apx * abx + apy * aby
    return -tol * ab_len <= dot <= ab_len * ab_len + tol * ab_len


def _segments_intersect_2d(
    a: Vec2,
    b: Vec2,
    c: Vec2,
    d: Vec2,
    *,
    strict: bool = False,
    eps: float = 1e-11,
) -> bool:
    """Return True if segment ab intersects segment cd (optionally strict interior crossing only)."""
    if max(a[0], b[0]) < min(c[0], d[0]) - eps or max(c[0], d[0]) < min(a[0], b[0]) - eps:
        return False
    if max(a[1], b[1]) < min(c[1], d[1]) - eps or max(c[1], d[1]) < min(a[1], b[1]) - eps:
        return False

    c1 = _cross2(a, b, c)
    c2 = _cross2(a, b, d)
    c3 = _cross2(c, d, a)
    c4 = _cross2(c, d, b)

    if strict:
        return (c1 * c2 < -eps * eps) and (c3 * c4 < -eps * eps)

    if ((c1 > eps and c2 < -eps) or (c1 < -eps and c2 > eps)) and (
        (c3 > eps and c4 < -eps) or (c3 < -eps and c4 > eps)
    ):
        return True
    if abs(c1) <= eps and _point_on_segment_2d(c, a, b, tol=1e-9):
        return True
    if abs(c2) <= eps and _point_on_segment_2d(d, a, b, tol=1e-9):
        return True
    if abs(c3) <= eps and _point_on_segment_2d(a, c, d, tol=1e-9):
        return True
    if abs(c4) <= eps and _point_on_segment_2d(b, c, d, tol=1e-9):
        return True
    return False


def _in_left_interior_cone(p_prev: Vec2, p: Vec2, p_next: Vec2, target: Vec2, eps: float = 1e-9) -> bool:
    """Return True when ray p->target enters the interior (LEFT side) of boundary p_prev->p->p_next."""
    e_in_x, e_in_y = p[0] - p_prev[0], p[1] - p_prev[1]
    e_out_x, e_out_y = p_next[0] - p[0], p_next[1] - p[1]
    dx, dy = target[0] - p[0], target[1] - p[1]

    lin = math.hypot(e_in_x, e_in_y)
    lout = math.hypot(e_out_x, e_out_y)
    ld = math.hypot(dx, dy)
    if lin < 1e-12 or lout < 1e-12 or ld < 1e-12:
        return False

    c_turn = (e_in_x * e_out_y - e_in_y * e_out_x) / (lin * lout)
    c_in = (e_in_x * dy - e_in_y * dx) / (lin * ld)
    c_out = (e_out_x * dy - e_out_y * dx) / (lout * ld)

    if c_turn >= -eps:
        return c_in > eps and c_out > eps
    return c_in > eps or c_out > eps


def _point_in_ring_2d(p: Vec2, ring: Sequence[Vec2]) -> bool:
    inside = False
    n = len(ring)
    px, py = p
    for i in range(n):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % n]
        if (y0 > py) != (y1 > py):
            x_hit = x0 + (py - y0) * (x1 - x0) / (y1 - y0)
            if px < x_hit:
                inside = not inside
    return inside


def _bridge_is_valid(
    merged: Sequence[Vec2],
    vo: int,
    hole: Sequence[Vec2],
    vh: int,
    other_holes: Sequence[Sequence[Vec2]],
) -> bool:
    """Verify segment merged[vo] -> hole[vh] is mutually visible without crossing edges or vertices."""
    m = len(merged)
    h_len = len(hole)
    p = merged[vo]
    q = hole[vh]

    if _pts_close_2d(p, q):
        return False

    # 1. Must leave from interior cone of outer/merged ring AND arrive in exterior cone of CW hole
    if not _in_left_interior_cone(merged[(vo - 1) % m], p, merged[(vo + 1) % m], q):
        return False
    if not _in_left_interior_cone(hole[(vh - 1) % h_len], q, hole[(vh + 1) % h_len], p):
        return False

    # 2. Midpoint must lie strictly inside merged ring and outside other holes
    mid = (0.5 * (p[0] + q[0]), 0.5 * (p[1] + q[1]))
    if not _point_in_ring_2d(mid, merged):
        return False
    for oh in other_holes:
        if _point_in_ring_2d(mid, oh):
            return False

    # 3. Check against all edges and vertices of merged ring
    for i in range(m):
        a = merged[i]
        b = merged[(i + 1) % m]
        a_is_p = _pts_close_2d(a, p)
        b_is_p = _pts_close_2d(b, p)
        a_is_q = _pts_close_2d(a, q)
        b_is_q = _pts_close_2d(b, q)
        if a_is_p or b_is_p or a_is_q or b_is_q:
            # Ensure bridge does not collinearly overlap an edge incident to twin P or Q
            other = b if (a_is_p or a_is_q) else a
            anchor = p if (a_is_p or b_is_p) else q
            if not _pts_close_2d(other, anchor) and _point_on_segment_2d(other, p, q, tol=1e-9):
                return False
            continue
        if _segments_intersect_2d(p, q, a, b, strict=False):
            return False

    # 4. Check against all edges of target hole (excluding edges adjacent to vh)
    for i in range(h_len):
        j = (i + 1) % h_len
        if i == vh or j == vh:
            continue
        if _segments_intersect_2d(p, q, hole[i], hole[j], strict=False):
            return False

    # 5. Check against all edges of remaining unbridged holes
    for oh in other_holes:
        olen = len(oh)
        for i in range(olen):
            if _segments_intersect_2d(p, q, oh[i], oh[(i + 1) % olen], strict=False):
                return False

    return True


def _strip_collinear_2d(pts: Sequence[Vec2], orig: Sequence[int]) -> Tuple[List[Vec2], List[int]]:
    filtered_pts: List[Vec2] = []
    filtered_orig: List[int] = []
    m = len(pts)
    for i in range(m):
        a = pts[(i - 1) % m]
        b = pts[i]
        c = pts[(i + 1) % m]
        ab = math.hypot(b[0] - a[0], b[1] - a[1])
        bc = math.hypot(c[0] - b[0], c[1] - b[1])
        if ab > 1e-10 and bc > 1e-10:
            sin_ang = abs(_cross2(a, b, c)) / (ab * bc)
            dot_ab_bc = (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])
            if sin_ang < 1e-7 and dot_ab_bc > 0.0:
                continue
        filtered_pts.append(b)
        filtered_orig.append(orig[i])
    if len(filtered_pts) >= 3:
        return filtered_pts, filtered_orig
    return list(pts), list(orig)


def _ear_clip_ring_2d(work_pts: Sequence[Vec2], work_orig: Sequence[int], has_bridges: bool = False) -> List[Tuple[int, int, int]]:
    rem = list(range(len(work_pts)))
    tris: List[Tuple[int, int, int]] = []
    guard = 0
    max_iters = len(rem) * len(rem) + 32

    while len(rem) > 3 and guard < max_iters:
        guard += 1
        ear_found = False
        rlen = len(rem)
        for idx_pos in range(rlen):
            i_prev = rem[(idx_pos - 1) % rlen]
            i_curr = rem[idx_pos]
            i_next = rem[(idx_pos + 1) % rlen]
            a, b, c = work_pts[i_prev], work_pts[i_curr], work_pts[i_next]
            area2 = _cross2(a, b, c)
            if area2 <= 1e-14:
                continue
            ab = math.hypot(b[0] - a[0], b[1] - a[1])
            bc = math.hypot(c[0] - b[0], c[1] - b[1])
            if ab * bc <= 1e-18 or (area2 / (ab * bc)) <= 1e-9:
                continue

            contains_other = False
            for j_pos in range(rlen):
                j = rem[j_pos]
                if j == i_prev or j == i_curr or j == i_next:
                    continue
                pj = work_pts[j]
                if has_bridges and (_pts_close_2d(pj, a) or _pts_close_2d(pj, b) or _pts_close_2d(pj, c)):
                    continue
                if _point_in_triangle_2d(pj, a, b, c):
                    contains_other = True
                    break

            if contains_other:
                continue

            # When bridge twins exist, ensure diagonal (a, c) stays inside interior and crosses no twin edge
            if has_bridges:
                crosses_edge = False
                for k_pos in range(rlen):
                    k0 = rem[k_pos]
                    k1 = rem[(k_pos + 1) % rlen]
                    if k0 in (i_prev, i_curr, i_next) or k1 in (i_prev, i_curr, i_next):
                        continue
                    p0, p1 = work_pts[k0], work_pts[k1]
                    if (
                        _pts_close_2d(p0, a)
                        or _pts_close_2d(p1, a)
                        or _pts_close_2d(p0, c)
                        or _pts_close_2d(p1, c)
                    ):
                        # If an edge adjacent to a twin of a/c shares point b or enters triangle interior
                        if _pts_close_2d(p0, b) or _pts_close_2d(p1, b):
                            continue
                        if _segments_intersect_2d(a, c, p0, p1, strict=True):
                            crosses_edge = True
                            break
                        continue
                    if _segments_intersect_2d(a, c, p0, p1, strict=True):
                        crosses_edge = True
                        break
                if crosses_edge:
                    continue

            tris.append((work_orig[i_prev], work_orig[i_curr], work_orig[i_next]))
            rem.pop(idx_pos)
            ear_found = True
            break

        if not ear_found:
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


def triangulate_2d(
    outer: Sequence[Vec2],
    holes: Optional[Sequence[Sequence[Vec2]]] = None,
) -> List[Tuple[int, int, int]]:
    """Triangulate any simple 2D polygon (with optional nested holes) via ear clipping.

    When `holes` is omitted or empty, returned triangle indices reference `outer`.
    When `holes` is provided, returned triangle indices reference the flat concatenated
    vertex list `list(outer) + [pt for h in holes for pt in h]`.
    All returned triangles have CCW winding.
    """
    clean_outer, outer_orig = _dedup_polygon_2d(outer)
    n = len(clean_outer)
    if n < 3:
        return []

    if _signed_area_2d(clean_outer) < 0.0:
        clean_outer = list(reversed(clean_outer))
        outer_orig = list(reversed(outer_orig))

    if not holes:
        if n == 3:
            return [(outer_orig[0], outer_orig[1], outer_orig[2])]
        work_pts, work_orig = _strip_collinear_2d(clean_outer, outer_orig)
        return _ear_clip_ring_2d(work_pts, work_orig, has_bridges=False)

    # Prepare holes (CW winding) with global flat indices into outer + holes
    rem_holes: List[Tuple[List[Vec2], List[int]]] = []
    offset = len(outer)
    for raw_hole in holes:
        ch, oh = _dedup_polygon_2d(raw_hole)
        if len(ch) >= 3 and abs(_signed_area_2d(ch)) > 1e-13:
            oh_global = [offset + idx for idx in oh]
            if _signed_area_2d(ch) > 0.0:
                ch = list(reversed(ch))
                oh_global = list(reversed(oh_global))
            ch, oh_global = _strip_collinear_2d(ch, oh_global)
            rem_holes.append((ch, oh_global))
        offset += len(raw_hole)

    if not rem_holes:
        work_pts, work_orig = _strip_collinear_2d(clean_outer, outer_orig)
        return _ear_clip_ring_2d(work_pts, work_orig, has_bridges=False)

    clean_outer, outer_orig = _strip_collinear_2d(clean_outer, outer_orig)
    merged_pts = list(clean_outer)
    merged_orig = list(outer_orig)

    # Iteratively bridge holes using globally shortest mutually-visible vertex pairs
    while rem_holes:
        candidates: List[Tuple[float, int, int, int]] = []
        for h_idx, (h_pts, _) in enumerate(rem_holes):
            for vo, (ox, oy) in enumerate(merged_pts):
                for vh, (hx, hy) in enumerate(h_pts):
                    dx = hx - ox
                    dy = hy - oy
                    candidates.append((dx * dx + dy * dy, h_idx, vo, vh))
        candidates.sort(key=lambda item: item[0])

        bridged = False
        for _, h_idx, vo, vh in candidates:
            h_pts, h_orig = rem_holes[h_idx]
            other_holes = [rem_holes[k][0] for k in range(len(rem_holes)) if k != h_idx]
            if _bridge_is_valid(merged_pts, vo, h_pts, vh, other_holes):
                rot_pts = h_pts[vh:] + h_pts[:vh]
                rot_orig = h_orig[vh:] + h_orig[:vh]
                merged_pts = (
                    merged_pts[: vo + 1]
                    + rot_pts
                    + [h_pts[vh], merged_pts[vo]]
                    + merged_pts[vo + 1 :]
                )
                merged_orig = (
                    merged_orig[: vo + 1]
                    + rot_orig
                    + [h_orig[vh], merged_orig[vo]]
                    + merged_orig[vo + 1 :]
                )
                rem_holes.pop(h_idx)
                bridged = True
                break

        if not bridged:
            # Fallback: bridge rightmost hole vertex to closest visible outer point (relaxed tolerance)
            best_h = max(range(len(rem_holes)), key=lambda k: max(p[0] for p in rem_holes[k][0]))
            h_pts, h_orig = rem_holes.pop(best_h)
            vh = max(range(len(h_pts)), key=lambda i: h_pts[i][0])
            hx, hy = h_pts[vh]
            vo = min(
                range(len(merged_pts)),
                key=lambda i: (merged_pts[i][0] - hx) ** 2 + (merged_pts[i][1] - hy) ** 2,
            )
            rot_pts = h_pts[vh:] + h_pts[:vh]
            rot_orig = h_orig[vh:] + h_orig[:vh]
            merged_pts = (
                merged_pts[: vo + 1]
                + rot_pts
                + [h_pts[vh], merged_pts[vo]]
                + merged_pts[vo + 1 :]
            )
            merged_orig = (
                merged_orig[: vo + 1]
                + rot_orig
                + [h_orig[vh], merged_orig[vo]]
                + merged_orig[vo + 1 :]
            )

    return _ear_clip_ring_2d(merged_pts, merged_orig, has_bridges=True)


# ---------------------------------------------------------------------------
# Shared Geometry Helpers
# ---------------------------------------------------------------------------

def _normalize_rows(arr: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    norms = np.where(norms > 1e-12, norms, 1.0)
    return arr / norms


def _compute_smooth_vertex_normals(
    pos_arr: np.ndarray,
    idx_arr: np.ndarray,
    weld_tol: Optional[float] = None,
) -> np.ndarray:
    """Compute area-weighted smooth vertex normals from indexed triangles.

    When `weld_tol` is provided (e.g. 1e-6), duplicate seam vertices at identical
    positions share accumulated smooth normals cleanly across UV seams.
    """
    p = pos_arr.astype(np.float64)
    tris = idx_arr.reshape(-1, 3)
    v0 = p[tris[:, 0]]
    v1 = p[tris[:, 1]]
    v2 = p[tris[:, 2]]
    fn = np.cross(v1 - v0, v2 - v0)

    v_norms = np.zeros_like(p)
    np.add.at(v_norms, tris[:, 0], fn)
    np.add.at(v_norms, tris[:, 1], fn)
    np.add.at(v_norms, tris[:, 2], fn)

    if weld_tol is not None and weld_tol > 0.0:
        inv = 1.0 / weld_tol
        keys = np.round(p * inv).astype(np.int64)
        groups: Dict[Tuple[int, int, int], List[int]] = {}
        for vi in range(len(p)):
            k = (int(keys[vi, 0]), int(keys[vi, 1]), int(keys[vi, 2]))
            groups.setdefault(k, []).append(vi)
        for vlist in groups.values():
            if len(vlist) > 1:
                summed = v_norms[vlist].sum(axis=0)
                v_norms[vlist] = summed

    return _normalize_rows(v_norms).astype(np.float32)


def _merge_mesh_parts(
    parts: Sequence[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]],
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Concatenate multiple (pos, norm, uv, idx) mesh parts into one watertight indexed mesh."""
    all_pos: List[np.ndarray] = []
    all_norm: List[np.ndarray] = []
    all_uv: List[np.ndarray] = []
    all_idx: List[np.ndarray] = []
    offset = 0
    for pos, norm, uv, idx in parts:
        all_pos.append(pos)
        all_norm.append(norm)
        all_uv.append(uv)
        all_idx.append(idx.astype(np.uint32) + offset)
        offset += len(pos)
    return (
        np.concatenate(all_pos, axis=0),
        np.concatenate(all_norm, axis=0),
        np.concatenate(all_uv, axis=0),
        np.concatenate(all_idx, axis=0),
    )


def _sweep_ribbon_curve(
    centers: Sequence[Vec3],
    ups: Sequence[Vec3],
    widths: Sequence[float],
    thick: float,
    notch_start: float = 0.0,
    notch_end: float = 0.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Sweep a flat solidified satin ribbon strip along 3D centers with given width & up normal."""
    n = len(centers)
    c_arr = np.asarray(centers, dtype=np.float64)
    u_arr = _normalize_rows(np.asarray(ups, dtype=np.float64))
    ht = max(float(thick) * 0.5, 1e-4)

    tangents = np.zeros_like(c_arr)
    tangents[0] = c_arr[1] - c_arr[0]
    tangents[-1] = c_arr[-1] - c_arr[-2]
    if n > 2:
        tangents[1:-1] = c_arr[2:] - c_arr[:-2]
    tangents = _normalize_rows(tangents)

    # Re-orthogonalize up & compute side width axis
    sides = _normalize_rows(np.cross(tangents, u_arr))
    u_ortho = _normalize_rows(np.cross(sides, tangents))

    # Cross-section loop (6 vertices around rectangular cross-section, CCW looking along +tangent):
    # Actually 8 vertices with crisp beveled edges or 4-corner solid cross-section + center ridge for notch
    # Cross-section across width (-1, 0, +1) on top (+ht) and bottom (-ht) so V-notch works cleanly!
    positions: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    # 6 loop points around cross-section in (side, up):
    # 0: (-hw, +ht), 1: (0, +ht), 2: (+hw, +ht), 3: (+hw, -ht), 4: (0, -ht), 5: (-hw, -ht)
    # Wait: check winding! Going 0->1->2->3->4->5 around (side, up):
    # d(loop) on top 0->2 is +side, d(tangent) is +T.
    # (+side) x (+T) = (T x u) x T = +u (OUTWARD TOP!).
    # Wait: on 0->1->2->3, vertex a=(i, j), b=(i+1, j), c=(i+1, j+1), d=(i, j+1):
    # a->b is +T, b->c is +loop (+side on top).
    # (+T) x (+side) = +T x (T x u) = -u (INWARD!).
    # So to get +u (OUTWARD), triangles must be [a, c, b, a, d, c]!
    k_s = (-1.0, 0.0, 1.0, 1.0, 0.0, -1.0)
    k_u = (1.0, 1.0, 1.0, -1.0, -1.0, -1.0)
    v_coords = (0.0, 0.5, 1.0, 1.0, 0.5, 0.0)

    for i in range(n):
        u_frac = i / (n - 1)
        hw = 0.5 * float(widths[i])
        p_c = c_arr[i]
        s_vec = sides[i]
        u_vec = u_ortho[i]
        t_vec = tangents[i]
        for j in range(6):
            # V-notch at start/end center vertices (j == 1 or j == 4)
            t_shift = 0.0
            if j in (1, 4):
                if i == 0 and notch_start > 0.0:
                    t_shift = notch_start
                elif i == n - 1 and notch_end > 0.0:
                    t_shift = -notch_end
            pt = p_c + (k_s[j] * hw) * s_vec + (k_u[j] * ht) * u_vec + t_shift * t_vec
            positions.append((float(pt[0]), float(pt[1]), float(pt[2])))
            uvs.append((u_frac, v_coords[j]))

    for i in range(n - 1):
        for j in range(6):
            jn = (j + 1) % 6
            a = i * 6 + j
            b = (i + 1) * 6 + j
            c = (i + 1) * 6 + jn
            d = i * 6 + jn
            indices.extend([a, c, b, a, d, c])

    # Cap start (i=0) and end (i=n-1) hexagons cleanly
    # Start cap normal is -T: (0..5) goes +side on top -> (-T) points out when (0, 2, 1) etc.?
    # On start cap: cross(v1-v0, v5-v0) = (+side) x (-up) = -(T x u) x u ... wait:
    # Let's check: sides = T x u -> u x sides = T -> sides x (-u) = +T (inward!), (-u) x sides = -T (outward!).
    # Top-left (0) -> top-mid (1) -> bot-mid (4) -> bot-left (5):
    # (1 - 0) = +side, (5 - 0) = -up. (+side) x (-up) = +T (inward!).
    # So for start cap (-T outward): (0, 5, 4), (0, 4, 1), (1, 4, 3), (1, 3, 2)!
    # For end cap (+T outward): (0, 4, 5), (0, 1, 4), (1, 3, 4), (1, 2, 3)!
    s_off = 0
    indices.extend([s_off + 0, s_off + 5, s_off + 4, s_off + 0, s_off + 4, s_off + 1])
    indices.extend([s_off + 1, s_off + 4, s_off + 3, s_off + 1, s_off + 3, s_off + 2])
    e_off = (n - 1) * 6
    indices.extend([e_off + 0, e_off + 4, e_off + 5, e_off + 0, e_off + 1, e_off + 4])
    indices.extend([e_off + 1, e_off + 3, e_off + 4, e_off + 1, e_off + 2, e_off + 3])

    pos_np = np.asarray(positions, dtype=np.float32)
    uv_np = np.asarray(uvs, dtype=np.float32)
    idx_np = np.asarray(indices, dtype=np.uint32)
    norm_np = _compute_smooth_vertex_normals(pos_np, idx_np, weld_tol=1e-6)
    return pos_np, norm_np, uv_np, idx_np


# ---------------------------------------------------------------------------
# Existing 9 Primitives + V2 Bevel Box
# ---------------------------------------------------------------------------

def _build_box(size: Vec3) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    hx, hy, hz = float(size[0]) * 0.5, float(size[1]) * 0.5, float(size[2]) * 0.5
    faces = [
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
        True,
    )


def _build_bevel_box(size: Vec3, bevel: float = 0.004) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """26-face chamfered architectural prism (6 flat faces, 12 edge chamfers, 8 corner tris)."""
    sx, sy, sz = float(size[0]), float(size[1]), float(size[2])
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    b = min(float(bevel), hx * 0.45, hy * 0.45, hz * 0.45)
    if b <= 1e-6:
        return _build_box(size)

    ix, iy, iz = hx - b, hy - b, hz - b
    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    def add_face(pts: List[Vec3], approx_n: Vec3) -> None:
        p0, p1, p2 = pts[0], pts[1], pts[2]
        e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        cx = e1[1] * e2[2] - e1[2] * e2[1]
        cy = e1[2] * e2[0] - e1[0] * e2[2]
        cz = e1[0] * e2[1] - e1[1] * e2[0]
        if cx * approx_n[0] + cy * approx_n[1] + cz * approx_n[2] < 0.0:
            pts = list(reversed(pts))
            cx, cy, cz = -cx, -cy, -cz
        nlen = math.sqrt(cx * cx + cy * cy + cz * cz) or 1.0
        fn = (cx / nlen, cy / nlen, cz / nlen)
        base = len(positions)
        f_uv = [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)] if len(pts) == 4 else [(0.0, 1.0), (1.0, 1.0), (0.5, 0.0)]
        for k, pt in enumerate(pts):
            positions.append(pt)
            normals.append(fn)
            uvs.append(f_uv[k])
        if len(pts) == 4:
            indices.extend([base, base + 1, base + 2, base, base + 2, base + 3])
        else:
            indices.extend([base, base + 1, base + 2])

    # 6 main faces
    add_face([(+hx, -iy, -iz), (+hx, +iy, -iz), (+hx, +iy, +iz), (+hx, -iy, +iz)], (1, 0, 0))
    add_face([(-hx, +iy, -iz), (-hx, -iy, -iz), (-hx, -iy, +iz), (-hx, +iy, +iz)], (-1, 0, 0))
    add_face([(+ix, +hy, -iz), (-ix, +hy, -iz), (-ix, +hy, +iz), (+ix, +hy, +iz)], (0, 1, 0))
    add_face([(-ix, -hy, -iz), (+ix, -hy, -iz), (+ix, -hy, +iz), (-ix, -hy, +iz)], (0, -1, 0))
    add_face([(-ix, -iy, +hz), (+ix, -iy, +hz), (+ix, +iy, +hz), (-ix, +iy, +hz)], (0, 0, 1))
    add_face([(-ix, +iy, -hz), (+ix, +iy, -hz), (+ix, -iy, -hz), (-ix, -iy, -hz)], (0, 0, -1))

    # 12 edge chamfers
    for sx_s in (-1.0, 1.0):
        for sy_s in (-1.0, 1.0):
            add_face(
                [(sx_s * hx, sy_s * iy, -iz), (sx_s * ix, sy_s * hy, -iz), (sx_s * ix, sy_s * hy, +iz), (sx_s * hx, sy_s * iy, +iz)],
                (sx_s, sy_s, 0.0),
            )
    for sx_s in (-1.0, 1.0):
        for sz_s in (-1.0, 1.0):
            add_face(
                [(sx_s * hx, -iy, sz_s * iz), (sx_s * hx, +iy, sz_s * iz), (sx_s * ix, +iy, sz_s * hz), (sx_s * ix, -iy, sz_s * hz)],
                (sx_s, 0.0, sz_s),
            )
    for sy_s in (-1.0, 1.0):
        for sz_s in (-1.0, 1.0):
            add_face(
                [(-ix, sy_s * hy, sz_s * iz), (+ix, sy_s * hy, sz_s * iz), (+ix, sy_s * iy, sz_s * hz), (-ix, sy_s * iy, sz_s * hz)],
                (0.0, sy_s, sz_s),
            )

    # 8 corner bevel triangles
    for sx_s in (-1.0, 1.0):
        for sy_s in (-1.0, 1.0):
            for sz_s in (-1.0, 1.0):
                add_face(
                    [(sx_s * hx, sy_s * iy, sz_s * iz), (sx_s * ix, sy_s * hy, sz_s * iz), (sx_s * ix, sy_s * iy, sz_s * hz)],
                    (sx_s, sy_s, sz_s),
                )

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        True,
    )


def _build_rounded_box(size: Vec3, radius: float, segments: int) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    sx, sy, sz = float(size[0]), float(size[1]), float(size[2])
    r = min(float(radius), sx * 0.48, sy * 0.48, sz * 0.48)
    if r <= 1e-6:
        return _build_box(size)

    segs = max(2, min(int(segments), 12))
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    ix, iy, iz = max(0.0, hx - r), max(0.0, hy - r), max(0.0, hz - r)

    def axis_samples(c: float) -> List[Tuple[float, float]]:
        samples: List[Tuple[float, float]] = []
        for k in range(segs):
            t = 1.0 - (k / segs)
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

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    face_defs = [
        ("y", "z", +1.0, ix, +1.0),
        ("y", "z", -1.0, -ix, -1.0),
        ("x", "z", -1.0, iy, +1.0),
        ("x", "z", +1.0, -iy, -1.0),
        ("x", "y", +1.0, iz, +1.0),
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

    dr = rb - rt
    slant = math.hypot(h, dr) or 1.0
    nr = h / slant
    nz = dr / slant

    if smooth and rt > 1e-6 and rb > 1e-6:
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
    """Full UV-mapped sphere with u=0.5 facing -Y front camera and UV seam at +Y back."""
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
            u = i / segs
            theta = 0.5 * math.pi + 2.0 * math.pi * u
            ct, st = math.cos(theta), math.sin(theta)
            nx, ny, nz = cp * ct, cp * st, sp
            positions.append((r * nx, r * ny, r * nz))
            normals.append((nx, ny, nz))
            uvs.append((u, v))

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
    """Upper hemisphere dome with flat circular base at local z = 0 (z in [0, h]).

    UV convention: v_gltf = 0.0 at crown apex, v_gltf = 1.0 at bottom rim,
    and u = 0.5 facing -Y directly toward the front showcase camera.
    """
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
            u = i / segs
            theta = 0.5 * math.pi + 2.0 * math.pi * u
            ct, st = math.cos(theta), math.sin(theta)
            px, py, pz = r * cp * ct, r * cp * st, h * sp
            gx = (cp * ct) / max(r, 1e-6)
            gy = (cp * st) / max(r, 1e-6)
            gz = sp / max(h, 1e-6)
            glen = math.sqrt(gx * gx + gy * gy + gz * gz) or 1.0
            positions.append((px, py, pz))
            normals.append((gx / glen, gy / glen, gz / glen))
            uvs.append((u, v))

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


def _extrude_single_shape_2d(
    outer: Sequence[Vec2],
    holes: Optional[Sequence[Sequence[Vec2]]],
    depth: float,
    smooth_walls: bool,
    bbox: Optional[Tuple[float, float, float, float]] = None,
) -> Optional[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    clean_outer, _ = _dedup_polygon_2d(outer, tol=1e-7)
    if len(clean_outer) < 3:
        return None
    if _signed_area_2d(clean_outer) < 0.0:
        clean_outer = list(reversed(clean_outer))

    clean_holes: List[List[Vec2]] = []
    if holes:
        for h in holes:
            ch, _ = _dedup_polygon_2d(h, tol=1e-7)
            if len(ch) >= 3 and abs(_signed_area_2d(ch)) > 1e-13:
                if _signed_area_2d(ch) > 0.0:
                    ch = list(reversed(ch))
                clean_holes.append(ch)

    cap_tris = triangulate_2d(clean_outer, clean_holes if clean_holes else None)
    all_cap_pts: List[Vec2] = list(clean_outer)
    for ch in clean_holes:
        all_cap_pts.extend(ch)

    hz = float(depth) * 0.5
    if bbox is None:
        xs = [p[0] for p in clean_outer]
        ys = [p[1] for p in clean_outer]
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
    else:
        xmin, xmax, ymin, ymax = bbox
    dx = max(xmax - xmin, 1e-6)
    dy = max(ymax - ymin, 1e-6)

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    # Top cap (+Z)
    top_base = len(positions)
    for x, y in all_cap_pts:
        positions.append((x, y, +hz))
        normals.append((0.0, 0.0, 1.0))
        uvs.append(((x - xmin) / dx, (ymax - y) / dy))
    for i0, i1, i2 in cap_tris:
        indices.extend([top_base + i0, top_base + i1, top_base + i2])

    # Bottom cap (-Z)
    bot_base = len(positions)
    for x, y in all_cap_pts:
        positions.append((x, y, -hz))
        normals.append((0.0, 0.0, -1.0))
        uvs.append(((xmax - x) / dx, (ymax - y) / dy))
    for i0, i1, i2 in cap_tris:
        indices.extend([bot_base + i0, bot_base + i2, bot_base + i1])

    # Side walls for outer (CCW -> outward) AND each hole (CW -> outward into cavity)
    cos_sharp = math.cos(math.radians(35.0))
    for loop_pts in [clean_outer] + clean_holes:
        n = len(loop_pts)
        edge_norms: List[Tuple[float, float]] = []
        edge_lens: List[float] = []
        for i in range(n):
            p0 = loop_pts[i]
            p1 = loop_pts[(i + 1) % n]
            edx = p1[0] - p0[0]
            edy = p1[1] - p0[1]
            elen = math.hypot(edx, edy) or 1.0
            edge_norms.append((edy / elen, -edx / elen))
            edge_lens.append(elen)

        perim = max(sum(edge_lens), 1e-6)
        cum_len = 0.0

        for i in range(n):
            p0 = loop_pts[i]
            p1 = loop_pts[(i + 1) % n]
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

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
    )


def _build_prism_poly(
    points: Optional[Sequence[Vec2]],
    depth: float,
    smooth_walls: bool = False,
    axis: str = "Z",
    holes: Optional[Sequence[Sequence[Vec2]]] = None,
    shapes: Optional[Sequence[Dict[str, Any]]] = None,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Extrude 2D polygon(s) (with optional multi-holes) along `axis` ('Z', 'Y', or 'X')."""
    if shapes:
        all_xs: List[float] = []
        all_ys: List[float] = []
        for s in shapes:
            for x, y in s["outer"]:
                all_xs.append(float(x))
                all_ys.append(float(y))
        bbox = (min(all_xs), max(all_xs), min(all_ys), max(all_ys)) if all_xs else None
        parts: List[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = []
        for s in shapes:
            part = _extrude_single_shape_2d(
                s["outer"],
                s.get("holes"),
                depth,
                smooth_walls,
                bbox=bbox,
            )
            if part is not None:
                parts.append(part)
        if not parts:
            return _build_box((0.1, 0.1, depth))
        pos_arr, norm_arr, uv_arr, idx_arr = _merge_mesh_parts(parts)
    else:
        if points is None:
            return _build_box((0.1, 0.1, depth))
        part = _extrude_single_shape_2d(points, holes, depth, smooth_walls)
        if part is None:
            return _build_box((0.1, 0.1, depth))
        pos_arr, norm_arr, uv_arr, idx_arr = part

    ax = str(axis).upper()
    if ax == "Y":
        pos_arr = pos_arr[:, [0, 2, 1]].copy()
        pos_arr[:, 1] = -pos_arr[:, 1]
        norm_arr = norm_arr[:, [0, 2, 1]].copy()
        norm_arr[:, 1] = -norm_arr[:, 1]
    elif ax == "X":
        pos_arr = pos_arr[:, [2, 0, 1]].copy()
        norm_arr = norm_arr[:, [2, 0, 1]].copy()

    return pos_arr, norm_arr, uv_arr, idx_arr, True


def _rodrigues_rotate(vec: np.ndarray, axis: np.ndarray, cos_a: float, sin_a: float) -> np.ndarray:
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
            axis_v = cross_t / sin_a
            cur_n = _rodrigues_rotate(prev_n, axis_v, cos_a, sin_a)
        elif cos_a < -0.9999:
            cur_n = -prev_n
        else:
            cur_n = prev_n.copy()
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
            indices.extend([a, c, b, a, d, c])

    if not closed:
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
# V2 Sculpted Constructors (Lathe, Fluted Dome, Croissant, Cinnamon Roll, Tart,
# Wave Sheet, Cherry, Bow Ribbon, Botanical Shrub)
# ---------------------------------------------------------------------------

def _build_lathe(
    profile: Sequence[Vec2],
    segments: int = 36,
    flute_count: int = 0,
    flute_amp: float = 0.0,
    min_flute_mult: int = 4,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Revolve 2D (r, z) profile around local +Z axis with optional sinusoidal fluting."""
    pts: List[Vec2] = []
    for r_val, z_val in profile:
        rv = max(0.0, float(r_val))
        zv = float(z_val)
        if pts and math.hypot(rv - pts[-1][0], zv - pts[-1][1]) < 1e-7:
            continue
        pts.append((rv, zv))

    if len(pts) < 2:
        return _build_cylinder(0.1, 0.1, 0.1, segments)

    # Orient profile CCW in (r, z) closed virtually to axis r=0 so normals point outward
    v_closed = list(pts)
    if pts[-1][0] > 1e-5:
        v_closed.append((0.0, pts[-1][1]))
    if pts[0][0] > 1e-5:
        v_closed.append((0.0, pts[0][1]))
    if _signed_area_2d(v_closed) < 0.0:
        pts = list(reversed(pts))

    flutes = max(0, int(flute_count))
    f_amp = float(flute_amp)
    segs = max(8, int(segments))
    if flutes > 0 and abs(f_amp) > 1e-6:
        segs = max(segs, flutes * min_flute_mult)

    # Compute cumulative arc length along profile
    arc = [0.0]
    for k in range(1, len(pts)):
        arc.append(arc[-1] + math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]))
    total_arc = max(arc[-1], 1e-6)

    # Split profile into smooth runs whenever turn angle > 42 deg for crisp rims/steps
    cos_crease = math.cos(math.radians(42.0))
    runs: List[List[Tuple[float, float, float]]] = []
    cur_run: List[Tuple[float, float, float]] = [(pts[0][0], pts[0][1], arc[0] / total_arc)]
    for k in range(1, len(pts) - 1):
        d0x, d0y = pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]
        d1x, d1y = pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]
        l0, l1 = math.hypot(d0x, d0y), math.hypot(d1x, d1y)
        cur_pt = (pts[k][0], pts[k][1], arc[k] / total_arc)
        cur_run.append(cur_pt)
        if l0 > 1e-8 and l1 > 1e-8:
            dot_u = (d0x * d1x + d0y * d1y) / (l0 * l1)
            if dot_u < cos_crease:
                runs.append(cur_run)
                cur_run = [cur_pt]
    cur_run.append((pts[-1][0], pts[-1][1], arc[-1] / total_arc))
    runs.append(cur_run)

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    for run in runs:
        m = len(run)
        if m < 2:
            continue

        # Smooth tangent (dr, dz) in (r, z) plane per station in run
        dr_dz: List[Tuple[float, float]] = []
        for k in range(m):
            if k == 0:
                dr, dz = run[1][0] - run[0][0], run[1][1] - run[0][1]
            elif k == m - 1:
                dr, dz = run[-1][0] - run[-2][0], run[-1][1] - run[-2][1]
            else:
                dr, dz = run[k + 1][0] - run[k - 1][0], run[k + 1][1] - run[k - 1][1]
            dl = math.hypot(dr, dz) or 1.0
            dr_dz.append((dr / dl, dz / dl))

        base = len(positions)
        stride = segs + 1
        for k, (r0, z0, s_frac) in enumerate(run):
            dr, dz = dr_dz[k]
            v_gltf = 1.0 - s_frac
            for i in range(segs + 1):
                u = i / segs
                theta = 0.5 * math.pi + 2.0 * math.pi * u
                ct, st = math.cos(theta), math.sin(theta)
                if flutes > 0 and abs(f_amp) > 1e-6 and r0 > 1e-6:
                    f_mod = 1.0 + f_amp * math.cos(flutes * theta)
                    df_dth = -f_amp * flutes * math.sin(flutes * theta)
                else:
                    f_mod = 1.0
                    df_dth = 0.0

                r_eff = r0 * f_mod
                positions.append((r_eff * ct, r_eff * st, z0))
                uvs.append((u, v_gltf))

                if r0 <= 1e-6:
                    nz_pole = -1.0 if dr >= 0.0 else 1.0
                    normals.append((0.0, 0.0, nz_pole))
                else:
                    # dP/dtheta x dP/ds
                    tx = r0 * (df_dth * ct - f_mod * st)
                    ty = r0 * (df_dth * st + f_mod * ct)
                    sx_t = dr * f_mod * ct
                    sy_t = dr * f_mod * st
                    sz_t = dz
                    nx = ty * sz_t
                    ny = -tx * sz_t
                    nz = tx * sy_t - ty * sx_t
                    nlen = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                    normals.append((nx / nlen, ny / nlen, nz / nlen))

        for k in range(m - 1):
            r_cur = run[k][0]
            r_nxt = run[k + 1][0]
            if r_cur <= 1e-6 and r_nxt <= 1e-6:
                continue
            for i in range(segs):
                a = base + k * stride + i
                b = base + k * stride + (i + 1)
                c = base + (k + 1) * stride + (i + 1)
                d = base + (k + 1) * stride + i
                if r_cur <= 1e-6:
                    indices.extend([a, c, d])
                elif r_nxt <= 1e-6:
                    indices.extend([a, b, c])
                else:
                    indices.extend([a, b, c, a, c, d])

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        False,
    )


def _build_fluted_dome(
    radius: float = 0.04,
    height: float = 0.05,
    flutes: int = 12,
    flute_amp: float = 0.14,
    twist_deg: float = 75.0,
    segments: int = 48,
    rings: int = 20,
    min_flute_mult: int = 4,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """1M star-tip piped buttercream dome with flat base at z=0 and fluted spiral peak at z=height."""
    r = max(1e-4, float(radius))
    h = max(1e-4, float(height))
    n_flutes = max(3, int(flutes))
    f_amp = float(flute_amp)
    twist_rad = math.radians(float(twist_deg))
    segs = max(12, int(segments), n_flutes * min_flute_mult)
    rgs = max(6, int(rings))

    positions: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    for k in range(rgs + 1):
        t = k / rgs
        # Plump meringue/buttercream kiss curve tapering to sharp tip at t=1
        r_env = r * (math.cos(0.5 * math.pi * (t ** 0.85)) ** 0.78)
        if k == rgs:
            r_env = 0.0
        pz = h * (math.sin(0.5 * math.pi * t) ** 0.90)
        if k == 0:
            pz = 0.0
        elif k == rgs:
            pz = h

        twist = twist_rad * t
        amp_scale = f_amp * (0.65 + 0.35 * math.sin(math.pi * t))
        v_gltf = 1.0 - t
        for i in range(segs + 1):
            u = i / segs
            theta = 0.5 * math.pi + 2.0 * math.pi * u
            rib = 1.0 + amp_scale * math.cos(n_flutes * (theta - twist))
            r_eff = max(0.0, r_env * rib)
            positions.append((r_eff * math.cos(theta), r_eff * math.sin(theta), pz))
            uvs.append((u, v_gltf))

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

    side_pos = np.asarray(positions, dtype=np.float32)
    side_uv = np.asarray(uvs, dtype=np.float32)
    side_idx = np.asarray(indices, dtype=np.uint32)
    side_norm = _compute_smooth_vertex_normals(side_pos, side_idx, weld_tol=1e-6)
    # Fix peak pole normal strictly to (0, 0, 1)
    peak_start = rgs * stride
    side_norm[peak_start:] = np.array([0.0, 0.0, 1.0], dtype=np.float32)

    # Flat closed bottom cap at z=0 with crisp (0, 0, -1) normal
    cap_pos: List[Tuple[float, float, float]] = [(0.0, 0.0, 0.0)]
    cap_norm: List[Tuple[float, float, float]] = [(0.0, 0.0, -1.0)]
    cap_uv: List[Tuple[float, float]] = [(0.5, 0.5)]
    cap_idx: List[int] = []
    for i in range(segs):
        th = 0.5 * math.pi + (2.0 * math.pi * i) / segs
        rib = 1.0 + (f_amp * 0.65) * math.cos(n_flutes * th)
        r_eff = r * rib
        ct, st = math.cos(th), math.sin(th)
        cap_pos.append((r_eff * ct, r_eff * st, 0.0))
        cap_norm.append((0.0, 0.0, -1.0))
        cap_uv.append((0.5 + 0.5 * ct, 0.5 + 0.5 * st))
    for i in range(segs):
        cap_idx.extend([0, 1 + ((i + 1) % segs), 1 + i])

    pos_all, norm_all, uv_all, idx_all = _merge_mesh_parts([
        (side_pos, side_norm, side_uv, side_idx),
        (
            np.asarray(cap_pos, dtype=np.float32),
            np.asarray(cap_norm, dtype=np.float32),
            np.asarray(cap_uv, dtype=np.float32),
            np.asarray(cap_idx, dtype=np.uint32),
        ),
    ])
    return pos_all, norm_all, uv_all, idx_all, False


def _build_croissant_horn(
    length: float = 0.13,
    radius: float = 0.032,
    lobes: int = 7,
    curve_deg: float = 75.0,
    lod_factor: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Authentic 7-collar shingled laminated crescent croissant with crisp overhanging fold lips."""
    L = max(0.02, float(length))
    R0 = max(0.004, float(radius))
    n_lobes = max(5, int(lobes))
    if n_lobes == 6:
        n_lobes = 7  # Odd count creates crisp symmetric center crown + 3 shingled pairs
    curve_rad = math.radians(max(12.0, min(float(curve_deg), 165.0)))

    n_spine = max(44, int(round(max(98, n_lobes * 16) * lod_factor)))
    n_ring = max(16, int(round(28 * lod_factor)))
    R_bend = L / curve_rad

    spine_pts: List[np.ndarray] = []
    tangents: List[np.ndarray] = []
    u_vals: List[float] = []
    for i in range(n_spine):
        u_t = i / (n_spine - 1)
        s = 2.0 * u_t - 1.0  # -1..+1
        phi = s * 0.5 * curve_rad
        px = R_bend * math.sin(phi)
        py = R_bend * math.cos(phi)
        # Golden-crust upward camber arch along belly
        pz = 0.30 * R0 * (math.sin(math.pi * u_t) ** 1.12)
        spine_pts.append(np.array([px, py, pz], dtype=np.float64))
        tangents.append(np.array([math.cos(phi), -math.sin(phi), 0.0], dtype=np.float64))
        u_vals.append(u_t)

    mean_y = sum(p[1] for p in spine_pts) / len(spine_pts)
    for p in spine_pts:
        p[1] -= mean_y

    m_half = max(2, (n_lobes - 1) // 2)  # 3 stepped collars per side around center crown
    positions: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    for i in range(n_spine):
        u_t = u_vals[i]
        s = 2.0 * u_t - 1.0
        a_s = abs(s)
        sign_s = 1.0 if s >= 0.0 else -1.0
        p_c = spine_pts[i]
        T = tangents[i]
        N_rad = np.array([-T[1], T[0], 0.0], dtype=np.float64)
        U_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)

        # Sharp pointed French horn tips (sin(pi*u)^1.42)
        taper = max(0.0, math.sin(math.pi * u_t)) ** 1.42
        if i == 0 or i == n_spine - 1:
            taper = 0.0

        # Asymmetric shingled overlapping laminated croissant collars with crisp overhanging flaking fold lips
        phase = a_s * (m_half + 0.58)
        lip_overhang = 0.0
        if phase < 0.58:
            # Central puffed crown collar tucking sharply under lip edge at phase=0.58
            c_frac = phase / 0.58
            if c_frac < 0.78:
                collar_mod = 1.22 - 0.12 * (c_frac / 0.78) ** 1.6
            else:
                # Crisp drop into deep tucked laminated groove
                g_t = (c_frac - 0.78) / 0.22
                collar_mod = 1.10 - 0.54 * (g_t ** 1.35)
            lip_overhang = 0.20 * R0 * taper * (c_frac ** 2.0)
        else:
            frac = (phase - 0.58) % 1.0
            # Sharp tucked crease at frac=0, steep overhanging pastry flaking lip rising to frac=0.22
            if frac < 0.12:
                collar_mod = 0.50 + 0.30 * ((frac / 0.12) ** 0.65)
            elif frac < 0.24:
                u_l = (frac - 0.12) / 0.12
                collar_mod = 0.80 + 0.42 * math.sin(0.5 * math.pi * u_l)
            else:
                u_d = (frac - 0.24) / 0.76
                # Micro-stepped laminated dough flakes along the collar slope
                lam_step = 0.032 * math.sin(u_d * math.pi * 6.0)
                collar_mod = 1.22 - 0.66 * (u_d ** 1.55) + lam_step
            # Forward lip flare so outer pastry layer physically overhangs inner crease
            lip_overhang = -0.24 * R0 * taper * math.sin(math.pi * min(1.0, frac / 0.38))

        rad_base = R0 * taper * max(0.18, collar_mod)

        for j in range(n_ring + 1):
            v = j / n_ring
            ang = 2.0 * math.pi * v
            ca, sa = math.cos(ang), math.sin(ang)
            flaky = 1.0 + 0.068 * math.cos(7.0 * ang + 2.0 * math.pi * phase) + 0.028 * math.sin(13.0 * ang - 3.0 * phase)
            r_eff = rad_base * flaky
            off_rad = r_eff * ca * 1.06
            off_z = r_eff * sa * (0.62 if sa < 0.0 else 1.04)
            # Overhang shift affects top half more than flat bottom crust
            top_w = max(0.0, sa)
            pt = p_c + (sign_s * lip_overhang * top_w) * T + off_rad * N_rad + off_z * U_up
            positions.append((float(pt[0]), float(pt[1]), float(pt[2])))
            uvs.append((u_t, v))

    stride = n_ring + 1
    for i in range(n_spine - 1):
        for j in range(n_ring):
            a = i * stride + j
            b = (i + 1) * stride + j
            c = (i + 1) * stride + (j + 1)
            d = i * stride + (j + 1)
            if i == 0:
                indices.extend([a, d, c])
            elif i == n_spine - 2:
                indices.extend([a, c, b])
            else:
                indices.extend([a, c, b, a, d, c])

    pos_np = np.asarray(positions, dtype=np.float32)
    pos_np[:, 2] -= float(pos_np[:, 2].min())
    uv_np = np.asarray(uvs, dtype=np.float32)
    idx_np = np.asarray(indices, dtype=np.uint32)
    norm_np = _compute_smooth_vertex_normals(pos_np, idx_np, weld_tol=1e-6)
    return pos_np, norm_np, uv_np, idx_np, False


def _build_spiral_roll(
    radius: float = 0.050,
    height: float = 0.042,
    turns: float = 2.3,
    ribbon_w: float = 0.011,
    lod_factor: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Archimedean spiral Cinnamon Roll dough coil sitting flat at z=0..height."""
    R = max(0.01, float(radius))
    H = max(0.008, float(height))
    T_turns = max(1.0, float(turns))
    rw = max(0.003, min(float(ribbon_w), R * 0.48))

    n_steps = max(28, int(round(max(54, T_turns * 30) * lod_factor)))
    # Cross-section loop around dough ribbon (14 points -> flat baked bottom, pillowy domed top)
    n_sec = max(8, int(round(14 * lod_factor)))
    r_start = max(rw * 0.45, 0.003)
    r_end = max(r_start + 0.004, R - rw * 0.55)

    # Precompute spiral spine points and tangents
    centers: List[np.ndarray] = []
    rads_out: List[np.ndarray] = []
    tangents: List[np.ndarray] = []
    t_vals: List[float] = []

    for i in range(n_steps):
        t = i / (n_steps - 1)
        th = 2.0 * math.pi * T_turns * t
        r_c = r_start + (r_end - r_start) * t
        ct, st = math.cos(th), math.sin(th)
        centers.append(np.array([r_c * ct, r_c * st, 0.0], dtype=np.float64))
        rads_out.append(np.array([ct, st, 0.0], dtype=np.float64))
        t_vals.append(t)

    for i in range(n_steps):
        if i == 0:
            dv = centers[1] - centers[0]
        elif i == n_steps - 1:
            dv = centers[-1] - centers[-2]
        else:
            dv = centers[i + 1] - centers[i - 1]
        dlen = float(np.linalg.norm(dv)) or 1.0
        tangents.append(dv / dlen)

    # Cross-section profile in (local_out, local_z_norm): CCW when viewed along +tangent!
    # At angle=0 -> (+1, 0), angle=pi/2 -> (0, +1). Note (+T) x (+Z) = +N_out!
    sec_pts: List[Tuple[float, float]] = []
    for j in range(n_sec):
        frac = j / n_sec
        ang = 2.0 * math.pi * frac
        ca, sa = math.cos(ang), math.sin(ang)
        # Superellipse-like soft rectangular dough ribbon with flat base at z=0 and pillowed top dome
        if sa < 0.0:
            # Flat bottom with gentle rounded bottom corners
            s_off = max(-1.0, min(1.0, ca * 1.15))
            z_off = 0.08 * (1.0 + sa)
        else:
            s_off = max(-1.0, min(1.0, ca * 1.05))
            z_off = 0.08 + 0.92 * (sa ** 0.68)
        sec_pts.append((s_off, z_off))

    positions: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    for i in range(n_steps):
        t = t_vals[i]
        c_p = centers[i]
        T_v = tangents[i]
        # Normal perpendicular to spiral tangent in XY pointing outward
        N_out = np.array([T_v[1], -T_v[0], 0.0], dtype=np.float64)
        # Subtle baked swirl swell (center coil slightly prouder, outer tail tucks neatly)
        end_taper = 1.0
        if t < 0.08:
            end_taper = 0.55 + 0.45 * (t / 0.08)
        elif t > 0.88:
            end_taper = 1.0 - 0.35 * ((t - 0.88) / 0.12)
        hw = 0.54 * rw * end_taper
        h_local = H * (1.00 - 0.08 * t) * (0.85 + 0.15 * end_taper)

        for j in range(n_sec + 1):
            jp = j % n_sec
            s_off, z_off = sec_pts[jp]
            pt = c_p + (s_off * hw) * N_out
            pt_z = z_off * h_local
            positions.append((float(pt[0]), float(pt[1]), float(pt_z)))
            uvs.append((t * T_turns, j / n_sec))

    stride = n_sec + 1
    for i in range(n_steps - 1):
        for j in range(n_sec):
            a = i * stride + j
            b = (i + 1) * stride + j
            c = (i + 1) * stride + (j + 1)
            d = i * stride + (j + 1)
            # a->b is +T, b->c is +sec_angle (+Z on outer wall).
            # (+T) x (+Z) = +N_out -> [a, b, c, a, c, d] is OUTWARD CCW!
            indices.extend([a, b, c, a, c, d])

    # Cap start (i=0) and end (i=n_steps-1)
    for is_end in (False, True):
        si = n_steps - 1 if is_end else 0
        ring_base = si * stride
        cx = sum(positions[ring_base + j][0] for j in range(n_sec)) / n_sec
        cy = sum(positions[ring_base + j][1] for j in range(n_sec)) / n_sec
        cz = sum(positions[ring_base + j][2] for j in range(n_sec)) / n_sec
        c_idx = len(positions)
        positions.append((cx, cy, cz))
        uvs.append((1.0 if is_end else 0.0, 0.5))
        for j in range(n_sec):
            j1 = (j + 1) % n_sec
            if is_end:
                indices.extend([c_idx, ring_base + j, ring_base + j1])
            else:
                indices.extend([c_idx, ring_base + j1, ring_base + j])

    pos_np = np.asarray(positions, dtype=np.float32)
    z_min = float(pos_np[:, 2].min())
    z_max = float(pos_np[:, 2].max())
    if z_max > z_min + 1e-6:
        pos_np[:, 2] = (pos_np[:, 2] - z_min) * (H / (z_max - z_min))

    uv_np = np.asarray(uvs, dtype=np.float32)
    idx_np = np.asarray(indices, dtype=np.uint32)
    norm_np = _compute_smooth_vertex_normals(pos_np, idx_np, weld_tol=1e-6)
    return pos_np, norm_np, uv_np, idx_np, False


def _build_ruffled_cup(
    r_bot: float = 0.024,
    r_top: float = 0.038,
    height: float = 0.026,
    flutes: int = 28,
    flute_amp: float = 0.0028,
    lod_factor: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Crimped fluted puff-pastry tart cup at z=0..height with recessed hollow cavity."""
    rb = max(0.005, float(r_bot))
    rt = max(rb, float(r_top))
    h = max(0.005, float(height))
    n_flutes = max(6, int(flutes))
    f_amp = max(0.0, float(flute_amp))
    segs = max(28, int(round(max(64, n_flutes * 4) * lod_factor)))

    wall_t = max(0.0030, (rt - rb) * 0.24, f_amp * 1.4)
    wall_t = min(wall_t, rb * 0.65)
    z_cav = max(0.004, h * 0.24)
    crimp_drop = min(f_amp * 0.45, h * 0.12)

    # Profile stations: (r_base, z_base, flute_weight, z_crimp_weight)
    stations = [
        (0.0, 0.0, 0.0, 0.0),
        (rb * 0.92, 0.0, 0.25, 0.0),
        (rb, 0.0018, 0.40, 0.0),
        (rb + (rt - rb) * 0.35, h * 0.35, 0.65, 0.0),
        (rb + (rt - rb) * 0.72, h * 0.70, 0.88, 0.25),
        (rt, h - crimp_drop * 0.5, 1.00, 1.0),
        (max(0.004, rt - wall_t * 0.45), h - crimp_drop * 0.3, 0.95, 1.0),
        (max(0.003, rt - wall_t), h - crimp_drop * 0.6, 0.85, 0.8),
        (max(0.003, rb - wall_t * 0.85), z_cav + 0.002, 0.45, 0.0),
        (max(0.002, rb - wall_t), z_cav, 0.20, 0.0),
        (0.0, z_cav, 0.0, 0.0),
    ]

    positions: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    m = len(stations)
    for k, (r0, z0, fw, zw) in enumerate(stations):
        v_gltf = 1.0 - (k / (m - 1))
        for i in range(segs + 1):
            u = i / segs
            theta = 0.5 * math.pi + 2.0 * math.pi * u
            c_val = math.cos(n_flutes * theta)
            r_eff = max(0.0, r0 + fw * f_amp * c_val)
            z_eff = max(0.0, min(h, z0 + zw * crimp_drop * 0.5 * (c_val - 1.0)))
            positions.append((r_eff * math.cos(theta), r_eff * math.sin(theta), z_eff))
            uvs.append((u, v_gltf))

    stride = segs + 1
    for k in range(m - 1):
        r0 = stations[k][0]
        r1 = stations[k + 1][0]
        for i in range(segs):
            a = k * stride + i
            b = k * stride + (i + 1)
            c = (k + 1) * stride + (i + 1)
            d = (k + 1) * stride + i
            if r0 <= 1e-6:
                indices.extend([a, c, d])
            elif r1 <= 1e-6:
                indices.extend([a, b, c])
            else:
                indices.extend([a, b, c, a, c, d])

    pos_np = np.asarray(positions, dtype=np.float32)
    uv_np = np.asarray(uvs, dtype=np.float32)
    idx_np = np.asarray(indices, dtype=np.uint32)
    norm_np = _compute_smooth_vertex_normals(pos_np, idx_np, weld_tol=1e-6)
    return pos_np, norm_np, uv_np, idx_np, False


def _build_wave_sheet(
    width: float = 1.0,
    depth: float = 1.0,
    thick: float = 0.014,
    waves: int = 10,
    wave_amp: float = 0.035,
    slope_deg: float = 0.0,
    pinch_z: Optional[float] = None,
    pinch_scale: float = 0.25,
    height: Optional[float] = None,
    vertical: bool = False,
    lod_factor: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Solidified 3D sinusoidal pleated cloth mesh for corrugated awnings or tied curtains."""
    w = max(0.02, float(width))
    t_sheet = max(0.002, float(thick))
    n_waves = max(1, int(waves))
    amp = float(wave_amp)

    is_curtain = bool(vertical or (pinch_z is not None) or (height is not None))
    span_2 = max(0.02, float(height if height is not None else depth))

    if is_curtain and pinch_z is not None:
        # Ensure folds remain bold and unmerged across gathered curtain width
        n_eff = min(n_waves, max(5, int(round(w / 0.075))))
        amp_eff = max(amp, 0.048)
    else:
        n_eff = n_waves
        amp_eff = amp

    nu = max(24, int(round(max(40, n_eff * 10) * lod_factor)))
    nv = max(8, int(round((32 if is_curtain else 12) * lod_factor)))

    # Build mid-surface grid (nv+1 rows along V, nu+1 cols along U)
    mid_pts = np.zeros((nv + 1, nu + 1, 3), dtype=np.float64)
    for iv in range(nv + 1):
        v_frac = iv / nv  # 0 (back +Y / top +Z) -> 1 (front -Y / bottom -Z)
        for iu in range(nu + 1):
            u_frac = iu / nu
            x0 = (u_frac - 0.5) * w
            if is_curtain:
                z_val = (0.5 - v_frac) * span_2
                # Deep organ-pipe pleat harmonic (crisp forward ridges + recessed valleys)
                ph = 2.0 * math.pi * n_eff * u_frac
                pleat_shape = 0.84 * math.sin(ph) + 0.18 * math.sin(2.0 * ph - 0.5 * math.pi)
                x_val = x0
                y_val = amp_eff * pleat_shape
                if pinch_z is not None:
                    pz = float(pinch_z)
                    sigma = max(0.28 * span_2, 0.20)
                    g = math.exp(-((z_val - pz) / sigma) ** 2)
                    p_sc = max(0.14, min(1.0, float(pinch_scale)))
                    # Wide top gather -> graceful pinched waist -> sweeping flared skirt hem
                    hem_flare = 1.0 + 0.22 * max(0.0, (v_frac - 0.55) / 0.45) ** 1.35
                    x_val = x0 * hem_flare * (1.0 - (1.0 - p_sc) * g)
                    pleat_depth_mod = (1.0 - 0.20 * g) * (0.90 + 0.42 * (v_frac ** 1.2))
                    y_val = (amp_eff * pleat_depth_mod) * pleat_shape - 0.022 * g
                mid_pts[iv, iu] = (x_val, y_val, z_val)
            else:
                wave_val = amp_eff * math.sin(2.0 * math.pi * n_eff * u_frac)
                y_val = (0.5 - v_frac) * span_2
                mid_pts[iv, iu] = (x0, y_val, wave_val)

    # Rotate awning down toward -Y by +slope_deg around local X
    if not is_curtain and abs(float(slope_deg)) > 1e-5:
        rad_s = math.radians(float(slope_deg))
        cs, ss = math.cos(rad_s), math.sin(rad_s)
        y_old = mid_pts[:, :, 1].copy()
        z_old = mid_pts[:, :, 2].copy()
        mid_pts[:, :, 1] = y_old * cs - z_old * ss
        mid_pts[:, :, 2] = y_old * ss + z_old * cs

    # Compute mid-surface normals from finite differences:
    # dP/du points along +X; dP/dv points toward -Y (awning) or -Z (curtain).
    # Note: (+X) x (-Y) = -Z (bottom), so (-dP/dv) x (+dP/du) = (+Y) x (+X) = -Z? Wait:
    # Awning: +X x (+Y) = +Z (TOP)! Since v increases from +Y (0) to -Y (1), dP/dv ~ -Y.
    # (+dP/du) x (-dP/dv) = (+X) x (+Y) = +Z (TOP!).
    # Curtain: +X x (+Z) = -Y (FRONT facing room/camera!). Since v increases from +Z (0) to -Z (1), dP/dv ~ -Z.
    # (+dP/du) x (-dP/dv) = (+X) x (+Z) = -Y (FRONT!).
    dP_du = np.zeros_like(mid_pts)
    dP_du[:, 1:-1] = mid_pts[:, 2:] - mid_pts[:, :-2]
    dP_du[:, 0] = mid_pts[:, 1] - mid_pts[:, 0]
    dP_du[:, -1] = mid_pts[:, -1] - mid_pts[:, -2]

    dP_dv = np.zeros_like(mid_pts)
    dP_dv[1:-1, :] = mid_pts[2:, :] - mid_pts[:-2, :]
    dP_dv[0, :] = mid_pts[1, :] - mid_pts[0, :]
    dP_dv[-1, :] = mid_pts[-1, :] - mid_pts[-2, :]

    surf_n = np.cross(dP_du, -dP_dv)
    n_len = np.linalg.norm(surf_n, axis=2, keepdims=True)
    surf_n = surf_n / np.where(n_len > 1e-12, n_len, 1.0)

    ht = t_sheet * 0.5
    front_pts = mid_pts + ht * surf_n
    back_pts = mid_pts - ht * surf_n

    positions: List[Tuple[float, float, float]] = []
    normals: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    rows, cols = nv + 1, nu + 1

    # Front / Top face
    f_base = 0
    for iv in range(rows):
        v_frac = iv / nv
        for iu in range(cols):
            u_frac = iu / nu
            p = front_pts[iv, iu]
            n = surf_n[iv, iu]
            positions.append((float(p[0]), float(p[1]), float(p[2])))
            normals.append((float(n[0]), float(n[1]), float(n[2])))
            uvs.append((u_frac, v_frac))

    for iv in range(nv):
        for iu in range(nu):
            a = f_base + iv * cols + iu
            b = f_base + iv * cols + (iu + 1)
            c = f_base + (iv + 1) * cols + (iu + 1)
            d = f_base + (iv + 1) * cols + iu
            # a->d is +dv, a->b is +du. Wait: (+du) x (-dv) = +surf_n!
            # So (a->d) x (a->b) = (+dv) x (+du) = +surf_n! -> [a, d, b] -> [a, d, c, a, c, b]!
            indices.extend([a, d, c, a, c, b])

    # Back / Bottom face
    b_base = len(positions)
    for iv in range(rows):
        v_frac = iv / nv
        for iu in range(cols):
            u_frac = iu / nu
            p = back_pts[iv, iu]
            n = -surf_n[iv, iu]
            positions.append((float(p[0]), float(p[1]), float(p[2])))
            normals.append((float(n[0]), float(n[1]), float(n[2])))
            uvs.append((u_frac, v_frac))

    for iv in range(nv):
        for iu in range(nu):
            a = b_base + iv * cols + iu
            b = b_base + iv * cols + (iu + 1)
            c = b_base + (iv + 1) * cols + (iu + 1)
            d = b_base + (iv + 1) * cols + iu
            indices.extend([a, b, c, a, c, d])

    # Close all 4 perimeter edges with crisp outward edge normals
    def add_edge_strip(path_f: List[np.ndarray], path_b: List[np.ndarray], out_hint: np.ndarray) -> None:
        m_len = len(path_f)
        eb = len(positions)
        for k in range(m_len):
            uf = k / max(m_len - 1, 1)
            pf, pb = path_f[k], path_b[k]
            positions.append((float(pf[0]), float(pf[1]), float(pf[2])))
            normals.append((float(out_hint[0]), float(out_hint[1]), float(out_hint[2])))
            uvs.append((uf, 0.0))
            positions.append((float(pb[0]), float(pb[1]), float(pb[2])))
            normals.append((float(out_hint[0]), float(out_hint[1]), float(out_hint[2])))
            uvs.append((uf, 1.0))
        for k in range(m_len - 1):
            i0 = eb + 2 * k
            i1 = i0 + 1
            i2 = i0 + 3
            i3 = i0 + 2
            v0, v1, v3 = np.asarray(positions[i0]), np.asarray(positions[i1]), np.asarray(positions[i3])
            if np.dot(np.cross(v1 - v0, v3 - v0), out_hint) >= 0.0:
                indices.extend([i0, i1, i2, i0, i2, i3])
            else:
                indices.extend([i0, i3, i2, i0, i2, i1])

    top_hint = np.array([0.0, 0.0, 1.0]) if is_curtain else np.array([0.0, 1.0, 0.0])
    bot_hint = -top_hint
    add_edge_strip(list(front_pts[0, :]), list(back_pts[0, :]), top_hint)
    add_edge_strip(list(front_pts[-1, :]), list(back_pts[-1, :]), bot_hint)
    add_edge_strip(list(front_pts[:, 0]), list(back_pts[:, 0]), np.array([-1.0, 0.0, 0.0]))
    add_edge_strip(list(front_pts[:, -1]), list(back_pts[:, -1]), np.array([1.0, 0.0, 0.0]))

    return (
        np.asarray(positions, dtype=np.float32),
        np.asarray(normals, dtype=np.float32),
        np.asarray(uvs, dtype=np.float32),
        np.asarray(indices, dtype=np.uint32),
        False,
    )


def _build_cherry_fruit(
    radius: float = 0.014,
    lod_factor: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Realistic heart-dimpled glazed cherry with concave top stem cavity, resting at z=0."""
    r = max(0.003, float(radius))
    segs = max(14, int(round(28 * lod_factor)))
    rgs = max(10, int(round(18 * lod_factor)))

    positions: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    for k in range(rgs + 1):
        t = k / rgs  # 0 bottom -> 1 top stem cavity center
        phi = -0.5 * math.pi + math.pi * t
        cp, sp = math.cos(phi), math.sin(phi)
        v_gltf = 1.0 - t

        # Flattened apple-heart curve + deep indented top stem cavity
        xy_bulge = 1.08 + 0.08 * math.sin(math.pi * t) - 0.06 * (1.0 - t)
        stem_dimple = 0.42 * r * math.exp(-(((1.0 - t) / 0.22) ** 2))
        pz = r * (0.88 * sp + 0.08 * math.sin(2.0 * math.pi * t)) - stem_dimple

        for i in range(segs + 1):
            u = i / segs
            theta = 0.5 * math.pi + 2.0 * math.pi * u
            ct, st = math.cos(theta), math.sin(theta)
            # Subtle 2-lobed heart cleft
            cleft = 1.0 - 0.055 * (sp * sp) * (0.5 + 0.5 * math.cos(2.0 * theta))
            r_xy = r * cp * xy_bulge * cleft
            positions.append((r_xy * ct, r_xy * st, pz))
            uvs.append((u, v_gltf))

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

    pos_np = np.asarray(positions, dtype=np.float32)
    pos_np[:, 2] -= float(pos_np[:, 2].min())
    uv_np = np.asarray(uvs, dtype=np.float32)
    idx_np = np.asarray(indices, dtype=np.uint32)
    norm_np = _compute_smooth_vertex_normals(pos_np, idx_np, weld_tol=1e-6)
    norm_np[:stride] = np.array([0.0, 0.0, -1.0], dtype=np.float32)
    norm_np[rgs * stride :] = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    return pos_np, norm_np, uv_np, idx_np, False


def _build_bow_ribbon(
    width: float = 0.14,
    height: float = 0.06,
    depth: float = 0.04,
    lod_factor: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Couture multi-part 3D satin bow: tapered cinched knot waist, fuller S-curved folded loops & notched tails."""
    w = max(0.02, float(width))
    h = max(0.01, float(height))
    d = max(0.01, float(depth))
    thick = max(0.0018, d * 0.075)

    parts: List[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = []

    # 1. Tapered cinched center satin knot wrap (hour-glass pinched waist wrapped around loop roots)
    n_knot = max(8, int(round(14 * lod_factor)))
    k_centers: List[Vec3] = []
    k_ups: List[Vec3] = []
    k_widths: List[float] = []
    for i in range(n_knot):
        t = i / (n_knot - 1)
        ang = math.pi * (t - 0.5)  # -pi/2 .. +pi/2 wrapping front (-Y) around top/bottom
        y_k = -d * 0.06 - d * 0.24 * math.cos(ang)
        z_k = h * 0.06 + (h * 0.19) * math.sin(ang)
        k_centers.append((0.0, y_k, z_k))
        k_ups.append((0.0, -math.cos(ang), math.sin(ang)))
        # Cinched narrow waist at center (t=0.5), flaring cleanly at top & bottom tuck
        waist = 0.68 + 0.36 * (abs(2.0 * t - 1.0) ** 1.35)
        k_widths.append(w * 0.16 * waist)
    parts.append(_sweep_ribbon_curve(k_centers, k_ups, k_widths, thick * 1.45))

    # 2. Left (-X) & Right (+X) fuller S-curved folded satin loops
    n_loop = max(16, int(round(30 * lod_factor)))
    for sign in (-1.0, 1.0):
        l_centers: List[Vec3] = []
        l_ups: List[Vec3] = []
        l_widths: List[float] = []
        for i in range(n_loop):
            t = i / (n_loop - 1)
            ang = 2.0 * math.pi * t
            # Fuller billowing S-curved loop: wide rounded outer ear + soft inner fold pinch
            s_half = math.sin(0.5 * ang)
            fold_s = 0.14 * math.sin(2.0 * ang) * s_half
            x_c = sign * (w * 0.48) * (s_half ** 0.92)
            z_c = h * 0.06 + (h * 0.33) * (math.sin(ang) * (0.62 + 0.38 * s_half) - 0.16 * fold_s)
            y_c = -d * 0.08 - (d * 0.45) * (s_half * (0.82 + 0.18 * math.cos(ang)) + 0.10 * math.cos(2.0 * ang) * s_half)
            l_centers.append((x_c, y_c, z_c))
            # Normal twists gracefully through loop fold so satin specular highlights catch the curve
            l_ups.append((sign * 0.28 * math.cos(ang), -0.68, 0.68))
            # Tightly pleated pinch inside knot (t=0,1), full billowing crown across outer ear (t=0.5)
            flare = 0.22 + 0.86 * (math.sin(math.pi * t) ** 0.62)
            l_widths.append(h * 0.46 * flare)
        parts.append(_sweep_ribbon_curve(l_centers, l_ups, l_widths, thick))

    # 3. Twin draped S-curved notched swallowtail ribbon tails
    n_tail = max(9, int(round(16 * lod_factor)))
    for sign in (-1.0, 1.0):
        t_centers: List[Vec3] = []
        t_ups: List[Vec3] = []
        t_widths: List[float] = []
        for i in range(n_tail):
            t = i / (n_tail - 1)
            x_c = sign * (w * 0.035 + w * 0.30 * (t ** 1.05) + w * 0.02 * math.sin(2.0 * math.pi * t))
            z_c = h * 0.04 - h * 0.58 * t
            y_c = -d * 0.05 - d * 0.24 * math.sin(math.pi * t) + d * 0.06 * math.sin(2.0 * math.pi * t)
            t_centers.append((x_c, y_c, z_c))
            t_ups.append((sign * (0.10 + 0.14 * math.sin(math.pi * t)), -0.95, 0.24))
            t_widths.append(h * (0.18 + 0.24 * (t ** 0.85)))
        parts.append(
            _sweep_ribbon_curve(
                t_centers,
                t_ups,
                t_widths,
                thick * 0.90,
                notch_end=h * 0.12,
            )
        )

    pos_all, norm_all, uv_all, idx_all = _merge_mesh_parts(parts)
    z_mid = 0.5 * (float(pos_all[:, 2].min()) + float(pos_all[:, 2].max()))
    pos_all[:, 2] -= z_mid
    return pos_all, norm_all, uv_all, idx_all, False


def _build_botanical_shrub(
    height: float = 0.65,
    spread: float = 0.35,
    seed: int = 42,
    leaves: int = 85,
    leaf_start_frac: float = 0.22,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Multi-tier branching fronds with curved V-folded serrated botanical leaves rooted at z=0."""
    H = max(0.08, float(height))
    S = max(0.05, float(spread))
    n_leaves = max(12, int(leaves))
    z_lo = max(0.04, min(0.72, float(leaf_start_frac))) * H
    rng = random.Random(int(seed))

    parts: List[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = []

    # 1. Central branching stem + multi-tier lush canopy boughs (fully clothed in leaf clusters)
    n_fronds = 7 if H > 1.2 else 5
    frond_paths: List[List[Vec3]] = []
    trunk_top = (rng.uniform(-0.02, 0.02) * S, rng.uniform(-0.02, 0.02) * S, H * 0.40)
    t_pos, t_norm, t_uv, t_idx, _ = _build_tube_curve(
        [(0.0, 0.0, 0.0), (0.0, 0.0, H * 0.06), (trunk_top[0] * 0.4, trunk_top[1] * 0.4, H * 0.22), trunk_top],
        radius=max(0.006, S * 0.032),
        radius_end=max(0.003, S * 0.016),
        segments=6,
    )
    parts.append((t_pos, t_norm, t_uv, t_idx))

    for fi in range(n_fronds):
        az = (2.0 * math.pi * fi) / n_fronds + rng.uniform(-0.18, 0.18)
        tier_frac = 0.58 + 0.34 * ((fi % 3) / 2.0) if fi > 0 else 0.92
        reach = S * (0.20 if fi == 0 else rng.uniform(0.46, 0.68))
        z_start = H * (0.32 if fi == 0 else rng.uniform(max(leaf_start_frac, 0.22), 0.40))
        p0 = (trunk_top[0] * 0.7, trunk_top[1] * 0.7, z_start)
        p1 = (reach * 0.46 * math.cos(az), reach * 0.46 * math.sin(az), 0.5 * (z_start + H * tier_frac) + 0.05 * H)
        p2 = (reach * 0.88 * math.cos(az + 0.06), reach * 0.88 * math.sin(az + 0.06), H * tier_frac)
        frond_paths.append([p0, p1, p2])
        b_pos, b_norm, b_uv, b_idx, _ = _build_tube_curve(
            [p0, p1, p2],
            radius=max(0.003, S * 0.014),
            radius_end=max(0.0015, S * 0.005),
            segments=5,
        )
        parts.append((b_pos, b_norm, b_uv, b_idx))

    # 2. Curved, V-folded, serrated-margin botanical leaf blade (14 verts, 16 tris):
    # Tip extends along +Y_loc in [0..1], serrated edge along +-X_loc, V-fold & graceful arch droop along Z_loc.
    raw_verts = [
        (0.00, 0.00, 0.00),    # 0 petiole base
        (0.18, -0.34, 0.08),   # 1 L tooth 1
        (0.18, 0.00, 0.02),    # 2 spine 1
        (0.18, 0.34, 0.08),    # 3 R tooth 1
        (0.32, -0.26, 0.09),   # 4 L notch 1
        (0.32, 0.26, 0.09),    # 5 R notch 1
        (0.48, -0.48, 0.12),   # 6 L tooth 2 (widest serrated lobe)
        (0.48, 0.00, 0.01),    # 7 spine 2
        (0.48, 0.48, 0.12),    # 8 R tooth 2
        (0.64, -0.30, 0.06),   # 9 L notch 2
        (0.64, 0.30, 0.06),    # 10 R notch 2
        (0.80, -0.32, 0.00),   # 11 L tooth 3
        (0.80, 0.00, -0.08),   # 12 spine 3 (drooping arch)
        (0.80, 0.32, 0.00),    # 13 R tooth 3
        (1.00, 0.00, -0.22),   # 14 curved pointed tip
    ]
    raw_uvs = [
        (0.50, 1.00),
        (0.16, 0.82), (0.50, 0.82), (0.84, 0.82),
        (0.24, 0.68), (0.76, 0.68),
        (0.02, 0.52), (0.50, 0.52), (0.98, 0.52),
        (0.20, 0.36), (0.80, 0.36),
        (0.18, 0.20), (0.50, 0.20), (0.82, 0.20),
        (0.50, 0.00),
    ]
    raw_tris = [
        (0, 2, 1), (0, 3, 2),
        (1, 2, 4), (2, 7, 4), (4, 7, 6),
        (2, 3, 5), (2, 5, 7), (5, 8, 7),
        (6, 7, 9), (7, 12, 9), (9, 12, 11),
        (7, 8, 10), (7, 10, 12), (10, 13, 12),
        (11, 12, 14), (12, 13, 14),
    ]

    # Scale leaf size & crown density proportionally so large street trees are lush, never bare sticks!
    leaf_len_base = max(0.055, min(0.42, 0.16 * H))
    leaf_w_base = leaf_len_base * 0.52

    leaf_positions: List[Tuple[float, float, float]] = []
    leaf_uvs: List[Tuple[float, float]] = []
    leaf_indices: List[int] = []

    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    for li in range(n_leaves):
        path = frond_paths[li % n_fronds]
        # Bias toward outer 65% of each bough so branch tips are richly clothed in foliage
        u_twig = rng.uniform(0.32, 1.06)
        t_clamped = min(1.0, max(0.0, u_twig))
        omt = 1.0 - t_clamped
        bx = omt * omt * path[0][0] + 2.0 * omt * t_clamped * path[1][0] + t_clamped * t_clamped * path[2][0]
        by = omt * omt * path[0][1] + 2.0 * omt * t_clamped * path[1][1] + t_clamped * t_clamped * path[2][1]
        bz = omt * omt * path[0][2] + 2.0 * omt * t_clamped * path[1][2] + t_clamped * t_clamped * path[2][2]

        phi = li * golden_angle + rng.uniform(-0.35, 0.35)
        r_jit = rng.uniform(0.01, 0.20) * S
        z_jit = rng.uniform(-0.08, 0.12) * H

        ox = bx + r_jit * math.cos(phi)
        oy = by + r_jit * math.sin(phi)
        oz = max(z_lo, min(H * 0.98, bz + z_jit))

        r_xy = math.hypot(ox, oy)
        if r_xy > S * 0.92:
            scale_r = (S * 0.92) / r_xy
            ox *= scale_r
            oy *= scale_r

        yaw = math.atan2(oy, ox) + rng.uniform(-0.85, 0.85) - 0.5 * math.pi
        pitch = rng.uniform(0.12, 0.64)
        roll = rng.uniform(-0.48, 0.48)

        cy, sy = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)
        cr, sr = math.cos(roll), math.sin(roll)

        Rz = np.array([[cy, -sy, 0.0], [sy, cy, 0.0], [0.0, 0.0, 1.0]])
        Rx = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]])
        Ry = np.array([[cr, 0.0, sr], [0.0, 1.0, 0.0], [-sr, 0.0, cr]])
        R_leaf = Rz @ Rx @ Ry

        sc = rng.uniform(0.74, 1.22) * (1.08 - 0.22 * t_clamped)
        l_len = leaf_len_base * sc
        l_w = leaf_w_base * sc
        l_h = l_len * 0.34

        base_v = len(leaf_positions)
        for yn, xn, zn in raw_verts:
            v_loc = np.array([xn * l_w, yn * l_len, zn * l_h], dtype=np.float64)
            v_w = R_leaf @ v_loc
            leaf_positions.append((float(ox + v_w[0]), float(oy + v_w[1]), float(oz + v_w[2])))
        leaf_uvs.extend(raw_uvs)
        for t0, t1, t2 in raw_tris:
            leaf_indices.extend([base_v + t0, base_v + t1, base_v + t2])

    l_pos_np = np.asarray(leaf_positions, dtype=np.float32)
    l_uv_np = np.asarray(leaf_uvs, dtype=np.float32)
    l_idx_np = np.asarray(leaf_indices, dtype=np.uint32)
    l_norm_np = _compute_smooth_vertex_normals(l_pos_np, l_idx_np, weld_tol=None)
    parts.append((l_pos_np, l_norm_np, l_uv_np, l_idx_np))

    pos_all, norm_all, uv_all, idx_all = _merge_mesh_parts(parts)
    return pos_all, norm_all, uv_all, idx_all, False


def _build_drip_crown(
    radius: float = 0.09,
    height: float = 0.045,
    drips: int = 12,
    drop_min: float = 0.015,
    drop_max: float = 0.042,
    thick: float = 0.004,
    rim_h: float = 0.010,
    wave_amp: float = 0.002,
    dome_r: Optional[float] = None,
    dome_h: Optional[float] = None,
    flare: float = 0.0,
    seed: int = 7,
    lod_factor: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Thick viscous 3D glaze crown cap with smoothly lofted bulbous teardrop icicle drips."""
    R = max(0.005, float(radius))
    H = max(0.004, float(height))
    n_drips = max(3, int(drips))
    t_thick = max(0.001, float(thick))
    rim = max(0.0015, float(rim_h))
    d_min = max(0.002, float(drop_min))
    d_max = max(d_min, float(drop_max))
    w_amp = float(wave_amp)
    fl = float(flare)

    segs = max(36, int(round(max(72, n_drips * 8) * lod_factor)))
    n_cap = max(6, int(round(10 * lod_factor)))
    n_drop = max(6, int(round(10 * lod_factor)))
    n_lip = max(3, int(round(4 * lod_factor)))
    n_in_drop = max(4, int(round(6 * lod_factor)))
    n_in_cap = max(4, int(round(6 * lod_factor)))

    rng = random.Random(int(seed))
    drip_centers: List[Tuple[float, float, float]] = []
    for k in range(n_drips):
        th_k = (2.0 * math.pi * (k + 0.5 + rng.uniform(-0.18, 0.18))) / n_drips
        if k == 0:
            len_k = d_max
        elif k == n_drips // 2:
            len_k = d_min
        else:
            len_k = rng.uniform(d_min, d_max)
        sig_k = (2.0 * math.pi / n_drips) * rng.uniform(0.22, 0.30)
        drip_centers.append((th_k, len_k, sig_k))

    use_dome_curv = dome_r is not None and dome_h is not None and float(dome_r) > R + 1e-5 and float(dome_h) > 1e-5
    if use_dome_curv:
        dr_val = float(dome_r)
        dh_val = float(dome_h)
        z0_dome = dh_val * math.sqrt(max(0.0, 1.0 - (R / dr_val) ** 2))
    else:
        dr_val, dh_val, z0_dome = R, H, 0.0

    def skirt_radius_at(z_rel: float) -> float:
        if use_dome_curv:
            z_d = max(0.0, z0_dome + z_rel)
            if z_d >= dh_val:
                return R
            return max(R, dr_val * math.sqrt(max(0.0, 1.0 - (z_d / dh_val) ** 2)))
        return max(1e-4, R + fl * max(0.0, -z_rel))

    t_cap_thick = min(t_thick, H * 0.65)
    H_in = max(0.0005, H - t_cap_thick)

    # Ring counts along closed profile loop (from outer apex -> outer lip -> inner lip -> inner apex)
    n_stations = (n_cap + 1) + n_drop + n_lip + n_in_drop + n_in_cap
    positions: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    # Build station-by-station so theta stride is inner loop (matching standard lathe/dome indexing)
    # Wait: fill ring grid (n_stations, segs + 1) directly for clean indexing!
    grid_r = np.zeros((n_stations, segs + 1), dtype=np.float64)
    grid_z = np.zeros((n_stations, segs + 1), dtype=np.float64)

    for i in range(segs + 1):
        u = i / segs
        theta = 0.5 * math.pi + 2.0 * math.pi * u

        drop_sum = 0.0
        for th_k, len_k, sig_k in drip_centers:
            da = ((theta - th_k + math.pi) % (2.0 * math.pi)) - math.pi
            g_k = math.exp(-0.5 * (da / sig_k) ** 2)
            drop_sum += len_k * (g_k ** 1.18)

        drop_clamped = min(d_max * 1.15, drop_sum)
        drip_w = min(1.0, drop_clamped / max(d_max, 1e-6))
        z_bot = -rim - drop_clamped + w_amp * 0.65 * math.sin(n_drips * 2.0 * theta + 0.35)
        z_bot = min(-0.001, z_bot)

        # Tip bulbous viscous swelling
        tip_thick = t_thick * (1.0 + 0.52 * drip_w)
        r_bot = skirt_radius_at(z_bot)

        s_idx = 0
        # 1. Outer cap: apex (0, H) down to rim (R + t_thick, 0)
        for k in range(n_cap + 1):
            tc = k / n_cap
            phi = 0.5 * math.pi * (1.0 - tc)
            cp, sp = math.cos(phi), math.sin(phi)
            wave_t = w_amp * 0.45 * math.sin(n_drips * theta) * (math.sin(math.pi * tc) ** 1.2)
            r_b = R * cp
            z_b = H_in * sp
            # Outward offset along dome normal
            nx_b = cp / max(R, 1e-5)
            nz_b = sp / max(H_in, 1e-5)
            nlen = math.hypot(nx_b, nz_b) or 1.0
            nx_b /= nlen
            nz_b /= nlen
            loc_t = t_cap_thick * (1.0 - tc) + t_thick * tc
            if k == 0:
                grid_r[s_idx, i] = 0.0
                grid_z[s_idx, i] = H
            else:
                grid_r[s_idx, i] = max(0.0, r_b + (loc_t + wave_t) * nx_b)
                grid_z[s_idx, i] = z_b + (loc_t + wave_t) * nz_b
            s_idx += 1

        # 2. Outer skirt & bulbous teardrop drip wall (z from ~0 down to z_bot)
        z_rim_out = grid_z[s_idx - 1, i]
        r_rim_out = grid_r[s_idx - 1, i]
        for k in range(1, n_drop + 1):
            td = k / n_drop
            z_val = z_rim_out * (1.0 - td) + z_bot * td
            r_b = skirt_radius_at(z_val)
            # Neck pinches gently (0.86), then swells smoothly into bulbous droplet tip
            neck_mod = 0.86 + 0.14 * math.cos(math.pi * min(1.0, td / 0.55))
            bulb = 0.52 * drip_w * (math.sin(0.5 * math.pi * max(0.0, (td - 0.30) / 0.70)) ** 1.4)
            loc_t = t_thick * neck_mod + t_thick * bulb
            r_out = r_b + loc_t
            if k == 1:
                r_out = 0.6 * r_out + 0.4 * r_rim_out
            grid_r[s_idx, i] = max(1e-4, r_out)
            grid_z[s_idx, i] = z_val
            s_idx += 1

        # 3. Rounded semicircular bulbous bottom bead wrapping from outer lip -> bottom -> inner contact
        r_outer_end = grid_r[s_idx - 1, i]
        lip_rad = max(0.0004, 0.5 * (r_outer_end - r_bot))
        r_lip_c = r_bot + lip_rad
        for k in range(1, n_lip + 1):
            ang_l = math.pi * (k / n_lip)  # 0 (outer) -> pi/2 (bottom) -> pi (inner)
            grid_r[s_idx, i] = max(1e-4, r_lip_c + lip_rad * math.cos(ang_l))
            grid_z[s_idx, i] = z_bot - lip_rad * math.sin(ang_l)
            s_idx += 1

        # 4. Inner skirt rising from (r_bot, z_bot) back up to (R, 0)
        for k in range(1, n_in_drop + 1):
            tu = k / n_in_drop
            z_val = z_bot * (1.0 - tu)
            grid_r[s_idx, i] = skirt_radius_at(z_val)
            grid_z[s_idx, i] = z_val
            s_idx += 1

        # 5. Inner dome ceiling rising from (R, 0) to inner apex (0, H_in)
        for k in range(1, n_in_cap + 1):
            tc = k / n_in_cap
            phi = 0.5 * math.pi * tc
            if k == n_in_cap:
                grid_r[s_idx, i] = 0.0
                grid_z[s_idx, i] = H_in
            else:
                grid_r[s_idx, i] = R * math.cos(phi)
                grid_z[s_idx, i] = H_in * math.sin(phi)
            s_idx += 1

    # Emit vertices (theta = 0.5*pi + 2*pi*u so u=0.5 faces -Y)
    for k in range(n_stations):
        v_gltf = k / (n_stations - 1)
        for i in range(segs + 1):
            u = i / segs
            theta = 0.5 * math.pi + 2.0 * math.pi * u
            r_val = grid_r[k, i]
            z_val = grid_z[k, i]
            positions.append((float(r_val * math.cos(theta)), float(r_val * math.sin(theta)), float(z_val)))
            uvs.append((u, v_gltf))

    stride = segs + 1
    for k in range(n_stations - 1):
        for i in range(segs):
            a = k * stride + i
            b = k * stride + (i + 1)
            c = (k + 1) * stride + (i + 1)
            d = (k + 1) * stride + i
            if k == 0:
                indices.extend([a, d, c])
            elif k == n_stations - 2:
                indices.extend([a, c, b])
            else:
                indices.extend([a, c, b, a, d, c])

    pos_np = np.asarray(positions, dtype=np.float32)
    uv_np = np.asarray(uvs, dtype=np.float32)
    idx_np = np.asarray(indices, dtype=np.uint32)
    norm_np = _compute_smooth_vertex_normals(pos_np, idx_np, weld_tol=1e-6)
    # Fix outer & inner pole normals strictly along +Z / -Z
    norm_np[:stride] = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    norm_np[(n_stations - 1) * stride :] = np.array([0.0, 0.0, -1.0], dtype=np.float32)
    return pos_np, norm_np, uv_np, idx_np, False


def _build_tufted_cushion(
    size: Vec3 = (1.2, 0.14, 0.55),
    cols: int = 6,
    rows: int = 1,
    depth: float = 0.014,
    bevel: float = 0.018,
    style: str = "quilted",
    face_axis: str = "-Y",
    double_sided: bool = False,
    lod_factor: float = 1.0,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, bool]:
    """Plush quilted upholstery cushion with pinched tuft dimple pockets, star creases, and convex pillow puffs."""
    raw_w, raw_d, raw_h = float(size[0]), float(size[1]), float(size[2])
    fa = str(face_axis).upper()
    if fa in ("+Z", "Z"):
        # Build with tufted face as local -Y (X=w, Z=d_depth, Y=h_thick), then rotate to +Z at end
        w, d, h = raw_w, raw_h, raw_d
    else:
        w, d, h = raw_w, raw_d, raw_h

    w = max(0.02, w)
    d = max(0.012, d)
    h = max(0.02, h)
    nc = max(1, int(cols))
    nr = max(1, int(rows))
    bev = min(max(0.002, float(bevel)), w * 0.32, h * 0.32, d * 0.44)
    t_dep = min(max(0.001, float(depth)), d * 0.42)

    hx, hy, hz = w * 0.5, d * 0.5, h * 0.5
    ix, iy, iz = max(0.0, hx - bev), max(0.0, hy - bev), max(0.0, hz - bev)

    nu_flat = max(18, min(96, int(round(max(24, nc * 10) * lod_factor))))
    nv_flat = max(14, min(48, int(round(max(16, nr * 10) * lod_factor))))
    n_bev = max(2, min(5, int(round(4 * lod_factor))))

    st_mode = str(style).lower()

    def _tuft_disp(u: float, v: float) -> float:
        """Displacement along outward front normal (-Y -> negative Y, +Y -> positive Y).
        Returns displacement in [-t_dep, +0.55*t_dep] that smoothly vanishes at perimeter u/v=0,1.
        """
        # Smooth perimeter cushion boundary taper
        eu = min(u, 1.0 - u)
        ev = min(v, 1.0 - v)
        edge_w = min(1.0, eu / 0.04) * min(1.0, ev / 0.06)
        edge_s = edge_w * edge_w * (3.0 - 2.0 * edge_w)

        uc = (u * nc) % 1.0
        vc = (v * nr) % 1.0

        # Convex pillowed swell inside each cell
        puff_u = math.sin(math.pi * uc) ** 0.72
        puff_v = math.sin(math.pi * vc) ** 0.72
        puff = puff_u * puff_v

        if st_mode == "channel":
            # Pure deeply pinched vertical channels
            seam_u = min(uc, 1.0 - uc)
            interior_u = min(1.0, min(u, 1.0 - u) * nc * 2.0)
            seam_groove = math.exp(-((seam_u / 0.08) ** 2)) * interior_u
            disp = 0.55 * puff_u * (0.4 + 0.6 * puff_v) - 0.85 * seam_groove
            return t_dep * disp * edge_s

        # Quilted seam grooves between cells (excluding outer cushion border)
        seam_u = min(uc, 1.0 - uc)
        seam_v = min(vc, 1.0 - vc)
        in_u = 1.0 if (0.5 / nc) < u < (1.0 - 0.5 / nc) else 0.0
        in_v = 1.0 if (0.5 / nr) < v < (1.0 - 0.5 / nr) else 0.0
        groove_u = math.exp(-((seam_u / 0.085) ** 2)) * in_u
        groove_v = math.exp(-((seam_v / 0.11) ** 2)) * in_v if nr > 1 else 0.0
        seam_groove = max(groove_u, groove_v)

        # Pinched central button pocket + 4 radiating star creases per cell
        du = (uc - 0.5) * (1.0 if nc >= nr else (nc / max(1, nr)))
        dv = (vc - 0.5) * (1.0 if nr >= nc else (nr / max(1, nc)))
        r_btn = math.hypot(du, dv)
        pocket = math.exp(-((r_btn / 0.145) ** 1.6))

        # 4 delicate radiating star-fold creases from button toward cell corners
        diag1 = abs(du - dv)
        diag2 = abs(du + dv)
        crease_d = max(math.exp(-((diag1 / 0.045) ** 2)), math.exp(-((diag2 / 0.045) ** 2)))
        crease_fade = math.exp(-((r_btn / 0.36) ** 2)) * (1.0 - math.exp(-((r_btn / 0.05) ** 2)))

        if st_mode == "diamond" and nr >= 2:
            # Additional diamond tuft crease emphasis
            disp = 0.62 * puff - 0.98 * pocket - 0.55 * seam_groove - 0.32 * crease_d * crease_fade
        else:
            disp = 0.58 * puff - 0.95 * pocket - 0.68 * seam_groove - 0.24 * crease_d * crease_fade

        # Shift slightly inward so outer pillow crowns sit cleanly near target dimension
        return t_dep * (disp - 0.22) * edge_s

    def axis_samples(c: float, n_flat: int) -> List[Tuple[float, float, float]]:
        # Returns (core_coord, norm_offset, frac_0_to_1)
        out: List[Tuple[float, float, float]] = []
        for k in range(n_bev):
            t = 1.0 - (k / n_bev)
            out.append((-c, -math.tan(t * math.pi * 0.25), 0.0))
        for k in range(n_flat + 1):
            f = k / n_flat
            out.append((-c + 2.0 * c * f, 0.0, f))
        for k in range(1, n_bev + 1):
            t = k / n_bev
            out.append((+c, math.tan(t * math.pi * 0.25), 1.0))
        return out

    xs = axis_samples(ix, nu_flat)
    ys = axis_samples(iy, 2)
    zs = axis_samples(iz, nv_flat)

    positions: List[Tuple[float, float, float]] = []
    uvs: List[Tuple[float, float]] = []
    indices: List[int] = []

    face_defs = [
        ("y", "z", +1.0, ix, +1.0),
        ("y", "z", -1.0, -ix, -1.0),
        ("x", "z", -1.0, iy, +1.0),    # +Y back
        ("x", "z", +1.0, -iy, -1.0),   # -Y front (tufted!)
        ("x", "y", +1.0, iz, +1.0),
        ("x", "y", +1.0, -iz, -1.0),
    ]
    axis_map = {"x": xs, "y": ys, "z": zs}

    for u_ax, v_ax, u_sign, w_core, w_off in face_defs:
        u_list = axis_map[u_ax] if u_sign > 0 else list(reversed(axis_map[u_ax]))
        v_list = axis_map[v_ax]
        if u_ax == "x" and v_ax == "y" and w_off < 0:
            v_list = list(reversed(v_list))

        is_front = (u_ax == "x" and v_ax == "z" and w_off < 0)
        is_back = (u_ax == "x" and v_ax == "z" and w_off > 0)

        nu = len(u_list)
        nv = len(v_list)
        base = len(positions)

        for iv, (vc, vo, vf) in enumerate(v_list):
            for iu, (uc, uo, uf) in enumerate(u_list):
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
                px, py, pz = cx + bev * nx, cy + bev * ny, cz + bev * nz

                if is_front and abs(uo) < 1e-6 and abs(vo) < 1e-6:
                    py -= _tuft_disp(uf, vf)
                elif is_back and double_sided and abs(uo) < 1e-6 and abs(vo) < 1e-6:
                    py += _tuft_disp(1.0 - uf, vf)

                positions.append((px, py, pz))
                uvs.append((iu / (nu - 1), 1.0 - iv / (nv - 1)))

        for iv in range(nv - 1):
            for iu in range(nu - 1):
                a = base + iv * nu + iu
                b = base + iv * nu + (iu + 1)
                c = base + (iv + 1) * nu + (iu + 1)
                d = base + (iv + 1) * nu + iu
                indices.extend([a, b, c, a, c, d])

    pos_np = np.asarray(positions, dtype=np.float32)
    uv_np = np.asarray(uvs, dtype=np.float32)
    idx_np = np.asarray(indices, dtype=np.uint32)

    if fa in ("+Z", "Z"):
        # Rotate +90 deg around X? Wait: local -Y -> +Z requires Rx(-90): (x, y, z) -> (x, z, -y)!
        # Let's check det: det([[1,0,0],[0,0,1],[0,-1,0]]) = +1 (right-handed!).
        y_old = pos_np[:, 1].copy()
        z_old = pos_np[:, 2].copy()
        pos_np[:, 1] = z_old
        pos_np[:, 2] = -y_old

    norm_np = _compute_smooth_vertex_normals(pos_np, idx_np, weld_tol=1e-6)
    return pos_np, norm_np, uv_np, idx_np, False


# ---------------------------------------------------------------------------
# UV Projection Engine (glTF 2.0 Top-to-Bottom Convention)
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def _translucent_decal_materials() -> frozenset[str]:
    """Return material keys that use translucent RGBA decals (must never project onto back faces)."""
    mats = build_default_materials()
    return frozenset(
        k
        for k, spec in mats.items()
        if spec.texture_file and (spec.alpha < 0.99 or "neon" in spec.texture_file.lower())
    )


def _apply_uv_projection(
    pos: np.ndarray,
    norm: np.ndarray,
    uv_raw: np.ndarray,
    uv_mode: str,
    uv_scale: Vec2,
    supports_box_uv: bool,
    *,
    single_front: bool = False,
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
        ax = np.abs(norm[:, 0])
        ay = np.abs(norm[:, 1])
        az = np.abs(norm[:, 2])

        dom_x = (ax >= ay) & (ax >= az)
        dom_y = (~dom_x) & (ay >= az)
        dom_z = ~(dom_x | dom_y)

        nx_pos = dom_x & (norm[:, 0] >= 0.0)
        nx_neg = dom_x & (norm[:, 0] < 0.0)
        uv[nx_pos, 0] = (pos[nx_pos, 1] - pmin[1]) * su
        uv[nx_neg, 0] = (pmax[1] - pos[nx_neg, 1]) * su
        uv[dom_x, 1] = (pmax[2] - pos[dom_x, 2]) * sv

        ny_neg = dom_y & (norm[:, 1] <= 0.0)
        ny_pos = dom_y & (norm[:, 1] > 0.0)
        uv[ny_neg, 0] = (pos[ny_neg, 0] - pmin[0]) * su
        uv[ny_pos, 0] = (pmax[0] - pos[ny_pos, 0]) * su
        uv[dom_y, 1] = (pmax[2] - pos[dom_y, 2]) * sv

        uv[dom_z, 0] = (pos[dom_z, 0] - pmin[0]) * su
        uv[dom_z, 1] = (pmax[1] - pos[dom_z, 1]) * sv
        return uv

    if uv_mode in ("fit_front", "fit_front_single"):
        ax = np.abs(norm[:, 0])
        ay = np.abs(norm[:, 1])
        az = np.abs(norm[:, 2])
        dom_x = (ax > ay) & (ax >= az)
        dom_z = (az > ay) & (az > ax)
        dom_y = ~(dom_x | dom_z)

        ny_neg = dom_y & (norm[:, 1] <= 0.0)
        if single_front or uv_mode == "fit_front_single":
            # Map ONLY the front (-Y) face to [0..1]; pin back/side faces to transparent corner texel
            uv[:, 0] = 0.002
            uv[:, 1] = 0.002
            uv[ny_neg, 0] = ((pos[ny_neg, 0] - pmin[0]) / span[0]) * su
            uv[ny_neg, 1] = ((pmax[2] - pos[ny_neg, 2]) / span[2]) * sv
            return uv

        ny_pos = dom_y & (norm[:, 1] > 0.0)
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

def build_local_mesh(
    item: MeshItem,
    *,
    convert_to_gltf_yup: bool = False,
    lod_factor: float = 1.0,
) -> MeshData:
    """Build local indexed triangle mesh for a `MeshItem` with `item.scale` applied."""
    p = item.params or {}
    k = item.kind
    lf = max(0.25, min(1.0, float(lod_factor)))
    is_lod = lf < 0.99

    def _lod_seg(val: int, floor_val: int) -> int:
        v_i = int(val)
        return min(v_i, max(floor_val, int(round(v_i * lf)))) if is_lod else v_i

    if k == "box":
        pos, norm, uv_raw, idx, box_uv = _build_box(p.get("size", (1.0, 1.0, 1.0)))
    elif k == "bevel_box":
        bev_val = float(p.get("bevel", 0.004))
        if is_lod and lf <= 0.38 and bev_val <= 0.012:
            pos, norm, uv_raw, idx, box_uv = _build_box(p.get("size", (1.0, 1.0, 1.0)))
        else:
            pos, norm, uv_raw, idx, box_uv = _build_bevel_box(
                p.get("size", (1.0, 1.0, 1.0)),
                bev_val,
            )
    elif k == "rounded_box":
        rb_segs = min(int(p.get("segments", 6)), 2) if is_lod else int(p.get("segments", 6))
        pos, norm, uv_raw, idx, box_uv = _build_rounded_box(
            p.get("size", (1.0, 1.0, 1.0)),
            float(p.get("radius", 0.02)),
            rb_segs,
        )
    elif k == "wedge":
        pos, norm, uv_raw, idx, box_uv = _build_wedge(p.get("size", (1.0, 1.0, 1.0)))
    elif k == "cylinder":
        pos, norm, uv_raw, idx, box_uv = _build_cylinder(
            float(p.get("radius", 0.5)),
            p.get("radius_top"),
            float(p.get("height", 1.0)),
            _lod_seg(int(p.get("segments", 28)), 6),
            open_ends=bool(p.get("open_ends", False)),
            smooth=item.smooth,
        )
    elif k == "sphere":
        pos, norm, uv_raw, idx, box_uv = _build_sphere(
            float(p.get("radius", 0.5)),
            _lod_seg(int(p.get("segments", 24)), 6),
            _lod_seg(int(p.get("rings", 14)), 4),
        )
    elif k == "dome":
        pos, norm, uv_raw, idx, box_uv = _build_dome(
            float(p.get("radius", 0.5)),
            p.get("height"),
            _lod_seg(int(p.get("segments", 36)), 10),
            _lod_seg(int(p.get("rings", 16)), 5),
            closed=bool(p.get("closed", True)),
        )
    elif k == "torus":
        pos, norm, uv_raw, idx, box_uv = _build_torus(
            float(p.get("major_radius", p.get("major_r", p.get("radius", 0.5)))),
            float(p.get("minor_radius", p.get("minor_r", p.get("tube_radius", 0.1)))),
            _lod_seg(int(p.get("major_segments", 28)), 10),
            _lod_seg(int(p.get("minor_segments", 14)), 5),
            arc_deg=float(p.get("arc_deg", 360.0)),
        )
    elif k == "prism_poly":
        pts = p.get("outer", p.get("points", p.get("points_2d")))
        pos, norm, uv_raw, idx, box_uv = _build_prism_poly(
            pts,
            float(p.get("depth", p.get("height", p.get("thickness", 0.05)))),
            smooth_walls=item.smooth,
            axis=str(p.get("axis", "Z")),
            holes=p.get("holes"),
            shapes=p.get("shapes"),
        )
    elif k == "tube_curve":
        pos, norm, uv_raw, idx, box_uv = _build_tube_curve(
            p["points"],
            float(p.get("radius", 0.02)),
            radius_end=p.get("radius_end"),
            segments=_lod_seg(int(p.get("segments", 10)), 5),
            closed=bool(p.get("closed", False)),
        )
    elif k == "lathe":
        pos, norm, uv_raw, idx, box_uv = _build_lathe(
            p["profile"],
            segments=_lod_seg(int(p.get("segments", 36)), 10),
            flute_count=int(p.get("flute_count", p.get("flutes", 0))),
            flute_amp=float(p.get("flute_amp", 0.0)),
            min_flute_mult=1 if (is_lod and lf <= 0.38) else (2 if is_lod else 4),
        )
    elif k == "fluted_dome":
        pos, norm, uv_raw, idx, box_uv = _build_fluted_dome(
            radius=float(p.get("radius", 0.04)),
            height=float(p.get("height", 0.05)),
            flutes=int(p.get("flutes", p.get("flute_count", 12))),
            flute_amp=float(p.get("flute_amp", 0.14)),
            twist_deg=float(p.get("twist_deg", 75.0)),
            segments=_lod_seg(int(p.get("segments", 48)), 10),
            rings=_lod_seg(int(p.get("rings", 20)), 4),
            min_flute_mult=1 if (is_lod and lf <= 0.38) else (2 if is_lod else 4),
        )
    elif k == "croissant_horn":
        pos, norm, uv_raw, idx, box_uv = _build_croissant_horn(
            length=float(p.get("length", 0.13)),
            radius=float(p.get("radius", 0.032)),
            lobes=int(p.get("lobes", 6)),
            curve_deg=float(p.get("curve_deg", 75.0)),
            lod_factor=lf,
        )
    elif k == "spiral_roll":
        pos, norm, uv_raw, idx, box_uv = _build_spiral_roll(
            radius=float(p.get("radius", 0.050)),
            height=float(p.get("height", 0.042)),
            turns=float(p.get("turns", 2.3)),
            ribbon_w=float(p.get("ribbon_w", 0.011)),
            lod_factor=lf,
        )
    elif k == "ruffled_cup":
        pos, norm, uv_raw, idx, box_uv = _build_ruffled_cup(
            r_bot=float(p.get("r_bot", 0.024)),
            r_top=float(p.get("r_top", 0.038)),
            height=float(p.get("height", 0.026)),
            flutes=int(p.get("flutes", p.get("flute_count", 28))),
            flute_amp=float(p.get("flute_amp", 0.0028)),
            lod_factor=lf,
        )
    elif k == "wave_sheet":
        pos, norm, uv_raw, idx, box_uv = _build_wave_sheet(
            width=float(p.get("width", 1.0)),
            depth=float(p.get("depth", 1.0)),
            thick=float(p.get("thick", 0.014)),
            waves=int(p.get("waves", 10)),
            wave_amp=float(p.get("wave_amp", 0.035)),
            slope_deg=float(p.get("slope_deg", 0.0)),
            pinch_z=p.get("pinch_z"),
            pinch_scale=float(p.get("pinch_scale", 0.25)),
            height=p.get("height"),
            vertical=bool(p.get("vertical", False)),
            lod_factor=lf,
        )
    elif k == "cherry_fruit":
        pos, norm, uv_raw, idx, box_uv = _build_cherry_fruit(
            radius=float(p.get("radius", 0.014)),
            lod_factor=lf,
        )
    elif k == "bow_ribbon":
        pos, norm, uv_raw, idx, box_uv = _build_bow_ribbon(
            width=float(p.get("width", 0.14)),
            height=float(p.get("height", 0.06)),
            depth=float(p.get("depth", 0.04)),
            lod_factor=lf,
        )
    elif k == "botanical_shrub":
        pos, norm, uv_raw, idx, box_uv = _build_botanical_shrub(
            height=float(p.get("height", 0.65)),
            spread=float(p.get("spread", 0.35)),
            seed=int(p.get("seed", 42)),
            leaves=_lod_seg(int(p.get("leaves", 85)), 24),
            leaf_start_frac=float(p.get("leaf_start_frac", 0.22)),
        )
    elif k == "drip_crown":
        pos, norm, uv_raw, idx, box_uv = _build_drip_crown(
            radius=float(p.get("radius", 0.09)),
            height=float(p.get("height", 0.045)),
            drips=int(p.get("drips", 12)),
            drop_min=float(p.get("drop_min", 0.015)),
            drop_max=float(p.get("drop_max", 0.042)),
            thick=float(p.get("thick", 0.004)),
            rim_h=float(p.get("rim_h", 0.010)),
            wave_amp=float(p.get("wave_amp", 0.002)),
            dome_r=p.get("dome_r"),
            dome_h=p.get("dome_h"),
            flare=float(p.get("flare", 0.0)),
            seed=int(p.get("seed", 7)),
            lod_factor=lf,
        )
    elif k == "tufted_cushion":
        pos, norm, uv_raw, idx, box_uv = _build_tufted_cushion(
            size=p.get("size", (1.2, 0.14, 0.55)),
            cols=int(p.get("cols", 6)),
            rows=int(p.get("rows", 1)),
            depth=float(p.get("depth", 0.014)),
            bevel=float(p.get("bevel", 0.018)),
            style=str(p.get("style", "quilted")),
            face_axis=str(p.get("face_axis", "-Y")),
            double_sided=bool(p.get("double_sided", False)),
            lod_factor=lf,
        )
    else:
        raise ValueError(f"Unsupported MeshItem.kind '{k}' on {item.name}")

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

    single_front = bool(p.get("single_front", False)) or (
        item.uv_mode == "fit_front" and item.material in _translucent_decal_materials()
    )
    uvs = _apply_uv_projection(
        pos, norm, uv_raw, item.uv_mode, item.uv_scale, box_uv, single_front=single_front
    )

    if convert_to_gltf_yup:
        pos = (pos.astype(np.float64) @ BL_TO_GLTF_MAT.T).astype(np.float32)
        norm = _normalize_rows(norm.astype(np.float64) @ BL_TO_GLTF_MAT.T).astype(np.float32)

    return MeshData(positions=pos, normals=norm, uvs=uvs, indices=idx)


def build_world_mesh(
    item: MeshItem,
    *,
    convert_to_gltf_yup: bool = True,
    lod_factor: float = 1.0,
) -> MeshData:
    """Build fully transformed world-space mesh (scale -> rot_deg XYZ -> loc -> optional Y-Up)."""
    local = build_local_mesh(item, convert_to_gltf_yup=False, lod_factor=lod_factor)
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
