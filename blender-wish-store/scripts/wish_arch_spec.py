"""
WISH Pastry 3D Storefront & Interior Architectural Specification (Blender Z-Up, Meters).

Defines the complete architectural shell, street plinth, exterior facade & awning,
interior walls, L-shaped terrazzo counter & refrigerated glass vitrine, shelving,
bistro furniture, lighting fixtures, lights, and 6 curated cameras matching
`scene_types.LAYOUT` and `scene_types.BRAND_HEX`.
"""

from __future__ import annotations

import math
from typing import List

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

COL_ROOF = "00_Roof_Ceiling"
COL_EXT = "01_Exterior_Facade"
COL_SHELL = "02_Interior_Shell"
COL_COUNTER = "03_Counters_Display"
COL_CAFE = "06_Cafe_Seating_Decor"


# ---------------------------------------------------------------------------
# Geometry & Transform Helpers
# ---------------------------------------------------------------------------

def _ensure_ccw_and_clean(pts: List[Vec2], eps: float = 1e-6) -> List[Vec2]:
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
        smooth=True,
    )


def prism_z_at(
    name: str,
    collection: str,
    cx: float,
    cy: float,
    z_bot: float,
    z_top: float,
    points_2d: List[Vec2],
    material: str,
    *,
    rot_deg: Vec3 = (0.0, 0.0, 0.0),
    uv_mode: str = "box",
    uv_scale: Vec2 = (1.0, 1.0),
    cutaway_hide: bool = False,
    smooth: bool = False,
) -> MeshItem:
    """Extrude a 2D polygon along Z from z_bot to z_top centered at (cx, cy)."""
    pts = _ensure_ccw_and_clean(points_2d)
    depth = abs(z_top - z_bot)
    return MeshItem(
        name=name,
        collection=collection,
        kind="prism_poly",
        material=material,
        loc=(cx, cy, (z_bot + z_top) * 0.5),
        rot_deg=rot_deg,
        params={"points": pts, "depth": depth},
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
    points_xz: List[Vec2],
    material: str,
    *,
    yaw_deg: float = 0.0,
    uv_mode: str = "box",
    uv_scale: Vec2 = (1.0, 1.0),
    cutaway_hide: bool = False,
    smooth: bool = False,
) -> MeshItem:
    """Extrude a 2D profile (x_rel, z_rel) along Y from y_front to y_back."""
    pts = _ensure_ccw_and_clean(points_xz)
    depth = abs(y_back - y_front)
    return MeshItem(
        name=name,
        collection=collection,
        kind="prism_poly",
        material=material,
        loc=(cx, (y_front + y_back) * 0.5, cz),
        rot_deg=(90.0, 0.0, yaw_deg),
        params={"points": pts, "depth": depth},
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
    points_yz: List[Vec2],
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
    depth_t: float = 0.055,
    glass_t: float = 0.010,
    cutaway_hide: bool = False,
) -> List[MeshItem]:
    """Build a crisp black-steel multi-bay grid window with clear glazing."""
    items: List[MeshItem] = []
    span_u = u1 - u0
    span_z = z1 - z0
    half_d = depth_t * 0.5
    half_g = glass_t * 0.5

    def emit(tag: str, a0: float, a1: float, za: float, zb: float, thickness_half: float, mat: str) -> None:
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
                    cutaway_hide=cutaway_hide,
                )
            )

    emit("Frame_Bot", u0, u1, z0, z0 + frame_t, half_d, "ink_steel")
    emit("Frame_Top", u0, u1, z1 - frame_t, z1, half_d, "ink_steel")
    emit("Frame_Left", u0, u0 + frame_t, z0 + frame_t, z1 - frame_t, half_d, "ink_steel")
    emit("Frame_Right", u1 - frame_t, u1, z0 + frame_t, z1 - frame_t, half_d, "ink_steel")

    for c in range(1, cols):
        uc = u0 + span_u * (c / cols)
        emit(f"Mullion_V{c}", uc - mullion_t * 0.5, uc + mullion_t * 0.5, z0 + frame_t, z1 - frame_t, half_d * 0.85, "ink_steel")

    for r in range(1, rows):
        zr = z0 + span_z * (r / rows)
        emit(f"Transom_H{r}", u0 + frame_t, u1 - frame_t, zr - mullion_t * 0.5, zr + mullion_t * 0.5, half_d * 0.85, "ink_steel")

    emit("Glass", u0 + frame_t * 0.9, u1 - frame_t * 0.9, z0 + frame_t * 0.9, z1 - frame_t * 0.9, half_g, "glass_clear")
    return items


# ---------------------------------------------------------------------------
# Sub-builders by Zone / Collection
# ---------------------------------------------------------------------------

