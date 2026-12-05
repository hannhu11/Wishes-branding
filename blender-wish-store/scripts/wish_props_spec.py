"""
WISH Pastry 3D Storefront -- V2 SCULPTED props: pastries, packaging, POS, rear bar, cafe decor, planters.

Exports ``build_prop_items() -> List[MeshItem]`` (collections 04_Pastries_Cakes, 05_Packaging_Gifts,
06_Cafe_Seating_Decor).  Pure data (no bpy); every kind is consumed by BOTH the pure-Python GLB exporter
(mesh_builder.py) and the Blender bpy generator.

V2 sculpted primitive contract (mesh_builder.py, locked by mesh-engine-v2, board #89):
  lathe{profile[(r,z)],segments,flute_count,flute_amp}   revolve about local +Z, profile z kept verbatim
  fluted_dome{radius,height,flutes,flute_amp,twist_deg,segments,rings}  flat base z=0, twisted peak z=height
  croissant_horn{length,radius,lobes,curve_deg}   lowest vertex z=0, horns curve toward -Y
  spiral_roll{radius,height,turns,ribbon_w}       flat base z=0, spiral ridge top z=height
  ruffled_cup{r_bot,r_top,height,flutes,flute_amp} flat base z=0, crimped rim at z=height, hollow cavity
  wave_sheet{width,depth|height,thick,waves,wave_amp,slope_deg,pinch_z,pinch_scale,vertical}  centred
  cherry_fruit{radius}                            bottom z=0, dimpled top
  bow_ribbon{width,height,depth}                  centred, faces -Y, loops +-X, tails +-Z
  botanical_shrub{height,spread,seed,leaves,leaf_start_frac}  root z=0
  bevel_box{size,bevel}  centred   |   prism_poly{points | outer+holes | shapes, depth, axis}  centred
  dome{radius,height,segments,rings}  base z=0; UV u=0.5 faces -Y, v=0 crown .. v=1 rim

Coordinates: Blender Z-up metres. Transform order = scale -> rot_deg Euler XYZ (R = Rz.Ry.Rx) -> loc.
Convention: the shop interior faces -Y at the counter (customers at -Y), cakes "look" toward -Y.
Every emitted item name carries the ``prop_`` prefix and is globally unique.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

try:  # normal usage: scripts/ directory on sys.path
    from scene_types import LAYOUT, MeshItem, scalloped_band_points_2d, star_points_2d
except ImportError:  # package-style import
    from .scene_types import LAYOUT, MeshItem, scalloped_band_points_2d, star_points_2d  # type: ignore

try:
    from brand_vectors import BRAND_VECTORS
except ImportError:  # package-style import
    from .brand_vectors import BRAND_VECTORS  # type: ignore

Vec3 = Tuple[float, float, float]

C4 = "04_Pastries_Cakes"
C5 = "05_Packaging_Gifts"
C6 = "06_Cafe_Seating_Decor"
PFX = "prop_"

# --------------------------------------------------------------------------------------
# Elevation contract (all read from scene_types.LAYOUT / arch-atelier-v2 board #90)
# --------------------------------------------------------------------------------------
Z_PLINTH = LAYOUT["Z_WINDOW_PLINTH"]            # 0.78  window cloche plinth top
Z_VIT_BOT = LAYOUT["Z_VITRINE_BOTTOM"]          # 0.96  vitrine lower deck
Z_VIT_MID = LAYOUT["Z_VITRINE_MID"]             # 1.24  vitrine glass shelf
Z_COUNTER = LAYOUT["Z_COUNTER_TOP"]             # 0.94
Z_TABLE = LAYOUT["Z_TABLE_TOP"]                 # 0.78
Z_SEAT = LAYOUT["Z_BANQUETTE_SEAT"]             # 0.50
Z_SHELVES = (LAYOUT["Z_SHELF_1"], LAYOUT["Z_SHELF_2"], LAYOUT["Z_SHELF_3"])
Z_PLANTER_SOIL = LAYOUT.get("Z_PLANTER_SOIL", 0.440)   # arch-atelier-v2: soil bed flush at 0.440
Z_REAR_BAR = LAYOUT.get("Z_REAR_BAR_TOP", 0.900)       # behind-counter espresso bar top
INNER_X_MAX = LAYOUT["INNER_X_MAX"]             # right wall inner face (4.02)
Z_RISER_PAD_CENTER = 0.985                      # Vitrine_Riser_Bot_Center top (banoffee pad)
Z_RISER_PAD_REAR = 1.000                        # Vitrine_Riser_Bot_PetiteRear top
try:  # single source of truth: the tilted upper risers are published by arch-atelier-v2
    try:
        from wish_arch_spec import VITRINE_RISER_SPECS as _RS
    except ImportError:
        from .wish_arch_spec import VITRINE_RISER_SPECS as _RS  # type: ignore
    UPPER_RISER_Y = float(_RS["upper_pivot_y"])
    UPPER_RISER_Z = float(_RS["upper_pivot_z"])
    UPPER_RISER_TILT = float(_RS["upper_tilt_deg"])
except Exception:  # pragma: no cover - fallback to the values published on the board (#101)
    UPPER_RISER_Y = 4.116292
    UPPER_RISER_Z = 1.294675
    UPPER_RISER_TILT = 18.0
BOARD_T = 0.006                                 # round gilded cake board thickness


# --------------------------------------------------------------------------------------
# Tiny linear-algebra helpers (Euler XYZ, Blender convention R = Rz . Ry . Rx)
# --------------------------------------------------------------------------------------
def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _mat(e: Sequence[float]):
    rx, ry, rz = (math.radians(v) for v in e)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    return _mm(Rz, _mm(Ry, Rx))


def _euler(M) -> Vec3:
    s = max(-1.0, min(1.0, -M[2][0]))
    ry = math.asin(s)
    if abs(s) < 0.999999:
        rx = math.atan2(M[2][1], M[2][2])
        rz = math.atan2(M[1][0], M[0][0])
    else:
        rx = math.atan2(-M[1][2], M[1][1])
        rz = 0.0
    return (math.degrees(rx), math.degrees(ry), math.degrees(rz))


def _apply(M, p):
    return tuple(sum(M[i][k] * p[k] for k in range(3)) for i in range(3))


class Grp:
    """Local coordinate frame: child loc/rot are expressed in this frame."""

    def __init__(self, origin=(0.0, 0.0, 0.0), euler=(0.0, 0.0, 0.0)):
        self.o = tuple(origin)
        self.e = tuple(euler)
        self.M = _mat(euler)

    def pt(self, p) -> Vec3:
        q = _apply(self.M, p)
        return (q[0] + self.o[0], q[1] + self.o[1], q[2] + self.o[2])

    def eul(self, e) -> Vec3:
        return _euler(_mm(self.M, _mat(e)))

    def sub(self, origin=(0.0, 0.0, 0.0), euler=(0.0, 0.0, 0.0)) -> "Grp":
        return Grp(self.pt(origin), self.eul(euler))


def lowest_z_box(size, rot=(0.0, 0.0, 0.0), r: float = 0.0) -> float:
    """Distance from box centre to its lowest point after rotation (rounded corners aware)."""
    M = _mat(rot)
    return sum((size[i] / 2.0 - r) * abs(M[2][i]) for i in range(3)) + r


def lowest_z_poly(pts, depth, rot=(0.0, 0.0, 0.0)) -> float:
    M = _mat(rot)
    lo = 1e9
    for (x, y) in pts:
        for z in (-depth / 2.0, depth / 2.0):
            lo = min(lo, M[2][0] * x + M[2][1] * y + M[2][2] * z)
    return -lo


# Frame whose local +X = viewer's right, +Y = up, +Z = outward from the RIGHT wall (towards -X).
# R columns: x_l -> (0,-1,0), y_l -> (0,0,1), z_l -> (-1,0,0)  (det = +1)
WALL_EUL = _euler([[0, 0, -1], [-1, 0, 0], [0, 1, 0]])


def _seg_sph(r: float) -> Tuple[int, int]:
    if r < 0.006:
        return 8, 5
    if r < 0.015:
        return 12, 7
    if r < 0.04:
        return 16, 9
    return 24, 12


def arc_pts(cx, cy, r, a0, a1, n, z=0.0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), z) for i in range(n + 1)]


def rounded_rect_pts(hw, hh, rc, n=5):
    pts = []
    for cxs, cys, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cxs * (hw - rc) + rc * math.cos(a), cys * (hh - rc) + rc * math.sin(a)))
    pts.append(pts[0])
    return pts


# --------------------------------------------------------------------------------------
# Item emitter for one collection with globally-unique, prop_-prefixed names
# --------------------------------------------------------------------------------------
class B:
    def __init__(self, coll: str, seen: Dict[str, int]):
        self.coll = coll
        self.items: List[MeshItem] = []
        self._seen = seen

    def _name(self, n: str) -> str:
        if not n.startswith(PFX):
            n = PFX + n
        k = self._seen.get(n, 0)
        self._seen[n] = k + 1
        return n if k == 0 else f"{n}_{k}"

    def add(self, name, kind, mat, loc, rot=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0), params=None,
            uv="box", smooth=True, g: Optional[Grp] = None, uv_scale=(1.0, 1.0)):
        if g is not None:
            loc = g.pt(loc)
            rot = g.eul(rot)
        self.items.append(MeshItem(
            name=self._name(name), collection=self.coll, kind=kind, material=mat,
            loc=tuple(round(float(v), 5) for v in loc),
            rot_deg=tuple(round(float(v), 4) for v in rot),
            scale=tuple(float(v) for v in scale), params=dict(params or {}),
            uv_mode=uv, uv_scale=uv_scale, smooth=smooth))

    # ---- classic primitives -------------------------------------------------------
    def box(self, name, mat, c, size, rot=(0, 0, 0), bevel=0.0, g=None, uv="box", uv_scale=(1.0, 1.0)):
        """Sharp box (bevel=0) or chamfered `bevel_box` (bevel>0)."""
        if bevel > 0:
            bv = min(bevel, 0.24 * min(size))
            self.add(name, "bevel_box", mat, c, rot, params={"size": tuple(size), "bevel": bv},
                     uv=uv, smooth=False, g=g, uv_scale=uv_scale)
        else:
            self.add(name, "box", mat, c, rot, params={"size": tuple(size)}, uv=uv, smooth=False, g=g,
                     uv_scale=uv_scale)

    def rbox(self, name, mat, c, size, r, rot=(0, 0, 0), seg=6, g=None, uv="box", uv_scale=(1.0, 1.0)):
        r = min(r, 0.45 * min(size))
        self.add(name, "rounded_box", mat, c, rot, params={"size": tuple(size), "radius": r, "segments": seg},
                 uv=uv, g=g, uv_scale=uv_scale)

    def cyl(self, name, mat, x, y, zb, h, r, rt=None, seg=None, rot=(0, 0, 0), g=None):
        if seg is None:
            seg = 10 if r < 0.01 else (20 if r < 0.05 else 32)
        self.add(name, "cylinder", mat, (x, y, zb + h / 2.0), rot,
                 params={"radius": r, "radius_top": r if rt is None else rt, "height": h, "segments": seg}, g=g)

    def cyl2(self, name, mat, p0, p1, r0, r1=None, seg=None, g=None):
        """Cylinder/cone running from point p0 (radius r0) to p1 (radius r1)."""
        d = [p1[i] - p0[i] for i in range(3)]
        L = math.sqrt(sum(v * v for v in d))
        beta = math.degrees(math.acos(max(-1.0, min(1.0, d[2] / L))))
        alpha = math.degrees(math.atan2(d[1], d[0]))
        mid = tuple((p0[i] + p1[i]) / 2.0 for i in range(3))
        if seg is None:
            seg = 8 if r0 < 0.01 else 16
        self.add(name, "cylinder", mat, mid, (0.0, beta, alpha),
                 params={"radius": r0, "radius_top": r0 if r1 is None else r1, "height": L, "segments": seg}, g=g)

    def sph(self, name, mat, c, r, sc=(1, 1, 1), seg=None, rings=None, rot=(0, 0, 0), g=None):
        s0, r0 = _seg_sph(r)
        self.add(name, "sphere", mat, c, rot, scale=sc,
                 params={"radius": r, "segments": seg or s0, "rings": rings or r0}, g=g)

    def dome(self, name, mat, loc, R, H=None, seg=48, rings=20, rot=(0, 0, 0), g=None, uv="box", scale=(1, 1, 1)):
        self.add(name, "dome", mat, loc, rot, scale=scale,
                 params={"radius": R, "height": R if H is None else H, "segments": seg, "rings": rings},
                 uv=uv, g=g)

    def tor(self, name, mat, c, R, r, rot=(0, 0, 0), sc=(1, 1, 1), ms=None, ns=None, arc=360.0, g=None):
        if ms is None:
            ms = 14 if R < 0.02 else (24 if R < 0.06 else 40)
        if ns is None:
            ns = 6 if r < 0.006 else 10
        p = {"major_radius": R, "minor_radius": r, "major_segments": ms, "minor_segments": ns}
        if arc < 359.9:
            p["arc_deg"] = arc
        self.add(name, "torus", mat, c, rot, scale=sc, params=p, g=g)

    def poly(self, name, mat, pts, depth, c, rot=(0, 0, 0), g=None, uv="box", smooth=False):
        self.add(name, "prism_poly", mat, c, rot, params={"points": [(round(p[0], 6), round(p[1], 6)) for p in pts],
                                                          "depth": depth}, uv=uv, smooth=smooth, g=g)

    def poly_holes(self, name, mat, outer, holes, depth, c, rot=(0, 0, 0), scale=(1, 1, 1), g=None, smooth=False,
                   uv="box"):
        self.add(name, "prism_poly", mat, c, rot, scale=scale,
                 params={"outer": [tuple(p) for p in outer], "holes": [[tuple(p) for p in h] for h in holes],
                         "depth": depth}, uv=uv, smooth=smooth, g=g)

    def tube(self, name, mat, loc, pts, r, r_end=None, seg=6, rot=(0, 0, 0), closed=False, g=None):
        p = {"points": [tuple(round(v, 6) for v in q) for q in pts], "radius": r,
             "radius_end": r if r_end is None else r_end, "segments": seg}
        if closed:
            p["closed"] = True
        self.add(name, "tube_curve", mat, loc, rot, params=p, g=g)

    # ---- V2/V3 sculpted primitives ------------------------------------------------
    def lathe(self, name, mat, loc, profile, seg=40, flutes=0, amp=0.0, rot=(0, 0, 0), g=None, scale=(1, 1, 1),
              uv="box"):
        self.add(name, "lathe", mat, loc, rot, scale=scale,
                 params={"profile": [(round(r, 6), round(z, 6)) for r, z in profile], "segments": seg,
                         "flute_count": flutes, "flute_amp": amp}, uv=uv, g=g)

    def fdome(self, name, mat, loc, R, H, flutes=12, amp=0.14, twist=75.0, seg=24, rings=10, rot=(0, 0, 0),
              scale=(1, 1, 1), g=None):
        self.add(name, "fluted_dome", mat, loc, rot, scale=scale,
                 params={"radius": R, "height": H, "flutes": flutes, "flute_amp": amp, "twist_deg": twist,
                         "segments": seg, "rings": rings}, g=g)

    def drip(self, name, mat, loc, radius, height, drips=12, drop_min=0.015, drop_max=0.042, thick=0.004,
             rim_h=0.010, wave_amp=0.002, dome_r=None, dome_h=None, flare=0.0, seed=7, rot=(0, 0, 0),
             scale=(1, 1, 1), g=None):
        p = {"radius": radius, "height": height, "drips": drips, "drop_min": drop_min, "drop_max": drop_max,
             "thick": thick, "rim_h": rim_h, "wave_amp": wave_amp, "flare": flare, "seed": seed}
        if dome_r is not None and dome_h is not None:
            p["dome_r"] = dome_r
            p["dome_h"] = dome_h
        self.add(name, "drip_crown", mat, loc, rot, scale=scale, params=p, g=g)

    def horn(self, name, mat, loc, length=0.13, radius=0.032, lobes=7, curve=75.0, rot=(0, 0, 0), g=None):
        self.add(name, "croissant_horn", mat, loc, rot,
                 params={"length": length, "radius": radius, "lobes": lobes, "curve_deg": curve}, g=g)

    def roll(self, name, mat, loc, radius=0.05, height=0.042, turns=2.4, ribbon_w=0.011, rot=(0, 0, 0), g=None):
        self.add(name, "spiral_roll", mat, loc, rot,
                 params={"radius": radius, "height": height, "turns": turns, "ribbon_w": ribbon_w}, g=g)

    def cup(self, name, mat, loc, r_bot, r_top, height, flutes=32, amp=0.0018, rot=(0, 0, 0), g=None):
        self.add(name, "ruffled_cup", mat, loc, rot,
                 params={"r_bot": r_bot, "r_top": r_top, "height": height, "flutes": flutes, "flute_amp": amp}, g=g)

    def wave(self, name, mat, loc, width, height, waves=12, amp=0.035, thick=0.014, pinch_z=None, pinch_scale=0.25,
             rot=(0, 0, 0), g=None):
        self.add(name, "wave_sheet", mat, loc, rot,
                 params={"width": width, "height": height, "thick": thick, "waves": waves, "wave_amp": amp,
                         "pinch_z": pinch_z, "pinch_scale": pinch_scale, "vertical": True}, g=g)

    def cherry(self, name, loc, radius=0.0165, mat="cherry_gloss", rot=(0, 0, 0), g=None):
        self.add(name, "cherry_fruit", mat, loc, rot, params={"radius": radius}, g=g)

    def bow(self, name, mat, loc, width=0.14, height=0.06, depth=0.04, rot=(0, 0, 0), g=None):
        self.add(name, "bow_ribbon", mat, loc, rot, params={"width": width, "height": height, "depth": depth}, g=g)

    def shrub(self, name, mat, loc, height, spread, seed, leaves=95, start=0.22, rot=(0, 0, 0), g=None):
        self.add(name, "botanical_shrub", mat, loc, rot,
                 params={"height": height, "spread": spread, "seed": seed, "leaves": leaves,
                         "leaf_start_frac": start}, g=g)

    # ---- composites ---------------------------------------------------------------
    def star(self, name, mat, c, outer, inner=None, depth=0.003, rot=(0, 0, 0), start=90.0, g=None):
        self.poly(name, mat, star_points_2d(outer, inner if inner else outer * 0.46, 5, start), depth, c, rot, g)

    def star_hollow(self, name, mat, c, outer, inner=None, hole_ratio=0.52, depth=0.006, rot=(0, 0, 0),
                    start=90.0, g=None):
        inr = inner if inner else outer * 0.46
        out_pts = star_points_2d(outer, inr, 5, start)
        in_pts = star_points_2d(outer * hole_ratio, inr * hole_ratio, 5, start)
        self.poly_holes(name, mat, out_pts, [in_pts], depth, c, rot=rot, g=g)

    def star_outline(self, name, mat, loc, outer, inner, r, plane="xz", rot=(0, 0, 0), start=90.0, g=None, seg=6):
        pts2 = star_points_2d(outer, inner, 5, start)
        pts2 = pts2 + [pts2[0]]
        if plane == "xz":
            pts = [(p[0], 0.0, p[1]) for p in pts2]
        elif plane == "yz":
            pts = [(0.0, p[0], p[1]) for p in pts2]
        else:
            pts = [(p[0], p[1], 0.0) for p in pts2]
        self.tube(name, mat, loc, pts, r, seg=seg, rot=rot, g=g)

    def ring_band(self, name, mat, loc, r_in, r_out, z0, z1, seg=40, g=None):
        """Thin closed annulus (lathe loop) -- brass foot rims, collars, trim rings."""
        prof = [(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1), (r_in, z0)]
        self.lathe(name, mat, loc, prof, seg=seg, g=g)

    def lace_doily(self, name, cx, cy, z0, r_outer, scallops=28, depth=0.0009, mat="white_matte",
                   embossed=True, g=None) -> float:
        """Thin radial scalloped French lace paper doily sitting flush at z0. Returns top Z."""
        n_pts = scallops * 4
        pts = []
        for i in range(n_pts):
            th = (2.0 * math.pi * i) / n_pts
            rr = r_outer * (0.942 + 0.058 * abs(math.sin(0.5 * scallops * th)))
            pts.append((rr * math.cos(th), rr * math.sin(th)))
        self.poly(f"{name}_disc", mat, pts, depth, (cx, cy, z0 + depth * 0.5), g=g)
        if embossed:
            eh = 0.0004
            prof = [
                (r_outer * 0.72, 0.0), (r_outer * 0.87, 0.0),
                (r_outer * 0.86, eh), (r_outer * 0.73, eh), (r_outer * 0.72, 0.0),
            ]
            self.lathe(f"{name}_emboss", "white_ceramic", (cx, cy, z0 + depth), prof,
                       seg=scallops * 2, flutes=scallops, amp=0.032, g=g)
            return z0 + depth + eh
        return z0 + depth


# --------------------------------------------------------------------------------------
# Surface helpers for squashed domes (ellipsoid: horizontal radius R, height R*s)
# --------------------------------------------------------------------------------------
def ell(cx, cy, zb, R, s, phi, az, off=0.0):
    """Point on dome surface at elevation `phi` deg & azimuth `az` deg (0 = faces -Y, + toward +X).
    Returns (pos, normal_elevation_deg)."""
    p, a = math.radians(phi), math.radians(az)
    rho, h = R * math.cos(p), R * s * math.sin(p)
    nh, nz = math.cos(p), math.sin(p) / s
    nn = math.hypot(nh, nz)
    nh, nz = nh / nn, nz / nn
    dx, dy = math.sin(a), -math.cos(a)
    pos = (cx + dx * (rho + off * nh), cy + dy * (rho + off * nh), zb + h + off * nz)
    return pos, math.degrees(math.atan2(nz, nh))


def surf_grp(cx, cy, zb, R, s, phi, az, off=0.0) -> Grp:
    """Frame on the dome: local +Z = outward normal, +Y = up along the surface, +X = to the right."""
    pos, n = ell(cx, cy, zb, R, s, phi, az, off)
    return Grp(pos, (90.0 - n, 0.0, az))


def dome_z(R, H, rho):
    """Height of an ellipsoidal dome (radius R, height H) at horizontal distance rho."""
    return H * math.sqrt(max(0.0, 1.0 - (rho / R) ** 2))


def decal(b: B, name, mat, cx, cy, zb, R, s, phi, az, outer, depth=0.006, lift=0.0, start=90.0, inner=None):
    """3D protruding beveled fondant star ornament seated on the cake dome."""
    pos, n = ell(cx, cy, zb, R, s, phi, az, off=depth * 0.30 + lift)
    b.star(name, mat, pos, outer, inner, depth, rot=(90.0 - n, 0.0, az), start=start)


def fondant_star(b: B, name, mat, cx, cy, zb, R, s, phi, az, outer, depth=0.006, start=90.0, pearl=False):
    """3D sculpted two-step beveled fondant star with optional chrome pearl dragee companion."""
    g = surf_grp(cx, cy, zb, R, s, phi, az, off=depth * 0.32)
    b.star(name, mat, (0, 0, 0), outer, outer * 0.45, depth, start=start, g=g)
    b.star(f"{name}_bev", mat, (0, 0, depth * 0.44), outer * 0.66, outer * 0.30, depth * 0.36, start=start, g=g)
    if pearl:
        b.sph(f"{name}_pearl", "chrome", (outer * 1.12, -outer * 0.32, 0.0), max(0.0022, outer * 0.16),
              seg=10, rings=6, g=g)


def flat_on_dome(b: B, name, mat, cx, cy, zb, R, s, phi, az, rx, ry, rz, off=0.0, seg=16, rings=9):
    """Flattened ellipsoid 'bead' lying on the dome (eyes, cheeks, noses): rz is the normal-axis thickness."""
    g = surf_grp(cx, cy, zb, R, s, phi, az, off)
    b.sph(name, mat, (0, 0, 0), 1.0, sc=(rx, ry, rz), seg=seg, rings=rings, g=g)


def sparkle_eye(b: B, p, cx, cy, zb, R, s, phi, az, rx=0.0110, ry=0.0132, rz=0.0058, off=0.0012):
    """Convex glossy choco_dark oval eye with crisp 4-point star specular catchlight + tiny glint."""
    flat_on_dome(b, p, "choco_dark", cx, cy, zb, R, s, phi, az, rx, ry, rz, off=off, seg=18, rings=10)
    g = surf_grp(cx, cy, zb, R, s, phi, az, off)
    b.poly(f"{p}_starGlint", "white_ceramic", star_points_2d(rx * 0.44, rx * 0.14, 4, 0.0), 0.0016,
           (rx * 0.18, ry * 0.22, rz * 0.90), g=g)
    b.sph(f"{p}_dotGlint", "white_ceramic", (-rx * 0.26, -ry * 0.26, rz * 0.80), rx * 0.13, seg=8, rings=5, g=g)


def dome_band_profile(R, s, phi0, phi1, off_out, off_in, n=6):
    """Closed thin band hugging an ellipsoid dome between elevations phi0..phi1 (lathe profile, z rel. base)."""
    def P(phi, off):
        p = math.radians(phi)
        nh, nz = math.cos(p), math.sin(p) / s
        nn = math.hypot(nh, nz)
        return (R * math.cos(p) + off * nh / nn, R * s * math.sin(p) + off * nz / nn)
    outer = [P(phi0 + (phi1 - phi0) * i / n, off_out) for i in range(n + 1)]
    inner = [P(phi1 - (phi1 - phi0) * i / n, off_in) for i in range(n + 1)]
    return outer + inner + [outer[0]]


def mustache_pts(sg, k=1.0):
    """Plump curled handlebar buttercream moustache polyline in dome-surface frame."""
    pts = []
    for t in (0.0, 0.25, 0.55, 0.85, 1.0):
        pts.append((sg * (0.0018 + 0.0115 * t) * k, -0.0018 * math.sin(math.pi * t) * k, 0.0))
    for i in range(1, 18):
        th = math.radians(-90 + 21 * i)
        r = (0.0046 - 0.0030 * i / 17) * k
        pts.append((sg * (0.0138 * k + r * math.cos(th)), 0.0034 * k + r * math.sin(th), 0.0))
    return pts


def spiral_pts(r0, r1, turns, n=40, plane="xy", z=0.0, start_deg=0.0):
    pts = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(start_deg) + 2 * math.pi * turns * t
        r = r0 + (r1 - r0) * t
        pts.append((r * math.cos(a), r * math.sin(a), z))
    return pts


# --------------------------------------------------------------------------------------
# Porcelain & gilded serviceware (lathe + lace doilies)
# --------------------------------------------------------------------------------------
def pedestal_stand(b: B, p, cx, cy, z0, plate_r, h, foot_r=None, flutes=16, doily=True) -> float:
    """16-flute French porcelain pedestal cake stand on a scalloped white lace doily. Returns plate top Z."""
    fr = foot_r if foot_r else plate_r * 0.62
    sr = fr * 0.30
    z_base = z0
    if doily:
        b.lace_doily(f"{p}_pedDoily", cx, cy, z0, fr * 1.24, scallops=28, depth=0.0009, embossed=False)
        z_base = z0 + 0.0009
    prof = [
        (0.0, 0.0), (fr * 0.985, 0.0), (fr, 0.03 * h), (fr, 0.09 * h), (fr * 0.90, 0.14 * h),
        (fr * 0.66, 0.20 * h), (sr * 1.9, 0.29 * h), (sr * 1.25, 0.40 * h), (sr * 1.02, 0.46 * h),
        (sr * 1.55, 0.54 * h), (sr * 1.08, 0.62 * h), (sr * 1.7, 0.72 * h), (plate_r * 0.46, 0.80 * h),
        (plate_r * 0.86, 0.885 * h), (plate_r * 0.985, 0.93 * h), (plate_r, 0.955 * h), (plate_r, 0.985 * h),
        (plate_r * 0.975, h), (0.0, h),
    ]
    b.lathe(f"{p}_stand", "white_ceramic", (cx, cy, z_base), prof, seg=64, flutes=flutes, amp=0.028)
    b.ring_band(f"{p}_footRim", "brass", (cx, cy, z_base), fr * 0.975, fr * 1.012, 0.0, 0.0042, seg=64)
    b.ring_band(f"{p}_plateRim", "brass", (cx, cy, z_base), plate_r * 0.992, plate_r * 1.006, h * 0.955, h * 0.985,
                seg=64)
    return z_base + h


def cake_board(b: B, p, cx, cy, z0, r, mat="brass", doily_r=None) -> float:
    z_cur = z0
    if doily_r is not None:
        z_cur = b.lace_doily(f"{p}_cakeDoily", cx, cy, z0, doily_r, scallops=32, depth=0.0009, embossed=True)
    prof = [(0.0, 0.0), (r - 0.002, 0.0), (r, 0.0014), (r, BOARD_T - 0.0014), (r - 0.002, BOARD_T), (0.0, BOARD_T)]
    b.lathe(f"{p}_board", mat, (cx, cy, z_cur), prof, seg=56)
    return z_cur + BOARD_T


def glass_cloche(b: B, p, cx, cy, z0, r=0.178, h=0.255):
    """Bell-jar glass cloche (lathe) with brass collar & knob; base lip rests at z0."""
    f = lambda a, c: (r * a, h * c)
    prof = [f(1.0, 0.0), f(1.0, 0.07), f(0.985, 0.18), f(0.93, 0.40), f(0.82, 0.62), f(0.64, 0.80),
            f(0.40, 0.92), f(0.17, 0.975), (0.019, h * 0.985), (0.019, h * 0.995), (0.0, h)]
    b.lathe(f"{p}_glass", "glass_clear", (cx, cy, z0), prof, seg=64)
    b.ring_band(f"{p}_baseRing", "brass", (cx, cy, z0), r * 0.985, r * 1.03, 0.0, 0.007, seg=64)
    kz = z0 + h
    b.lathe(f"{p}_knob", "brass", (cx, cy, kz - 0.002),
            [(0.0, 0.0), (0.016, 0.0), (0.0115, 0.006), (0.0075, 0.011), (0.0105, 0.017), (0.0095, 0.026),
             (0.004, 0.030), (0.0, 0.031)], seg=28)


def price_tag(b: B, p, x, y, z0, accent="pink_hot", w=0.068, rot_z=0.0):
    """Readable artisan brass card-holder easel carrying slanted porcelain price-tag card."""
    th, hh = 0.0042, w * 192.0 / 512.0
    tilt = (-22.0, 0.0, rot_z)
    # Weighted fluted brass plinth foot sitting flush at z0
    b.box(f"{p}_footBase", "brass", (x, y + 0.003, z0 + 0.0025), (w * 0.72, 0.022, 0.005),
          rot=(0.0, 0.0, rot_z), bevel=0.0012)
    b.cyl(f"{p}_footStem", "brass_aged", x, y + 0.006, z0 + 0.005, 0.011, 0.0035, seg=12)
    g = Grp((x, y, z0 + 0.005 + lowest_z_box((w + 0.004, th + 0.002, hh + 0.003), tilt, 0.0)), tilt)
    # Champagne brass bezel backplate + top miniature star clip
    b.box(f"{p}_bezel", "brass", (0, 0.0016, 0), (w + 0.004, 0.0022, hh + 0.004), bevel=0.0008, g=g)
    b.box(f"{p}_card", "price_tag_card", (0, -0.0008, 0), (w, th, hh), bevel=0.0008, g=g, uv="fit_front")
    b.star(f"{p}_clipStar", "brass", (0, -0.0012, hh * 0.5 + 0.0022), 0.0055, 0.0025, 0.0025,
           rot=(90, 0, 0), g=g)


def shell_border(b: B, p, cx, cy, zb, Rb, n, rr, mats, pearls=("chrome", "pink_hot"), pearl_every=1, tilt=26.0,
                 phase=0.0, stars=None, star_outer=0.0135):
    """Rich whipped cream collar: 32-36 alternating micro fluted_dome shells + alternating silver/pastel pearls
    + 3D hollow star fondant picks."""
    for i in range(n):
        a = 2.0 * math.pi * (i + phase) / n
        x, y = cx + Rb * math.sin(a), cy - Rb * math.cos(a)
        rr_i = rr * (1.06 if i % 2 == 0 else 0.94)
        b.fdome(f"{p}_shell{i}", mats[i % len(mats)], (x, y, zb), rr_i, rr_i * 1.12, flutes=10, amp=0.22, twist=58.0,
                seg=16, rings=7, rot=(0.0, tilt, math.degrees(a) - 90.0))
        if pearl_every and i % pearl_every == 0:
            a2 = 2.0 * math.pi * (i + phase + 0.5) / n
            xp, yp = cx + (Rb + rr * 0.34) * math.sin(a2), cy - (Rb + rr * 0.34) * math.cos(a2)
            p_mat = pearls[(i // pearl_every) % len(pearls)]
            pr = rr * (0.46 if p_mat == "chrome" else 0.38)
            b.sph(f"{p}_pearl{i}", p_mat, (xp, yp, zb + pr), pr, seg=10, rings=6)
        if stars and i % 5 == 2:
            xr, yr = cx + (Rb + rr * 0.95) * math.sin(a), cy - (Rb + rr * 0.95) * math.cos(a)
            s_mat = stars[(i // 5) % len(stars)]
            if i % 2 == 0:
                b.star_hollow(f"{p}_hstar{i}", s_mat, (xr, yr, zb + 0.85 * star_outer), star_outer,
                              star_outer * 0.48, hole_ratio=0.52, depth=0.0058, rot=(90.0, 0.0, math.degrees(a)))
            else:
                b.star(f"{p}_cstar{i}", s_mat, (xr, yr, zb + 0.85 * star_outer), star_outer * 0.92,
                       star_outer * 0.44, 0.0058, rot=(90.0, 0.0, math.degrees(a)))


def ear_frame(cx, cy, zb, R, H, rho, sg, ey, embed, tilt):
    """Group frame at the embedded base of a piped ear growing from the dome shoulder (+Z = ear axis)."""
    ex = cx + sg * rho
    return Grp((ex, cy + ey, zb + dome_z(R, H, rho) - embed), (0.0, sg * tilt, 0.0))


def rosette_ear_cluster(b: B, p, g: Grp, core_mat, rosette_mats, core_r=0.028, core_h=0.038,
                        ring_n=8, ring_r=0.026, puff_r=0.0115, puff_h=0.0135, crown_z=0.026,
                        front_n=4, front_r=0.014):
    """Sculpted multi-rosette piped buttercream ear cluster: central core dome framed by a dense
    wreath of 10-12 small swirled fluted_dome cream puffs (ear_rosettes)."""
    b.fdome(f"{p}_core", core_mat, (0, 0, 0), core_r, core_h, flutes=12, amp=0.14, twist=45.0,
            seg=28, rings=12, g=g)
    # Outer wreath of 8 swirled fluted_dome rosettes fanning radially outward
    for k in range(ring_n):
        ang = 2.0 * math.pi * k / ring_n + 0.15
        m_k = rosette_mats[k % len(rosette_mats)]
        rx, ry = ring_r * math.cos(ang), ring_r * math.sin(ang)
        pr = puff_r * (1.05 if k % 2 == 0 else 0.92)
        b.fdome(f"{p}_earRosetteO{k}", m_k, (rx, ry, crown_z * 0.46), pr, puff_h,
                flutes=10, amp=0.22, twist=72.0, seg=18, rings=8,
                rot=(0.0, 38.0, math.degrees(ang) - 90.0), g=g)
    # Inner face/crown cluster of 4 swirled rosettes forming lush rounded pom-pom volume
    for k in range(front_n):
        ang = 2.0 * math.pi * k / front_n - math.pi / 4.0
        m_k = rosette_mats[(k + 2) % len(rosette_mats)]
        rx, ry = front_r * math.cos(ang), front_r * math.sin(ang) - 0.004
        b.fdome(f"{p}_earRosetteI{k}", m_k, (rx, ry, crown_z), puff_r * 0.96, puff_h * 1.08,
                flutes=10, amp=0.22, twist=84.0, seg=18, rings=8,
                rot=(18.0, 0.0, math.degrees(ang)), g=g)


def bear3d(b: B, p, mat, g: Grp, r, rotz=0.0, muzzle="white_frosting"):
    """Sculpted bear-head fondant/biscuit topper in frame g (base on local z=0, face up, ears toward +Y)."""
    g = g.sub((0, 0, 0), (0, 0, rotz))
    b.dome(f"{p}_head", mat, (0, 0, 0), r, r * 0.68, seg=22, rings=9, g=g)
    for sgn in (-1, 1):
        b.dome(f"{p}_ear{sgn}", mat, (sgn * r * 0.70, r * 0.70, r * 0.06), r * 0.39, r * 0.32, seg=14, rings=6, g=g)
        b.dome(f"{p}_earIn{sgn}", "pink_blush", (sgn * r * 0.70, r * 0.64, r * 0.21), r * 0.21, r * 0.11, seg=10,
               rings=4, g=g)
    b.dome(f"{p}_muzzle", muzzle, (0, -r * 0.30, r * 0.46), r * 0.38, r * 0.24, seg=14, rings=6, g=g)
    for sgn in (-1, 1):
        b.sph(f"{p}_eye{sgn}", "choco_dark", (sgn * r * 0.34, r * 0.12, r * 0.62), r * 0.09, seg=8, rings=5, g=g)
    b.sph(f"{p}_nose", "choco_dark", (0, -r * 0.20, r * 0.68), r * 0.105, sc=(1.2, 0.9, 0.8), seg=8, rings=5, g=g)


# --------------------------------------------------------------------------------------
# CAKES
# --------------------------------------------------------------------------------------
def melon_cheesecake(b: B, p: str, cx: float, cy: float, zb: float) -> float:
    """Melon Cheesecake ø18cm (+15% showcase scale). zb = top of the cake board. Returns top Z."""
    R, s = 0.1035, 1.12
    H = R * s
    b.dome(f"{p}_body", "cake_melon_frosting", (cx, cy, zb), R, H, seg=48, rings=22)

    # Sculpted glossy emerald-melon glaze drip crown framing the forehead cleanly above eyes
    r_drip = 0.044
    z_rim = dome_z(R, H, r_drip)  # 0.1048m
    b.drip(f"{p}_drip", "glaze_melon_gloss", (cx, cy, zb + z_rim), radius=r_drip,
           height=(H - z_rim) + 0.0038, drips=12, drop_min=0.0045, drop_max=0.0095, thick=0.0030,
           rim_h=0.003, wave_amp=0.0010, dome_r=R, dome_h=H, seed=19)

    # 3D extruded beveled fondant stars (depth=0.006) + chrome pearl dragees
    for i, (phi, az, o, m) in enumerate([(44, -36, 0.019, "yellow_star"), (46, 36, 0.019, "yellow_star"),
                                         (16, 52, 0.017, "yellow_star"), (29, 64, 0.014, "cyan"),
                                         (28, -66, 0.014, "cyan")]):
        fondant_star(b, f"{p}_star{i}", m, cx, cy, zb, R, s, phi, az, o, depth=0.006, start=90 + 12 * i,
                     pearl=(i < 3))

    # Multi-rosette piped buttercream ear clusters (12 swirled fluted_dome puffs per ear!)
    for sg, nm in ((-1, "L"), (1, "R")):
        ge = ear_frame(cx, cy, zb, R, H, 0.062, sg, 0.005, 0.026, 26.0)
        rosette_ear_cluster(
            b, f"{p}_ear{nm}", ge, "melon_teal",
            ["melon_teal", "melon_light", "melon_teal", "frosting_velvet_rainbow"],
            core_r=0.028, core_h=0.036, ring_n=8, ring_r=0.024, puff_r=0.0118, puff_h=0.0140,
            crown_z=0.024, front_n=4, front_r=0.013,
        )
        if sg == 1:
            b.star(f"{p}_earStarR", "cyan", (0.010, -0.022, 0.036), 0.011, 0.005, 0.004,
                   rot=(65, 10, -18), g=ge)

    # Face: convex glossy choco_dark eyes + 4-pt star catchlights, blush cheeks, puffed mustache, nose, tongue
    for sg, nm in ((-1, "L"), (1, "R")):
        sparkle_eye(b, f"{p}_eye{nm}", cx, cy, zb, R, s, 41, sg * 15, rx=0.0108, ry=0.0128, rz=0.0058, off=0.0012)
        flat_on_dome(b, f"{p}_cheek{nm}", "pink_soft", cx, cy, zb, R, s, 24, sg * 34, 0.0135, 0.0092, 0.0036,
                     off=0.0008)
        gm = surf_grp(cx, cy, zb, R, s, 26, sg * 4, 0.0038)
        b.tube(f"{p}_mustache{nm}", "white_frosting", (0, 0, 0), mustache_pts(sg, 1.72), 0.0044, 0.0018,
               seg=10, g=gm)
        b.fdome(f"{p}_mPuff{nm}", "white_frosting", (sg * 0.0225, 0.0055, -0.001), 0.0056, 0.0062,
                flutes=8, amp=0.16, twist=50.0, seg=14, rings=6, rot=(78, 0, 0), g=gm)
    flat_on_dome(b, f"{p}_nose", "choco_dark", cx, cy, zb, R, s, 34, 0, 0.0082, 0.0065, 0.0054, off=0.0018)
    flat_on_dome(b, f"{p}_tongue", "pink_soft", cx, cy, zb, R, s, 20, 2, 0.0054, 0.0062, 0.0034, off=0.0018)

    # 34 alternating whipped cream micro shells + silver/pink pearls + hollow fondant star picks
    shell_border(b, f"{p}_bd", cx, cy, zb, R + 0.003, 34, 0.0084,
                 ["ube_purple", "periwinkle_fabric", "melon_light"],
                 pearls=("chrome", "pink_hot"), pearl_every=2,
                 stars=["pink_hot", "yellow_star", "cyan"], star_outer=0.014)

    # Crown: yellow cream rosette swirl + dimpled ruby cherry on curved green stem
    z0 = zb + H + 0.0025
    b.fdome(f"{p}_swirl", "yellow_star", (cx, cy, z0 - 0.003), 0.027, 0.028, flutes=12, amp=0.16, twist=105.0,
            seg=36, rings=16)
    zt = z0 - 0.003 + 0.028
    b.cherry(f"{p}_cherry", (cx, cy, zt - 0.007), 0.0168)
    zc = zt - 0.007 + 0.0195
    pts = [(0.020 * t * t, 0.0, 0.040 * t - 0.006 * t * t) for t in [i / 8.0 for i in range(9)]]
    b.tube(f"{p}_stem", "stem_green", (cx, cy, zc - 0.002), pts, 0.0018, 0.0011, seg=6)
    return zc - 0.002 + 0.040


def banoffee20(b: B, p: str, cx: float, cy: float, zb: float, ribbon: bool = False) -> float:
    """Signature Banoffee ø20cm (+15%). zb = top of the cake board. Returns top Z."""
    R, s = 0.115, 0.82
    H = R * s
    b.dome(f"{p}_body", "cake_banoffee_frosting", (cx, cy, zb), R, H, seg=48, rings=22)

    # Multi-rosette pastel-rainbow buttercream pom-pom ears (12 swirled fluted_dome puffs per ear!)
    pal_l = ["pink_soft", "yellow_star", "cyan_pale", "ube_purple", "melon_light", "frosting_velvet_rainbow"]
    pal_r = ["cyan_pale", "pink_hot", "yellow_star", "melon_light", "ube_purple", "frosting_velvet_rainbow"]
    for sg, nm, pal in ((-1, "L", pal_l), (1, "R", pal_r)):
        ge = ear_frame(cx, cy, zb, R, H, 0.068, sg, 0.006, 0.024, 24.0)
        rosette_ear_cluster(
            b, f"{p}_ear{nm}", ge, "frosting_velvet_rainbow", pal,
            core_r=0.032, core_h=0.040, ring_n=8, ring_r=0.029, puff_r=0.0135, puff_h=0.0155,
            crown_z=0.028, front_n=4, front_r=0.015,
        )
        if not ribbon:
            sp = [(x, y, 0.0) for x, y, _ in spiral_pts(0.0125, 0.0020, 2.2, 44)]
            b.tube(f"{p}_curl{nm}", "lime", (0.0, -0.033, 0.028), sp, 0.0025, 0.0018, seg=8,
                   rot=(82, 0, 0), g=ge)

    # Face on classic Banoffee (matching real signature-banoffee-20cm.jpg!)
    if not ribbon:
        for sg, nm in ((-1, "L"), (1, "R")):
            sparkle_eye(b, f"{p}_eye{nm}", cx, cy, zb, R, s, 36, sg * 14, rx=0.0092, ry=0.0108, rz=0.0052, off=0.0012)
            flat_on_dome(b, f"{p}_cheek{nm}", "pink_soft", cx, cy, zb, R, s, 21, sg * 32, 0.0135, 0.0090, 0.0034,
                         off=0.0008)
            gm = surf_grp(cx, cy, zb, R, s, 22, sg * 4, 0.0038)
            b.tube(f"{p}_mustache{nm}", "white_frosting", (0, 0, 0), mustache_pts(sg, 1.75), 0.0044, 0.0018,
                   seg=10, g=gm)
            b.fdome(f"{p}_mPuff{nm}", "white_frosting", (sg * 0.023, 0.0055, -0.001), 0.0058, 0.0062,
                    flutes=8, amp=0.16, twist=50.0, seg=14, rings=6, rot=(78, 0, 0), g=gm)
        flat_on_dome(b, f"{p}_nose", "choco_dark", cx, cy, zb, R, s, 30, 0, 0.0085, 0.0065, 0.0052, off=0.0018)
        flat_on_dome(b, f"{p}_tongue", "pink_soft", cx, cy, zb, R, s, 16, 2, 0.0050, 0.0056, 0.0030, off=0.0018)

    # 3D protruding beveled fondant stars + chrome pearl dragees
    stars = [(52, -52, 0.025, "ube_purple"), (42, -24, 0.024, "pink_hot"), (49, 26, 0.026, "yellow_star"),
             (30, 52, 0.030, "cyan"), (18, -36, 0.025, "yellow_star"), (24, 14, 0.020, "pink_soft"),
             (60, 14, 0.019, "pink_hot"), (12, 62, 0.021, "pink_hot")]
    for i, (phi, az, o, m) in enumerate(stars):
        if ribbon and abs(az) < 26 and 6 < phi < 68:
            continue
        if (not ribbon) and abs(az) < 24 and 14 < phi < 48:
            continue
        fondant_star(b, f"{p}_star{i}", m, cx, cy, zb, R, s, phi, az, o, depth=0.006, start=90 + 9 * i,
                     pearl=(i % 2 == 0))

    # 36 alternating whipped cream shells + silver/pink pearls + hollow star picks
    shell_border(b, f"{p}_bd", cx, cy, zb, R + 0.003, 36, 0.0080,
                 ["white_frosting", "frosting_velvet_rainbow", "pink_blush"],
                 pearls=("chrome", "pink_hot", "chrome"), pearl_every=2,
                 stars=["cyan", "yellow_star", "pink_hot"], star_outer=0.0155)
    b.star_hollow(f"{p}_hollowC", "cyan", (cx + 0.062, cy - R - 0.020, zb + 0.016), 0.016, 0.0074,
                  hole_ratio=0.52, depth=0.006, rot=(90.0, 0.0, 0.0))

    if ribbon:
        prof = dome_band_profile(R, s, 15.0, 32.0, 0.0032, 0.0004, 8)
        b.lathe(f"{p}_waistBand", "mint_ribbon", (cx, cy, zb), prof, seg=64)
        for k, ph in enumerate((15.5, 31.5)):
            pos, _ = ell(cx, cy, zb, R, s, ph, 0.0, off=0.0034)
            rho = math.hypot(pos[0] - cx, pos[1] - cy)
            b.tube(f"{p}_bandEdge{k}", "mint_ribbon", (cx, cy, pos[2]),
                   [(rho * math.cos(2 * math.pi * i / 64), rho * math.sin(2 * math.pi * i / 64), 0.0)
                    for i in range(64)], 0.0017, seg=5, closed=True)
        # Lush overlapping double-loop satin bow
        g = surf_grp(cx, cy, zb, R, s, 26, 0, off=0.004)
        b.bow(f"{p}_bowOuter", "mint_ribbon", (0, 0, 0.009), width=0.158, height=0.076, depth=0.040,
              rot=(-90, 0, 0), g=g)
        b.bow(f"{p}_bowInner", "mint_ribbon", (0, 0.004, 0.014), width=0.112, height=0.055, depth=0.030,
              rot=(-84, 5, 0), g=g)
        # Organic 6-segment draped ribbon tails hugging the curved dome down onto the cake board
        for sg in (-1, 1):
            az_base = sg * 9.5
            phis = [25, 20, 15, 10, 5.5, 1.5]
            widths = [0.028, 0.031, 0.034, 0.037, 0.039, 0.041]
            for j in range(len(phis) - 1):
                hi, lo = phis[j], phis[j + 1]
                az_hi = az_base + sg * (j * 0.8)
                az_lo = az_base + sg * ((j + 1) * 0.8)
                ph, _ = ell(cx, cy, zb, R, s, hi, az_hi)
                pl, _ = ell(cx, cy, zb, R, s, lo, az_lo)
                L = math.dist(ph, pl) * 1.12
                gg = surf_grp(cx, cy, zb, R, s, (hi + lo) / 2.0, (az_hi + az_lo) / 2.0, off=0.0040)
                wh, wl = widths[j], widths[j + 1]
                b.poly(f"{p}_tail{sg}_{j}", "mint_ribbon",
                       [(-wl / 2, -L / 2), (wl / 2, -L / 2), (wh / 2, L / 2), (-wh / 2, L / 2)],
                       0.0026, (0, 0, 0), g=gg)
            az_end = az_base + sg * 4.5
            xx = cx + math.sin(math.radians(az_end)) * (R + 0.024)
            yy = cy - math.cos(math.radians(az_end)) * (R + 0.024)
            b.poly(f"{p}_tailFlat{sg}", "mint_ribbon",
                   [(-0.021, 0.022), (0.021, 0.022), (0.024, -0.022), (0.0, -0.012), (-0.024, -0.022)],
                   0.0028, (xx, yy, zb + 0.0014), rot=(0, 0, az_end))
        return zb + H + 0.055
    return zb + H + 0.055


def tux_cat10(b: B, p: str, cx: float, cy: float, zb: float) -> float:
    """Banoffee tux cat ø10cm (+15%)."""
    R, s = 0.0575, 1.0
    H = R * s
    b.dome(f"{p}_body", "cake_tux_frosting", (cx, cy, zb), R, H, seg=44, rings=18)

    # Multi-rosette piped cocoa buttercream ear clusters + pink piped spiral scroll
    for sg, nm in ((-1, "L"), (1, "R")):
        ge = ear_frame(cx, cy, zb, R, H, 0.034, sg, 0.004, 0.016, 16.0)
        rosette_ear_cluster(
            b, f"{p}_ear{nm}", ge, "tuxedo_black",
            ["tuxedo_black", "tuxedo_black", "choco_dark"],
            core_r=0.017, core_h=0.036, ring_n=8, ring_r=0.0145, puff_r=0.0068, puff_h=0.0085,
            crown_z=0.018, front_n=4, front_r=0.008,
        )
        sp = [(x, y, 0.0) for x, y, _ in spiral_pts(0.0115, 0.0018, 2.1, 40)]
        b.tube(f"{p}_scroll{nm}", "pink_hot", (0, -0.0175, 0.022), sp, 0.0022, 0.0016, seg=6, rot=(84, 0, 0), g=ge)

    # Fluted white muzzle, blaze, nose, tongue
    for sg, nm in ((-1, "L"), (1, "R")):
        pos, n = ell(cx, cy, zb, R, s, 20, sg * 11, off=-0.003)
        b.fdome(f"{p}_cheek{nm}", "white_frosting", pos, 0.0130, 0.0105, flutes=10, amp=0.14, twist=45.0, seg=18,
                rings=8, rot=(90 - n, 0, sg * 11))
    pos, n = ell(cx, cy, zb, R, s, 41, 0, off=-0.002)
    b.fdome(f"{p}_blaze", "white_frosting", pos, 0.0074, 0.0105, flutes=8, amp=0.12, twist=25.0, seg=14, rings=6,
            rot=(90 - n, 0, 0))
    flat_on_dome(b, f"{p}_nose", "choco_dark", cx, cy, zb, R, s, 27, 0, 0.0052, 0.0044, 0.0036, off=0.0074)
    flat_on_dome(b, f"{p}_tongue", "pink_soft", cx, cy, zb, R, s, 19, 3, 0.0038, 0.0042, 0.0024, off=0.0074)

    # Sparkle eyes: cream dome + 3D cyan star + crisp white 4-pt star glint
    for sg, nm in ((-1, "L"), (1, "R")):
        flat_on_dome(b, f"{p}_eye{nm}", "custard_yellow", cx, cy, zb, R, s, 47, sg * 17, 0.0070, 0.0070, 0.0034,
                     off=0.0008)
        g_e = surf_grp(cx, cy, zb, R, s, 47, sg * 17, 0.0042)
        b.star(f"{p}_eyeStar{nm}", "cyan", (0, 0, 0), 0.0050, 0.0022, 0.0018, g=g_e)
        b.poly(f"{p}_eyeGlint{nm}", "white_ceramic", star_points_2d(0.0022, 0.0008, 4, 0.0), 0.0010,
               (0.0012, 0.0012, 0.0012), g=g_e)

    for i, (phi, az) in enumerate([(62, -36), (58, 38), (32, -50), (30, 52)]):
        fondant_star(b, f"{p}_pinkStar{i}", "pink_hot", cx, cy, zb, R, s, phi, az, 0.0085, depth=0.006,
                     pearl=(i < 2))

    # Flanking hollow 3D yellow star fondant picks
    for sg, nm in ((-1, "L"), (1, "R")):
        b.star_hollow(f"{p}_halo{nm}", "yellow_star", (cx + sg * 0.072, cy - 0.016, zb + 0.0245), 0.026, 0.0115,
                      hole_ratio=0.52, depth=0.006, rot=(90.0, 0.0, 0.0), start=90 + sg * 8)
        b.cyl(f"{p}_haloPick{nm}", "yellow_star", cx + sg * 0.072, cy - 0.016, zb, 0.0245 - 0.026 * 0.78, 0.0014,
              seg=8)

    shell_border(b, f"{p}_bd", cx, cy, zb, R + 0.003, 32, 0.0054, ["mint_ribbon", "periwinkle_fabric", "cyan_pale"],
                 pearls=("chrome", "pink_hot"), pearl_every=2, stars=["pink_hot", "yellow_star"], star_outer=0.011)
    return zb + H + 0.02


def mewi12(b: B, p: str, cx: float, cy: float, zb: float) -> float:
    """Mewi Cheesecake ø12cm (+15%): tall straight-sided body with domed top, multi-rosette ears, bows & candles."""
    R, hc, s = 0.069, 0.050, 0.85
    zd = zb + hc
    H = R * s
    prof = [(0.0, 0.0), (R * 0.985, 0.0), (R, 0.003), (R * 1.004, hc * 0.5), (R, hc)]
    prof += [(R * math.cos(math.radians(a)), hc + H * math.sin(math.radians(a))) for a in range(10, 91, 10)]
    b.lathe(f"{p}_body", "cake_mewi_frosting", (cx, cy, zb), prof, seg=48)

    # Multi-rosette white/blush piped ears + dainty pink satin ear bows
    for sg, nm in ((-1, "L"), (1, "R")):
        ge = ear_frame(cx, cy, zd, R, H, 0.044, sg, 0.004, 0.018, 16.0)
        rosette_ear_cluster(
            b, f"{p}_ear{nm}", ge, "white_frosting",
            ["white_frosting", "frosting_velvet_rainbow", "pink_blush"],
            core_r=0.020, core_h=0.054, ring_n=8, ring_r=0.0175, puff_r=0.0076, puff_h=0.0095,
            crown_z=0.024, front_n=4, front_r=0.009,
        )
        gr = surf_grp(cx, cy, zd, R, s, 56, sg * 40, off=0.001)
        b.bow(f"{p}_ribbon{nm}", "pink_soft", (0, 0, 0.0045), width=0.046, height=0.025, depth=0.016,
              rot=(-88, 0, 0), g=gr)

    # Face: piped cream eye puffs with 3D pink star eyes + 4-pt sparkle + puffed mustache + blush + tiny tongue
    for sg, nm in ((-1, "L"), (1, "R")):
        flat_on_dome(b, f"{p}_bean{nm}", "white_frosting", cx, cy, zd, R, s, 34, sg * 17, 0.0125, 0.0105, 0.0054,
                     off=0.0006)
        g_e = surf_grp(cx, cy, zd, R, s, 34, sg * 17, 0.0052)
        b.star(f"{p}_eye{nm}", "pink_hot", (0, 0, 0), 0.0090, 0.0040, 0.0036, g=g_e)
        b.poly(f"{p}_eyeGlint{nm}", "white_ceramic", star_points_2d(0.0026, 0.0009, 4, 0.0), 0.0012,
               (0.0015, 0.0015, 0.0020), g=g_e)
        flat_on_dome(b, f"{p}_cheek{nm}", "pink_blush", cx, cy, zd, R, s, 21, sg * 32, 0.0105, 0.0072, 0.0028,
                     off=0.0006)
        gm = surf_grp(cx, cy, zd, R, s, 21, sg * 9, 0.0034)
        b.tube(f"{p}_mustache{nm}", "white_frosting", (0, 0, 0), mustache_pts(sg, 0.90), 0.0030, 0.0012, seg=8, g=gm)
    flat_on_dome(b, f"{p}_nose", "pink_blush", cx, cy, zd, R, s, 26, 0, 0.0048, 0.0038, 0.0036, off=0.0014)
    flat_on_dome(b, f"{p}_tongue", "pink_soft", cx, cy, zd, R, s, 16, 2, 0.0036, 0.0040, 0.0024, off=0.0012)

    for i, (phi, az, o, m) in enumerate([(12, -52, 0.020, "pink_soft"), (14, 52, 0.020, "pink_soft"),
                                         (50, -30, 0.012, "cyan"), (8, 22, 0.011, "pink_hot")]):
        fondant_star(b, f"{p}_star{i}", m, cx, cy, zd, R, s, phi, az, o, depth=0.006, start=90 + 14 * i,
                     pearl=(i < 2))

    shell_border(b, f"{p}_bd", cx, cy, zb, R + 0.003, 32, 0.0056,
                 ["pink_blush", "periwinkle_fabric", "white_frosting"],
                 pearls=("chrome", "pink_hot"), pearl_every=2, stars=["cyan", "cyan", "pink_hot"], star_outer=0.012)

    for sg, nm in ((-1, "L"), (1, "R")):
        xs, ys = cx + sg * 0.034, cy - R - 0.016
        b.star_hollow(f"{p}_hollow{nm}", "cyan", (xs, ys, zb + 0.030), 0.020, 0.009,
                      hole_ratio=0.52, depth=0.0058, rot=(90.0, 0.0, 0.0), start=90 + sg * 6)
        b.cyl(f"{p}_pick{nm}", "cyan", xs, ys, zb, 0.030 - 0.020 * 0.78, 0.0012, seg=6)
        xx, yy = cx + sg * 0.080, cy - 0.010
        b.lathe(f"{p}_holder{nm}", "pink_blush_gloss", (xx, yy, zb),
                [(0.0, 0.0), (0.0058, 0.0), (0.0066, 0.002), (0.0046, 0.006), (0.0050, 0.008), (0.0, 0.008)], seg=16)
        b.cyl(f"{p}_candle{nm}", "pink_hot", xx, yy, zb + 0.008, 0.042, 0.0027, seg=10)
        for q, zz in enumerate((0.0185, 0.0325)):
            b.cyl(f"{p}_candleBand{nm}{q}", "white_matte", xx, yy, zb + zz, 0.004, 0.00285, seg=10)
        b.cyl(f"{p}_wick{nm}", "ink_steel", xx, yy, zb + 0.050, 0.005, 0.0004, seg=6)
        b.lathe(f"{p}_flame{nm}", "yellow_star", (xx, yy, zb + 0.0545),
                [(0.0, 0.0), (0.0032, 0.0035), (0.0022, 0.009), (0.0, 0.0135)], seg=10)
    return zd + H + 0.02


def cake_slice(b: B, p: str, cx: float, cy: float, zb: float, kind: str = "banoffee", sc: float = 1.0,
               rotz: float = 0.0, doily: bool = True) -> float:
    """Sculpted 4-layer patisserie slice on white lace paper doily:
      1) biscuit_crumb baked crust
      2) protruding glossy glaze_caramel / strawberry_glaze compote layer + drip beads
      3) airy sponge_crumb layer
      4) whipped mousse cream + sculpted chocolate curl garnish + banana/melon coin
         + piped back crest rosette + mini cat ear + cherry on stem.
    Apex toward local -X, curved back toward +X."""
    g = Grp((cx, cy, zb), (0.0, 0.0, rotz))
    z = 0.0
    if doily:
        z = b.lace_doily(f"{p}_doily", 0.006 * sc, 0.0, 0.0, 0.064 * sc, scallops=24, depth=0.0009,
                         embossed=False, g=g)
    Rs = 0.115 * sc
    half = math.radians(25)
    arc = [(Rs * math.cos(-half + 2 * half * i / 12), Rs * math.sin(-half + 2 * half * i / 12)) for i in range(13)]
    base = [(x - Rs / 2, y) for x, y in [(0.0, 0.0)] + arc]

    def scaled(f):
        return [(x * f, y * f) for x, y in base]

    # Layer 1: biscuit_crumb baked crust
    h1 = 0.0105 * sc
    b.poly(f"{p}_biscuit", "choco_dark" if kind == "banoffee" else "biscuit_crumb",
           base, h1, (0, 0, z + h1 / 2), g=g)
    if kind == "banoffee":
        b.poly(f"{p}_crumbRim", "biscuit_crumb", scaled(1.006), 0.0028 * sc, (0, 0, z + h1 - 0.0014 * sc), g=g)
    z += h1

    # Layer 2: protruding glossy glaze_caramel / strawberry compote layer + cut-edge glaze meniscus droplets
    h2 = 0.0046 * sc
    glaze_m = "glaze_caramel" if kind == "banoffee" else "glaze_melon_gloss"
    b.poly(f"{p}_glazeLayer", glaze_m, scaled(1.018), h2, (0, 0, z + h2 / 2), g=g)
    for sgn_f in (-1, 1):
        af = sgn_f * half
        for k, u_f in enumerate((0.032 * sc, 0.064 * sc, 0.094 * sc)):
            bx = -Rs / 2 * 1.018 + u_f * math.cos(af)
            by = u_f * math.sin(af)
            b.sph(f"{p}_glazeDrop{sgn_f}_{k}", glaze_m, (bx, by, z + h2 * 0.35), 0.0024 * sc,
                  sc=(1.0, 1.0, 1.55), seg=8, rings=5, g=g)
    z += h2

    # Layer 3: airy sponge_crumb layer
    h3 = 0.0155 * sc
    b.poly(f"{p}_sponge", "sponge_crumb", scaled(0.985), h3, (0, 0, z + h3 / 2), g=g)
    z += h3

    # Layer 4: whipped mousse cream wedge + plush top crown
    h4 = 0.0135 * sc
    b.poly(f"{p}_mousse", "white_frosting", scaled(0.972), h4, (0, 0, z + h4 / 2), g=g)
    top = z + h4
    xc = 0.022 * sc
    b.fdome(f"{p}_frosting", "white_frosting", (xc, 0.0, top - 0.002 * sc), 0.033 * sc, 0.030 * sc,
            flutes=12, amp=0.14, twist=70.0, seg=30, rings=12, g=g)
    ztop = top - 0.002 * sc + 0.030 * sc

    # Piped back crest rosette + mini cat ear at back shoulder
    b.fdome(f"{p}_backCrest", "frosting_velvet_rainbow", (0.044 * sc, -0.020 * sc, top - 0.002 * sc),
            0.016 * sc, 0.020 * sc, flutes=10, amp=0.18, twist=90.0, seg=18, rings=8, g=g)
    ex, ey = (Rs * math.cos(half) - Rs / 2) * 0.90, Rs * math.sin(half) * 0.80
    b.fdome(f"{p}_ear", "white_frosting", (ex, ey, top - 0.004 * sc), 0.0125 * sc, 0.029 * sc,
            flutes=10, amp=0.14, twist=35.0, seg=18, rings=8, g=g)
    b.fdome(f"{p}_earIn", "pink_blush", (ex, ey - 0.0075 * sc, top + 0.006 * sc), 0.0072 * sc, 0.016 * sc,
            flutes=6, amp=0.12, twist=15.0, seg=12, rings=6, rot=(70, 0, 0), g=g)

    # 3D sculpted chocolate curl garnish (helical shaved dark chocolate ribbon)
    curl_pts = [(0.0065 * sc * math.cos(2.4 * math.pi * i / 18),
                 0.0065 * sc * math.sin(2.4 * math.pi * i / 18),
                 0.018 * sc * (i / 18.0)) for i in range(19)]
    b.tube(f"{p}_chocoCurl", "choco_dark", (-0.008 * sc, 0.014 * sc, top + 0.004 * sc), curl_pts,
           0.0026 * sc, 0.0014 * sc, seg=8, rot=(36, -24, 15), g=g)

    # Round banana / melon coin garnish resting against top crest
    coin_m = "custard_yellow" if kind == "banoffee" else "glaze_melon_gloss"
    b.cyl(f"{p}_coinTop", coin_m, 0.010 * sc, -0.026 * sc, top + 0.004 * sc, 0.0045 * sc, 0.0115 * sc,
          seg=20, rot=(42, 16, -20), g=g)

    # Cherry on curved stem crowning the frosting rosette
    b.cherry(f"{p}_cherry", (xc, 0.0, ztop - 0.004 * sc), 0.0098 * sc, g=g)
    b.tube(f"{p}_stem", "stem_green", (xc, 0.0, ztop - 0.004 * sc + 0.0115 * sc),
           [(0.007 * sc * t * t, 0.0, 0.018 * sc * t) for t in [i / 6 for i in range(7)]], 0.0010, 0.0007, seg=5, g=g)

    # 3 star-cut banana/melon coins along the cut flank + mini star sprinkles
    ax = -Rs / 2 * 0.98
    for i, u in enumerate((0.038 * sc, 0.063 * sc, 0.088 * sc)):
        a = -half
        pos = (ax + u * math.cos(a) + math.sin(a) * 0.0018, u * math.sin(a) - math.cos(a) * 0.0018,
               z - h3 * 0.45)
        b.star(f"{p}_flankCoin{i}", "custard_yellow" if kind == "banoffee" else ("glaze_melon_gloss", "pink_hot", "yellow_star")[i],
               pos, 0.0125 * sc, 0.0058 * sc, 0.0040, rot=(90, 0, -25), g=g)
    for i, (dx, dy, m) in enumerate([(0.012, -0.006, "pink_hot"), (-0.006, 0.010, "cyan"), (0.002, 0.014, "yellow_star")]):
        b.star(f"{p}_sprinkle{i}", m, (xc + dx * sc, dy * sc, ztop - 0.003 * sc), 0.0056 * sc, 0.0025 * sc, 0.0016,
               rot=(0, 0, 40 * i), g=g)

    # Back border micro shells + silver pearls (resting cleanly on z=z_doily)
    z_heel = 0.0009 if doily else 0.0
    for i in range(7):
        a = math.radians(-21 + 7 * i)
        bx, by = Rs * math.cos(a) - Rs / 2 + 0.001, Rs * math.sin(a)
        b.fdome(f"{p}_shell{i}", "mint_ribbon" if kind == "banoffee" else "pink_blush",
                (bx, by, z_heel), 0.0058 * sc, 0.0062 * sc, flutes=8, amp=0.2, twist=45.0, seg=12, rings=5,
                rot=(0, 24, math.degrees(a)), g=g)
        if i % 2 == 0:
            b.sph(f"{p}_heelPearl{i}", "chrome", (bx + 0.002 * sc, by, z_heel + 0.0024 * sc), 0.0022 * sc,
                  seg=8, rings=5, g=g)
    return zb + ztop + 0.025


# --------------------------------------------------------------------------------------
# MID-SHELF PASTRIES (all emitted in the 18-degree tilted riser frames built by arch-atelier-v3)
# --------------------------------------------------------------------------------------
def riser_frame(cx: float) -> Grp:
    return Grp((cx, UPPER_RISER_Y, UPPER_RISER_Z), (UPPER_RISER_TILT, 0.0, 0.0))


def cinnamon_roll(b: B, p, g: Grp, x, y):
    """Spiral_roll (2.5 turns) with visible dark cinnamon spiral veins, glossy vanilla glaze drizzle,
    piped buttercream swirl rosette, toasted pecan crumble & pastel star sprinkles."""
    H = 0.040
    ox, oy = x - 0.0025, y - 0.003
    b.roll(f"{p}_dough", "pastry_gold", (ox, oy, 0.0), radius=0.046, height=H, turns=2.5, ribbon_w=0.011, g=g)
    # Thin glossy glaze crown hugging the dough spiral (doesn't bury the flaky coils!)
    b.drip(f"{p}_icingCrown", "white_frosting", (ox, oy, 0.036), radius=0.0375, height=0.0042, drips=12,
           drop_min=0.007, drop_max=0.017, thick=0.0018, rim_h=0.0028, wave_amp=0.0016, flare=0.0010, seed=11, g=g)
    # Visible dark baked cinnamon-sugar spiral veins rising proud above the glaze crown
    coil = []
    for k in range(65):
        t = k / 64.0
        a = 2 * math.pi * 2.35 * t + 0.4
        r = 0.004 + 0.031 * t
        coil.append((r * math.cos(a), r * math.sin(a), 0.0414 - (r / 0.042) ** 2 * 0.0028))
    b.tube(f"{p}_coil", "choco_dark", (ox, oy, 0.0), coil, 0.0024, 0.0016, seg=8, g=g)
    # Sculpted piped buttercream swirl rosette in center + thin caramel gloss ribbon
    b.fdome(f"{p}_swirlPeak", "white_frosting", (ox, oy, 0.0385), 0.0135, 0.011, flutes=10, amp=0.22, twist=150.0, seg=24, rings=10, g=g)
    frost_rib = [(pt[0] * 0.88, pt[1] * 0.88, pt[2] + 0.0006) for pt in coil[10::2]]
    b.tube(f"{p}_frostSpiral", "glaze_caramel", (ox, oy, 0.0), frost_rib, 0.0013, 0.0010, seg=6, g=g)
    # Toasted pecan crumble nuggets around top crown
    for k, (px, py, rot_p) in enumerate([(-0.024, 0.012, 20), (0.022, 0.018, -35), (-0.018, -0.022, 50),
                                         (0.025, -0.014, -15), (0.004, 0.028, 70), (-0.006, -0.028, -60),
                                         (0.014, 0.004, 42), (-0.012, 0.002, -48)]):
        b.sph(f"{p}_pecan{k}", "biscuit_crumb" if k % 2 == 0 else "oak_dark",
              (ox + px, oy + py, 0.0402 - 0.0015 * ((px * px + py * py) / 0.001)), 0.0034,
              sc=(1.45, 0.85, 0.62), rot=(15 * (k % 3), -12 * (k % 2), rot_p), seg=8, rings=5, g=g)
    cols = ["pink_hot", "cyan", "ube_purple", "pink_soft", "cyan", "pink_hot", "yellow_star", "lime"]
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.4
        b.star(f"{p}_sprinkle{i}", cols[i], (ox + 0.032 * math.cos(a), oy + 0.032 * math.sin(a), 0.0405),
               0.0056, 0.0025, 0.0016, rot=(0, 0, 37 * i), g=g)


def tart(b: B, p, g: Grp, x, y, kind):
    """High-flute ruffled_cup (flutes=32) with torch-blistered caramel custard pockets, tall multi-turn
    piped ganache/ube spiral peaks (twist=165), 24K gold-leaf flakes, and sculpted fondant micro-bears."""
    b.cup(f"{p}_shell", "pastry_gold", (x, y, 0.0), 0.024, 0.037, 0.027, flutes=32, amp=0.0016, g=g)
    zf = 0.0185
    if kind == "custard":
        b.dome(f"{p}_custard", "custard_yellow", (x, y, zf), 0.0305, 0.0172, seg=40, rings=14, uv="fit_top", g=g)
        # Torch-blistered caramel custard pockets (glaze_caramel + choco_dark blisters)
        for i, (dx, dy, rb, bm) in enumerate([
            (-0.010, 0.007, 0.0055, "glaze_caramel"), (0.011, -0.005, 0.0046, "choco_dark"),
            (0.002, 0.013, 0.0042, "glaze_caramel"), (-0.004, -0.012, 0.0040, "choco_dark"),
            (0.015, 0.009, 0.0036, "glaze_caramel"), (-0.016, -0.004, 0.0034, "glaze_caramel"),
        ]):
            zz = zf + 0.0172 * math.sqrt(max(0.0, 1.0 - (math.hypot(dx, dy) / 0.0305) ** 2))
            b.sph(f"{p}_blister{i}", bm, (x + dx, y + dy, zz - 0.0010), rb, sc=(1.25, 0.90, 0.45),
                  rot=(0, 0, 38 * i), seg=10, rings=6, g=g)
        # 24K brass gold-leaf micro-flakes
        for i, (dx, dy) in enumerate([(-0.004, 0.014), (0.015, -0.011), (-0.014, -0.010)]):
            zz = zf + 0.0172 * math.sqrt(max(0.0, 1.0 - (math.hypot(dx, dy) / 0.0305) ** 2))
            b.poly(f"{p}_goldLeaf{i}", "brass", [(-0.0035, -0.002), (0.003, -0.003), (0.004, 0.0025), (-0.002, 0.0032)],
                   0.0008, (x + dx, y + dy, zz + 0.0008), rot=(12, -8, 45 * i), g=g)
        gg = g.sub((x, y, zf + 0.0165), (0, 0, 18))
        bear3d(b, f"{p}_bear", "cyan", gg.sub((0.0095, 0.0035, -0.0010)), 0.0086)
        for i, (dx, dy, m) in enumerate([(-0.015, -0.008, "pink_hot"), (0.014, -0.014, "lime"), (-0.016, 0.012, "ube_purple")]):
            zz = zf + 0.0172 * math.sqrt(max(0.0, 1.0 - (math.hypot(dx, dy) / 0.0305) ** 2))
            b.star(f"{p}_spr{i}", m, (x + dx, y + dy, zz + 0.0006), 0.0062, 0.0028, 0.0016, rot=(0, 0, 31 * i), g=g)
    elif kind == "ube":
        # Tall multi-turn piped ube spiral peak (twist=165) + secondary spiral kiss + sleeping mint bear
        b.fdome(f"{p}_ube", "ube_purple", (x, y, zf), 0.0305, 0.029, flutes=12, amp=0.16, twist=165.0,
                seg=40, rings=16, g=g)
        b.fdome(f"{p}_ubePeak", "ube_purple", (x, y, zf + 0.022), 0.0135, 0.015, flutes=10, amp=0.14, twist=165.0,
                seg=24, rings=10, g=g)
        gg = g.sub((x, y, zf + 0.0175), (0, 0, -24))
        bear3d(b, f"{p}_bear", "melon_light", gg.sub((-0.0115, -0.0085, 0.0)), 0.0086)
        for i, (dx, dy) in enumerate([(0.014, -0.008), (-0.014, 0.010), (0.005, 0.015)]):
            b.poly(f"{p}_goldLeaf{i}", "brass", [(-0.0032, -0.002), (0.003, -0.0025), (0.0035, 0.0025), (-0.0018, 0.003)],
                   0.0008, (x + dx, y + dy, zf + 0.0175), rot=(28, -14, 55 * i), g=g)
        b.star(f"{p}_topStar", "yellow_star", (x, y, zf + 0.0372), 0.0092, 0.0042, 0.0032, g=g)
        for i, (dx, dy, m) in enumerate([(0.014, -0.012, "pink_soft"), (-0.015, 0.006, "cyan"), (0.004, 0.017, "lime")]):
            b.star(f"{p}_spr{i}", m, (x + dx, y + dy, zf + 0.0160), 0.0058, 0.0026, 0.0016, rot=(0, 0, 40 * i), g=g)
    else:  # choco ganache swirl + tall piped white cream peak + 24K gold leaf + micro bear
        b.fdome(f"{p}_ganache", "choco_dark", (x, y, zf), 0.0300, 0.025, flutes=8, amp=0.10, twist=165.0,
                seg=36, rings=16, g=g)
        zt = zf + 0.020
        b.fdome(f"{p}_peak", "white_frosting", (x, y, zt), 0.0185, 0.024, flutes=10, amp=0.16, twist=165.0,
                seg=28, rings=12, g=g)
        gg = g.sub((x, y, zf + 0.0185), (0, 0, -15))
        bear3d(b, f"{p}_bear", "melon_teal", gg.sub((-0.0135, -0.009, 0.0)), 0.0086, muzzle="white_frosting")
        for i, (dx, dy) in enumerate([(0.012, 0.006), (-0.009, 0.011), (0.008, -0.013)]):
            b.poly(f"{p}_goldLeaf{i}", "brass", [(-0.0032, -0.002), (0.003, -0.0025), (0.0035, 0.0025), (-0.0018, 0.003)],
                   0.0008, (x + dx, y + dy, zt + 0.010), rot=(32, 18, 60 * i), g=g)
        for i, (dx, dy, m) in enumerate([(0.014, -0.006, "yellow_star"), (-0.003, -0.018, "ube_purple"), (0.012, 0.012, "cyan")]):
            b.star(f"{p}_spr{i}", m, (x + dx, y + dy, zf + 0.0225), 0.0064, 0.0029, 0.0016, rot=(0, 0, 40 * i), g=g)
        b.star(f"{p}_topStar", "pink_hot", (x + 0.002, y + 0.002, zt + 0.0242), 0.0072, 0.0032, 0.0026, g=g)


def croissant(b: B, p, g: Grp, x, y, rotz=0.0, white_glaze=False):
    """Deeply sculpted 7-lobe laminated croissant_horn with visible flaky golden-butter ridges,
    fine glossy icing drizzle ribbons, toasted almond slivers & wet glazed berry crown."""
    gg = g.sub((x, y, 0.0), (0, 0, rotz))
    b.horn(f"{p}_horn", "pastry_gold", (0, 0, 0), length=0.132, radius=0.033, lobes=7, curve=78.0, g=gg)
    glaze_m = "white_frosting" if white_glaze else "strawberry_glaze"
    # Delicate zigzag glossy icing drizzle ribbons following croissant arch (revealing laminated crust!)
    for di in range(5):
        xx_c = -0.028 + di * 0.014
        z_top = 0.056 - 0.014 * (xx_c / 0.05) ** 2
        y_ctr = 0.008 - 0.010 * (xx_c / 0.05) ** 2
        strand = [
            (xx_c - 0.004, y_ctr - 0.024, z_top - 0.018),
            (xx_c - 0.001, y_ctr - 0.011, z_top - 0.004),
            (xx_c + 0.002, y_ctr + 0.001, z_top + 0.001),
            (xx_c + 0.004, y_ctr + 0.012, z_top - 0.005),
            (xx_c + 0.006, y_ctr + 0.023, z_top - 0.019),
        ]
        b.tube(f"{p}_drizzle{di}", glaze_m, (0.0, 0.0, 0.0), strand, 0.0018, 0.0013, seg=7, g=gg)
    # Wet-gloss glazed strawberry / berry jewel nestled cleanly at central fold crown
    b.sph(f"{p}_berryCrown", "cherry_gloss" if not white_glaze else "glaze_caramel", (0.0, 0.007, 0.056), 0.0065,
          sc=(1.1, 1.0, 0.92), seg=12, rings=8, g=gg)
    # Toasted almond slivers (tapered beveled oval flakes)
    almond_pts = [(-0.0048, 0.0), (-0.0022, 0.0025), (0.0025, 0.0022), (0.0048, 0.0),
                  (0.0025, -0.0022), (-0.0022, -0.0025)]
    for i, (xx, dy, rz_a) in enumerate([(-0.022, 0.006, 28), (-0.006, -0.008, -18), (0.008, 0.009, 52),
                                        (0.022, -0.004, -34), (-0.034, -0.003, 14), (0.032, 0.005, -48)]):
        yt = 0.009 - 0.012 * (xx / 0.05) ** 2 + dy
        zt = 0.055 - 0.016 * (xx / 0.05) ** 2
        b.poly(f"{p}_almond{i}", "sponge_crumb", almond_pts, 0.0014, (xx, yt, zt),
               rot=(18 if dy < 0 else -14, -18 * (xx / 0.05), rz_a), g=gg)
    # Sugar pearls & crisp 3D pastel stars
    for k, (xx, dy, pm) in enumerate([(-0.028, 0.005, "chrome"), (-0.011, 0.011, "white_ceramic"),
                                      (0.013, 0.004, "chrome"), (0.027, -0.003, "white_ceramic"),
                                      (0.002, -0.010, "chrome")]):
        yt = 0.009 - 0.012 * (xx / 0.05) ** 2 + dy
        zt = 0.056 - 0.016 * (xx / 0.05) ** 2
        b.sph(f"{p}_pearl{k}", pm, (xx, yt, zt), 0.0022, seg=8, rings=5, g=gg)
    for i, (xx, dy, sm) in enumerate([(-0.016, -0.004, "pink_hot" if white_glaze else "white_frosting"),
                                      (0.008, -0.005, "yellow_star"),
                                      (0.019, -0.006, "white_frosting")]):
        yt = 0.009 - 0.012 * (xx / 0.05) ** 2 + dy
        zt = 0.056 - 0.016 * (xx / 0.05) ** 2
        b.star(f"{p}_wstar{i}", sm, (xx, yt, zt), 0.0050, 0.0022, 0.0015, rot=(0, 0, 33 * i), g=gg)


def cookie_prof(R, t):
    return [(0.0, 0.0), (R * 0.93, 0.0), (R, 0.20 * t), (R * 1.01, 0.62 * t), (R * 0.95, 0.92 * t), (R * 0.70, t),
            (R * 0.35, t * 1.06), (0.0, t * 1.08)]


def wishes_cookies(b: B, p, g: Grp):
    cols = (-0.047, 0.047)
    rows = (-0.072, 0.0, 0.072)
    # 1: bear-in-blanket rectangle (pink + aqua bears peeking out from a scalloped mint icing blanket)
    cx, cy = cols[0], rows[0]
    gc = g.sub((cx, cy, 0.0), (0, 0, 4))
    b.box(f"{p}_c1_bis", "biscuit_crumb", (0, 0, 0.00325), (0.058, 0.040, 0.0065), bevel=0.0016, g=gc)
    bear3d(b, f"{p}_c1_bearB", "cyan", gc.sub((-0.0125, 0.0070, 0.0065)), 0.0086)
    bear3d(b, f"{p}_c1_bearP", "pink_soft", gc.sub((0.0125, 0.0070, 0.0065)), 0.0086)
    blanket = scalloped_band_points_2d(0.052, 0.020, 6, 0.004)
    b.poly(f"{p}_c1_blanket", "mint_ribbon", blanket, 0.0034, (0, -0.0075, 0.0065 + 0.0017), g=gc)
    for i, (dx, m) in enumerate([(-0.018, "pink_hot"), (0.0, "yellow_star"), (0.017, "cyan")]):
        b.star(f"{p}_c1_s{i}", m, (dx, -0.0095, 0.0099 + 0.0006), 0.0045, 0.002, 0.0014, rot=(0, 0, 30 * i), g=gc)
    # 4: pink scalloped round with white piped cream border, mint + yellow bears
    cx, cy = cols[1], rows[0]
    gc = g.sub((cx, cy, 0.0), (0, 0, -6))
    b.lathe(f"{p}_c4_bis", "pink_velvet", (cx, cy, 0.0), cookie_prof(0.0235, 0.0072), seg=40, flutes=10, amp=0.05,
            rot=(0, 0, -6), g=g)
    for i in range(10):
        a = 2 * math.pi * i / 10
        b.fdome(f"{p}_c4_cream{i}", "white_frosting", (0.0205 * math.cos(a), 0.0205 * math.sin(a), 0.0058), 0.0045, 0.0042,
                flutes=6, amp=0.2, twist=40.0, seg=10, rings=5, g=gc)
    bear3d(b, f"{p}_c4_bearM", "melon_teal", gc.sub((-0.0075, 0.0070, 0.0072)), 0.0085)
    bear3d(b, f"{p}_c4_bearY", "custard_yellow", gc.sub((0.0085, -0.0050, 0.0072)), 0.0085)
    # 2: crumbly chocolate cookie + pastel swirled buttercream (flat spiral_roll icing) + yellow bear
    cx, cy = cols[0], rows[1]
    gc = g.sub((cx, cy, 0.0), (0, 0, 15))
    b.lathe(f"{p}_c2_cookie", "choco_dark", (cx, cy, 0.0), cookie_prof(0.0262, 0.0085), seg=40, flutes=11, amp=0.045, g=g)
    b.roll(f"{p}_c2_icing", "pink_blush", (-0.004 - 0.0013, 0.007 - 0.0015, 0.0085), radius=0.0165, height=0.0072,
           turns=2.4, ribbon_w=0.0055, g=gc)
    bear3d(b, f"{p}_c2_bear", "custard_yellow", gc.sub((0.005, -0.0105, 0.0085)), 0.0092)
    for i, (dx, dy, m) in enumerate([(0.012, 0.012, "pink_hot"), (-0.014, -0.004, "cyan"), (0.014, 0.0, "lime")]):
        b.star(f"{p}_c2_s{i}", m, (dx, dy, 0.0097), 0.0050, 0.0023, 0.0014, rot=(0, 0, 23 * i), g=gc)
    # 5: mint + chocolate striped rectangle with piped dots
    cx, cy = cols[1], rows[1]
    gc = g.sub((cx, cy, 0.0), (0, 0, 8))
    b.box(f"{p}_c5_choc", "choco_dark", (0, 0, 0.0035), (0.030, 0.052, 0.007), bevel=0.0014, g=gc)
    for sg in (-1, 1):
        b.box(f"{p}_c5_mint{sg}", "mint_ribbon", (sg * 0.0068, 0, 0.0070 + 0.0015), (0.0095, 0.048, 0.003), bevel=0.001, g=gc)
        for k in range(4):
            b.fdome(f"{p}_c5_dot{sg}{k}", "white_frosting", (sg * 0.0068, -0.0165 + k * 0.011, 0.0100), 0.0021, 0.0020,
                    flutes=6, amp=0.2, twist=30.0, seg=8, rings=4, g=gc)
    # 3: golden swirl round cookie + aqua swirled icing + ube bear + yellow star
    cx, cy = cols[0], rows[2]
    gc = g.sub((cx, cy, 0.0), (0, 0, 10))
    b.lathe(f"{p}_c3_cookie", "pastry_gold", (cx, cy, 0.0), cookie_prof(0.0268, 0.0075), seg=40, flutes=12, amp=0.04, g=g)
    b.roll(f"{p}_c3_icing", "cyan_pale", (0.003 - 0.0013, 0.002 - 0.0015, 0.0075), radius=0.0165, height=0.0070, turns=2.6,
           ribbon_w=0.0050, g=gc)
    bear3d(b, f"{p}_c3_bear", "ube_purple", gc.sub((-0.0085, 0.0090, 0.0075)), 0.0090)
    b.star(f"{p}_c3_star", "yellow_star", (0.0120, -0.0075, 0.0105), 0.0165, 0.0075, 0.0030, rot=(0, 0, 15), g=gc)
    # 6: pink glazed bear biscuit with piped cream ring
    cx, cy = cols[1], rows[2]
    gc = g.sub((cx, cy, 0.0), (0, 0, 12))
    b.box(f"{p}_c6_bis", "biscuit_crumb", (0, 0, 0.003), (0.050, 0.046, 0.006), bevel=0.0016, g=gc)
    b.lathe(f"{p}_c6_glaze", "strawberry_glaze", (0, 0, 0.006),
            [(0.0, 0.0), (0.0195, 0.0), (0.0200, 0.0014), (0.0185, 0.0034), (0.0, 0.0042)], seg=36, g=gc)
    for i in range(10):
        a = 2 * math.pi * i / 10
        b.fdome(f"{p}_c6_cream{i}", "white_frosting", (0.0225 * math.cos(a), 0.0215 * math.sin(a), 0.0060), 0.0042, 0.0040,
                flutes=6, amp=0.2, twist=40.0, seg=10, rings=5, g=gc)
    bear3d(b, f"{p}_c6_bear", "pink_hot", gc.sub((0, 0, 0.0102)), 0.0090)


# --------------------------------------------------------------------------------------
# GROUP BUILDER: 04_Pastries_Cakes
# --------------------------------------------------------------------------------------
def build_pastries(seen) -> List[MeshItem]:
    b = B(C4, seen)
    # ---------- Window bay hero cloche (X=1.75, Y=0.58, plinth Z=0.78) --------------
    cx, cy = 1.75, 0.58
    top = pedestal_stand(b, "win", cx, cy, Z_PLINTH, 0.205, 0.075, foot_r=0.125, doily=True)
    zb = cake_board(b, "win", cx, cy, top, 0.122, doily_r=0.152)
    melon_cheesecake(b, "win_melon", cx, cy, zb)
    glass_cloche(b, "win_cloche", cx, cy, top, r=0.180, h=0.262)

    # ---------- Vitrine lower deck (Z=0.96) on fluted French porcelain pedestals + doilies ---
    zv = Z_VIT_BOT
    # Melon Cheesecake (left)
    top = pedestal_stand(b, "vit_melonStand", -1.60, 3.90, zv, 0.140, 0.040, foot_r=0.082, doily=True)
    zbd = cake_board(b, "vit_melon", -1.60, 3.90, top, 0.120, doily_r=0.136)
    melon_cheesecake(b, "vit_melon", -1.60, 3.90, zbd)
    price_tag(b, "vit_tagMelon", -1.60, 3.705, zv, "melon_teal")
    # Signature Banoffee classic on the marble-brass centre pad (top 0.985)
    top = pedestal_stand(b, "vit_banStand", -1.15, 3.98, Z_RISER_PAD_CENTER, 0.148, 0.050, foot_r=0.088, doily=True)
    zbd = cake_board(b, "vit_banoffee", -1.15, 3.98, top, 0.130, doily_r=0.144)
    banoffee20(b, "vit_banoffee", -1.15, 3.98, zbd, ribbon=False)
    price_tag(b, "vit_tagBanoffee", -1.15, 3.715, zv, "pink_hot")
    # Mint ribbon edition on a raised stand
    top = pedestal_stand(b, "vit_ribStand", -0.70, 3.98, zv, 0.148, 0.066, foot_r=0.090, doily=True)
    zbd = cake_board(b, "vit_banoffeeRibbon", -0.70, 3.98, top, 0.130, doily_r=0.144)
    banoffee20(b, "vit_banoffeeRibbon", -0.70, 3.98, zbd, ribbon=True)
    price_tag(b, "vit_tagRibbon", -0.70, 3.715, zv, "mint_ribbon")
    # Petite row: Tux (x=-0.28) & Mewi (x=0.05); front y=3.84 on the deck, rear y=4.16 on +4cm riser (Z=1.000)
    for k, (y, z0) in enumerate(((3.84, zv), (4.16, Z_RISER_PAD_REAR))):
        top = pedestal_stand(b, f"vit_tuxStand{k}", -0.28, y, z0, 0.078, 0.028, foot_r=0.046, flutes=12, doily=True)
        zbd = cake_board(b, f"vit_tux{k}", -0.28, y, top, 0.067, mat="pink_blush_gloss", doily_r=0.075)
        tux_cat10(b, f"vit_tux{k}", -0.28, y, zbd)
        top = pedestal_stand(b, f"vit_mewiStand{k}", 0.05, y, z0, 0.092, 0.028, foot_r=0.054, flutes=12, doily=True)
        zbd = cake_board(b, f"vit_mewi{k}", 0.05, y, top, 0.080, mat="pink_blush_gloss", doily_r=0.089)
        mewi12(b, f"vit_mewi{k}", 0.05, y, zbd)
    price_tag(b, "vit_tagTux", -0.28, 3.715, zv, "pink_soft")
    price_tag(b, "vit_tagMewi", 0.05, 3.715, zv, "cyan")
    # brass-rimmed slice platter (X .19-.37)
    tx0, tx1, ty0, ty1 = 0.19, 0.37, 3.70, 4.30
    PT = 0.0115
    b.box("vit_platter", "white_ceramic", ((tx0 + tx1) / 2, (ty0 + ty1) / 2, zv + PT / 2), (tx1 - tx0, ty1 - ty0, PT), bevel=0.003)
    zr, t, lh = zv + PT + 0.003, 0.006, 0.006
    b.box("vit_platter_rimF", "brass", ((tx0 + tx1) / 2, ty0 + t / 2, zr), (tx1 - tx0, t, lh), bevel=0.001)
    b.box("vit_platter_rimB", "brass", ((tx0 + tx1) / 2, ty1 - t / 2, zr), (tx1 - tx0, t, lh), bevel=0.001)
    b.box("vit_platter_rimL", "brass", (tx0 + t / 2, (ty0 + ty1) / 2, zr), (t, ty1 - ty0 - 2 * t, lh), bevel=0.001)
    b.box("vit_platter_rimR", "brass", (tx1 - t / 2, (ty0 + ty1) / 2, zr), (t, ty1 - ty0 - 2 * t, lh), bevel=0.001)
    for i, y in enumerate((3.78, 3.9267, 4.0733, 4.22)):
        cake_slice(b, f"vit_slice{i}", 0.283, y, zv + PT, "banoffee" if i % 2 == 0 else "cheesecake", 1.0, 0.0,
                   doily=True)
    price_tag(b, "vit_tagSlice", 0.28, 3.665, zv, "pink_hot", w=0.048)

    # ---------- Upper glass shelf (Z=1.24) on the four 18-degree tilted marble-brass risers ---------
    g = riser_frame(-1.41)
    for i, x in enumerate((-0.255, -0.085, 0.085, 0.255)):
        cinnamon_roll(b, f"mid_roll{i}", g, x, 0.0)
    g = riser_frame(-0.64)
    kinds = [["custard", "ube", "choco"], ["choco", "custard", "ube"]]
    for r_i, y in enumerate((-0.058, 0.058)):
        for c_i, x in enumerate((-0.24, 0.0, 0.24)):
            tart(b, f"mid_tart{r_i}{c_i}", g, x, y, kinds[r_i][c_i])
    g = riser_frame(-0.04)
    for i, (x, y, rz) in enumerate([(-0.100, -0.045, 4), (0.100, -0.045, -3), (-0.100, 0.050, -4), (0.100, 0.050, 3)]):
        croissant(b, f"mid_croissant{i}", g, x, y, rz, white_glaze=(i % 2 == 1))
    g = riser_frame(0.29)
    wishes_cookies(b, "mid_cookie", g)
    return b.items


# --------------------------------------------------------------------------------------
# STAR-HANDLE SPOON (WISH packaging item, modelled after public/assets/packaging/gift-star-spoon.png)
# --------------------------------------------------------------------------------------
def _chaikin(pts, n=2):
    for _ in range(n):
        out = []
        m = len(pts)
        for i in range(m):
            a, c = pts[i], pts[(i + 1) % m]
            out.append((0.75 * a[0] + 0.25 * c[0], 0.75 * a[1] + 0.25 * c[1]))
            out.append((0.25 * a[0] + 0.75 * c[0], 0.25 * a[1] + 0.75 * c[1]))
        pts = out
    return pts


def star_spoon(b: B, p, mat, g: Grp, s=1.0):
    """Single-piece Mirror 304 Chrome sculpted WISH Star Spoon matching Slide 29 (p70_29.png):
    thick deep rounded bowl + smooth tapered oval cutlery stem (zero floating ribs) + chunky beveled 5-point star ring handle."""
    R = 0.0142 * s
    d = 0.0056 * s
    wall = 0.0012 * s
    prof = [(0.0, 0.0)]
    for k in (0.20, 0.42, 0.66, 0.86, 0.96):
        prof.append((k * R, d * (k ** 1.80)))
    prof += [(R, d), (R + 0.0005 * s, d + wall * 0.55), (R, d + wall)]
    for k in (0.94, 0.75, 0.52, 0.28):
        prof.append((k * R, d * (k ** 1.80) + wall))
    prof.append((0.0, wall))
    b.lathe(f"{p}_bowl", mat, (0.0, 0.0, 0.0155 * s), prof, seg=44, rot=(0, 90, 0), scale=(1.28, 1.0, 1.0), g=g)

    # Ergonomic rounded-oval cutlery neck & tapered stem (continuous sleek curve, zero mid-stem bumps!)
    z0, z1 = 0.0308 * s, 0.1060 * s
    stem_pts = []
    for i in range(17):
        u = i / 16.0
        zz = z0 + (z1 - z0) * u
        xx = 0.0040 * s + 0.0012 * s * math.sin(math.pi * u) + 0.0006 * s * u
        stem_pts.append((xx, 0.0, zz))
    b.add(
        f"{p}_stem",
        "tube_curve",
        mat,
        (0.0, 0.0, 0.0),
        params={
            "points": [tuple(round(v, 6) for v in q) for q in stem_pts],
            "radius": 0.0038 * s,
            "radius_end": 0.0060 * s,
            "segments": 22,
        },
        scale=(0.50, 1.0, 1.0),
        smooth=True,
        g=g,
    )
    # Shallow crisp engraved star accent on upper stem (no protruding blobs)
    b.star(f"{p}_crestStar", mat, (0.0068 * s, 0.0, 0.088 * s), 0.0026 * s, 0.0012 * s, 0.0004 * s,
           rot=(0, 90, 0), g=g)

    # Chunky ~4 mm beveled continuous 3D hollow 5-point star ring handle (single smooth Chaikin closed tube)
    star_loop = _chaikin(star_points_2d(0.0162 * s, 0.0092 * s, 5, 180.0), 2)
    zc = 0.1190 * s
    ring_pts = [(0.0, q[0], q[1]) for q in star_loop]
    b.add(
        f"{p}_starRing",
        "tube_curve",
        mat,
        (0.0048 * s, 0.0, zc),
        params={
            "points": [tuple(round(v, 6) for v in q) for q in ring_pts],
            "radius": 0.0042 * s,
            "radius_end": 0.0042 * s,
            "segments": 16,
            "closed": True,
        },
        scale=(0.56, 1.0, 1.0),
        smooth=True,
        g=g,
    )


# --------------------------------------------------------------------------------------
# HOUSE BOXES, JARS, CANISTERS, BAGS
# --------------------------------------------------------------------------------------
def arch_window_pts(w, h, n=12):
    """Arched window outline (width w, height h, base at y=0, centred on x)."""
    r = w / 2.0
    hr = max(0.002, h - r)
    pts = [(-r, 0.0), (r, 0.0), (r, hr)]
    pts += [(r * math.cos(math.radians(a)), hr + r * math.sin(math.radians(a))) for a in range(0, 181, max(1, 180 // n))][1:-1]
    pts += [(-r, hr)]
    return pts


def mini_cake(b: B, p, g: Grp, x, y, z, k=1.0, flavor="melon"):
    """Miniature sculpted 3D cat cake inside packaging window/showcase."""
    b.lace_doily(f"{p}_doily", x, y, z, 0.0175 * k, scallops=20, depth=0.0006 * max(0.8, k), embossed=False, g=g)
    b.lathe(f"{p}_plate", "white_ceramic", (x, y, z + 0.0006),
            [(0.0, 0.0), (0.0155 * k, 0.0), (0.0165 * k, 0.0014), (0.0, 0.0014)], seg=20, g=g)
    zb = z + 0.0020
    dome_mat = {"melon": "white_frosting", "tux": "choco_dark", "banoffee": "custard_yellow"}.get(flavor, "white_frosting")
    glaze_mat = {"melon": "glaze_melon_gloss", "tux": "choco_dark", "banoffee": "glaze_caramel"}.get(flavor, "glaze_melon_gloss")
    R, H = 0.0122 * k, 0.0118 * k
    b.lathe(f"{p}_crumb", "biscuit_crumb", (x, y, zb), [(0.0, 0.0), (R * 1.02, 0.0), (R * 1.03, 0.0022 * k), (0.0, 0.0022 * k)], seg=18, g=g)
    b.dome(f"{p}_cake", dome_mat, (x, y, zb + 0.0020 * k), R, H, seg=20, rings=10, g=g)
    if flavor != "tux":
        b.drip(f"{p}_glaze", glaze_mat, (x, y, zb + H * 0.92), R * 0.56, 0.0025 * k, drips=8,
               drop_min=0.0018 * k, drop_max=0.0034 * k, thick=0.0012 * k, rim_h=0.0014 * k,
               wave_amp=0.0005 * k, dome_r=R * 1.01, dome_h=H * 1.01, seed=11, g=g)
    for side, sg in (("L", -1.0), ("R", 1.0)):
        ex = x + sg * R * 0.52
        ey = y - R * 0.10
        ez = zb + H * 0.96
        b.fdome(f"{p}_ear{side}", "pink_soft" if flavor == "melon" else dome_mat, (ex, ey, ez),
                0.0036 * k, 0.0046 * k, flutes=7, rot=(10, -sg * 24, 0), g=g)
        for ri in range(4):
            ang = 2 * math.pi * ri / 4.0 + 0.4
            b.sph(f"{p}_earPip{side}{ri}", "pink_blush" if ri % 2 == 0 else "cyan_pale",
                  (ex + 0.0022 * k * math.cos(ang), ey + 0.0018 * k * math.sin(ang), ez + 0.0008 * k),
                  0.0014 * k, seg=8, rings=6, g=g)
    eye_m = "white_frosting" if flavor == "tux" else "choco_dark"
    for side, sg in (("L", -1.0), ("R", 1.0)):
        b.sph(f"{p}_eye{side}", eye_m, (x + sg * R * 0.34, y - R * 0.78, zb + H * 0.62), 0.0014 * k,
              sc=(0.85, 0.65, 1.15), seg=10, rings=6, g=g)
        b.sph(f"{p}_chk{side}", "pink_hot", (x + sg * R * 0.54, y - R * 0.70, zb + H * 0.46), 0.0015 * k,
              sc=(1.2, 0.6, 0.85), seg=8, rings=6, g=g)
    b.cherry(f"{p}_cherry", (x, y + 0.001 * k, zb + H + 0.0012 * k), 0.0034 * k, g=g)


def house_box(b: B, p, cx, cy, zb, w, d, h, blue=False, window=True, bow=True, handle=False, rh=None, flavor=None):
    """Folded paperboard WISH Maison box: true pierced arched front window with recessed PET film & sculpted
    mini cat cake inside, chamfered roof eaves + fascia trim, brass grommets, silk carry handle & double-loop bow."""
    mat = "box_house_blue" if blue else "box_house_pink"
    roof_m = "cyan" if blue else "pink_hot"
    trim_m = "pink_hot" if blue else "cyan"
    liner_m = "cyan_pale" if blue else "pink_blush"
    wt = max(0.0030, 0.0044 * (w / 0.18))
    if window:
        b.box(f"{p}_floor", liner_m, (cx, cy, zb + wt / 2), (w - 0.001, d - 0.001, wt), bevel=0.0008)
        b.box(f"{p}_liner", "white_matte", (cx, cy, zb + wt + 0.0010), (w - 2.3 * wt, d - 2.3 * wt, 0.0020), bevel=0.0005)
        b.box(f"{p}_back", mat, (cx, cy + d / 2 - wt / 2, zb + h / 2), (w, wt, h), bevel=0.0018, uv="fit_front")
        b.box(f"{p}_backLiner", liner_m, (cx, cy + d / 2 - wt - 0.0010, zb + h / 2), (w - 2.4 * wt, 0.0018, h - 2.0 * wt), bevel=0.0004)
        for side, sg in (("L", -1.0), ("R", 1.0)):
            b.box(f"{p}_wall{side}", mat, (cx + sg * (w / 2 - wt / 2), cy + wt / 2, zb + h / 2),
                  (wt, d - wt, h), bevel=0.0018, uv="box")
        ww, wh = 0.32 * w, 0.34 * h
        zw_rel = 0.32 * h
        outer_pts = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)]
        arch_hole = [(px, py + zw_rel) for px, py in arch_window_pts(ww, wh, n=12)]
        b.poly_holes(f"{p}_front", mat, outer_pts, [arch_hole], wt, (cx, cy - d / 2 + wt / 2, zb),
                     rot=(90, 0, 0), uv="fit_front", smooth=False)
        frame_out = arch_window_pts(ww + 0.009, wh + 0.007, n=12)
        frame_in = [(px, py + 0.0025) for px, py in arch_window_pts(ww, wh, n=12)]
        b.poly_holes(f"{p}_winFrame", "white_matte", frame_out, [frame_in], 0.0028,
                     (cx, cy - d / 2 - 0.0006, zb + zw_rel - 0.0025), rot=(90, 0, 0), smooth=False)
        b.poly(f"{p}_winGlass", "pet_window_frosted", arch_window_pts(ww + 0.002, wh + 0.001, n=12), 0.0010,
               (cx, cy - d / 2 + wt * 0.72, zb + zw_rel), rot=(90, 0, 0))
        b.box(f"{p}_winSill", trim_m, (cx, cy - d / 2 - 0.0016, zb + zw_rel - 0.0012),
              (ww + 0.013, 0.0056, 0.0040), bevel=0.0012)
        if not blue:
            # Slide 26 Signature Acid-Lime (#CEFF05) scalloped awning over arched window!
            b.box(f"{p}_limeAwning", "lime", (cx, cy - d / 2 - 0.0022, zb + zw_rel + wh + 0.003),
                  (ww + 0.016, 0.0068, 0.0065), bevel=0.0012)
        cake_flav = flavor or ("tux" if blue else "melon")
        k_cake = min((ww * 0.72) / 0.031, (wh * 0.64) / 0.028, (d - 2.6 * wt) / 0.044)
        g = Grp((cx, cy - d * 0.06, zb + wt + 0.0020), (0, 0, 0))
        mini_cake(b, f"{p}_winCake", g, 0.0, 0.0, 0.0, k=max(0.45, k_cake), flavor=cake_flav)
    else:
        b.box(f"{p}_body", mat, (cx, cy, zb + h / 2), (w, d, h), bevel=0.0028, uv="fit_front")

    rh = rh if rh is not None else 0.36 * w
    ov = 0.011 * (w / 0.19)
    rw, rd = w + 2 * ov, d + 2 * ov
    b.poly(f"{p}_gable", "pink_blush" if not blue else "cyan_pale", [(-w / 2, 0.0), (w / 2, 0.0), (0.0, rh)], d * 0.990, (cx, cy, zb + h), rot=(90, 0, 0), uv="box")
    b.star(f"{p}_gableStar", "brass", (cx, cy - d * 0.496, zb + h + rh * 0.42), 0.0075 * (w / 0.18), 0.0036 * (w / 0.18), 0.0018, rot=(90, 0, 0))
    a = math.atan2(rh, rw / 2)
    Lp = math.hypot(rw / 2, rh) + 0.0045
    tt = 0.0045
    for sg, nm in ((-1, "L"), (1, "R")):
        nx, nz = math.sin(a), math.cos(a)
        c = (cx + sg * (rw / 4 + nx * tt / 2), cy, zb + h + rh / 2 + nz * tt / 2)
        b.box(f"{p}_roof{nm}", roof_m, c, (Lp, rd, tt), rot=(0, sg * math.degrees(a), 0), bevel=0.0014)
        c_fasc = (cx + sg * (rw / 4 - nx * 0.0018), cy, zb + h + rh / 2 - nz * 0.0018)
        b.box(f"{p}_eave{nm}", "white_matte", c_fasc, (Lp * 0.985, rd * 0.975, 0.0022), rot=(0, sg * math.degrees(a), 0), bevel=0.0006)
    ridge = zb + h + rh
    b.cyl2(f"{p}_ridge", roof_m, (cx, cy - rd / 2, ridge + 0.0012), (cx, cy + rd / 2, ridge + 0.0012), 0.0045 * (w / 0.19) + 0.0022)
    k = max(0.55, w / 0.19)
    if handle:
        rr = min(0.29 * d, 0.050)
        for s_g, gy in (("F", -rr), ("B", rr)):
            b.tor(f"{p}_grom{s_g}", "brass", (cx, cy + gy, ridge + 0.0032), 0.0045 * k, 0.0014 * k, ms=14, ns=8)
        arc = [(0.0, -rr * math.cos(math.pi * i / 18), rr * 0.96 * math.sin(math.pi * i / 18)) for i in range(19)]
        b.tube(f"{p}_handle", "woven_cord_mint", (cx, cy, ridge + 0.0032), arc, 0.0032 * k, seg=10)
    if bow:
        bwid, bhei, bdep = 0.058 * k + 0.02, 0.032 * k + 0.012, 0.017 * k + 0.008
        kb = bdep / 0.036
        by_bow = cy - d * 0.985 / 2 - 0.004 * kb
        bow_m = "mint_ribbon" if blue else "satin_bow_white"
        b.bow(f"{p}_bow", bow_m, (cx, by_bow, ridge + 0.001), width=bwid, height=bhei, depth=bdep)
        for ts, sg in (("L", -1.0), ("R", 1.0)):
            tail = [(sg * 0.003 * k, 0.0, 0.0), (sg * 0.014 * k, -0.004 * k, -0.012 * k),
                    (sg * 0.024 * k, -0.006 * k, -0.028 * k), (sg * 0.029 * k, -0.003 * k, -0.044 * k)]
            b.tube(f"{p}_bowTail{ts}", bow_m, (cx, by_bow - 0.002, ridge - 0.001), tail, 0.0024 * k, seg=8)
    return ridge


def canister(b: B, p, cx, cy, zb, r=0.045, h=0.12, mat="pink_blush_gloss", accent="pink_soft"):
    """Fluted lathe porcelain canister with brass foot rim, lid & knob."""
    prof = [(0.0, 0.0), (r * 0.88, 0.0), (r * 0.94, 0.006), (r, 0.018), (r * 1.03, h * 0.5), (r * 0.99, h * 0.88),
            (r * 0.90, h * 0.97), (r * 0.84, h), (0.0, h)]
    b.lathe(f"{p}_jar", mat, (cx, cy, zb), prof, seg=40, flutes=12, amp=0.035)
    b.ring_band(f"{p}_foot", "brass", (cx, cy, zb), r * 0.86, r * 0.90, 0.0, 0.0035, seg=40)
    b.lathe(f"{p}_lid", accent, (cx, cy, zb + h - 0.001),
            [(0.0, 0.0), (r * 0.86, 0.0), (r * 0.93, 0.004), (r * 0.90, 0.010), (r * 0.60, 0.0135), (r * 0.30, 0.0150), (0.0, 0.0155)],
            seg=36, flutes=12, amp=0.02)
    b.lathe(f"{p}_knob", "brass", (cx, cy, zb + h + 0.0135),
            [(0.0, 0.0), (0.0075, 0.0), (0.0055, 0.0035), (0.0035, 0.0055), (0.0075, 0.0095), (0.0060, 0.0135), (0.0, 0.0145)], seg=20)
    return zb + h + 0.028


def candy_jar(b: B, p, cx, cy, zb, r=0.05, h=0.14):
    prof = [(0.0, 0.0), (r * 0.9, 0.0), (r, 0.006), (r * 1.02, h * 0.45), (r, h * 0.92), (r * 0.82, h)]
    b.lathe(f"{p}_glass", "glass_clear", (cx, cy, zb), prof, seg=36)
    cols = ["pink_hot", "cyan", "yellow_star", "ube_purple", "lime", "pink_soft", "cyan", "yellow_star", "pink_hot", "lime",
            "pink_blush", "ube_purple"]
    pos = [(-0.022, -0.012, 0.012), (0.02, -0.01, 0.014), (0.0, 0.02, 0.013), (-0.015, 0.016, 0.034), (0.017, 0.012, 0.036),
           (0.0, -0.02, 0.040), (-0.024, 0.0, 0.058), (0.022, 0.002, 0.060), (0.002, 0.002, 0.066), (-0.01, -0.014, 0.082),
           (0.012, -0.01, 0.084), (0.004, 0.012, 0.094)]
    for i, (dx, dy, dz) in enumerate(pos):
        b.star(f"{p}_cstar{i}", cols[i], (cx + dx, cy + dy, zb + 0.006 + dz), 0.014, 0.0065, 0.006,
               rot=(70 * (i % 3), 40 * (i % 4), 31 * i))
    b.lathe(f"{p}_lid", "pink_hot", (cx, cy, zb + h - 0.001),
            [(0.0, 0.0), (r * 0.86, 0.0), (r * 0.9, 0.004), (r * 0.8, 0.011), (r * 0.4, 0.014), (0.0, 0.015)], seg=32)
    b.lathe(f"{p}_knob", "brass", (cx, cy, zb + h + 0.0135),
            [(0.0, 0.0), (0.0085, 0.0), (0.0065, 0.004), (0.0045, 0.0065), (0.0085, 0.011), (0.0, 0.0165)], seg=20)
    return zb + h + 0.03


def gift_bag(b: B, p, cx, cy, zb, w=0.11, d=0.055, h=0.185, mat="packaging_bag_xs", star_mat="brass", window=True, ribbon_mat="mint_ribbon"):
    """Size XS Gable-Top House Carry Bag matching Slide 28 & đồ án/túi xs_trước:
    cyan/yellow striped body + crystal-clear PET arch window showing lit mini cake + hot-pink pitched house roof & flat pink strap handles."""
    wt = 0.0024
    hb = h * 0.76
    rh = w * 0.28
    if window:
        b.box(f"{p}_base", "white_matte", (cx, cy, zb + wt / 2), (w - 0.001, d - 0.001, wt), bevel=0.0006)
        b.box(f"{p}_liner", "pink_blush", (cx, cy, zb + wt + 0.0009), (w - 2.4 * wt, d - 2.4 * wt, 0.0018), bevel=0.0004)
        b.box(f"{p}_back", mat, (cx, cy + d / 2 - wt / 2, zb + hb / 2), (w, wt, hb), bevel=0.0018, uv="fit_front")
        b.box(f"{p}_backLiner", "box_house_s_interior", (cx, cy + d / 2 - wt - 0.0008, zb + hb / 2), (w - 2.2 * wt, 0.0014, hb - 0.008), bevel=0.0004, uv="fit_front")
        for side, sg in (("L", -1.0), ("R", 1.0)):
            b.box(f"{p}_side{side}", mat, (cx + sg * (w / 2 - wt / 2), cy + wt / 2, zb + hb / 2),
                  (wt, d - wt, hb), bevel=0.0018, uv="fit_front")
            b.box(f"{p}_pleat{side}", "pink_soft", (cx + sg * (w / 2 + 0.0004), cy, zb + hb * 0.50),
                  (0.0014, 0.0038, hb * 0.88), bevel=0.0004)
        ww, wh = 0.46 * w, 0.46 * hb
        zw_rel = 0.22 * hb
        outer_pts = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, hb), (-w / 2, hb)]
        arch_hole = [(px, py + zw_rel) for px, py in arch_window_pts(ww, wh, n=14)]
        b.poly_holes(f"{p}_front", mat, outer_pts, [arch_hole], wt, (cx, cy - d / 2 + wt / 2, zb),
                     rot=(90, 0, 0), uv="fit_front", smooth=False)
        frame_out = arch_window_pts(ww + 0.007, wh + 0.006, n=14)
        frame_in = [(px, py + 0.0018) for px, py in arch_window_pts(ww, wh, n=14)]
        b.poly_holes(f"{p}_winFrame", "pink_hot", frame_out, [frame_in], 0.0022,
                     (cx, cy - d / 2 - 0.0006, zb + zw_rel - 0.0018), rot=(90, 0, 0), smooth=False)
        b.poly(f"{p}_winGlass", "pet_window_frosted", arch_window_pts(ww + 0.0015, wh + 0.001, n=14), 0.0005,
               (cx, cy - d / 2 + wt * 0.72, zb + zw_rel), rot=(90, 0, 0))
        b.box(f"{p}_winSill", "white_matte", (cx, cy - d / 2 - 0.0014, zb + zw_rel - 0.0012), (ww + 0.012, 0.0046, 0.0034), bevel=0.0010)
        # Interior shelf pedestal + warm bounce lighting so mini_cake sits dead-center behind crystal-clear PET window!
        b.box(f"{p}_inGlow", "emissive_warm", (cx, cy - 0.006, zb + hb - 0.006), (ww * 0.90, d * 0.48, 0.0030), bevel=0.0004)
        b.box(f"{p}_cakePed", "white_matte", (cx, cy - d * 0.04, zb + zw_rel * 0.50), (w - 3.0 * wt, d * 0.70, zw_rel), bevel=0.0006)
        g_cake = Grp((cx, cy - d * 0.08, zb + zw_rel), (0, 0, 0))
        mini_cake(b, f"{p}_peekCake", g_cake, 0.0, 0.0, 0.0, k=min(1.68, (ww * 0.78) / 0.025), flavor="melon")
    else:
        b.box(f"{p}_bag", mat, (cx, cy, zb + hb / 2), (w, d, hb), bevel=0.004, uv="fit_front")
        b.star(f"{p}_star", star_mat, (cx, cy - d / 2 - 0.0008, zb + hb * 0.46), 0.026, 0.012, 0.0028, rot=(90, 0, 0))

    # Gable-Top Hot-Pink Pitched House Roof (Side-slope fold along Y so pitched roof faces front -Y & back +Y!)
    ov = 0.007
    rw, rd = w + 2 * ov, d + 0.010
    z_eave = zb + hb
    z_ridge = z_eave + rh
    # Gable triangles on left & right ends
    b.poly(f"{p}_gableCore", "cyan_pale", [(-d / 2.0, 0.0), (d / 2.0, 0.0), (0.0, rh)], w * 0.985,
           (cx, cy, z_eave), rot=(90.0, 0.0, 90.0), uv="box")
    ang = math.atan2(rh, rd / 2.0)
    lp = math.hypot(rd / 2.0, rh) + 0.003
    rt = 0.0034
    ny, nz = math.sin(ang), math.cos(ang)
    for fb, sy in (("F", -1.0), ("B", 1.0)):
        rc_y = cy + sy * (rd / 4.0 + ny * rt / 2.0)
        rc_z = z_eave + rh / 2.0 + nz * rt / 2.0
        b.box(f"{p}_roof{fb}", "pink_hot", (cx, rc_y, rc_z), (rw, lp, rt), rot=(-sy * math.degrees(ang), 0.0, 0.0), bevel=0.0010)
        ec_y = cy + sy * (rd / 4.0 - ny * 0.0012)
        ec_z = z_eave + rh / 2.0 - nz * 0.0012
        b.box(f"{p}_eave{fb}", "white_matte", (cx, ec_y, ec_z), (rw * 0.985, lp * 0.98, 0.0016), rot=(-sy * math.degrees(ang), 0.0, 0.0), bevel=0.0004)
    # Front hot-pink scalloped eave frieze band + ridge cap
    b.box(f"{p}_roofFrieze", "pink_hot", (cx, cy - rd / 2.0 + 0.004, z_eave - 0.002), (rw, 0.004, 0.010), bevel=0.0010)
    b.cyl2(f"{p}_ridge", "pink_hot", (cx - rw / 2.0, cy, z_ridge + 0.0010), (cx + rw / 2.0, cy, z_ridge + 0.0010), 0.0046, seg=14)
    b.star(f"{p}_roofStar", "yellow_star", (cx, cy - rd * 0.27, z_eave + rh * 0.56 + 0.003), 0.0095, 0.0044, 0.0020,
           rot=(90.0 - math.degrees(ang), 0.0, 0.0))

    # Tall flat hot-pink ribbon strap handles anchored along front & rear roof slopes (exact Slide 28 silhouette!)
    x_st = w * 0.25
    y_st = rd * 0.14
    z_anch = z_ridge - 0.006
    for fb, sy in (("F", -1.0), ("B", 1.0)):
        pts_h = []
        for ti in range(19):
            u = ti / 18.0
            a_h = math.pi * (1.0 - u)
            pts_h.append((x_st * math.cos(a_h), sy * (y_st * (1.0 - 0.25 * math.sin(a_h))), 0.048 * math.sin(a_h)))
        b.add(
            f"{p}_strap{fb}",
            "tube_curve",
            "pink_hot",
            (cx, cy, z_anch),
            params={"points": [tuple(round(v, 6) for v in q) for q in pts_h], "radius": 0.0036, "radius_end": 0.0036, "segments": 12},
            scale=(1.0, 0.34, 1.0),
            smooth=True,
        )
    xt, yt = cx + x_st + 0.004, cy - rd * 0.22
    b.cyl2(f"{p}_tagCord", "brass", (xt, yt, z_anch + 0.008), (xt + 0.008, yt - 0.008, z_anch - 0.018), 0.0006, seg=8)
    b.star(f"{p}_tagStar", star_mat, (xt + 0.009, yt - 0.009, z_anch - 0.025), 0.010, 0.0048, 0.0022, rot=(66, 0, -14))
    return z_ridge + 0.050


def flat_box_stack(b: B, p, cx, cy, zb, w, d, n=2, mat="pink_blush_gloss"):
    z = zb
    for i in range(n):
        hh = 0.035
        b.box(f"{p}_flat{i}", mat, (cx, cy, z + hh / 2), (w, d, hh), bevel=0.003)
        b.box(f"{p}_flatLid{i}", "pink_hot", (cx, cy, z + hh - 0.004), (w + 0.004, d + 0.004, 0.006), bevel=0.0015)
        z += hh
    return z


# widths & builders for back-wall shelving rows
SHELF_W = {"L": 0.20, "M": 0.16, "S": 0.13, "XS": 0.105, "can": 0.105, "jar": 0.11, "bag": 0.12, "stackL": 0.20,
           "canS": 0.085}


def shelf_item(b: B, kind, tag, x, y, z):
    if kind == "L":
        house_box(b, f"{tag}_houseL", x, y, z, 0.18, 0.14, 0.100, blue=False, window=True, bow=True, handle=True, flavor="melon")
    elif kind == "M":
        house_box(b, f"{tag}_houseM", x, y, z, 0.145, 0.115, 0.082, blue=False, window=True, bow=True, flavor="banoffee")
    elif kind == "S":
        house_box(b, f"{tag}_houseS", x, y, z, 0.115, 0.095, 0.068, blue=True, window=True, bow=True, flavor="tux")
    elif kind == "XS":
        house_box(b, f"{tag}_houseXS", x, y, z, 0.09, 0.075, 0.052, blue=True, window=False, bow=True)
    elif kind == "stackL":
        zt = flat_box_stack(b, f"{tag}_stk", x, y, z, 0.18, 0.14, 2)
        house_box(b, f"{tag}_stkHouse", x, y, zt, 0.15, 0.12, 0.082, blue=False, window=True, bow=True, flavor="melon")
    elif kind == "can":
        canister(b, f"{tag}_can", x, y, z, 0.046, 0.12, "pink_blush_gloss", "pink_soft")
    elif kind == "canS":
        canister(b, f"{tag}_canC", x, y, z, 0.037, 0.095, "cyan_pale", "cyan")
    elif kind == "jar":
        candy_jar(b, f"{tag}_jar", x, y, z)
    elif kind == "bag":
        gift_bag(b, f"{tag}_bag", x, y, z, w=0.11, d=0.055, h=0.185, mat="packaging_bag_xs", window=True)
    else:
        raise ValueError(kind)


def fill_segment(b: B, tag, x0, x1, z, seq, y=6.62, margin=0.05):
    avail = (x1 - x0) - 2 * margin
    chosen, total = [], 0.0
    i = 0
    while True:
        k = seq[i % len(seq)]
        w = SHELF_W[k]
        if total + w + 0.02 * len(chosen) > avail:
            break
        chosen.append(k)
        total += w
        i += 1
        if i > 60:
            break
    gap = (avail - total) / max(1, len(chosen) - 1) if len(chosen) > 1 else 0.0
    x = x0 + margin
    if len(chosen) == 1:
        x = (x0 + x1) / 2 - SHELF_W[chosen[0]] / 2
    for j, k in enumerate(chosen):
        w = SHELF_W[k]
        shelf_item(b, k, f"{tag}{j}", x + w / 2, y, z)
        x += w + gap


# --------------------------------------------------------------------------------------
# Porcelain service: cups, saucers, jars
# --------------------------------------------------------------------------------------
def cup_profile(r_top, r_bot, h, wall=0.0028):
    return [(0.0, 0.0), (r_bot * 0.86, 0.0), (r_bot, 0.003), (r_top * 0.96, h * 0.90), (r_top, h), (r_top - wall, h),
            (r_top - wall * 1.4, h * 0.88), (r_bot - wall, 0.0095), (0.0, 0.0085)]


def saucer_profile(R):
    return [(0.0, 0.0030), (R * 0.40, 0.0), (R * 0.58, 0.0), (R * 0.97, 0.0100), (R, 0.0125), (R * 0.985, 0.0135),
            (R * 0.62, 0.0052), (R * 0.36, 0.0046), (0.0, 0.0046)]


def cup_handle(b: B, p, mat, x, y, z, R, r, az, g=None):
    """Clean C-shaped porcelain ear handle (torus half-ring, opening toward the cup axis) at azimuth `az`."""
    e = Grp((0, 0, 0), (0, 0, az)).sub((0, 0, 0), (90, 0, 0)).eul((0, 0, -145.0))
    b.tor(p, mat, (x, y, z), R, r, rot=e, ms=24, ns=8, arc=290.0, g=g)


def coffee_cup(b: B, p, mx, my, z, mat="white_ceramic", k=1.0, art=True, handle_az=0.0, g=None):
    """Lathe porcelain cup on a lathe saucer with latte-art foam and a torus handle (z = saucer underside)."""
    b.lathe(f"{p}_saucer", mat, (mx, my, z), saucer_profile(0.066 * k), seg=40, g=g)
    zc = z + 0.0046
    h = 0.075 * k
    b.lathe(f"{p}_mug", mat, (mx, my, zc), cup_profile(0.041 * k, 0.030 * k, h), seg=40, g=g)
    b.lathe(f"{p}_foam", "latte_foam", (mx, my, zc + h * 0.86), [(0.0, 0.0), (0.0355 * k, 0.0), (0.0355 * k, 0.0012 * k),
                                                                 (0.0, 0.0030 * k)], seg=32, g=g)
    if art:
        b.tor(f"{p}_art", "white_frosting", (mx, my, zc + h * 0.86 + 0.0030 * k), 0.013 * k, 0.0024 * k, sc=(1, 1, 0.5), ms=20, ns=6, g=g)
        b.sph(f"{p}_artDot", "white_frosting", (mx, my, zc + h * 0.86 + 0.0032 * k), 0.0042 * k, sc=(1, 1, 0.5), g=g)
    cup_handle(b, f"{p}_handle", mat, mx + 0.0435 * k * math.cos(math.radians(handle_az)),
               my + 0.0435 * k * math.sin(math.radians(handle_az)), zc + h * 0.55, 0.019 * k, 0.0058 * k, handle_az, g=g)
    return zc + h


def porcelain_jar(b: B, p, cx, cy, zb, r=0.05, h=0.15, mat="white_ceramic", accent="pink_hot", flutes=14):
    prof = [(0.0, 0.0), (r * 0.86, 0.0), (r * 0.92, 0.006), (r, 0.02), (r * 1.04, h * 0.5), (r * 0.99, h * 0.86),
            (r * 0.88, h * 0.95), (r * 0.82, h), (0.0, h)]
    b.lathe(f"{p}_jar", mat, (cx, cy, zb), prof, seg=48, flutes=flutes, amp=0.032)
    b.ring_band(f"{p}_foot", "brass", (cx, cy, zb), r * 0.84, r * 0.88, 0.0, 0.0035, seg=48)
    b.ring_band(f"{p}_band", accent, (cx, cy, zb), r * 1.035, r * 1.05, h * 0.40, h * 0.46, seg=48)
    b.lathe(f"{p}_lid", mat, (cx, cy, zb + h - 0.001),
            [(0.0, 0.0), (r * 0.84, 0.0), (r * 0.92, 0.0045), (r * 0.85, 0.012), (r * 0.5, 0.0185), (r * 0.2, 0.0215), (0.0, 0.022)],
            seg=44, flutes=flutes, amp=0.02)
    b.lathe(f"{p}_knob", "brass", (cx, cy, zb + h + 0.0205),
            [(0.0, 0.0), (0.0090, 0.0), (0.0065, 0.0045), (0.0040, 0.0075), (0.0090, 0.0125), (0.0070, 0.018), (0.0, 0.0195)], seg=20)
    return zb + h + 0.04


def ribbon_spool(b: B, p, mat, x, y, z, length=0.026, rot=(0, 90, 0), g=None):
    """Satin ribbon bobbin (lathe) -- axis along the spool rod."""
    prof = [(0.0050, 0.0), (0.0200, 0.0), (0.0200, 0.0028), (0.0152, 0.0034), (0.0152, length - 0.0034), (0.0200, length - 0.0028),
            (0.0200, length), (0.0050, length), (0.0050, 0.0)]
    b.lathe(p, mat, (x, y, z), prof, seg=32, rot=rot, g=g)


# --------------------------------------------------------------------------------------
# GROUP BUILDER: 05_Packaging_Gifts (POS counter, shelves, behind-counter bar)
# --------------------------------------------------------------------------------------
def build_packaging(seen) -> List[MeshItem]:
    b = B(C5, seen)
    zc = Z_COUNTER
    # ---------- POS tablet on angled stand (X=0.72, Y=4.12) ----------------------------
    px, py = 0.72, 4.12
    b.box("pos_base", "pink_blush_gloss", (px, py + 0.02, zc + 0.006), (0.11, 0.085, 0.012), bevel=0.004)
    b.cyl("pos_neck", "white_matte", px, py + 0.02, zc + 0.012, 0.045, 0.011, seg=18)
    g = Grp((px, py, zc + 0.05), (-15.0, 0.0, 0.0))
    b.box("pos_bezel", "white_matte", (0, 0, 0.09), (0.26, 0.014, 0.18), bevel=0.0045, g=g)
    b.box("pos_screen", "cream_plaster", (0, -0.0075, 0.09), (0.236, 0.0025, 0.156), g=g)
    b.box("pos_head", "pink_hot", (0, -0.0090, 0.156), (0.236, 0.0012, 0.024), g=g)
    b.star("pos_logoStar", "yellow_star", (-0.105, -0.0098, 0.156), 0.0085, 0.004, 0.0012, rot=(90, 0, 0), g=g)
    for i, x in enumerate((-0.078, 0.0, 0.078)):
        b.box(f"pos_tile{i}", "pink_blush_gloss", (x, -0.0090, 0.092), (0.066, 0.0012, 0.056), bevel=0.0004, g=g)
        b.star(f"pos_tileStar{i}", ("cyan", "pink_hot", "yellow_star")[i], (x, -0.0098, 0.092), 0.012, 0.0055, 0.0012,
               rot=(90, 0, 0), g=g)
    b.box("pos_pay", "cyan", (0, -0.0090, 0.036), (0.2, 0.0012, 0.016), g=g)
    # thermal receipt printer
    rx, ry = 0.98, 4.22
    b.box("pos_receipt", "white_matte", (rx, ry, zc + 0.0325), (0.085, 0.075, 0.065), bevel=0.005)
    b.box("pos_receiptBand", "pink_hot", (rx, ry, zc + 0.012), (0.0865, 0.0765, 0.012), bevel=0.002)
    b.box("pos_receiptSlot", "ink_steel", (rx, ry - 0.025, zc + 0.0655), (0.060, 0.010, 0.0016))
    g2 = Grp((rx, ry + 0.012, zc + 0.065), (-25.0, 0.0, 0.0))
    b.box("pos_receiptPaper", "white_ceramic", (0, 0, 0.018), (0.050, 0.0015, 0.036), g=g2)
    # tap-card terminal, tilted toward the customer; front foot supports it
    tx, ty = 0.58, 3.72
    size = (0.07, 0.11, 0.018)
    rot = (-14.0, 0.0, 0.0)
    zlow = lowest_z_box(size, rot, 0.003)
    b.box("pos_card", "white_matte", (tx, ty, zc + zlow), size, rot=rot, bevel=0.0035)
    g3 = Grp((tx, ty, zc + zlow), rot)
    b.box("pos_cardScreen", "cyan_pale", (0, -0.022, 0.0093), (0.052, 0.050, 0.0016), g=g3)
    b.box("pos_cardBar", "pink_hot", (0, -0.022, 0.0103), (0.040, 0.008, 0.0010), g=g3)
    for i in range(6):
        b.sph(f"pos_cardKey{i}", "pink_soft", ((i % 3 - 1) * 0.016, 0.018 + (i // 3) * 0.016, 0.0095), 0.0052,
              sc=(1, 1, 0.45), g=g3)
    z_under = zc + zlow + (-0.040) * math.sin(math.radians(rot[0])) + (-0.009) * math.cos(math.radians(rot[0]))
    h_foot = max(0.004, z_under - zc + 0.001)
    b.box("pos_cardFoot", "pink_blush_gloss", (tx, ty - 0.042, zc + h_foot / 2), (0.050, 0.020, h_foot), bevel=0.0015)
    # lathe brass service bell
    bx, by = 0.88, 3.70
    b.lathe("pos_bell", "brass", (bx, by, zc),
            [(0.0, 0.0), (0.046, 0.0), (0.046, 0.0045), (0.043, 0.008), (0.040, 0.011), (0.036, 0.020), (0.026, 0.0315),
             (0.014, 0.0385), (0.006, 0.0415), (0.0, 0.0425)], seg=44)
    b.lathe("pos_bellKnob", "brass", (bx, by, zc + 0.0415),
            [(0.0, 0.0), (0.0062, 0.0), (0.0040, 0.005), (0.0075, 0.0095), (0.0, 0.0125)], seg=20)
    b.cyl("pos_bellBtn", "chrome", bx, by, zc + 0.0415 + 0.0120, 0.004, 0.005, seg=14)
    # ---------- Loyalty card stand (X=1.08, Y=3.68) -----------------------------------
    lx, ly = 1.08, 3.68
    b.box("loy_base", "glass_clear", (lx, ly, zc + 0.006), (0.10, 0.045, 0.012), bevel=0.0025)
    g4 = Grp((lx, ly + 0.004, zc + 0.012), (-20.0, 0.0, 0.0))
    b.box("loy_back", "glass_clear", (0, 0.004, 0.035), (0.10, 0.004, 0.070), bevel=0.001, g=g4)
    b.box("loy_lip", "glass_clear", (0, -0.007, 0.006), (0.10, 0.010, 0.012), bevel=0.0015, g=g4)
    b.box("loy_card", "card_loyalty", (0, -0.0035, 0.0425), (0.085, 0.0015, 0.0535), uv="fit_front", g=g4)
    # ---------- Fluted porcelain jar of star-handle spoons (X=1.32, Y=3.70) ------------
    jx, jy, jr, jh = 1.32, 3.70, 0.040, 0.095
    prof = [(0.0, 0.0), (jr * 0.86, 0.0), (jr * 0.94, 0.006), (jr, 0.018), (jr * 1.05, jh * 0.5), (jr * 1.01, jh * 0.9),
            (jr * 0.97, jh), (jr * 0.86, jh), (jr * 0.86, 0.014), (0.0, 0.014)]
    b.lathe("jar_body", "pink_blush_gloss", (jx, jy, zc), prof, seg=48, flutes=14, amp=0.035)
    b.ring_band("jar_foot", "brass", (jx, jy, zc), jr * 0.84, jr * 0.88, 0.0, 0.0035, seg=44)
    b.tor("jar_rim", "brass", (jx, jy, zc + jh), jr * 0.915, 0.0020, ms=44, ns=6)
    zt = zc + jh
    spoon_cols = ["pink_hot", "cyan", "yellow_star", "chrome", "pink_hot"]
    for i in range(5):
        az = 72 * i + 20
        a = math.radians(az)
        rho = 0.013
        ptop = (jx + rho * math.cos(a), jy + rho * math.sin(a), zt)
        lean = math.radians(15 + 4 * (i % 3))
        d = (math.cos(a) * math.sin(lean), math.sin(a) * math.sin(lean), math.cos(lean))
        org = tuple(ptop[k] - d[k] * 0.050 for k in range(3))
        star_spoon(b, f"jar_spoon{i}", spoon_cols[i], Grp(org, (0.0, math.degrees(lean), az)), 0.9)
    # ---------- Stacked authentic V5 gift boxes on counter & rear return ----------------
    zt_c = flat_box_stack(b, "cnt_flatStk", 1.375, 4.14, zc, 0.21, 0.17, n=2, mat="packaging_couture_m")
    house_box(b, "cnt_houseL", 1.375, 4.14, zt_c, 0.19, 0.15, 0.110, blue=False, window=True, bow=True, handle=True)
    house_box(b, "cnt_houseS", 1.545, 4.10, zc, 0.115, 0.10, 0.075, blue=True, window=True, bow=True)
    zt_r = flat_box_stack(b, "ret_flatStk", -3.72, 4.92, Z_REAR_BAR, 0.18, 0.14, n=2, mat="box_house_pink")
    house_box(b, "ret_houseM", -3.72, 4.92, zt_r, 0.14, 0.11, 0.080, blue=True, window=True, bow=True)

    # ---------- Back wall floating shelves (Y=6.62) -----------------------------------
    segs = [(-3.55, -1.15), (1.05, 1.65), (3.25, 3.82)]
    seqs = {
        0: ["L", "M", "can", "S", "XS", "jar", "bag", "stackL", "canS"],
        1: ["S", "XS", "canS", "jar", "can", "bag", "XS", "S", "L"],
        2: ["jar", "S", "XS", "can", "M", "L", "bag", "stackL", "canS"],
    }
    for si, (x0, x1) in enumerate(segs):
        for li, z in enumerate(Z_SHELVES):
            seq = seqs[li]
            rot_ = (si + li) % len(seq)
            seq = seq[rot_:] + seq[:rot_]
            fill_segment(b, f"shf{si}_{li}", x0, x1, z, seq)

    # ---------- Behind-counter espresso bar workspace (Z_REAR_BAR_TOP) ----------------
    zr = Z_REAR_BAR
    yb = 6.40
    for i, (x, acc) in enumerate(((-1.98, "pink_hot"), (-1.76, "cyan"), (-1.54, "yellow_star"))):
        porcelain_jar(b, f"bar_jar{i}", x, yb, zr, r=0.050, h=0.16 - 0.012 * i, accent=acc)
    for k, x in enumerate((-1.20, -0.98)):  # nested espresso cup towers with fanned C-handles
        for j in range(5):
            b.lathe(f"bar_stack{k}_{j}", "white_ceramic", (x, yb, zr + j * 0.0155), cup_profile(0.042, 0.028, 0.060), seg=40)
            az_ = 72 * j + 36 * k
            cup_handle(b, f"bar_stack{k}_{j}_handle", "white_ceramic", x + 0.0465 * math.cos(math.radians(az_)),
                       yb + 0.0465 * math.sin(math.radians(az_)), zr + j * 0.0155 + 0.034, 0.0165, 0.0046, az_)
    for j in range(6):  # saucer stack
        b.lathe(f"bar_saucerStack{j}", "white_ceramic", (-0.66, yb, zr + j * 0.0125), saucer_profile(0.066), seg=40)
    # brass tray with three ready cups & saucers
    tx0, tx1, ty0, ty1 = -0.40, 0.18, 6.20, 6.56
    b.box("bar_tray", "brass", ((tx0 + tx1) / 2, (ty0 + ty1) / 2, zr + 0.004), (tx1 - tx0, ty1 - ty0, 0.008), bevel=0.0025)
    for nm, (cx_, cy_, sx_, sy_) in {"F": ((tx0 + tx1) / 2, ty0 + 0.003, tx1 - tx0, 0.006),
                                       "B": ((tx0 + tx1) / 2, ty1 - 0.003, tx1 - tx0, 0.006),
                                       "L": (tx0 + 0.003, (ty0 + ty1) / 2, 0.006, ty1 - ty0),
                                       "R": (tx1 - 0.003, (ty0 + ty1) / 2, 0.006, ty1 - ty0)}.items():
        b.box(f"bar_trayLip{nm}", "brass", (cx_, cy_, zr + 0.012), (sx_, sy_, 0.008), bevel=0.0012)
    for i, x in enumerate((-0.31, -0.11, 0.09)):
        coffee_cup(b, f"bar_cup{i}", x, 6.38, zr + 0.008, "white_ceramic", k=0.82, art=(i != 1), handle_az=-20 + 25 * i)
    # Espresso syrup station: brass caddy + 3 tall glass syrup bottles with chrome pump dispensers + stainless frothing pitchers
    b.box("bar_syrupTray", "brass", (0.44, 6.40, zr + 0.004), (0.32, 0.14, 0.008), bevel=0.002)
    syrup_specs = [
        ("Vanilla", 0.34, "syrup_amber", 0.19),
        ("Berry", 0.44, "syrup_berry", 0.21),
        ("Melon", 0.54, "syrup_mint", 0.18),
    ]
    for sname, sx_b, smat, sh_b in syrup_specs:
        b.lathe(f"bar_syrup_{sname}", smat, (sx_b, 6.40, zr + 0.008),
                [(0.0, 0.0), (0.032, 0.0), (0.034, sh_b * 0.58), (0.015, sh_b * 0.80), (0.014, sh_b), (0.0, sh_b)], seg=24)
        b.cyl(f"bar_syrupNeck_{sname}", "chrome", sx_b, 6.40, zr + 0.008 + sh_b, 0.020, 0.0155, seg=18)
        b.cyl(f"bar_syrupStem_{sname}", "chrome", sx_b, 6.40, zr + 0.028 + sh_b, 0.016, 0.0055, seg=12)
        b.tube(f"bar_syrupSpout_{sname}", "chrome", (sx_b, 6.40, zr + 0.044 + sh_b),
               [(0.0, 0.0, 0.0), (0.0, -0.024, 0.002), (0.0, -0.038, -0.008)], 0.0035, seg=8)
    for pi_f, (fx_p, fy_p, fr_p) in enumerate([(-0.50, 6.24, 0.038), (0.24, 6.22, 0.034)]):
        b.lathe(f"bar_pitcher_{pi_f}", "chrome", (fx_p, fy_p, zr),
                [(0.0, 0.0), (fr_p, 0.0), (fr_p * 0.94, 0.065), (fr_p * 0.82, 0.105), (fr_p * 0.88, 0.116), (0.0, 0.116)], seg=24)
        cup_handle(b, f"bar_pitcherHandle_{pi_f}", "chrome", fx_p + fr_p * 0.90, fy_p, zr + 0.058, 0.022, 0.004, 0.0)
    # satin bow_ribbon spool rack
    x0, y0 = 0.90, 6.40
    b.box("bar_rackBase", "oak_dark", (x0, y0, zr + 0.011), (0.42, 0.14, 0.022), bevel=0.003)
    for sg in (-1, 1):
        b.box(f"bar_rackPost{sg}", "oak_dark", (x0 + sg * 0.195, y0, zr + 0.022 + 0.15), (0.024, 0.024, 0.30), bevel=0.003)
        b.sph(f"bar_rackCap{sg}", "brass", (x0 + sg * 0.195, y0, zr + 0.022 + 0.30 + 0.010), 0.0125)
    spool_cols = (("pink_hot", "mint_ribbon", "yellow_star"), ("mint_ribbon", "yellow_star", "pink_hot"))
    for ri, zrod in enumerate((zr + 0.14, zr + 0.255)):
        b.cyl2(f"bar_rod{ri}", "brass", (x0 - 0.195, y0, zrod), (x0 + 0.195, y0, zrod), 0.0042, seg=10)
        for si, sx in enumerate((-0.115, 0.0, 0.115)):
            ribbon_spool(b, f"bar_spool{ri}{si}", spool_cols[ri][si], x0 + sx - 0.013, y0, zrod)
    b.bow("bar_bowP", "pink_hot", (x0 + 0.10, y0 - 0.045, zr + 0.022 + 0.0227), width=0.085, height=0.042, depth=0.022)
    b.bow("bar_bowM", "mint_ribbon", (x0 - 0.10, y0 - 0.045, zr + 0.022 + 0.0227), width=0.085, height=0.042, depth=0.022)
    # left L-return: jars + cup tower + tray of cups
    zl = Z_REAR_BAR
    for i, (y, acc) in enumerate(((5.12, "pink_hot"), (5.40, "cyan"))):
        porcelain_jar(b, f"ret_jar{i}", -3.74, y, zl, r=0.048, h=0.15, accent=acc, flutes=12)
    for j in range(5):
        b.lathe(f"ret_stack_{j}", "white_ceramic", (-3.52, 5.70, zl + j * 0.0155), cup_profile(0.042, 0.028, 0.060), seg=40)
        az_ = 72 * j + 20
        cup_handle(b, f"ret_stack_{j}_handle", "white_ceramic", -3.52 + 0.0465 * math.cos(math.radians(az_)),
                   5.70 + 0.0465 * math.sin(math.radians(az_)), zl + j * 0.0155 + 0.034, 0.0165, 0.0046, az_)
    b.box("ret_tray", "brass", (-3.72, 5.78, zl + 0.004), (0.30, 0.26, 0.008), bevel=0.0025)
    for i, y in enumerate((5.70, 5.86)):
        coffee_cup(b, f"ret_cup{i}", -3.72, y, zl + 0.008, "white_ceramic", k=0.74, art=True, handle_az=-35)
    return b.items


# --------------------------------------------------------------------------------------
# GROUP BUILDER: 06_Cafe_Seating_Decor
# --------------------------------------------------------------------------------------
def _in_poly(pt, poly) -> bool:
    x, y = pt
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def _interior_points(shape, n=4, margin=0.035):
    """Pick n well-separated points deep inside a (outer, holes) vector shape -- for hidden mounting pins."""
    outer = shape["outer"]
    holes = shape.get("holes", [])
    allv = list(outer) + [q for h in holes for q in h]
    xs = [p[0] for p in outer]
    ys = [p[1] for p in outer]
    cand = []
    for i in range(41):
        for j in range(31):
            pt = (min(xs) + (max(xs) - min(xs)) * i / 40.0, min(ys) + (max(ys) - min(ys)) * j / 30.0)
            if not _in_poly(pt, outer) or any(_in_poly(pt, h) for h in holes):
                continue
            if min(math.hypot(pt[0] - v[0], pt[1] - v[1]) for v in allv) < margin:
                continue
            cand.append(pt)
    if not cand:
        return []
    chosen = [min(cand, key=lambda q: q[0] + q[1])]
    while len(chosen) < min(n, len(cand)):
        chosen.append(max(cand, key=lambda q: min(math.hypot(q[0] - c[0], q[1] - c[1]) for c in chosen)))
    return chosen


def wall_sculpture(b: B, p, key, yc, zc, width, mats, depth=0.030, gap=0.012, pins=4):
    """Genuine extruded BRAND_VECTORS mark (prism_poly outer/holes) on brass pin offsets from the right wall."""
    shapes = BRAND_VECTORS[key]["shapes"]
    xc = INNER_X_MAX - gap - depth / 2.0
    for i, shp in enumerate(shapes):
        b.poly_holes(f"{p}_{i}", mats[min(i, len(mats) - 1)], shp["outer"], shp.get("holes", []), depth + 0.002 * i,
                     (xc - 0.001 * i, yc, zc), rot=WALL_EUL, scale=(width, width, 1.0))
    if pins:
        for k, (u, v) in enumerate(_interior_points(shapes[0], pins)):
            yy, zz = yc - u * width, zc + v * width
            b.cyl2(f"{p}_pin{k}", "brass", (INNER_X_MAX - 0.0004, yy, zz), (INNER_X_MAX - gap - 0.003, yy, zz), 0.0048, seg=12)


def house_icon(b: B, p, yc, zc, width, depth=0.026, gap=0.012):
    """Extruded house-star icon. Uses BRAND_VECTORS['HOUSE_STAR_ICON'] when it is a real trace; the current
    vector set is a degenerate 7+6 point polygon pair, so a clean prism_poly outer/holes house silhouette
    (arched door + star window, pink_hot) with a raised yellow star is sculpted instead."""
    shapes = BRAND_VECTORS.get("HOUSE_STAR_ICON", {}).get("shapes", [])
    if shapes and max(len(s["outer"]) for s in shapes) >= 24:
        wall_sculpture(b, p, "HOUSE_STAR_ICON", yc, zc, width, ["pink_hot", "pink_hot"], depth=depth, pins=3)
        return
    outer = _chaikin([(-0.46, 0.04), (0.0, 0.48), (0.46, 0.04), (0.35, 0.04), (0.35, -0.44), (-0.35, -0.44), (-0.35, 0.04)], 1)
    door = [(x, y - 0.30) for x, y in arch_window_pts(0.24, 0.36, 8)]
    star_hole = [(x, y + 0.16) for x, y in star_points_2d(0.115, 0.052, 5, 90.0)]
    xc = INNER_X_MAX - gap - depth / 2.0
    b.poly_holes(f"{p}_0", "pink_hot", outer, [door, star_hole], depth, (xc, yc, zc), rot=WALL_EUL, scale=(width, width, 1.0))
    st = [(x * 0.62, y * 0.62 + 0.16) for x, y in star_points_2d(0.115, 0.052, 5, 90.0)]
    b.poly_holes(f"{p}_star", "yellow_star", st, [], 0.012, (xc + 0.004, yc, zc), rot=WALL_EUL, scale=(width, width, 1.0))
    for k, (u, v) in enumerate(((-0.28, -0.30), (0.28, -0.30), (0.0, 0.30))):
        b.cyl2(f"{p}_pin{k}", "brass", (INNER_X_MAX - 0.0004, yc - u * width, zc + v * width),
               (INNER_X_MAX - gap - 0.003, yc - u * width, zc + v * width), 0.0048, seg=12)


def curtain(b: B, c, cy, mat, ribbon_mat, xw=3.93):
    """Gathered sine-pleat wave_sheet drape on a brass rod: pinched at Z=1.82 by a satin sash, floor length."""
    zr = 3.64
    b.cyl2(f"{c}_rod", "brass", (xw, cy - 0.347, zr), (xw, cy + 0.347, zr), 0.0105, seg=18)
    for sgn in (-1, 1):
        b.lathe(f"{c}_finial{sgn}", "brass", (xw, cy + sgn * 0.345, zr),
                [(0.0, 0.0), (0.011, 0.0), (0.0145, 0.005), (0.0085, 0.010), (0.0095, 0.016), (0.0185, 0.0295), (0.0215, 0.0425),
                 (0.0150, 0.0560), (0.0060, 0.0620), (0.0, 0.0640)], seg=28, rot=(-sgn * 90, 0, 0))
        b.cyl2(f"{c}_bracket{sgn}", "brass", (xw, cy + sgn * 0.26, zr), (INNER_X_MAX - 0.0004, cy + sgn * 0.26, zr), 0.0065, seg=12)
    for k in range(-6, 7):  # curtain rings
        b.tor(f"{c}_ring{k + 6}", "brass", (xw, cy + k * 0.042, zr), 0.0150, 0.0030, rot=(90, 0, 0), ms=18, ns=6)
    b.wave(f"{c}_drape", mat, (xw - 0.015, cy, 1.86), width=0.58, height=3.52, waves=12, amp=0.028, thick=0.011,
           pinch_z=-0.04, pinch_scale=0.30, rot=(0, 0, 90))
    # satin sash tieback pinching the folds at Z=1.82
    zt = 1.82
    sash = [(0.050 * math.cos(2 * math.pi * i / 36), 0.088 * math.sin(2 * math.pi * i / 36), 0.0) for i in range(36)]
    b.tube(f"{c}_sash", ribbon_mat, (xw + 0.004, cy, zt), sash, 0.0070, seg=10, closed=True)
    b.tube(f"{c}_sash2", ribbon_mat, (xw + 0.004, cy, zt + 0.0125), sash, 0.0070, seg=10, closed=True)
    b.bow(f"{c}_sashBow", ribbon_mat, (xw - 0.052, cy, zt + 0.006), width=0.12, height=0.07, depth=0.034, rot=(0, 0, -90))


def tufted_pillow(b: B, p, cx, cy, zc_center, size, rot, mat, mats_btn="pink_hot", ncol=2, nrow=2, rc=0.05):
    g = Grp((cx, cy, zc_center), rot)
    b.rbox(f"{p}_body", mat, (0, 0, 0), size, rc, g=g, seg=8)
    ft = -size[0] / 2.0
    hy, hz = size[1] * 0.19, size[2] * 0.19
    for i in range(ncol):
        for j in range(nrow):
            u = (i - (ncol - 1) / 2.0) * 2 * hy
            v = (j - (nrow - 1) / 2.0) * 2 * hz
            b.sph(f"{p}_btn{i}{j}", mats_btn, (ft + 0.003, u, v), 0.0085, sc=(0.55, 1, 1), g=g)
            b.sph(f"{p}_dimple{i}{j}", "pink_deep", (ft + 0.0045, u, v), 0.0040, sc=(0.5, 1, 1), seg=8, rings=5, g=g)
    ring = rounded_rect_pts(size[1] / 2.0 - 0.020, size[2] / 2.0 - 0.020, 0.05)
    b.tube(f"{p}_piping", "pink_soft", (ft + 0.004, 0, 0), [(0.0, u, v) for u, v in ring[:-1]], 0.0042, seg=8, closed=True, g=g)


def cafe_table(b: B, ti, tx, ty):
    t = f"tbl{ti}"
    zt = Z_TABLE
    px, py = tx - 0.08, ty - 0.10
    b.lathe(f"{t}_plate", "white_ceramic", (px, py, zt), saucer_profile(0.098), seg=48)
    b.ring_band(f"{t}_plateRim", "brass", (px, py, zt), 0.0970, 0.0990, 0.0120, 0.0132, seg=48)
    cake_slice(b, f"{t}_slice", px - 0.004, py, zt + 0.0046, "banoffee" if ti == 0 else "cheesecake", 0.92, 200 + 90 * ti)
    coffee_cup(b, f"{t}_cup", tx + 0.12, ty - 0.04, zt, "white_ceramic", k=1.0, art=True, handle_az=-25)
    star_spoon(b, f"{t}_spoon", "pink_hot" if ti == 0 else "cyan", Grp((tx - 0.02, ty - 0.215, zt), (0.0, -90.0, 10.0)), 0.9)
    vx, vy = tx + 0.02, ty + 0.14
    b.lathe(f"{t}_vase", "white_ceramic", (vx, vy, zt),
            [(0.0, 0.0), (0.014, 0.0), (0.019, 0.010), (0.021, 0.028), (0.0185, 0.048), (0.0215, 0.056), (0.0185, 0.056),
             (0.0165, 0.050), (0.0165, 0.012), (0.0, 0.012)], seg=28, flutes=10, amp=0.03)
    b.ring_band(f"{t}_vaseBand", "brass", (vx, vy, zt), 0.0200, 0.0215, 0.020, 0.023, seg=28)
    picks = [(-0.008, 0.0, 11, 190, "pink_soft", "flower"), (0.007, 0.004, -9, 20, "yellow_star", "flower"),
             (0.0, -0.007, 6, 100, "cyan", "star")]
    for k, (dx, dy, lean, az, m, kind) in enumerate(picks):
        a = math.radians(lean)
        h = 0.075
        p0 = (vx + dx, vy + dy, zt + 0.040)
        p1 = (p0[0] + math.sin(a) * h * math.cos(math.radians(az)), p0[1] + math.sin(a) * h * math.sin(math.radians(az)),
              p0[2] + math.cos(a) * h)
        b.cyl2(f"{t}_pick{k}", "stem_green", p0, p1, 0.0015, seg=8)
        if kind == "flower":
            for q in range(5):
                qa = 2 * math.pi * q / 5
                b.fdome(f"{t}_petal{k}{q}", m, (p1[0] + 0.0065 * math.cos(qa), p1[1] + 0.0065 * math.sin(qa), p1[2] - 0.001),
                        0.0050, 0.0045, flutes=5, amp=0.1, twist=0.0, seg=10, rings=4)
            b.fdome(f"{t}_core{k}", "white_frosting", (p1[0], p1[1], p1[2] + 0.0005), 0.0042, 0.004, flutes=6, amp=0.1,
                    twist=20.0, seg=10, rings=4)
        else:
            b.star(f"{t}_starPick{k}", m, (p1[0], p1[1], p1[2] + 0.006), 0.012, 0.0055, 0.003, rot=(90, 0, az))


def build_cafe(seen) -> List[MeshItem]:
    b = B(C6, seen)
    for ti, (tx, ty) in enumerate(((2.82, 2.85), (2.82, 4.95))):
        cafe_table(b, ti, tx, ty)

    # ---------- Banquette: plush tufted pillows + star cushion (seat Z=0.50) ----------------
    lean = 12.0
    for k, (y, mat, sz) in enumerate([(3.38, "pink_blush", (0.13, 0.40, 0.36)), (4.45, "cyan_pale", (0.12, 0.38, 0.34))]):
        rot = (0.0, lean, 0.0)
        zl = lowest_z_box(sz, rot, 0.05)
        tufted_pillow(b, f"pillow{k}", 3.72, y, Z_SEAT + zl, sz, rot, mat, "pink_hot" if k == 0 else "cyan_deep")
    pts = star_points_2d(0.20, 0.092, 5, 0.0)
    rot = (0.0, -90.0 + lean, 0.0)
    depth = 0.085
    zl = lowest_z_poly(pts, depth, rot)
    sx_, sy_ = 3.74, 3.90
    b.poly("pillow_star", "yellow_star", pts, depth, (sx_, sy_, Z_SEAT + zl), rot=rot)
    pts2 = star_points_2d(0.168, 0.078, 5, 0.0)
    b.poly("pillow_starPuff", "yellow_star", pts2, depth + 0.026, (sx_, sy_, Z_SEAT + zl), rot=rot)
    g = Grp((sx_, sy_, Z_SEAT + zl), rot)
    b.sph("pillow_starButton", "pink_hot", (0, 0, -(depth + 0.026) / 2 - 0.0), 0.009, sc=(1, 1, 0.6), g=g)

    # ---------- Transparent neon sign on a tinted acrylic backing (plaque centre Y=3.90, Z=2.16, facing -X) ----------
    yc, zc = 3.90, 2.16
    xw = INNER_X_MAX
    b.box("neon_acrylic", "glass_neon_backing", (3.980, yc, zc), (0.012, 1.82, 0.64), bevel=0.0035)
    for i, (dy, dz) in enumerate(((-0.86, -0.28), (0.86, -0.28), (-0.86, 0.28), (0.86, 0.28))):
        b.cyl2(f"neon_pin{i}", "brass", (xw - 0.0004, yc + dy, zc + dz), (3.9745, yc + dy, zc + dz), 0.0045, seg=12)
        b.lathe(f"neon_pinHead{i}", "brass", (3.9745, yc + dy, zc + dz),
                [(0.0, 0.0), (0.0115, 0.0), (0.0115, 0.0018), (0.0090, 0.0050), (0.0, 0.0066)], seg=24, rot=(0, -90, 0))
    b.box("neon_plaque", "sign_neon_slogan", (3.9715, yc, zc), (1.70, 0.0058, 0.52), rot=(0, 0, -90), uv="fit_front_single")
    ring = rounded_rect_pts(0.875, 0.285, 0.06)
    b.tube("neon_border", "emissive_neon_pink", (3.9635, yc, zc), [(0.0, u, v) for u, v in ring[:-1]], 0.0045, seg=8, closed=True)
    # flanking glowing 3D stars (solid prism stars, back flush to the wall)
    for i, (y, z, o, m, st) in enumerate([(2.86, 2.44, 0.050, "emissive_neon_pink", 90), (4.94, 2.46, 0.050, "emissive_neon_cyan", 100),
                                          (2.90, 1.96, 0.034, "emissive_neon_cyan", 80), (4.90, 1.98, 0.034, "emissive_neon_pink", 95)]):
        b.poly(f"neon_star{i}", m, star_points_2d(o, o * 0.46, 5, 90.0), 0.016, (xw - 0.008, y, z), rot=WALL_EUL)
    # ---------- True 3D Bezier wall sculptures (full curly Wish wordmark + house-star icon) --------------
    wall_sculpture(b, "wall_W", "WISH_WORDMARK", 3.90, 3.06, 1.18, ["pink_hot", "pink_hot", "pink_hot", "pink_hot", "yellow_star"], pins=4)
    house_icon(b, "wall_house", 3.90, 1.45, 0.30)

    # ---------- Floor-length pleated curtains flanking the banquette alcove ---------------------
    curtain(b, "curtain0", 1.40, "periwinkle_fabric", "pink_hot")
    curtain(b, "curtain1", 6.40, "pink_curtain", "cyan")

    # ---------- Brass shadow-box framed campaign prints (glass_picture over saturated posters) -----
    for fi, (fy, pm) in enumerate(((2.50, "poster_campaign_1"), (5.30, "poster_campaign_2"))):
        f = f"frame{fi}"
        fw, fh, fd = 0.46, 0.65, 0.034
        zc_ = (1.65 + 2.30) / 2
        xc_ = 4.019 - fd / 2
        bw = 0.032
        b.box(f"{f}_top", "brass", (xc_, fy, zc_ + fh / 2 - bw / 2), (fd, fw, bw), bevel=0.003)
        b.box(f"{f}_bot", "brass", (xc_, fy, zc_ - fh / 2 + bw / 2), (fd, fw, bw), bevel=0.003)
        b.box(f"{f}_left", "brass", (xc_, fy - fw / 2 + bw / 2, zc_), (fd, bw, fh - 2 * bw), bevel=0.003)
        b.box(f"{f}_right", "brass", (xc_, fy + fw / 2 - bw / 2, zc_), (fd, bw, fh - 2 * bw), bevel=0.003)
        b.box(f"{f}_print", pm, (4.0135, fy, zc_), (fw - 2 * bw, 0.004, fh - 2 * bw), rot=(0, 0, -90), uv="fit_front")
        b.box(f"{f}_glass", "glass_picture", (4.019 - fd + 0.0035, fy, zc_), (0.003, fw - 2 * bw, fh - 2 * bw))

    # ---------- Botanical sidewalk planters: woody trunks + olive/ficus canopies + star blossoms ------------
    for pi_, (px, py) in enumerate(((-3.85, -0.55), (3.95, -0.55))):
        plant_tree(b, f"plant{pi_}", px, py, Z_PLANTER_SOIL, seed=11 + 17 * pi_)
    return b.items


def _shrub_vertices(height, spread, seed, leaves, start=0.22):
    """Leaf-canopy vertices of a botanical_shrub (to seat blossoms on real leaves); None if unavailable."""
    try:
        try:
            from mesh_builder import build_local_mesh
        except ImportError:
            from .mesh_builder import build_local_mesh  # type: ignore
        it = MeshItem(name="_probe", collection=C6, kind="botanical_shrub", material="foliage",
                      params={"height": height, "spread": spread, "seed": seed, "leaves": leaves, "leaf_start_frac": start})
        return [tuple(float(v) for v in q) for q in build_local_mesh(it).positions]
    except Exception:  # pragma: no cover - blossoms are decoration only
        return None


def plant_tree(b: B, p, px, py, zs, seed=11):
    """Potted olive/ficus: dark-soil mound, branching walnut tube trunks, 3 botanical_shrub canopies, star blossoms.
    Everything starts at the soil bed top (zs)."""
    b.dome(f"{p}_mound", "dark_soil", (px, py, zs), 0.17, 0.034, seg=32, rings=8)
    for k in range(10):  # a ring of pebbles / bark chips on the soil
        a = 2 * math.pi * k / 10 + 0.3
        b.sph(f"{p}_chip{k}", "curb_granite" if k % 2 else "white_matte", (px + 0.145 * math.cos(a), py + 0.145 * math.sin(a), zs + 0.004),
              0.012, sc=(1.0, 0.8, 0.45), seg=10, rings=6)
    # woody branching trunk system (tube_curve, walnut)
    trunk = [(0.0, 0.0, -0.01), (0.010, 0.006, 0.14), (-0.018, 0.010, 0.30), (-0.012, 0.0, 0.46), (0.004, -0.004, 0.62)]
    b.tube(f"{p}_trunk", "oak_dark", (px, py, zs), trunk, 0.027, 0.011, seg=12)
    for k in range(3):  # root flare
        a = 2 * math.pi * k / 3 + 0.5
        b.tube(f"{p}_root{k}", "oak_dark", (px, py, zs), [(0.0, 0.0, 0.05), (0.03 * math.cos(a), 0.03 * math.sin(a), 0.012),
                                                     (0.065 * math.cos(a), 0.065 * math.sin(a), -0.004)], 0.012, 0.006, seg=8)
    branches = [
        [(-0.018, 0.010, 0.30), (-0.080, 0.030, 0.46), (-0.140, 0.050, 0.62), (-0.175, 0.060, 0.80)],
        [(-0.012, 0.0, 0.40), (0.070, -0.030, 0.55), (0.130, -0.050, 0.72), (0.170, -0.050, 0.92)],
        [(-0.012, 0.0, 0.46), (0.020, 0.080, 0.66), (0.040, 0.120, 0.86), (0.030, 0.130, 1.02)],
        [(0.0, 0.0, 0.54), (-0.050, -0.090, 0.72), (-0.070, -0.140, 0.90), (-0.050, -0.150, 1.06)],
        [(0.004, -0.004, 0.62), (0.010, 0.0, 0.84), (0.0, 0.010, 1.06), (-0.010, 0.0, 1.22)],
    ]
    for k, br in enumerate(branches):
        b.tube(f"{p}_branch{k}", "oak_dark", (px, py, zs), br, 0.0115, 0.0035, seg=8)
        tw = br[-1]
        b.tube(f"{p}_twigA{k}", "oak_dark", (px, py, zs), [br[-2], (tw[0] + 0.045, tw[1] - 0.02, tw[2] + 0.06)], 0.0045, 0.0018, seg=6)
        b.tube(f"{p}_twigB{k}", "oak_dark", (px, py, zs), [br[-2], (tw[0] - 0.05, tw[1] + 0.03, tw[2] + 0.05)], 0.0045, 0.0018, seg=6)
    # dense curved-blade leaf canopies (botanical_shrub: one material per mesh -> sage + deep ficus green)
    canopies = [
        (0.0, -0.05, 1.20, 0.26, seed, 240, "foliage"),
        (0.10, -0.10, 0.92, 0.22, seed + 7, 190, "foliage_deep"),
        (-0.09, -0.07, 0.78, 0.21, seed + 13, 170, "foliage"),
        (0.02, -0.07, 0.66, 0.18, seed + 29, 130, "foliage_deep"),
    ]
    for k, (dx, dy, h, sp, sd, n, m) in enumerate(canopies):
        b.shrub(f"{p}_canopy{k}", m, (px + dx, py + dy, zs), h, sp, sd, leaves=n, start=(0.08 if k == 3 else 0.18))
    # star blossoms seated on real leaf tips
    rng = random.Random(seed)
    mats = ["yellow_star", "pink_soft", "white_matte", "yellow_star", "pink_soft"]
    cnt = 0
    for k, (dx, dy, h, sp, sd, n, m) in enumerate(canopies[:2]):
        V = _shrub_vertices(h, sp, sd, n)
        if not V:
            continue
        cands = [q for q in V if q[2] > 0.45 * h and math.hypot(q[0], q[1]) > 0.55 * sp]
        rng.shuffle(cands)
        for q in cands[:14]:
            phi = math.degrees(math.atan2(q[1], q[0]))
            b.star(f"{p}_blossom{cnt}", mats[cnt % len(mats)],
                   (px + dx + q[0] * 1.01, py + dy + q[1] * 1.01, zs + q[2] + 0.004), 0.021, 0.0095, 0.004,
                   rot=(90, 0, phi + 90.0), start=90 + 13 * cnt)
            cnt += 1


# --------------------------------------------------------------------------------------
# PUBLIC ENTRY POINT
# --------------------------------------------------------------------------------------
def build_prop_items() -> List[MeshItem]:
    seen: Dict[str, int] = {}
    items: List[MeshItem] = []
    items += build_pastries(seen)
    items += build_packaging(seen)
    items += build_cafe(seen)
    names = [it.name for it in items]
    assert len(names) == len(set(names)), "duplicate prop names"
    assert all(n.startswith(PFX) for n in names), "prop_ prefix violated"
    return items


if __name__ == "__main__":
    its = build_prop_items()
    from collections import Counter
    c = Counter(i.collection for i in its)
    print(len(its), dict(c))
