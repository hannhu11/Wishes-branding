"""
Shared Single-Source-of-Truth Spatial Contract, Material Palette, and Geometry Primitives
for the WISH Pastry 3D Storefront & Interior Model (Blender 3.6/4.x + glTF 2.0 GLB/OBJ).

Coordinate Convention (Blender Native Z-Up, Meters):
  X: Left (-West) to Right (+East). Store width: -4.20 .. +4.20 (8.40m).
  Y: Front Street (-South, negative) -> Front Facade (0.00) -> Back Wall (+6.80).
  Z: Elevation Up. Street sidewalk = 0.00m, Interior floor = 0.08m, Main ceiling = 3.80m.

Right-Handed glTF Conversion Matrix (det = +1, preserves winding & normals):
  (x_gltf, y_gltf, z_gltf) = (x_bl, z_bl, -y_bl)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

Vec2 = Tuple[float, float]
Vec3 = Tuple[float, float, float]


def hex_to_rgba(hex_code: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    """Convert #RRGGBB hex string into sRGB 0..1 RGBA tuple."""
    h = hex_code.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_code}")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return (r, g, b, alpha)


def srgb_to_linear(c: float) -> float:
    """Convert sRGB channel [0..1] to linear-light channel for Blender & glTF."""
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_code: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    """Convert #RRGGBB hex into linear-space RGBA (0..1) for Blender/glTF baseColor."""
    r, g, b, a = hex_to_rgba(hex_code, alpha)
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), a)


# Official WISH Pastry Brand Guideline Palette (70% Report Slide 15 + tailwind.config.ts + Store Identity)
BRAND_HEX: Dict[str, str] = {
    "pink_hot": "#FF2E9B",
    "pink_deep": "#D4167A",
    "pink_soft": "#FE82DE",
    "pink_blush": "#FFD3EE",
    "pink_stripe": "#FFE4F5",
    "cyan": "#00E5FF",
    "cyan_deep": "#007A8C",
    "cyan_tile": "#82DDF2",
    "cyan_pale": "#ECFDFF",
    "periwinkle": "#A5C4FA",
    "lime": "#CEFF05",
    "yellow": "#FFF96D",
    "white": "#FFFFFF",
    "cream": "#FFF9F5",
    "terrazzo": "#F5ECE2",
    "plaster_grey": "#E9EBEF",
    "ink": "#1E1B18",
    "choco": "#4B2E1E",
    "caramel": "#D8894B",
    "pastry_gold": "#E29D48",
    "melon_teal": "#45D0A0",
    "melon_light": "#A3EED0",
    "ube_purple": "#B884FF",
    "cherry": "#D90429",
    "mint_ribbon": "#74DAC4",
    "oak": "#BA8C5E",
    "rattan": "#D9B686",
    "brass": "#E3BE62",
    "chrome": "#E3E8EE",
    "sage": "#74C69D",
    "foliage_dark": "#40916C",
    "sidewalk": "#EAE3DC",
    "road_asphalt": "#D3D5DC",
}


# Architectural Elevation & Zone Constants (Meters, Z-Up)
LAYOUT: Dict[str, float] = {
    "SITE_X_MIN": -5.40,
    "SITE_X_MAX": 5.40,
    "SITE_Y_MIN": -2.80,
    "SITE_Y_MAX": 7.40,
    "Z_STREET": 0.00,
    "Z_FLOOR": 0.08,
    "STORE_X_MIN": -4.20,
    "STORE_X_MAX": 4.20,
    "WALL_THICK": 0.18,
    "INNER_X_MIN": -4.02,
    "INNER_X_MAX": 4.02,
    "STORE_Y_FRONT": 0.00,
    "STORE_Y_BACK": 6.80,
    "Z_CEIL": 3.80,
    "Z_FASCIA_BOT": 3.18,
    "Z_FASCIA_TOP": 4.06,
    "Z_GABLE_PEAK": 5.38,
    # Interior Surface Contacts (precise non-floating placement)
    "Z_WINDOW_PLINTH": 0.78,
    "Z_LEFT_BENCH": 0.52,
    "Z_COUNTER_TOP": 0.94,
    "Z_VITRINE_BOTTOM": 0.96,
    "Z_VITRINE_MID": 1.24,
    "Z_VITRINE_TOP": 1.52,
    "Z_SHELF_1": 1.98,
    "Z_SHELF_2": 2.48,
    "Z_SHELF_3": 2.98,
    "Z_BANQUETTE_SEAT": 0.50,
    "Z_TABLE_TOP": 0.78,
    "COUNTER_X_MIN": -1.96,
    "COUNTER_X_MAX": 1.66,
    "COUNTER_Y_MIN": 3.56,
    "COUNTER_Y_MAX": 4.44,
    "VITRINE_X_MIN": -1.92,
    "VITRINE_X_MAX": 0.44,
    "POS_X_MIN": 0.44,
    "POS_X_MAX": 1.64,
}


