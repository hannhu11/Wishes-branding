"""
WISH Pastry 3D Storefront -- Pastries, Packaging, POS & Cafe-Decor prop specification.

Exports ``build_prop_items() -> List[MeshItem]`` (collections 04_Pastries_Cakes,
05_Packaging_Gifts, 06_Cafe_Seating_Decor).  Pure data: only the primitives declared in
``scene_types.py`` are used (box, rounded_box, cylinder, sphere, dome, torus, prism_poly,
tube_curve) so BOTH the pure-Python GLB exporter and the Blender (bpy) generator can consume it.

Every product is modelled after the real WISH catalogue photography
(public/assets/catalogue/*.jpg, public/assets/packaging/*.png):

  Melon Cheesecake  : mint-teal tall dome, two fluffy green ears, star-eyes, cream moustache,
                      yellow cream dollop + glossy cherry on top, purple/blue piped star border.
  Signature Banoffee: white dome, two rainbow rosette-piped ears, big pastel star stencils,
                      (ribbon variant) giant mint satin bow with trailing tails.
  Banoffee tux cat  : matte-black dome, pink swirl ears, white muzzle puff, yellow hollow-star
                      toppers, mint/blue piped border.
  Mewi Cheesecake   : tall white cat-ear cake, pink ribbons on ears, pink star eyes, blue hollow
                      stars + two slender pink birthday candles.
  Banoffee slice    : chocolate band, white frosted dome, banana-star slices, cherry + mint dollop.
  Cinnamon Roll     : golden spiral roll, white glaze drips, pastel star sprinkles.
  Tart              : flaky puff-pastry cup; custard / ube / dark-choc + whipped peak fillings.
  Wishes Cookie     : 6 hand-shaped cookies with bear-biscuit toppers & pastel stars.
  Packaging         : pitched-roof "house" boxes (pink Size L / sky-blue S & XS), star-handle spoon.

Coordinates: Blender Z-up metres. Transform order = scale -> rot_deg Euler XYZ (R = Rz.Ry.Rx) -> loc.
Primitive param contract (shared with mesh_builder.py):
  box{size}  rounded_box{size,radius,segments}  cylinder{radius,radius_top,height,segments} (Z axis, centred)
  sphere{radius,segments,rings} (centred; ellipsoid via item.scale)
  dome{radius,segments,rings} (UPPER hemisphere, flat base at local z=0 => loc is base centre)
  torus{major_radius,minor_radius,major_segments,minor_segments} (ring in local XY, centred)
  prism_poly{points[(x,y)..],depth} (extruded along local Z, centred on z)
  tube_curve{points[(x,y,z)..] local polyline, radius, radius_end, segments}
Convention: shop interior faces -Y at the counter (customers at -Y), so cakes "look" toward -Y.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

try:  # normal usage: scripts/ directory on sys.path
    from scene_types import LAYOUT, MeshItem, star_points_2d
except ImportError:  # package-style import
    from .scene_types import LAYOUT, MeshItem, star_points_2d  # type: ignore

Vec3 = Tuple[float, float, float]

C4 = "04_Pastries_Cakes"
C5 = "05_Packaging_Gifts"
C6 = "06_Cafe_Seating_Decor"

# --------------------------------------------------------------------------------------
# Elevation contract (all read from scene_types.LAYOUT -- no magic numbers for contacts)
# --------------------------------------------------------------------------------------
Z_PLINTH = LAYOUT["Z_WINDOW_PLINTH"]  # 0.78
Z_VIT_BOT = LAYOUT["Z_VITRINE_BOTTOM"]  # 0.96
Z_VIT_MID = LAYOUT["Z_VITRINE_MID"]  # 1.24
Z_COUNTER = LAYOUT["Z_COUNTER_TOP"]  # 0.94
Z_TABLE = LAYOUT["Z_TABLE_TOP"]  # 0.78
Z_SEAT = LAYOUT["Z_BANQUETTE_SEAT"]  # 0.50
Z_SHELVES = (LAYOUT["Z_SHELF_1"], LAYOUT["Z_SHELF_2"], LAYOUT["Z_SHELF_3"])
BOARD_T = 0.015  # square porcelain cake board thickness
PLATTER_T = 0.010  # mid-shelf display platter thickness
INNER_X_MAX = LAYOUT["INNER_X_MAX"]  # right wall inner face (4.02)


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


def _seg_sph(r: float) -> Tuple[int, int]:
    if r < 0.006:
        return 6, 4
    if r < 0.015:
        return 8, 5
    if r < 0.04:
        return 12, 7
    return 20, 10


class B:
    """Item emitter for one collection with globally-unique names."""

    def __init__(self, coll: str, seen: Dict[str, int]):
        self.coll = coll
        self.items: List[MeshItem] = []
        self._seen = seen

    def _name(self, n: str) -> str:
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

    # ---- primitives ----------------------------------------------------------------
    def box(self, name, mat, c, size, rot=(0, 0, 0), r=0.0, g=None, uv="box", uv_scale=(1.0, 1.0)):
        if r > 0:
            r = min(r, 0.45 * min(size))
            self.add(name, "rounded_box", mat, c, rot, params={"size": tuple(size), "radius": r, "segments": 4},
                     uv=uv, g=g, uv_scale=uv_scale)
        else:
            self.add(name, "box", mat, c, rot, params={"size": tuple(size)}, uv=uv, smooth=False, g=g,
                     uv_scale=uv_scale)

    def cyl(self, name, mat, x, y, zb, h, r, rt=None, seg=None, rot=(0, 0, 0), g=None):
        if seg is None:
            seg = 8 if r < 0.01 else (16 if r < 0.05 else 28)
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
            seg = 8 if r0 < 0.01 else 14
        self.add(name, "cylinder", mat, mid, (0.0, beta, alpha),
                 params={"radius": r0, "radius_top": r0 if r1 is None else r1, "height": L, "segments": seg}, g=g)

    def sph(self, name, mat, c, r, sc=(1, 1, 1), seg=None, rings=None, rot=(0, 0, 0), g=None):
        s0, r0 = _seg_sph(r)
        self.add(name, "sphere", mat, c, rot, scale=sc,
                 params={"radius": r, "segments": seg or s0, "rings": rings or r0}, g=g)

    def dome(self, name, mat, x, y, zb, r, sz=1.0, seg=32, rings=12, g=None):
        self.add(name, "dome", mat, (x, y, zb), scale=(1.0, 1.0, sz),
                 params={"radius": r, "segments": seg, "rings": rings}, g=g)

    def tor(self, name, mat, c, R, r, rot=(0, 0, 0), sc=(1, 1, 1), ms=None, ns=None, g=None):
        if ms is None:
            ms = 12 if R < 0.02 else (18 if R < 0.06 else 32)
        if ns is None:
            ns = 5 if r < 0.006 else 8
        self.add(name, "torus", mat, c, rot, scale=sc,
                 params={"major_radius": R, "minor_radius": r, "major_segments": ms, "minor_segments": ns}, g=g)

    def poly(self, name, mat, pts, depth, c, rot=(0, 0, 0), g=None, uv="box"):
        self.add(name, "prism_poly", mat, c, rot, params={"points": [(round(p[0], 6), round(p[1], 6)) for p in pts],
                                                          "depth": depth}, uv=uv, smooth=False, g=g)

    def tube(self, name, mat, loc, pts, r, r_end=None, seg=6, rot=(0, 0, 0), g=None):
        self.add(name, "tube_curve", mat, loc, rot,
                 params={"points": [tuple(round(v, 6) for v in p) for p in pts], "radius": r,
                         "radius_end": r if r_end is None else r_end, "segments": seg}, g=g)

    # ---- composites ----------------------------------------------------------------
    def star(self, name, mat, c, outer, inner=None, depth=0.003, rot=(0, 0, 0), start=90.0, g=None):
        self.poly(name, mat, star_points_2d(outer, inner if inner else outer * 0.46, 5, start), depth, c, rot, g)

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


def decal(b: B, name, mat, cx, cy, zb, R, s, phi, az, outer, depth=0.003, lift=0.0, start=90.0, inner=None):
    pos, n = ell(cx, cy, zb, R, s, phi, az, off=depth * 0.15 + lift)
    b.star(name, mat, pos, outer, inner, depth, rot=(90.0 - n, 0.0, az), start=start)


def piped_border(b: B, p, cx, cy, zb, R, n, rr, mats, star_mats, star_outer, pearl=True, star_every=3, phase=0.0):
    """Ring of piped rosette beads on the board + upright candy stars + silver pearls."""
    for i in range(n):
        a = 2.0 * math.pi * (i + phase) / n
        x, y = cx + R * math.sin(a), cy - R * math.cos(a)
        b.sph(f"{p}_bead{i}", mats[i % len(mats)], (x, y, zb + rr * 0.75), rr, sc=(1, 1, 0.75))
        if i % star_every == 1:
            xr, yr = cx + (R + rr * 0.5) * math.sin(a), cy - (R + rr * 0.5) * math.cos(a)
            b.star(f"{p}_cstar{i}", star_mats[(i // star_every) % len(star_mats)],
                   (xr, yr, zb + 0.81 * star_outer), star_outer, star_outer * 0.5, 0.006,
                   rot=(90.0, 0.0, math.degrees(a)))
        elif pearl and i % star_every == 2:
            b.sph(f"{p}_pearl{i}", "chrome", (x, y, zb + rr * 1.55), rr * 0.4)


def board(b: B, name, cx, cy, z0, half, mat="white_ceramic") -> float:
    b.box(name, mat, (cx, cy, z0 + BOARD_T / 2.0), (2 * half, 2 * half, BOARD_T), r=0.002)
    return z0 + BOARD_T


def bow_loops(b: B, p, g: Grp, mat, scale=1.0, inner="melon_light", tails=True):
    """Satin bow in group-local frame (+Z = outward). Loops + knot + two ribbon tails."""
    k = scale
    b.box(f"{p}_knot", mat, (0, 0, 0.007 * k), (0.028 * k, 0.034 * k, 0.020 * k), r=0.006 * k, g=g)
    for sg in (-1, 1):
        b.sph(f"{p}_loop{sg}", mat, (sg * 0.048 * k, 0.004 * k, 0.010 * k), 1.0,
              sc=(0.054 * k, 0.032 * k, 0.014 * k), rot=(0, 0, sg * 20), seg=12, rings=7, g=g)
        b.sph(f"{p}_loopIn{sg}", inner, (sg * 0.046 * k, 0.004 * k, 0.0125 * k), 1.0,
              sc=(0.036 * k, 0.020 * k, 0.012 * k), rot=(0, 0, sg * 20), seg=10, rings=6, g=g)
    b.box(f"{p}_band", mat, (0, 0, 0.0125 * k), (0.030 * k, 0.040 * k, 0.008 * k), r=0.003 * k, g=g)


# --------------------------------------------------------------------------------------
# CAKES
# --------------------------------------------------------------------------------------
def melon_cheesecake(b: B, p: str, cx: float, cy: float, zb: float) -> float:
    """Melon Cheesecake ø18cm (+15% showcase scale). zb = top of cake board. Returns top Z."""
    R, s = 0.1035, 1.12
    H = R * s
    b.dome(f"{p}_dome", "melon_teal", cx, cy, zb, R, s)
    # airbrushed pale star washes (low contrast) + stencil stars
    decal(b, f"{p}_wash1", "melon_light", cx, cy, zb, R, s, 30, 38, 0.036, depth=0.002)
    decal(b, f"{p}_wash2", "cyan", cx, cy, zb, R, s, 40, 58, 0.022, depth=0.002, start=110)
    for i, (phi, az, o, m) in enumerate([(46, -34, 0.020, "yellow_star"), (48, 34, 0.020, "yellow_star"),
                                         (17, -2, 0.018, "yellow_star"), (30, 62, 0.014, "cyan"),
                                         (28, -66, 0.014, "cyan")]):
        decal(b, f"{p}_star{i}", m, cx, cy, zb, R, s, phi, az, o, start=90 + 12 * i)
    # fluffy green ears
    for sg, nm in ((-1, "L"), (1, "R")):
        ex, ey, ez = cx + sg * 0.80 * R, cy + 0.004, zb + 0.70 * H
        b.sph(f"{p}_ear{nm}", "melon_teal", (ex, ey, ez), 0.36 * R, sc=(1, 0.58, 1.12), rot=(0, sg * 14, 0))
        for k in (-1, 0, 1):
            b.sph(f"{p}_earTuft{nm}{k}", "melon_light",
                  (ex + k * 0.017 + sg * 0.004, ey - 0.0145, ez + 0.012 - abs(k) * 0.006), 0.015,
                  sc=(0.8, 0.5, 1.5))
    # face: star-eyes, nose, tongue, cream moustache
    for sg, nm in ((-1, "L"), (1, "R")):
        decal(b, f"{p}_eye{nm}", "choco_dark", cx, cy, zb, R, s, 41, sg * 15, 0.011, depth=0.004)
        decal(b, f"{p}_eyeGlint{nm}", "white_frosting", cx, cy, zb, R, s, 41, sg * 15, 0.0045, depth=0.0015,
              lift=0.0032)
        pos, n = ell(cx, cy, zb, R, s, 25, sg * 13, off=0.0055)
        b.tor(f"{p}_mustache{nm}", "white_frosting", pos, 0.0135, 0.0055, rot=(90 - n, 0, sg * 13),
              sc=(1.25, 0.7, 1.0))
    pos, _ = ell(cx, cy, zb, R, s, 32, 0, off=0.002)
    b.sph(f"{p}_nose", "choco_dark", pos, 0.0075)
    pos, _ = ell(cx, cy, zb, R, s, 21, 4, off=0.0035)
    b.sph(f"{p}_tongue", "pink_soft", pos, 0.0048)
    # base border + candy stars + pearls
    piped_border(b, f"{p}_bd", cx, cy, zb, R + 0.002, 18, 0.0105, ["ube_purple", "periwinkle_fabric"],
                 ["yellow_star", "pink_hot", "yellow_star"], 0.018)
    # top: yellow cream dollop, glossy cherry & arched stem
    z0 = zb + H
    b.sph(f"{p}_dollop1", "yellow_star", (cx, cy, z0 + 0.001), 0.021, sc=(1, 1, 0.55))
    b.sph(f"{p}_dollop2", "yellow_star", (cx, cy, z0 + 0.008), 0.014, sc=(1, 1, 0.7))
    zc = z0 + 0.0328
    b.sph(f"{p}_cherry", "cherry_gloss", (cx, cy, zc), 0.019, sc=(1, 1, 0.97), seg=14, rings=9)
    pts = [(0.020 * t * t, 0.0, 0.040 * t - 0.006 * t * t) for t in [i / 8.0 for i in range(9)]]
    b.tube(f"{p}_stem", "stem_green", (cx, cy, zc + 0.017), pts, 0.0016, 0.0011, seg=5)
    return zc + 0.017 + 0.040


def banoffee20(b: B, p: str, cx: float, cy: float, zb: float, ribbon: bool = False) -> float:
    """Signature Banoffee ø20cm (+15%). zb = top of board / pedestal plate."""
    R, s = 0.115, 0.82
    H = R * s
    b.dome(f"{p}_dome", "white_frosting", cx, cy, zb, R, s)
    # rainbow rosette-piped cat ears
    ear_cols = {-1: ["yellow_star", "white_frosting", "yellow_star", "cyan", "white_frosting", "cyan",
                     "white_frosting", "yellow_star"],
                1: ["white_frosting", "cyan", "white_frosting", "mint_ribbon", "white_frosting", "mint_ribbon",
                    "white_frosting", "cyan_pale"]}
    for sg, nm in ((-1, "L"), (1, "R")):
        ex, ey, ez = cx + sg * 0.088, cy + 0.010, zb + 0.058
        b.sph(f"{p}_ear{nm}", "white_frosting", (ex, ey, ez), 0.042, sc=(1, 0.78, 1))
        for k in range(8):
            ang = 2 * math.pi * k / 8
            b.sph(f"{p}_rosette{nm}{k}", ear_cols[sg][k],
                  (ex + 0.027 * math.cos(ang), ey - 0.0235, ez + 0.027 * math.sin(ang)), 0.0125, sc=(1, 0.8, 1))
        b.sph(f"{p}_rosetteC{nm}", "white_frosting" if sg < 0 else "cyan_pale", (ex, ey - 0.0295, ez), 0.0135,
              sc=(1, 0.8, 1))
        b.tor(f"{p}_curl{nm}", "lime", (ex, ey, ez + 0.0375), 0.016, 0.0042, sc=(1, 0.7, 1))
    # big pastel star stencils around the body
    stars = [(52, -52, 0.026, "ube_purple"), (40, -20, 0.030, "pink_hot"), (49, 24, 0.028, "yellow_star"),
             (30, 52, 0.032, "cyan"), (18, -34, 0.026, "yellow_star"), (24, 6, 0.022, "pink_soft"),
             (60, 14, 0.020, "pink_hot"), (12, 62, 0.022, "pink_hot")]
    for i, (phi, az, o, m) in enumerate(stars):
        if ribbon and abs(az) < 22 and 15 < phi < 62:
            continue  # hidden under the bow
        decal(b, f"{p}_star{i}", m, cx, cy, zb, R, s, phi, az, o, start=90 + 9 * i)
    # base piping + hollow star toppers
    piped_border(b, f"{p}_bd", cx, cy, zb, R + 0.002, 26, 0.0075, ["white_frosting", "white_frosting", "pink_blush"],
                 ["cyan", "yellow_star", "pink_hot"], 0.016)
    b.star_outline(f"{p}_hollowC", "cyan", (cx + 0.060, cy - R - 0.016, zb + 0.0125 + 0.003), 0.0155, 0.007, 0.0026)
    if ribbon:
        g = surf_grp(cx, cy, zb, R, s, 42, 0, off=0.003)
        bow_loops(b, f"{p}_bow", g, "mint_ribbon", 1.0)
        for sg in (-1, 1):  # satin tails following the dome, then lying on the board
            az = sg * 9
            phis = [38, 26, 14, 3]
            widths = [0.034, 0.037, 0.040, 0.043]
            for j in range(3):
                hi, lo = phis[j], phis[j + 1]
                ph, _ = ell(cx, cy, zb, R, s, hi, az)
                pl, _ = ell(cx, cy, zb, R, s, lo, az)
                L = math.dist(ph, pl) * 1.12
                gg = surf_grp(cx, cy, zb, R, s, (hi + lo) / 2.0, az, off=0.0028)
                wh, wl = widths[j], widths[j + 1]
                b.poly(f"{p}_tail{sg}_{j}", "mint_ribbon",
                       [(-wl / 2, -L / 2), (wl / 2, -L / 2), (wh / 2, L / 2), (-wh / 2, L / 2)], 0.0024,
                       (0, 0, 0), g=gg)
            xx = cx + math.sin(math.radians(az)) * (R + 0.013)
            yy = cy - math.cos(math.radians(az)) * (R + 0.013)
            b.poly(f"{p}_tailFlat{sg}", "mint_ribbon",
                   [(-0.0215, 0.013), (0.0215, 0.013), (0.0235, -0.013), (0.0, -0.0065), (-0.0235, -0.013)],
                   0.0028, (xx, yy, zb + 0.0014), rot=(0, 0, az))
    return zb + H + 0.04


def tux_cat10(b: B, p: str, cx: float, cy: float, zb: float) -> float:
    """Banoffee tux cat ø10cm (+15%)."""
    R, s = 0.0575, 1.0
    H = R * s
    b.dome(f"{p}_dome", "tuxedo_black", cx, cy, zb, R, s, seg=28, rings=12)
    for sg, nm in ((-1, "L"), (1, "R")):
        ex, ey, ez = cx + sg * 0.037, cy + 0.004, zb + 0.049
        b.sph(f"{p}_ear{nm}", "tuxedo_black", (ex, ey, ez), 0.0165, sc=(1, 0.62, 1.5), rot=(0, sg * 16, 0))
        b.tor(f"{p}_swirl{nm}", "pink_hot", (ex + sg * 0.002, ey - 0.0108, ez + 0.003), 0.0112, 0.0028,
              rot=(90, 0, 0))
        b.tor(f"{p}_swirlIn{nm}", "pink_hot", (ex + sg * 0.002, ey - 0.0108, ez + 0.003), 0.0055, 0.0026,
              rot=(90, 0, 0))
        b.sph(f"{p}_swirlDot{nm}", "pink_hot", (ex + sg * 0.002, ey - 0.0108, ez + 0.003), 0.0028)
    # white muzzle puff + blaze, nose, tongue
    for sg, nm in ((-1, "L"), (1, "R")):
        pos, _ = ell(cx, cy, zb, R, s, 20, sg * 11, off=0.001)
        b.sph(f"{p}_cheek{nm}", "white_frosting", pos, 0.0115, sc=(1, 0.8, 0.75))
    pos, _ = ell(cx, cy, zb, R, s, 40, 0, off=0.0005)
    b.sph(f"{p}_blaze", "white_frosting", pos, 0.0075, sc=(0.7, 0.7, 1.6))
    pos, _ = ell(cx, cy, zb, R, s, 26, 0, off=0.0085)
    b.sph(f"{p}_nose", "choco_dark", pos, 0.0048)
    pos, _ = ell(cx, cy, zb, R, s, 19, 3, off=0.0085)
    b.sph(f"{p}_tongue", "pink_soft", pos, 0.0035)
    # star-sprinkle eyes
    for sg, nm in ((-1, "L"), (1, "R")):
        pos, _ = ell(cx, cy, zb, R, s, 47, sg * 17, off=0.0012)
        b.sph(f"{p}_eye{nm}", "custard_yellow", pos, 0.0068, sc=(1, 0.5, 1))
        decal(b, f"{p}_eyeStar{nm}", "cyan", cx, cy, zb, R, s, 47, sg * 17, 0.0045, depth=0.0015, lift=0.0042)
    for i, (phi, az) in enumerate([(62, -36), (58, 38), (32, -50), (30, 52)]):
        decal(b, f"{p}_pinkStar{i}", "pink_deep", cx, cy, zb, R, s, phi, az, 0.008, depth=0.002)
    # yellow hollow-star frosting toppers on the sides
    for sg, nm in ((-1, "L"), (1, "R")):
        b.star_outline(f"{p}_halo{nm}", "yellow_star", (cx + sg * 0.071, cy - 0.014, zb + 0.0238), 0.026, 0.0115,
                       0.0028, start=90 + sg * 8)
    piped_border(b, f"{p}_bd", cx, cy, zb, R + 0.002, 14, 0.0062, ["mint_ribbon", "periwinkle_fabric"],
                 ["pink_hot", "yellow_star"], 0.011, star_every=3)
    return zb + H + 0.02


def mewi12(b: B, p: str, cx: float, cy: float, zb: float) -> float:
    """Mewi Cheesecake ø12cm (+15%)."""
    R = 0.069
    hc = 0.05
    s = 0.85
    zd = zb + hc
    b.cyl(f"{p}_body", "white_frosting", cx, cy, zb, hc, R, seg=32)
    b.dome(f"{p}_dome", "white_frosting", cx, cy, zd, R, s, seg=32, rings=12)
    # tall white cat ears with soft pink inner + pink ribbons
    for sg, nm in ((-1, "L"), (1, "R")):
        tilt = math.radians(14)
        h = 0.040
        base = (cx + sg * 0.046, cy + 0.004, zb + 0.086)
        mid = (base[0] + sg * math.sin(tilt) * h / 2, base[1], base[2] + math.cos(tilt) * h / 2)
        b.add(f"{p}_ear{nm}", "cylinder", "white_frosting", mid, (0, sg * 14, 0),
              params={"radius": 0.024, "radius_top": 0.008, "height": h, "segments": 14})
        b.sph(f"{p}_earIn{nm}", "pink_blush", (mid[0], mid[1] - 0.0105, mid[2] - 0.002), 0.011, sc=(0.9, 0.35, 1.5))
        g = surf_grp(cx, cy, zd, R, s, 60, sg * 40, off=0.003)
        b.sph(f"{p}_ribKnot{nm}", "pink_soft", (0, 0, 0.002), 0.0045, g=g)
        for q in (-1, 1):
            b.sph(f"{p}_ribLoop{nm}{q}", "pink_soft", (q * 0.0075, 0, 0.002), 1.0, sc=(0.0085, 0.0035, 0.0045),
                  rot=(0, 0, q * 32), seg=8, rings=5, g=g)
        b.poly(f"{p}_ribTail{nm}", "pink_soft", [(-0.0025, 0), (0.0025, 0), (0.004, -0.017), (0, -0.0135), (-0.004, -0.017)],
               0.0016, (sg * 0.003, -0.002, 0.002), rot=(0, 0, sg * 6), g=g)
    # pink-red star eyes on cream beans, cream moustache
    for sg, nm in ((-1, "L"), (1, "R")):
        pos, _ = ell(cx, cy, zd, R, s, 34, sg * 17, off=0.001)
        b.sph(f"{p}_bean{nm}", "white_frosting", pos, 0.0115, sc=(1, 0.6, 0.9))
        decal(b, f"{p}_eye{nm}", "pink_hot", cx, cy, zd, R, s, 34, sg * 17, 0.0088, depth=0.003, lift=0.0042)
        pos, n = ell(cx, cy, zd, R, s, 20, sg * 14, off=0.0045)
        b.tor(f"{p}_mustache{nm}", "white_frosting", pos, 0.0135, 0.0055, rot=(90 - n, 0, sg * 14),
              sc=(1.25, 0.65, 1.0))
    pos, _ = ell(cx, cy, zd, R, s, 25, 0, off=0.002)
    b.sph(f"{p}_nose", "pink_blush", pos, 0.0045)
    for i, (phi, az, o, m) in enumerate([(12, -52, 0.022, "pink_soft"), (14, 52, 0.022, "pink_soft"),
                                         (50, -30, 0.012, "cyan"), (8, 20, 0.010, "pink_hot")]):
        decal(b, f"{p}_star{i}", m, cx, cy, zd, R, s, phi, az, o, depth=0.002, start=90 + 14 * i)
    piped_border(b, f"{p}_bd", cx, cy, zb, R + 0.002, 18, 0.0062, ["pink_blush", "periwinkle_fabric", "white_frosting"],
                 ["cyan", "cyan", "pink_hot"], 0.013)
    for sg, nm in ((-1, "L"), (1, "R")):
        b.star_outline(f"{p}_hollow{nm}", "cyan", (cx + sg * 0.030, cy - R - 0.012, zb + 0.0162 + 0.0026), 0.020, 0.009,
                       0.0026, start=90 + sg * 6)
        # slender pink birthday candle in a small holder
        xx, yy = cx + sg * 0.074, cy - 0.012
        b.cyl(f"{p}_holder{nm}", "pink_blush", xx, yy, zb, 0.008, 0.0046, seg=10)
        b.cyl(f"{p}_candle{nm}", "pink_hot", xx, yy, zb + 0.008, 0.042, 0.0027, seg=8)
        for q, zz in enumerate((0.0185, 0.0325)):
            b.cyl(f"{p}_candleBand{nm}{q}", "white_matte", xx, yy, zb + zz, 0.004, 0.00285, seg=8)
        b.tor(f"{p}_curl{nm}", "pink_hot", (cx + sg * 0.084, cy - 0.022, zb + 0.014), 0.011, 0.003, rot=(90, 0, 0))
    return zb + hc + R * s + 0.01


def cake_slice(b: B, p: str, cx: float, cy: float, zb: float, kind: str = "banoffee", sc: float = 1.0,
               rotz: float = 0.0) -> float:
    """Triangular-sector slice (prism_poly): apex toward local -X, curved dome back toward +X."""
    g = Grp((cx, cy, zb), (0.0, 0.0, rotz))
    Rs = 0.115 * sc
    half = math.radians(25)
    arc = [(Rs * math.cos(-half + 2 * half * i / 8), Rs * math.sin(-half + 2 * half * i / 8)) for i in range(9)]
    base = [(x - Rs / 2, y) for x, y in [(0.0, 0.0)] + arc]

    def scaled(f):
        return [(x * f, y * f) for x, y in base]

    if kind == "banoffee":
        h1, m1, m2, hz = 0.022 * sc, "choco_dark", "white_frosting", 0.030 * sc
    else:
        h1, m1, m2, hz = 0.016 * sc, "pastry_gold", "cream_plaster", 0.036 * sc
    b.poly(f"{p}_base", m1, base, h1, (0, 0, h1 / 2), g=g)
    b.poly(f"{p}_body", m2, scaled(0.96), hz, (0, 0, h1 + hz / 2), g=g)
    top = h1 + hz
    rd = 0.034 * sc
    xc = 0.022 * sc
    b.dome(f"{p}_dome", "white_frosting", xc, 0.0, top, rd, 0.9, seg=20, rings=8, g=g)
    ztop = top + 0.9 * rd
    # single miniature cat ear at the back corner
    ex, ey = (Rs * math.cos(half) - Rs / 2) * 0.93, Rs * math.sin(half) * 0.9
    b.add(f"{p}_ear", "cylinder", "white_frosting", (ex, ey, top - 0.005 + 0.015 * sc), (0, 0, 0),
          params={"radius": 0.014 * sc, "radius_top": 0.004 * sc, "height": 0.030 * sc, "segments": 12}, g=g)
    if kind == "banoffee":
        b.sph(f"{p}_mint", "mint_ribbon", (xc, 0, ztop), 0.012 * sc, sc=(1, 1, 0.6), g=g)
        zc = ztop + 0.0072 * sc + 0.009 * sc
        b.sph(f"{p}_cherry", "cherry_gloss", (xc, 0, zc), 0.011 * sc, seg=12, rings=8, g=g)
        b.tube(f"{p}_stem", "stem_green", (xc, 0, zc + 0.0095 * sc),
               [(0.010 * sc * t * t, 0.0, 0.026 * sc * t) for t in [i / 6 for i in range(7)]], 0.0012, 0.0009, seg=5, g=g)
        ax, ay = -Rs / 2 * 0.96, 0.0  # apex of white layer
        for i, u in enumerate((0.042 * sc, 0.068 * sc, 0.094 * sc)):  # banana-star slices on the flank
            a = math.radians(-25)
            pos = (ax + u * math.cos(a) + math.sin(a) * 0.0015,  # +0.0015 along the outward flank normal
                   ay + u * math.sin(a) - math.cos(a) * 0.0015, h1 + hz * 0.52)
            b.star(f"{p}_banana{i}", "custard_yellow", pos, 0.013 * sc, 0.006 * sc, 0.003, rot=(90, 0, -25), g=g)
    else:
        b.star(f"{p}_topStar", "pink_hot", (xc, 0, ztop + 0.0004), 0.014 * sc, 0.0065 * sc, 0.003, g=g)
        b.sph(f"{p}_crown", "white_frosting", (xc - 0.012 * sc, 0, ztop - 0.002), 0.008 * sc, sc=(1, 1, 0.7), g=g)
    for i in range(5):  # piped back border
        a = math.radians(-20 + 10 * i)
        b.sph(f"{p}_bead{i}", "mint_ribbon" if kind == "banoffee" else "pink_blush",
              (Rs * 1.0 * math.cos(a) - Rs / 2, Rs * math.sin(a), 0.0045 * sc), 0.006 * sc, sc=(1, 1, 0.75), g=g)
    return zb + ztop


def fluted_stand(b: B, p, cx, cy, z0, plate_r, foot_r, foot_h, stem_h, stem_r0, stem_r1, bowl_h, plate_h, n_ribs,
                 mat="pink_blush_gloss", accent="pink_soft") -> float:
    """Fluted pastel ceramic pedestal. Returns plate top Z."""
    b.cyl(f"{p}_foot", mat, cx, cy, z0, foot_h, foot_r, rt=foot_r * 0.9)
    zs = z0 + foot_h
    b.cyl(f"{p}_stem", mat, cx, cy, zs, stem_h, stem_r0, rt=stem_r1)
    zb_ = zs + stem_h
    if bowl_h > 0:
        b.cyl(f"{p}_bowl", mat, cx, cy, zb_, bowl_h, stem_r1 * 1.15, rt=plate_r * 0.95)
    zp = zb_ + bowl_h
    b.cyl(f"{p}_plate", mat, cx, cy, zp, plate_h, plate_r)
    top = zp + plate_h
    for i in range(n_ribs):  # vertical flutes leaning with the stem taper
        a = 2 * math.pi * i / n_ribs
        r0, r1 = stem_r0 * 0.97, stem_r1 * 0.97
        b.cyl2(f"{p}_flute{i}", accent, (cx + r0 * math.cos(a), cy + r0 * math.sin(a), zs + 0.003),
               (cx + r1 * math.cos(a), cy + r1 * math.sin(a), zb_ - 0.002), stem_r0 * 0.10, stem_r1 * 0.10, seg=6)
    nb = max(16, int(plate_r * 150))
    for i in range(nb):  # scalloped rim beads
        a = 2 * math.pi * i / nb
        b.sph(f"{p}_rim{i}", accent, (cx + plate_r * math.cos(a), cy + plate_r * math.sin(a), top - plate_h * 0.45),
              plate_h * 0.5, sc=(1, 1, 0.9), seg=6, rings=4)
    nf = max(10, int(foot_r * 100))
    for i in range(nf):
        a = 2 * math.pi * i / nf
        b.sph(f"{p}_ftbead{i}", accent, (cx + foot_r * math.cos(a), cy + foot_r * math.sin(a), z0 + foot_h * 0.5),
              foot_h * 0.5, seg=6, rings=4)
    return top


# --------------------------------------------------------------------------------------
# MID-SHELF PASTRIES
# --------------------------------------------------------------------------------------
def platter(b: B, name, x0, x1, y0, y1, z0=Z_VIT_MID, mat="white_ceramic") -> float:
    b.box(f"{name}", mat, ((x0 + x1) / 2, (y0 + y1) / 2, z0 + PLATTER_T / 2), (x1 - x0, y1 - y0, PLATTER_T), r=0.002)
    t, lip = 0.004, 0.004
    zt = z0 + PLATTER_T + lip / 2
    b.box(f"{name}_rimF", "brass", ((x0 + x1) / 2, y0 + t / 2, zt), (x1 - x0, t, lip))
    b.box(f"{name}_rimB", "brass", ((x0 + x1) / 2, y1 - t / 2, zt), (x1 - x0, t, lip))
    b.box(f"{name}_rimL", "brass", (x0 + t / 2, (y0 + y1) / 2, zt), (t, y1 - y0 - 2 * t, lip))
    b.box(f"{name}_rimR", "brass", (x1 - t / 2, (y0 + y1) / 2, zt), (t, y1 - y0 - 2 * t, lip))
    return z0 + PLATTER_T


def bear(b: B, p, mat, c, r, rotz=0.0, g0: Optional[Grp] = None):
    """Flat bear-head biscuit topper. c = (x, y, z_base)."""
    g = Grp(c, (0, 0, rotz)) if g0 is None else Grp(g0.pt(c), g0.eul((0, 0, rotz)))
    b.sph(f"{p}_head", mat, (0, 0, r * 0.45), r, sc=(1.0, 0.92, 0.45), g=g)
    for sg in (-1, 1):
        b.sph(f"{p}_ear{sg}", mat, (sg * r * 0.68, r * 0.72, r * 0.25), r * 0.38, sc=(1, 1, 0.55), g=g)


def cinnamon_roll(b: B, p, cx, cy, zb):
    b.cyl(f"{p}_dough", "pastry_gold", cx, cy, zb, 0.030, 0.040, seg=24)
    b.tor(f"{p}_doughRing", "pastry_gold", (cx, cy, zb + 0.0135), 0.0405, 0.0092, ms=24, ns=7)
    b.cyl(f"{p}_glaze", "white_frosting", cx, cy, zb + 0.030, 0.006, 0.0405, seg=24)
    zt = zb + 0.036
    b.tor(f"{p}_swirl1", "white_frosting", (cx, cy, zt - 0.0005), 0.028, 0.0042, ms=22, ns=6)
    b.tor(f"{p}_swirl2", "white_frosting", (cx, cy, zt - 0.0005), 0.0145, 0.0036, ms=16, ns=6)
    b.tor(f"{p}_cinn", "banoffee_caramel", (cx, cy, zt - 0.0012), 0.021, 0.0022, ms=18, ns=5)
    b.sph(f"{p}_core", "white_frosting", (cx, cy, zt - 0.0008), 0.0045, sc=(1, 1, 0.6))
    for i in range(6):  # glaze drips over the side
        a = 2 * math.pi * (i + 0.3) / 6
        b.sph(f"{p}_drip{i}", "white_frosting", (cx + 0.0415 * math.cos(a), cy + 0.0415 * math.sin(a), zb + 0.0245),
              0.0046, sc=(0.8, 0.8, 2.3 if i % 2 == 0 else 1.6))
    cols = ["pink_hot", "cyan", "ube_purple", "pink_blush", "cyan", "pink_hot", "yellow_star"]
    spots = [(0.026, 0.010), (-0.020, 0.022), (0.006, -0.031), (-0.027, -0.012), (0.018, 0.026), (-0.004, 0.012),
             (0.030, -0.014)]
    for i, (dx, dy) in enumerate(spots):
        b.star(f"{p}_sprinkle{i}", cols[i], (cx + dx, cy + dy, zt + 0.0004), 0.0062, 0.0028, 0.0012,
               rot=(0, 0, 37 * i))


def tart(b: B, p, cx, cy, zb, kind):
    b.cyl(f"{p}_shell", "pastry_gold", cx, cy, zb, 0.028, 0.031, rt=0.043, seg=24)
    b.tor(f"{p}_rim", "pastry_gold", (cx, cy, zb + 0.026), 0.0402, 0.0046, ms=26, ns=7)
    b.tor(f"{p}_fold", "banoffee_caramel", (cx, cy, zb + 0.0125), 0.0368, 0.0026, ms=22, ns=5)
    mat = {"custard": "custard_yellow", "ube": "ube_purple", "choco": "choco_dark"}[kind]
    b.cyl(f"{p}_fill", mat, cx, cy, zb + 0.0235, 0.005, 0.0355, seg=24)
    zf = zb + 0.0285
    if kind == "choco":
        zz = zf
        for i, (r0, r1) in enumerate(((0.017, 0.012), (0.012, 0.0075), (0.0075, 0.0012))):
            b.cyl(f"{p}_whip{i}", "white_frosting", cx, cy, zz - 0.0005, 0.0085, r0, rt=r1, seg=12)
            zz += 0.0085 - 0.0005
        for i, (dx, dy, m) in enumerate([(0.014, 0.008, "pink_hot"), (-0.012, 0.012, "cyan"), (0.002, -0.016, "lime"),
                                         (-0.016, -0.006, "yellow_star")]):
            b.star(f"{p}_spr{i}", m, (cx + dx, cy + dy, zf + 0.0006), 0.0058, 0.0026, 0.0012, rot=(0, 0, 25 * i))
    elif kind == "custard":
        bear(b, f"{p}_bear", "cyan", (cx + 0.006, cy + 0.006, zf), 0.0092, rotz=20)
        for i, (dx, dy, m) in enumerate([(-0.014, -0.008, "pink_hot"), (0.014, -0.012, "lime"), (-0.016, 0.012, "ube_purple"),
                                         (0.004, -0.021, "pink_soft")]):
            b.star(f"{p}_spr{i}", m, (cx + dx, cy + dy, zf + 0.0006), 0.0062, 0.0028, 0.0012, rot=(0, 0, 31 * i))
    else:
        bear(b, f"{p}_bear", "melon_teal", (cx - 0.004, cy + 0.008, zf), 0.0105, rotz=-15)
        for i, (dx, dy, m) in enumerate([(0.014, -0.006, "yellow_star"), (-0.008, -0.016, "ube_purple"),
                                         (0.016, 0.010, "cyan")]):
            b.star(f"{p}_spr{i}", m, (cx + dx, cy + dy, zf + 0.0006), 0.0068, 0.003, 0.0012, rot=(0, 0, 40 * i))
        b.sph(f"{p}_cream", "white_frosting", (cx + 0.012, cy - 0.012, zf + 0.002), 0.0045, sc=(1, 1, 0.7))


def croissant(b: B, p, cx, cy, zb, length=0.11, rotz=0.0):
    """Pink glazed croissant: 7 overlapping ellipsoid segments along a crescent + strawberry glaze cap."""
    prof = [0.0085, 0.0145, 0.0200, 0.0235, 0.0200, 0.0145, 0.0085]
    g = Grp((cx, cy, zb), (0, 0, rotz))
    stations = []
    for i, r in enumerate(prof):
        t = i / 6.0
        x = length * (t - 0.5)
        y = -0.016 * (1 - (2 * t - 1) ** 2) + 0.008
        stations.append((x, y, r))
        b.sph(f"{p}_seg{i}", "pastry_gold", (x, y, r * 0.86), r, sc=(0.92, 1.0, 0.86), seg=10, rings=7, g=g)
    for i in (2, 3, 4):
        x, y, r = stations[i]
        b.sph(f"{p}_glaze{i}", "strawberry_glaze", (x, y, r * 1.35), r * 1.06, sc=(0.95, 1.0, 0.5), seg=10, rings=6, g=g)
        zt = r * 1.35 + r * 1.06 * 0.5
        b.star(f"{p}_wstar{i}", "white_frosting", (x + 0.003, y - 0.003, zt + 0.0004), 0.0042, 0.0019, 0.0010,
               rot=(0, 0, 33 * i), g=g)
    x, y, r = stations[3]
    for k, (dx, dy) in enumerate([(-0.012, 0.004), (0.011, 0.003)]):
        b.star(f"{p}_wstarB{k}", "white_frosting", (x + dx, y + dy, r * 1.35 + r * 1.06 * 0.5 * 0.9), 0.004, 0.0018,
               0.001, rot=(0, 0, 20 * k), g=g)


def wishes_cookies(b: B, p, zb):
    cols = (0.245, 0.325)
    rows = (4.03, 4.12, 4.21)
    # 1: bear-in-blanket rectangle (blue + pink bears peeking out of a mint blanket)
    cx, cy = cols[0], rows[0]
    b.box(f"{p}_c1_bis", "rattan", (cx, cy, zb + 0.003), (0.058, 0.038, 0.006), rot=(0, 0, 4), r=0.002)
    b.box(f"{p}_c1_blanket", "mint_ribbon", (cx, cy - 0.0075, zb + 0.0075), (0.054, 0.020, 0.0035), rot=(0, 0, 4), r=0.0015)
    bear(b, f"{p}_c1_bearB", "cyan", (cx - 0.013, cy + 0.007, zb + 0.006), 0.0085, rotz=4)
    bear(b, f"{p}_c1_bearP", "pink_soft", (cx + 0.012, cy + 0.007, zb + 0.006), 0.0085, rotz=4)
    for i, (dx, m) in enumerate([(-0.018, "pink_hot"), (0.0, "yellow_star"), (0.017, "cyan")]):
        b.star(f"{p}_c1_s{i}", m, (cx + dx, cy - 0.011, zb + 0.0092), 0.0045, 0.002, 0.001, rot=(0, 0, 30 * i))
    # 4: pink scalloped square with white cream border, mint + yellow bears
    cx, cy = cols[1], rows[0]
    b.box(f"{p}_c4_bis", "pink_velvet", (cx, cy, zb + 0.0035), (0.046, 0.046, 0.007), rot=(0, 0, -6), r=0.002)
    for i in range(10):
        a = 2 * math.pi * i / 10
        b.sph(f"{p}_c4_cream{i}", "white_frosting", (cx + 0.0215 * math.cos(a), cy + 0.0215 * math.sin(a), zb + 0.0072),
              0.0045, sc=(1, 1, 0.8), seg=6, rings=4)
    bear(b, f"{p}_c4_bearM", "melon_teal", (cx - 0.008, cy + 0.007, zb + 0.007), 0.0085, rotz=-6)
    bear(b, f"{p}_c4_bearY", "custard_yellow", (cx + 0.009, cy - 0.006, zb + 0.007), 0.0085, rotz=-6)
    # 2: chocolate cookie + yellow bear + stars
    cx, cy = cols[0], rows[1]
    b.cyl(f"{p}_c2_cookie", "choco_dark", cx, cy, zb, 0.008, 0.026, seg=16)
    b.tor(f"{p}_c2_edge", "choco_dark", (cx, cy, zb + 0.0045), 0.0245, 0.0042, ms=16, ns=6)
    bear(b, f"{p}_c2_bear", "custard_yellow", (cx + 0.003, cy - 0.008, zb + 0.008), 0.0095, rotz=15)
    for i, (dx, dy, m) in enumerate([(0.011, 0.014, "pink_hot"), (-0.014, 0.008, "cyan"), (0.006, 0.0, "lime")]):
        b.star(f"{p}_c2_s{i}", m, (cx + dx, cy + dy, zb + 0.0086), 0.0055, 0.0025, 0.0012, rot=(0, 0, 23 * i))
    # 5: mint + chocolate striped rectangle
    cx, cy = cols[1], rows[1]
    b.box(f"{p}_c5_choc", "choco_dark", (cx, cy, zb + 0.0035), (0.026, 0.052, 0.007), rot=(0, 0, 8), r=0.002)
    g = Grp((cx, cy, zb), (0, 0, 8))
    for sg in (-1, 1):
        b.box(f"{p}_c5_mint{sg}", "mint_ribbon", (sg * 0.0065, 0, 0.0085), (0.0085, 0.048, 0.003), r=0.0012, g=g)
        for k in range(4):
            b.sph(f"{p}_c5_dot{sg}{k}", "white_frosting", (sg * 0.0065, -0.0165 + k * 0.011, 0.0103), 0.0018, seg=6, rings=4, g=g)
    # 3: round golden swirl cookie, ube bear + yellow star
    cx, cy = cols[0], rows[2]
    b.cyl(f"{p}_c3_cookie", "pastry_gold", cx, cy, zb, 0.007, 0.027, seg=16)
    b.tor(f"{p}_c3_edge", "pastry_gold", (cx, cy, zb + 0.004), 0.0255, 0.0038, ms=16, ns=6)
    b.tor(f"{p}_c3_swirl1", "cyan_pale", (cx, cy, zb + 0.0075), 0.0155, 0.0036, ms=16, ns=6)
    b.tor(f"{p}_c3_swirl2", "cyan_pale", (cx, cy, zb + 0.0075), 0.0078, 0.0030, ms=12, ns=5)
    bear(b, f"{p}_c3_bear", "ube_purple", (cx - 0.009, cy + 0.009, zb + 0.0085), 0.0095, rotz=10)
    b.star(f"{p}_c3_star", "yellow_star", (cx + 0.011, cy - 0.007, zb + 0.0098), 0.0165, 0.0075, 0.003, rot=(0, 0, 15))
    # 6: pink glazed bear biscuit with piped cream ring
    cx, cy = cols[1], rows[2]
    b.box(f"{p}_c6_bis", "rattan", (cx, cy, zb + 0.003), (0.05, 0.046, 0.006), rot=(0, 0, 12), r=0.002)
    b.cyl(f"{p}_c6_glaze", "strawberry_glaze", cx, cy, zb + 0.006, 0.004, 0.0195, seg=16)
    for i in range(10):
        a = 2 * math.pi * i / 10
        b.sph(f"{p}_c6_cream{i}", "white_frosting", (cx + 0.0235 * math.cos(a), cy + 0.0225 * math.sin(a), zb + 0.0075),
              0.0042, sc=(1, 1, 0.8), seg=6, rings=4)
    bear(b, f"{p}_c6_bear", "pink_hot", (cx, cy, zb + 0.010), 0.0092, rotz=12)


# --------------------------------------------------------------------------------------
# STAR-HANDLE SPOON (WISH packaging item)
# --------------------------------------------------------------------------------------
def star_spoon(b: B, p, mat, g: Grp, s=1.0):
    """Spoon in frame g: bowl bottom at local z~0, handle along +Z, flat face normal = local X.
    Thickness 6mm*s: lying-flat orientation uses euler (0, 90, az) so bottom sits at origin z - 3mm*s."""
    t = 0.006 * s
    b.sph(f"{p}_bowl", mat, (0, 0, 0.0165 * s), 1.0, sc=(t / 2, 0.011 * s, 0.0165 * s), seg=12, rings=8, g=g)
    b.box(f"{p}_stem", mat, (0, 0, 0.0655 * s), (t, 0.0065 * s, 0.075 * s), g=g)
    zc = 0.1155 * s
    pts2 = star_points_2d(0.0135 * s, 0.0062 * s, 5, 90.0)
    pts2 = pts2 + [pts2[0]]
    b.tube(f"{p}_handle", mat, (0, 0, 0), [(0.0, q[0], zc + q[1]) for q in pts2], t / 2 * 0.95, seg=6, g=g)


# --------------------------------------------------------------------------------------
# HOUSE BOXES, JARS, CANISTERS, BAGS
# --------------------------------------------------------------------------------------
def house_box(b: B, p, cx, cy, zb, w, d, h, blue=False, door=False, bow=True, rh=None):
    """Pitched-roof WISH house box. Returns top Z."""
    mat = "box_house_blue" if blue else "box_house_pink"
    roof_m = "cyan" if blue else "pink_hot"
    b.box(f"{p}_body", mat, (cx, cy, zb + h / 2), (w, d, h), uv="fit_front")
    rh = rh if rh is not None else 0.38 * w
    ow = 0.012 * (w / 0.19)
    rw, rd = w + 2 * ow, d + 2 * ow
    b.poly(f"{p}_roof", roof_m, [(-rw / 2, 0.0), (rw / 2, 0.0), (0.0, rh)], rd, (cx, cy, zb + h), rot=(90, 0, 0))
    ridge = zb + h + rh
    if door:
        dw = 0.21 * w
        dh = 0.50 * h
        yf = cy - d / 2 - 0.0008
        b.box(f"{p}_door", "white_matte", (cx, yf, zb + dh / 2), (dw, 0.003, dh), r=0.0)
        b.add(f"{p}_doorArch", "cylinder", "white_matte", (cx, yf, zb + dh), (90, 0, 0),
              params={"radius": dw / 2, "radius_top": dw / 2, "height": 0.003, "segments": 16})
    if bow:
        k = max(0.55, w / 0.19)
        zc = ridge + 0.004 * k
        b.sph(f"{p}_bowKnot", "mint_ribbon", (cx, cy - rd * 0.0, zc), 0.0075 * k)
        for sg in (-1, 1):
            b.sph(f"{p}_bowLoop{sg}", "mint_ribbon", (cx + sg * 0.021 * k, cy, zc + 0.002 * k), 1.0,
                  sc=(0.026 * k, 0.012 * k, 0.012 * k), rot=(0, 0, sg * 18), seg=10, rings=6)
        a = math.atan2(rh, rw / 2)
        for sg in (-1, 1):
            c = (cx + sg * 0.020 * k * math.cos(a), cy - 0.003 * k, ridge - 0.020 * k * math.sin(a) + 0.002 * k)
            b.box(f"{p}_bowTail{sg}", "mint_ribbon", c, (0.034 * k, 0.010 * k, 0.0018), rot=(0, sg * math.degrees(a), 0))
    return ridge


def canister(b: B, p, cx, cy, zb, r=0.045, h=0.12, mat="pink_blush_gloss", accent="pink_soft"):
    b.cyl(f"{p}_jar", mat, cx, cy, zb, h, r, rt=r * 0.96)
    for i in range(12):
        a = 2 * math.pi * i / 12
        b.cyl(f"{p}_flute{i}", accent, cx + r * 0.985 * math.cos(a), cy + r * 0.985 * math.sin(a), zb + 0.006, h - 0.014,
              0.0042, seg=6)
    b.cyl(f"{p}_lid", accent, cx, cy, zb + h, 0.012, r * 1.02, rt=r * 0.9)
    b.sph(f"{p}_knob", "brass", (cx, cy, zb + h + 0.012 + 0.004), 0.0085)
    return zb + h + 0.024


def candy_jar(b: B, p, cx, cy, zb, r=0.05, h=0.14):
    b.cyl(f"{p}_glass", "glass_clear", cx, cy, zb, h, r)
    cols = ["pink_hot", "cyan", "yellow_star", "ube_purple", "lime", "pink_soft", "cyan", "yellow_star", "pink_hot", "lime",
            "pink_blush", "ube_purple"]
    pos = [(-0.022, -0.012, 0.012), (0.02, -0.01, 0.014), (0.0, 0.02, 0.013), (-0.015, 0.016, 0.034), (0.017, 0.012, 0.036),
           (0.0, -0.02, 0.040), (-0.024, 0.0, 0.058), (0.022, 0.002, 0.060), (0.002, 0.002, 0.066), (-0.01, -0.014, 0.082),
           (0.012, -0.01, 0.084), (0.004, 0.012, 0.094)]
    for i, (dx, dy, dz) in enumerate(pos):
        b.star(f"{p}_cstar{i}", cols[i], (cx + dx, cy + dy, zb + 0.006 + dz), 0.014, 0.0065, 0.006,
               rot=(70 * (i % 3), 40 * (i % 4), 31 * i))
    b.cyl(f"{p}_lid", "pink_hot", cx, cy, zb + h, 0.012, r * 1.04)
    b.sph(f"{p}_knob", "pink_hot", (cx, cy, zb + h + 0.012 + 0.006), 0.012)
    return zb + h + 0.03


def gift_bag(b: B, p, cx, cy, zb, w=0.11, d=0.055, h=0.2, mat="pink_hot", star_mat="yellow_star"):
    b.box(f"{p}_bag", mat, (cx, cy, zb + h / 2), (w, d, h), r=0.004)
    b.box(f"{p}_band", "white_matte", (cx, cy, zb + h - 0.012), (w + 0.002, d + 0.002, 0.024), r=0.002)
    b.star(f"{p}_star", star_mat, (cx, cy - d / 2 - 0.0008, zb + h * 0.46), 0.030, 0.014, 0.003, rot=(90, 0, 0))
    arc = [(0.032 * math.cos(math.pi * (1 - i / 10)), 0.0, 0.058 * math.sin(math.pi * i / 10)) for i in range(11)]
    b.tube(f"{p}_handleF", "white_matte", (cx, cy - d * 0.28, zb + h), arc, 0.0032, seg=6)
    b.tube(f"{p}_handleB", "white_matte", (cx, cy + d * 0.28, zb + h), arc, 0.0032, seg=6)
    return zb + h + 0.06


def flat_box_stack(b: B, p, cx, cy, zb, w, d, n=2, mat="pink_blush_gloss"):
    z = zb
    for i in range(n):
        hh = 0.035
        b.box(f"{p}_flat{i}", mat, (cx, cy, z + hh / 2), (w, d, hh), r=0.003)
        b.box(f"{p}_flatLid{i}", "pink_hot", (cx, cy, z + hh - 0.004), (w + 0.004, d + 0.004, 0.006), r=0.002)
        z += hh
    return z


# widths & builders for back-wall shelving rows
SHELF_W = {"L": 0.20, "M": 0.16, "S": 0.13, "XS": 0.105, "can": 0.105, "jar": 0.11, "bag": 0.12, "stackL": 0.20,
           "canS": 0.085}


def shelf_item(b: B, kind, tag, x, y, z):
    if kind == "L":
        house_box(b, f"{tag}_houseL", x, y, z, 0.18, 0.14, 0.100, blue=False, bow=True)
    elif kind == "M":
        house_box(b, f"{tag}_houseM", x, y, z, 0.145, 0.115, 0.082, blue=False, bow=True)
    elif kind == "S":
        house_box(b, f"{tag}_houseS", x, y, z, 0.115, 0.095, 0.068, blue=True, bow=True)
    elif kind == "XS":
        house_box(b, f"{tag}_houseXS", x, y, z, 0.09, 0.075, 0.052, blue=True, bow=False)
    elif kind == "stackL":
        zt = flat_box_stack(b, f"{tag}_stk", x, y, z, 0.18, 0.14, 2)
        house_box(b, f"{tag}_stkHouse", x, y, zt, 0.15, 0.12, 0.082, blue=False, bow=True)
    elif kind == "can":
        canister(b, f"{tag}_can", x, y, z, 0.046, 0.12, "pink_blush_gloss", "pink_soft")
    elif kind == "canS":
        canister(b, f"{tag}_canC", x, y, z, 0.037, 0.095, "cyan_pale", "cyan")
    elif kind == "jar":
        candy_jar(b, f"{tag}_jar", x, y, z)
    elif kind == "bag":
        gift_bag(b, f"{tag}_bag", x, y, z, mat="pink_hot")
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
# GROUP BUILDERS
# --------------------------------------------------------------------------------------
def build_pastries(seen) -> List[MeshItem]:
    b = B(C4, seen)
    # ---------- Window bay hero cloche (X=1.75, Y=0.58, plinth Z=0.78) --------------
    cx, cy = 1.75, 0.58
    top = fluted_stand(b, "win_stand", cx, cy, Z_PLINTH, plate_r=0.20, foot_r=0.15, foot_h=0.02, stem_h=0.08,
                       stem_r0=0.06, stem_r1=0.045, bowl_h=0.02, plate_h=0.02, n_ribs=12)
    zb = board(b, "win_board", cx, cy, top, 0.1215)
    melon_cheesecake(b, "win_melon", cx, cy, zb)
    Rg, Hg = 0.175, 0.25
    b.dome("win_cloche", "glass_clear", cx, cy, top, Rg, Hg / Rg, seg=36, rings=16)
    b.tor("win_cloche_rim", "brass", (cx, cy, top + 0.0035), Rg, 0.0035, ms=36, ns=6)
    b.tor("win_cloche_collar", "brass", (cx, cy, top + Hg + 0.0005), 0.009, 0.0035, ms=14, ns=5)
    b.sph("win_cloche_finial", "glass_clear", (cx, cy, top + Hg + 0.0105), 0.014)

    # ---------- Vitrine bottom deck (Z=0.96) -------------------------------------------
    zv = Z_VIT_BOT
    zbd = board(b, "vit_melon_board", -1.60, 3.95, zv, 0.1315)
    melon_cheesecake(b, "vit_melon", -1.60, 3.95, zbd)
    zbd = board(b, "vit_banoffee_board", -1.15, 3.98, zv, 0.143)
    banoffee20(b, "vit_banoffee", -1.15, 3.98, zbd, ribbon=False)
    ptop = fluted_stand(b, "vit_ped", -0.70, 3.98, zv, plate_r=0.135, foot_r=0.085, foot_h=0.010, stem_h=0.020,
                        stem_r0=0.030, stem_r1=0.024, bowl_h=0.0, plate_h=0.015, n_ribs=10)
    banoffee20(b, "vit_banoffee_ribbon", -0.70, 3.98, ptop, ribbon=True)
    for k, y in enumerate((3.88, 4.16)):
        zbd = board(b, f"vit_tux_board{k}", -0.28, y, zv, 0.10)
        tux_cat10(b, f"vit_tux{k}", -0.28, y, zbd)
    for k, y in enumerate((3.88, 4.16)):
        zbd = board(b, f"vit_mewi_board{k}", 0.05, y, zv, 0.097)
        mewi12(b, f"vit_mewi{k}", 0.05, y, zbd)
    # brass-rimmed slice tray in front (X~0.28)
    tx0, tx1, ty0, ty1 = 0.19, 0.37, 3.70, 4.30
    b.box("vit_tray", "white_ceramic", ((tx0 + tx1) / 2, (ty0 + ty1) / 2, zv + BOARD_T / 2), (tx1 - tx0, ty1 - ty0, BOARD_T), r=0.002)
    zr = zv + BOARD_T + 0.005
    t = 0.006
    b.box("vit_tray_rimF", "brass", ((tx0 + tx1) / 2, ty0 + t / 2, zr), (tx1 - tx0, t, 0.010))
    b.box("vit_tray_rimB", "brass", ((tx0 + tx1) / 2, ty1 - t / 2, zr), (tx1 - tx0, t, 0.010))
    b.box("vit_tray_rimL", "brass", (tx0 + t / 2, (ty0 + ty1) / 2, zr), (t, ty1 - ty0 - 2 * t, 0.010))
    b.box("vit_tray_rimR", "brass", (tx1 - t / 2, (ty0 + ty1) / 2, zr), (t, ty1 - ty0 - 2 * t, 0.010))
    for i, y in enumerate((3.78, 3.9267, 4.0733, 4.22)):
        cake_slice(b, f"vit_slice{i}", 0.28, y, zv + BOARD_T, "banoffee" if i % 2 == 0 else "cheesecake", 1.0, 0.0)

    # ---------- Vitrine middle glass shelf (Z=1.24; platters 0.01 -> items at 1.25) -----
    zm = Z_VIT_MID + PLATTER_T
    platter(b, "mid_p1", -1.70, -1.04, 4.02, 4.22)
    for i, x in enumerate((-1.62, -1.45, -1.28, -1.12)):
        cinnamon_roll(b, f"mid_roll{i}", x, 4.12, zm)
    platter(b, "mid_p2", -0.99, -0.31, 4.04, 4.20)
    kinds = ["custard", "ube", "choco", "custard", "ube", "choco"]
    for i, kd in enumerate(kinds):
        tart(b, f"mid_tart{i}", -0.95 + 0.12 * i, 4.12, zm, kd)
    platter(b, "mid_p3", -0.25, 0.17, 4.00, 4.24)
    for i, (x, y, rz) in enumerate([(-0.115, 4.065, 4), (0.065, 4.065, -3), (-0.115, 4.185, -4), (0.065, 4.185, 3)]):
        croissant(b, f"mid_croissant{i}", x, y, zm, rotz=rz)
    platter(b, "mid_p4", 0.205, 0.36, 3.99, 4.25)
    wishes_cookies(b, "mid_cookie", zm)
    return b.items


def build_packaging(seen) -> List[MeshItem]:
    b = B(C5, seen)
    zc = Z_COUNTER
    # ---------- POS tablet on angled stand (X=0.72, Y=4.12) ----------------------------
    px, py = 0.72, 4.12
    b.box("pos_base", "pink_blush_gloss", (px, py + 0.02, zc + 0.006), (0.11, 0.085, 0.012), r=0.004)
    b.cyl("pos_neck", "white_matte", px, py + 0.02, zc + 0.012, 0.045, 0.011, seg=14)
    g = Grp((px, py, zc + 0.05), (-15.0, 0.0, 0.0))
    b.box("pos_bezel", "white_matte", (0, 0, 0.09), (0.26, 0.014, 0.18), r=0.008, g=g)
    b.box("pos_screen", "cream_plaster", (0, -0.0075, 0.09), (0.236, 0.0025, 0.156), g=g)
    b.box("pos_head", "pink_hot", (0, -0.0090, 0.156), (0.236, 0.0012, 0.024), g=g)
    b.star("pos_logoStar", "yellow_star", (-0.105, -0.0098, 0.156), 0.0085, 0.004, 0.0012, rot=(90, 0, 0), g=g)
    for i, x in enumerate((-0.078, 0.0, 0.078)):
        b.box(f"pos_tile{i}", "pink_blush_gloss", (x, -0.0090, 0.092), (0.066, 0.0012, 0.056), r=0.003, g=g)
        b.star(f"pos_tileStar{i}", ("cyan", "pink_hot", "yellow_star")[i], (x, -0.0098, 0.092), 0.012, 0.0055, 0.0012,
               rot=(90, 0, 0), g=g)
    b.box("pos_pay", "cyan", (0, -0.0090, 0.036), (0.2, 0.0012, 0.016), r=0.004, g=g)
    # thermal receipt printer box
    rx, ry = 0.98, 4.22
    b.box("pos_receipt", "white_matte", (rx, ry, zc + 0.0325), (0.085, 0.075, 0.065), r=0.006)
    b.box("pos_receiptBand", "pink_hot", (rx, ry, zc + 0.012), (0.0865, 0.0765, 0.012), r=0.003)
    b.box("pos_receiptSlot", "ink_steel", (rx, ry - 0.025, zc + 0.0655), (0.060, 0.010, 0.0016))
    g2 = Grp((rx, ry + 0.012, zc + 0.065), (-25.0, 0.0, 0.0))
    b.box("pos_receiptPaper", "white_ceramic", (0, 0, 0.018), (0.050, 0.0015, 0.036), g=g2)
    # tap-card terminal (X=0.58, Y=3.72), tilted toward the customer, front foot supports it
    tx, ty = 0.58, 3.72
    size = (0.07, 0.11, 0.018)
    rot = (-14.0, 0.0, 0.0)
    zlow = lowest_z_box(size, rot, 0.004)
    b.box("pos_card", "white_matte", (tx, ty, zc + zlow), size, rot=rot, r=0.004)
    g3 = Grp((tx, ty, zc + zlow), rot)
    b.box("pos_cardScreen", "cyan_pale", (0, -0.022, 0.0093), (0.052, 0.050, 0.0016), g=g3)
    b.box("pos_cardBar", "pink_hot", (0, -0.022, 0.0103), (0.040, 0.008, 0.0010), g=g3)
    for i in range(6):
        b.sph(f"pos_cardKey{i}", "pink_soft", ((i % 3 - 1) * 0.016, 0.018 + (i // 3) * 0.016, 0.0095), 0.0052,
              sc=(1, 1, 0.45), g=g3)
    # front foot: top follows the tilted underside at y=-0.040
    z_under = zc + zlow + (-0.040) * math.sin(math.radians(rot[0])) + (-0.009) * math.cos(math.radians(rot[0]))
    h_foot = max(0.004, z_under - zc + 0.001)
    b.box("pos_cardFoot", "pink_blush_gloss", (tx, ty - 0.042, zc + h_foot / 2), (0.050, 0.020, h_foot), r=0.002)
    # brass service bell (X=0.88, Y=3.70)
    bx, by = 0.88, 3.70
    b.cyl("pos_bellBase", "brass", bx, by, zc, 0.008, 0.046, rt=0.043, seg=24)
    b.dome("pos_bellDome", "brass", bx, by, zc + 0.008, 0.038, 0.82, seg=24, rings=10)
    b.sph("pos_bellKnob", "brass", (bx, by, zc + 0.008 + 0.038 * 0.82 + 0.004), 0.0085)
    b.cyl("pos_bellBtn", "chrome", bx, by, zc + 0.008 + 0.038 * 0.82 + 0.009, 0.004, 0.005, seg=10)
    # ---------- Loyalty card stand (X=1.08, Y=3.68) -----------------------------------
    lx, ly = 1.08, 3.68
    b.box("loy_base", "glass_clear", (lx, ly, zc + 0.006), (0.10, 0.045, 0.012), r=0.003)
    g4 = Grp((lx, ly + 0.004, zc + 0.012), (-20.0, 0.0, 0.0))
    b.box("loy_back", "glass_clear", (0, 0.004, 0.035), (0.10, 0.004, 0.070), r=0.0015, g=g4)
    b.box("loy_lip", "glass_clear", (0, -0.007, 0.006), (0.10, 0.010, 0.012), r=0.002, g=g4)
    b.box("loy_card", "card_loyalty", (0, -0.0035, 0.0425), (0.085, 0.0015, 0.0535), uv="fit_front", g=g4)
    # ---------- Star-spoon jar (X=1.32, Y=3.70) ---------------------------------------
    jx, jy, jr, jh = 1.32, 3.70, 0.038, 0.09
    b.cyl("jar_foot", "pink_soft", jx, jy, zc, 0.008, jr * 1.06, seg=24)
    b.cyl("jar_body", "pink_blush_gloss", jx, jy, zc + 0.008, jh, jr, rt=jr * 1.05, seg=24)
    for i in range(10):
        a = 2 * math.pi * i / 10
        b.cyl(f"jar_flute{i}", "pink_soft", jx + jr * 1.01 * math.cos(a), jy + jr * 1.01 * math.sin(a), zc + 0.014, jh - 0.012,
              0.0042, seg=6)
    zt = zc + 0.008 + jh
    b.tor("jar_rim", "pink_soft", (jx, jy, zt), jr * 1.04, 0.0045, ms=24, ns=6)
    b.cyl("jar_mouth", "pink_deep", jx, jy, zt - 0.0004, 0.0009, jr * 0.84, seg=24)
    spoon_cols = ["pink_hot", "cyan", "yellow_star", "chrome", "pink_hot"]
    for i in range(5):
        az = 72 * i + 20
        a = math.radians(az)
        rho = 0.012
        ptop = (jx + rho * math.cos(a), jy + rho * math.sin(a), zt + 0.0009)
        lean = math.radians(15 + 4 * (i % 3))
        d = (math.cos(a) * math.sin(lean), math.sin(a) * math.sin(lean), math.cos(lean))
        org = tuple(ptop[k] - d[k] * 0.045 for k in range(3))
        # Rz(az).Ry(lean): local Z -> d (leans outward along azimuth); flat spoon face faces radially
        euler = (0.0, math.degrees(lean), az)
        star_spoon(b, f"jar_spoon{i}", spoon_cols[i], Grp(org, euler), 0.9)
    # ---------- Assembled house boxes on counter (X=1.42, Y=4.12) ---------------------
    house_box(b, "cnt_houseL", 1.375, 4.14, zc, 0.20, 0.16, 0.115, blue=False, door=True, bow=True)
    house_box(b, "cnt_houseS", 1.545, 4.10, zc, 0.115, 0.10, 0.075, blue=True, door=False, bow=True)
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
            rot = (si + li) % len(seq)
            seq = seq[rot:] + seq[:rot]
            fill_segment(b, f"shf{si}_{li}", x0, x1, z, seq)
    return b.items


def rounded_rect_pts(hw, hh, rc, n=5):
    pts = []
    for cxs, cys, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cxs * (hw - rc) + rc * math.cos(a), cys * (hh - rc) + rc * math.sin(a)))
    pts.append(pts[0])
    return pts


def build_cafe(seen) -> List[MeshItem]:
    b = B(C6, seen)
    # ---------- Bistro tables ------------------------------------------------------------
    for ti, (tx, ty) in enumerate(((2.82, 2.85), (2.82, 4.95))):
        t = f"tbl{ti}"
        zt = Z_TABLE
        px, py = tx - 0.08, ty - 0.10
        b.cyl(f"{t}_plate", "white_ceramic", px, py, zt, 0.008, 0.075, rt=0.095, seg=32)
        b.tor(f"{t}_plateRim", "white_ceramic", (px, py, zt + 0.0075), 0.095, 0.0038, ms=32, ns=6)
        cake_slice(b, f"{t}_slice", px - 0.004, py, zt + 0.008, "banoffee", 0.92, 200 + 90 * ti)
        # latte mug on saucer
        mx, my = tx + 0.12, ty - 0.04
        b.cyl(f"{t}_saucer", "white_ceramic", mx, my, zt, 0.007, 0.055, rt=0.068, seg=28)
        b.cyl(f"{t}_mug", "white_ceramic", mx, my, zt + 0.007, 0.085, 0.037, rt=0.042, seg=28)
        b.cyl(f"{t}_foam", "latte_foam", mx, my, zt + 0.092, 0.0016, 0.037, seg=28)
        b.tor(f"{t}_art", "white_frosting", (mx, my, zt + 0.0937), 0.014, 0.0026, sc=(1, 1.0, 0.5), ms=18, ns=5)
        b.sph(f"{t}_artDot", "white_frosting", (mx, my, zt + 0.0937), 0.0042, sc=(1, 1, 0.5))
        b.tor(f"{t}_handle", "white_ceramic", (mx + 0.0435, my, zt + 0.055), 0.019, 0.0058, rot=(90, 0, 0), ms=20, ns=6)
        # miniature star spoon resting flat beside the plate (euler (0,90,az): +Z -> +X -> rotated)
        sg = Grp((tx - 0.212, ty - 0.17, zt + 0.0030), (0.0, 90.0, 90.0))
        star_spoon(b, f"{t}_spoon", "pink_hot" if ti == 0 else "cyan", sg, 0.9)
        # tiny cylindrical vase with sugar-flower & star picks
        vx, vy = tx + 0.02, ty + 0.14
        b.cyl(f"{t}_vase", "white_ceramic", vx, vy, zt, 0.055, 0.018, rt=0.021, seg=18)
        b.tor(f"{t}_vaseRim", "pink_soft", (vx, vy, zt + 0.055), 0.021, 0.0028, ms=18, ns=5)
        picks = [(-0.008, 0.0, 11, 190, "pink_soft", "flower"), (0.007, 0.004, -9, 20, "yellow_star", "flower"),
                 (0.0, -0.007, 6, 100, "cyan", "star")]
        for k, (dx, dy, lean, az, m, kind) in enumerate(picks):
            a = math.radians(lean)
            h = 0.075
            p0 = (vx + dx, vy + dy, zt + 0.045)
            p1 = (p0[0] + math.sin(a) * h * math.cos(math.radians(az)), p0[1] + math.sin(a) * h * math.sin(math.radians(az)),
                  p0[2] + math.cos(a) * h)
            b.cyl2(f"{t}_pick{k}", "stem_green", p0, p1, 0.0015, seg=6)
            if kind == "flower":
                for q in range(5):
                    qa = 2 * math.pi * q / 5
                    b.sph(f"{t}_petal{k}{q}", m, (p1[0] + 0.0065 * math.cos(qa), p1[1] + 0.0065 * math.sin(qa), p1[2] + 0.002),
                          0.0052, sc=(1, 1, 0.6), seg=6, rings=4)
                b.sph(f"{t}_core{k}", "white_frosting", (p1[0], p1[1], p1[2] + 0.003), 0.004, sc=(1, 1, 0.7), seg=6, rings=4)
            else:
                b.star(f"{t}_starPick{k}", m, (p1[0], p1[1], p1[2] + 0.006), 0.012, 0.0055, 0.003, rot=(90, 0, az))
    # ---------- Banquette cushions (seat Z=0.50, X~3.55..3.85) ---------------------------
    lean = 12.0
    for k, (y, mat, sz) in enumerate([(3.38, "pink_blush", (0.13, 0.40, 0.36)), (4.45, "cyan_pale", (0.12, 0.38, 0.34))]):
        rot = (0.0, lean, 0.0)
        zl = lowest_z_box(sz, rot, 0.05)
        b.box(f"pillow{k}", mat, (3.72, y, Z_SEAT + zl), sz, rot=rot, r=0.05)
    # yellow 5-point star plush (leaning on the backrest), plane normal facing -X
    pts = star_points_2d(0.20, 0.092, 5, 0.0)
    rot = (0.0, -90.0 + lean, 0.0)
    depth = 0.085
    zl = lowest_z_poly(pts, depth, rot)
    sx_, sy_ = 3.74, 3.90
    b.poly("pillow_star", "yellow_star", pts, depth, (sx_, sy_, Z_SEAT + zl), rot=rot)
    pts2 = star_points_2d(0.168, 0.078, 5, 0.0)
    b.poly("pillow_starPuff", "yellow_star", pts2, depth + 0.026, (sx_, sy_, Z_SEAT + zl), rot=rot)
    g = Grp((sx_, sy_, Z_SEAT + zl), rot)
    b.sph("pillow_starButton", "pink_hot", (0, 0, -(depth + 0.026) / 2 - 0.0), 0.008, g=g)
    # ---------- Right wall campaign feature (X=3.92..4.01) ------------------------------
    yc, zc = 3.90, 2.35
    b.box("neon_backboard", "glass_clear", (4.000, yc, zc), (0.02, 1.10, 0.46), r=0.006)
    for i, (dy, dz) in enumerate(((-0.50, -0.19), (0.50, -0.19), (-0.50, 0.19), (0.50, 0.19))):
        b.cyl2(f"neon_standoff{i}", "chrome", (4.0102, yc + dy, zc + dz), (4.0188, yc + dy, zc + dz), 0.008, seg=10)
    b.box("neon_plaque", "sign_neon_slogan", (3.984, yc, zc), (1.00, 0.012, 0.34), rot=(0, 0, -90), uv="fit_front")
    ring = rounded_rect_pts(0.505, 0.175, 0.05)
    b.tube("neon_border", "emissive_neon_pink", (3.978, yc, zc), [(0.0, u, v) for u, v in ring], 0.005, seg=6)
    halos = [(3.55, 2.665, 0.050, "emissive_neon_pink"), (3.90, 2.68, 0.065, "emissive_neon_cyan"),
             (4.25, 2.665, 0.050, "emissive_neon_pink"), (3.68, 2.04, 0.040, "emissive_neon_cyan"),
             (4.12, 2.04, 0.040, "emissive_neon_pink")]
    for i, (y, z, o, m) in enumerate(halos):
        b.star_outline(f"neon_halo{i}", m, (4.0135, y, z), o, o * 0.45, 0.0055, plane="yz", start=90 + 7 * i)
    # Giant pink W + star and house emblem relief (extruded toward -X from the wall)
    S = 0.30
    wy, wz = 2.35, 2.60
    hw = 0.09
    cl = [(-0.62, 1.0), (-0.31, 0.0), (0.0, 0.82), (0.31, 0.0), (0.62, 1.0)]

    def to_local(u, v, s=S, vc=0.5):
        return ((v - vc) * s, -u * s)  # rot_deg=(0,-90,0): local x -> +Z (up), local y -> +Y; viewer right = -Y

    for i in range(4):
        (u0, v0), (u1, v1) = cl[i], cl[i + 1]
        if v0 > v1:
            (u0, v0), (u1, v1) = (u1, v1), (u0, v0)  # (u0,v0)=low point
        quad = [(u0 - hw, v0), (u0 + hw, v0), (u1 + hw, v1), (u1 - hw, v1)]
        dep = 0.030 - 0.002 * (i % 2)
        b.poly(f"wall_W{i}", "pink_hot", [to_local(u, v) for u, v in quad], dep, (4.004 + (0.0 if i % 2 == 0 else -0.001), wy, wz),
               rot=(0, -90, 0))
    st = star_points_2d(0.17, 0.075, 5, 90.0)
    b.poly("wall_Wstar", "yellow_star", [to_local(0.93 + p[0], 1.06 + p[1]) for p in st], 0.030, (4.004, wy, wz), rot=(0, -90, 0))
    house = [(-0.5, 0.0), (0.5, 0.0), (0.5, 0.52), (0.0, 1.0), (-0.5, 0.52)]
    hy, hz_ = 2.35, 2.14
    S2 = 0.22
    b.poly("wall_house", "pink_hot", [to_local(u, v, S2, 0.5) for u, v in house], 0.028, (4.005, hy, hz_), rot=(0, -90, 0))
    door = [(-0.15, 0.0), (0.15, 0.0), (0.15, 0.30), (0.08, 0.40), (-0.08, 0.40), (-0.15, 0.30)]
    b.poly("wall_houseDoor", "white_matte", [to_local(u, v - 0.0, S2, 0.5) for u, v in door], 0.004, (3.9915, hy, hz_), rot=(0, -90, 0))
    b.poly("wall_houseStar", "yellow_star", [to_local(0.0 + p[0] * 0.5, 0.74 + p[1] * 0.5, S2, 0.5) for p in star_points_2d(0.2, 0.09, 5, 90.0)],
           0.004, (3.9915, hy, hz_), rot=(0, -90, 0))
    # ---------- Tied-back gingham drapes -------------------------------------------------
    for ci, (cy_, mat, ribbon) in enumerate(((2.65, "periwinkle_fabric", "pink_hot"), (5.15, "pink_curtain", "cyan"))):
        c = f"curtain{ci}"
        xw = 3.93
        # brass rod + finials
        b.cyl2(f"{c}_rod", "brass", (xw, cy_ - 0.28, 3.64), (xw, cy_ + 0.28, 3.64), 0.012, seg=14)
        for sgn in (-1, 1):
            b.sph(f"{c}_finial{sgn}", "brass", (xw, cy_ + sgn * 0.295, 3.64), 0.02)
        for k in range(6):
            kk = k - 2.5
            # upper section tie(1.85) -> rod(3.60): pleats gather towards the rod
            y_tie, y_top = cy_ + kk * 0.012, cy_ + kk * 0.036
            b.cyl2(f"{c}_pleatU{k}", mat, (xw + 0.002 * (k % 2), y_tie, 1.85), (xw + 0.002 * (k % 2), y_top, 3.60), 0.030, 0.036, seg=12)
            # lower flare 1.10 -> tie(1.85): pleats open out
            y_bot = cy_ + kk * 0.052
            b.cyl2(f"{c}_pleatL{k}", mat, (xw + 0.003 * (k % 2), y_bot, 1.10), (xw + 0.003 * (k % 2), y_tie, 1.85), 0.050, 0.030, seg=12)
        b.tor(f"{c}_tieback", ribbon, (xw + 0.001, cy_, 1.85), 0.060, 0.0095, sc=(0.62, 1.0, 1.0), ms=24, ns=6)
        b.sph(f"{c}_tieKnot", ribbon, (xw - 0.034, cy_, 1.85), 0.0165)
        for sgn in (-1, 1):
            b.sph(f"{c}_tieLoop{sgn}", ribbon, (xw - 0.040, cy_ + sgn * 0.022, 1.855), 1.0, sc=(0.010, 0.022, 0.013), rot=(0, 0, sgn * 20))
    # ---------- Brass shadow-box framed prints ------------------------------------------
    for fi, (fy, pm) in enumerate(((1.25, "poster_campaign_1"), (3.15, "poster_campaign_2"), (4.65, "poster_campaign_1"))):
        f = f"frame{fi}"
        fw, fh, fd = 0.46, 0.65, 0.034
        zc_ = (1.65 + 2.30) / 2
        xc_ = 4.019 - fd / 2
        bw = 0.032
        b.box(f"{f}_top", "brass", (xc_, fy, zc_ + fh / 2 - bw / 2), (fd, fw, bw))
        b.box(f"{f}_bot", "brass", (xc_, fy, zc_ - fh / 2 + bw / 2), (fd, fw, bw))
        b.box(f"{f}_left", "brass", (xc_, fy - fw / 2 + bw / 2, zc_), (fd, bw, fh - 2 * bw))
        b.box(f"{f}_right", "brass", (xc_, fy + fw / 2 - bw / 2, zc_), (fd, bw, fh - 2 * bw))
        b.box(f"{f}_print", pm, (4.0135, fy, zc_), (fw - 2 * bw, 0.004, fh - 2 * bw), rot=(0, 0, -90), uv="fit_front")
        b.box(f"{f}_glass", "glass_picture", (4.019 - fd + 0.0035, fy, zc_), (0.003, fw - 2 * bw, fh - 2 * bw))
    return b.items


def build_prop_items() -> List[MeshItem]:
    seen: Dict[str, int] = {}
    items: List[MeshItem] = []
    items += build_pastries(seen)
    items += build_packaging(seen)
    items += build_cafe(seen)
    names = [it.name for it in items]
    assert len(names) == len(set(names)), "duplicate prop names"
    return items


if __name__ == "__main__":
    its = build_prop_items()
    from collections import Counter
    c = Counter(i.collection for i in its)
    print(len(its), dict(c))