def _build_ground_and_street() -> List[MeshItem]:
    """Street road curb, sidewalk plinth, checkerboard entry apron, and interior terrazzo floor."""
    items: List[MeshItem] = []

    sx0, sx1 = LAYOUT["SITE_X_MIN"], LAYOUT["SITE_X_MAX"]
    sy0, sy1 = LAYOUT["SITE_Y_MIN"], LAYOUT["SITE_Y_MAX"]
    z_street = LAYOUT["Z_STREET"]
    z_floor = LAYOUT["Z_FLOOR"]
    x_in_min, x_in_max = LAYOUT["INNER_X_MIN"], LAYOUT["INNER_X_MAX"]
    y_back = LAYOUT["STORE_Y_BACK"]

    # Asphalt road strip + raised concrete curb + full sidewalk slab
    items.append(box_at("Ground_Road_Asphalt", COL_EXT, sx0, sx1, sy0, -2.24, -0.14, -0.05, "tuxedo_black"))
    items.append(box_at("Ground_Curb_Edge", COL_EXT, sx0, sx1, -2.24, -2.12, -0.14, 0.015, "plaster_grey", rounded=0.012))
    items.append(box_at("Ground_Sidewalk_Slab", COL_EXT, sx0, sx1, -2.12, sy1, -0.14, z_street, "plaster_grey"))

    # Pastel pink/cream checkerboard patio apron outside entrance door
    apron_x0, apron_x1 = -2.65, -0.35
    apron_y0, apron_y1 = -1.10, -0.05
    cols, rows = 6, 3
    dx = (apron_x1 - apron_x0) / cols
    dy = (apron_y1 - apron_y0) / rows
    for ix in range(cols):
        for iy in range(rows):
            mat = "pink_blush" if (ix + iy) % 2 == 0 else "cream_plaster"
            items.append(
                box_at(
                    f"Ground_Patio_Tile_{ix}_{iy}",
                    COL_EXT,
                    apron_x0 + ix * dx + 0.003,
                    apron_x0 + (ix + 1) * dx - 0.003,
                    apron_y0 + iy * dy + 0.003,
                    apron_y0 + (iy + 1) * dy - 0.003,
                    z_street,
                    z_street + 0.007,
                    mat,
                )
            )
    items.append(box_at("Ground_Patio_Edge_Front", COL_EXT, apron_x0 - 0.03, apron_x1 + 0.03, apron_y0 - 0.03, apron_y0, z_street, z_street + 0.009, "white_matte"))
    items.append(box_at("Ground_Patio_Edge_Left", COL_EXT, apron_x0 - 0.03, apron_x0, apron_y0, apron_y1, z_street, z_street + 0.009, "white_matte"))
    items.append(box_at("Ground_Patio_Edge_Right", COL_EXT, apron_x1, apron_x1 + 0.03, apron_y0, apron_y1, z_street, z_street + 0.009, "white_matte"))

    # Interior finished terrazzo floor slab cleanly inside walls (Z=0.00..0.08) + kitchen corridor floor
    items.append(
        box_at(
            "Floor_Interior_Terrazzo",
            COL_EXT,
            x_in_min,
            x_in_max,
            0.00,
            y_back,
            z_street,
            z_floor,
            "terrazzo_matte",
            uv_mode="tile",
            uv_scale=(0.8, 0.8),
        )
    )
    items.append(
        box_at(
            "Floor_Kitchen_Corridor",
            COL_EXT,
            1.82,
            3.10,
            y_back,
            7.34,
            z_street,
            z_floor,
            "terrazzo_matte",
            uv_mode="tile",
            uv_scale=(0.8, 0.8),
        )
    )

    # Entrance threshold terrazzo sill + brass threshold strip
    items.append(box_at("Floor_Entry_Threshold", COL_EXT, -2.50, -0.50, -0.06, 0.00, z_street, z_floor, "terrazzo_polished", uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.append(box_at("Floor_Entry_Brass_Sill", COL_EXT, -2.49, -0.51, -0.055, -0.025, z_floor, z_floor + 0.003, "brass"))

    # Subtle brass floor inlay border around cafe zone (Z=0.080..0.082)
    inlay_t = 0.018
    cx0, cx1, cy0, cy1 = 2.00, 3.94, 1.65, 5.95
    items.append(box_at("Floor_Cafe_Brass_Inlay_Front", COL_EXT, cx0, cx1, cy0, cy0 + inlay_t, z_floor, z_floor + 0.002, "brass"))
    items.append(box_at("Floor_Cafe_Brass_Inlay_Back", COL_EXT, cx0, cx1, cy1 - inlay_t, cy1, z_floor, z_floor + 0.002, "brass"))
    items.append(box_at("Floor_Cafe_Brass_Inlay_Left", COL_EXT, cx0, cx0 + inlay_t, cy0 + inlay_t, cy1 - inlay_t, z_floor, z_floor + 0.002, "brass"))
    items.append(box_at("Floor_Cafe_Brass_Inlay_Right", COL_EXT, cx1 - inlay_t, cx1, cy0 + inlay_t, cy1 - inlay_t, z_floor, z_floor + 0.002, "brass"))

    return items


def _build_exterior_facade() -> List[MeshItem]:
    """Front piers, French double door, picture window, gable signboard, awnings, sidewalk props."""
    items: List[MeshItem] = []

    z_street = LAYOUT["Z_STREET"]
    z_floor = LAYOUT["Z_FLOOR"]
    z_fbot = LAYOUT["Z_FASCIA_BOT"]  # 3.18
    z_ftop = LAYOUT["Z_FASCIA_TOP"]  # 4.06
    z_peak = LAYOUT["Z_GABLE_PEAK"]  # 5.38

    # 1. Front Street Piers & Plinths (Y=-0.18..0.00, Z=0.00..3.18)
    piers = [
        ("Left", -4.20, -2.55),
        ("Center", -0.45, 0.45),
        ("Right", 3.65, 4.20),
    ]
    for label, x0, x1 in piers:
        items.append(box_at(f"Facade_Pier_{label}_Base", COL_EXT, x0, x1, -0.18, 0.00, z_street, 0.55, "terrazzo_matte", uv_mode="tile", uv_scale=(0.8, 0.8)))
        items.append(box_at(f"Facade_Pier_{label}_Cap", COL_EXT, x0 - 0.005, x1 + 0.005, -0.20, 0.01, 0.55, 0.59, "white_matte", rounded=0.008))
        items.append(box_at(f"Facade_Pier_{label}_Stripes", COL_EXT, x0, x1, -0.18, 0.00, 0.59, z_fbot, "wall_facade_stripes", uv_mode="tile", uv_scale=(1.0, 1.0)))

    pilaster_xs = [
        ("OuterL", -4.23, -4.15),
        ("DoorL", -2.63, -2.55),
        ("CenterL", -0.45, -0.37),
        ("CenterR", 0.37, 0.45),
        ("WindowR", 3.65, 3.73),
        ("OuterR", 4.15, 4.23),
    ]
    for pname, px0, px1 in pilaster_xs:
        items.append(box_at(f"Facade_Pilaster_{pname}", COL_EXT, px0, px1, -0.205, -0.18, z_street, z_fbot, "pink_blush", rounded=0.012))

    # 2. Left Shopfront Double Door Bay (X in [-2.55, -0.45], Z in [0.08, 3.18])
    items.append(box_at("Door_Outer_Jamb_L", COL_EXT, -2.55, -2.50, -0.14, 0.00, z_floor, z_fbot, "ink_steel"))
    items.append(box_at("Door_Outer_Jamb_R", COL_EXT, -0.50, -0.45, -0.14, 0.00, z_floor, z_fbot, "ink_steel"))
    items.append(box_at("Door_Outer_Head", COL_EXT, -2.50, -0.50, -0.14, 0.00, 3.13, z_fbot, "ink_steel"))
    items.append(box_at("Door_Transom_Bar", COL_EXT, -2.50, -0.50, -0.14, 0.00, 2.35, 2.41, "ink_steel"))
    items.append(box_at("Door_Threshold_Frame", COL_EXT, -2.50, -0.50, -0.11, -0.02, z_floor, 0.11, "ink_steel"))
    items.extend(
        _build_steel_grid_window(
            "Door_Transom",
            COL_EXT,
            "XZ",
            -0.07,
            -2.50,
            -0.50,
            2.41,
            3.13,
            cols=3,
            rows=1,
            frame_t=0.025,
            mullion_t=0.025,
            depth_t=0.045,
        )
    )

    # Right closed French door leaf (X=-1.50..-0.50, Z=0.11..2.35)
    items.append(box_at("Door_R_Stile_L", COL_EXT, -1.50, -1.44, -0.095, -0.035, 0.11, 2.35, "ink_steel"))
    items.append(box_at("Door_R_Stile_R", COL_EXT, -0.56, -0.50, -0.095, -0.035, 0.11, 2.35, "ink_steel"))
    items.append(box_at("Door_R_Rail_Bot", COL_EXT, -1.44, -0.56, -0.095, -0.035, 0.11, 0.34, "ink_steel"))
    items.append(box_at("Door_R_Rail_Mid1", COL_EXT, -1.44, -0.56, -0.085, -0.045, 1.16, 1.20, "ink_steel"))
    items.append(box_at("Door_R_Rail_Mid2", COL_EXT, -1.44, -0.56, -0.085, -0.045, 1.76, 1.80, "ink_steel"))
    items.append(box_at("Door_R_Rail_Top", COL_EXT, -1.44, -0.56, -0.095, -0.035, 2.29, 2.35, "ink_steel"))
    items.append(box_at("Door_R_Glass", COL_EXT, -1.44, -0.56, -0.070, -0.060, 0.34, 2.29, "glass_clear"))
    items.append(cylinder_at("Door_R_Handle_Bar", COL_EXT, -1.39, -0.125, 0.92, 0.32, 0.010, "brass", segments=16))
    items.append(box_at("Door_R_Handle_Standoff_Top", COL_EXT, -1.40, -1.38, -0.125, -0.095, 1.18, 1.20, "brass"))
    items.append(box_at("Door_R_Handle_Standoff_Bot", COL_EXT, -1.40, -1.38, -0.125, -0.095, 0.96, 0.98, "brass"))
    items.append(prism_front_y_at("Door_R_Handle_Star", COL_EXT, -1.39, -0.145, -0.125, 1.08, star_points_2d(0.048, 0.021), "yellow_star"))

    # Left open French door leaf hinged at (-2.50, -0.065), swung inward +25 deg
    hx, hy, open_deg = -2.50, -0.065, 25.0

    def add_open_door_box(tag: str, dx0: float, dx1: float, dy0: float, dy1: float, za: float, zb: float, mat: str) -> None:
        dcx = (dx0 + dx1) * 0.5
        dcy = (dy0 + dy1) * 0.5
        wx, wy = _rot2d(dcx, dcy, open_deg)
        items.append(
            MeshItem(
                name=f"Door_L_{tag}",
                collection=COL_EXT,
                kind="box",
                material=mat,
                loc=(hx + wx, hy + wy, (za + zb) * 0.5),
                rot_deg=(0.0, 0.0, open_deg),
                params={"size": (abs(dx1 - dx0), abs(dy1 - dy0), abs(zb - za))},
                smooth=False,
            )
        )

    add_open_door_box("Stile_L", 0.00, 0.06, -0.03, 0.03, 0.11, 2.35, "ink_steel")
    add_open_door_box("Stile_R", 0.94, 1.00, -0.03, 0.03, 0.11, 2.35, "ink_steel")
    add_open_door_box("Rail_Bot", 0.06, 0.94, -0.03, 0.03, 0.11, 0.34, "ink_steel")
    add_open_door_box("Rail_Mid1", 0.06, 0.94, -0.02, 0.02, 1.16, 1.20, "ink_steel")
    add_open_door_box("Rail_Mid2", 0.06, 0.94, -0.02, 0.02, 1.76, 1.80, "ink_steel")
    add_open_door_box("Rail_Top", 0.06, 0.94, -0.03, 0.03, 2.29, 2.35, "ink_steel")
    add_open_door_box("Glass", 0.06, 0.94, -0.005, 0.005, 0.34, 2.29, "glass_clear")

    hbar_x, hbar_y = _rot2d(0.88, -0.06, open_deg)
    items.append(cylinder_at("Door_L_Handle_Bar", COL_EXT, hx + hbar_x, hy + hbar_y, 0.92, 0.32, 0.010, "brass", segments=16))
    add_open_door_box("Handle_Standoff_Top", 0.87, 0.89, -0.06, -0.03, 1.18, 1.20, "brass")
    add_open_door_box("Handle_Standoff_Bot", 0.87, 0.89, -0.06, -0.03, 0.96, 0.98, "brass")
    hstar_x, hstar_y = _rot2d(0.88, -0.072, open_deg)
    items.append(
        prism_front_y_at(
            "Door_L_Handle_Star",
            COL_EXT,
            hx + hstar_x,
            hy + hstar_y - 0.010,
            hy + hstar_y + 0.010,
            1.08,
            star_points_2d(0.048, 0.021),
            "yellow_star",
            yaw_deg=open_deg,
        )
    )

    # 3. Right Picture Display Window (X in [+0.45, +3.65])
    items.append(box_at("DisplayWin_Base_Plinth", COL_EXT, 0.45, 3.65, -0.18, 0.00, z_street, 0.14, "terrazzo_matte", uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.append(box_at("DisplayWin_Dado_Stripes", COL_EXT, 0.45, 3.65, -0.18, 0.00, 0.14, 0.68, "wall_facade_stripes", uv_mode="tile", uv_scale=(1.0, 1.0)))
    items.append(box_at("DisplayWin_Sill_Cap", COL_EXT, 0.45, 3.65, -0.21, 0.04, 0.68, 0.73, "terrazzo_polished", rounded=0.010, uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.extend(
        _build_steel_grid_window(
            "DisplayWin_Grid",
            COL_EXT,
            "XZ",
            -0.06,
            0.45,
            3.65,
            0.73,
            z_fbot,
            cols=3,
            rows=3,
            frame_t=0.045,
            mullion_t=0.028,
            depth_t=0.06,
        )
    )

    # 4. Exterior Display Window Plinth inside (X=+1.75, Y=0.58, Z=0.08..0.78 = Z_WINDOW_PLINTH)
    z_plinth_top = LAYOUT["Z_WINDOW_PLINTH"]  # 0.78
    items.append(cylinder_at("WinPlinth_Base_Terrazzo", COL_EXT, 1.75, 0.58, z_floor, 0.07, 0.38, "terrazzo_matte", segments=32))
    items.append(cylinder_at("WinPlinth_Drum_Blush", COL_EXT, 1.75, 0.58, 0.15, 0.56, 0.32, "pink_blush", segments=32))
    items.append(cylinder_at("WinPlinth_Collar_Brass", COL_EXT, 1.75, 0.58, 0.71, 0.03, 0.345, "brass", segments=32))
    items.append(cylinder_at("WinPlinth_Cap_Terrazzo", COL_EXT, 1.75, 0.58, 0.74, z_plinth_top - 0.74, 0.37, "terrazzo_polished", segments=32))

    # 5. Main Architectural Fascia & Signboard (Z=3.18..4.06, cutaway_hide=True)
    items.append(box_at("Fascia_Structural_Board", COL_EXT, -4.25, 4.25, -0.26, 0.02, 3.22, 4.02, "white_matte", cutaway_hide=True))
    items.append(
        box_at(
            "Fascia_Main_Signboard",
            COL_EXT,
            -2.00,
            2.00,
            -0.285,
            -0.26,
            3.22,
            4.02,
            "sign_main_fascia",
            uv_mode="fit_front",
            cutaway_hide=True,
        )
    )
    for side, fx0, fx1 in [("L", -4.12, -2.09), ("R", 2.09, 4.12)]:
        items.append(box_at(f"Fascia_Panel_{side}", COL_EXT, fx0, fx1, -0.275, -0.26, 3.28, 3.96, "pink_blush", rounded=0.015, cutaway_hide=True))
        sx_mid = (fx0 + fx1) * 0.5
        if side == "R":
            items.append(prism_front_y_at("Fascia_Star_R1", COL_EXT, sx_mid - 0.35, -0.30, -0.275, 3.62, star_points_2d(0.15, 0.065), "yellow_star", cutaway_hide=True))
            items.append(prism_front_y_at("Fascia_Star_R2", COL_EXT, sx_mid + 0.35, -0.30, -0.275, 3.62, star_points_2d(0.11, 0.048), "cyan", cutaway_hide=True))

    items.append(box_at("Fascia_Top_Cornice", COL_EXT, -4.32, 4.32, -0.34, 0.04, 4.02, 4.10, "pink_hot", rounded=0.012, cutaway_hide=True))
    items.append(box_at("Fascia_Bot_Architrave", COL_EXT, -4.30, 4.30, -0.32, 0.03, 3.16, 3.22, "pink_hot", rounded=0.010, cutaway_hide=True))
    items.append(
        prism_front_y_at(
            "Fascia_Scalloped_Valance",
            COL_EXT,
            0.0,
            -0.305,
            -0.265,
            3.12,
            scalloped_band_points_2d(8.56, 0.075, scallops=28, scallop_depth=0.040),
            "pink_hot",
            cutaway_hide=True,
        )
    )

    house_emblem_pts = [(-0.24, -0.22), (0.24, -0.22), (0.24, 0.08), (0.0, 0.28), (-0.24, 0.08)]
    items.append(prism_front_y_at("Fascia_Emblem_House", COL_EXT, -3.55, -0.315, -0.275, 3.62, house_emblem_pts, "cyan", cutaway_hide=True))
    items.append(prism_front_y_at("Fascia_Emblem_Star", COL_EXT, -3.55, -0.340, -0.315, 3.60, star_points_2d(0.13, 0.056), "yellow_star", cutaway_hide=True))
    items.append(prism_front_y_at("Fascia_Emblem_AccentStar", COL_EXT, -2.68, -0.315, -0.275, 3.62, star_points_2d(0.12, 0.052), "pink_hot", cutaway_hide=True))

    # 6. Whimsical Asymmetrical House-Gable Crown Parapet (Z=4.10..5.38, cutaway_hide=True)
    gable_pts = [
        (-4.25, z_ftop - 4.60),
        (4.25, z_ftop - 4.60),
        (4.25, 4.40 - 4.60),
        (-1.10, z_peak - 4.60),
    ]
    items.append(prism_front_y_at("Gable_Crown_Parapet", COL_EXT, 0.0, -0.24, 0.04, 4.60, gable_pts, "pink_blush", cutaway_hide=True))

    left_dx, left_dz = (-1.10 - (-4.25)), (z_peak - z_ftop)
    left_ang_deg = math.degrees(math.atan2(left_dz, left_dx))
    left_len = math.hypot(left_dx, left_dz) + 0.30
    items.append(
        MeshItem(
            name="Gable_Coping_Left",
            collection=COL_EXT,
            kind="rounded_box",
            material="pink_hot",
            loc=((-4.25 - 1.10) * 0.5 - 0.06, -0.19, (z_ftop + z_peak) * 0.5 + 0.04),
            rot_deg=(0.0, -left_ang_deg, 0.0),
            params={"size": (left_len, 0.54, 0.11), "radius": 0.022, "segments": 4},
            cutaway_hide=True,
            smooth=True,
        )
    )
    right_dx, right_dz = (4.25 - (-1.10)), (4.40 - z_peak)
    right_ang_deg = math.degrees(math.atan2(-right_dz, right_dx))
    right_len = math.hypot(right_dx, right_dz) + 0.30
    items.append(
        MeshItem(
            name="Gable_Coping_Right",
            collection=COL_EXT,
            kind="rounded_box",
            material="pink_hot",
            loc=((-1.10 + 4.25) * 0.5 + 0.06, -0.19, (z_peak + 4.40) * 0.5 + 0.04),
            rot_deg=(0.0, right_ang_deg, 0.0),
            params={"size": (right_len, 0.54, 0.11), "radius": 0.022, "segments": 4},
            cutaway_hide=True,
            smooth=True,
        )
    )
    items.append(box_at("Gable_Ridge_Cap", COL_EXT, -1.24, -0.96, -0.47, 0.09, z_peak - 0.02, z_peak + 0.12, "pink_hot", rounded=0.025, cutaway_hide=True))

    # Lime chimney accent block on right roof slope
    items.append(box_at("Gable_Lime_Chimney", COL_EXT, 2.60, 3.20, -0.26, 0.04, 4.35, 5.10, "lime", rounded=0.02, cutaway_hide=True))
    items.append(box_at("Gable_Lime_Chimney_Cap", COL_EXT, 2.54, 3.26, -0.30, 0.08, 5.06, 5.15, "pink_hot", rounded=0.018, cutaway_hide=True))

    # Glowing 5-point Star Transom Cutout centered at (-1.10, -0.27, 4.65)
    items.append(
        MeshItem(
            name="Gable_Star_Cyan_Ring",
            collection=COL_EXT,
            kind="torus",
            material="cyan",
            loc=(-1.10, -0.265, 4.65),
            rot_deg=(90.0, 0.0, 0.0),
            params={"major_radius": 0.30, "minor_radius": 0.032, "major_segments": 32, "minor_segments": 10},
            cutaway_hide=True,
            smooth=True,
        )
    )
    items.append(cylinder_oriented("Gable_Star_Backing", COL_EXT, (-1.10, -0.255, 4.65), 0.04, 0.28, "pink_hot", rot_deg=(90.0, 0.0, 0.0), segments=32, cutaway_hide=True))
    items.append(prism_front_y_at("Gable_Star_Emissive", COL_EXT, -1.10, -0.295, -0.260, 4.65, star_points_2d(0.22, 0.095), "emissive_warm", cutaway_hide=True))

    # 7. Sloped Striped Boutique Awning over Right Window (X=+0.35..+3.85, Y=-0.16..-1.35, Z=3.16..2.52)
    awn_run = 1.35 - 0.16
    awn_drop = 3.16 - 2.52
    awn_ang = math.degrees(math.atan2(awn_drop, awn_run))
    awn_len = math.hypot(awn_run, awn_drop)
    items.append(
        MeshItem(
            name="Awning_Right_Striped_Deck",
            collection=COL_EXT,
            kind="box",
            material="awning_stripes",
            loc=(2.10, -0.755, 2.84),
            rot_deg=(awn_ang, 0.0, 0.0),
            params={"size": (3.50, awn_len, 0.036)},
            uv_mode="tile",
            uv_scale=(1.1, 0.75),
            smooth=False,
        )
    )
    gusset_pts = [(0.595, 0.32), (-0.595, -0.32), (0.595, -0.32)]
    for side, gx0, gx1 in [("L", 0.355, 0.385), ("R", 3.815, 3.845)]:
        items.append(prism_side_x_at(f"Awning_Right_Gusset_{side}", COL_EXT, gx0, gx1, -0.755, 2.84, gusset_pts, "white_matte"))
        items.append(
            MeshItem(
                name=f"Awning_Right_TensionRod_{side}",
                collection=COL_EXT,
                kind="tube_curve",
                material="brass",
                loc=((gx0 + gx1) * 0.5, -0.755, 2.52),
                params={"points": [(0.0, 0.58, -0.26), (0.0, -0.58, 0.0)], "radius": 0.012, "segments": 10},
                smooth=True,
            )
        )
    items.append(box_at("Awning_Right_Cyan_Piping", COL_EXT, 0.34, 3.86, -1.365, -1.335, 2.50, 2.535, "cyan", rounded=0.008))
    items.append(
        prism_front_y_at(
            "Awning_Right_Valance",
            COL_EXT,
            2.10,
            -1.365,
            -1.335,
            2.435,
            scalloped_band_points_2d(3.52, 0.13, scallops=14, scallop_depth=0.042),
            "pink_hot",
        )
    )

    # Mini Pastel Cyan Entrance Canopy over Left Door (X=-2.65..-0.35, Y=-0.16..-0.75, Z=3.16..2.88)
    can_run = 0.75 - 0.16
    can_drop = 3.16 - 2.88
    can_ang = math.degrees(math.atan2(can_drop, can_run))
    can_len = math.hypot(can_run, can_drop)
    items.append(
        MeshItem(
            name="Awning_Door_Cyan_Deck",
            collection=COL_EXT,
            kind="box",
            material="cyan",
            loc=(-1.50, -0.455, 3.02),
            rot_deg=(can_ang, 0.0, 0.0),
            params={"size": (2.30, can_len, 0.032)},
            smooth=False,
        )
    )
    items.append(box_at("Awning_Door_Cyan_Edge", COL_EXT, -2.66, -0.34, -0.765, -0.735, 2.86, 2.895, "white_matte", rounded=0.008))
    items.append(
        prism_front_y_at(
            "Awning_Door_Valance",
            COL_EXT,
            -1.50,
            -0.765,
            -0.735,
            2.81,
            scalloped_band_points_2d(2.30, 0.10, scallops=10, scallop_depth=0.035),
            "pink_hot",
        )
    )
    for side, sx in [("L", -2.62), ("R", -0.38)]:
        items.append(
            MeshItem(
                name=f"Awning_Door_Arm_{side}",
                collection=COL_EXT,
                kind="tube_curve",
                material="brass",
                loc=(sx, -0.455, 2.88),
                params={"points": [(0.0, 0.29, -0.24), (0.0, -0.28, 0.0)], "radius": 0.011, "segments": 10},
                smooth=True,
            )
        )

    # 8. Sidewalk Props (Planters, Pier Sconces, Angled A-Frame Sandwich Board)
    planters = [("L", -3.75, -0.58, "pink_soft"), ("R", 3.85, -0.58, "cyan")]
    foliage_offsets = [
        (0.00, 0.00, 0.62, 0.22, "foliage"),
        (-0.12, -0.08, 0.56, 0.16, "foliage_deep"),
        (0.13, -0.05, 0.58, 0.15, "foliage_deep"),
        (-0.06, 0.12, 0.66, 0.17, "foliage"),
        (0.08, 0.10, 0.72, 0.16, "foliage_deep"),
        (0.00, -0.02, 0.84, 0.15, "foliage"),
    ]
    for label, px, py, pmat in planters:
        items.append(cylinder_at(f"Planter_{label}_Body", COL_EXT, px, py, z_street, 0.42, 0.22, pmat, radius_top=0.25, segments=24))
        items.append(cylinder_at(f"Planter_{label}_Rim", COL_EXT, px, py, 0.41, 0.04, 0.265, "white_matte", segments=24))
        items.append(cylinder_at(f"Planter_{label}_Soil", COL_EXT, px, py, 0.38, 0.04, 0.22, "choco_dark", segments=18))
        for k in range(8):
            ang = k * (math.pi / 4.0)
            rx = px + 0.245 * math.cos(ang)
            ry = py + 0.245 * math.sin(ang)
            items.append(cylinder_at(f"Planter_{label}_Rib_{k}", COL_EXT, rx, ry, 0.03, 0.37, 0.015, pmat, segments=8))
        for idx, (fx, fy, fz, fr, fmat) in enumerate(foliage_offsets):
            items.append(
                MeshItem(
                    name=f"Planter_{label}_Bush_{idx}",
                    collection=COL_EXT,
                    kind="sphere",
                    material=fmat,
                    loc=(px + fx, py + fy, fz),
                    params={"radius": fr, "segments": 14, "rings": 10},
                    smooth=True,
                )
            )
        for pidx, (sx, sy, sz_top) in enumerate([(-0.08, -0.06, 0.96), (0.09, 0.04, 0.88)]):
            items.append(cylinder_at(f"Planter_{label}_PickStem_{pidx}", COL_EXT, px + sx, py + sy, 0.42, sz_top - 0.42, 0.005, "brass", segments=8))
            items.append(
                prism_front_y_at(
                    f"Planter_{label}_PickStar_{pidx}",
                    COL_EXT,
                    px + sx,
                    py + sy - 0.012,
                    py + sy + 0.012,
                    sz_top,
                    star_points_2d(0.055, 0.024),
                    "yellow_star",
                )
            )

    for idx, sx in enumerate([-3.38, 0.00, 3.93]):
        items.append(cylinder_oriented(f"Sconce_Ext_{idx}_Plate", COL_EXT, (sx, -0.192, 2.35), 0.025, 0.065, "brass", rot_deg=(90.0, 0.0, 0.0), segments=20))
        items.append(
            MeshItem(
                name=f"Sconce_Ext_{idx}_Arm",
                collection=COL_EXT,
                kind="tube_curve",
                material="brass",
                loc=(sx, -0.20, 2.35),
                params={"points": [(0.0, 0.0, 0.0), (0.0, -0.10, 0.02), (0.0, -0.14, -0.05)], "radius": 0.011, "segments": 10},
                smooth=True,
            )
        )
        items.append(
            MeshItem(
                name=f"Sconce_Ext_{idx}_Globe",
                collection=COL_EXT,
                kind="sphere",
                material="emissive_warm",
                loc=(sx, -0.34, 2.24),
                params={"radius": 0.065, "segments": 16, "rings": 10},
                smooth=True,
            )
        )
        items.append(cylinder_at(f"Sconce_Ext_{idx}_Cap", COL_EXT, sx, -0.34, 2.29, 0.025, 0.055, "pink_hot", radius_top=0.025, segments=18))

    # Angled Sidewalk A-Frame Sandwich Board (X=-0.30, Y=-1.35, Z=0.00)
    ax, ay, ayaw = -0.30, -1.35, -16.0
    tilt = 13.0
    hinge_z = 0.92
    half_spread = 0.24
    for side, sgn, yaw_add in [("F", -1.0, 0.0), ("B", 1.0, 180.0)]:
        panel_cx_off, panel_cy_off = _rot2d(0.0, sgn * (half_spread * 0.48), ayaw)
        items.append(
            MeshItem(
                name=f"AFrame_Frame_{side}",
                collection=COL_EXT,
                kind="rounded_box",
                material="pink_hot",
                loc=(ax + panel_cx_off, ay + panel_cy_off, 0.46),
                rot_deg=(-tilt, 0.0, ayaw + yaw_add),
                params={"size": (0.58, 0.032, 0.94), "radius": 0.010, "segments": 4},
                smooth=True,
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
    items.append(
        MeshItem(
            name="AFrame_Top_Hinge",
            collection=COL_EXT,
            kind="box",
            material="brass",
            loc=(ax, ay, hinge_z),
            rot_deg=(0.0, 0.0, ayaw),
            params={"size": (0.59, 0.045, 0.030)},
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
            params={"size": (0.52, 0.30, 0.012)},
            smooth=False,
        )
    )

    return items


def _build_interior_shell() -> List[MeshItem]:
    """Sealed back wall, aqua tiles, menu board, 3-tier shelving, left & right interior walls."""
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
    items.append(box_at("BackWall_Aqua_Backsplash", COL_SHELL, x_in_min, 1.82, y_back, y_back + 0.018, z_floor, 2.04, "wall_aqua_tiles", uv_mode="tile", uv_scale=(1.6, 1.6)))
    items.append(box_at("BackWall_Tile_Trim_Ledge", COL_SHELL, x_in_min, 1.82, y_back - 0.016, y_back + 0.018, 2.04, 2.068, "white_matte"))
    items.append(box_at("BackWall_Upper_Blush", COL_SHELL, x_in_min, 1.82, y_back, y_back + 0.018, 2.068, z_ceil, "pink_blush"))

    # 2. Back Kitchen Corridor Archway (X=+1.82..+3.10, Y=6.80..7.38)
    items.append(box_at("BackWall_Arch_Header", COL_SHELL, 1.82, 3.10, y_back, y_back + 0.18, 2.62, z_ceil, "pink_blush"))
    items.append(box_at("Kitchen_Corridor_Wall_L", COL_SHELL, 1.76, 1.82, y_back + 0.18, 7.38, z_street, z_ceil, "pink_blush"))
    items.append(box_at("Kitchen_Corridor_Wall_R", COL_SHELL, 3.10, 3.16, y_back + 0.18, 7.38, z_street, z_ceil, "pink_blush"))
    items.append(box_at("Kitchen_Corridor_Wall_Back", COL_SHELL, 1.76, 3.16, 7.34, 7.40, z_street, z_ceil, "cream_plaster"))
    items.append(box_at("Kitchen_Corridor_Ceiling", COL_SHELL, 1.76, 3.16, y_back + 0.18, 7.40, 3.10, z_ceil, "white_matte"))
    items.append(box_at("Kitchen_DoorFrame_L", COL_SHELL, 1.82, 1.90, y_back + 0.04, y_back + 0.18, z_floor, 2.54, "oak"))
    items.append(box_at("Kitchen_DoorFrame_R", COL_SHELL, 3.02, 3.10, y_back + 0.04, y_back + 0.18, z_floor, 2.54, "oak"))
    items.append(box_at("Kitchen_DoorFrame_Top", COL_SHELL, 1.82, 3.10, y_back + 0.04, y_back + 0.18, 2.54, 2.62, "oak"))
    items.append(box_at("Kitchen_Door_Stile_L", COL_SHELL, 1.90, 1.99, y_back + 0.08, y_back + 0.14, z_floor + 0.005, 2.54, "oak"))
    items.append(box_at("Kitchen_Door_Stile_R", COL_SHELL, 2.93, 3.02, y_back + 0.08, y_back + 0.14, z_floor + 0.005, 2.54, "oak"))
    items.append(box_at("Kitchen_Door_KickPanel", COL_SHELL, 1.99, 2.93, y_back + 0.085, y_back + 0.135, z_floor + 0.005, 0.96, "oak"))
    items.append(box_at("Kitchen_Door_TopRail", COL_SHELL, 1.99, 2.93, y_back + 0.08, y_back + 0.14, 2.44, 2.54, "oak"))
    items.append(box_at("Kitchen_Door_FrostedGlass", COL_SHELL, 1.99, 2.93, y_back + 0.10, y_back + 0.12, 0.96, 2.44, "glass_frosted"))
    items.append(box_at("Kitchen_Door_Handle", COL_SHELL, 1.94, 2.04, y_back + 0.04, y_back + 0.08, 1.03, 1.06, "brass"))
    items.append(box_at("Kitchen_Alcove_GlowBar", COL_SHELL, 2.05, 2.87, 7.26, 7.34, 2.05, 2.25, "emissive_warm"))

    # 3. Back Wall Right of Archway (X=+3.10..+4.20)
    items.append(box_at("BackWall_Right_Core", COL_SHELL, 3.10, x_out_max, y_back + 0.018, y_back + 0.18, z_street, z_ceil, "cream_plaster"))
    items.append(box_at("BackWall_Right_Lower", COL_SHELL, 3.10, x_in_max, y_back, y_back + 0.018, z_floor, 0.90, "terrazzo_matte", uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.append(box_at("BackWall_Right_Upper", COL_SHELL, 3.10, x_in_max, y_back, y_back + 0.018, 0.90, z_ceil, "pink_blush"))

    # 4. Illuminated Wall Menu Board (1.04m x 1.30m exact 4:5 aspect centered at X=-0.22)
    items.append(box_at("MenuBoard_Backplate", COL_SHELL, -0.74, 0.30, 6.762, 6.80, 1.72, 3.02, "white_matte"))
    items.append(box_at("MenuBoard_Graphic", COL_SHELL, -0.74, 0.30, 6.742, 6.762, 1.72, 3.02, "sign_menu_board", uv_mode="fit_front"))
    items.append(box_at("MenuBoard_Frame_Top", COL_SHELL, -0.78, 0.34, 6.73, 6.80, 3.02, 3.06, "pink_hot", rounded=0.01))
    items.append(box_at("MenuBoard_Frame_Bot", COL_SHELL, -0.78, 0.34, 6.73, 6.80, 1.68, 1.72, "pink_hot", rounded=0.01))
    items.append(box_at("MenuBoard_Frame_L", COL_SHELL, -0.78, -0.74, 6.73, 6.80, 1.72, 3.02, "pink_hot", rounded=0.01))
    items.append(box_at("MenuBoard_Frame_R", COL_SHELL, 0.30, 0.34, 6.73, 6.80, 1.72, 3.02, "pink_hot", rounded=0.01))
    items.append(box_at("MenuBoard_LED_Bar", COL_SHELL, -0.70, 0.26, 6.72, 6.745, 3.00, 3.02, "emissive_warm"))

    # 5. 3 Tiers of Floating Blush Shelving at EXACT Z_SHELF_1/2/3 (Y=6.44..6.80, thickness 0.04m)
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
                items.append(box_at(f"Shelf_{wname}_{tname}_Bracket_{int(b_frac*100)}", COL_SHELL, bx - 0.015, bx + 0.015, 6.72, 6.80, z_top - 0.065, z_top - 0.04, "brass"))

    # 6. Left Interior & Side-Window Wall (X=-4.20..-4.02, Y=0.00..6.80)
    items.append(box_at("LeftWall_Front_Dado", COL_SHELL, x_out_min, x_in_min, 0.00, 4.15, z_street, 0.50, "terrazzo_matte", uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.append(box_at("LeftWall_Front_Sill", COL_SHELL, x_out_min - 0.015, x_in_min, 0.00, 4.15, 0.50, 0.54, "terrazzo_polished", uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.append(box_at("LeftWall_Front_CornerPier", COL_SHELL, x_out_min, x_in_min, 0.00, 0.15, 0.54, z_fbot, "pink_blush"))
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
            depth_t=0.06,
        )
    )
    items.append(box_at("LeftWall_Front_UpperClerestory", COL_SHELL, x_out_min, x_in_min, 0.00, 4.15, z_fbot, z_ceil, "white_matte", cutaway_hide=True))

    # Rear-Left solid pier (Y=4.15..6.80)
    items.append(box_at("LeftWall_Rear_ExtStucco", COL_SHELL, x_out_min, x_in_min - 0.018, 4.15, y_back + 0.18, z_street, z_ceil, "cream_plaster"))
    items.append(box_at("LeftWall_Rear_AquaTiles", COL_SHELL, x_in_min - 0.018, x_in_min, 4.15, y_back, z_floor, 2.04, "wall_aqua_tiles", uv_mode="tile", uv_scale=(1.6, 1.6)))
    items.append(box_at("LeftWall_Rear_TileTrim", COL_SHELL, x_in_min - 0.018, x_in_min + 0.016, 4.15, y_back, 2.04, 2.068, "white_matte"))
    items.append(box_at("LeftWall_Rear_UpperBlush", COL_SHELL, x_in_min - 0.018, x_in_min, 4.15, y_back, 2.068, z_ceil, "pink_blush"))
    items.append(cylinder_oriented("LeftWall_Sconce_Disc", COL_SHELL, (x_in_min + 0.012, 4.55, 2.25), 0.02, 0.085, "brass", rot_deg=(0.0, 90.0, 0.0), segments=24))
    items.append(MeshItem(name="LeftWall_Sconce_Bulb", collection=COL_SHELL, kind="sphere", material="emissive_warm", loc=(x_in_min + 0.04, 4.55, 2.25), params={"radius": 0.045, "segments": 14, "rings": 10}, smooth=True))

    # 7. Right Interior Wall (X=+4.02..+4.20, Y=0.00..6.80)
    items.append(box_at("RightWall_Core", COL_SHELL, x_in_max + 0.018, x_out_max, 0.00, y_back + 0.18, z_street, z_ceil, "cream_plaster"))
    items.append(box_at("RightWall_Baseboard", COL_SHELL, x_in_max, x_in_max + 0.018, 0.00, y_back, z_floor, 0.16, "white_matte"))
    items.append(box_at("RightWall_Cyan_Dado", COL_SHELL, x_in_max, x_in_max + 0.018, 0.00, y_back, 0.16, 1.02, "cyan_pale"))
    for bi in range(26):
        by = 0.14 + bi * 0.255
        if by < 1.94 or (by > 5.86 and by < y_back - 0.10):
            items.append(box_at(f"RightWall_Dado_Bead_{bi:02d}", COL_SHELL, x_in_max - 0.010, x_in_max, by - 0.010, by + 0.010, 0.16, 1.02, "cyan"))
    items.append(box_at("RightWall_ChairRail_Front", COL_SHELL, x_in_max - 0.020, x_in_max + 0.018, 0.00, 2.00, 1.02, 1.07, "white_matte", rounded=0.008))
    items.append(box_at("RightWall_ChairRail_Back", COL_SHELL, x_in_max - 0.020, x_in_max + 0.018, 5.80, y_back, 1.02, 1.07, "white_matte", rounded=0.008))
    items.append(box_at("RightWall_Upper_Stripes", COL_SHELL, x_in_max, x_in_max + 0.018, 0.00, y_back, 1.07, z_ceil, "wall_pink_stripes", uv_mode="tile", uv_scale=(0.8, 0.8)))

    return items


def _build_roof_and_ceiling() -> List[MeshItem]:
    """Stepped mezzanine light well, oak clerestory transoms, 6 oak rafters, and roof deck (ALL cutaway_hide=True)."""
    items: List[MeshItem] = []
    z_ceil = LAYOUT["Z_CEIL"]  # 3.80

    items.append(box_at("Ceiling_Soffit_Back", COL_ROOF, -4.20, 4.20, 3.90, 6.98, z_ceil, 3.94, "white_matte", cutaway_hide=True))
    items.append(box_at("Ceiling_Soffit_Left", COL_ROOF, -4.20, -2.20, 0.00, 3.90, z_ceil, 3.94, "white_matte", cutaway_hide=True))
    items.append(box_at("Ceiling_Soffit_Right", COL_ROOF, 1.80, 4.20, 0.00, 3.90, z_ceil, 3.94, "white_matte", cutaway_hide=True))
    items.append(box_at("Ceiling_Soffit_Front", COL_ROOF, -2.20, 1.80, 0.00, 0.45, z_ceil, 3.94, "white_matte", cutaway_hide=True))

    items.append(box_at("Mezz_Well_Wall_L", COL_ROOF, -2.28, -2.20, 0.45, 3.90, z_ceil, 4.35, "white_matte", cutaway_hide=True))
    items.append(box_at("Mezz_Well_Wall_R", COL_ROOF, 1.80, 1.88, 0.45, 3.90, z_ceil, 4.35, "white_matte", cutaway_hide=True))
    items.append(box_at("Mezz_Well_Wall_Front", COL_ROOF, -2.20, 1.80, 0.37, 0.45, z_ceil, 4.35, "white_matte", cutaway_hide=True))
    items.append(box_at("Mezz_Well_Wall_Back", COL_ROOF, -2.20, 1.80, 3.90, 3.98, 4.28, 4.38, "white_matte", cutaway_hide=True))

    items.append(box_at("Mezz_Clerestory_Frame_Bot", COL_ROOF, -2.18, 1.78, 3.87, 3.95, 3.80, 3.85, "oak", cutaway_hide=True))
    items.append(box_at("Mezz_Clerestory_Frame_Top", COL_ROOF, -2.18, 1.78, 3.87, 3.95, 4.24, 4.29, "oak", cutaway_hide=True))
    for i in range(6):
        mx = -2.16 + i * (3.92 / 5.0)
        items.append(box_at(f"Mezz_Clerestory_Mullion_{i}", COL_ROOF, mx - 0.025, mx + 0.025, 3.87, 3.95, 3.85, 4.24, "oak", cutaway_hide=True))
    items.append(box_at("Mezz_Clerestory_Glass", COL_ROOF, -2.14, 1.74, 3.90, 3.92, 3.85, 4.24, "glass_frosted", cutaway_hide=True))
    items.append(box_at("Mezz_Clerestory_Glow", COL_ROOF, -2.05, 1.65, 3.96, 4.02, 3.92, 4.18, "emissive_warm", cutaway_hide=True))

    # 6 Transverse Oak Timber Ceiling Rafters + collector beam across right span
    items.append(box_at("Ceiling_Oak_CollectorBeam", COL_ROOF, 1.66, 1.82, 0.15, 5.45, 3.63, 3.79, "oak", cutaway_hide=True))
    items.append(
        MeshItem(
            name="Ceiling_Oak_DiagBrace",
            collection=COL_ROOF,
            kind="box",
            material="oak",
            loc=(1.74, 3.20, 3.56),
            rot_deg=(0.0, 0.0, 14.0),
            params={"size": (0.11, 3.60, 0.14)},
            cutaway_hide=True,
            smooth=False,
        )
    )
    for idx, ry in enumerate([0.80, 1.65, 2.50, 3.35, 4.20, 5.05]):
        items.append(box_at(f"Ceiling_Oak_Rafter_{idx+1}", COL_ROOF, 1.82, 4.02, ry - 0.055, ry + 0.055, 3.65, 3.79, "oak", cutaway_hide=True))

    # Exterior watertight Roof Deck + Light Well skylight cap + hot-pink parapet coping
    items.append(box_at("Roof_Deck_Back", COL_ROOF, -4.22, 4.22, 3.90, 6.98, 3.94, 4.08, "white_matte", cutaway_hide=True))
    items.append(box_at("Roof_Deck_Left", COL_ROOF, -4.22, -2.20, 0.00, 3.90, 3.94, 4.08, "white_matte", cutaway_hide=True))
    items.append(box_at("Roof_Deck_Right", COL_ROOF, 1.80, 4.22, 0.00, 3.90, 3.94, 4.08, "white_matte", cutaway_hide=True))
    items.append(box_at("Roof_Deck_Front", COL_ROOF, -2.20, 1.80, 0.00, 0.45, 3.94, 4.08, "white_matte", cutaway_hide=True))
    items.append(box_at("Roof_LightWell_Skylight", COL_ROOF, -2.26, 1.86, 0.39, 3.96, 4.35, 4.42, "glass_frosted", cutaway_hide=True))
    items.append(box_at("Roof_Parapet_L", COL_ROOF, -4.26, -4.12, 0.00, 7.00, 4.08, 4.18, "pink_hot", cutaway_hide=True))
    items.append(box_at("Roof_Parapet_R", COL_ROOF, 4.12, 4.26, 0.00, 7.00, 4.08, 4.18, "pink_hot", cutaway_hide=True))
    items.append(box_at("Roof_Parapet_Back", COL_ROOF, -4.26, 4.26, 6.86, 7.02, 4.08, 4.18, "pink_hot", cutaway_hide=True))

    return items


def _build_counters_and_lighting() -> List[MeshItem]:
    """L-shaped cream terrazzo counter, refrigerated vitrine, 3 cone pendants, and star chandelier."""
    items: List[MeshItem] = []

    z_floor = LAYOUT["Z_FLOOR"]              # 0.08
    z_cnt_top = LAYOUT["Z_COUNTER_TOP"]      # 0.94
    z_vit_bot = LAYOUT["Z_VITRINE_BOTTOM"]   # 0.96
    z_vit_mid = LAYOUT["Z_VITRINE_MID"]      # 1.24
    z_vit_top = LAYOUT["Z_VITRINE_TOP"]      # 1.52

    cx0, cx1 = LAYOUT["COUNTER_X_MIN"], LAYOUT["COUNTER_X_MAX"]  # -1.96, +1.66
    cy0, cy1 = LAYOUT["COUNTER_Y_MIN"], LAYOUT["COUNTER_Y_MAX"]  # 3.56, 4.44
    vx0, vx1 = LAYOUT["VITRINE_X_MIN"], LAYOUT["VITRINE_X_MAX"]  # -1.92, +0.44

    # 1. Main L-Shaped Cream Terrazzo Counter & Return Service Wing
    items.append(box_at("Counter_Main_ToeKick", COL_COUNTER, cx0 + 0.06, cx1 - 0.06, cy0 + 0.06, cy1 - 0.04, z_floor, 0.15, "ink_steel"))
    items.append(box_at("Counter_Wing_ToeKick", COL_COUNTER, cx0 + 0.06, -1.20, cy1 - 0.04, 5.41, z_floor, 0.15, "ink_steel"))

    body_poly = rounded_corners_rect_2d(cx1 - cx0, cy1 - cy0, r_fl=0.14, r_fr=0.14, r_br=0.10, r_bl=0.0, segs=6)
    items.append(prism_z_at("Counter_Main_Body", COL_COUNTER, (cx0 + cx1) * 0.5, (cy0 + cy1) * 0.5, 0.15, 0.90, body_poly, "terrazzo_matte", uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.append(box_at("Counter_Wing_Body", COL_COUNTER, cx0, -1.16, cy1, 5.45, 0.15, 0.90, "terrazzo_matte", uv_mode="tile", uv_scale=(0.8, 0.8)))

    top_poly = rounded_corners_rect_2d((cx1 - cx0) + 0.04, (cy1 - cy0) + 0.04, r_fl=0.15, r_fr=0.15, r_br=0.11, r_bl=0.0, segs=6)
    items.append(prism_z_at("Counter_Main_TopSlab", COL_COUNTER, (cx0 + cx1) * 0.5, (cy0 + cy1) * 0.5, 0.90, z_cnt_top, top_poly, "terrazzo_polished", uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.append(box_at("Counter_Wing_TopSlab", COL_COUNTER, cx0 - 0.02, -1.14, cy1 + 0.02, 5.47, 0.90, z_cnt_top, "terrazzo_polished", uv_mode="tile", uv_scale=(0.8, 0.8)))

    items.append(box_at("Counter_Vent_Frame", COL_COUNTER, -1.65, 0.30, cy1, cy1 + 0.015, 0.24, 0.56, "chrome"))
    for si in range(6):
        sz = 0.28 + si * 0.045
        items.append(box_at(f"Counter_Vent_Slat_{si}", COL_COUNTER, -1.60, 0.25, cy1 + 0.015, cy1 + 0.024, sz, sz + 0.015, "ink_steel"))
    for di, (dx0, dx1) in enumerate([(0.48, 0.98), (1.02, 1.52)]):
        items.append(box_at(f"Counter_POS_CabDoor_{di}", COL_COUNTER, dx0, dx1, cy1, cy1 + 0.015, 0.20, 0.84, "oak"))
        items.append(box_at(f"Counter_POS_CabPull_{di}", COL_COUNTER, dx0 + 0.04, dx0 + 0.06, cy1 + 0.015, cy1 + 0.032, 0.68, 0.78, "brass"))
    items.append(box_at("Counter_Wing_CabDoor", COL_COUNTER, -1.16, -1.145, 4.58, 5.36, 0.20, 0.84, "oak"))

    # 2. Glass Refrigerated Display Vitrine (X=-1.92..+0.44, Y=3.58..4.40, Z=0.94..1.52)
    vy0, vy1 = 3.58, 4.40
    rail_t = 0.022
    items.append(box_at("Vitrine_ColdBed_Base", COL_COUNTER, vx0 + 0.02, vx1 - 0.02, vy0 + 0.02, vy1 - 0.02, z_cnt_top, 0.954, "chrome"))
    for zname, tx0, tx1 in [("Celebration", -1.84, -0.50), ("Petite", -0.44, 0.39)]:
        items.append(box_at(f"Vitrine_TrayRim_{zname}", COL_COUNTER, tx0, tx1, 3.68, 4.28, 0.954, z_vit_bot - 0.001, "brass"))
        items.append(box_at(f"Vitrine_TrayMat_{zname}", COL_COUNTER, tx0 + 0.015, tx1 - 0.015, 3.695, 4.265, 0.955, z_vit_bot, "white_ceramic"))

    for zname, zb, zt in [("Bot", z_cnt_top, z_cnt_top + rail_t), ("Top", z_vit_top - rail_t, z_vit_top)]:
        items.append(box_at(f"Vitrine_Rail_{zname}_Front", COL_COUNTER, vx0, vx1, vy0, vy0 + rail_t, zb, zt, "chrome"))
        items.append(box_at(f"Vitrine_Rail_{zname}_Back", COL_COUNTER, vx0, vx1, vy1 - rail_t, vy1, zb, zt, "chrome"))
        items.append(box_at(f"Vitrine_Rail_{zname}_Left", COL_COUNTER, vx0, vx0 + rail_t, vy0 + rail_t, vy1 - rail_t, zb, zt, "chrome"))
        items.append(box_at(f"Vitrine_Rail_{zname}_Right", COL_COUNTER, vx1 - rail_t, vx1, vy0 + rail_t, vy1 - rail_t, zb, zt, "chrome"))
    for ptag, px in [("FL", vx0), ("FC", -0.74 - rail_t * 0.5), ("FR", vx1 - rail_t)]:
        items.append(box_at(f"Vitrine_Post_{ptag}", COL_COUNTER, px, px + rail_t, vy0, vy0 + rail_t, z_cnt_top + rail_t, z_vit_top - rail_t, "chrome"))
    for ptag, px in [("BL", vx0), ("BC", -0.74 - rail_t * 0.5), ("BR", vx1 - rail_t)]:
        items.append(box_at(f"Vitrine_Post_{ptag}", COL_COUNTER, px, px + rail_t, vy1 - rail_t, vy1, z_cnt_top + rail_t, z_vit_top - rail_t, "chrome"))

    items.append(box_at("Vitrine_Glass_Front", COL_COUNTER, vx0 + rail_t, vx1 - rail_t, vy0 + 0.006, vy0 + 0.016, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))
    items.append(box_at("Vitrine_Glass_Top", COL_COUNTER, vx0 + rail_t, vx1 - rail_t, vy0 + rail_t, vy1 - rail_t, z_vit_top - 0.016, z_vit_top - 0.006, "glass_clear"))
    items.append(box_at("Vitrine_Glass_Left", COL_COUNTER, vx0 + 0.006, vx0 + 0.016, vy0 + rail_t, vy1 - rail_t, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))
    items.append(box_at("Vitrine_Glass_Right", COL_COUNTER, vx1 - 0.016, vx1 - 0.006, vy0 + rail_t, vy1 - rail_t, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))
    items.append(box_at("Vitrine_Glass_BackSlide_L", COL_COUNTER, vx0 + rail_t, -0.70, vy1 - 0.018, vy1 - 0.010, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))
    items.append(box_at("Vitrine_Glass_BackSlide_R", COL_COUNTER, -0.78, vx1 - rail_t, vy1 - 0.010, vy1 - 0.002, z_cnt_top + rail_t, z_vit_top - rail_t, "glass_clear"))

    items.append(box_at("Vitrine_MidShelf_Glass", COL_COUNTER, -1.88, 0.40, 3.90, 4.34, z_vit_mid - 0.014, z_vit_mid, "glass_clear"))
    for bidx, bx in enumerate([-1.82, -0.74, 0.34]):
        items.append(box_at(f"Vitrine_MidShelf_Bracket_{bidx}", COL_COUNTER, bx - 0.012, bx + 0.012, 4.33, 4.38, z_vit_mid - 0.048, z_vit_mid - 0.014, "chrome"))
    items.append(box_at("Vitrine_LED_Bar", COL_COUNTER, -1.86, 0.38, 3.59, 3.63, 1.486, 1.505, "emissive_warm"))

    # 3. 3 Drop Cone Pendant Lamps above Counter (raised cleanly to Z=2.58 so Cam_03 clears MenuBoard)
    for pidx, px in enumerate([-1.42, -0.15, 1.05]):
        items.append(cylinder_at(f"Pendant_Counter_{pidx}_Canopy", COL_COUNTER, px, 3.98, 3.775, 0.025, 0.055, "brass", segments=20))
        items.append(cylinder_at(f"Pendant_Counter_{pidx}_Rod", COL_COUNTER, px, 3.98, 2.74, 1.04, 0.008, "brass", segments=12))
        items.append(cylinder_at(f"Pendant_Counter_{pidx}_Neck", COL_COUNTER, px, 3.98, 2.71, 0.05, 0.026, "brass", segments=18))
        items.append(
            MeshItem(
                name=f"Pendant_Counter_{pidx}_Shade",
                collection=COL_COUNTER,
                kind="dome",
                material="pink_blush_gloss",
                loc=(px, 3.98, 2.58),
                scale=(1.0, 1.0, 0.95),
                params={"radius": 0.16, "segments": 28, "rings": 12},
                smooth=True,
            )
        )
        items.append(
            MeshItem(
                name=f"Pendant_Counter_{pidx}_Bulb",
                collection=COL_COUNTER,
                kind="sphere",
                material="emissive_warm",
                loc=(px, 3.98, 2.59),
                params={"radius": 0.036, "segments": 14, "rings": 10},
                smooth=True,
            )
        )

    # 4. Whimsical Star Pendant Chandelier above Cafe Bistro (X=+2.82, Y=3.90, Z=2.55)
    ch_x, ch_y, ch_z = 2.82, 3.90, 2.55
    items.append(cylinder_at("Chandelier_Canopy", COL_COUNTER, ch_x, ch_y, 3.775, 0.025, 0.075, "brass", segments=24))
    items.append(cylinder_at("Chandelier_Stem", COL_COUNTER, ch_x, ch_y, ch_z + 0.06, 3.78 - (ch_z + 0.06), 0.011, "brass", segments=14))
    items.append(cylinder_at("Chandelier_Hub", COL_COUNTER, ch_x, ch_y, ch_z + 0.05, 0.05, 0.045, "brass", segments=20))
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
    """Build one sculpted oak & woven rattan cane cafe chair centered at (cx, cy), local +X front."""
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
                params={"points": [(wbx, wby, 0.0), (wtx, wty, 0.36)], "radius": 0.014, "radius_end": 0.018, "segments": 10},
                smooth=True,
            )
        )

    items.append(
        MeshItem(
            name=f"{prefix}_Apron",
            collection=COL_CAFE,
            kind="rounded_box",
            material="oak",
            loc=(cx, cy, z_floor + 0.34),
            rot_deg=(0.0, 0.0, yaw_deg),
            params={"size": (0.34, 0.35, 0.045), "radius": 0.015, "segments": 4},
            smooth=True,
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
            params={"size": (0.37, 0.38, 0.040), "radius": 0.020, "segments": 5},
            smooth=True,
        )
    )

    arc_pts: List[Vec3] = []
    n_arc = 12
    arc_r = 0.185
    for k in range(n_arc + 1):
        ang = math.radians(95.0 + 170.0 * (k / n_arc))
        wx, wy = _rot2d(arc_r * math.cos(ang), arc_r * math.sin(ang), yaw_deg)
        arc_pts.append((wx, wy, 0.72))
    items.append(MeshItem(name=f"{prefix}_BackRail", collection=COL_CAFE, kind="tube_curve", material="oak", loc=(cx, cy, z_floor), params={"points": arc_pts, "radius": 0.018, "segments": 10}, smooth=True))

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
                smooth=True,
            )
        )

    mid_arc: List[Vec3] = []
    for k in range(n_arc + 1):
        ang = math.radians(102.0 + 156.0 * (k / n_arc))
        wx, wy = _rot2d((arc_r - 0.005) * math.cos(ang), (arc_r - 0.005) * math.sin(ang), yaw_deg)
        mid_arc.append((wx, wy, 0.56))
    items.append(MeshItem(name=f"{prefix}_CaneMidRail", collection=COL_CAFE, kind="tube_curve", material="rattan", loc=(cx, cy, z_floor), params={"points": mid_arc, "radius": 0.012, "segments": 8}, smooth=True))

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
                smooth=True,
            )
        )

    return items


def _build_cafe_seating_frames() -> List[MeshItem]:
    """Right tufted banquette, left window terrazzo bench, 2 bistro tables, and 4 oak/cane chairs."""
    items: List[MeshItem] = []

    z_floor = LAYOUT["Z_FLOOR"]          # 0.08
    z_banq = LAYOUT["Z_BANQUETTE_SEAT"]  # 0.50
    z_lbench = LAYOUT["Z_LEFT_BENCH"]    # 0.52
    z_table = LAYOUT["Z_TABLE_TOP"]      # 0.78

    # 1. Built-in Tufted Blush Velvet Banquette Bench (X=3.40..4.00, Y=2.00..5.80)
    items.append(box_at("Banquette_Kickplate", COL_CAFE, 3.45, 4.00, 2.02, 5.78, z_floor, 0.14, "ink_steel"))
    items.append(box_at("Banquette_WoodPlinth", COL_CAFE, 3.42, 4.00, 2.00, 5.80, 0.14, 0.38, "cream_plaster"))
    items.append(box_at("Banquette_Seat_Velvet", COL_CAFE, 3.40, 4.00, 2.00, 5.80, 0.38, z_banq, "pink_velvet", rounded=0.032))
    y_start, y_end, n_flutes = 2.02, 5.78, 15
    flute_w = (y_end - y_start) / n_flutes
    for fi in range(n_flutes):
        fy0 = y_start + fi * flute_w + 0.004
        fy1 = y_start + (fi + 1) * flute_w - 0.004
        items.append(box_at(f"Banquette_BackFlute_{fi:02d}", COL_CAFE, 3.86, 4.00, fy0, fy1, z_banq, 1.05, "pink_velvet", rounded=0.028))
    items.append(box_at("Banquette_Back_BrassTrim", COL_CAFE, 3.87, 4.01, 2.00, 5.80, 1.048, 1.070, "brass", rounded=0.008))

    # 2. Left Window Terrazzo Bench (X=-4.00..-3.45, Y=0.35..2.40, Z=0.08..0.52 = Z_LEFT_BENCH)
    items.append(box_at("LeftBench_Body", COL_CAFE, -4.00, -3.46, 0.35, 2.40, z_floor, 0.48, "terrazzo_matte", uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.append(box_at("LeftBench_TopSlab", COL_CAFE, -4.00, -3.44, 0.34, 2.41, 0.48, z_lbench, "terrazzo_polished", rounded=0.012, uv_mode="tile", uv_scale=(0.8, 0.8)))
    items.append(box_at("LeftBench_SeatPad", COL_CAFE, -3.96, -3.48, 0.45, 2.30, z_lbench, z_lbench + 0.048, "pink_velvet", rounded=0.022))
    items.append(cylinder_oriented("LeftBench_BolsterPillow", COL_CAFE, (-3.72, 0.56, z_lbench + 0.11), 0.36, 0.065, "pink_blush", rot_deg=(0.0, 90.0, 0.0), segments=20))

    # 3. 2 Round Cream Terrazzo & Brass Bistro Tables ((2.82, 2.85) & (2.82, 4.95))
    for tidx, (tx, ty) in enumerate([(2.82, 2.85), (2.82, 4.95)], start=1):
        items.append(cylinder_at(f"BistroTable_{tidx}_Base", COL_CAFE, tx, ty, z_floor, 0.030, 0.24, "brass", radius_top=0.22, segments=28))
        items.append(cylinder_at(f"BistroTable_{tidx}_NeckBot", COL_CAFE, tx, ty, 0.11, 0.045, 0.065, "brass", radius_top=0.036, segments=20))
        items.append(cylinder_at(f"BistroTable_{tidx}_Stem", COL_CAFE, tx, ty, 0.155, 0.565, 0.030, "brass", segments=20))
        items.append(cylinder_at(f"BistroTable_{tidx}_Mount", COL_CAFE, tx, ty, 0.72, 0.028, 0.14, "brass", radius_top=0.18, segments=24))
        items.append(cylinder_at(f"BistroTable_{tidx}_BrassRim", COL_CAFE, tx, ty, 0.745, 0.032, 0.386, "brass", segments=36))
        items.append(cylinder_at(f"BistroTable_{tidx}_Top", COL_CAFE, tx, ty, 0.748, z_table - 0.748, 0.380, "terrazzo_polished", segments=36))

    # 4. 4 Sculpted Oak & Woven Cane Cafe Chairs (zero table overlap)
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
    return items


def build_lights() -> List[LightSpec]:
    """Return curated lighting setup for WISH Pastry 3D Store (07_Lighting_Cameras)."""
    return [
        LightSpec("Sun_Golden_Daylight", "SUN", loc=(-7.50, -8.50, 10.50), target=(0.00, 2.50, 1.20), hex_color="#FFF5E4", energy=3.8, size=1.2),
        LightSpec("Area_Sky_Fill_Exterior", "AREA", loc=(4.50, -6.50, 6.50), target=(0.00, 1.00, 2.00), hex_color="#CFEFFF", energy=220.0, size=6.0),
        LightSpec("Area_Mezzanine_LightWell", "AREA", loc=(-0.20, 2.20, 4.15), target=(-0.20, 3.80, 1.00), hex_color="#FFF7EE", energy=320.0, size=3.2),
        LightSpec("Area_Vitrine_LED_Strip", "AREA", loc=(-0.74, 3.82, 1.48), target=(-0.74, 3.98, 1.02), hex_color="#FFF3DC", energy=65.0, size=1.8),
        LightSpec("Point_Pendant_Counter_L", "POINT", loc=(-1.42, 3.98, 2.56), target=(-1.42, 3.98, 0.96), hex_color="#FFE8C8", energy=55.0, size=0.18),
        LightSpec("Point_Pendant_Counter_M", "POINT", loc=(-0.15, 3.98, 2.56), target=(-0.15, 3.98, 0.96), hex_color="#FFE8C8", energy=55.0, size=0.18),
        LightSpec("Point_Pendant_Counter_R", "POINT", loc=(1.05, 3.98, 2.56), target=(1.05, 3.98, 0.94), hex_color="#FFE8C8", energy=55.0, size=0.18),
        LightSpec("Point_Cafe_Star_Chandelier", "POINT", loc=(2.82, 3.90, 2.48), target=(2.82, 3.90, 0.78), hex_color="#FFEBD2", energy=75.0, size=0.25),
        LightSpec("Area_Neon_Pink_Rim", "AREA", loc=(3.82, 3.90, 2.35), target=(2.80, 3.90, 1.00), hex_color="#FF85C8", energy=55.0, size=1.6),
        LightSpec("Area_Window_Cyan_Bounce", "AREA", loc=(1.75, 0.58, 2.40), target=(1.75, 0.58, 0.85), hex_color="#D9FAFF", energy=70.0, size=1.4),
        LightSpec("Point_Kitchen_Alcove_Glow", "POINT", loc=(2.46, 7.18, 2.20), target=(2.46, 6.20, 1.50), hex_color="#FFE0B5", energy=60.0, size=0.40),
    ]


def build_cameras() -> List[CameraSpec]:
    """Return 6 curated cameras covering exterior, facade, interior showcase, vitrine, cutaway, and cafe."""
    return [
        CameraSpec("Cam_01_Hero_3Quarter_Exterior", loc=(-4.80, -6.20, 2.55), target=(0.15, 1.80, 2.25), lens_mm=32.0, fov_deg=54.0),
        CameraSpec("Cam_02_Front_Facade_Elevation", loc=(0.00, -8.80, 2.55), target=(0.00, 0.00, 2.55), lens_mm=40.0, fov_deg=44.0),
        CameraSpec("Cam_03_Interior_Counter_Showcase", loc=(-2.90, 0.85, 1.58), target=(0.30, 4.45, 1.38), lens_mm=26.0, fov_deg=62.0),
        CameraSpec("Cam_04_Pastry_Vitrine_Closeup", loc=(-0.75, 2.35, 1.42), target=(-0.65, 3.98, 1.14), lens_mm=42.0, fov_deg=42.0),
        CameraSpec("Cam_05_Dollhouse_Cutaway_Iso", loc=(-6.20, -6.80, 10.40), target=(0.30, 3.60, 0.40), lens_mm=33.0, fov_deg=40.0),
        CameraSpec("Cam_06_Cafe_Photospot_Corner", loc=(1.15, 1.15, 1.48), target=(3.45, 3.95, 1.55), lens_mm=30.0, fov_deg=56.0),
    ]