COLLECTIONS: List[str] = [
    "00_Roof_Ceiling",
    "01_Exterior_Facade",
    "02_Interior_Shell",
    "03_Counters_Display",
    "04_Pastries_Cakes",
    "05_Packaging_Gifts",
    "06_Cafe_Seating_Decor",
    "07_Lighting_Cameras",
]


@dataclass
class MaterialSpec:
    name: str
    hex_color: str = "#FFFFFF"
    roughness: float = 0.45
    metallic: float = 0.0
    alpha: float = 1.0
    transmission: float = 0.0
    emission_hex: Optional[str] = None
    emission_strength: float = 0.0
    texture_file: Optional[str] = None  # Filename inside blender-wish-store/textures/
    double_sided: bool = False


@dataclass
class MeshItem:
    name: str
    collection: str
    kind: str  # box, rounded_box, cylinder, sphere, dome, torus, wedge, prism_poly, tube_curve
    material: str
    loc: Vec3 = (0.0, 0.0, 0.0)
    rot_deg: Vec3 = (0.0, 0.0, 0.0)
    scale: Vec3 = (1.0, 1.0, 1.0)
    params: Dict = field(default_factory=dict)
    uv_mode: str = "box"  # box | fit_front | fit_top | planar_y | planar_x | planar_z | tile
    uv_scale: Vec2 = (1.0, 1.0)
    cutaway_hide: bool = False  # True => hidden in Dollhouse Cutaway GLB & togglable roof/front view
    smooth: bool = True


@dataclass
class LightSpec:
    name: str
    kind: str  # SUN | AREA | POINT
    loc: Vec3
    target: Vec3 = (0.0, 3.0, 1.0)
    hex_color: str = "#FFF5EA"
    energy: float = 100.0
    size: float = 1.0


@dataclass
class CameraSpec:
    name: str
    loc: Vec3
    target: Vec3
    lens_mm: float = 35.0
    fov_deg: float = 48.0


def star_points_2d(
    outer_r: float,
    inner_r: float,
    n_points: int = 5,
    start_angle_deg: float = 90.0,
) -> List[Vec2]:
    """Return 2D polygon vertices of a crisp 5-point (or N-point) star."""
    pts: List[Vec2] = []
    step = math.pi / n_points
    start = math.radians(start_angle_deg)
    for i in range(2 * n_points):
        r = outer_r if i % 2 == 0 else inner_r
        ang = start + i * step
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    return pts


def heart_points_2d(scale: float = 1.0, steps: int = 32) -> List[Vec2]:
    """Return 2D polygon points for a parametric WISH heart symbol."""
    pts: List[Vec2] = []
    for i in range(steps):
        t = (2.0 * math.pi * i) / steps
        x = 16.0 * (math.sin(t) ** 3)
        y = (
            13.0 * math.cos(t)
            - 5.0 * math.cos(2 * t)
            - 2.0 * math.cos(3 * t)
            - math.cos(4 * t)
        )
        pts.append((x * scale / 16.0, y * scale / 16.0))
    return pts


