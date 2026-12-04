"""
WISH Pastry 3D Storefront & Interior Architectural Specification (Blender Z-Up, Meters) — V2.

AAA Architectural Millwork & Paris–Gò Vấp Boutique Elevation matching
`scene_types.LAYOUT`, `scene_types.BRAND_HEX`, and `brand_vectors.BRAND_VECTORS`:
  - Full grounded European limestone plaza (`X in [-9..+9], Y in [-5.5..+10.5]`),
    modular chamfered granite street curb, asphalt road & drainage gutter,
    brass curb mosaic inlay `"WISH"`, and flanking cream limestone garden wing walls
    (with sunlit wrought-iron courtyard gate on the West side window).
  - Recessed Parisian vestibule (`Y=+0.28`) with mosaic terrazzo entry mat,
    honed Travertine Cream Ivory (`white_matte`) fluted architectural piers
    (`8` vertical 3D half-round flutes per pier face!), multi-tier beveled plinths,
    stepped capitals, and 3D fluted rose (`pink_rose_arch`) dado slats.
  - Forged charcoal-steel French double doors (left leaf open `+28°`) with
    3D sculpted brass 5-point star pulls and hanging interior `"OPEN"` brass plaque.
  - Corrugated `wave_sheet` canvas boutique awning (`14` waves) + aqua doorway canopy
    with scalloped valances and champagne brass spear-finial tension arms.
  - Triple-stepped cornice entablature framing `5:1` ivory porcelain signboard
    flanked by extruded 3D Bezier `BRAND_VECTORS` crests (`HOUSE_STAR_ICON`, `W_STAR_MARK`),
    powdery blush house-gable crown, standing-seam rose-berry slate roof,
    multi-ring Star Oculus, and travertine chimney with lathe rose chimney pots.
  - Interior 2m terrazzo brass expansion grid, oak baseboards, oak-brass dado cap
    over glossy aqua subway tiles, articulated open kitchen door revealing steel
    prep table + glowing bakery deck oven, architectural ceiling cove + 2 black-steel
    track rails carrying 8 swivel spotlights.
  - Behind-counter L-shaped oak shaker espresso bar (`Z_REAR_BAR_TOP = 0.90m`) with
    2-group pastel-pink & chrome La Marzocco espresso machine (6 stacked lathe cups,
    portafilters, steam wands, gauge) & burr grinder.
  - Precision refrigerated glass vitrine with rear perforated cold-air grille,
    lower staggered marble-brass risers, and 4 angled `12.0°` upper marble-brass risers.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

try:
    from brand_vectors import BRAND_VECTORS
    from scene_types import (
        LAYOUT,
        CameraSpec,
        LightSpec,
        MeshItem,
        Vec2,
        Vec3,
        box_at,
        cylinder_at,
        scalloped_band_points_2d,
        star_points_2d,
    )
except ImportError:
    from .brand_vectors import BRAND_VECTORS  # type: ignore
    from .scene_types import (  # type: ignore
        LAYOUT,
        CameraSpec,
        LightSpec,
        MeshItem,
        Vec2,
        Vec3,
        box_at,
        cylinder_at,
        scalloped_band_points_2d,
        star_points_2d,
    )

COL_ROOF = "00_Roof_Ceiling"
COL_EXT = "01_Exterior_Facade"
COL_SHELL = "02_Interior_Shell"
COL_COUNTER = "03_Counters_Display"
COL_CAFE = "06_Cafe_Seating_Decor"

# ---------------------------------------------------------------------------
# Published Architectural Interface Coordinates (for `wish_props_spec.py`)
# ---------------------------------------------------------------------------

Z_PLANTER_SOIL = 0.440

PLANTER_SPECS: Dict[str, Dict[str, float]] = {
    "L": {
        "x": -3.85,
        "y": -0.55,
        "z_soil": Z_PLANTER_SOIL,
        "soil_radius": 0.208,
        "rim_top_z": 0.460,
        "rim_outer_r": 0.275,
    },
    "R": {
        "x": 3.95,
        "y": -0.55,
        "z_soil": Z_PLANTER_SOIL,
        "soil_radius": 0.208,
        "rim_top_z": 0.460,
        "rim_outer_r": 0.275,
    },
}

REAR_BAR_SPECS: Dict[str, object] = {
    "z_top": LAYOUT["Z_REAR_BAR_TOP"],  # 0.900m
    "main_bounds": (-4.00, 1.65, 6.03, 6.78),
    "wing_bounds": (-4.00, -3.30, 4.85, 6.03),
    "espresso_bounds": (-3.40, -2.70, 6.12, 6.60),
    "espresso_warmer_z": 1.310,
    "grinder_pos": (-2.45, 6.36, 0.900),
    "free_main_zone": (-2.15, 1.55, 6.08, 6.68, 0.900),
    "free_wing_zone": (-3.95, -3.34, 4.90, 5.95, 0.900),
}

VITRINE_RISER_SPECS: Dict[str, object] = {
    "bot_center_pad": (-1.33, -0.97, 3.80, 4.16, 0.985),
    "bot_petite_rear": (-0.43, 0.16, 4.02, 4.29, 1.000),
    "upper_tilt_deg": 18.0,
    "upper_pivot_y": 4.116292,
    "upper_pivot_z": 1.294675,
    "upper_depth": 0.280,
    "upper_risers": [
        {"tag": "Rolls", "cx": -1.41, "width": 0.74, "x0": -1.78, "x1": -1.04},
        {"tag": "Tarts", "cx": -0.64, "width": 0.72, "x0": -1.00, "x1": -0.28},
        {"tag": "Croissants", "cx": -0.04, "width": 0.40, "x0": -0.24, "x1": 0.16},
        {"tag": "Cookies", "cx": 0.29, "width": 0.20, "x0": 0.19, "x1": 0.39},
    ],
}


# ---------------------------------------------------------------------------
# Geometry & Transform Helpers
# ---------------------------------------------------------------------------

def _ensure_ccw_and_clean(pts: Sequence[Vec2], eps: float = 1e-6) -> List[Vec2]:
    """Deduplicate consecutive vertices and enforce strict CCW winding."""
    cleaned: List[Vec2] = []
    for x, y in pts:
        if not cleaned or math.hypot(x - cleaned[-1][0], y - cleaned[-1][1]) > eps:
            cleaned.append((float(x), float(y)))
    if len(cleaned) >= 2 and math.hypot(cleaned[0][0] - cleaned[-1][0], cleaned[0][1] - cleaned[-1][1]) <= eps:
        cleaned.pop()
    if len(cleaned) < 3:
        return cleaned
    area2 = 0.0
    n = len(cleaned)
    for i in range(n):
        x1, y1 = cleaned[i]
        x2, y2 = cleaned[(i + 1) % n]
        area2 += x1 * y2 - x2 * y1
    if area2 < 0.0:
        cleaned.reverse()
    return cleaned


def _ensure_cw_and_clean(pts: Sequence[Vec2], eps: float = 1e-6) -> List[Vec2]:
    """Deduplicate consecutive vertices and enforce CW winding (for holes)."""
    ccw = _ensure_ccw_and_clean(pts, eps=eps)
    ccw.reverse()
    return ccw


def rounded_corners_rect_2d(
    width: float,
    depth: float,
    r_fl: float = 0.0,
    r_fr: float = 0.0,
    r_br: float = 0.0,
    r_bl: float = 0.0,
    segs: int = 6,
) -> List[Vec2]:
    """Return CCW 2D polygon centered at (0,0) with independent corner radii."""
    hw = width * 0.5
    hd = depth * 0.5
    max_r = min(hw * 0.95, hd * 0.95)
    corners = [
        (-hw, -hd, min(r_fl, max_r), math.pi, 1.5 * math.pi, +1.0, +1.0),
        (+hw, -hd, min(r_fr, max_r), 1.5 * math.pi, 2.0 * math.pi, -1.0, +1.0),
        (+hw, +hd, min(r_br, max_r), 0.0, 0.5 * math.pi, -1.0, -1.0),
        (-hw, +hd, min(r_bl, max_r), 0.5 * math.pi, math.pi, +1.0, -1.0),
    ]
    pts: List[Vec2] = []
    for vx, vy, r, a0, a1, sx, sy in corners:
        if r <= 1e-5:
            pts.append((vx, vy))
        else:
            cx = vx + sx * r
            cy = vy + sy * r
            for k in range(segs + 1):
                ang = a0 + (a1 - a0) * (k / segs)
                pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return _ensure_ccw_and_clean(pts)


def bevel_box_at(
    name: str,
    collection: str,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    material: str,
    *,
    bevel: float = 0.005,
    rot_deg: Vec3 = (0.0, 0.0, 0.0),
    uv_mode: str = "box",
    uv_scale: Vec2 = (1.0, 1.0),
    cutaway_hide: bool = False,
) -> MeshItem:
    """Create a 26-face chamfered architectural block via `box_at(..., bevel=...)`."""
    return box_at(
        name,
        collection,
        x0,
        x1,
        y0,
        y1,
        z0,
        z1,
        material,
        bevel=bevel,
        rot_deg=rot_deg,
        uv_mode=uv_mode,
        uv_scale=uv_scale,
        cutaway_hide=cutaway_hide,
    )


def cylinder_oriented(
    name: str,
    collection: str,
    center: Vec3,
    height: float,
    radius: float,
    material: str,
    *,
    rot_deg: Vec3 = (0.0, 0.0, 0.0),
    radius_top: float | None = None,
    segments: int = 24,
    cutaway_hide: bool = False,
    smooth: bool = True,
) -> MeshItem:
    """Create a cylinder centered at `center` with arbitrary Euler XYZ orientation."""
    return MeshItem(
        name=name,
        collection=collection,
        kind="cylinder",
        material=material,
        loc=center,
        rot_deg=rot_deg,
        params={
            "radius": radius,
            "radius_top": radius if radius_top is None else radius_top,
            "height": height,
            "segments": segments,
        },
        cutaway_hide=cutaway_hide,
        smooth=smooth,
    )


def lathe_at(
    name: str,
    collection: str,
    cx: float,
    cy: float,
    z_base: float,
    profile: Sequence[Vec2],
    material: str,
    *,
    segments: int = 36,
    flute_count: int = 0,
    flute_amp: float = 0.0,
    rot_deg: Vec3 = (0.0, 0.0, 0.0),
    uv_mode: str = "box",
    uv_scale: Vec2 = (1.0, 1.0),
    cutaway_hide: bool = False,
    smooth: bool = True,
) -> MeshItem:
    """Create a revolved `lathe` profile around local +Z starting at `z_base`."""
    return MeshItem(
        name=name,
        collection=collection,
        kind="lathe",
        material=material,
        loc=(cx, cy, z_base),
        rot_deg=rot_deg,
        params={
            "profile": [(float(r), float(z)) for r, z in profile],
            "segments": int(segments),
            "flute_count": int(flute_count),
            "flute_amp": float(flute_amp),
        },
        uv_mode=uv_mode,
        uv_scale=uv_scale,
        cutaway_hide=cutaway_hide,
        smooth=smooth,
    )


def prism_z_at(
    name: str,
    collection: str,
    cx: float,
    cy: float,
    z_bot: float,
    z_top: float,
    points_2d: Sequence[Vec2],
    material: str,
    *,
    holes: Optional[Sequence[Sequence[Vec2]]] = None,
    rot_deg: Vec3 = (0.0, 0.0, 0.0),
    uv_mode: str = "box",
    uv_scale: Vec2 = (1.0, 1.0),
    cutaway_hide: bool = False,
    smooth: bool = False,
) -> MeshItem:
    """Extrude a 2D polygon (with optional holes) along Z from z_bot to z_top."""
    pts = _ensure_ccw_and_clean(points_2d)
    depth = abs(z_top - z_bot)
    params: Dict[str, object] = {"depth": depth}
    if holes:
        params["outer"] = pts
        params["holes"] = [_ensure_cw_and_clean(h) for h in holes if len(h) >= 3]
    else:
        params["points"] = pts
    return MeshItem(
        name=name,
        collection=collection,
        kind="prism_poly",
        material=material,
        loc=(cx, cy, (z_bot + z_top) * 0.5),
        rot_deg=rot_deg,
        params=params,
        uv_mode=uv_mode,
        uv_scale=uv_scale,
        cutaway_hide=cutaway_hide,
        smooth=smooth,
    )


def prism_front_y_at(
    name: str,
    collection: str,
    cx: float,
    y_front: float,
    y_back: float,
    cz: float,
    points_xz: Sequence[Vec2],
    material: str,
    *,
    holes: Optional[Sequence[Sequence[Vec2]]] = None,
    yaw_deg: float = 0.0,
    uv_mode: str = "box",
    uv_scale: Vec2 = (1.0, 1.0),
    cutaway_hide: bool = False,
    smooth: bool = False,
) -> MeshItem:
    """Extrude a 2D profile (x_rel, z_rel) along Y from y_front to y_back."""
    pts = _ensure_ccw_and_clean(points_xz)
    depth = abs(y_back - y_front)
    params: Dict[str, object] = {"depth": depth}
    if holes:
        params["outer"] = pts
        params["holes"] = [_ensure_cw_and_clean(h) for h in holes if len(h) >= 3]
    else:
        params["points"] = pts
    return MeshItem(
        name=name,
        collection=collection,
        kind="prism_poly",
        material=material,
        loc=(cx, (y_front + y_back) * 0.5, cz),
        rot_deg=(90.0, 0.0, yaw_deg),
        params=params,
        uv_mode=uv_mode,
        uv_scale=uv_scale,
        cutaway_hide=cutaway_hide,
        smooth=smooth,
    )


def prism_side_x_at(
    name: str,
    collection: str,
    x0: float,
    x1: float,
    cy: float,
    cz: float,
    points_yz: Sequence[Vec2],
    material: str,
    *,
    uv_mode: str = "box",
    uv_scale: Vec2 = (1.0, 1.0),
    cutaway_hide: bool = False,
    smooth: bool = False,
) -> MeshItem:
    """Extrude a 2D profile (y_rel, z_rel) along X from x0 to x1 via Rz(90)*Rx(90)."""
    pts = _ensure_ccw_and_clean(points_yz)
    depth = abs(x1 - x0)
    return MeshItem(
        name=name,
        collection=collection,
        kind="prism_poly",
        material=material,
        loc=((x0 + x1) * 0.5, cy, cz),
        rot_deg=(90.0, 0.0, 90.0),
        params={"points": pts, "depth": depth},
        uv_mode=uv_mode,
        uv_scale=uv_scale,
        cutaway_hide=cutaway_hide,
        smooth=smooth,
    )


def brand_vector_shapes_front_y(
    prefix: str,
    collection: str,
    vector_key: str,
    cx: float,
    y_front: float,
    y_back: float,
    cz: float,
    scale_w: float,
    shape_materials: Sequence[str],
    *,
    yaw_deg: float = 0.0,
    cutaway_hide: bool = False,
) -> List[MeshItem]:
    """Emit extruded 3D Bezier vector shapes from `BRAND_VECTORS` facing `-Y`."""
    spec = BRAND_VECTORS[vector_key]
    items: List[MeshItem] = []
    for idx, shape in enumerate(spec["shapes"]):
        mat = shape_materials[idx % len(shape_materials)]
        outer = [(x * scale_w, y * scale_w) for x, y in shape["outer"]]
        holes = [[(x * scale_w, y * scale_w) for x, y in h] for h in shape.get("holes", [])]
        items.append(
            prism_front_y_at(
                f"{prefix}_Shape{idx}",
                collection,
                cx,
                y_front,
                y_back,
                cz,
                outer,
                mat,
                holes=holes if holes else None,
                yaw_deg=yaw_deg,
                cutaway_hide=cutaway_hide,
                smooth=False,
            )
        )
    return items


def brand_vector_shapes_flat_z(
    prefix: str,
    collection: str,
    vector_key: str,
    cx: float,
    cy: float,
    z_bot: float,
    z_top: float,
    scale_w: float,
    material: str,
) -> List[MeshItem]:
    """Emit extruded 3D Bezier vector shapes lying flat in XY (upward +Z)."""
    spec = BRAND_VECTORS[vector_key]
    items: List[MeshItem] = []
    for idx, shape in enumerate(spec["shapes"]):
        outer = [(x * scale_w, y * scale_w) for x, y in shape["outer"]]
        holes = [[(x * scale_w, y * scale_w) for x, y in h] for h in shape.get("holes", [])]
        items.append(
            prism_z_at(
                f"{prefix}_Shape{idx}",
                collection,
                cx,
                cy,
                z_bot,
                z_top,
                outer,
                material,
                holes=holes if holes else None,
                smooth=False,
            )
        )
    return items


def _rot2d(dx: float, dy: float, angle_deg: float) -> Vec2:
    """Rotate 2D offset (dx, dy) CCW by angle_deg."""
    rad = math.radians(angle_deg)
    c = math.cos(rad)
    s = math.sin(rad)
    return (dx * c - dy * s, dx * s + dy * c)


def _build_steel_grid_window(
    prefix: str,
    collection: str,
    plane: str,
    fixed_coord: float,
    u0: float,
    u1: float,
    z0: float,
    z1: float,
    cols: int,
    rows: int,
    *,
    frame_t: float = 0.045,
    mullion_t: float = 0.028,
    depth_t: float = 0.060,
    glass_t: float = 0.010,
    cutaway_hide: bool = False,
) -> List[MeshItem]:
    """Build a crisp forged-steel multi-bay grid window with chamfered outer casing & glazing."""
    items: List[MeshItem] = []
    span_u = u1 - u0
    span_z = z1 - z0
    half_d = depth_t * 0.5
    half_g = glass_t * 0.5

    def emit(
        tag: str,
        a0: float,
        a1: float,
        za: float,
        zb: float,
        thickness_half: float,
        mat: str,
        bevel: float = 0.0,
    ) -> None:
        if plane == "XZ":
            items.append(
                box_at(
                    f"{prefix}_{tag}",
                    collection,
                    a0,
                    a1,
                    fixed_coord - thickness_half,
                    fixed_coord + thickness_half,
                    za,
                    zb,
                    mat,
                    bevel=bevel,
                    cutaway_hide=cutaway_hide,
                )
            )
        else:
            items.append(
                box_at(
                    f"{prefix}_{tag}",
                    collection,
                    fixed_coord - thickness_half,
                    fixed_coord + thickness_half,
                    a0,
                    a1,
                    za,
                    zb,
                    mat,
                    bevel=bevel,
                    cutaway_hide=cutaway_hide,
                )
            )

    emit("Frame_Bot", u0, u1, z0, z0 + frame_t, half_d, "ink_steel", bevel=0.004)
    emit("Frame_Top", u0, u1, z1 - frame_t, z1, half_d, "ink_steel", bevel=0.004)
    emit("Frame_Left", u0, u0 + frame_t, z0 + frame_t, z1 - frame_t, half_d, "ink_steel", bevel=0.004)
    emit("Frame_Right", u1 - frame_t, u1, z0 + frame_t, z1 - frame_t, half_d, "ink_steel", bevel=0.004)

    for c in range(1, cols):
        uc = u0 + span_u * (c / cols)
        emit(
            f"Mullion_V{c}",
            uc - mullion_t * 0.5,
            uc + mullion_t * 0.5,
            z0 + frame_t,
            z1 - frame_t,
            half_d * 0.85,
            "ink_steel",
            bevel=0.003,
        )

    for r in range(1, rows):
        zr = z0 + span_z * (r / rows)
        emit(
            f"Transom_H{r}",
            u0 + frame_t,
            u1 - frame_t,
            zr - mullion_t * 0.5,
            zr + mullion_t * 0.5,
            half_d * 0.85,
            "ink_steel",
            bevel=0.003,
        )

    emit(
        "Glass",
        u0 + frame_t * 0.9,
        u1 - frame_t * 0.9,
        z0 + frame_t * 0.9,
        z1 - frame_t * 0.9,
        half_g,
        "glass_clear",
    )
    return items


# ---------------------------------------------------------------------------
# Sub-builders by Zone / Collection
# ---------------------------------------------------------------------------

def _build_ground_and_street() -> List[MeshItem]:
    """Full street plaza, modular granite curb, asphalt road, brass mosaic inlay, & wing walls."""
    items: List[MeshItem] = []

    sx0, sx1 = LAYOUT["SITE_X_MIN"], LAYOUT["SITE_X_MAX"]  # -9.00, +9.00
    sy0, sy1 = LAYOUT["SITE_Y_MIN"], LAYOUT["SITE_Y_MAX"]  # -5.50, +10.50
    z_street = LAYOUT["Z_STREET"]                          # 0.00
    z_floor = LAYOUT["Z_FLOOR"]                            # 0.08
    x_in_min, x_in_max = LAYOUT["INNER_X_MIN"], LAYOUT["INNER_X_MAX"]
    y_back = LAYOUT["STORE_Y_BACK"]

    # 1. Asphalt Road, Drainage Gutter & Modular Chamfered Granite Curb (Y=-5.50..-2.26)
    items.append(
        box_at(
            "Ground_Road_Asphalt",
            COL_EXT,
            sx0,
            sx1,
            sy0,
            -2.56,
            -0.16,
            -0.075,
            "road_asphalt",
            uv_mode="tile",
            uv_scale=(0.45, 0.45),
        )
    )
    items.append(
        bevel_box_at(
            "Ground_Road_Gutter",
            COL_EXT,
            sx0,
            sx1,
            -2.56,
            -2.40,
            -0.16,
            -0.062,
            "curb_granite",
            bevel=0.005,
        )
    )
    n_curb_blocks = 12
    curb_w = (sx1 - sx0) / n_curb_blocks
    for ci in range(n_curb_blocks):
        cx0 = sx0 + ci * curb_w + 0.002
        cx1 = sx0 + (ci + 1) * curb_w - 0.002
        items.append(
            bevel_box_at(
                f"Ground_Curb_Granite_{ci:02d}",
                COL_EXT,
                cx0,
                cx1,
                -2.40,
                -2.25,
                -0.16,
                0.024,
                "curb_granite",
                bevel=0.012,
            )
        )

    # 2. Full European Limestone Street Plaza Apron (Y=-2.25..+10.50)
    items.append(
        box_at(
            "Ground_Plaza_SubBase",
            COL_EXT,
            sx0,
            sx1,
            -2.25,
            sy1,
            -0.16,
            -0.025,
            "curb_granite",
        )
    )
    items.append(
        box_at(
            "Ground_Plaza_Limestone",
            COL_EXT,
            sx0,
            sx1,
            -2.25,
            sy1,
            -0.025,
            z_street,
            "plaster_grey",
            uv_mode="tile",
            uv_scale=(0.65, 0.65),
        )
    )
    # Chamfered stone sidewalk bands dividing street promenade cleanly
    for bidx, (bx0, bx1) in enumerate([(-8.98, -2.68), (-0.32, 8.98)]):
        items.append(
            bevel_box_at(
                f"Ground_Promenade_Band_{bidx}",
                COL_EXT,
                bx0,
                bx1,
                -2.24,
                -1.92,
                z_street,
                z_street + 0.003,
                "plaster_grey",
                bevel=0.002,
                uv_mode="tile",
                uv_scale=(0.65, 0.65),
            )
        )

    # 3. Brass Curb Mosaic Inlay Strip "WISH" (X=-2.55..-0.45, Y=-2.18..-1.86)
    items.append(
        bevel_box_at(
            "Ground_BrassMosaic_Mat",
            COL_EXT,
            -2.50,
            -0.50,
            -2.16,
            -1.88,
            z_street,
            z_street + 0.003,
            "terrazzo_polished",
            bevel=0.002,
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )
    inlay_w = 0.018
    items.append(bevel_box_at("Ground_BrassMosaic_FrameF", COL_EXT, -2.52, -0.48, -2.18, -2.16, z_street, z_street + 0.004, "brass", bevel=0.001))
    items.append(bevel_box_at("Ground_BrassMosaic_FrameB", COL_EXT, -2.52, -0.48, -1.88, -1.86, z_street, z_street + 0.004, "brass", bevel=0.001))
    items.append(bevel_box_at("Ground_BrassMosaic_FrameL", COL_EXT, -2.52, -2.50, -2.16, -1.88, z_street, z_street + 0.004, "brass", bevel=0.001))
    items.append(bevel_box_at("Ground_BrassMosaic_FrameR", COL_EXT, -0.50, -0.48, -2.16, -1.88, z_street, z_street + 0.004, "brass", bevel=0.001))
    items.extend(
        brand_vector_shapes_flat_z(
            "Ground_BrassMosaic_WISH",
            COL_EXT,
            "WISH_WORDMARK",
            -1.50,
            -2.02,
            z_street + 0.0025,
            z_street + 0.0048,
            0.54,
            "brass",
        )
    )

    # 4. Checkerboard Marble Patio Apron outside Vestibule (X=-2.65..-0.35, Y=-1.24..-0.25)
    apron_x0, apron_x1 = -2.65, -0.35
    apron_y0, apron_y1 = -1.24, -0.25
    cols, rows = 6, 3
    dx = (apron_x1 - apron_x0) / cols
    dy = (apron_y1 - apron_y0) / rows
    for ix in range(cols):
        for iy in range(rows):
            mat = "pink_blush" if (ix + iy) % 2 == 0 else "white_matte"
            items.append(
                bevel_box_at(
                    f"Ground_Patio_Tile_{ix}_{iy}",
                    COL_EXT,
                    apron_x0 + ix * dx + 0.002,
                    apron_x0 + (ix + 1) * dx - 0.002,
                    apron_y0 + iy * dy + 0.002,
                    apron_y0 + (iy + 1) * dy - 0.002,
                    z_street,
                    z_street + 0.007,
                    mat,
                    bevel=0.002,
                )
            )
    items.append(bevel_box_at("Ground_Patio_Edge_Front", COL_EXT, apron_x0 - 0.03, apron_x1 + 0.03, apron_y0 - 0.03, apron_y0, z_street, z_street + 0.009, "white_matte", bevel=0.002))
    items.append(bevel_box_at("Ground_Patio_Edge_Left", COL_EXT, apron_x0 - 0.03, apron_x0, apron_y0, apron_y1, z_street, z_street + 0.009, "white_matte", bevel=0.002))
    items.append(bevel_box_at("Ground_Patio_Edge_Right", COL_EXT, apron_x1, apron_x1 + 0.03, apron_y0, apron_y1, z_street, z_street + 0.009, "white_matte", bevel=0.002))

    # 5. Recessed Boutique Vestibule Step & Mosaic Terrazzo Entry Mat (X=-2.55..-0.45, Y=-0.25..+0.28)
    items.append(
        bevel_box_at(
            "Floor_Vestibule_StepRiser",
            COL_EXT,
            -2.55,
            -0.45,
            -0.25,
            0.28,
            z_street,
            0.076,
            "white_matte",
            bevel=0.006,
        )
    )
    items.append(
        box_at(
            "Floor_Vestibule_MosaicMat",
            COL_EXT,
            -2.55,
            -0.45,
            -0.25,
            0.28,
            0.076,
            z_floor,
            "terrazzo_polished",
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )
    items.append(box_at("Floor_Vestibule_Brass_F", COL_EXT, -2.44, -0.56, -0.21, -0.194, z_floor, z_floor + 0.002, "brass"))
    items.append(box_at("Floor_Vestibule_Brass_B", COL_EXT, -2.44, -0.56, 0.23, 0.246, z_floor, z_floor + 0.002, "brass"))
    items.append(box_at("Floor_Vestibule_Brass_L", COL_EXT, -2.44, -2.424, -0.194, 0.23, z_floor, z_floor + 0.002, "brass"))
    items.append(box_at("Floor_Vestibule_Brass_R", COL_EXT, -0.576, -0.56, -0.194, 0.23, z_floor, z_floor + 0.002, "brass"))
    items.append(
        prism_z_at(
            "Floor_Vestibule_CenterStar",
            COL_EXT,
            -1.50,
            0.018,
            z_floor,
            z_floor + 0.0022,
            star_points_2d(0.095, 0.042),
            "brass",
        )
    )

    # 6. Interior Terrazzo Floor Slab (Cleanly segmented around Vestibule -> Zero Z-fighting!)
    items.append(
        box_at(
            "Floor_Interior_Terrazzo_Main",
            COL_EXT,
            x_in_min,
            x_in_max,
            0.28,
            y_back,
            z_street,
            z_floor,
            "terrazzo_matte",
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )
    items.append(
        box_at(
            "Floor_Interior_Terrazzo_FrontL",
            COL_EXT,
            x_in_min,
            -2.55,
            0.00,
            0.28,
            z_street,
            z_floor,
            "terrazzo_matte",
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )
    items.append(
        box_at(
            "Floor_Interior_Terrazzo_FrontR",
            COL_EXT,
            -0.45,
            x_in_max,
            0.00,
            0.28,
            z_street,
            z_floor,
            "terrazzo_matte",
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )
    items.append(
        box_at(
            "Floor_Kitchen_Alcove",
            COL_EXT,
            1.76,
            3.16,
            y_back,
            8.14,
            z_street,
            z_floor,
            "terrazzo_matte",
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )

    # 7. Commercial 2m Brass Expansion Grid across Interior Terrazzo (Z=0.080..0.0815)
    grid_w = 0.010
    for gx in (-2.00, 0.00, 2.00):
        # Split longitudinal strips cleanly around Y=2.00, 4.00, 6.00 transverse joints
        y_segs = [(0.28, 1.995), (2.005, 3.995), (4.005, 5.995), (6.005, y_back)]
        for sidx, (ya, yb) in enumerate(y_segs):
            items.append(
                box_at(
                    f"Floor_BrassGrid_X{int(gx)}_{sidx}",
                    COL_EXT,
                    gx - grid_w * 0.5,
                    gx + grid_w * 0.5,
                    ya,
                    yb,
                    z_floor,
                    z_floor + 0.0015,
                    "brass",
                )
            )
    for gy in (2.00, 4.00, 6.00):
        items.append(
            box_at(
                f"Floor_BrassGrid_Y{int(gy)}",
                COL_EXT,
                x_in_min,
                x_in_max,
                gy - grid_w * 0.5,
                gy + grid_w * 0.5,
                z_floor,
                z_floor + 0.0015,
                "brass",
            )
        )

    # Cafe zone brass floor inlay border (broken cleanly past X=2.00 grid line)
    inlay_t = 0.018
    cx0, cx1, cy0, cy1 = 2.02, 3.94, 1.65, 5.95
    items.append(box_at("Floor_Cafe_Brass_Inlay_Front", COL_EXT, cx0, cx1, cy0, cy0 + inlay_t, z_floor, z_floor + 0.002, "brass"))
    items.append(box_at("Floor_Cafe_Brass_Inlay_Back", COL_EXT, cx0, cx1, cy1 - inlay_t, cy1, z_floor, z_floor + 0.002, "brass"))
    items.append(box_at("Floor_Cafe_Brass_Inlay_Left", COL_EXT, cx0, cx0 + inlay_t, cy0 + inlay_t, cy1 - inlay_t, z_floor, z_floor + 0.002, "brass"))
    items.append(box_at("Floor_Cafe_Brass_Inlay_Right", COL_EXT, cx1 - inlay_t, cx1, cy0 + inlay_t, cy1 - inlay_t, z_floor, z_floor + 0.002, "brass"))

    # 8. Flanking Cream Limestone Garden Wing Walls (X=-9.00..-4.20 & +4.20..+9.00, Y=1.25..1.95, H=2.80m)
    # Right solid wing wall (meets solid East store wall at X=+4.20)
    wy0, wy1 = 1.25, 1.95
    items.append(bevel_box_at("WingWall_R_Plinth", COL_EXT, 4.20, 9.00, wy0 - 0.04, wy1 + 0.04, z_street, 0.52, "plaster_grey", bevel=0.010, uv_mode="tile", uv_scale=(0.65, 0.65)))
    items.append(bevel_box_at("WingWall_R_PlinthCap", COL_EXT, 4.20, 9.02, wy0 - 0.07, wy1 + 0.07, 0.52, 0.59, "white_matte", bevel=0.008))
    items.append(box_at("WingWall_R_Core", COL_EXT, 4.20, 9.00, wy0 + 0.05, wy1, 0.59, 2.66, "cream_plaster"))
    for ptag, px0, px1 in [("P1", 4.20, 4.58), ("P2", 6.45, 6.75), ("P3", 8.62, 9.00)]:
        items.append(bevel_box_at(f"WingWall_R_Pier_{ptag}", COL_EXT, px0, px1, wy0 - 0.02, wy1 + 0.02, 0.59, 2.66, "white_matte", bevel=0.008))
    for btag, bx0, bx1 in [("Bay1", 4.66, 6.37), ("Bay2", 6.83, 8.54)]:
        items.append(bevel_box_at(f"WingWall_R_PanelTop_{btag}", COL_EXT, bx0, bx1, wy0 - 0.01, wy0 + 0.05, 2.40, 2.50, "white_matte", bevel=0.004))
        items.append(bevel_box_at(f"WingWall_R_PanelBot_{btag}", COL_EXT, bx0, bx1, wy0 - 0.01, wy0 + 0.05, 0.72, 0.82, "white_matte", bevel=0.004))
    # Decorative wrought-iron transom grille in WingWall_R Bay1
    for gi in range(7):
        gx = 4.92 + gi * 0.20
        items.append(cylinder_at(f"WingWall_R_GrilleBar_{gi}", COL_EXT, gx, wy0 + 0.02, 1.00, 1.25, 0.009, "ink_steel", segments=8))
    items.append(box_at("WingWall_R_GrilleTop", COL_EXT, 4.86, 6.18, wy0 + 0.01, wy0 + 0.03, 2.25, 2.28, "ink_steel"))
    items.append(box_at("WingWall_R_GrilleBot", COL_EXT, 4.86, 6.18, wy0 + 0.01, wy0 + 0.03, 0.98, 1.01, "ink_steel"))
    items.append(bevel_box_at("WingWall_R_Coping", COL_EXT, 4.20, 9.04, wy0 - 0.08, wy1 + 0.08, 2.66, 2.80, "white_matte", bevel=0.012))

    # Left garden wing wall (X=-9.00..-5.25 solid + airy low 1.08m Parisian balustrade X=-5.25..-4.20)
    items.append(bevel_box_at("WingWall_L_Plinth", COL_EXT, -9.00, -4.20, wy0 - 0.04, wy1 + 0.04, z_street, 0.52, "plaster_grey", bevel=0.010, uv_mode="tile", uv_scale=(0.65, 0.65)))
    items.append(bevel_box_at("WingWall_L_PlinthCap", COL_EXT, -9.02, -4.20, wy0 - 0.07, wy1 + 0.07, 0.52, 0.58, "white_matte", bevel=0.008))
    items.append(box_at("WingWall_L_Core", COL_EXT, -9.00, -5.25, wy0 + 0.05, wy1, 0.58, 2.66, "cream_plaster"))
    for ptag, px0, px1 in [("P1", -9.00, -8.62), ("P2", -7.25, -6.95), ("P3", -5.58, -5.25)]:
        items.append(bevel_box_at(f"WingWall_L_Pier_{ptag}", COL_EXT, px0, px1, wy0 - 0.02, wy1 + 0.02, 0.58, 2.66, "white_matte", bevel=0.008))
    items.append(bevel_box_at("WingWall_L_Coping", COL_EXT, -9.04, -5.22, wy0 - 0.08, wy1 + 0.08, 2.66, 2.80, "white_matte", bevel=0.012))
    # Airy low limestone balustrade (Z=0.58..1.07) + grounded forged-iron crest rail & brass rosette (Z=1.07..1.34)
    baluster_prof: List[Vec2] = [
        (0.001, 0.000),
        (0.048, 0.000),
        (0.048, 0.035),
        (0.032, 0.065),
        (0.024, 0.115),
        (0.046, 0.195),
        (0.042, 0.255),
        (0.022, 0.320),
        (0.034, 0.365),
        (0.046, 0.390),
        (0.046, 0.410),
        (0.001, 0.410),
    ]
    for bi in range(5):
        bx = -5.105 + bi * 0.190
        items.append(lathe_at(f"WingWall_L_Baluster_{bi}", COL_EXT, bx, 1.60, 0.58, baluster_prof, "white_matte", segments=24))
    items.append(bevel_box_at("WingWall_L_BalustradeRail", COL_EXT, -5.25, -4.20, 1.49, 1.71, 0.99, 1.07, "white_matte", bevel=0.010))
    for si in range(5):
        sx = -5.105 + si * 0.190
        items.append(cylinder_at(f"WingWall_L_GateSpindle_{si}", COL_EXT, sx, 1.60, 1.068, 0.225, 0.009, "ink_steel", segments=10))
    items.append(bevel_box_at("WingWall_L_GateTopRail", COL_EXT, -5.25, -4.20, 1.586, 1.614, 1.285, 1.310, "ink_steel", bevel=0.003))
    for ftag, fx in [("L", -5.105), ("R", -4.345)]:
        items.append(MeshItem(name=f"WingWall_L_GateFinial_{ftag}", collection=COL_EXT, kind="sphere", material="brass", loc=(fx, 1.60, 1.320), params={"radius": 0.022, "segments": 14, "rings": 10}, smooth=True))
    items.append(cylinder_oriented("WingWall_L_GateRosette", COL_EXT, (-4.725, 1.60, 1.180), 0.024, 0.044, "brass", rot_deg=(90.0, 0.0, 0.0), segments=20))

    return items


def _build_exterior_facade() -> List[MeshItem]:
    """Honed Travertine fluted piers, 3D rose dado slats, vestibule French doors, wave awnings,
    3D Bezier brand vector fascia, standing-seam gable crown, planters, sconces & oak A-frame."""
    items: List[MeshItem] = []

    z_street = LAYOUT["Z_STREET"]
    z_floor = LAYOUT["Z_FLOOR"]
    z_fbot = LAYOUT["Z_FASCIA_BOT"]  # 3.18
    z_ftop = LAYOUT["Z_FASCIA_TOP"]  # 4.06
    z_peak = LAYOUT["Z_GABLE_PEAK"]  # 5.36

    # 1. Travertine Cream Ivory Front Piers, 3D Fluted Rose Dado & 8-Flute Architectural Columns
    piers = [
        ("Left", -4.20, -2.55),
        ("Center", -0.45, 0.45),
        ("Right", 3.65, 4.20),
    ]
    for label, x0, x1 in piers:
        # Multi-tier chamfered base plinth
        items.append(
            bevel_box_at(
                f"Facade_Pier_{label}_Shoe",
                COL_EXT,
                x0,
                x1,
                -0.20,
                0.00,
                z_street,
                0.14,
                "terrazzo_matte",
                bevel=0.007,
                uv_mode="tile",
                uv_scale=(1.2, 1.2),
            )
        )
        # Backing wall for lower fluted dado
        items.append(box_at(f"Facade_Pier_{label}_DadoBack", COL_EXT, x0, x1, -0.16, 0.00, 0.14, 0.68, "white_matte"))
        # 3D fluted vertical slats alternating pink_rose_arch and white_matte across pier lower dado
        slat_step = 0.082
        span = x1 - x0 - 0.08
        n_slats = max(3, int(round(span / slat_step)))
        actual_step = span / n_slats
        for si in range(n_slats):
            sx0 = x0 + 0.04 + si * actual_step + 0.004
            sx1 = x0 + 0.04 + (si + 1) * actual_step - 0.004
            smat = "pink_rose_arch" if si % 2 == 0 else "white_matte"
            items.append(
                bevel_box_at(
                    f"Facade_Pier_{label}_DadoSlat_{si:02d}",
                    COL_EXT,
                    sx0,
                    sx1,
                    -0.190,
                    -0.158,
                    0.15,
                    0.67,
                    smat,
                    bevel=0.004,
                )
            )
        # Polished travertine sill cap over dado
        items.append(
            bevel_box_at(
                f"Facade_Pier_{label}_SillCap",
                COL_EXT,
                x0 - 0.008,
                x1 + 0.008,
                -0.225,
                0.01,
                0.68,
                0.74,
                "terrazzo_polished",
                bevel=0.008,
                uv_mode="tile",
                uv_scale=(1.2, 1.2),
            )
        )
        # Honed Travertine Cream Ivory structural pier shaft above sill (Z=0.74..3.18)
        items.append(
            bevel_box_at(
                f"Facade_Pier_{label}_Shaft",
                COL_EXT,
                x0,
                x1,
                -0.18,
                0.00,
                0.74,
                z_fbot,
                "white_matte",
                bevel=0.006,
            )
        )
        # 8 vertical 3D half-round architectural flutes per pier face (scaled cleanly for right pier)
        n_flutes = 8 if label in ("Left", "Center") else 5
        f_margin = 0.16 if label == "Left" else 0.08
        fx0, fx1 = x0 + f_margin, x1 - f_margin
        f_step = (fx1 - fx0) / max(1, n_flutes - 1)
        flute_r = min(0.022, f_step * 0.34)
        for fi in range(n_flutes):
            fx = fx0 + fi * f_step
            items.append(
                cylinder_at(
                    f"Facade_Pier_{label}_Flute_{fi:02d}",
                    COL_EXT,
                    fx,
                    -0.184,
                    0.88,
                    2.04,
                    flute_r,
                    "white_matte",
                    segments=12,
                )
            )
        # Stepped Doric/Parisian capital & shadow reveal groove at top of pier
        items.append(bevel_box_at(f"Facade_Pier_{label}_Necking", COL_EXT, x0 - 0.004, x1 + 0.004, -0.205, 0.005, 2.93, 2.98, "white_matte", bevel=0.005))
        items.append(bevel_box_at(f"Facade_Pier_{label}_Capital", COL_EXT, x0 - 0.012, x1 + 0.012, -0.225, 0.010, 3.00, 3.12, "white_matte", bevel=0.007))
        items.append(bevel_box_at(f"Facade_Pier_{label}_Abacus", COL_EXT, x0 - 0.016, x1 + 0.016, -0.240, 0.012, 3.12, z_fbot, "white_matte", bevel=0.006))

    # Flanking classical travertine corner pilasters with stepped bases & shadow reveals
    pilaster_xs = [
        ("OuterL", -4.23, -4.11),
        ("DoorL", -2.65, -2.55),
        ("CenterL", -0.45, -0.35),
        ("CenterR", 0.35, 0.45),
        ("WindowR", 3.65, 3.74),
        ("OuterR", 4.11, 4.23),
    ]
    for pname, px0, px1 in pilaster_xs:
        items.append(bevel_box_at(f"Facade_Pilaster_{pname}_Base", COL_EXT, px0 - 0.008, px1 + 0.008, -0.225, -0.17, z_street, 0.16, "white_matte", bevel=0.005))
        items.append(bevel_box_at(f"Facade_Pilaster_{pname}_Shaft", COL_EXT, px0, px1, -0.210, -0.175, 0.16, 2.94, "white_matte", bevel=0.006))
        items.append(bevel_box_at(f"Facade_Pilaster_{pname}_Cap", COL_EXT, px0 - 0.010, px1 + 0.010, -0.232, -0.17, 2.94, z_fbot, "white_matte", bevel=0.006))

    # 2. Recessed Boutique Vestibule & Forged Steel French Double Entrance Doors (Y=+0.28)
    # Vestibule side return jamb walls (X=-2.55 & X=-0.45, Y=-0.18..+0.32)
    for vside, vx0, vx1, face_x0, face_x1 in [
        ("L", -2.57, -2.54, -2.54, -2.515),
        ("R", -0.46, -0.43, -0.485, -0.46),
    ]:
        items.append(box_at(f"Vestibule_Wall_{vside}", COL_EXT, vx0, vx1, -0.18, 0.32, z_floor, z_fbot, "white_matte"))
        db_x0, db_x1 = (-2.54, -2.530) if vside == "L" else (-0.470, -0.46)
        ds_x0, ds_x1 = (-2.530, -2.515) if vside == "L" else (-0.485, -0.470)
        items.append(box_at(f"Vestibule_DadoBack_{vside}", COL_EXT, db_x0, db_x1, -0.16, 0.24, z_floor, 0.68, "white_matte"))
        for vsi in range(5):
            vy0 = -0.15 + vsi * 0.076 + 0.004
            vy1 = -0.15 + (vsi + 1) * 0.076 - 0.004
            vs_mat = "pink_rose_arch" if vsi % 2 == 0 else "white_matte"
            items.append(bevel_box_at(f"Vestibule_DadoSlat_{vside}_{vsi}", COL_EXT, ds_x0, ds_x1, vy0, vy1, z_floor + 0.01, 0.67, vs_mat, bevel=0.003))
        items.append(
            bevel_box_at(
                f"Vestibule_Sill_{vside}",
                COL_EXT,
                face_x0 - 0.005 if vside == "R" else face_x0,
                face_x1 + 0.005 if vside == "L" else face_x1,
                -0.17,
                0.25,
                0.68,
                0.73,
                "terrazzo_polished",
                bevel=0.004,
                uv_mode="tile",
                uv_scale=(1.2, 1.2),
            )
        )
        items.append(bevel_box_at(f"Vestibule_UpperPanel_{vside}", COL_EXT, face_x0, face_x1, -0.14, 0.22, 0.84, 2.92, "pink_blush", bevel=0.004))
    items.append(box_at("Vestibule_Ceiling_Soffit", COL_EXT, -2.56, -0.44, -0.18, 0.34, 3.12, z_fbot, "white_matte"))
    items.append(cylinder_at("Vestibule_Downlight_Trim", COL_EXT, -1.50, 0.05, 3.112, 0.010, 0.065, "brass", segments=20))
    items.append(cylinder_at("Vestibule_Downlight_Lens", COL_EXT, -1.50, 0.05, 3.109, 0.005, 0.048, "emissive_warm", segments=16))

    # Door outer casing & overhead transom at Y=+0.28
    y_door = 0.28
    items.append(bevel_box_at("Door_Outer_Jamb_L", COL_EXT, -2.55, -2.495, y_door - 0.06, y_door + 0.06, z_floor, 3.13, "ink_steel", bevel=0.004))
    items.append(bevel_box_at("Door_Outer_Jamb_R", COL_EXT, -0.505, -0.45, y_door - 0.06, y_door + 0.06, z_floor, 3.13, "ink_steel", bevel=0.004))
    items.append(bevel_box_at("Door_Outer_Head", COL_EXT, -2.55, -0.45, y_door - 0.06, y_door + 0.06, 3.09, 3.15, "ink_steel", bevel=0.004))
    items.append(bevel_box_at("Door_Transom_Bar", COL_EXT, -2.50, -0.50, y_door - 0.06, y_door + 0.06, 2.35, 2.41, "ink_steel", bevel=0.004))
    items.append(box_at("Door_Threshold_Frame", COL_EXT, -2.50, -0.50, y_door - 0.04, y_door + 0.04, z_floor, 0.11, "ink_steel"))
    items.extend(
        _build_steel_grid_window(
            "Door_Transom",
            COL_EXT,
            "XZ",
            y_door,
            -2.50,
            -0.50,
            2.41,
            3.09,
            cols=3,
            rows=1,
            frame_t=0.025,
            mullion_t=0.024,
            depth_t=0.048,
        )
    )

    # Right closed French door leaf (X=-1.50..-0.50, Y=+0.28, Z=0.11..2.35)
    items.append(bevel_box_at("Door_R_Stile_L", COL_EXT, -1.50, -1.44, y_door - 0.03, y_door + 0.03, 0.11, 2.35, "ink_steel", bevel=0.003))
    items.append(bevel_box_at("Door_R_Stile_R", COL_EXT, -0.56, -0.50, y_door - 0.03, y_door + 0.03, 0.11, 2.35, "ink_steel", bevel=0.003))
    items.append(bevel_box_at("Door_R_Rail_Bot", COL_EXT, -1.44, -0.56, y_door - 0.03, y_door + 0.03, 0.11, 0.34, "ink_steel", bevel=0.003))
    items.append(box_at("Door_R_Rail_Mid1", COL_EXT, -1.44, -0.56, y_door - 0.02, y_door + 0.02, 1.16, 1.20, "ink_steel"))
    items.append(box_at("Door_R_Rail_Mid2", COL_EXT, -1.44, -0.56, y_door - 0.02, y_door + 0.02, 1.76, 1.80, "ink_steel"))
    items.append(bevel_box_at("Door_R_Rail_Top", COL_EXT, -1.44, -0.56, y_door - 0.03, y_door + 0.03, 2.29, 2.35, "ink_steel", bevel=0.003))
    items.append(box_at("Door_R_Glass", COL_EXT, -1.44, -0.56, y_door - 0.005, y_door + 0.005, 0.34, 2.29, "glass_clear"))
    items.append(cylinder_at("Door_R_Handle_Bar", COL_EXT, -1.39, y_door - 0.060, 0.92, 0.32, 0.011, "brass", segments=16))
    items.append(
        lathe_at(
            "Door_R_Handle_StandoffTop",
            COL_EXT,
            -1.39,
            y_door - 0.030,
            1.19,
            [(0.0, 0.0), (0.016, 0.0), (0.011, 0.015), (0.011, 0.030), (0.0, 0.030)],
            "brass",
            segments=16,
            rot_deg=(90.0, 0.0, 0.0),
        )
    )
    items.append(
        lathe_at(
            "Door_R_Handle_StandoffBot",
            COL_EXT,
            -1.39,
            y_door - 0.030,
            0.97,
            [(0.0, 0.0), (0.016, 0.0), (0.011, 0.015), (0.011, 0.030), (0.0, 0.030)],
            "brass",
            segments=16,
            rot_deg=(90.0, 0.0, 0.0),
        )
    )
    items.append(
        prism_front_y_at(
            "Door_R_Handle_Star",
            COL_EXT,
            -1.39,
            y_door - 0.082,
            y_door - 0.062,
            1.08,
            star_points_2d(0.052, 0.022),
            "brass",
        )
    )
    # Petite hanging "OPEN" brass plaque on inside of closed right glass leaf
    items.append(bevel_box_at("Door_R_OpenPlaque_Board", COL_EXT, -1.14, -0.86, y_door + 0.012, y_door + 0.022, 1.50, 1.62, "brass", bevel=0.002))
    items.append(bevel_box_at("Door_R_OpenPlaque_Inset", COL_EXT, -1.12, -0.88, y_door + 0.010, y_door + 0.013, 1.515, 1.605, "white_ceramic", bevel=0.001))
    items.append(
        prism_front_y_at(
            "Door_R_OpenPlaque_Star",
            COL_EXT,
            -1.00,
            y_door + 0.007,
            y_door + 0.011,
            1.56,
            star_points_2d(0.026, 0.011),
            "pink_hot",
        )
    )
    items.append(
        MeshItem(
            name="Door_R_OpenPlaque_Chain",
            collection=COL_EXT,
            kind="tube_curve",
            material="brass",
            loc=(-1.00, y_door + 0.016, 1.62),
            params={"points": [(-0.10, 0.0, 0.0), (0.0, 0.0, 0.11), (0.10, 0.0, 0.0)], "radius": 0.0025, "segments": 6},
            smooth=True,
        )
    )

    # Left open French door leaf hinged at (-2.50, +0.28), swung inward +28.0 deg
    hx, hy, open_deg = -2.50, y_door, 28.0

    def add_open_door_box(
        tag: str,
        dx0: float,
        dx1: float,
        dy0: float,
        dy1: float,
        za: float,
        zb: float,
        mat: str,
        bevel: float = 0.0,
    ) -> None:
        dcx = (dx0 + dx1) * 0.5
        dcy = (dy0 + dy1) * 0.5
        wx, wy = _rot2d(dcx, dcy, open_deg)
        sx, sy, sz = abs(dx1 - dx0), abs(dy1 - dy0), abs(zb - za)
        kind = "bevel_box" if bevel > 0.0 else "box"
        params: Dict[str, object] = {"size": (sx, sy, sz)}
        if bevel > 0.0:
            params["bevel"] = min(bevel, sx * 0.25, sy * 0.25, sz * 0.25)
        items.append(
            MeshItem(
                name=f"Door_L_{tag}",
                collection=COL_EXT,
                kind=kind,
                material=mat,
                loc=(hx + wx, hy + wy, (za + zb) * 0.5),
                rot_deg=(0.0, 0.0, open_deg),
                params=params,
                smooth=False,
            )
        )

    add_open_door_box("Stile_L", 0.00, 0.06, -0.03, 0.03, 0.11, 2.35, "ink_steel", bevel=0.003)
    add_open_door_box("Stile_R", 0.94, 1.00, -0.03, 0.03, 0.11, 2.35, "ink_steel", bevel=0.003)
    add_open_door_box("Rail_Bot", 0.06, 0.94, -0.03, 0.03, 0.11, 0.34, "ink_steel", bevel=0.003)
    add_open_door_box("Rail_Mid1", 0.06, 0.94, -0.02, 0.02, 1.16, 1.20, "ink_steel")
    add_open_door_box("Rail_Mid2", 0.06, 0.94, -0.02, 0.02, 1.76, 1.80, "ink_steel")
    add_open_door_box("Rail_Top", 0.06, 0.94, -0.03, 0.03, 2.29, 2.35, "ink_steel", bevel=0.003)
    add_open_door_box("Glass", 0.06, 0.94, -0.005, 0.005, 0.34, 2.29, "glass_clear")

    hbar_x, hbar_y = _rot2d(0.88, -0.060, open_deg)
    items.append(cylinder_at("Door_L_Handle_Bar", COL_EXT, hx + hbar_x, hy + hbar_y, 0.92, 0.32, 0.011, "brass", segments=16))
    add_open_door_box("Handle_Standoff_Top", 0.87, 0.89, -0.060, -0.030, 1.18, 1.20, "brass")
    add_open_door_box("Handle_Standoff_Bot", 0.87, 0.89, -0.060, -0.030, 0.96, 0.98, "brass")
    hstar_x, hstar_y = _rot2d(0.88, -0.072, open_deg)
    items.append(
        prism_front_y_at(
            "Door_L_Handle_Star",
            COL_EXT,
            hx + hstar_x,
            hy + hstar_y - 0.010,
            hy + hstar_y + 0.010,
            1.08,
            star_points_2d(0.052, 0.022),
            "brass",
            yaw_deg=open_deg,
        )
    )

    # 3. Right Picture Display Window (X=+0.45..+3.65) with 3D Fluted Rose Dado Slats
    items.append(
        bevel_box_at(
            "DisplayWin_Base_Plinth",
            COL_EXT,
            0.45,
            3.65,
            -0.20,
            0.00,
            z_street,
            0.14,
            "terrazzo_matte",
            bevel=0.007,
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )
    items.append(box_at("DisplayWin_Dado_Backing", COL_EXT, 0.45, 3.65, -0.16, 0.00, 0.14, 0.68, "white_matte"))
    n_win_slats = 36
    win_slat_w = (3.65 - 0.45) / n_win_slats
    for wsi in range(n_win_slats):
        wx0 = 0.45 + wsi * win_slat_w + 0.004
        wx1 = 0.45 + (wsi + 1) * win_slat_w - 0.004
        wmat = "pink_rose_arch" if wsi % 2 == 0 else "white_matte"
        items.append(
            bevel_box_at(
                f"DisplayWin_Dado_Slat_{wsi:02d}",
                COL_EXT,
                wx0,
                wx1,
                -0.190,
                -0.158,
                0.15,
                0.67,
                wmat,
                bevel=0.004,
            )
        )
    items.append(
        bevel_box_at(
            "DisplayWin_Sill_Cap",
            COL_EXT,
            0.44,
            3.66,
            -0.23,
            0.05,
            0.68,
            0.74,
            "terrazzo_polished",
            bevel=0.009,
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )
    items.append(box_at("DisplayWin_Sill_BrassTrim", COL_EXT, 0.45, 3.65, -0.232, -0.220, 0.70, 0.72, "brass"))
    items.extend(
        _build_steel_grid_window(
            "DisplayWin_Grid",
            COL_EXT,
            "XZ",
            -0.06,
            0.45,
            3.65,
            0.74,
            z_fbot,
            cols=3,
            rows=3,
            frame_t=0.045,
            mullion_t=0.028,
            depth_t=0.060,
        )
    )

    # 4. Fluted Lathe Display Window Plinth inside (X=1.75, Y=0.58, Z=0.08..0.78 = Z_WINDOW_PLINTH)
    z_plinth_top = LAYOUT["Z_WINDOW_PLINTH"]  # 0.78
    items.append(
        lathe_at(
            "WinPlinth_Base_Travertine",
            COL_EXT,
            1.75,
            0.58,
            z_floor,
            [(0.0, 0.0), (0.39, 0.0), (0.39, 0.045), (0.36, 0.065), (0.33, 0.075), (0.0, 0.075)],
            "white_matte",
            segments=36,
        )
    )
    items.append(
        lathe_at(
            "WinPlinth_Fluted_Drum",
            COL_EXT,
            1.75,
            0.58,
            z_floor + 0.075,
            [(0.0, 0.0), (0.315, 0.0), (0.315, 0.555), (0.0, 0.555)],
            "pink_blush",
            segments=48,
            flute_count=20,
            flute_amp=0.022,
        )
    )
    items.append(
        lathe_at(
            "WinPlinth_Collar_Brass",
            COL_EXT,
            1.75,
            0.58,
            0.710,
            [(0.0, 0.0), (0.335, 0.0), (0.345, 0.015), (0.335, 0.030), (0.0, 0.030)],
            "brass",
            segments=36,
        )
    )
    items.append(
        MeshItem(
            name="WinPlinth_Cap_Terrazzo",
            collection=COL_EXT,
            kind="cylinder",
            material="terrazzo_polished",
            loc=(1.75, 0.58, (0.740 + z_plinth_top) * 0.5),
            params={"radius": 0.375, "radius_top": 0.375, "height": z_plinth_top - 0.740, "segments": 36},
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
            smooth=True,
        )
    )

    # 5. Entablature Fascia, Triple-Stepped Stone Cornice & 3D Bezier Vector Signboard (cutaway_hide=True)
    items.append(bevel_box_at("Fascia_Architrave_Lower", COL_EXT, -4.30, 4.30, -0.31, 0.03, 3.16, 3.22, "white_matte", bevel=0.007, cutaway_hide=True))
    items.append(box_at("Fascia_Architrave_BrassReveal", COL_EXT, -4.27, 4.27, -0.29, 0.02, 3.22, 3.24, "brass", cutaway_hide=True))
    items.append(
        prism_front_y_at(
            "Fascia_Scalloped_Valance",
            COL_EXT,
            0.0,
            -0.305,
            -0.270,
            3.115,
            scalloped_band_points_2d(8.56, 0.075, scallops=28, scallop_depth=0.038),
            "pink_rose_arch",
            cutaway_hide=True,
        )
    )
    items.append(box_at("Fascia_Structural_Core", COL_EXT, -4.25, 4.25, -0.26, 0.03, 3.24, 3.98, "white_matte", cutaway_hide=True))

    # Central 5:1 Ivory Porcelain Signboard (3.60m x 0.72m = exact 5:1!) in beveled brass + stone frame
    items.append(bevel_box_at("Fascia_Sign_OuterFrame", COL_EXT, -1.86, 1.86, -0.30, -0.25, 3.24, 4.00, "white_matte", bevel=0.008, cutaway_hide=True))
    items.append(bevel_box_at("Fascia_Sign_BrassLiner", COL_EXT, -1.825, 1.825, -0.305, -0.26, 3.255, 3.985, "brass", bevel=0.004, cutaway_hide=True))
    items.append(
        box_at(
            "Fascia_Main_Signboard",
            COL_EXT,
            -1.80,
            1.80,
            -0.310,
            -0.285,
            3.26,
            3.98,
            "sign_main_fascia",
            uv_mode="fit_front",
            cutaway_hide=True,
        )
    )

    # Flanking recessed fascia bays + 3D fluted rose end-pilasters + extruded 3D Bezier Brand Crests
    for side, fx0, fx1 in [("L", -4.02, -1.94), ("R", 1.94, 4.02)]:
        items.append(bevel_box_at(f"Fascia_BayBezel_{side}", COL_EXT, fx0 - 0.02, fx1 + 0.02, -0.285, -0.255, 3.27, 3.95, "white_matte", bevel=0.006, cutaway_hide=True))
        items.append(box_at(f"Fascia_BayInset_{side}", COL_EXT, fx0, fx1, -0.278, -0.26, 3.30, 3.92, "pink_blush", cutaway_hide=True))
    # Outer fluted rose molding strips on fascia ends
    for side, ex_start in [("L", -4.20), ("R", 4.04)]:
        for rfi in range(4):
            rx = ex_start + rfi * 0.042
            items.append(cylinder_at(f"Fascia_EndFlute_{side}_{rfi}", COL_EXT, rx + 0.02, -0.272, 3.26, 0.70, 0.014, "pink_rose_arch", segments=10, cutaway_hide=True))

    # Left Fascia Crest: authentic multi-hole WISH House-Star Emblem on backlit gallery medallion
    items.append(cylinder_oriented("Fascia_CrestL_GlowRim", COL_EXT, (-3.00, -0.276, 3.63), 0.012, 0.315, "emissive_warm", rot_deg=(90.0, 0.0, 0.0), segments=36, cutaway_hide=True))
    items.append(cylinder_oriented("Fascia_CrestL_Plaque", COL_EXT, (-3.00, -0.282, 3.63), 0.010, 0.295, "white_ceramic", rot_deg=(90.0, 0.0, 0.0), segments=36, cutaway_hide=True))
    house_shapes = BRAND_VECTORS.get("HOUSE_STAR_ICON", {}).get("shapes", [])
    if house_shapes and max(len(s["outer"]) for s in house_shapes) >= 24:
        items.extend(
            brand_vector_shapes_front_y(
                "Fascia_CrestL_HouseStar",
                COL_EXT,
                "HOUSE_STAR_ICON",
                -3.00,
                -0.335,
                -0.287,
                3.63,
                0.44,
                ["pink_hot", "brass"],
                cutaway_hide=True,
            )
        )
    else:
        hs = 0.44
        house_outer = [
            (-0.46 * hs, 0.04 * hs),
            (0.0, 0.48 * hs),
            (0.46 * hs, 0.04 * hs),
            (0.35 * hs, 0.04 * hs),
            (0.35 * hs, -0.44 * hs),
            (-0.35 * hs, -0.44 * hs),
            (-0.35 * hs, 0.04 * hs),
        ]
        # Arched doorway cutout + 5-point star window cutout punched cleanly via prism_poly holes
        door_hole: List[Vec2] = [(-0.12 * hs, -0.42 * hs), (0.12 * hs, -0.42 * hs)]
        for k in range(11):
            ang = math.pi * (k / 10.0)
            door_hole.append((0.12 * hs * math.cos(ang), (-0.18 + 0.12 * math.sin(ang)) * hs))
        star_hole = [(px, py + 0.16 * hs) for px, py in star_points_2d(0.115 * hs, 0.052 * hs, 5, 90.0)]
        items.append(
            prism_front_y_at(
                "Fascia_CrestL_HouseStar_Body",
                COL_EXT,
                -3.00,
                -0.335,
                -0.287,
                3.63,
                house_outer,
                "pink_hot",
                holes=[door_hole, star_hole],
                cutaway_hide=True,
            )
        )
        star_inlay = [(px * 0.68, py * 0.68 + 0.16 * hs) for px, py in star_points_2d(0.115 * hs, 0.052 * hs, 5, 90.0)]
        items.append(
            prism_front_y_at(
                "Fascia_CrestL_HouseStar_StarInlay",
                COL_EXT,
                -3.00,
                -0.339,
                -0.305,
                3.63,
                star_inlay,
                "brass",
                cutaway_hide=True,
            )
        )
        items.append(
            bevel_box_at(
                "Fascia_CrestL_HouseStar_Sill",
                COL_EXT,
                -3.00 - 0.18 * hs,
                -3.00 + 0.18 * hs,
                -0.337,
                -0.287,
                3.63 - 0.45 * hs,
                3.63 - 0.42 * hs,
                "brass",
                bevel=0.002,
                cutaway_hide=True,
            )
        )
    # Right Fascia Crest: authentic 3D Bezier BRAND_VECTORS["W_STAR_MARK"] (with 2 real Bezier holes!) on backlit plaque
    items.append(box_at("Fascia_CrestR_GlowRim", COL_EXT, 2.60, 3.40, -0.281, -0.272, 3.38, 3.88, "emissive_warm", rounded=0.14, cutaway_hide=True))
    items.append(box_at("Fascia_CrestR_Plaque", COL_EXT, 2.62, 3.38, -0.287, -0.279, 3.40, 3.86, "white_ceramic", rounded=0.13, cutaway_hide=True))
    items.extend(
        brand_vector_shapes_front_y(
            "Fascia_CrestR_WStar",
            COL_EXT,
            "W_STAR_MARK",
            3.00,
            -0.335,
            -0.287,
            3.63,
            0.62,
            ["pink_hot", "brass"],
            cutaway_hide=True,
        )
    )

    # Triple-stepped crown stone cornice (Z=3.98..4.12)
    items.append(bevel_box_at("Fascia_Cornice_Step1", COL_EXT, -4.28, 4.28, -0.32, 0.03, 3.98, 4.02, "white_matte", bevel=0.005, cutaway_hide=True))
    items.append(bevel_box_at("Fascia_Cornice_Step2", COL_EXT, -4.32, 4.32, -0.35, 0.04, 4.02, 4.06, "white_matte", bevel=0.007, cutaway_hide=True))
    items.append(bevel_box_at("Fascia_Cornice_Crown", COL_EXT, -4.36, 4.36, -0.39, 0.05, 4.06, 4.12, "white_matte", bevel=0.008, cutaway_hide=True))

    # 6. Refined Asymmetric House-Gable Crown, Standing-Seam Roof & Chimney (Z=4.12..5.36, cutaway_hide=True)
    z_gbase = 4.12
    z_gright = 4.44
    gable_pts = [
        (-4.25, z_gbase - 4.60),
        (4.25, z_gbase - 4.60),
        (4.25, z_gright - 4.60),
        (-1.10, z_peak - 4.60),
    ]
    items.append(prism_front_y_at("Gable_Tympanum_Blush", COL_EXT, 0.0, -0.24, 0.04, 4.60, gable_pts, "pink_blush", cutaway_hide=True))

    # Stepped recessed ivory pediment molding frame inside the gable
    inner_gable = [
        (-3.65, (z_gbase + 0.07) - 4.60),
        (3.65, (z_gbase + 0.07) - 4.60),
        (3.65, (z_gright - 0.14) - 4.60),
        (-1.10, (z_peak - 0.16) - 4.60),
    ]
    items.append(prism_front_y_at("Gable_Inset_Frame", COL_EXT, 0.0, -0.260, -0.24, 4.60, inner_gable, "white_matte", cutaway_hide=True))
    inner_tymp = [
        (-3.45, (z_gbase + 0.12) - 4.60),
        (3.45, (z_gbase + 0.12) - 4.60),
        (3.45, (z_gright - 0.21) - 4.60),
        (-1.10, (z_peak - 0.23) - 4.60),
    ]
    items.append(prism_front_y_at("Gable_Inset_Blush", COL_EXT, 0.0, -0.270, -0.260, 4.60, inner_tymp, "pink_blush", cutaway_hide=True))

    # Dark rose-berry pitched slate standing-seam roof slopes (pink_deep) + deep overhang + eaves bargeboard + flush standing seam ribs
    left_dx, left_dz = (-1.10 - (-4.38)), (z_peak - z_gbase)
    left_ang_deg = math.degrees(math.atan2(left_dz, left_dx))
    left_len = math.hypot(left_dx, left_dz) + 0.24
    l_cx = (-4.38 - 1.10) * 0.5 - 0.04
    l_cz = (z_gbase + z_peak) * 0.5 + 0.055
    l_phi = -math.radians(left_ang_deg)
    items.append(
        MeshItem(
            name="Gable_RoofDeck_Left",
            collection=COL_EXT,
            kind="bevel_box",
            material="pink_deep",
            loc=(l_cx, -0.01, l_cz),
            rot_deg=(0.0, -left_ang_deg, 0.0),
            params={"size": (left_len, 0.90, 0.085), "bevel": 0.012},
            cutaway_hide=True,
            smooth=False,
        )
    )
    items.append(
        MeshItem(
            name="Gable_EaveTrim_Left",
            collection=COL_EXT,
            kind="bevel_box",
            material="white_matte",
            loc=(l_cx - 0.0615 * math.sin(l_phi), -0.01, l_cz - 0.0615 * math.cos(l_phi)),
            rot_deg=(0.0, -left_ang_deg, 0.0),
            params={"size": (left_len - 0.02, 0.88, 0.042), "bevel": 0.005},
            cutaway_hide=True,
            smooth=False,
        )
    )
    # Subtle standing seam folds inset slightly back from front drip lip on Left slope (zero protruding teeth!)
    n_ribs_l = 10
    for ri in range(n_ribs_l):
        u_off = -left_len * 0.45 + ri * (left_len * 0.90 / (n_ribs_l - 1))
        n_off = 0.049
        rx = l_cx + u_off * math.cos(l_phi) + n_off * math.sin(l_phi)
        rz = l_cz - u_off * math.sin(l_phi) + n_off * math.cos(l_phi)
        items.append(
            MeshItem(
                name=f"Gable_SeamRib_L_{ri:02d}",
                collection=COL_EXT,
                kind="bevel_box",
                material="pink_deep",
                loc=(rx, 0.04, rz),
                rot_deg=(0.0, -left_ang_deg, 0.0),
                params={"size": (0.026, 0.78, 0.018), "bevel": 0.003},
                cutaway_hide=True,
                smooth=False,
            )
        )

    right_dx, right_dz = (4.38 - (-1.10)), (z_gright - z_peak)
    right_ang_deg = math.degrees(math.atan2(-right_dz, right_dx))
    right_len = math.hypot(right_dx, right_dz) + 0.24
    r_cx = (-1.10 + 4.38) * 0.5 + 0.04
    r_cz = (z_peak + z_gright) * 0.5 + 0.055
    r_phi = math.radians(right_ang_deg)
    items.append(
        MeshItem(
            name="Gable_RoofDeck_Right",
            collection=COL_EXT,
            kind="bevel_box",
            material="pink_deep",
            loc=(r_cx, -0.01, r_cz),
            rot_deg=(0.0, right_ang_deg, 0.0),
            params={"size": (right_len, 0.90, 0.085), "bevel": 0.012},
            cutaway_hide=True,
            smooth=False,
        )
    )
    items.append(
        MeshItem(
            name="Gable_EaveTrim_Right",
            collection=COL_EXT,
            kind="bevel_box",
            material="white_matte",
            loc=(r_cx - 0.0615 * math.sin(r_phi), -0.01, r_cz - 0.0615 * math.cos(r_phi)),
            rot_deg=(0.0, right_ang_deg, 0.0),
            params={"size": (right_len - 0.02, 0.88, 0.042), "bevel": 0.005},
            cutaway_hide=True,
            smooth=False,
        )
    )
    n_ribs_r = 14
    for ri in range(n_ribs_r):
        u_off = -right_len * 0.46 + ri * (right_len * 0.92 / (n_ribs_r - 1))
        n_off = 0.049
        rx = r_cx + u_off * math.cos(r_phi) + n_off * math.sin(r_phi)
        rz = r_cz - u_off * math.sin(r_phi) + n_off * math.cos(r_phi)
        items.append(
            MeshItem(
                name=f"Gable_SeamRib_R_{ri:02d}",
                collection=COL_EXT,
                kind="bevel_box",
                material="pink_deep",
                loc=(rx, 0.04, rz),
                rot_deg=(0.0, right_ang_deg, 0.0),
                params={"size": (0.026, 0.78, 0.018), "bevel": 0.003},
                cutaway_hide=True,
                smooth=False,
            )
        )
    items.append(bevel_box_at("Gable_Ridge_Cap", COL_EXT, -1.25, -0.95, -0.47, 0.45, z_peak + 0.03, z_peak + 0.14, "brass", bevel=0.014, cutaway_hide=True))

    # Sculpted Travertine Scroll Corbels under cornice overhang (no flat brown wooden rectangles!)
    corbel_yz_profile: List[Vec2] = [
        (0.08, -0.11),
        (0.08, 0.11),
        (-0.05, 0.11),
        (-0.05, 0.055),
        (-0.030, 0.025),
        (-0.012, -0.020),
        (0.010, -0.068),
        (0.045, -0.11),
    ]
    for ci, cx in enumerate([-4.16, -2.59, -0.40, 0.40, 3.69, 4.16]):
        items.append(prism_side_x_at(f"Fascia_Corbel_{ci}", COL_EXT, cx - 0.048, cx + 0.048, -0.30, 3.91, corbel_yz_profile, "white_matte", cutaway_hide=True))
        items.append(bevel_box_at(f"Fascia_CorbelCap_{ci}", COL_EXT, cx - 0.056, cx + 0.056, -0.36, -0.22, 3.99, 4.02, "white_matte", bevel=0.004, cutaway_hide=True))

    # Sculpted Masonry Chimney with Alternating Limestone & Dusty-Rose Brick Courses + Twin Pots
    items.append(bevel_box_at("Gable_Chimney_Stack", COL_EXT, 2.55, 3.15, -0.18, 0.18, 4.44, 5.14, "cream_plaster", bevel=0.008, cutaway_hide=True))
    for bi, bz in enumerate([4.56, 4.70, 4.84, 4.98]):
        bmat = "white_matte" if bi % 2 == 0 else "pink_rose_arch"
        items.append(bevel_box_at(f"Gable_Chimney_Band_{bi}", COL_EXT, 2.532, 3.168, -0.198, 0.198, bz, bz + 0.055, bmat, bevel=0.004, cutaway_hide=True))
    items.append(bevel_box_at("Gable_Chimney_Shoulder", COL_EXT, 2.50, 3.20, -0.23, 0.23, 5.12, 5.19, "white_matte", bevel=0.007, cutaway_hide=True))
    items.append(bevel_box_at("Gable_Chimney_Cap", COL_EXT, 2.47, 3.23, -0.26, 0.26, 5.19, 5.25, "terrazzo_polished", bevel=0.008, uv_mode="tile", uv_scale=(1.2, 1.2), cutaway_hide=True))
    for pi, px in enumerate([2.70, 3.00]):
        items.append(
            lathe_at(
                f"Gable_Chimney_Pot_{pi}",
                COL_EXT,
                px,
                0.00,
                5.25,
                [(0.0, 0.0), (0.085, 0.0), (0.075, 0.14), (0.090, 0.17), (0.072, 0.20), (0.0, 0.20)],
                "pink_rose_arch" if pi == 0 else "pink_deep",
                segments=20,
                cutaway_hide=True,
            )
        )

    # Central Glowing Star Oculus Window (-1.10, -0.28, 4.68) inside Multi-Ring Brass & Aqua Bezel
    oc_x, oc_z = -1.10, 4.68
    items.append(
        MeshItem(
            name="Gable_Oculus_StoneRing",
            collection=COL_EXT,
            kind="torus",
            material="white_matte",
            loc=(oc_x, -0.275, oc_z),
            rot_deg=(90.0, 0.0, 0.0),
            params={"major_radius": 0.34, "minor_radius": 0.036, "major_segments": 36, "minor_segments": 12},
            cutaway_hide=True,
            smooth=True,
        )
    )
    items.append(
        MeshItem(
            name="Gable_Oculus_AquaRing",
            collection=COL_EXT,
            kind="torus",
            material="cyan_tile_solid",
            loc=(oc_x, -0.285, oc_z),
            rot_deg=(90.0, 0.0, 0.0),
            params={"major_radius": 0.29, "minor_radius": 0.026, "major_segments": 36, "minor_segments": 12},
            cutaway_hide=True,
            smooth=True,
        )
    )
    items.append(
        MeshItem(
            name="Gable_Oculus_BrassBezel",
            collection=COL_EXT,
            kind="torus",
            material="brass",
            loc=(oc_x, -0.295, oc_z),
            rot_deg=(90.0, 0.0, 0.0),
            params={"major_radius": 0.25, "minor_radius": 0.015, "major_segments": 32, "minor_segments": 10},
            cutaway_hide=True,
            smooth=True,
        )
    )
    items.append(cylinder_oriented("Gable_Oculus_DeepPocket", COL_EXT, (oc_x, -0.265, oc_z), 0.03, 0.25, "pink_deep", rot_deg=(90.0, 0.0, 0.0), segments=32, cutaway_hide=True))
    items.append(prism_front_y_at("Gable_Oculus_EmissiveStar", COL_EXT, oc_x, -0.295, -0.272, oc_z, star_points_2d(0.20, 0.088), "emissive_warm", cutaway_hide=True))
    items.append(cylinder_oriented("Gable_Oculus_GlassLens", COL_EXT, (oc_x, -0.302, oc_z), 0.008, 0.245, "glass_clear", rot_deg=(90.0, 0.0, 0.0), segments=32, cutaway_hide=True))

    # 7. 3D Corrugated Canvas Boutique Awning (wave_sheet) over Right Window (X=+0.40..+3.80)
    awn_depth = 1.28
    awn_slope = 29.0
    awn_rad = math.radians(awn_slope)
    awn_run = awn_depth * math.cos(awn_rad)
    awn_drop = awn_depth * math.sin(awn_rad)
    awn_y_attach, awn_z_attach = -0.18, 3.15
    awn_cy = awn_y_attach - awn_run * 0.5
    awn_cz = awn_z_attach - awn_drop * 0.5
    awn_y_front = awn_y_attach - awn_run
    awn_z_front = awn_z_attach - awn_drop

    items.append(
        MeshItem(
            name="Awning_Right_WaveCanvas",
            collection=COL_EXT,
            kind="wave_sheet",
            material="awning_stripes",
            loc=(2.10, awn_cy, awn_cz),
            params={
                "width": 3.40,
                "depth": awn_depth,
                "thick": 0.016,
                "waves": 14,
                "wave_amp": 0.022,
                "slope_deg": awn_slope,
                "pinch_z": None,
                "pinch_scale": 0.25,
            },
            uv_mode="tile",
            uv_scale=(0.88, 0.72),
            smooth=True,
        )
    )
    # Triangular side gussets + diagonal champagne brass tension rods with turned lathe spear finials
    gusset_pts = [(awn_run * 0.5, awn_drop * 0.5), (-awn_run * 0.5, -awn_drop * 0.5), (awn_run * 0.5, -awn_drop * 0.5)]
    for side, gx0, gx1 in [("L", 0.40, 0.426), ("R", 3.774, 3.80)]:
        items.append(prism_side_x_at(f"Awning_Right_Gusset_{side}", COL_EXT, gx0, gx1, awn_cy, awn_cz, gusset_pts, "white_matte"))
        ax = (gx0 + gx1) * 0.5
        items.append(
            cylinder_oriented(
                f"Awning_Right_WallRosette_{side}",
                COL_EXT,
                (ax, -0.195, 2.24),
                0.024,
                0.045,
                "brass",
                rot_deg=(90.0, 0.0, 0.0),
                segments=20,
            )
        )
        items.append(
            MeshItem(
                name=f"Awning_Right_TensionRod_{side}",
                collection=COL_EXT,
                kind="tube_curve",
                material="brass",
                loc=(ax, 0.0, 0.0),
                params={
                    "points": [(0.0, -0.20, 2.24), (0.0, awn_y_front - 0.04, awn_z_front)],
                    "radius": 0.013,
                    "segments": 12,
                },
                smooth=True,
            )
        )
        items.append(
            lathe_at(
                f"Awning_Right_SpearFinial_{side}",
                COL_EXT,
                ax,
                awn_y_front - 0.04,
                awn_z_front,
                [(0.0, 0.0), (0.022, 0.008), (0.012, 0.026), (0.024, 0.044), (0.008, 0.088), (0.0, 0.115)],
                "brass",
                segments=20,
                rot_deg=(104.0, 0.0, 0.0),
            )
        )
    items.append(bevel_box_at("Awning_Right_AquaTrim", COL_EXT, 0.39, 3.81, awn_y_front - 0.025, awn_y_front + 0.010, awn_z_front - 0.015, awn_z_front + 0.024, "cyan", bevel=0.005))
    items.append(
        prism_front_y_at(
            "Awning_Right_ScallopedValance",
            COL_EXT,
            2.10,
            awn_y_front - 0.022,
            awn_y_front + 0.004,
            awn_z_front - 0.075,
            scalloped_band_points_2d(3.42, 0.125, scallops=16, scallop_depth=0.044),
            "pink_rose_arch",
        )
    )

    # Tailored Doorway Canopy (wave_sheet in cyan_tile_solid, X=-2.60..-0.40)
    can_depth = 0.72
    can_slope = 25.0
    can_rad = math.radians(can_slope)
    can_run = can_depth * math.cos(can_rad)
    can_drop = can_depth * math.sin(can_rad)
    can_cy = awn_y_attach - can_run * 0.5
    can_cz = awn_z_attach - can_drop * 0.5
    can_y_front = awn_y_attach - can_run
    can_z_front = awn_z_attach - can_drop

    items.append(
        MeshItem(
            name="Awning_Door_WaveCanopy",
            collection=COL_EXT,
            kind="wave_sheet",
            material="cyan_tile_solid",
            loc=(-1.50, can_cy, can_cz),
            params={
                "width": 2.20,
                "depth": can_depth,
                "thick": 0.014,
                "waves": 10,
                "wave_amp": 0.012,
                "slope_deg": can_slope,
                "pinch_z": None,
                "pinch_scale": 0.25,
            },
            smooth=True,
        )
    )
    items.append(bevel_box_at("Awning_Door_WhiteBorder", COL_EXT, -2.61, -0.39, can_y_front - 0.022, can_y_front + 0.010, can_z_front - 0.014, can_z_front + 0.024, "white_matte", bevel=0.005))
    items.append(
        prism_front_y_at(
            "Awning_Door_ScallopedValance",
            COL_EXT,
            -1.50,
            can_y_front - 0.020,
            can_y_front + 0.004,
            can_z_front - 0.065,
            scalloped_band_points_2d(2.20, 0.10, scallops=10, scallop_depth=0.036),
            "pink_rose_arch",
        )
    )
    for side, sx in [("L", -2.58), ("R", -0.42)]:
        items.append(
            MeshItem(
                name=f"Awning_Door_TensionRod_{side}",
                collection=COL_EXT,
                kind="tube_curve",
                material="brass",
                loc=(sx, 0.0, 0.0),
                params={"points": [(0.0, -0.20, 2.56), (0.0, can_y_front - 0.02, can_z_front)], "radius": 0.011, "segments": 10},
                smooth=True,
            )
        )
        items.append(
            lathe_at(
                f"Awning_Door_Finial_{side}",
                COL_EXT,
                sx,
                can_y_front - 0.02,
                can_z_front,
                [(0.0, 0.0), (0.018, 0.008), (0.010, 0.022), (0.018, 0.035), (0.0, 0.075)],
                "brass",
                segments=16,
                rot_deg=(114.0, 0.0, 0.0),
            )
        )

    # 8. Fluted French Sidewalk Planters (Z_PLANTER_SOIL = 0.440m), Brass Carriage Lamps & Oak A-Frame
    for label, pmat in [("L", "pink_blush"), ("R", "cyan_tile_solid")]:
        ps = PLANTER_SPECS[label]
        px, py = ps["x"], ps["y"]
        items.append(
            lathe_at(
                f"Planter_{label}_Foot",
                COL_EXT,
                px,
                py,
                z_street,
                [(0.0, 0.0), (0.225, 0.0), (0.225, 0.035), (0.205, 0.055), (0.195, 0.065), (0.0, 0.065)],
                "white_matte",
                segments=36,
            )
        )
        items.append(
            lathe_at(
                f"Planter_{label}_UrnFluted",
                COL_EXT,
                px,
                py,
                0.065,
                [(0.0, 0.0), (0.195, 0.0), (0.235, 0.14), (0.255, 0.28), (0.248, 0.345), (0.0, 0.345)],
                pmat,
                segments=48,
                flute_count=18,
                flute_amp=0.032,
            )
        )
        items.append(
            lathe_at(
                f"Planter_{label}_BrassCollar",
                COL_EXT,
                px,
                py,
                0.395,
                [(0.0, 0.0), (0.252, 0.0), (0.260, 0.012), (0.252, 0.022), (0.0, 0.022)],
                "brass",
                segments=36,
            )
        )
        items.append(
            lathe_at(
                f"Planter_{label}_Rim",
                COL_EXT,
                px,
                py,
                0.410,
                [(0.208, 0.0), (0.252, 0.0), (0.275, 0.025), (0.275, 0.050), (0.212, 0.050), (0.208, 0.030), (0.208, 0.0)],
                "white_matte",
                segments=36,
            )
        )
        # Soil bed exact top at Z_PLANTER_SOIL = 0.440m (foliage canopy + trunks added by confection-sculpt-v2)
        items.append(cylinder_at(f"Planter_{label}_Soil", COL_EXT, px, py, 0.380, Z_PLANTER_SOIL - 0.380, 0.208, "dark_soil", segments=24))

    # Cast brass gooseneck exterior carriage lamps on piers
    for idx, sx in enumerate([-3.38, 0.00, 3.93]):
        items.append(cylinder_oriented(f"Sconce_Ext_{idx}_Plate", COL_EXT, (sx, -0.195, 2.35), 0.025, 0.068, "brass", rot_deg=(90.0, 0.0, 0.0), segments=24))
        items.append(
            MeshItem(
                name=f"Sconce_Ext_{idx}_Gooseneck",
                collection=COL_EXT,
                kind="tube_curve",
                material="brass",
                loc=(sx, -0.20, 2.35),
                params={"points": [(0.0, 0.0, 0.0), (0.0, -0.11, 0.06), (0.0, -0.17, 0.02), (0.0, -0.18, -0.05)], "radius": 0.011, "segments": 12},
                smooth=True,
            )
        )
        items.append(
            lathe_at(
                f"Sconce_Ext_{idx}_Shade",
                COL_EXT,
                sx,
                -0.38,
                2.24,
                [(0.0, 0.075), (0.035, 0.070), (0.065, 0.045), (0.105, 0.0), (0.095, 0.0), (0.030, 0.058), (0.0, 0.058)],
                "brass",
                segments=24,
            )
        )
        items.append(
            MeshItem(
                name=f"Sconce_Ext_{idx}_Globe",
                collection=COL_EXT,
                kind="sphere",
                material="emissive_warm",
                loc=(sx, -0.38, 2.23),
                params={"radius": 0.056, "segments": 16, "rings": 10},
                smooth=True,
            )
        )

    # Hardwood Oak + Brass A-Frame Easel (X=-0.26, Y=-1.42, Z=0.00)
    ax, ay, ayaw = -0.26, -1.42, -16.0
    tilt = 13.0
    hinge_z = 0.92
    half_spread = 0.24
    for side, sgn, yaw_add in [("F", -1.0, 0.0), ("B", 1.0, 180.0)]:
        panel_cx_off, panel_cy_off = _rot2d(0.0, sgn * (half_spread * 0.48), ayaw)
        items.append(
            MeshItem(
                name=f"AFrame_OakFrame_{side}",
                collection=COL_EXT,
                kind="bevel_box",
                material="oak",
                loc=(ax + panel_cx_off, ay + panel_cy_off, 0.46),
                rot_deg=(-tilt, 0.0, ayaw + yaw_add),
                params={"size": (0.58, 0.034, 0.94), "bevel": 0.006},
                uv_mode="tile",
                uv_scale=(2.4, 2.4),
                smooth=False,
            )
        )
        face_cx_off, face_cy_off = _rot2d(0.0, sgn * (half_spread * 0.48 + 0.020), ayaw)
        items.append(
            MeshItem(
                name=f"AFrame_Poster_{side}",
                collection=COL_EXT,
                kind="box",
                material="sign_aframe_street",
                loc=(ax + face_cx_off, ay + face_cy_off, 0.51),
                rot_deg=(-tilt, 0.0, ayaw + yaw_add),
                params={"size": (0.50, 0.008, 0.75)},
                uv_mode="fit_front",
                smooth=False,
            )
        )
        # Brass corner reinforcement brackets on front easel panel (exact tilted coordinates)
        if side == "F":
            t_rad = math.radians(tilt)
            for ctag, cdx, cdz in [("TL", -0.265, 0.44), ("TR", 0.265, 0.44), ("BL", -0.265, -0.44), ("BR", 0.265, -0.44)]:
                # Rotate local (cdx, -0.015, cdz) around X by -tilt, then around Z by ayaw
                y_tilted = -0.015 * math.cos(t_rad) + cdz * math.sin(t_rad)
                z_tilted = -0.015 * math.sin(t_rad) + cdz * math.cos(t_rad)
                bx_off, by_off = _rot2d(cdx, sgn * (half_spread * 0.48) + y_tilted, ayaw)
                items.append(
                    MeshItem(
                        name=f"AFrame_CornerBrass_{ctag}",
                        collection=COL_EXT,
                        kind="bevel_box",
                        material="brass",
                        loc=(ax + bx_off, ay + by_off, 0.46 + z_tilted),
                        rot_deg=(-tilt, 0.0, ayaw),
                        params={"size": (0.045, 0.014, 0.045), "bevel": 0.002},
                        smooth=False,
                    )
                )
    items.append(
        MeshItem(
            name="AFrame_Top_Hinge",
            collection=COL_EXT,
            kind="bevel_box",
            material="brass",
            loc=(ax, ay, hinge_z),
            rot_deg=(0.0, 0.0, ayaw),
            params={"size": (0.59, 0.048, 0.032), "bevel": 0.004},
            smooth=False,
        )
    )
    items.append(
        MeshItem(
            name="AFrame_Brace_Chain",
            collection=COL_EXT,
            kind="box",
            material="brass",
            loc=(ax, ay, 0.34),
            rot_deg=(0.0, 0.0, ayaw),
            params={"size": (0.52, 0.30, 0.010)},
            smooth=False,
        )
    )

    return items


def _build_interior_shell() -> List[MeshItem]:
    """Sealed walls, oak baseboards, oak-brass aqua tile cap, articulated kitchen door & glimpse,
    4:5 framed menu board, and 3-tier shelving."""
    items: List[MeshItem] = []

    z_street = LAYOUT["Z_STREET"]
    z_floor = LAYOUT["Z_FLOOR"]
    z_ceil = LAYOUT["Z_CEIL"]  # 3.80
    z_fbot = LAYOUT["Z_FASCIA_BOT"]  # 3.18
    x_in_min = LAYOUT["INNER_X_MIN"]  # -4.02
    x_in_max = LAYOUT["INNER_X_MAX"]  # +4.02
    x_out_min = LAYOUT["STORE_X_MIN"]  # -4.20
    x_out_max = LAYOUT["STORE_X_MAX"]  # +4.20
    y_back = LAYOUT["STORE_Y_BACK"]  # 6.80

    # 1. Back Wall Main Section (X=-4.02..+1.82, Y=6.80..6.98)
    items.append(box_at("BackWall_Main_Core", COL_SHELL, x_out_min, 1.82, y_back + 0.018, y_back + 0.18, z_street, z_ceil, "cream_plaster"))
    items.append(
        box_at(
            "BackWall_Aqua_Backsplash",
            COL_SHELL,
            x_in_min,
            1.82,
            y_back,
            y_back + 0.018,
            z_floor,
            2.05,
            "wall_aqua_tiles",
            uv_mode="tile",
            uv_scale=(1.6, 1.6),
        )
    )
    # Chamfered Oak + Brass Dado Trim Cap at Z=2.05..2.095 cleanly dividing ceramic tiles from blush plaster
    items.append(bevel_box_at("BackWall_Dado_OakCap", COL_SHELL, x_in_min, 1.82, y_back - 0.022, y_back + 0.018, 2.05, 2.082, "oak", bevel=0.004, uv_mode="tile", uv_scale=(2.4, 2.4)))
    items.append(box_at("BackWall_Dado_BrassFillet", COL_SHELL, x_in_min, 1.82, y_back - 0.018, y_back + 0.018, 2.082, 2.092, "brass"))
    items.append(box_at("BackWall_Upper_Blush", COL_SHELL, x_in_min, 1.82, y_back, y_back + 0.018, 2.092, z_ceil, "pink_blush"))

    # 2. Detailed Kitchen Back Door (swung open +10 deg) & Illuminated Kitchen Glimpse (X=+1.82..+3.10)
    items.append(box_at("BackWall_Arch_Header", COL_SHELL, 1.82, 3.10, y_back, y_back + 0.18, 2.62, z_ceil, "pink_blush"))
    items.append(box_at("Kitchen_Alcove_Wall_L", COL_SHELL, 1.76, 1.82, y_back + 0.18, 8.16, z_street, 3.12, "wall_aqua_tiles", uv_mode="tile", uv_scale=(1.6, 1.6), cutaway_hide=True))
    items.append(box_at("Kitchen_Alcove_Wall_R", COL_SHELL, 3.10, 3.16, y_back + 0.18, 8.16, z_street, 3.12, "wall_aqua_tiles", uv_mode="tile", uv_scale=(1.6, 1.6), cutaway_hide=True))
    items.append(box_at("Kitchen_Alcove_Wall_Back", COL_SHELL, 1.76, 3.16, 8.14, 8.20, z_street, 3.12, "cream_plaster", cutaway_hide=True))
    items.append(box_at("Kitchen_Alcove_Ceiling", COL_SHELL, 1.76, 3.16, y_back + 0.18, 8.20, 3.10, z_ceil, "white_matte", cutaway_hide=True))

    # Deep cased oak doorframe
    items.append(bevel_box_at("Kitchen_DoorFrame_L", COL_SHELL, 1.82, 1.90, y_back + 0.02, y_back + 0.18, z_floor, 2.54, "oak", bevel=0.005, uv_mode="tile", uv_scale=(2.4, 2.4)))
    items.append(bevel_box_at("Kitchen_DoorFrame_R", COL_SHELL, 3.02, 3.10, y_back + 0.02, y_back + 0.18, z_floor, 2.54, "oak", bevel=0.005, uv_mode="tile", uv_scale=(2.4, 2.4)))
    items.append(bevel_box_at("Kitchen_DoorFrame_Top", COL_SHELL, 1.82, 3.10, y_back + 0.02, y_back + 0.18, 2.54, 2.62, "oak", bevel=0.005, uv_mode="tile", uv_scale=(2.4, 2.4)))

    # Articulated Kitchen Door Leaf hinged at (3.02, y_back + 0.10), cracked open +10.0 deg into kitchen alcove
    k_hx, k_hy, k_ang = 3.02, y_back + 0.10, -10.0  # -10 deg around +Z swings X=-1.12 toward +Y!

    def add_kitchen_door_part(
        tag: str,
        dx0: float,
        dx1: float,
        dy0: float,
        dy1: float,
        za: float,
        zb: float,
        mat: str,
        bevel: float = 0.0,
    ) -> None:
        dcx = (dx0 + dx1) * 0.5
        dcy = (dy0 + dy1) * 0.5
        wx, wy = _rot2d(dcx, dcy, k_ang)
        sx, sy, sz = abs(dx1 - dx0), abs(dy1 - dy0), abs(zb - za)
        kind = "bevel_box" if bevel > 0.0 else "box"
        params: Dict[str, object] = {"size": (sx, sy, sz)}
        if bevel > 0.0:
            params["bevel"] = min(bevel, sx * 0.25, sy * 0.25, sz * 0.25)
        is_wood = mat in ("oak", "oak_dark")
        items.append(
            MeshItem(
                name=f"Kitchen_Door_{tag}",
                collection=COL_SHELL,
                kind=kind,
                material=mat,
                loc=(k_hx + wx, k_hy + wy, (za + zb) * 0.5),
                rot_deg=(0.0, 0.0, k_ang),
                params=params,
                uv_mode="tile" if is_wood else "box",
                uv_scale=(2.4, 2.4) if is_wood else (1.0, 1.0),
                smooth=False,
            )
        )

    # Leaf width = 1.12m (local dx in [-1.12, 0.00])
    add_kitchen_door_part("Stile_L", -1.12, -1.03, -0.025, 0.025, z_floor + 0.005, 2.54, "oak", bevel=0.003)
    add_kitchen_door_part("Stile_R", -0.09, 0.00, -0.025, 0.025, z_floor + 0.005, 2.54, "oak", bevel=0.003)
    add_kitchen_door_part("TopRail", -1.03, -0.09, -0.025, 0.025, 2.43, 2.54, "oak", bevel=0.003)
    add_kitchen_door_part("MidRail", -1.03, -0.09, -0.025, 0.025, 0.94, 1.02, "oak", bevel=0.003)
    add_kitchen_door_part("KickPanel", -1.03, -0.09, -0.020, 0.020, z_floor + 0.005, 0.94, "oak")
    add_kitchen_door_part("BrassKickplate", -1.03, -0.09, -0.024, -0.020, z_floor + 0.005, 0.24, "brass", bevel=0.001)
    for kfi in range(6):
        fx = -0.96 + kfi * 0.16
        add_kitchen_door_part(f"LowerFlute_{kfi}", fx - 0.015, fx + 0.015, -0.026, -0.020, 0.26, 0.92, "oak_dark", bevel=0.002)
    add_kitchen_door_part("FrostedGlass", -1.03, -0.09, -0.008, 0.008, 1.02, 2.43, "glass_frosted")
    add_kitchen_door_part("Muntin_V", -0.575, -0.545, -0.014, 0.014, 1.02, 2.43, "oak")
    add_kitchen_door_part("Muntin_H", -1.03, -0.09, -0.014, 0.014, 1.71, 1.74, "oak")
    add_kitchen_door_part("Escutcheon", -1.08, -1.04, -0.032, -0.025, 0.98, 1.12, "brass", bevel=0.001)
    add_kitchen_door_part("Lever", -1.07, -0.95, -0.062, -0.032, 1.04, 1.06, "brass", bevel=0.003)

    # Illuminated Kitchen Glimpse inside Alcove (Stainless Chef Table + Glowing Bakery Deck Oven)
    items.append(bevel_box_at("Kitchen_PrepTable_Top", COL_SHELL, 1.90, 3.02, 7.36, 7.90, 0.85, 0.89, "chrome", bevel=0.004))
    for ltag, lx, ly in [("FL", 1.94, 7.40), ("FR", 2.98, 7.40), ("BL", 1.94, 7.86), ("BR", 2.98, 7.86)]:
        items.append(cylinder_at(f"Kitchen_PrepTable_Leg_{ltag}", COL_SHELL, lx, ly, z_floor, 0.85 - z_floor, 0.020, "chrome", segments=12))
    items.append(box_at("Kitchen_PrepTable_LowerShelf", COL_SHELL, 1.94, 2.98, 7.40, 7.86, 0.24, 0.26, "chrome"))
    items.append(bevel_box_at("Kitchen_DeckOven_Body", COL_SHELL, 1.92, 3.00, 7.88, 8.14, 0.89, 1.88, "ink_steel", bevel=0.006))
    items.append(box_at("Kitchen_DeckOven_FrontStainless", COL_SHELL, 1.94, 2.98, 7.87, 7.88, 0.92, 1.85, "chrome"))
    for di, dz0 in enumerate([1.02, 1.46]):
        items.append(bevel_box_at(f"Kitchen_DeckOven_WindowFrame_{di}", COL_SHELL, 2.04, 2.88, 7.855, 7.875, dz0, dz0 + 0.24, "ink_steel", bevel=0.003))
        items.append(box_at(f"Kitchen_DeckOven_WindowGlow_{di}", COL_SHELL, 2.06, 2.86, 7.852, 7.860, dz0 + 0.02, dz0 + 0.22, "emissive_warm"))
    items.append(box_at("Kitchen_Alcove_GlowBar", COL_SHELL, 2.00, 2.92, 8.06, 8.14, 2.15, 2.30, "emissive_warm"))

    # 3. Back Wall Right of Archway (X=+3.10..+4.20)
    items.append(box_at("BackWall_Right_Core", COL_SHELL, 3.10, x_out_max, y_back + 0.018, y_back + 0.18, z_street, z_ceil, "cream_plaster"))
    items.append(box_at("BackWall_Right_Lower", COL_SHELL, 3.10, x_in_max, y_back, y_back + 0.018, z_floor, 0.90, "terrazzo_matte", uv_mode="tile", uv_scale=(1.2, 1.2)))
    items.append(box_at("BackWall_Right_Upper", COL_SHELL, 3.10, x_in_max, y_back, y_back + 0.018, 0.90, z_ceil, "pink_blush"))
    items.append(bevel_box_at("BackWall_Right_Baseboard", COL_SHELL, 3.10, x_in_max, y_back - 0.016, y_back, z_floor, 0.16, "oak", bevel=0.003, uv_mode="tile", uv_scale=(2.4, 2.4)))

    # 4. Illuminated Wall Menu Board (1.04m x 1.30m exact 4:5 aspect centered at X=-0.22)
    items.append(box_at("MenuBoard_Backplate", COL_SHELL, -0.74, 0.30, 6.762, 6.80, 1.72, 3.02, "white_matte"))
    items.append(box_at("MenuBoard_Graphic", COL_SHELL, -0.74, 0.30, 6.742, 6.762, 1.72, 3.02, "sign_menu_board", uv_mode="fit_front"))
    items.append(bevel_box_at("MenuBoard_BrassLiner_T", COL_SHELL, -0.75, 0.31, 6.736, 6.765, 3.015, 3.030, "brass", bevel=0.002))
    items.append(bevel_box_at("MenuBoard_BrassLiner_B", COL_SHELL, -0.75, 0.31, 6.736, 6.765, 1.705, 1.720, "brass", bevel=0.002))
    items.append(bevel_box_at("MenuBoard_Frame_Top", COL_SHELL, -0.78, 0.34, 6.725, 6.80, 3.02, 3.065, "pink_rose_arch", bevel=0.006))
    items.append(bevel_box_at("MenuBoard_Frame_Bot", COL_SHELL, -0.78, 0.34, 6.725, 6.80, 1.675, 1.72, "pink_rose_arch", bevel=0.006))
    items.append(bevel_box_at("MenuBoard_Frame_L", COL_SHELL, -0.78, -0.74, 6.725, 6.80, 1.72, 3.02, "pink_rose_arch", bevel=0.006))
    items.append(bevel_box_at("MenuBoard_Frame_R", COL_SHELL, 0.30, 0.34, 6.725, 6.80, 1.72, 3.02, "pink_rose_arch", bevel=0.006))
    items.append(box_at("MenuBoard_LED_Bar", COL_SHELL, -0.68, 0.24, 6.715, 6.742, 3.00, 3.02, "emissive_warm"))
    # Brass gallery picture lamp arm over MenuBoard
    items.append(cylinder_oriented("MenuBoard_PicLight_Hood", COL_SHELL, (-0.22, 6.56, 3.12), 0.56, 0.018, "brass", rot_deg=(0.0, 90.0, 0.0), segments=16))
    for plx in (-0.42, -0.02):
        items.append(
            MeshItem(
                name=f"MenuBoard_PicLight_Arm_{'L' if plx < -0.2 else 'R'}",
                collection=COL_SHELL,
                kind="tube_curve",
                material="brass",
                loc=(plx, 6.80, 3.08),
                params={"points": [(0.0, 0.0, 0.0), (0.0, -0.18, 0.07), (0.0, -0.24, 0.04)], "radius": 0.007, "segments": 8},
                smooth=True,
            )
        )

    # 5. 3 Tiers of Floating Blush Shelving at EXACT Z_SHELF_1/2/3 (Y=6.44..6.80)
    shelf_wings = [("L", -3.65, -1.05), ("CR", 1.00, 1.72), ("FR", 3.15, 3.88)]
    shelf_tops = [("T1", LAYOUT["Z_SHELF_1"]), ("T2", LAYOUT["Z_SHELF_2"]), ("T3", LAYOUT["Z_SHELF_3"])]
    for wname, sx0, sx1 in shelf_wings:
        sw = sx1 - sx0
        sd = 0.36
        scx = (sx0 + sx1) * 0.5
        scy = 6.62
        poly = rounded_corners_rect_2d(sw, sd, r_fl=0.07, r_fr=0.07, r_br=0.0, r_bl=0.0, segs=6)
        for tname, z_top in shelf_tops:
            items.append(prism_z_at(f"Shelf_{wname}_{tname}", COL_SHELL, scx, scy, z_top - 0.04, z_top, poly, "pink_blush_gloss", smooth=False))
            for b_frac in (0.20, 0.80):
                bx = sx0 + sw * b_frac
                items.append(bevel_box_at(f"Shelf_{wname}_{tname}_Bracket_{int(b_frac*100)}", COL_SHELL, bx - 0.016, bx + 0.016, 6.64, 6.80, z_top - 0.068, z_top - 0.04, "brass", bevel=0.003))

    # 6. Left Interior & Side-Window Wall (X=-4.20..-4.02, Y=0.00..6.80)
    items.append(box_at("LeftWall_Front_Dado", COL_SHELL, x_out_min, x_in_min, 0.00, 4.15, z_street, 0.50, "terrazzo_matte", uv_mode="tile", uv_scale=(1.2, 1.2)))
    items.append(bevel_box_at("LeftWall_Front_Sill", COL_SHELL, x_out_min - 0.015, x_in_min + 0.015, 0.00, 4.15, 0.50, 0.54, "terrazzo_polished", bevel=0.006, uv_mode="tile", uv_scale=(1.2, 1.2)))
    items.append(box_at("LeftWall_Front_CornerPier", COL_SHELL, x_out_min, x_in_min, 0.00, 0.15, 0.54, z_fbot, "white_matte"))
    items.extend(
        _build_steel_grid_window(
            "LeftWall_SideWindow",
            COL_SHELL,
            "YZ",
            -4.10,
            0.15,
            4.15,
            0.54,
            z_fbot,
            cols=4,
            rows=3,
            frame_t=0.045,
            mullion_t=0.028,
            depth_t=0.060,
        )
    )
    items.append(box_at("LeftWall_Front_UpperClerestory", COL_SHELL, x_out_min, x_in_min, 0.00, 4.15, z_fbot, z_ceil, "white_matte", cutaway_hide=True))

    # Rear-Left solid pier (Y=4.15..6.80)
    items.append(box_at("LeftWall_Rear_ExtStucco", COL_SHELL, x_out_min, x_in_min - 0.018, 4.15, y_back + 0.18, z_street, z_ceil, "cream_plaster"))
    items.append(box_at("LeftWall_Rear_AquaTiles", COL_SHELL, x_in_min - 0.018, x_in_min, 4.15, y_back, z_floor, 2.05, "wall_aqua_tiles", uv_mode="tile", uv_scale=(1.6, 1.6)))
    items.append(bevel_box_at("LeftWall_Rear_OakCap", COL_SHELL, x_in_min - 0.018, x_in_min + 0.022, 4.15, y_back, 2.05, 2.082, "oak", bevel=0.004, uv_mode="tile", uv_scale=(2.4, 2.4)))
    items.append(box_at("LeftWall_Rear_BrassFillet", COL_SHELL, x_in_min - 0.018, x_in_min + 0.018, 4.15, y_back, 2.082, 2.092, "brass"))
    items.append(box_at("LeftWall_Rear_UpperBlush", COL_SHELL, x_in_min - 0.018, x_in_min, 4.15, y_back, 2.092, z_ceil, "pink_blush"))
    items.append(cylinder_oriented("LeftWall_Sconce_Disc", COL_SHELL, (x_in_min + 0.012, 4.45, 2.25), 0.02, 0.085, "brass", rot_deg=(0.0, 90.0, 0.0), segments=24))
    items.append(MeshItem(name="LeftWall_Sconce_Bulb", collection=COL_SHELL, kind="sphere", material="emissive_warm", loc=(x_in_min + 0.04, 4.45, 2.25), params={"radius": 0.045, "segments": 14, "rings": 10}, smooth=True))

    # 7. Right Interior Wall Architectural Wood Molding Wainscoting (X=+4.02..+4.20, Y=0.00..6.80)
    items.append(box_at("RightWall_Core", COL_SHELL, x_in_max + 0.018, x_out_max, 0.00, y_back + 0.18, z_street, z_ceil, "cream_plaster"))
    items.append(bevel_box_at("RightWall_OakBaseboard", COL_SHELL, x_in_max - 0.016, x_in_max + 0.018, 0.00, y_back, z_floor, 0.16, "oak", bevel=0.004, uv_mode="tile", uv_scale=(2.4, 2.4)))
    items.append(box_at("RightWall_Cyan_Dado", COL_SHELL, x_in_max, x_in_max + 0.018, 0.00, y_back, 0.16, 1.04, "cyan_pale"))
    # Shaker wood picture-frame wainscoting boxes along exposed Right Wall front & back sections
    for sec_tag, y_spans in [("Front", [(0.12, 0.72), (0.78, 1.38), (1.44, 1.98)]), ("Back", [(5.84, 6.28), (6.34, 6.74)])]:
        for wi, (wy0, wy1) in enumerate(y_spans):
            items.append(bevel_box_at(f"RightWall_WainscotFrame_{sec_tag}_{wi}_T", COL_SHELL, x_in_max - 0.014, x_in_max, wy0, wy1, 0.90, 0.95, "cyan_pale", bevel=0.003))
            items.append(bevel_box_at(f"RightWall_WainscotFrame_{sec_tag}_{wi}_B", COL_SHELL, x_in_max - 0.014, x_in_max, wy0, wy1, 0.24, 0.29, "cyan_pale", bevel=0.003))
            items.append(bevel_box_at(f"RightWall_WainscotFrame_{sec_tag}_{wi}_L", COL_SHELL, x_in_max - 0.014, x_in_max, wy0, wy0 + 0.045, 0.29, 0.90, "cyan_pale", bevel=0.003))
            items.append(bevel_box_at(f"RightWall_WainscotFrame_{sec_tag}_{wi}_R", COL_SHELL, x_in_max - 0.014, x_in_max, wy1 - 0.045, wy1, 0.29, 0.90, "cyan_pale", bevel=0.003))
    items.append(bevel_box_at("RightWall_ChairRail_Front", COL_SHELL, x_in_max - 0.025, x_in_max + 0.018, 0.00, 2.00, 1.03, 1.08, "oak", bevel=0.006, uv_mode="tile", uv_scale=(2.4, 2.4)))
    items.append(bevel_box_at("RightWall_ChairRail_Back", COL_SHELL, x_in_max - 0.025, x_in_max + 0.018, 5.80, y_back, 1.03, 1.08, "oak", bevel=0.006, uv_mode="tile", uv_scale=(2.4, 2.4)))
    items.append(box_at("RightWall_Upper_Stripes", COL_SHELL, x_in_max, x_in_max + 0.018, 0.00, y_back, 1.08, z_ceil, "wall_pink_stripes", uv_mode="tile", uv_scale=(0.8, 0.8)))

    return items


def _build_roof_and_ceiling() -> List[MeshItem]:
    """Recessed perimeter ceiling cove, mezzanine light well, oak rafters, and black-steel track lights (ALL cutaway_hide=True)."""
    items: List[MeshItem] = []
    z_ceil = LAYOUT["Z_CEIL"]  # 3.80

    # 1. Stepped Ceiling Soffits & Perimeter Recessed Indirect Warm LED Cove
    items.append(box_at("Ceiling_Soffit_Back", COL_ROOF, -4.20, 4.20, 3.90, 6.98, z_ceil, 3.94, "white_matte", cutaway_hide=True))
    items.append(box_at("Ceiling_Soffit_Left", COL_ROOF, -4.20, -2.20, 0.00, 3.90, z_ceil, 3.94, "white_matte", cutaway_hide=True))
    items.append(box_at("Ceiling_Soffit_Right", COL_ROOF, 1.80, 4.20, 0.00, 3.90, z_ceil, 3.94, "white_matte", cutaway_hide=True))
    items.append(box_at("Ceiling_Soffit_Front", COL_ROOF, -2.20, 1.80, 0.00, 0.45, z_ceil, 3.94, "white_matte", cutaway_hide=True))

    # Recessed perimeter cove drop lip + warm indirect cove glow strips
    items.append(bevel_box_at("Ceiling_CoveDrop_Back", COL_ROOF, -3.98, 3.98, 6.46, 6.78, 3.68, z_ceil, "white_matte", bevel=0.005, cutaway_hide=True))
    items.append(box_at("Ceiling_CoveLED_Back", COL_ROOF, -3.90, 3.90, 6.44, 6.47, 3.74, 3.77, "emissive_warm", cutaway_hide=True))
    items.append(bevel_box_at("Ceiling_CoveDrop_Right", COL_ROOF, 3.70, 4.00, 0.10, 6.46, 3.68, z_ceil, "white_matte", bevel=0.005, cutaway_hide=True))
    items.append(box_at("Ceiling_CoveLED_Right", COL_ROOF, 3.68, 3.71, 0.15, 6.40, 3.74, 3.77, "emissive_warm", cutaway_hide=True))

    # 2. Mezzanine Light Well & Oak Clerestory Transoms
    items.append(box_at("Mezz_Well_Wall_L", COL_ROOF, -2.28, -2.20, 0.45, 3.90, z_ceil, 4.35, "white_matte", cutaway_hide=True))
    items.append(box_at("Mezz_Well_Wall_R", COL_ROOF, 1.80, 1.88, 0.45, 3.90, z_ceil, 4.35, "white_matte", cutaway_hide=True))
    items.append(box_at("Mezz_Well_Wall_Front", COL_ROOF, -2.20, 1.80, 0.37, 0.45, z_ceil, 4.35, "white_matte", cutaway_hide=True))
    items.append(box_at("Mezz_Well_Wall_Back", COL_ROOF, -2.20, 1.80, 3.90, 3.98, 4.28, 4.38, "white_matte", cutaway_hide=True))

    items.append(bevel_box_at("Mezz_Clerestory_Frame_Bot", COL_ROOF, -2.18, 1.78, 3.87, 3.95, 3.80, 3.85, "oak", bevel=0.004, uv_mode="tile", uv_scale=(2.4, 2.4), cutaway_hide=True))
    items.append(bevel_box_at("Mezz_Clerestory_Frame_Top", COL_ROOF, -2.18, 1.78, 3.87, 3.95, 4.24, 4.29, "oak", bevel=0.004, uv_mode="tile", uv_scale=(2.4, 2.4), cutaway_hide=True))
    for i in range(6):
        mx = -2.16 + i * (3.92 / 5.0)
        items.append(bevel_box_at(f"Mezz_Clerestory_Mullion_{i}", COL_ROOF, mx - 0.025, mx + 0.025, 3.87, 3.95, 3.85, 4.24, "oak", bevel=0.003, uv_mode="tile", uv_scale=(2.4, 2.4), cutaway_hide=True))
    items.append(box_at("Mezz_Clerestory_Glass", COL_ROOF, -2.14, 1.74, 3.90, 3.92, 3.85, 4.24, "glass_frosted", cutaway_hide=True))
    items.append(box_at("Mezz_Clerestory_Glow", COL_ROOF, -2.05, 1.65, 3.96, 4.02, 3.92, 4.18, "emissive_warm", cutaway_hide=True))

    # 3. 6 Beveled Oak Timber Ceiling Rafters + Collector Beam
    items.append(bevel_box_at("Ceiling_Oak_CollectorBeam", COL_ROOF, 1.66, 1.82, 0.15, 5.45, 3.63, 3.79, "oak", bevel=0.006, uv_mode="tile", uv_scale=(2.4, 2.4), cutaway_hide=True))
    items.append(
        MeshItem(
            name="Ceiling_Oak_DiagBrace",
            collection=COL_ROOF,
            kind="bevel_box",
            material="oak",
            loc=(1.74, 3.20, 3.56),
            rot_deg=(0.0, 0.0, 14.0),
            params={"size": (0.11, 3.60, 0.14), "bevel": 0.005},
            uv_mode="tile",
            uv_scale=(2.4, 2.4),
            cutaway_hide=True,
            smooth=False,
        )
    )
    for idx, ry in enumerate([0.80, 1.65, 2.50, 3.35, 4.20, 5.05]):
        items.append(bevel_box_at(f"Ceiling_Oak_Rafter_{idx+1}", COL_ROOF, 1.82, 3.70, ry - 0.055, ry + 0.055, 3.65, 3.79, "oak", bevel=0.006, uv_mode="tile", uv_scale=(2.4, 2.4), cutaway_hide=True))

    # 4. Two Matte Black Steel Architectural Track-Light Rails carrying 8 Swivel Spotlights
    # Rail 1 (Counter / Vitrine / Menu Board): X=-2.20..+1.50, Y=2.60, Z=3.75..3.80
    items.append(box_at("TrackLight_Rail_Counter", COL_ROOF, -2.20, 1.50, 2.58, 2.62, 3.75, 3.80, "ink_steel", cutaway_hide=True))
    counter_spots = [
        (-1.80, 2.60, (35.0, 0.0, 10.0)),   # aimed at Melon/Banoffee vitrine
        (-0.85, 2.60, (38.0, 0.0, 0.0)),    # aimed at Petite vitrine
        (0.15, 2.60, (25.0, 0.0, -5.0)),    # aimed at Menu Board
        (1.15, 2.60, (36.0, 0.0, 5.0)),     # aimed at POS & House boxes
    ]
    for si, (sx, sy, srot) in enumerate(counter_spots):
        items.append(box_at(f"TrackSpot_C{si}_Stem", COL_ROOF, sx - 0.015, sx + 0.015, sy - 0.015, sy + 0.015, 3.69, 3.75, "ink_steel", cutaway_hide=True))
        items.append(cylinder_oriented(f"TrackSpot_C{si}_Yoke", COL_ROOF, (sx, sy, 3.66), 0.018, 0.022, "brass", rot_deg=(0.0, 90.0, srot[2]), segments=14, cutaway_hide=True))
        items.append(cylinder_oriented(f"TrackSpot_C{si}_Can", COL_ROOF, (sx, sy, 3.61), 0.115, 0.036, "ink_steel", rot_deg=srot, segments=18, cutaway_hide=True))
        rx, ry, rz = (math.radians(a) for a in srot)
        # Rotate (0, 0, -0.056) via Rz*Ry*Rx
        vx, vy, vz = 0.0, 0.056 * math.sin(rx), -0.056 * math.cos(rx)
        vx2, vz2 = vx * math.cos(ry) + vz * math.sin(ry), -vx * math.sin(ry) + vz * math.cos(ry)
        lx_off = vx2 * math.cos(rz) - vy * math.sin(rz)
        ly_off = vx2 * math.sin(rz) + vy * math.cos(rz)
        items.append(cylinder_oriented(f"TrackSpot_C{si}_Lens", COL_ROOF, (sx + lx_off, sy + ly_off, 3.61 + vz2), 0.008, 0.030, "emissive_warm", rot_deg=srot, segments=16, cutaway_hide=True))

    # Rail 2 (Cafe / Espresso / Photospot Wall): X=+2.28, Y=1.45..5.25, Z=3.60..3.65 (flush under oak rafters!)
    items.append(box_at("TrackLight_Rail_Cafe", COL_ROOF, 2.26, 2.30, 1.45, 5.25, 3.60, 3.65, "ink_steel", cutaway_hide=True))
    cafe_spots = [
        (2.28, 1.95, (0.0, -35.0, 0.0)),    # aimed +X at Bistro Table 1 / Posters
        (2.28, 3.00, (0.0, -38.0, 0.0)),    # aimed +X at Neon Slogan / Banquette
        (2.28, 4.55, (0.0, -35.0, 0.0)),    # aimed +X at Bistro Table 2
        (2.28, 5.15, (32.0, 28.0, 0.0)),    # aimed -X/+Y at Espresso Bar / Kitchen Door
    ]
    for si, (sx, sy, srot) in enumerate(cafe_spots):
        items.append(box_at(f"TrackSpot_R{si}_Stem", COL_ROOF, sx - 0.015, sx + 0.015, sy - 0.015, sy + 0.015, 3.54, 3.60, "ink_steel", cutaway_hide=True))
        items.append(cylinder_oriented(f"TrackSpot_R{si}_Yoke", COL_ROOF, (sx, sy, 3.51), 0.018, 0.022, "brass", rot_deg=(90.0, 0.0, 0.0), segments=14, cutaway_hide=True))
        items.append(cylinder_oriented(f"TrackSpot_R{si}_Can", COL_ROOF, (sx, sy, 3.46), 0.115, 0.036, "ink_steel", rot_deg=srot, segments=18, cutaway_hide=True))
        rx, ry, rz = (math.radians(a) for a in srot)
        vx, vy, vz = 0.0, 0.056 * math.sin(rx), -0.056 * math.cos(rx)
        vx2, vz2 = vx * math.cos(ry) + vz * math.sin(ry), -vx * math.sin(ry) + vz * math.cos(ry)
        lx_off = vx2 * math.cos(rz) - vy * math.sin(rz)
        ly_off = vx2 * math.sin(rz) + vy * math.cos(rz)
        items.append(cylinder_oriented(f"TrackSpot_R{si}_Lens", COL_ROOF, (sx + lx_off, sy + ly_off, 3.46 + vz2), 0.008, 0.030, "emissive_warm", rot_deg=srot, segments=16, cutaway_hide=True))

    # 5. Watertight Roof Deck, Skylight & Parapet Coping
    items.append(box_at("Roof_Deck_Back", COL_ROOF, -4.22, 4.22, 3.90, 6.98, 3.94, 4.08, "white_matte", cutaway_hide=True))
    items.append(box_at("Roof_Deck_Left", COL_ROOF, -4.22, -2.20, 0.00, 3.90, 3.94, 4.08, "white_matte", cutaway_hide=True))
    items.append(box_at("Roof_Deck_Right", COL_ROOF, 1.80, 4.22, 0.00, 3.90, 3.94, 4.08, "white_matte", cutaway_hide=True))
    items.append(box_at("Roof_Deck_Front", COL_ROOF, -2.20, 1.80, 0.00, 0.45, 3.94, 4.08, "white_matte", cutaway_hide=True))
    items.append(box_at("Roof_LightWell_Skylight", COL_ROOF, -2.26, 1.86, 0.39, 3.96, 4.35, 4.42, "glass_frosted", cutaway_hide=True))
    items.append(bevel_box_at("Roof_Parapet_L", COL_ROOF, -4.26, -4.12, 0.00, 7.00, 4.08, 4.18, "pink_deep", bevel=0.006, cutaway_hide=True))
    items.append(bevel_box_at("Roof_Parapet_R", COL_ROOF, 4.12, 4.26, 0.00, 7.00, 4.08, 4.18, "pink_deep", bevel=0.006, cutaway_hide=True))
    items.append(bevel_box_at("Roof_Parapet_Back", COL_ROOF, -4.26, 4.26, 6.86, 7.02, 4.08, 4.18, "pink_deep", bevel=0.006, cutaway_hide=True))

    return items


def _build_counters_and_lighting() -> List[MeshItem]:
    """L-shaped terrazzo counter, refrigerated vitrine + marble-brass risers, rear espresso bar +
    2-group La Marzocco machine & burr grinder, 3 lathe pendants, & starburst chandelier."""
    items: List[MeshItem] = []

    z_floor = LAYOUT["Z_FLOOR"]              # 0.08
    z_cnt_top = LAYOUT["Z_COUNTER_TOP"]      # 0.94
    z_vit_bot = LAYOUT["Z_VITRINE_BOTTOM"]   # 0.96
    z_vit_mid = LAYOUT["Z_VITRINE_MID"]      # 1.24
    z_vit_top = LAYOUT["Z_VITRINE_TOP"]      # 1.54
    z_rear_top = LAYOUT["Z_REAR_BAR_TOP"]    # 0.90

    cx0, cx1 = LAYOUT["COUNTER_X_MIN"], LAYOUT["COUNTER_X_MAX"]  # -1.96, +1.66
    cy0, cy1 = LAYOUT["COUNTER_Y_MIN"], LAYOUT["COUNTER_Y_MAX"]  # 3.56, 4.44
    vx0, vx1 = LAYOUT["VITRINE_X_MIN"], LAYOUT["VITRINE_X_MAX"]  # -1.92, +0.44

    # 1. Main L-Shaped Cream Terrazzo Counter & Return Service Wing
    items.append(box_at("Counter_Main_ToeKick", COL_COUNTER, cx0 + 0.06, cx1 - 0.06, cy0 + 0.06, cy1 - 0.04, z_floor, 0.15, "ink_steel"))
    items.append(box_at("Counter_Wing_ToeKick", COL_COUNTER, cx0 + 0.06, -1.20, cy1 - 0.04, 5.41, z_floor, 0.15, "ink_steel"))

    body_poly = rounded_corners_rect_2d(cx1 - cx0, cy1 - cy0, r_fl=0.14, r_fr=0.14, r_br=0.10, r_bl=0.0, segs=6)
    items.append(prism_z_at("Counter_Main_Body", COL_COUNTER, (cx0 + cx1) * 0.5, (cy0 + cy1) * 0.5, 0.15, 0.90, body_poly, "terrazzo_matte", uv_mode="tile", uv_scale=(1.2, 1.2)))
    items.append(box_at("Counter_Wing_Body", COL_COUNTER, cx0, -1.16, cy1, 5.45, 0.15, 0.90, "terrazzo_matte", uv_mode="tile", uv_scale=(1.2, 1.2)))

    top_poly = rounded_corners_rect_2d((cx1 - cx0) + 0.04, (cy1 - cy0) + 0.04, r_fl=0.15, r_fr=0.15, r_br=0.11, r_bl=0.0, segs=6)
    items.append(prism_z_at("Counter_Main_TopSlab", COL_COUNTER, (cx0 + cx1) * 0.5, (cy0 + cy1) * 0.5, 0.90, z_cnt_top, top_poly, "terrazzo_polished", uv_mode="tile", uv_scale=(1.2, 1.2)))
    items.append(bevel_box_at("Counter_Wing_TopSlab", COL_COUNTER, cx0 - 0.02, -1.14, cy1 + 0.02, 5.47, 0.90, z_cnt_top, "terrazzo_polished", bevel=0.005, uv_mode="tile", uv_scale=(1.2, 1.2)))

    items.append(box_at("Counter_Vent_Frame", COL_COUNTER, -1.65, 0.30, cy1, cy1 + 0.015, 0.24, 0.56, "chrome"))
    for si in range(6):
        sz = 0.28 + si * 0.045
        items.append(box_at(f"Counter_Vent_Slat_{si}", COL_COUNTER, -1.60, 0.25, cy1 + 0.015, cy1 + 0.024, sz, sz + 0.015, "ink_steel"))
    for di, (dx0, dx1) in enumerate([(0.48, 0.98), (1.02, 1.52)]):
        items.append(bevel_box_at(f"Counter_POS_CabDoor_{di}", COL_COUNTER, dx0, dx1, cy1, cy1 + 0.016, 0.20, 0.84, "oak", bevel=0.004, uv_mode="tile", uv_scale=(2.4, 2.4)))
        items.append(bevel_box_at(f"Counter_POS_CabPull_{di}", COL_COUNTER, dx0 + 0.04, dx0 + 0.06, cy1 + 0.016, cy1 + 0.032, 0.68, 0.78, "brass", bevel=0.002))
    items.append(bevel_box_at("Counter_Wing_CabDoor", COL_COUNTER, -1.16, -1.144, 4.58, 5.36, 0.20, 0.84, "oak", bevel=0.004, uv_mode="tile", uv_scale=(2.4, 2.4)))

    # 2. Precision Refrigerated Glass Vitrine (X=-1.92..+0.44, Y=3.58..4.40, Z=0.94..1.54)
    vy0, vy1 = 3.58, 4.40
    rail_t = 0.022
    items.append(box_at("Vitrine_ColdBed_Base", COL_COUNTER, vx0 + 0.02, vx1 - 0.02, vy0 + 0.02, vy1 - 0.02, z_cnt_top, 0.954, "chrome"))
    # Perforated cold-air return grille along rear cold deck
    items.append(box_at("Vitrine_ColdAir_Grille", COL_COUNTER, vx0 + 0.05, vx1 - 0.05, 4.30, 4.375, 0.954, 0.960, "ink_steel"))
    for gi in range(18):
        gx = (vx0 + 0.08) + gi * ((vx1 - vx0 - 0.16) / 17.0)
        items.append(box_at(f"Vitrine_ColdAir_Bar_{gi:02d}", COL_COUNTER, gx - 0.010, gx + 0.010, 4.305, 4.37, 0.959, 0.962, "chrome"))

    for zname, tx0, tx1 in [("Celebration", -1.84, -0.50), ("Petite", -0.44, 0.39)]:
        items.append(box_at(f"Vitrine_TrayRim_{zname}", COL_COUNTER, tx0, tx1, 3.68, 4.28, 0.954, z_vit_bot - 0.001, "brass"))
        items.append(box_at(f"Vitrine_TrayMat_{zname}", COL_COUNTER, tx0 + 0.015, tx1 - 0.015, 3.695, 4.265, 0.955, z_vit_bot, "white_ceramic"))

    for zname, zb, zt in [("Bot", z_cnt_top, z_cnt_top + rail_t), ("Top", z_vit_top - rail_t, z_vit_top)]:
        items.append(bevel_box_at(f"Vitrine_Rail_{zname}_Front", COL_COUNTER, vx0, vx1, vy0, vy0 + rail_t, zb, zt, "chrome", bevel=0.003))
        items.append(bevel_box_at(f"Vitrine_Rail_{zname}_Back", COL_COUNTER, vx0, vx1, vy1 - rail_t, vy1, zb, zt, "chrome", bevel=0.003))
        items.append(bevel_box_at(f"Vitrine_Rail_{zname}_Left", COL_COUNTER, vx0, vx0 + rail_t, vy0 + rail_t, vy1 - rail_t, zb, zt, "chrome", bevel=0.003))
        items.append(bevel_box_at(f"Vitrine_Rail_{zname}_Right", COL_COUNTER, vx1 - rail_t, vx1, vy0 + rail_t, vy1 - rail_t, zb, zt, "chrome", bevel=0.003))
    for ptag, px in [("FL", vx0), ("FC", -0.47 - rail_t * 0.5), ("FR", vx1 - rail_t)]:
        items.append(bevel_box_at(f"Vitrine_Post_{ptag}", COL_COUNTER, px, px + rail_t, vy0, vy0 + rail_t, z_cnt_top + rail_t, z_vit_top - rail_t, "chrome", bevel=0.002))
    for ptag, px in [("BL", vx0), ("BC", -0.47 - rail_t * 0.5), ("BR", vx1 - rail_t)]:
        items.append(bevel_box_at(f"Vitrine_Post_{ptag}", COL_COUNTER, px, px + rail_t, vy1 - rail_t, vy1, z_cnt_top + rail_t, z_vit_top - rail_t, "chrome", bevel=0.002))

    items.append(box_at("Vitrine_Glass_Front", COL_COUNTER, vx0 + rail_t, vx1 - rail_t, vy0 + 0.006, vy0 + 0.016, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))
    items.append(box_at("Vitrine_Glass_Top", COL_COUNTER, vx0 + rail_t, vx1 - rail_t, vy0 + rail_t, vy1 - rail_t, z_vit_top - 0.016, z_vit_top - 0.006, "glass_clear"))
    items.append(box_at("Vitrine_Glass_Left", COL_COUNTER, vx0 + 0.006, vx0 + 0.016, vy0 + rail_t, vy1 - rail_t, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))
    items.append(box_at("Vitrine_Glass_Right", COL_COUNTER, vx1 - 0.016, vx1 - 0.006, vy0 + rail_t, vy1 - rail_t, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))
    items.append(box_at("Vitrine_Glass_BackSlide_L", COL_COUNTER, vx0 + rail_t, -0.43, vy1 - 0.018, vy1 - 0.010, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))
    items.append(box_at("Vitrine_Glass_BackSlide_R", COL_COUNTER, -0.51, vx1 - rail_t, vy1 - 0.010, vy1 - 0.002, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))

    items.append(box_at("Vitrine_MidShelf_Glass", COL_COUNTER, -1.88, 0.40, 3.90, 4.34, z_vit_mid - 0.014, z_vit_mid, "glass_clear"))
    for bidx, bx in enumerate([-1.82, -0.47, 0.34]):
        items.append(box_at(f"Vitrine_MidShelf_Bracket_{bidx}", COL_COUNTER, bx - 0.012, bx + 0.012, 4.33, 4.38, z_vit_mid - 0.048, z_vit_mid - 0.014, "chrome"))
    items.append(box_at("Vitrine_LED_Bar", COL_COUNTER, -1.86, 0.38, 3.59, 3.63, z_vit_top - 0.036, z_vit_top - 0.016, "emissive_warm"))

    # Lower Vitrine Flat Brass-Trimmed Marble Risers
    for rname, rx0, rx1, ry0, ry1, z_top in [
        ("Vitrine_Riser_Bot_Center", -1.33, -0.97, 3.80, 4.16, 0.985),
        ("Vitrine_Riser_Bot_PetiteRear", -0.43, 0.16, 4.02, 4.29, 1.000),
    ]:
        items.append(box_at(f"{rname}_BrassSkirt", COL_COUNTER, rx0, rx1, ry0, ry1, z_vit_bot, z_top - 0.008, "brass"))
        items.append(bevel_box_at(f"{rname}_MarbleTop", COL_COUNTER, rx0 - 0.004, rx1 + 0.004, ry0 - 0.004, ry1 + 0.004, z_top - 0.008, z_top, "white_ceramic", bevel=0.002))

    # Upper Glass Shelf: 4 x 18.0 deg Tilted Marble-Brass Pastry Tray Risers
    tilt_deg = float(VITRINE_RISER_SPECS["upper_tilt_deg"])
    tilt_rad = math.radians(tilt_deg)
    riser_d = float(VITRINE_RISER_SPECS["upper_depth"])  # 0.280m
    wedge_d = riser_d * math.cos(tilt_rad)               # 0.26630m
    wedge_h = riser_d * math.sin(tilt_rad)               # 0.08653m
    riser_cy = 4.120
    slab_t = 0.012
    slope_mid_y = riser_cy
    slope_mid_z = z_vit_mid + wedge_h * 0.5
    slab_cx_off_y = -0.5 * slab_t * math.sin(tilt_rad)
    slab_cx_off_z = +0.5 * slab_t * math.cos(tilt_rad)
    lip_local_y = -riser_d * 0.5 + 0.005
    lip_y = float(VITRINE_RISER_SPECS["upper_pivot_y"]) + lip_local_y * math.cos(tilt_rad) - 0.003 * math.sin(tilt_rad)
    lip_z = float(VITRINE_RISER_SPECS["upper_pivot_z"]) + lip_local_y * math.sin(tilt_rad) + 0.003 * math.cos(tilt_rad)

    for rspec in VITRINE_RISER_SPECS["upper_risers"]:  # type: ignore[attr-defined]
        tag = rspec["tag"]
        rcx = float(rspec["cx"])
        rw = float(rspec["width"])
        items.append(
            MeshItem(
                name=f"Vitrine_Riser_Mid_{tag}_Cradle",
                collection=COL_COUNTER,
                kind="wedge",
                material="brass",
                loc=(rcx, riser_cy, z_vit_mid + wedge_h * 0.5),
                params={"size": (rw - 0.02, wedge_d, wedge_h)},
                smooth=False,
            )
        )
        items.append(
            MeshItem(
                name=f"Vitrine_Riser_Mid_{tag}_Marble",
                collection=COL_COUNTER,
                kind="bevel_box",
                material="white_ceramic",
                loc=(rcx, slope_mid_y + slab_cx_off_y, slope_mid_z + slab_cx_off_z),
                rot_deg=(tilt_deg, 0.0, 0.0),
                params={"size": (rw, riser_d, slab_t), "bevel": 0.002},
                smooth=False,
            )
        )
        items.append(
            MeshItem(
                name=f"Vitrine_Riser_Mid_{tag}_FrontLip",
                collection=COL_COUNTER,
                kind="bevel_box",
                material="brass",
                loc=(rcx, lip_y, lip_z),
                rot_deg=(tilt_deg, 0.0, 0.0),
                params={"size": (rw, 0.008, 0.014), "bevel": 0.002},
                smooth=False,
            )
        )

    # 3. Behind-Counter L-Shaped Espresso & Pastry Atelier (Z=0.08..0.90 = Z_REAR_BAR_TOP)
    # Main rear bar run X=-4.00..+1.65, Y=6.05..6.78
    items.append(box_at("RearBar_Main_ToeKick", COL_COUNTER, -4.00, 1.63, 6.10, 6.78, z_floor, 0.16, "ink_steel"))
    items.append(box_at("RearBar_Main_Carcass", COL_COUNTER, -4.00, 1.65, 6.07, 6.78, 0.16, 0.86, "oak", uv_mode="tile", uv_scale=(2.4, 2.4)))
    items.append(
        bevel_box_at(
            "RearBar_Main_Worktop",
            COL_COUNTER,
            -4.00,
            1.65,
            6.03,
            6.78,
            0.86,
            z_rear_top,
            "terrazzo_polished",
            bevel=0.005,
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )
    items.append(bevel_box_at("RearBar_Main_SplashRail", COL_COUNTER, -4.00, 1.65, 6.74, 6.78, z_rear_top, z_rear_top + 0.08, "chrome", bevel=0.003))

    # 7 Oak shaker cabinet bays facing -Y along main rear bar
    n_rbays = 7
    rb_x0, rb_x1 = -3.96, 1.61
    rb_w = (rb_x1 - rb_x0) / n_rbays
    for bi in range(n_rbays):
        dx0 = rb_x0 + bi * rb_w + 0.010
        dx1 = rb_x0 + (bi + 1) * rb_w - 0.010
        items.append(bevel_box_at(f"RearBar_Door_{bi}_Frame", COL_COUNTER, dx0, dx1, 6.056, 6.072, 0.18, 0.84, "oak", bevel=0.003, uv_mode="tile", uv_scale=(2.4, 2.4)))
        items.append(bevel_box_at(f"RearBar_Door_{bi}_Panel", COL_COUNTER, dx0 + 0.045, dx1 - 0.045, 6.052, 6.058, 0.225, 0.795, "oak_dark", bevel=0.002, uv_mode="tile", uv_scale=(2.4, 2.4)))
        kx = dx1 - 0.065 if bi % 2 == 0 else dx0 + 0.065
        items.append(
            lathe_at(
                f"RearBar_Door_{bi}_Knob",
                COL_COUNTER,
                kx,
                6.052,
                0.76,
                [(0.0, 0.0), (0.008, 0.0), (0.006, 0.012), (0.013, 0.018), (0.013, 0.025), (0.0, 0.025)],
                "brass",
                segments=14,
                rot_deg=(90.0, 0.0, 0.0),
            )
        )

    # Left L-Return Prep Wing X=-4.00..-3.30, Y=4.85..6.03
    items.append(box_at("RearBar_Wing_ToeKick", COL_COUNTER, -4.00, -3.35, 4.87, 6.05, z_floor, 0.16, "ink_steel"))
    items.append(box_at("RearBar_Wing_Carcass", COL_COUNTER, -4.00, -3.32, 4.85, 6.05, 0.16, 0.86, "oak", uv_mode="tile", uv_scale=(2.4, 2.4)))
    items.append(
        bevel_box_at(
            "RearBar_Wing_Worktop",
            COL_COUNTER,
            -4.00,
            -3.30,
            4.85,
            6.03,
            0.86,
            z_rear_top,
            "terrazzo_polished",
            bevel=0.005,
            uv_mode="tile",
            uv_scale=(1.2, 1.2),
        )
    )
    for wbi, (wy0, wy1) in enumerate([(4.89, 5.44), (5.48, 6.01)]):
        items.append(bevel_box_at(f"RearBar_WingDoor_{wbi}", COL_COUNTER, -3.32, -3.302, wy0, wy1, 0.18, 0.84, "oak", bevel=0.003, uv_mode="tile", uv_scale=(2.4, 2.4)))
        items.append(
            lathe_at(
                f"RearBar_WingKnob_{wbi}",
                COL_COUNTER,
                -3.302,
                wy1 - 0.06,
                0.76,
                [(0.0, 0.0), (0.008, 0.0), (0.013, 0.022), (0.0, 0.025)],
                "brass",
                segments=14,
                rot_deg=(0.0, 90.0, 0.0),
            )
        )

    # 4. Sculpted Rose-Pink, Porcelain-Cream & Mirror-Chrome 2-Group La Marzocco Espresso Machine (X=-3.05, Y=6.36, Z=0.90)
    ex, ey = -3.05, 6.36
    # Feet + drip tray + perforated 20-bar chrome grille + porcelain/chrome chassis + rose-pink side cheeks
    for fx in (ex - 0.30, ex + 0.30):
        for fy in (ey - 0.18, ey + 0.18):
            items.append(cylinder_at(f"Espresso_Foot_{int(fx*100)}_{int(fy*100)}", COL_COUNTER, fx, fy, z_rear_top, 0.022, 0.018, "ink_steel", segments=14))
    items.append(bevel_box_at("Espresso_DripTray", COL_COUNTER, ex - 0.33, ex + 0.33, ey - 0.24, ey - 0.08, 0.922, 0.975, "white_ceramic", bevel=0.004))
    items.append(bevel_box_at("Espresso_DripLip", COL_COUNTER, ex - 0.332, ex + 0.332, ey - 0.244, ey - 0.228, 0.964, 0.978, "chrome", bevel=0.002))
    items.append(box_at("Espresso_DripPan", COL_COUNTER, ex - 0.31, ex + 0.31, ey - 0.23, ey - 0.09, 0.972, 0.976, "ink_steel"))
    for dbi in range(20):
        dbx = (ex - 0.295) + dbi * (0.590 / 19.0)
        items.append(box_at(f"Espresso_DripGrateBar_{dbi:02d}", COL_COUNTER, dbx - 0.009, dbx + 0.009, ey - 0.226, ey - 0.094, 0.976, 0.982, "chrome"))
    items.append(bevel_box_at("Espresso_CoreBody", COL_COUNTER, ex - 0.31, ex + 0.31, ey - 0.09, ey + 0.23, 0.922, 1.310, "white_ceramic", bevel=0.008))
    items.append(bevel_box_at("Espresso_FrontApron", COL_COUNTER, ex - 0.29, ex + 0.29, ey - 0.098, ey - 0.085, 0.980, 1.150, "pink_blush_gloss", bevel=0.003))
    items.append(bevel_box_at("Espresso_BackPlate", COL_COUNTER, ex - 0.30, ex + 0.30, ey + 0.225, ey + 0.244, 0.98, 1.295, "pink_rose_arch", bevel=0.004))
    items.append(bevel_box_at("Espresso_BoilerDome", COL_COUNTER, ex - 0.28, ex + 0.28, ey + 0.19, ey + 0.246, 1.295, 1.352, "chrome", bevel=0.008))
    for sgn, stag in [(-1.0, "L"), (1.0, "R")]:
        sx0 = ex + (0.31 if sgn > 0 else -0.355)
        sx1 = ex + (0.355 if sgn > 0 else -0.31)
        items.append(bevel_box_at(f"Espresso_PinkCheek_{stag}", COL_COUNTER, sx0, sx1, ey - 0.22, ey + 0.23, 0.94, 1.305, "pink_rose_arch", bevel=0.010))
        ax0, ax1 = (sx1 - 0.006, sx1 + 0.008) if sgn > 0 else (sx0 - 0.008, sx0 + 0.006)
        items.append(bevel_box_at(f"Espresso_PinkAccent_{stag}", COL_COUNTER, ax0, ax1, ey - 0.14, ey + 0.17, 1.01, 1.24, "pink_blush_gloss", bevel=0.004))
        items.append(bevel_box_at(f"Espresso_BrassTrim_{stag}", COL_COUNTER, ax0, ax1, ey - 0.21, ey + 0.22, 0.942, 0.956, "brass", bevel=0.002))
    items.append(bevel_box_at("Espresso_GroupHood", COL_COUNTER, ex - 0.31, ex + 0.31, ey - 0.21, ey - 0.08, 1.15, 1.296, "white_ceramic", bevel=0.007))
    items.append(bevel_box_at("Espresso_HoodCrown", COL_COUNTER, ex - 0.312, ex + 0.312, ey - 0.212, ey - 0.08, 1.294, 1.312, "chrome", bevel=0.004))
    items.append(bevel_box_at("Espresso_WishBadge", COL_COUNTER, ex - 0.065, ex + 0.065, ey - 0.218, ey - 0.208, 1.272, 1.298, "brass", bevel=0.002))
    items.append(box_at("Espresso_WishBadge_Inlay", COL_COUNTER, ex - 0.052, ex + 0.052, ey - 0.220, ey - 0.216, 1.278, 1.292, "pink_hot"))
    # Analog dual-scale pressure dial gauge (square box UV-fitted upright inside circular brass torus bezel)
    items.append(cylinder_oriented("Espresso_Gauge_Case", COL_COUNTER, (ex, ey - 0.213, 1.225), 0.014, 0.0345, "brass", rot_deg=(90.0, 0.0, 0.0), segments=28))
    items.append(
        MeshItem(
            name="Espresso_Gauge_Bezel",
            collection=COL_COUNTER,
            kind="torus",
            material="brass",
            loc=(ex, ey - 0.220, 1.225),
            rot_deg=(90.0, 0.0, 0.0),
            params={"major_radius": 0.0285, "minor_radius": 0.0075, "major_segments": 32, "minor_segments": 12},
            smooth=True,
        )
    )
    items.append(
        MeshItem(
            name="Espresso_Gauge_Dial",
            collection=COL_COUNTER,
            kind="box",
            material="espresso_gauge",
            loc=(ex, ey - 0.221, 1.225),
            params={"size": (0.048, 0.003, 0.048)},
            uv_mode="fit_front",
            smooth=False,
        )
    )

    # 2 Group Heads + Manual Brew Paddles + Switch Pods + Dual Walnut Portafilters + Twin V-Spouts + Steam Wands
    for gi, gx_grp in enumerate([ex - 0.15, ex + 0.15]):
        items.append(bevel_box_at(f"Espresso_SwitchPod_{gi}_Body", COL_COUNTER, gx_grp - 0.022, gx_grp + 0.022, ey - 0.216, ey - 0.206, 1.238, 1.262, "ink_steel", bevel=0.002))
        items.append(box_at(f"Espresso_SwitchPod_{gi}_Glow", COL_COUNTER, gx_grp - 0.014, gx_grp + 0.014, ey - 0.218, ey - 0.214, 1.244, 1.256, "emissive_warm"))
        items.append(cylinder_at(f"Espresso_GroupBell_{gi}", COL_COUNTER, gx_grp, ey - 0.16, 1.150, 0.024, 0.046, "chrome", radius_top=0.038, segments=24))
        items.append(cylinder_at(f"Espresso_BrewPaddlePin_{gi}", COL_COUNTER, gx_grp, ey - 0.16, 1.174, 0.014, 0.009, "brass", segments=12))
        items.append(bevel_box_at(f"Espresso_BrewPaddle_{gi}", COL_COUNTER, gx_grp - 0.012, gx_grp + 0.012, ey - 0.222, ey - 0.155, 1.186, 1.198, "oak_dark", bevel=0.003, uv_mode="tile", uv_scale=(2.4, 2.4)))
        items.append(cylinder_at(f"Espresso_GroupHead_{gi}", COL_COUNTER, gx_grp, ey - 0.16, 1.095, 0.056, 0.042, "chrome", segments=24))
        items.append(cylinder_at(f"Espresso_Portafilter_Basket_{gi}", COL_COUNTER, gx_grp, ey - 0.16, 1.068, 0.030, 0.034, "chrome", segments=20))
        items.append(
            MeshItem(
                name=f"Espresso_Portafilter_SpoutL_{gi}",
                collection=COL_COUNTER,
                kind="tube_curve",
                material="chrome",
                loc=(gx_grp, ey - 0.16, 1.068),
                params={"points": [(0.0, 0.0, 0.0), (-0.012, 0.0, -0.012), (-0.015, 0.0, -0.024)], "radius": 0.0045, "segments": 8},
                smooth=True,
            )
        )
        items.append(
            MeshItem(
                name=f"Espresso_Portafilter_SpoutR_{gi}",
                collection=COL_COUNTER,
                kind="tube_curve",
                material="chrome",
                loc=(gx_grp, ey - 0.16, 1.068),
                params={"points": [(0.0, 0.0, 0.0), (0.012, 0.0, -0.012), (0.015, 0.0, -0.024)], "radius": 0.0045, "segments": 8},
                smooth=True,
            )
        )
        items.append(
            MeshItem(
                name=f"Espresso_Portafilter_Handle_{gi}",
                collection=COL_COUNTER,
                kind="lathe",
                material="oak_dark",
                loc=(gx_grp, ey - 0.190, 1.084),
                rot_deg=(90.0, 0.0, 0.0),
                params={
                    "profile": [(0.001, 0.0), (0.010, 0.0), (0.014, 0.055), (0.018, 0.105), (0.016, 0.125), (0.001, 0.125)],
                    "segments": 18,
                },
                uv_mode="tile",
                uv_scale=(2.4, 2.4),
                smooth=True,
            )
        )
        items.append(cylinder_oriented(f"Espresso_Portafilter_Pommel_{gi}", COL_COUNTER, (gx_grp, ey - 0.318, 1.084), 0.008, 0.016, "brass", rot_deg=(90.0, 0.0, 0.0), segments=18))
        wx = gx_grp + (-0.11 if gi == 0 else 0.11)
        items.append(
            MeshItem(
                name=f"Espresso_SteamWand_{gi}",
                collection=COL_COUNTER,
                kind="tube_curve",
                material="chrome",
                loc=(wx, ey - 0.14, 1.18),
                params={"points": [(0.0, 0.0, 0.0), (0.0, -0.04, -0.05), (0.01 * (-1 if gi == 0 else 1), -0.06, -0.14)], "radius": 0.006, "segments": 10},
                smooth=True,
            )
        )

    # Top Cup-Warmer Rail (Z=1.31..1.355) & 6 Stacked Lathe Ceramic Cups with Sculpted C-Handles
    z_warmer = float(REAR_BAR_SPECS["espresso_warmer_z"])  # 1.310
    items.append(box_at("Espresso_Warmer_RailF", COL_COUNTER, ex - 0.29, ex + 0.29, ey - 0.08, ey - 0.072, z_warmer + 0.035, z_warmer + 0.044, "chrome"))
    items.append(box_at("Espresso_Warmer_RailB", COL_COUNTER, ex - 0.29, ex + 0.29, ey + 0.20, ey + 0.208, z_warmer + 0.035, z_warmer + 0.044, "chrome"))
    items.append(box_at("Espresso_Warmer_RailL", COL_COUNTER, ex - 0.29, ex - 0.282, ey - 0.072, ey + 0.20, z_warmer + 0.035, z_warmer + 0.044, "chrome"))
    items.append(box_at("Espresso_Warmer_RailR", COL_COUNTER, ex + 0.282, ex + 0.29, ey - 0.072, ey + 0.20, z_warmer + 0.035, z_warmer + 0.044, "chrome"))
    for spx, spy in [(ex - 0.286, ey - 0.076), (ex + 0.286, ey - 0.076), (ex - 0.286, ey + 0.204), (ex + 0.286, ey + 0.204)]:
        items.append(cylinder_at(f"Espresso_Warmer_Post_{int(spx*100)}_{int(spy*100)}", COL_COUNTER, spx, spy, z_warmer, 0.044, 0.005, "chrome", segments=10))
    cup_prof = [(0.0, 0.0), (0.022, 0.0), (0.034, 0.048), (0.035, 0.056), (0.030, 0.056), (0.020, 0.008), (0.0, 0.008)]
    for ci, cx in enumerate([ex - 0.17, ex, ex + 0.17]):
        for tier in range(2):
            cz_cup = z_warmer + tier * 0.048
            items.append(lathe_at(f"Espresso_WarmerCup_{ci}_{tier}", COL_COUNTER, cx, ey + 0.06, cz_cup, cup_prof, "white_ceramic", segments=24))
            items.append(
                MeshItem(
                    name=f"Espresso_WarmerCup_{ci}_{tier}_Handle",
                    collection=COL_COUNTER,
                    kind="torus",
                    material="white_ceramic",
                    loc=(cx + 0.031, ey + 0.06, cz_cup + 0.030),
                    rot_deg=(90.0, 100.0, 0.0),
                    params={"major_radius": 0.015, "minor_radius": 0.0038, "major_segments": 16, "minor_segments": 8, "arc_deg": 200.0},
                    smooth=True,
                )
            )

    # Adjacent Burr Coffee Grinder (X=-2.45, Y=6.36, Z=0.90) with 48-seg Body, Brass Collar & Bean Mound
    gx, gy = -2.45, 6.36
    items.append(bevel_box_at("Grinder_Base", COL_COUNTER, gx - 0.09, gx + 0.09, gy - 0.12, gy + 0.10, z_rear_top, z_rear_top + 0.035, "ink_steel", bevel=0.005))
    items.append(
        lathe_at(
            "Grinder_Body",
            COL_COUNTER,
            gx,
            gy + 0.01,
            z_rear_top + 0.035,
            [(0.0, 0.0), (0.075, 0.0), (0.072, 0.11), (0.082, 0.19), (0.064, 0.23), (0.0, 0.23)],
            "ink_steel",
            segments=48,
        )
    )
    items.append(
        lathe_at(
            "Grinder_BrassCollar",
            COL_COUNTER,
            gx,
            gy + 0.01,
            z_rear_top + 0.232,
            [(0.0, 0.0), (0.066, 0.0), (0.068, 0.016), (0.056, 0.033), (0.0, 0.033)],
            "brass",
            segments=36,
        )
    )
    items.append(bevel_box_at("Grinder_TimerBezel", COL_COUNTER, gx - 0.032, gx + 0.032, gy - 0.078, gy - 0.052, z_rear_top + 0.205, z_rear_top + 0.238, "ink_steel", bevel=0.003, rot_deg=(-22.0, 0.0, 0.0)))
    items.append(box_at("Grinder_TimerBar", COL_COUNTER, gx - 0.022, gx + 0.022, gy - 0.082, gy - 0.076, z_rear_top + 0.217, z_rear_top + 0.225, "emissive_warm", rot_deg=(-22.0, 0.0, 0.0)))
    items.append(bevel_box_at("Grinder_PortafilterFork", COL_COUNTER, gx - 0.03, gx + 0.03, gy - 0.11, gy - 0.05, z_rear_top + 0.11, z_rear_top + 0.125, "chrome", bevel=0.002))
    items.append(cylinder_oriented("Grinder_Chute", COL_COUNTER, (gx, gy - 0.065, z_rear_top + 0.185), 0.06, 0.016, "chrome", rot_deg=(45.0, 0.0, 0.0), segments=18))
    items.append(
        lathe_at(
            "Grinder_BeanHopper",
            COL_COUNTER,
            gx,
            gy + 0.01,
            z_rear_top + 0.265,
            [(0.0, 0.0), (0.035, 0.0), (0.095, 0.13), (0.095, 0.17), (0.0, 0.17)],
            "glass_frosted",
            segments=48,
        )
    )
    items.append(cylinder_at("Grinder_HopperNeckRing", COL_COUNTER, gx, gy + 0.01, z_rear_top + 0.263, 0.014, 0.042, "chrome", segments=32))
    items.append(cylinder_at("Grinder_HopperTopRim", COL_COUNTER, gx, gy + 0.01, z_rear_top + 0.422, 0.014, 0.098, "chrome", segments=48))
    for si in range(4):
        ang_s = math.radians(45.0 + si * 90.0)
        cs, sn = math.cos(ang_s), math.sin(ang_s)
        items.append(
            MeshItem(
                name=f"Grinder_HopperStrut_{si}",
                collection=COL_COUNTER,
                kind="tube_curve",
                material="chrome",
                loc=(gx, gy + 0.01, z_rear_top + 0.265),
                params={
                    "points": [
                        (0.036 * cs, 0.036 * sn, 0.0),
                        (0.096 * cs, 0.096 * sn, 0.130),
                        (0.096 * cs, 0.096 * sn, 0.162),
                    ],
                    "radius": 0.0045,
                    "segments": 8,
                },
                smooth=True,
            )
        )
    items.append(cylinder_at("Grinder_CoffeeBeans_Base", COL_COUNTER, gx, gy + 0.01, z_rear_top + 0.295, 0.075, 0.062, "choco_dark", radius_top=0.075, segments=28))
    items.append(
        MeshItem(
            name="Grinder_CoffeeBeans_Mound",
            collection=COL_COUNTER,
            kind="dome",
            material="choco_dark",
            loc=(gx, gy + 0.01, z_rear_top + 0.370),
            params={"radius": 0.074, "height": 0.030, "rings": 8, "segments": 20},
            smooth=True,
        )
    )
    for bi in range(16):
        ang_b = bi * (2.0 * math.pi / 16.0) + (bi % 3) * 0.22
        rad_b = 0.018 + (bi % 4) * 0.015
        bz = z_rear_top + 0.372 + max(0.0, 0.026 * (1.0 - (rad_b / 0.074) ** 2))
        items.append(
            MeshItem(
                name=f"Grinder_Bean_{bi:02d}",
                collection=COL_COUNTER,
                kind="sphere",
                material="choco_dark",
                loc=(gx + rad_b * math.cos(ang_b), (gy + 0.01) + rad_b * math.sin(ang_b), bz),
                rot_deg=(0.0, 0.0, math.degrees(ang_b)),
                scale=(1.2, 0.75, 0.65),
                params={"radius": 0.0065, "segments": 8, "rings": 6},
                smooth=True,
            )
        )
    items.append(cylinder_at("Grinder_HopperLid", COL_COUNTER, gx, gy + 0.01, z_rear_top + 0.435, 0.012, 0.098, "chrome", segments=48))

    # 5. 3 Lathe-Turned Pastel Blush & Brass Drop Pendant Lamps (clearing MenuBoard in Cam_03)
    pendant_shade_prof = [
        (0.0, 0.16),
        (0.028, 0.16),
        (0.045, 0.155),
        (0.115, 0.115),
        (0.162, 0.025),
        (0.168, 0.0),
        (0.156, 0.0),
        (0.105, 0.105),
        (0.026, 0.145),
        (0.0, 0.145),
    ]
    for pidx, px in enumerate([-1.42, -0.15, 1.05]):
        items.append(cylinder_at(f"Pendant_Counter_{pidx}_Canopy", COL_COUNTER, px, 3.98, 3.775, 0.025, 0.055, "brass", segments=20))
        items.append(cylinder_at(f"Pendant_Counter_{pidx}_Rod", COL_COUNTER, px, 3.98, 2.75, 1.03, 0.008, "brass", segments=12))
        items.append(
            lathe_at(
                f"Pendant_Counter_{pidx}_BrassNeck",
                COL_COUNTER,
                px,
                3.98,
                2.72,
                [(0.0, 0.0), (0.032, 0.0), (0.026, 0.04), (0.020, 0.065), (0.0, 0.065)],
                "brass",
                segments=20,
            )
        )
        items.append(lathe_at(f"Pendant_Counter_{pidx}_Shade", COL_COUNTER, px, 3.98, 2.575, pendant_shade_prof, "pink_blush_gloss", segments=32))
        items.append(
            MeshItem(
                name=f"Pendant_Counter_{pidx}_Bulb",
                collection=COL_COUNTER,
                kind="sphere",
                material="emissive_warm",
                loc=(px, 3.98, 2.61),
                params={"radius": 0.036, "segments": 14, "rings": 10},
                smooth=True,
            )
        )

    # 6. Whimsical Starburst Pendant Chandelier above Bistro Tables (X=+2.82, Y=3.90, Z=2.55)
    ch_x, ch_y, ch_z = 2.82, 3.90, 2.55
    items.append(cylinder_at("Chandelier_Canopy", COL_COUNTER, ch_x, ch_y, 3.775, 0.025, 0.075, "brass", segments=24))
    items.append(cylinder_at("Chandelier_Stem", COL_COUNTER, ch_x, ch_y, ch_z + 0.06, 3.78 - (ch_z + 0.06), 0.011, "brass", segments=14))
    items.append(cylinder_at("Chandelier_Hub", COL_COUNTER, ch_x, ch_y, ch_z + 0.05, 0.05, 0.048, "brass", segments=20))
    items.append(
        MeshItem(
            name="Chandelier_Center_Orb",
            collection=COL_COUNTER,
            kind="sphere",
            material="emissive_warm",
            loc=(ch_x, ch_y, ch_z),
            params={"radius": 0.09, "segments": 18, "rings": 12},
            smooth=True,
        )
    )
    star_mats = ["yellow_star", "pink_hot", "cyan", "pink_soft", "yellow_star"]
    for k in range(5):
        ang_deg = k * 72.0 + 18.0
        ang = math.radians(ang_deg)
        arm_r = 0.34
        sx = ch_x + arm_r * math.cos(ang)
        sy = ch_y + arm_r * math.sin(ang)
        sz = ch_z + (0.06 if k % 2 == 0 else -0.05)
        items.append(
            MeshItem(
                name=f"Chandelier_Arm_{k}",
                collection=COL_COUNTER,
                kind="tube_curve",
                material="brass",
                loc=(ch_x, ch_y, ch_z),
                params={
                    "points": [
                        (0.0, 0.0, 0.02),
                        (arm_r * 0.5 * math.cos(ang), arm_r * 0.5 * math.sin(ang), (sz - ch_z) * 0.6 + 0.04),
                        (sx - ch_x, sy - ch_y, sz - ch_z),
                    ],
                    "radius": 0.007,
                    "segments": 8,
                },
                smooth=True,
            )
        )
        items.append(
            prism_front_y_at(
                f"Chandelier_Star_{k}",
                COL_COUNTER,
                sx,
                sy - 0.014,
                sy + 0.014,
                sz,
                star_points_2d(0.085, 0.036),
                star_mats[k],
                yaw_deg=ang_deg + 90.0,
            )
        )

    return items


def _build_oak_cane_chair(prefix: str, cx: float, cy: float, yaw_deg: float, z_floor: float) -> List[MeshItem]:
    """Build one sculpted oak & woven rattan cane cafe chair with turned tapered oak legs & brass ferrules."""
    items: List[MeshItem] = []

    leg_coords = [
        ("FL", 0.16, -0.17, 0.145, -0.155),
        ("FR", 0.16, 0.17, 0.145, 0.155),
        ("BL", -0.17, -0.17, -0.15, -0.155),
        ("BR", -0.17, 0.17, -0.15, 0.155),
    ]
    for ltag, bx, by, tx, ty in leg_coords:
        wbx, wby = _rot2d(bx, by, yaw_deg)
        wtx, wty = _rot2d(tx, ty, yaw_deg)
        items.append(
            MeshItem(
                name=f"{prefix}_Leg_{ltag}",
                collection=COL_CAFE,
                kind="tube_curve",
                material="oak",
                loc=(cx, cy, z_floor),
                params={"points": [(wbx, wby, 0.0), (wtx, wty, 0.36)], "radius": 0.012, "radius_end": 0.019, "segments": 12},
                uv_mode="tile",
                uv_scale=(2.4, 2.4),
                smooth=True,
            )
        )
        items.append(
            MeshItem(
                name=f"{prefix}_Ferrule_{ltag}",
                collection=COL_CAFE,
                kind="tube_curve",
                material="brass",
                loc=(cx, cy, z_floor),
                params={
                    "points": [
                        (wbx, wby, 0.0),
                        (wbx + (wtx - wbx) * 0.12, wby + (wty - wby) * 0.12, 0.043),
                    ],
                    "radius": 0.0135,
                    "radius_end": 0.0145,
                    "segments": 12,
                },
                smooth=True,
            )
        )

    items.append(
        MeshItem(
            name=f"{prefix}_Apron",
            collection=COL_CAFE,
            kind="bevel_box",
            material="oak",
            loc=(cx, cy, z_floor + 0.34),
            rot_deg=(0.0, 0.0, yaw_deg),
            params={"size": (0.34, 0.35, 0.045), "bevel": 0.008},
            uv_mode="tile",
            uv_scale=(2.4, 2.4),
            smooth=False,
        )
    )
    items.append(
        MeshItem(
            name=f"{prefix}_Seat",
            collection=COL_CAFE,
            kind="rounded_box",
            material="rattan",
            loc=(cx, cy, z_floor + 0.375),
            rot_deg=(0.0, 0.0, yaw_deg),
            params={"size": (0.37, 0.38, 0.040), "radius": 0.018, "segments": 5},
            uv_mode="tile",
            uv_scale=(1.6, 1.6),
            smooth=True,
        )
    )

    arc_pts: List[Vec3] = []
    n_arc = 14
    arc_r = 0.185
    for k in range(n_arc + 1):
        ang = math.radians(95.0 + 170.0 * (k / n_arc))
        wx, wy = _rot2d(arc_r * math.cos(ang), arc_r * math.sin(ang), yaw_deg)
        arc_pts.append((wx, wy, 0.72))
    items.append(MeshItem(name=f"{prefix}_BackRail", collection=COL_CAFE, kind="tube_curve", material="oak", loc=(cx, cy, z_floor), params={"points": arc_pts, "radius": 0.018, "segments": 12}, uv_mode="tile", uv_scale=(2.4, 2.4), smooth=True))

    for stag, ang_s in [("L", 95.0), ("R", 265.0)]:
        wx, wy = _rot2d(arc_r * math.cos(math.radians(ang_s)), arc_r * math.sin(math.radians(ang_s)), yaw_deg)
        items.append(
            MeshItem(
                name=f"{prefix}_Stile_{stag}",
                collection=COL_CAFE,
                kind="tube_curve",
                material="oak",
                loc=(cx, cy, z_floor),
                params={"points": [(wx * 0.92, wy * 0.95, 0.36), (wx, wy, 0.72)], "radius": 0.015, "segments": 10},
                uv_mode="tile",
                uv_scale=(2.4, 2.4),
                smooth=True,
            )
        )

    mid_arc: List[Vec3] = []
    for k in range(n_arc + 1):
        ang = math.radians(102.0 + 156.0 * (k / n_arc))
        wx, wy = _rot2d((arc_r - 0.005) * math.cos(ang), (arc_r - 0.005) * math.sin(ang), yaw_deg)
        mid_arc.append((wx, wy, 0.56))
    items.append(MeshItem(name=f"{prefix}_CaneMidRail", collection=COL_CAFE, kind="tube_curve", material="rattan", loc=(cx, cy, z_floor), params={"points": mid_arc, "radius": 0.012, "segments": 8}, uv_mode="tile", uv_scale=(1.6, 1.6), smooth=True))

    for ridx, r_ang in enumerate([120, 140, 160, 180, 200, 220, 240]):
        wx, wy = _rot2d((arc_r - 0.006) * math.cos(math.radians(r_ang)), (arc_r - 0.006) * math.sin(math.radians(r_ang)), yaw_deg)
        items.append(
            MeshItem(
                name=f"{prefix}_CaneRib_{ridx}",
                collection=COL_CAFE,
                kind="tube_curve",
                material="rattan",
                loc=(cx, cy, z_floor),
                params={"points": [(wx, wy, 0.44), (wx, wy, 0.71)], "radius": 0.009, "segments": 8},
                uv_mode="tile",
                uv_scale=(1.6, 1.6),
                smooth=True,
            )
        )

    return items


def _build_cafe_seating_frames() -> List[MeshItem]:
    """15-flute plush blush velvet banquette, window terrazzo bench, 2 lathe brass/terrazzo tables, & 4 oak/rattan chairs."""
    items: List[MeshItem] = []

    z_floor = LAYOUT["Z_FLOOR"]          # 0.08
    z_banq = LAYOUT["Z_BANQUETTE_SEAT"]  # 0.50
    z_lbench = LAYOUT["Z_LEFT_BENCH"]    # 0.52
    z_table = LAYOUT["Z_TABLE_TOP"]      # 0.78

    # 1. Built-in 15-Flute Tufted Blush Velvet Banquette Bench (X=3.40..4.00, Y=2.00..5.80)
    items.append(box_at("Banquette_Kickplate", COL_CAFE, 3.45, 4.00, 2.02, 5.78, z_floor, 0.14, "ink_steel"))
    items.append(box_at("Banquette_WoodPlinth", COL_CAFE, 3.42, 4.00, 2.00, 5.80, 0.14, 0.38, "cream_plaster"))
    items.append(box_at("Banquette_Seat_Velvet", COL_CAFE, 3.40, 4.00, 2.00, 5.80, 0.38, z_banq, "pink_velvet", rounded=0.032))
    y_start, y_end, n_flutes = 2.02, 5.78, 15
    flute_w = (y_end - y_start) / n_flutes
    for fi in range(n_flutes):
        fy0 = y_start + fi * flute_w + 0.004
        fy1 = y_start + (fi + 1) * flute_w - 0.004
        items.append(box_at(f"Banquette_BackFlute_{fi:02d}", COL_CAFE, 3.86, 4.00, fy0, fy1, z_banq, 1.05, "pink_velvet", rounded=0.028))
    items.append(bevel_box_at("Banquette_Back_BrassTrim", COL_CAFE, 3.87, 4.01, 2.00, 5.80, 1.048, 1.072, "brass", bevel=0.004))

    # 2. Left Window Terrazzo Bench (X=-4.00..-3.45, Y=0.35..2.40, Z=0.08..0.52 = Z_LEFT_BENCH)
    items.append(box_at("LeftBench_Body", COL_CAFE, -4.00, -3.46, 0.35, 2.40, z_floor, 0.48, "terrazzo_matte", uv_mode="tile", uv_scale=(1.2, 1.2)))
    items.append(bevel_box_at("LeftBench_TopSlab", COL_CAFE, -4.00, -3.44, 0.34, 2.41, 0.48, z_lbench, "terrazzo_polished", bevel=0.006, uv_mode="tile", uv_scale=(1.2, 1.2)))
    items.append(box_at("LeftBench_SeatPad", COL_CAFE, -3.96, -3.48, 0.45, 2.30, z_lbench, z_lbench + 0.048, "pink_velvet", rounded=0.022))
    items.append(cylinder_oriented("LeftBench_BolsterPillow", COL_CAFE, (-3.72, 0.56, z_lbench + 0.11), 0.36, 0.065, "pink_blush", rot_deg=(0.0, 90.0, 0.0), segments=20))

    # 3. 2 Round Cream Terrazzo & Lathe Brass Bistro Tables ((2.82, 2.85) & (2.82, 4.95))
    table_ped_prof = [
        (0.0, 0.0),
        (0.24, 0.0),
        (0.23, 0.022),
        (0.16, 0.045),
        (0.065, 0.075),
        (0.042, 0.115),
        (0.032, 0.54),
        (0.045, 0.58),
        (0.135, 0.635),
        (0.175, 0.665),
        (0.0, 0.665),
    ]
    for tidx, (tx, ty) in enumerate([(2.82, 2.85), (2.82, 4.95)], start=1):
        items.append(lathe_at(f"BistroTable_{tidx}_Pedestal", COL_CAFE, tx, ty, z_floor, table_ped_prof, "brass", segments=32))
        items.append(cylinder_at(f"BistroTable_{tidx}_BrassRim", COL_CAFE, tx, ty, 0.745, 0.033, 0.388, "brass", segments=40))
        items.append(
            MeshItem(
                name=f"BistroTable_{tidx}_Top",
                collection=COL_CAFE,
                kind="cylinder",
                material="terrazzo_polished",
                loc=(tx, ty, (0.748 + z_table) * 0.5),
                params={"radius": 0.380, "radius_top": 0.380, "height": z_table - 0.748, "segments": 40},
                uv_mode="tile",
                uv_scale=(1.2, 1.2),
                smooth=True,
            )
        )

    # 4. 4 Sculpted Oak & Woven Cane Cafe Chairs
    chair_placements = [
        ("Chair_1", 2.22, 2.85, 0.0),
        ("Chair_2", 2.22, 4.95, 0.0),
        ("Chair_3", 2.82, 2.15, 90.0),
        ("Chair_4", 2.82, 5.65, -90.0),
    ]
    for cname, chx, chy, cyaw in chair_placements:
        items.extend(_build_oak_cane_chair(cname, chx, chy, cyaw, z_floor))

    return items


# ---------------------------------------------------------------------------
# Public API Exports
# ---------------------------------------------------------------------------

def build_arch_items() -> List[MeshItem]:
    """Return the complete ordered list of architectural MeshItems."""
    items: List[MeshItem] = []
    items.extend(_build_ground_and_street())
    items.extend(_build_exterior_facade())
    items.extend(_build_interior_shell())
    items.extend(_build_roof_and_ceiling())
    items.extend(_build_counters_and_lighting())
    items.extend(_build_cafe_seating_frames())
    names = [it.name for it in items]
    assert len(names) == len(set(names)), "Duplicate MeshItem name in wish_arch_spec!"
    return items


def build_lights() -> List[LightSpec]:
    """Return curated lighting setup for WISH Pastry 3D Store (07_Lighting_Cameras)."""
    return [
        LightSpec("Sun_Golden_Daylight", "SUN", loc=(-7.50, -8.50, 10.50), target=(0.00, 2.50, 1.20), hex_color="#FFF5E4", energy=3.6, size=1.2),
        LightSpec("Area_Sky_Fill_Exterior", "AREA", loc=(4.50, -6.50, 6.50), target=(0.00, 1.00, 2.00), hex_color="#CFEFFF", energy=210.0, size=6.0),
        LightSpec("Area_Mezzanine_LightWell", "AREA", loc=(-0.20, 2.20, 4.15), target=(-0.20, 3.80, 1.00), hex_color="#FFF7EE", energy=310.0, size=3.2),
        LightSpec("Area_Vitrine_LED_Strip", "AREA", loc=(-0.74, 3.82, 1.48), target=(-0.74, 3.98, 1.02), hex_color="#FFF3DC", energy=68.0, size=1.8),
        LightSpec("Point_Pendant_Counter_L", "POINT", loc=(-1.42, 3.98, 2.56), target=(-1.42, 3.98, 0.96), hex_color="#FFE8C8", energy=52.0, size=0.18),
        LightSpec("Point_Pendant_Counter_M", "POINT", loc=(-0.15, 3.98, 2.56), target=(-0.15, 3.98, 0.96), hex_color="#FFE8C8", energy=52.0, size=0.18),
        LightSpec("Point_Pendant_Counter_R", "POINT", loc=(1.05, 3.98, 2.56), target=(1.05, 3.98, 0.94), hex_color="#FFE8C8", energy=52.0, size=0.18),
        LightSpec("Point_Cafe_Star_Chandelier", "POINT", loc=(2.82, 3.90, 2.48), target=(2.82, 3.90, 0.78), hex_color="#FFEBD2", energy=72.0, size=0.25),
        LightSpec("Area_Neon_Pink_Rim", "AREA", loc=(3.82, 3.90, 2.35), target=(2.80, 3.90, 1.00), hex_color="#FF85C8", energy=55.0, size=1.6),
        LightSpec("Area_Window_Cyan_Bounce", "AREA", loc=(1.75, 0.58, 2.40), target=(1.75, 0.58, 0.85), hex_color="#D9FAFF", energy=68.0, size=1.4),
        LightSpec("Point_Kitchen_Alcove_Glow", "POINT", loc=(2.46, 7.65, 2.20), target=(2.46, 6.20, 1.50), hex_color="#FFE0B5", energy=65.0, size=0.40),
        LightSpec("Point_Espresso_Atelier", "POINT", loc=(-2.75, 6.10, 2.15), target=(-2.80, 6.36, 1.05), hex_color="#FFEBD2", energy=48.0, size=0.35),
    ]


def build_cameras() -> List[CameraSpec]:
    """Return 6 refined cameras covering exterior, facade, interior showcase, vitrine, cutaway, & cafe."""
    return [
        CameraSpec("Cam_01_Hero_3Quarter_Exterior", loc=(-5.10, -6.50, 2.35), target=(0.10, 1.80, 2.25), lens_mm=35.0, fov_deg=48.0),
        CameraSpec("Cam_02_Front_Facade_Elevation", loc=(0.00, -8.90, 2.40), target=(0.00, 0.20, 2.40), lens_mm=41.0, fov_deg=43.0),
        CameraSpec("Cam_03_Interior_Counter_Showcase", loc=(-2.95, 0.78, 1.56), target=(0.35, 4.55, 1.36), lens_mm=27.0, fov_deg=60.0),
        CameraSpec("Cam_04_Pastry_Vitrine_Closeup", loc=(-0.72, 2.08, 1.42), target=(-0.68, 3.98, 1.20), lens_mm=44.0, fov_deg=40.0),
        CameraSpec("Cam_05_Dollhouse_Cutaway_Iso", loc=(-6.10, -6.70, 10.20), target=(0.30, 3.55, 0.45), lens_mm=33.0, fov_deg=40.0),
        CameraSpec("Cam_06_Cafe_Photospot_Corner", loc=(1.10, 1.15, 1.46), target=(3.45, 3.95, 1.52), lens_mm=31.0, fov_deg=55.0),
    ]
