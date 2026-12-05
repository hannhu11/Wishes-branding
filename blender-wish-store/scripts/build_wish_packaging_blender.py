"""Standalone & Blender builder for the WISH V3 Couture Packaging Lineup.

Generates ``blender-wish-store/exports/WISH_Packaging_Lineup_3D.glb`` directly
from pure Python (``python build_wish_packaging_blender.py``) and can also be
invoked inside Blender 3.6/4.2+ (``blender --background --python
build_wish_packaging_blender.py -- --render ...``).

Stages all 6 redesigned WISH couture packaging systems side-by-side on a
luxury honed-terrazzo & brushed-brass studio plinth in macro detail:
  1) Size L Couture House Box (closed with full satin bow) + Open Hero Size L
     Box revealing a glowing sculpted ``melon_cheesecake`` inside
  2) Size M Signature Pastry Tray & Ribbon Sleeve Box with half-slid drawer
     revealing 3 sculpted pastries (2 glazed tarts + glazed cinnamon roll)
  3) Size S Petite Window Gift Box holding a sculpted ``tux_cat10`` cat cake
  4) Size XS Standing Boutique Gift Bag with arched frosted-PET window &
     braided satin rope handles + brass star charm
  5) Embossed Star-Handle Chrome Spoon resting diagonally on its plush
     Blush Velvet Keepsake Sleeve & embossed gold seal sticker
  6) Couture Presentation Folder A4 + Wax-Sealed DL Gift Envelope +
     Acrylic Card Stand holding the WISH VIP loyalty card
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
STORE_DIR = SCRIPT_DIR.parent
TEXTURES_DIR = STORE_DIR / "textures"
EXPORTS_DIR = STORE_DIR / "exports"
DEFAULT_GLB_OUT = EXPORTS_DIR / "WISH_Packaging_Lineup_3D.glb"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import brand_vectors as BV
import export_universal_glb as GLB
import mesh_builder as MB
import scene_types as T
import wish_arch_spec as WA
import wish_props_spec as P
import wish_scene_spec as WS

try:
    import bpy  # type: ignore
    import blender_helpers as BH

    HAS_BPY = True
except ImportError:
    bpy = None
    BH = None
    HAS_BPY = False


PACKAGING_COLLECTIONS: List[str] = [
    "Pkg_Plinth_Studio",
    "Pkg_01_SizeL_House_Closed_Open",
    "Pkg_02_SizeM_Pastry_Tray",
    "Pkg_03_SizeS_Window_Box",
    "Pkg_04_SizeXS_Gift_Bag",
    "Pkg_05_Spoon_Velvet_Sleeve",
    "Pkg_06_Stationery_Folder_Card",
    "Pkg_Lights_Cameras",
]


# ---------------------------------------------------------------------------
# Rigid / Similarity 3D Subassembly Transforms (exact Euler XYZ algebra)
# ---------------------------------------------------------------------------
def _matrix_to_euler_xyz(R: np.ndarray) -> Tuple[float, float, float]:
    """Invert R = Rz @ Ry @ Rx into (rx_deg, ry_deg, rz_deg)."""
    sy = max(-1.0, min(1.0, -float(R[2, 0])))
    ry = math.asin(sy)
    cy = math.cos(ry)
    if abs(cy) > 1e-6:
        rx = math.atan2(float(R[2, 1]), float(R[2, 2]))
        rz = math.atan2(float(R[1, 0]), float(R[0, 0]))
    else:
        rx = math.atan2(-float(R[1, 2]), float(R[1, 1]))
        rz = 0.0
    return (math.degrees(rx), math.degrees(ry), math.degrees(rz))


def _unique_name(name: str, seen: Dict[str, int]) -> str:
    k = seen.get(name, 0)
    seen[name] = k + 1
    return name if k == 0 else f"{name}_{k}"


def _emit_subassembly(
    sub_items: Sequence[T.MeshItem],
    dst_items: List[T.MeshItem],
    dst_seen: Dict[str, int],
    collection: str,
    prefix: str = "",
    *,
    scale: float = 1.0,
    pivot: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    rot_deg: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    translate: Tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> None:
    """Transform a subassembly built in local space into final studio coordinates."""
    R_ext = MB.euler_xyz_to_matrix(rot_deg)
    piv = np.asarray(pivot, dtype=np.float64)
    trn = np.asarray(translate, dtype=np.float64)
    for it in sub_items:
        p = np.asarray(it.loc, dtype=np.float64) - piv
        p_xf = R_ext @ (p * scale) + trn
        if abs(rot_deg[0]) < 1e-7 and abs(rot_deg[1]) < 1e-7:
            new_rot = (it.rot_deg[0], it.rot_deg[1], it.rot_deg[2] + rot_deg[2])
        else:
            R_tot = R_ext @ MB.euler_xyz_to_matrix(it.rot_deg)
            new_rot = _matrix_to_euler_xyz(R_tot)
        base_nm = it.name[len(P.PFX) :] if it.name.startswith(P.PFX) else it.name
        nm = _unique_name(f"{prefix}{base_nm}" if prefix else base_nm, dst_seen)
        dst_items.append(
            T.MeshItem(
                name=nm,
                collection=collection,
                kind=it.kind,
                material=it.material,
                loc=(round(float(p_xf[0]), 5), round(float(p_xf[1]), 5), round(float(p_xf[2]), 5)),
                rot_deg=tuple(round(float(a), 4) for a in new_rot),
                scale=tuple(float(v) * scale for v in it.scale),
                params=dict(it.params),
                uv_mode=it.uv_mode,
                uv_scale=it.uv_scale,
                cutaway_hide=it.cutaway_hide,
                smooth=it.smooth,
            )
        )


def _new_local_builder(coll: str) -> P.B:
    return P.B(coll, {})


def _add_coaster(
    b: P.B,
    tag: str,
    cx: float,
    cy: float,
    z0: float,
    w: float,
    d: float,
    h: float = 0.0040,
    mat: str = "white_ceramic",
    rim_mat: str = "satin_steel",
) -> float:
    """Thin chamfered porcelain / cake-board plinth pad with clean contact edge. Returns top Z."""
    b.box(f"{tag}_pad", mat, (cx, cy, z0 + h / 2.0), (w, d, h), bevel=0.0014)
    return z0 + h


def _add_cardboard_cavity(
    b: P.B,
    tag: str,
    cx: float,
    cy: float,
    zb: float,
    w: float,
    d: float,
    h: float,
    wt: float,
    wall_mat: str,
    liner_mat: str,
    *,
    open_front: bool = False,
    front_h: float = 0.0,
) -> float:
    """Construct a hollow box/drawer shell centered at (cx, cy) starting at zb. Returns interior tray Z."""
    b.box(f"{tag}_floor", wall_mat, (cx, cy, zb + wt / 2.0), (w, d, wt), bevel=0.0010, uv="box")
    liner_t = 0.0018
    b.box(
        f"{tag}_liner",
        liner_mat,
        (cx, cy, zb + wt + liner_t / 2.0),
        (w - 2.3 * wt, d - 2.3 * wt, liner_t),
        bevel=0.0005,
    )
    b.box(f"{tag}_back", wall_mat, (cx, cy + d / 2.0 - wt / 2.0, zb + h / 2.0), (w, wt, h), bevel=0.0016, uv="fit_front")
    for side, sg in (("L", -1.0), ("R", 1.0)):
        b.box(
            f"{tag}_wall{side}",
            wall_mat,
            (cx + sg * (w / 2.0 - wt / 2.0), cy, zb + h / 2.0),
            (wt, d, h),
            bevel=0.0016,
            uv="fit_front",
        )
    if open_front:
        if front_h > 0.003:
            b.box(
                f"{tag}_frontApron",
                wall_mat,
                (cx, cy - d / 2.0 + wt / 2.0, zb + front_h / 2.0),
                (w, wt, front_h),
                bevel=0.0014,
                uv="fit_front",
            )
    else:
        b.box(
            f"{tag}_front",
            wall_mat,
            (cx, cy - d / 2.0 + wt / 2.0, zb + h / 2.0),
            (w, wt, h),
            bevel=0.0016,
            uv="fit_front",
        )
    return zb + wt + liner_t


# ---------------------------------------------------------------------------
# Studio Plinth & Architectural Backdrop Rail
# ---------------------------------------------------------------------------
Z_MAIN = 0.0
Z_REAR = 0.042


def _build_plinth_studio(dst_items: List[T.MeshItem], seen: Dict[str, int]) -> None:
    coll = "Pkg_Plinth_Studio"
    b = _new_local_builder(coll)
    # Seamless Infinite Studio Cyclorama Curved Backdrop spanning X = -4.6 .. +4.6 along (Y, Z)
    # Starts flush at Z = -0.0012 so solo shots (with marble/linen hidden) have ZERO horizon step seam!
    cyc_pts: List[Tuple[float, float]] = [
        (-3.40, -0.0012),
        (0.58, -0.0012),
    ]
    r_cov = 1.65
    for k in range(25):
        ang = -math.pi / 2.0 + (math.pi / 2.0) * (k / 24.0)
        cyc_pts.append((0.58 + r_cov * math.cos(ang), -0.0012 + r_cov + r_cov * math.sin(ang)))
    cyc_pts.extend([(0.58 + r_cov, 2.80), (0.58 + r_cov + 0.04, 2.80), (0.58 + r_cov + 0.04, -0.05), (-3.40, -0.05)])
    dst_items.append(WA.prism_side_x_at("studio_cyclorama_sweep", coll, -4.60, 4.60, 0.0, 0.0, cyc_pts, "studio_cyclorama"))

    # Full Honed Carrara Marble Table Surface + Ice-Blue Embroidered Campaign Linen Drape (for 09 lineup)
    b.box("studio_marble_slab", "studio_marble", (0.0, -0.18, -0.0252), (3.80, 1.50, 0.048), bevel=0.004)
    b.box("studio_marble_apron", "studio_marble", (0.0, -0.18, -0.220), (3.50, 1.25, 0.340), bevel=0.004)
    b.box("linen_runner_top", "studio_linen_drape", (0.0, 0.04, -0.0005), (2.56, 1.06, 0.0024), bevel=0.001)
    for pf in range(20):
        px = -1.22 + pf * (2.44 / 19.0)
        pamp = 0.010 if pf % 2 == 0 else -0.010
        b.box(f"linen_pleat_{pf:02d}", "studio_linen_drape", (px, -0.490 + pamp, -0.18), (0.140, 0.014, 0.36), bevel=0.004)

    # Elevated Soft Matte Pastel Tier for Rear Display Stations (top at Z=Z_REAR=0.042)
    b.box("plinth_rearTier", "white_matte", (0.0, 0.25, Z_REAR / 2.0), (2.06, 0.36, Z_REAR), bevel=0.004)
    # Crisp Porcelain WISH Sculpted Signature Plaque centered at foreground
    b.box("plinth_plaqueBase", "white_ceramic", (0.0, -0.37, 0.0032), (0.34, 0.085, 0.0064), bevel=0.0016)
    wm = BV.BRAND_VECTORS["WISH_WORDMARK"]["shapes"]
    b.add(
        "plinth_wordmark",
        "prism_poly",
        "pink_hot",
        (0.0, -0.37, 0.0075),
        rot=(0.0, 0.0, 0.0),
        scale=(0.24, 0.24, 1.0),
        params={"shapes": wm, "depth": 0.0032},
        smooth=False,
    )
    _emit_subassembly(b.items, dst_items, seen, coll, prefix="studio_")


# ---------------------------------------------------------------------------
# Station 1: Size L Couture House Box (Closed + Open Hero revealing melon cake)
# ---------------------------------------------------------------------------
def _build_station_01_size_l(dst_items: List[T.MeshItem], seen: Dict[str, int]) -> None:
    coll = "Pkg_01_SizeL_House_Closed_Open"

    # 1A) Closed Size L Couture House Box on elevated rear tier
    b_closed = _new_local_builder(coll)
    zc_top = _add_coaster(b_closed, "lClosed_pad", 0.0, 0.0, 0.0, 0.245, 0.195, 0.005)
    P.house_box(
        b_closed,
        "lClosed_box",
        0.0,
        0.0,
        zc_top,
        w=0.205,
        d=0.160,
        h=0.118,
        blue=False,
        window=True,
        bow=True,
        handle=True,
        flavor="melon",
    )
    _emit_subassembly(
        b_closed.items,
        dst_items,
        seen,
        coll,
        prefix="s1a_",
        translate=(-0.44, 0.22, Z_REAR),
        rot_deg=(0.0, 0.0, -16.0),
    )

    # 1B) Open Hero Size L Couture House Box on main foreground stage (W0561.jpg + Slide 26 Dollhouse Interior!)
    b_open = _new_local_builder(coll)
    zo_top = _add_coaster(b_open, "lOpen_pad", 0.0, 0.0, 0.0, 0.275, 0.300, 0.006)
    w, d, h = 0.220, 0.180, 0.094
    wt = 0.0046
    z_bed = _add_cardboard_cavity(
        b_open,
        "lOpen_shell",
        0.0,
        0.0,
        zo_top,
        w,
        d,
        h,
        wt,
        "box_house_pink",
        "cardboard_pink",
        open_front=True,
        front_h=0.008,
    )
    # Slide 26 / W0561.jpg Illustrated Pink Dollhouse Bakery Interior Back Wall + Physical 3D Shelves + Clock + Side Polka Baseboards!
    b_open.box("lOpen_backInterior", "box_house_l_interior", (0.0, d / 2.0 - wt - 0.0012, zo_top + h * 0.52), (w - 2.3 * wt, 0.0020, h - 0.008), bevel=0.0004, uv="fit_front")
    # Real 3D bakery shelves & striped shelf awning protruding into dollhouse interior above cake
    y_bw = d / 2.0 - wt - 0.0022
    b_open.box("lOpen_shelfAwning", "awning_stripes", (-0.036, y_bw - 0.014, zo_top + h * 0.87), (0.112, 0.026, 0.008), rot=(-18.0, 0.0, 0.0), bevel=0.0012, uv="fit_front")
    for shi, shz in enumerate((zo_top + h * 0.72, zo_top + h * 0.55)):
        b_open.box(f"lOpen_shelf{shi}", "white_matte", (-0.036, y_bw - 0.011, shz), (0.106, 0.020, 0.0032), bevel=0.0006)
        for ji, jx in enumerate((-0.072, -0.048, -0.024, 0.000)):
            jmat = ("pink_hot", "cyan", "yellow_star", "lime")[ji]
            b_open.cyl(f"lOpen_jar{shi}_{ji}", jmat, jx, y_bw - 0.011, shz + 0.0016, 0.011, 0.0055, seg=12)
    # 3D Cyan Star Wall Clock on upper right back wall
    b_open.cyl("lOpen_clockRim", "cyan", 0.056, y_bw - 0.002, zo_top + h * 0.68, 0.004, 0.016, seg=20, rot=(90.0, 0.0, 0.0))
    b_open.cyl("lOpen_clockFace", "white_matte", 0.056, y_bw - 0.0045, zo_top + h * 0.68, 0.002, 0.013, seg=20, rot=(90.0, 0.0, 0.0))
    b_open.star("lOpen_clockStar", "pink_hot", (0.056, y_bw - 0.0056, zo_top + h * 0.68), 0.007, 0.0032, 0.0016, rot=(90.0, 0.0, 0.0))

    for side, sg in (("L", -1.0), ("R", 1.0)):
        b_open.box(f"lOpen_innerWall{side}", "cardboard_pink", (sg * (w / 2.0 - wt - 0.0010), 0.0, zo_top + h * 0.52), (0.0018, d - 2.4 * wt, h - 0.008), bevel=0.0004)
        b_open.box(f"lOpen_baseboard{side}", "cyan", (sg * (w / 2.0 - wt - 0.0018), 0.0, z_bed + 0.008), (0.0012, d - 2.6 * wt, 0.014), bevel=0.0003)
    # Drop-down front flap lying open flat in front (smooth matte cardboard, zero stucco normal!)
    flap_d = h * 0.86
    b_open.box("lOpen_dropFlap", "cardboard_pink", (0.0, -d / 2.0 - flap_d / 2.0, zo_top + 0.0022), (w - 0.006, flap_d, 0.0036), bevel=0.0010)
    b_open.box("lOpen_dropFlapTrim", "pink_hot", (0.0, -d / 2.0 - flap_d + 0.003, zo_top + 0.0042), (w - 0.006, 0.006, 0.0014), bevel=0.0004)
    for side, sg in (("L", -1.0), ("R", 1.0)):
        b_open.cyl2(
            f"lOpen_hinge{side}",
            "brass",
            (sg * (w * 0.30), d / 2.0 + 0.001, zo_top + h + 0.001),
            (sg * (w * 0.42), d / 2.0 + 0.001, zo_top + h + 0.001),
            0.0032,
            seg=12,
        )

    # Slide 26 / W0561.jpg Yellow Stitched Star Floor Mat peeking out cleanly under Melon Cheesecake!
    b_open.star("lOpen_starMat", "yellow_star", (0.012, -0.022, z_bed + 0.0008), 0.088, 0.042, 0.0016, rot=(0.0, 0.0, 14.0))
    b_open.ring_band("lOpen_glowRing", "white_matte", (0.0, -0.006, z_bed + 0.0010), 0.060, 0.070, 0.0, 0.0012, seg=36)
    _emit_subassembly(b_open.items, dst_items, seen, coll, prefix="s1b_", translate=(-0.76, -0.10, 0.0), rot_deg=(0.0, 0.0, 12.0))

    b_cake = _new_local_builder(coll)
    P.melon_cheesecake(b_cake, "open_melon", 0.0, 0.0, 0.0)
    # Transform cake inside open box rotated cleanly around box center (-0.76, -0.10)
    yaw_rad = math.radians(12.0)
    cx_o, cy_o = -0.76, -0.10
    off_y = -0.006
    wx_cake = cx_o - off_y * math.sin(yaw_rad)
    wy_cake = cy_o + off_y * math.cos(yaw_rad)
    _emit_subassembly(
        b_cake.items,
        dst_items,
        seen,
        coll,
        prefix="s1b_cake_",
        scale=0.60,
        translate=(wx_cake, wy_cake, z_bed),
        rot_deg=(0.0, 0.0, 8.0),
    )

    # Hinged pitched roof lid built around hinge at (0, 0, 0) in local lid space, rotated backward -58 deg around X
    b_lid = _new_local_builder(coll)
    rh = 0.36 * w
    ov = 0.012
    rw, rd = w + 2 * ov, d + 2 * ov
    cy_lid = -d / 2.0  # hinge is at back edge (y=0); lid extends forward toward -d
    b_lid.poly("lid_gable", "cardboard_pink", [(-w / 2.0, 0.0), (w / 2.0, 0.0), (0.0, rh)], d * 0.99, (0.0, cy_lid, 0.0), rot=(90.0, 0.0, 0.0), uv="box")
    a = math.atan2(rh, rw / 2.0)
    Lp = math.hypot(rw / 2.0, rh) + 0.0045
    tt = 0.0045
    for sg, nm in ((-1, "L"), (1, "R")):
        nx, nz = math.sin(a), math.cos(a)
        c = (sg * (rw / 4.0 + nx * tt / 2.0), cy_lid, rh / 2.0 + nz * tt / 2.0)
        b_lid.box(f"lid_roof{nm}", "pink_hot", c, (Lp, rd, tt), rot=(0.0, sg * math.degrees(a), 0.0), bevel=0.0014)
        c_fasc = (sg * (rw / 4.0 - nx * 0.0018), cy_lid, rh / 2.0 - nz * 0.0018)
        b_lid.box(f"lid_eave{nm}", "white_matte", c_fasc, (Lp * 0.985, rd * 0.975, 0.0022), rot=(0.0, sg * math.degrees(a), 0.0), bevel=0.0006)
    b_lid.box("lid_innerLining", "cardboard_pink", (0.0, cy_lid, 0.002), (w - 0.008, d - 0.008, 0.003), bevel=0.0008, uv="fit_top")
    b_lid.cyl2("lid_ridge", "pink_hot", (0.0, cy_lid - rd / 2.0, rh + 0.0012), (0.0, cy_lid + rd / 2.0, rh + 0.0012), 0.0072)
    rr = 0.048
    for s_g, gy in (("F", -rr), ("B", rr)):
        b_lid.tor(f"lid_grom{s_g}", "brass", (0.0, gy + cy_lid, rh + 0.0032), 0.0048, 0.0015, ms=14, ns=8)
    arc = [(0.0, -rr * math.cos(math.pi * i / 18), rr * 0.96 * math.sin(math.pi * i / 18)) for i in range(19)]
    b_lid.tube("lid_handle", "woven_cord_mint", (0.0, cy_lid, rh + 0.0032), arc, 0.0034, seg=10)
    # Wide soft matte-sheen white organza ribbon bow (Slide 26)
    b_lid.bow("lid_bow", "satin_bow_white", (0.0, cy_lid - d * 0.49, rh + 0.001), width=0.120, height=0.064, depth=0.036)

    # First tilt backward around hinge X by -58 deg, then yaw +8 deg and translate to box back hinge world point
    b_lid_tilted: List[T.MeshItem] = []
    _emit_subassembly(b_lid.items, b_lid_tilted, {}, coll, prefix="tilt_", rot_deg=(-58.0, 0.0, 0.0))
    hx_w = cx_o - (d / 2.0) * math.sin(yaw_rad)
    hy_w = cy_o + (d / 2.0) * math.cos(yaw_rad)
    _emit_subassembly(
        b_lid_tilted,
        dst_items,
        seen,
        coll,
        prefix="s1b_lid_",
        translate=(hx_w, hy_w, zo_top + h),
        rot_deg=(0.0, 0.0, 12.0),
    )


# ---------------------------------------------------------------------------
# Station 2: Size M Signature Pastry Tray & Ribbon Sleeve Box (Half-Slid Drawer)
# ---------------------------------------------------------------------------
def _build_station_02_size_m(dst_items: List[T.MeshItem], seen: Dict[str, int]) -> None:
    coll = "Pkg_02_SizeM_Pastry_Tray"
    b = _new_local_builder(coll)
    zb = _add_coaster(b, "m_pad", 0.0, -0.02, 0.0, 0.275, 0.340, 0.0055)

    # Couture rigid outer sleeve centered slightly toward rear (y_slv = +0.055)
    sw, sd, sh, st = 0.228, 0.175, 0.066, 0.0038
    y_slv = 0.055
    b.box("slv_bot", "pink_blush", (0.0, y_slv, zb + st / 2.0), (sw, sd, st), bevel=0.0012)
    b.box("slv_top", "packaging_couture_m", (0.0, y_slv, zb + sh - st / 2.0), (sw, sd, st), bevel=0.0014, uv="fit_front")
    for side, sg in (("L", -1.0), ("R", 1.0)):
        b.box(f"slv_wall{side}", "packaging_couture_m", (sg * (sw / 2.0 - st / 2.0), y_slv, zb + sh / 2.0), (st, sd, sh), bevel=0.0014, uv="fit_front")
    # Slide 27 Acid-Lime (#CEFF05) accent rim + Brass foil frame outlining open front sleeve aperture
    y_ap = y_slv - sd / 2.0
    b.box("slv_limeTrim", "lime", (0.0, y_slv - sd / 2.0 + 0.010, zb + sh + 0.0010), (sw + 0.001, 0.012, 0.0020), bevel=0.0004)
    b.box("slv_brassTop", "brass", (0.0, y_ap, zb + sh - 0.0015), (sw + 0.002, 0.004, 0.0035), bevel=0.0006)
    b.box("slv_brassBot", "brass", (0.0, y_ap, zb + 0.0015), (sw + 0.002, 0.004, 0.0035), bevel=0.0006)
    for side, sg in (("L", -1.0), ("R", 1.0)):
        b.box(f"slv_brass{side}", "brass", (sg * (sw / 2.0 - 0.0015), y_ap, zb + sh / 2.0), (0.0035, 0.004, sh), bevel=0.0006)

    # Off-center vertical silk ribbon strap + perched asymmetrical bow preserving cloud window & WISH emblem!
    rb = 0.0020
    x_rib = -sw * 0.38
    b.box("slv_ribTop", "mint_ribbon", (x_rib, y_slv, zb + sh + rb / 2.0), (0.016, sd + 0.004, rb), bevel=0.0006)
    b.box("slv_ribBot", "mint_ribbon", (x_rib, y_slv, zb + 0.0008), (0.016, sd + 0.004, 0.0014), bevel=0.0004)
    for fb, sy in (("F", -1.0), ("B", 1.0)):
        b.box(f"slv_ribEdge{fb}", "mint_ribbon", (x_rib, y_slv + sy * (sd / 2.0 + rb / 2.0), zb + sh / 2.0 + 0.0005), (0.016, rb, sh + 0.001), bevel=0.0006)
    b.bow("slv_bow", "mint_ribbon", (x_rib, y_slv - sd * 0.14, zb + sh + rb + 0.004), width=0.072, height=0.038, depth=0.024)
    for side, sg in (("L", -1.0), ("R", 1.0)):
        tail = [(sg * 0.003, 0.0, 0.0), (sg * 0.016, -0.016, -0.001), (sg * 0.028, -0.036, -0.002)]
        b.tube(f"slv_tail{side}", "mint_ribbon", (x_rib, y_slv - sd * 0.14, zb + sh + rb + 0.001), tail, 0.0022, seg=8)

    # Half-slid inner pastry drawer pulled forward by 12.5cm to y_drw = -0.068
    dw, dd, dh, dwt = 0.216, 0.165, 0.056, 0.0034
    y_drw = -0.068
    z_tray = _add_cardboard_cavity(
        b,
        "drw_box",
        0.0,
        y_drw,
        zb + st + 0.0006,
        dw,
        dd,
        dh,
        dwt,
        "pink_soft",
        "white_matte",
        open_front=False,
    )
    # Front drawer brass pull ring grommet & mint satin ribbon pull tab
    yf_drw = y_drw - dd / 2.0
    b.box("drw_pullPlaque", "brass", (0.0, yf_drw - 0.001, zb + st + dh * 0.52), (0.036, 0.002, 0.014), bevel=0.0005)
    b.tor("drw_grom", "brass", (0.0, yf_drw - 0.0025, zb + st + dh * 0.52), 0.0042, 0.0012, rot=(90.0, 0.0, 0.0), ms=12, ns=8)
    pull_pts = [(0.0, 0.0, 0.0), (0.0, -0.018, -0.006), (0.0, -0.024, -0.016), (0.0, -0.014, -0.021), (0.0, -0.002, -0.003)]
    b.tube("drw_pullRibbon", "mint_ribbon", (0.0, yf_drw - 0.003, zb + st + dh * 0.52), pull_pts, 0.0022, seg=8)

    # Compartment paper divider strips creating 3 neat wells in the front half of the drawer
    for dx in (-0.034, 0.034):
        b.box(f"drw_div_{int(dx*1000)}", "white_matte", (dx, y_drw - 0.022, z_tray + 0.011), (0.0020, 0.102, 0.022), bevel=0.0004)

    # Base subassembly emission at center (-0.18, -0.05, 0.0), yaw +5 deg
    cx_m, cy_m, yaw_m = -0.18, -0.05, 5.0
    _emit_subassembly(b.items, dst_items, seen, coll, prefix="s2_", translate=(cx_m, cy_m, 0.0), rot_deg=(0.0, 0.0, yaw_m))

    # 3 Sculpted Pastries nestled cleanly inside the exposed front half of the drawer!
    slots = [
        ("tartBerry", -0.068, -0.088, 0.56, lambda bb: P.tart(bb, "m_tb", P.Grp((0, 0, 0), (0, 0, 0)), 0.0, 0.0, "berry")),
        ("cinnRoll", 0.0, -0.092, 0.58, lambda bb: P.cinnamon_roll(bb, "m_cr", P.Grp((0, 0, 0), (0, 0, 0)), 0.0, 0.0)),
        ("tartUbe", 0.068, -0.088, 0.56, lambda bb: P.tart(bb, "m_tu", P.Grp((0, 0, 0), (0, 0, 0)), 0.0, 0.0, "ube")),
    ]
    yaw_r = math.radians(yaw_m)
    cy_cos, sy_sin = math.cos(yaw_r), math.sin(yaw_r)
    for tag_p, lx, ly, sc_p, fn_p in slots:
        bp = _new_local_builder(coll)
        z_doily = bp.lace_doily(f"{tag_p}_doily", 0.0, 0.0, 0.0, 0.048, scallops=22, depth=0.0008, embossed=False)
        bp_inner = _new_local_builder(coll)
        fn_p(bp_inner)
        # Keep pastry flush on top of doily
        _emit_subassembly(bp_inner.items, bp.items, {}, coll, prefix="", translate=(0.0, 0.0, z_doily))
        wx = cx_m + lx * cy_cos - ly * sy_sin
        wy = cy_m + lx * sy_sin + ly * cy_cos
        _emit_subassembly(
            bp.items,
            dst_items,
            seen,
            coll,
            prefix=f"s2_{tag_p}_",
            scale=sc_p,
            translate=(wx, wy, z_tray),
            rot_deg=(0.0, 0.0, yaw_m),
        )


# ---------------------------------------------------------------------------
# Station 3: Size S Petite Window Gift Box (tux_cat10 mini cat cake inside)
# ---------------------------------------------------------------------------
def _build_station_03_size_s(dst_items: List[T.MeshItem], seen: Dict[str, int]) -> None:
    coll = "Pkg_03_SizeS_Window_Box"
    b = _new_local_builder(coll)
    zb = _add_coaster(b, "s_pad", 0.0, 0.0, 0.0, 0.195, 0.170, 0.0055)

    w, d, h = 0.155, 0.130, 0.106
    wt = 0.0038
    b.box("s_floor", "lime", (0.0, 0.0, zb + wt / 2.0), (w - 0.001, d - 0.001, wt), bevel=0.0008)
    b.box("s_liner", "box_house_s_interior", (0.0, 0.0, zb + wt + 0.0010), (w - 2.3 * wt, d - 2.3 * wt, 0.0020), bevel=0.0005, uv="fit_top")
    b.box("s_back", "box_house_blue", (0.0, d / 2.0 - wt / 2.0, zb + h / 2.0), (w, wt, h), bevel=0.0018, uv="fit_front")
    b.box("s_backLiner", "box_house_s_interior", (0.0, d / 2.0 - wt - 0.0010, zb + h / 2.0), (w - 2.4 * wt, 0.0018, h - 2.0 * wt), bevel=0.0004, uv="fit_front")
    for side, sg in (("L", -1.0), ("R", 1.0)):
        b.box(f"s_wall{side}", "box_house_blue", (sg * (w / 2.0 - wt / 2.0), wt / 2.0, zb + h / 2.0), (wt, d - wt, h), bevel=0.0018, uv="fit_front")

    # Wide pierced arched petite window revealing sculpted tux_cat10 clearly inside
    ww, wh, zw_rel = 0.086, 0.072, 0.016
    outer_pts = [(-w / 2.0, 0.0), (w / 2.0, 0.0), (w / 2.0, h), (-w / 2.0, h)]
    arch_hole = [(px, py + zw_rel) for px, py in P.arch_window_pts(ww, wh, n=14)]
    b.poly_holes("s_front", "box_house_blue", outer_pts, [arch_hole], wt, (0.0, -d / 2.0 + wt / 2.0, zb), rot=(90.0, 0.0, 0.0), uv="fit_front", smooth=False)
    frame_out = P.arch_window_pts(ww + 0.009, wh + 0.007, n=14)
    frame_in = [(px, py + 0.0025) for px, py in P.arch_window_pts(ww, wh, n=14)]
    b.poly_holes("s_winFrame", "white_matte", frame_out, [frame_in], 0.0028, (0.0, -d / 2.0 - 0.0006, zb + zw_rel - 0.0025), rot=(90.0, 0.0, 0.0), smooth=False)
    b.poly("s_winGlass", "pet_window_frosted", P.arch_window_pts(ww + 0.002, wh + 0.001, n=14), 0.0005, (0.0, -d / 2.0 + wt * 0.72, zb + zw_rel), rot=(90.0, 0.0, 0.0))
    b.box("s_winSill", "pink_hot", (0.0, -d / 2.0 - 0.0016, zb + zw_rel - 0.0012), (ww + 0.014, 0.0056, 0.0040), bevel=0.0012)

    # Pitched cyan roof + fascia eaves + brass gable star seal + grommets + carry loop + bow
    rh = 0.36 * w
    ov = 0.010
    rw, rd = w + 2 * ov, d + 2 * ov
    b.poly("s_gable", "cyan_pale", [(-w / 2.0, 0.0), (w / 2.0, 0.0), (0.0, rh)], d * 0.990, (0.0, 0.0, zb + h), rot=(90.0, 0.0, 0.0), uv="box")
    b.star("s_gableStar", "pink_hot", (0.0, -d * 0.496, zb + h + rh * 0.42), 0.0085, 0.0038, 0.0018, rot=(90.0, 0.0, 0.0))
    a = math.atan2(rh, rw / 2.0)
    Lp = math.hypot(rw / 2.0, rh) + 0.004
    tt = 0.0042
    for sg, nm in ((-1, "L"), (1, "R")):
        nx, nz = math.sin(a), math.cos(a)
        c = (sg * (rw / 4.0 + nx * tt / 2.0), 0.0, zb + h + rh / 2.0 + nz * tt / 2.0)
        b.box(f"s_roof{nm}", "cyan", c, (Lp, rd, tt), rot=(0.0, sg * math.degrees(a), 0.0), bevel=0.0012)
        c_f = (sg * (rw / 4.0 - nx * 0.0016), 0.0, zb + h + rh / 2.0 - nz * 0.0016)
        b.box(f"s_eave{nm}", "white_matte", c_f, (Lp * 0.985, rd * 0.975, 0.0020), rot=(0.0, sg * math.degrees(a), 0.0), bevel=0.0005)
    ridge = zb + h + rh
    b.cyl2("s_ridge", "cyan", (0.0, -rd / 2.0, ridge + 0.0012), (0.0, rd / 2.0, ridge + 0.0012), 0.0058)
    rr = 0.036
    for s_g, gy in (("F", -rr), ("B", rr)):
        b.tor(f"s_grom{s_g}", "brass", (0.0, gy, ridge + 0.0030), 0.0040, 0.0012, ms=12, ns=8)
    arc = [(0.0, -rr * math.cos(math.pi * i / 16), rr * 0.96 * math.sin(math.pi * i / 16)) for i in range(17)]
    b.tube("s_handle", "pink_soft", (0.0, 0.0, ridge + 0.0030), arc, 0.0026, seg=8)
    b.bow("s_bow", "pink_soft", (0.0, -d * 0.495, ridge + 0.001), width=0.076, height=0.042, depth=0.026)
    b.box("s_topGlow", "emissive_warm", (0.0, -0.015, zb + h - 0.004), (ww * 0.90, 0.016, 0.0028), bevel=0.0005)

    cx_s, cy_s, yaw_s = 0.14, 0.04, -7.0
    _emit_subassembly(b.items, dst_items, seen, coll, prefix="s3_", translate=(cx_s, cy_s, 0.0), rot_deg=(0.0, 0.0, yaw_s))

    # Full sculpted tux_cat10 cake scaled at 0.56 sitting visibly inside Size S Window Box!
    b_tux = _new_local_builder(coll)
    P.tux_cat10(b_tux, "s_tux", 0.0, 0.0, 0.0)
    z_in = zb + wt + 0.0020
    _emit_subassembly(
        b_tux.items,
        dst_items,
        seen,
        coll,
        prefix="s3_tux_",
        scale=0.56,
        translate=(cx_s, cy_s, z_in),
        rot_deg=(0.0, 0.0, yaw_s),
    )


# ---------------------------------------------------------------------------
# Station 4: Size XS Standing Boutique Gift Bag
# ---------------------------------------------------------------------------
def _build_station_04_size_xs(dst_items: List[T.MeshItem], seen: Dict[str, int]) -> None:
    coll = "Pkg_04_SizeXS_Gift_Bag"
    b = _new_local_builder(coll)
    zb = _add_coaster(b, "xs_pad", 0.0, 0.0, 0.0, 0.165, 0.105, 0.005)
    bw, bd, bh = 0.135, 0.070, 0.215
    P.gift_bag(
        b,
        "xs_bag",
        0.0,
        0.0,
        zb,
        w=bw,
        d=bd,
        h=bh,
        mat="packaging_bag_xs",
        star_mat="brass",
        window=True,
        ribbon_mat="mint_ribbon",
    )
    _emit_subassembly(b.items, dst_items, seen, coll, prefix="s4_", translate=(0.42, 0.21, Z_REAR), rot_deg=(0.0, 0.0, 10.0))


# ---------------------------------------------------------------------------
# Station 5: Embossed Star-Handle Chrome Spoon on Blush Velvet Keepsake Pouch
# ---------------------------------------------------------------------------
def _build_station_05_spoon_sleeve(dst_items: List[T.MeshItem], seen: Dict[str, int]) -> None:
    coll = "Pkg_05_Spoon_Velvet_Sleeve"
    b = _new_local_builder(coll)
    zb = _add_coaster(b, "spn_pad", 0.0, 0.0, 0.0, 0.175, 0.230, 0.0055)

    # Closed Gathered Pleated Velvet Drawstring Keepsake Pouch (single continuous sculpted sachet silhouette!)
    # Lathe profile along Z (mapped to -Y by rot=(90,0,0), squashed vertically via scale=(1.0, 0.30, 1.0))
    px_p = 0.024
    r_belly = 0.042
    z_squash = 0.30
    z_pouch_mid = zb + r_belly * z_squash
    pouch_prof = [
        (0.000, 0.000),
        (0.020, 0.002),
        (0.035, 0.010),
        (0.040, 0.026),
        (0.042, 0.050),
        (0.039, 0.074),
        (0.030, 0.092),
        (0.016, 0.104),  # cinched drawstring neck
        (0.022, 0.116),
        (0.026, 0.128),  # flared pleated ruffle mouth
        (0.022, 0.130),
        (0.014, 0.106),  # closed tucked velvet interior fold
        (0.000, 0.104),
    ]
    b.add(
        "vel_pouchBody",
        "lathe",
        "velvet_pouch",
        (px_p, 0.068, z_pouch_mid),
        rot=(90.0, 0.0, 0.0),
        scale=(1.0, z_squash, 1.0),
        params={"profile": pouch_prof, "segments": 48, "flute_count": 10, "flute_amp": 0.032},
        uv="box",
        smooth=True,
    )
    # Cinched satin drawstring cord wrap + two soft natural curved cord tails with brass aglets
    y_neck = 0.068 - 0.104
    b.tor("vel_collarCinch", "pink_soft", (px_p, y_neck, z_pouch_mid), 0.0175, 0.0020, rot=(90.0, 0.0, 0.0), sc=(1.0, 0.44, 1.0), ms=28, ns=8)
    for side, sg, bend in (("L", -1.0, 0.010), ("R", 1.0, -0.006)):
        raw_c = [
            (px_p + sg * 0.004, y_neck, z_pouch_mid + 0.006),
            (px_p + sg * 0.016, y_neck - 0.014, zb + 0.006),
            (px_p + sg * 0.026 + bend * 0.4, y_neck - 0.034, zb + 0.002),
            (px_p + sg * 0.014 + bend, y_neck - 0.052, zb + 0.002),
            (px_p + sg * 0.024 + bend * 0.5, y_neck - 0.066, zb + 0.002),
        ]
        cord_pts = list(raw_c)
        for _ in range(2):
            sm = [cord_pts[0]]
            for ci in range(len(cord_pts) - 1):
                a, c = cord_pts[ci], cord_pts[ci + 1]
                sm.append(tuple(0.75 * a[k] + 0.25 * c[k] for k in range(3)))
                sm.append(tuple(0.25 * a[k] + 0.75 * c[k] for k in range(3)))
            sm.append(cord_pts[-1])
            cord_pts = sm
        b.tube(f"vel_drawCord{side}", "woven_cord_pink", (0.0, 0.0, 0.0), cord_pts, 0.0014, seg=10)
        b.sph(f"vel_aglet{side}", "brass", cord_pts[-1], 0.0020, seg=10, rings=6)

    # Embossed Gold WISH Wax Seal seated cleanly atop velvet belly (zero floating!)
    y_seal = 0.068 - 0.044
    z_belly_top = z_pouch_mid + r_belly * z_squash
    b.cyl("seal_disc", "brass", px_p, y_seal, z_belly_top - 0.0004, 0.0016, 0.0110, seg=28)
    b.ring_band("seal_rim", "brass_aged", (px_p, y_seal, z_belly_top - 0.0004), 0.0082, 0.0109, 0.0014, 0.0022, seg=28)
    b.star("seal_star", "brass", (px_p, y_seal, z_belly_top + 0.0014), 0.0062, 0.0029, 0.0012)

    # Full Sculpted 304 Mirror Chrome Star Spoon resting clearly beside the closed velvet pouch (100% unobstructed!)
    g_spn = P.Grp((-0.044, -0.068, zb + 0.0012), (0.0, -90.0, -94.0))
    P.star_spoon(b, "hero_spoon", "chrome", g_spn, s=1.10)

    _emit_subassembly(b.items, dst_items, seen, coll, prefix="s5_", translate=(0.44, -0.20, 0.0), rot_deg=(0.0, 0.0, -16.0))


# ---------------------------------------------------------------------------
# Station 6: Couture Presentation Folder A4 + Wax-Sealed DL Envelope + Acrylic Card Stand
# ---------------------------------------------------------------------------
def _build_station_06_stationery(dst_items: List[T.MeshItem], seen: Dict[str, int]) -> None:
    coll = "Pkg_06_Stationery_Folder_Card"

    # 6A) Couture Presentation Folder A4 tilted gracefully on weighted brass easel on rear tier
    b_fol = _new_local_builder(coll)
    zf = _add_coaster(b_fol, "fol_easel", 0.0, 0.0, 0.0, 0.235, 0.115, 0.0055, mat="white_ceramic", rim_mat="brass")
    b_fol.box("fol_lip", "brass", (0.0, -0.044, zf + 0.006), (0.215, 0.012, 0.012), bevel=0.0012)
    b_fol.box("fol_prop", "brass", (0.0, 0.030, zf + 0.055), (0.120, 0.006, 0.110), rot=(-12.0, 0.0, 0.0), bevel=0.0010)

    # Tilted A4 portfolio built in local upright plane (rotated backward -18 deg about bottom contact edge)
    b_a4 = _new_local_builder(coll)
    fw, fh, ft = 0.195, 0.265, 0.0055
    b_a4.box("a4_back", "cyan", (0.0, 0.004, fh / 2.0), (fw, ft, fh), bevel=0.0016)
    b_a4.box("a4_sheet0", "white_matte", (0.004, 0.0, fh / 2.0 + 0.006), (fw - 0.014, 0.0025, fh - 0.014), bevel=0.0005)
    b_a4.box("a4_front", "packaging_folder_a4", (0.0, -0.0045, fh / 2.0), (fw, ft, fh), bevel=0.0016, uv="fit_front")
    b_a4.box("a4_spine", "pink_hot", (-fw / 2.0 + 0.004, 0.0, fh / 2.0), (0.010, 0.015, fh + 0.001), bevel=0.0015)
    # Embossed WISH brass corner caps + star seal & elastic satin clasp strap
    for sx, sy_z in ((-fw / 2.0 + 0.009, 0.009), (fw / 2.0 - 0.009, 0.009), (-fw / 2.0 + 0.009, fh - 0.009), (fw / 2.0 - 0.009, fh - 0.009)):
        b_a4.box(f"a4_cor_{int(sx*1000)}_{int(sy_z*1000)}", "brass", (sx, -0.005, sy_z), (0.018, 0.009, 0.018), bevel=0.0008)
    b_a4.box("a4_strap", "mint_ribbon", (fw / 2.0 - 0.022, 0.0, fh / 2.0), (0.008, 0.017, fh + 0.004), bevel=0.0008)
    b_a4.star("a4_sealStar", "brass", (fw * 0.28, -0.008, fh * 0.14), 0.012, 0.0056, 0.0018, rot=(90.0, 0.0, 0.0))

    b_a4_tilted: List[T.MeshItem] = []
    _emit_subassembly(b_a4.items, b_a4_tilted, {}, coll, prefix="", rot_deg=(-18.0, 0.0, 0.0), translate=(0.0, -0.032, zf + 0.002))
    _emit_subassembly(b_a4_tilted + b_fol.items, dst_items, seen, coll, prefix="s6a_", translate=(0.82, 0.23, Z_REAR), rot_deg=(0.0, 0.0, -14.0))

    # 6B) Wax-Sealed DL Gift Envelope (Slide 23 Pink/Cyan Scalloped Dollhouse Envelope)
    b_env = _new_local_builder(coll)
    ze = _add_coaster(b_env, "env_pad", 0.0, 0.0, 0.0, 0.230, 0.130, 0.005)
    ew, ed, eh = 0.205, 0.105, 0.0065
    b_env.box("env_body", "packaging_envelope_dl", (0.0, 0.0, ze + eh / 2.0), (ew, ed, eh), bevel=0.0015, uv="fit_top")
    b_env.box("env_cardPeek", "lime", (0.004, 0.005, ze + eh * 0.55), (ew - 0.014, ed - 0.006, 0.002), bevel=0.0006)
    b_env.poly(
        "env_flap",
        "cyan",
        [(-ew * 0.48, ed * 0.48), (ew * 0.48, ed * 0.48), (0.0, -ed * 0.10)],
        0.0022,
        (0.0, 0.0, ze + eh + 0.0011),
        smooth=False,
    )
    # 3D scalloped hot-pink berry wax seal + raised brass star impression on flap point
    wx_s, wy_s, wz_s = 0.0, -ed * 0.08, ze + eh + 0.0022
    b_env.fdome("env_waxPuddle", "pink_hot", (wx_s, wy_s, wz_s), 0.0155, 0.0042, flutes=10, amp=0.09, twist=12.0, seg=24, rings=6)
    b_env.ring_band("env_waxRim", "pink_deep", (wx_s, wy_s, wz_s), 0.0102, 0.0130, 0.0018, 0.0034, seg=24)
    b_env.star("env_waxStar", "brass", (wx_s, wy_s, wz_s + 0.0036), 0.0078, 0.0036, 0.0016)
    _emit_subassembly(b_env.items, dst_items, seen, coll, prefix="s6b_", translate=(0.79, -0.09, 0.0), rot_deg=(0.0, 0.0, -17.0))

    # 6C) Acrylic Card Stand + Tilted WISH VIP Card
    b_crd = _new_local_builder(coll)
    b_crd.box("crd_brassFoot", "brass", (0.0, 0.0, 0.0015), (0.106, 0.044, 0.003), bevel=0.0008)
    b_crd.box("crd_acrylic", "glass_clear", (0.0, 0.0, 0.0120), (0.102, 0.040, 0.018), bevel=0.0022)
    b_crd.box("crd_slotGlow", "cyan_pale", (0.0, 0.0, 0.0195), (0.094, 0.005, 0.004), bevel=0.0004)
    b_crd.box("crd_vipCard", "card_loyalty", (0.0, 0.004, 0.044), (0.088, 0.0022, 0.056), rot=(-16.0, 0.0, 0.0), bevel=0.0012, uv="fit_front")
    _emit_subassembly(b_crd.items, dst_items, seen, coll, prefix="s6c_", translate=(0.70, -0.26, 0.0), rot_deg=(0.0, 0.0, 12.0))


# ---------------------------------------------------------------------------
# Studio Lighting & Macro Cameras
# ---------------------------------------------------------------------------
def _build_studio_lights_and_cameras() -> Tuple[List[T.LightSpec], List[T.CameraSpec]]:
    lights = [
        T.LightSpec("Key_Studio_Left", "AREA", loc=(-1.35, -1.65, 1.65), target=(0.0, 0.02, 0.12), hex_color="#FFF7EE", energy=240.0, size=1.80),
        T.LightSpec("Fill_Soft_Right", "AREA", loc=(1.55, -1.45, 1.25), target=(0.0, 0.02, 0.12), hex_color="#EDF7FF", energy=140.0, size=1.90),
        T.LightSpec("Rim_Crown_Back", "AREA", loc=(0.0, 1.75, 1.45), target=(0.0, 0.04, 0.14), hex_color="#FFF8EC", energy=165.0, size=2.10),
        T.LightSpec("Accent_OpenL_Glow", "POINT", loc=(-0.62, -0.22, 0.45), target=(-0.64, -0.14, 0.08), hex_color="#FFF5E6", energy=14.0, size=0.22),
        T.LightSpec("Spec_Chrome_Spoon", "AREA", loc=(0.64, -0.85, 0.82), target=(0.44, -0.20, 0.02), hex_color="#FFFFFF", energy=48.0, size=0.35),
    ]
    cameras = [
        T.CameraSpec("Cam_Pkg_Hero_3Quarter", loc=(0.0, -1.48, 0.56), target=(0.02, 0.02, 0.10), lens_mm=50.0, fov_deg=39.6),
        T.CameraSpec("Cam_Pkg_Front_Lineup", loc=(0.0, -1.82, 0.28), target=(0.02, 0.04, 0.11), lens_mm=52.0, fov_deg=38.2),
        T.CameraSpec("Cam_Pkg_Top_Editorial", loc=(0.0, -0.42, 1.48), target=(0.02, 0.02, 0.04), lens_mm=45.0, fov_deg=43.6),
        T.CameraSpec("Cam_Pkg_Macro_Spoon_M", loc=(0.14, -0.78, 0.34), target=(0.14, -0.12, 0.06), lens_mm=65.0, fov_deg=31.0),
        T.CameraSpec("Cam_Pkg_Macro_House_S", loc=(-0.38, -0.72, 0.28), target=(-0.58, -0.06, 0.10), lens_mm=62.0, fov_deg=32.4),
        # Dedicated Solo Hero Studio Shots for Website & Packaging Spreads!
        T.CameraSpec("Cam_Pkg_Solo_SizeL", loc=(-0.68, -0.82, 0.32), target=(-0.68, 0.02, 0.10), lens_mm=58.0, fov_deg=33.0),
        T.CameraSpec("Cam_Pkg_Solo_SizeM", loc=(-0.18, -0.76, 0.28), target=(-0.22, -0.02, 0.06), lens_mm=62.0, fov_deg=30.0),
        T.CameraSpec("Cam_Pkg_Solo_SizeS_XS", loc=(0.24, -0.76, 0.30), target=(0.25, 0.10, 0.11), lens_mm=58.0, fov_deg=32.0),
        T.CameraSpec("Cam_Pkg_Solo_StarSpoon", loc=(0.44, -0.66, 0.28), target=(0.44, -0.20, 0.025), lens_mm=72.0, fov_deg=26.0),
        T.CameraSpec("Cam_Pkg_Solo_Stationery", loc=(0.76, -0.76, 0.34), target=(0.76, 0.04, 0.11), lens_mm=58.0, fov_deg=32.0),
    ]
    return lights, cameras


def build_packaging_scene() -> WS.SceneAssembly:
    """Construct and validate the complete V3 WISH Packaging Studio SceneAssembly."""
    seen: Dict[str, int] = {}
    items: List[T.MeshItem] = []
    _build_plinth_studio(items, seen)
    _build_station_01_size_l(items, seen)
    _build_station_02_size_m(items, seen)
    _build_station_03_size_s(items, seen)
    _build_station_04_size_xs(items, seen)
    _build_station_05_spoon_sleeve(items, seen)
    _build_station_06_stationery(items, seen)

    lights, cameras = _build_studio_lights_and_cameras()
    materials = T.build_default_materials()
    scene = WS.SceneAssembly(
        items=items,
        materials=materials,
        lights=lights,
        cameras=cameras,
        collections=list(PACKAGING_COLLECTIONS),
        layout={"mode": "packaging_lineup_v3", "units": "meters", "plinth_z": Z_MAIN, "rear_z": Z_REAR},
        cutaway=False,
    )
    WS.validate_scene(scene)
    return scene


# ---------------------------------------------------------------------------
# Pure Python GLB Exporter & Blender bpy Entry Point
# ---------------------------------------------------------------------------
def export_packaging_glb(out_path: Optional[Path] = None) -> Dict[str, object]:
    """Build the packaging scene and export it to a universal GLB file."""
    target = Path(out_path) if out_path else DEFAULT_GLB_OUT
    target.parent.mkdir(parents=True, exist_ok=True)
    scene = build_packaging_scene()
    return GLB.export_glb(scene, target)


def build_blender_packaging_scene(
    *,
    samples: int = 96,
    engine: str = "CYCLES",
    render_camera: Optional[str] = None,
    render_out: Optional[str] = None,
    save_blend: Optional[str] = None,
    export_glb_path: Optional[str] = None,
) -> Dict[str, object]:
    """Assemble and optionally render the packaging studio scene inside Blender bpy."""
    if not HAS_BPY:
        raise RuntimeError("build_blender_packaging_scene requires Blender bpy runtime")

    scene_spec = build_packaging_scene()
    BH.clear_blender_scene()
    cols = BH.ensure_collections(bpy.context.scene, scene_spec.collections)
    mat_cache = {mname: BH.build_blender_material(mspec, TEXTURES_DIR) for mname, mspec in scene_spec.materials.items()}
    mesh_cache = {}
    for item in scene_spec.items:
        target_col = cols.get(item.collection) or bpy.context.scene.collection
        BH.create_mesh_object(item, mat_cache[item.material], target_col, mesh_cache)

    lc_col = cols.get("Pkg_Lights_Cameras") or bpy.context.scene.collection
    for lspec in scene_spec.lights:
        BH.create_light(lspec, lc_col)
    cam_objs = {cspec.name: BH.create_camera(cspec, lc_col) for cspec in scene_spec.cameras}

    BH.configure_world_and_render(scene_spec, engine=engine, samples=samples)
    if render_camera and render_camera in cam_objs:
        bpy.context.scene.camera = cam_objs[render_camera]
    elif "Cam_Pkg_Hero_3Quarter" in cam_objs:
        bpy.context.scene.camera = cam_objs["Cam_Pkg_Hero_3Quarter"]

    if save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(save_blend).resolve()))
    if render_out:
        bpy.context.scene.render.filepath = str(Path(render_out).resolve())
        bpy.ops.render.render(write_still=True)
    if export_glb_path:
        bpy.ops.export_scene.gltf(filepath=str(Path(export_glb_path).resolve()), export_format="GLB")

    return {"objects": len(scene_spec.items), "cameras": len(cam_objs), "lights": len(scene_spec.lights)}


def _parse_args(argv: Sequence[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Build WISH V3 Packaging Lineup GLB / Blender Scene")
    ap.add_argument("--out-glb", default=str(DEFAULT_GLB_OUT), help="Output GLB path")
    ap.add_argument("--samples", type=int, default=96)
    ap.add_argument("--engine", default="CYCLES")
    ap.add_argument("--camera", default="Cam_Pkg_Hero_3Quarter")
    ap.add_argument("--render", default=None)
    ap.add_argument("--save-blend", default=None)
    ap.add_argument("--export-glb", default=None)
    return ap.parse_args(list(argv))


def main(argv: Optional[Sequence[str]] = None) -> int:
    raw = argv if argv is not None else (sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:])
    args = _parse_args(raw)
    if HAS_BPY:
        info = build_blender_packaging_scene(
            samples=args.samples,
            engine=args.engine,
            render_camera=args.camera,
            render_out=args.render,
            save_blend=args.save_blend,
            export_glb_path=args.export_glb or args.out_glb,
        )
        print("Blender packaging scene built:", info)
        return 0
    report = export_packaging_glb(Path(args.out_glb))
    print("Exported packaging GLB:", report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