def scalloped_band_points_2d(
    width: float,
    height: float,
    scallops: int,
    scallop_depth: float = 0.045,
) -> List[Vec2]:
    """Return 2D cross-section polygon for a flat frieze with semicircular bottom scallops."""
    hw = width / 2.0
    pts: List[Vec2] = [(-hw, height / 2.0), (hw, height / 2.0)]
    y_bot = -height / 2.0
    seg_w = width / scallops
    for i in range(scallops - 1, -1, -1):
        cx = -hw + (i + 0.5) * seg_w
        r = seg_w * 0.5
        steps = 6
        for k in range(steps + 1):
            ang = math.pi * (k / steps)
            px = cx + r * math.cos(ang)
            py = y_bot - scallop_depth * math.sin(ang)
            pts.append((px, py))
    return pts


def build_default_materials() -> Dict[str, MaterialSpec]:
    """Canonical WISH PBR material library used by both Blender and GLB exporters."""
    mats: Dict[str, MaterialSpec] = {
        "pink_hot": MaterialSpec("WISH_Pink_Hot", BRAND_HEX["pink_hot"], roughness=0.35),
        "pink_deep": MaterialSpec("WISH_Pink_Deep", BRAND_HEX["pink_deep"], roughness=0.40),
        "pink_soft": MaterialSpec("WISH_Pink_Soft", BRAND_HEX["pink_soft"], roughness=0.38),
        "pink_blush": MaterialSpec("WISH_Pink_Blush", BRAND_HEX["pink_blush"], roughness=0.62),
        "pink_blush_gloss": MaterialSpec("WISH_Pink_Blush_Gloss", BRAND_HEX["pink_blush"], roughness=0.22),
        "pink_velvet": MaterialSpec("WISH_Pink_Velvet", "#F6A6CE", roughness=0.82),
        "cyan": MaterialSpec("WISH_Cyan", BRAND_HEX["cyan"], roughness=0.28),
        "cyan_deep": MaterialSpec("WISH_Cyan_Deep", BRAND_HEX["cyan_deep"], roughness=0.38),
        "cyan_pale": MaterialSpec("WISH_Cyan_Pale", BRAND_HEX["cyan_pale"], roughness=0.30),
        "periwinkle_fabric": MaterialSpec("WISH_Periwinkle_Curtain", BRAND_HEX["periwinkle"], roughness=0.84, double_sided=True),
        "pink_curtain": MaterialSpec("WISH_Pink_Gingham_Curtain", "#F7B5D5", roughness=0.82, double_sided=True),
        "lime": MaterialSpec("WISH_Lime", BRAND_HEX["lime"], roughness=0.35),
        "yellow_star": MaterialSpec("WISH_Star_Yellow", BRAND_HEX["yellow"], roughness=0.25),
        "white_matte": MaterialSpec("WISH_White_Matte", BRAND_HEX["white"], roughness=0.55),
        "white_frosting": MaterialSpec("WISH_White_Frosting", "#FCFBF9", roughness=0.36),
        "white_ceramic": MaterialSpec("WISH_White_Ceramic", "#FFFFFF", roughness=0.14),
        "cream_plaster": MaterialSpec("WISH_Cream_Plaster", BRAND_HEX["cream"], roughness=0.68),
        "plaster_grey": MaterialSpec("WISH_Sidewalk_Grey", "#E2E4EC", roughness=0.82),
        "terrazzo_matte": MaterialSpec(
            "WISH_Terrazzo_Matte", "#FFFFFF", roughness=0.38, texture_file="floor_terrazzo_cream.png"
        ),
        "terrazzo_polished": MaterialSpec(
            "WISH_Terrazzo_Polished", "#FFFFFF", roughness=0.18, texture_file="floor_terrazzo_cream.png"
        ),
        "wall_aqua_tiles": MaterialSpec(
            "WISH_Wall_Aqua_Tiles", "#FFFFFF", roughness=0.16, texture_file="wall_aqua_tiles.png"
        ),
        "wall_pink_stripes": MaterialSpec(
            "WISH_Wall_Pink_Stripes", "#FFFFFF", roughness=0.62, texture_file="wall_pink_stripes.png"
        ),
        "wall_facade_stripes": MaterialSpec(
            "WISH_Wall_Facade_Stripes", "#FFFFFF", roughness=0.45, texture_file="wall_facade_stripes.png"
        ),
        "awning_stripes": MaterialSpec(
            "WISH_Awning_Stripes", "#FFFFFF", roughness=0.72, texture_file="wall_facade_stripes.png", double_sided=True
        ),
        "sign_main_fascia": MaterialSpec(
            "WISH_Sign_Main_Fascia", "#FFFFFF", roughness=0.62, texture_file="sign_main_fascia.png"
        ),
        "sign_neon_slogan": MaterialSpec(
            "WISH_Sign_Neon_Slogan",
            "#FFFFFF",
            roughness=0.68,
            emission_hex=BRAND_HEX["pink_hot"],
            emission_strength=1.35,
            texture_file="sign_neon_slogan.png",
        ),
        "sign_menu_board": MaterialSpec(
            "WISH_Sign_Menu_Board",
            "#FFFFFF",
            roughness=0.58,
            texture_file="sign_menu_board.png",
        ),
        "sign_aframe_street": MaterialSpec(
            "WISH_Sign_AFrame", "#FFFFFF", roughness=0.65, texture_file="sign_aframe_street.png"
        ),
        "box_house_pink": MaterialSpec(
            "WISH_Box_House_Pink", "#FFFFFF", roughness=0.48, texture_file="box_house_pink_tex.png"
        ),
        "box_house_blue": MaterialSpec(
            "WISH_Box_House_Blue", "#FFFFFF", roughness=0.48, texture_file="box_house_blue_tex.png"
        ),
        "card_loyalty": MaterialSpec(
            "WISH_Loyalty_Card_Tex", "#FFFFFF", roughness=0.45, texture_file="card_loyalty_tex.png"
        ),
        "poster_campaign_1": MaterialSpec(
            "WISH_Poster_Campaign_1", "#FFFFFF", roughness=0.72, texture_file="poster_campaign_1.png"
        ),
        "poster_campaign_2": MaterialSpec(
            "WISH_Poster_Campaign_2", "#FFFFFF", roughness=0.72, texture_file="poster_campaign_2.png"
        ),
        "oak": MaterialSpec("WISH_Oak_Wood", BRAND_HEX["oak"], roughness=0.58),
        "rattan": MaterialSpec("WISH_Rattan_Cane", BRAND_HEX["rattan"], roughness=0.74),
        "ink_steel": MaterialSpec("WISH_Black_Steel", BRAND_HEX["ink"], roughness=0.32, metallic=0.75),
        "brass": MaterialSpec("WISH_Brushed_Brass", BRAND_HEX["brass"], roughness=0.22, metallic=0.92),
        "chrome": MaterialSpec("WISH_Brushed_Chrome", BRAND_HEX["chrome"], roughness=0.18, metallic=0.95),
        "glass_clear": MaterialSpec(
            "WISH_Clear_Glass",
            "#ECFDFF",
            roughness=0.04,
            metallic=0.05,
            alpha=0.18,
            transmission=0.90,
            double_sided=True,
        ),
        "glass_picture": MaterialSpec(
            "WISH_Picture_Frame_Glass",
            "#FFFFFF",
            roughness=0.02,
            metallic=0.0,
            alpha=0.05,
            transmission=0.95,
            double_sided=True,
        ),
        "glass_frosted": MaterialSpec(
            "WISH_Frosted_Glass",
            "#F5F7FA",
            roughness=0.38,
            alpha=0.65,
            transmission=0.45,
        ),
        "emissive_warm": MaterialSpec(
            "WISH_Warm_LED_Glow",
            "#FFF5E0",
            roughness=0.15,
            emission_hex="#FFE8C2",
            emission_strength=5.5,
        ),
        "emissive_neon_pink": MaterialSpec(
            "WISH_Neon_Pink_Glow",
            BRAND_HEX["pink_hot"],
            roughness=0.15,
            emission_hex=BRAND_HEX["pink_hot"],
            emission_strength=4.5,
        ),
        "emissive_neon_cyan": MaterialSpec(
            "WISH_Neon_Cyan_Glow",
            BRAND_HEX["cyan"],
            roughness=0.15,
            emission_hex=BRAND_HEX["cyan"],
            emission_strength=4.0,
        ),
        # Bakery & Pastry Materials
        "melon_teal": MaterialSpec("Pastry_Melon_Teal", BRAND_HEX["melon_teal"], roughness=0.34),
        "melon_light": MaterialSpec("Pastry_Melon_Light", BRAND_HEX["melon_light"], roughness=0.38),
        "cherry_gloss": MaterialSpec("Pastry_Cherry_Gloss", BRAND_HEX["cherry"], roughness=0.10),
        "stem_green": MaterialSpec("Pastry_Stem_Green", "#2D6A4F", roughness=0.45),
        "banoffee_caramel": MaterialSpec("Pastry_Caramel", BRAND_HEX["caramel"], roughness=0.26),
        "choco_dark": MaterialSpec("Pastry_Dark_Chocolate", "#2B1B17", roughness=0.32),
        "tuxedo_black": MaterialSpec("Pastry_Tuxedo_Frosting", "#1D1B1C", roughness=0.42),
        "pastry_gold": MaterialSpec("Pastry_Baked_Gold", BRAND_HEX["pastry_gold"], roughness=0.58),
        "custard_yellow": MaterialSpec("Pastry_Custard_Egg", "#F6C945", roughness=0.32),
        "ube_purple": MaterialSpec("Pastry_Ube_Cream", BRAND_HEX["ube_purple"], roughness=0.40),
        "strawberry_glaze": MaterialSpec("Pastry_Strawberry_Glaze", "#FF5C9E", roughness=0.14),
        "mint_ribbon": MaterialSpec("Pastry_Mint_Ribbon", BRAND_HEX["mint_ribbon"], roughness=0.32),
        "latte_foam": MaterialSpec("Cafe_Latte_Crema", "#C9935B", roughness=0.45),
        "foliage": MaterialSpec("Planter_Foliage", BRAND_HEX["sage"], roughness=0.72),
        "foliage_deep": MaterialSpec("Planter_Foliage_Deep", BRAND_HEX["foliage_dark"], roughness=0.70),
    }
    return mats


def box_at(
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
    rounded: float = 0.0,
    rot_deg: Vec3 = (0.0, 0.0, 0.0),
    uv_mode: str = "box",
    uv_scale: Vec2 = (1.0, 1.0),
    cutaway_hide: bool = False,
) -> MeshItem:
    """Create a box or rounded_box from explicit axis-aligned bounds [x0,x1] x [y0,y1] x [z0,z1]."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    cz = (z0 + z1) * 0.5
    sx = abs(x1 - x0)
    sy = abs(y1 - y0)
    sz = abs(z1 - z0)
    kind = "rounded_box" if rounded > 0.0 else "box"
    params = {"size": (sx, sy, sz)}
    if rounded > 0.0:
        params["radius"] = min(rounded, sx * 0.45, sy * 0.45, sz * 0.45)
        params["segments"] = 6
    return MeshItem(
        name=name,
        collection=collection,
        kind=kind,
        material=material,
        loc=(cx, cy, cz),
        rot_deg=rot_deg,
        params=params,
        uv_mode=uv_mode,
        uv_scale=uv_scale,
        cutaway_hide=cutaway_hide,
        smooth=(rounded > 0.0),
    )


def cylinder_at(
    name: str,
    collection: str,
    cx: float,
    cy: float,
    z_bot: float,
    height: float,
    radius: float,
    material: str,
    *,
    radius_top: Optional[float] = None,
    segments: int = 28,
    rot_deg: Vec3 = (0.0, 0.0, 0.0),
    cutaway_hide: bool = False,
    smooth: bool = True,
) -> MeshItem:
    """Create a vertical cylinder whose bottom sits exactly at z_bot and top at z_bot + height."""
    return MeshItem(
        name=name,
        collection=collection,
        kind="cylinder",
        material=material,
        loc=(cx, cy, z_bot + height * 0.5),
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
