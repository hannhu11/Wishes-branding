"""
Single-Source-of-Truth Spatial Contract, Authentic WISH PBR Material Palette,
and High-Detail Mesh Descriptor Types for WISH Pastry 3D Storefront & Interior
(Blender 3.6 / 4.2+ `bpy` + glTF 2.0 `.glb` + `.obj`/`.mtl`).

Coordinate Convention (Blender Native Z-Up, Meters):
  X: Left (-West) to Right (+East). Store shell: -4.20 .. +4.20 (8.40m wide).
  Y: Front Street (-South, negative) -> Facade (0.00) -> Back Wall (+6.80).
  Z: Elevation Up. Sidewalk = 0.00m, Boutique Terrazzo Floor = 0.08m, Main Ceiling = 3.80m.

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


# Calibrated PBR Boutique Palette merging GFA26GD60 Guideline + wish-govap-store.jpg Luxury Realism
# Physical albedos avoid 1.0 white clipping so highlights, moldings, and AO crevices remain razor sharp.
BRAND_HEX: Dict[str, str] = {
    "pink_hot": "#FF2E9B",         # Official WISH Hot Pink calibrated for crisp AgX saturation
    "pink_deep": "#B38094",        # Muted dusty architectural rose standing-seam zinc (zero plastic toy roof!)
    "pink_rose_arch": "#CC93A8",   # Muted limestone dusty-rose trim & fluted architectural detail
    "pink_soft": "#F48EC4",        # Cotton-candy satin/trim
    "pink_blush": "#DEC2CB",       # Artisanal dusty-rose mineral limewash plaster (wish-govap-store.jpg)
    "pink_wainscot": "#EAD7DE",    # Subtle muted French wainscot blush
    "pink_velvet": "#E6BECB",      # Matte brushed dusty rose banquette velvet
    "pink_stripe": "#F6EBF0",      # Soft silk-matte pastel blush stripe
    "cyan": "#00D4ED",             # Wishes Bright Aqua signature brand accent
    "cyan_deep": "#007A8C",        # Deep teal ceramic accent / copy
    "cyan_tile": "#ACC3CA",        # Vertical matte-glazed celadon grey-blue stoneware (wish-govap-store.jpg)
    "cyan_pale": "#E1ECEF",        # Atmospheric mist grey-blue wood trim
    "periwinkle": "#C7DAF3",       # Soft campaign sky/ice-blue studio tablecloth drape (W0518.jpg)
    "lime": "#CEFF05",             # Official Slide 15 Electric Acid Lime accent
    "yellow": "#FFF96D",           # Official Slide 15 Starlight Lemon Yellow
    "white_limestone": "#F2EEE9",  # Architectural gallery plaster / honed limestone
    "cream": "#EEE9E2",            # Warm architectural lime-plaster upper walls
    "terrazzo": "#EAE2D7",         # Honed warm mineral terrazzo / microcement base
    "paver_stone": "#DAD5CD",      # Honed European basalt-sandstone plaza slab
    "curb_granite": "#8F8B87",     # Weathered granite street curb
    "road_asphalt": "#3A3A3F",     # Urban street asphalt
    "ink": "#1D1B1A",              # Forged matte charcoal black-steel mullions
    "choco": "#4B2E1E",            # Roasted dark cocoa chocolate & espresso hardware
    "caramel": "#C87428",          # Rich amber translucent caramel drip
    "glaze_caramel": "#C87428",    # Rich amber caramel glaze
    "glaze_melon_gloss": "#5CD896",  # Translucent emerald mint glaze drip
    "biscuit_crumb": "#8C5A34",    # Deep baked speculoos/butter biscuit crust
    "sponge_crumb": "#F8E5B8",     # Soft vanilla/banana sponge cake interior
    "pastry_gold": "#DF9A47",      # Baked laminated puff & croissant crust
    "melon_teal": "#45CEA0",       # Melon Cheesecake airbrush mint
    "melon_light": "#A3EBD0",      # Melon Cheesecake cream blend
    "ube_purple": "#B27CF5",       # Ube taro custard dome
    "cherry": "#C80828",           # Deep ruby glazed cherry
    "mint_ribbon": "#6ED8C0",      # Satin Signature Banoffee mint ribbon
    "oak": "#B88A5E",              # Natural honey white oak beams, chairs & joinery (wish-govap-store.jpg)
    "oak_dark": "#7B5639",         # Walnut portafilter & rear shutter trim
    "rattan": "#D4B488",           # Woven French cane chair webbing
    "brass": "#C7AF7E",            # Soft brushed champagne brass (never loud toy gold)
    "brass_aged": "#AC9365",       # Muted patinated bronze-brass hardware
    "chrome": "#F0F4F8",           # Mirror 304 stainless steel & espresso chrome
    "satin_steel": "#D2D7DC",      # Hairline vitrine base channel & machined brackets
    "pet_window_frosted": "#FFFFFF",  # Crystal-clear glossy packaging showcase PET
    "sage": "#5A8E62",             # Sunlit botanical olive/ficus leaf green
    "foliage_dark": "#33603E",     # Deep canopy shadow green
    "soil": "#38261C",             # Rich potting soil bed
    "neighbor_plaster": "#ECE3D0", # Saigon shophouse warm lime facade across the street
    "shophouse_ochre": "#E4CCA0",  # Saigon colonial heritage warm ochre stucco
    "shophouse_terracotta": "#C46A4F", # Saigon clay tile eave & roof trim
    "shophouse_sage": "#6C8B76",   # Heritage louvered wooden window shutter sage
    "studio_backdrop": "#FFF6FA",  # Crisp editorial warm blush-white cyclorama (lum ~236-244)
    "studio_marble": "#ECE8EE",    # Honed soft warm-grey studio surface with rich shadow contrast
}


# Architectural Elevation & Zone Constants (Blender Meters, Z-Up)
LAYOUT: Dict[str, float] = {
    "SITE_X_MIN": -9.00,
    "SITE_X_MAX": 9.00,
    "SITE_Y_MIN": -5.50,
    "SITE_Y_MAX": 10.50,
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
    "Z_GABLE_PEAK": 5.36,
    # Interior Surface Contacts (exact Z where props rest cleanly with zero air gap)
    "Z_WINDOW_PLINTH": 0.78,
    "Z_LEFT_BENCH": 0.52,
    "Z_COUNTER_TOP": 0.94,
    "Z_VITRINE_BOTTOM": 0.96,
    "Z_VITRINE_MID": 1.24,
    "Z_VITRINE_TOP": 1.54,
    "Z_REAR_BAR_TOP": 0.90,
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
    hex_color: str = "#F5EFE8"
    roughness: float = 0.48
    metallic: float = 0.0
    alpha: float = 1.0
    transmission: float = 0.0
    emission_hex: Optional[str] = None
    emission_strength: float = 0.0
    texture_file: Optional[str] = None       # BaseColor PNG in blender-wish-store/textures/
    normal_file: Optional[str] = None        # Tangent-space Normal Map PNG
    orm_file: Optional[str] = None           # Packed AO(R) Roughness(G) Metallic(B) Map PNG
    normal_scale: float = 1.0
    clearcoat: float = 0.0
    clearcoat_roughness: float = 0.06
    subsurface: float = 0.0
    double_sided: bool = False
    specular: float = 0.50
    sheen: float = 0.0
    sheen_roughness: float = 0.45


@dataclass
class MeshItem:
    name: str
    collection: str
    kind: str  # box, bevel_box, rounded_box, cylinder, sphere, dome, torus, prism_poly,
               # tube_curve, lathe, fluted_dome, drip_crown, tufted_cushion,
               # croissant_horn, spiral_roll, ruffled_cup, wave_sheet, cherry_fruit,
               # bow_ribbon, botanical_shrub
    material: str
    loc: Vec3 = (0.0, 0.0, 0.0)
    rot_deg: Vec3 = (0.0, 0.0, 0.0)
    scale: Vec3 = (1.0, 1.0, 1.0)
    params: Dict = field(default_factory=dict)
    uv_mode: str = "box"  # box | fit_front | fit_top | planar_x | planar_y | planar_z | tile
    uv_scale: Vec2 = (1.0, 1.0)
    cutaway_hide: bool = False
    smooth: bool = True


@dataclass
class LightSpec:
    name: str
    kind: str  # SUN | AREA | POINT
    loc: Vec3
    target: Vec3 = (0.0, 3.0, 1.0)
    hex_color: str = "#FFF1DC"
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
    """Return 2D polygon vertices of a crisp N-point star."""
    pts: List[Vec2] = []
    step = math.pi / n_points
    start = math.radians(start_angle_deg)
    for i in range(2 * n_points):
        r = outer_r if i % 2 == 0 else inner_r
        ang = start + i * step
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    return pts


def heart_points_2d(scale: float = 1.0, steps: int = 36) -> List[Vec2]:
    """Return 2D polygon points for a crisp parametric heart symbol."""
    pts: List[Vec2] = []
    for i in range(steps):
        t = (2.0 * math.pi * i) / steps
        x = 16.0 * (math.sin(t) ** 3)
        y = 13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x * scale / 16.0, y * scale / 16.0))
    return pts


def scalloped_band_points_2d(
    width: float,
    height: float,
    scallops: int,
    scallop_depth: float = 0.045,
) -> List[Vec2]:
    """Return 2D polygon for architectural frieze with semicircular bottom scallops."""
    hw = width / 2.0
    pts: List[Vec2] = [(-hw, height / 2.0), (hw, height / 2.0)]
    y_bot = -height / 2.0
    seg_w = width / scallops
    for i in range(scallops - 1, -1, -1):
        cx = -hw + (i + 0.5) * seg_w
        r = seg_w * 0.5
        steps = 8
        for k in range(steps + 1):
            ang = math.pi * (k / steps)
            pts.append((cx + r * math.cos(ang), y_bot - scallop_depth * math.sin(ang)))
    return pts


def build_default_materials() -> Dict[str, MaterialSpec]:
    """Canonical high-fidelity WISH PBR material library with Normal/ORM/Clearcoat/SSS maps."""
    return {
        "pink_hot": MaterialSpec(
            "WISH_Pink_Hot", BRAND_HEX["pink_hot"], roughness=0.32, clearcoat=0.35
        ),
        "pink_rose_arch": MaterialSpec(
            "WISH_Pink_Rose_Arch",
            BRAND_HEX["pink_rose_arch"],
            roughness=0.66,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.35,
            clearcoat=0.05,
        ),
        "pink_deep": MaterialSpec(
            "WISH_Pink_Deep",
            BRAND_HEX["pink_deep"],
            roughness=0.58,
            metallic=0.22,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.24,
        ),
        "pink_soft": MaterialSpec(
            "WISH_Pink_Soft",
            BRAND_HEX["pink_soft"],
            roughness=0.58,
            normal_file="fabric_weave_normal.png",
            normal_scale=0.35,
            sheen=0.92,
            sheen_roughness=0.28,
            clearcoat=0.0,
        ),
        "pink_blush": MaterialSpec(
            "WISH_Pink_Blush_Plaster",
            BRAND_HEX["pink_blush"],
            roughness=0.76,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.10,
        ),
        "studio_cyclorama": MaterialSpec(
            "WISH_Studio_Cyclorama",
            BRAND_HEX["studio_backdrop"],
            roughness=0.92,
            specular=0.06,
            emission_hex="#FFF7FB",
            emission_strength=0.22,
            double_sided=True,
        ),
        "studio_marble": MaterialSpec(
            "WISH_Studio_Carrara_Marble",
            BRAND_HEX["studio_marble"],
            roughness=0.20,
            clearcoat=0.45,
            clearcoat_roughness=0.10,
        ),
        "studio_linen_drape": MaterialSpec(
            "WISH_Studio_Porcelain_Linen",
            "#EAE4EC",
            roughness=0.86,
            normal_file="fabric_weave_normal.png",
            orm_file="fabric_weave_orm.png",
            normal_scale=0.22,
            sheen=0.55,
            sheen_roughness=0.48,
            double_sided=True,
        ),
        "cardboard_pink": MaterialSpec(
            "WISH_Cardboard_Matte_Pink",
            "#F8C4DF",
            roughness=0.76,
            specular=0.28,
        ),
        "neighbor_plaster": MaterialSpec(
            "WISH_Neighbor_Stucco",
            BRAND_HEX["neighbor_plaster"],
            roughness=0.84,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.55,
        ),
        "pink_blush_gloss": MaterialSpec(
            "WISH_Pink_Lacquer", BRAND_HEX["pink_blush"], roughness=0.20, clearcoat=0.80
        ),
        "pink_wainscot": MaterialSpec(
            "WISH_Pink_Wainscot",
            BRAND_HEX["pink_wainscot"],
            roughness=0.56,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.10,
            clearcoat=0.14,
            clearcoat_roughness=0.26,
            specular=0.45,
        ),
        "pink_velvet": MaterialSpec(
            "WISH_Pink_Velvet",
            BRAND_HEX["pink_velvet"],
            roughness=0.78,
            normal_file="fabric_weave_normal.png",
            orm_file="fabric_weave_orm.png",
            normal_scale=0.26,
            specular=0.32,
            sheen=0.85,
            sheen_roughness=0.38,
        ),
        "cyan": MaterialSpec(
            "WISH_Aqua_Enamel", BRAND_HEX["cyan"], roughness=0.24, clearcoat=0.75
        ),
        "cyan_deep": MaterialSpec("WISH_Cyan_Deep", BRAND_HEX["cyan_deep"], roughness=0.34),
        "cyan_tile_solid": MaterialSpec(
            "WISH_Aqua_Ceramic",
            BRAND_HEX["cyan_tile"],
            roughness=0.14,
            clearcoat=1.0,
            clearcoat_roughness=0.04,
        ),
        "cyan_pale": MaterialSpec(
            "WISH_Cyan_Wainscot",
            BRAND_HEX["cyan_pale"],
            roughness=0.42,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.35,
        ),
        "periwinkle_fabric": MaterialSpec(
            "WISH_Periwinkle_Linen",
            BRAND_HEX["periwinkle"],
            roughness=0.76,
            normal_file="fabric_weave_normal.png",
            orm_file="fabric_weave_orm.png",
            normal_scale=0.24,
            double_sided=True,
            sheen=0.65,
            sheen_roughness=0.44,
        ),
        "pink_curtain": MaterialSpec(
            "WISH_Pink_Gingham_Curtain",
            "#F5B8D4",
            roughness=0.76,
            normal_file="fabric_weave_normal.png",
            orm_file="fabric_weave_orm.png",
            normal_scale=0.24,
            double_sided=True,
            sheen=0.68,
            sheen_roughness=0.42,
        ),
        "lime": MaterialSpec("WISH_Lime_Spark", BRAND_HEX["lime"], roughness=0.32, clearcoat=0.4),
        "yellow_star": MaterialSpec(
            "WISH_Star_Yellow", BRAND_HEX["yellow"], roughness=0.28, clearcoat=0.35
        ),
        "white_matte": MaterialSpec(
            "WISH_Limestone_Ivory",
            BRAND_HEX["white_limestone"],
            roughness=0.74,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.08,
        ),
        "white_frosting": MaterialSpec(
            "WISH_White_Frosting",
            "#F8F5F0",
            roughness=0.38,
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.78,
            clearcoat=0.16,
            clearcoat_roughness=0.22,
            subsurface=0.42,
            specular=0.58,
        ),
        "frosting_velvet_rainbow": MaterialSpec(
            "Pastry_Frosting_Velvet_Rainbow",
            "#FBF2F6",
            roughness=0.36,
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.82,
            clearcoat=0.18,
            clearcoat_roughness=0.20,
            subsurface=0.44,
            specular=0.58,
        ),
        "white_ceramic": MaterialSpec(
            "WISH_Porcelain_White",
            "#F6F4F1",
            roughness=0.40,
            clearcoat=0.14,
            clearcoat_roughness=0.18,
        ),
        "cream_plaster": MaterialSpec(
            "WISH_Venetian_Plaster",
            BRAND_HEX["cream"],
            roughness=0.70,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.10,
        ),
        "plaster_grey": MaterialSpec(
            "WISH_Street_Paver",
            BRAND_HEX["paver_stone"],
            roughness=0.78,
            texture_file="paver_plaza_albedo.png",
            normal_file="paver_plaza_normal.png",
            orm_file="paver_plaza_orm.png",
            normal_scale=0.90,
        ),
        "curb_granite": MaterialSpec(
            "WISH_Street_Granite",
            BRAND_HEX["curb_granite"],
            roughness=0.72,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.85,
        ),
        "road_asphalt": MaterialSpec(
            "WISH_Road_Asphalt",
            BRAND_HEX["road_asphalt"],
            roughness=0.88,
            normal_file="stucco_plaster_normal.png",
            normal_scale=1.10,
        ),
        "terrazzo_matte": MaterialSpec(
            "WISH_Terrazzo_Matte",
            "#FFFFFF",
            roughness=0.32,
            texture_file="floor_terrazzo_cream.png",
            normal_file="floor_terrazzo_normal.png",
            orm_file="floor_terrazzo_orm.png",
            normal_scale=0.70,
            clearcoat=0.35,
            clearcoat_roughness=0.18,
        ),
        "terrazzo_polished": MaterialSpec(
            "WISH_Terrazzo_Polished",
            "#FFFFFF",
            roughness=0.16,
            texture_file="floor_terrazzo_cream.png",
            normal_file="floor_terrazzo_normal.png",
            orm_file="floor_terrazzo_orm.png",
            normal_scale=0.45,
            clearcoat=0.85,
            clearcoat_roughness=0.06,
        ),
        "wall_aqua_tiles": MaterialSpec(
            "WISH_Wall_Aqua_Tiles",
            "#FFFFFF",
            roughness=0.14,
            texture_file="wall_aqua_tiles.png",
            normal_file="wall_aqua_tiles_normal.png",
            orm_file="wall_aqua_tiles_orm.png",
            normal_scale=1.15,
            clearcoat=1.0,
            clearcoat_roughness=0.04,
        ),
        "wall_pink_stripes": MaterialSpec(
            "WISH_Wall_Pink_Stripes",
            "#FFFFFF",
            roughness=0.66,
            texture_file="wall_pink_stripes.png",
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.08,
        ),
        "wall_facade_stripes": MaterialSpec(
            "WISH_Facade_Striped_Wood",
            "#FFFFFF",
            roughness=0.48,
            texture_file="wall_facade_stripes.png",
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.12,
        ),
        "awning_stripes": MaterialSpec(
            "WISH_Awning_Canvas_Stripes",
            "#FFFFFF",
            roughness=0.76,
            texture_file="wall_facade_stripes.png",
            normal_file="fabric_weave_normal.png",
            orm_file="fabric_weave_orm.png",
            normal_scale=0.28,
            double_sided=True,
        ),
        "sign_main_fascia": MaterialSpec(
            "WISH_Sign_Main_Fascia",
            "#FFFFFF",
            roughness=0.52,
            texture_file="sign_main_fascia.png",
            clearcoat=0.25,
        ),
        "sign_neon_slogan": MaterialSpec(
            "WISH_Sign_Neon_Decal",
            "#FFFFFF",
            roughness=0.30,
            alpha=0.99,
            emission_hex="#FF148A",
            emission_strength=2.65,
            texture_file="sign_neon_slogan.png",
            double_sided=False,
        ),
        "glass_neon_backing": MaterialSpec(
            "WISH_Neon_Acrylic_Panel",
            "#FFF9FC",
            roughness=0.03,
            alpha=1.0,
            transmission=0.95,
            clearcoat=0.55,
            double_sided=True,
        ),
        "espresso_gauge": MaterialSpec(
            "WISH_Espresso_Gauge_Dial",
            "#FFFFFF",
            roughness=0.20,
            texture_file="espresso_gauge.png",
            clearcoat=0.85,
        ),
        "price_tag_card": MaterialSpec(
            "WISH_Price_Tag_Print",
            "#FFFFFF",
            roughness=0.55,
            texture_file="price_tags_sheet.png",
        ),
        "sign_menu_board": MaterialSpec(
            "WISH_Sign_Menu_Board",
            "#FFFFFF",
            roughness=0.62,
            texture_file="sign_menu_board.png",
        ),
        "sign_aframe_street": MaterialSpec(
            "WISH_Sign_AFrame",
            "#FFFFFF",
            roughness=0.64,
            texture_file="sign_aframe_street.png",
        ),
        "box_house_pink": MaterialSpec(
            "WISH_Box_House_Pink",
            "#FFFFFF",
            roughness=0.72,
            texture_file="box_house_pink_tex.png",
            clearcoat=0.0,
        ),
        "box_house_blue": MaterialSpec(
            "WISH_Box_House_Blue",
            "#FFFFFF",
            roughness=0.72,
            texture_file="box_house_blue_tex.png",
            clearcoat=0.0,
        ),
        "packaging_couture_m": MaterialSpec(
            "WISH_Packaging_Couture_M",
            "#FFFFFF",
            roughness=0.70,
            texture_file="packaging_couture_m_tex.png",
            clearcoat=0.0,
        ),
        "packaging_bag_xs": MaterialSpec(
            "WISH_Packaging_Bag_XS",
            "#FFFFFF",
            roughness=0.72,
            texture_file="packaging_bag_xs_tex.png",
            clearcoat=0.0,
        ),
        "satin_bow_white": MaterialSpec(
            "WISH_Satin_Bow_Organza",
            "#FFF7FB",
            roughness=0.68,
            normal_file="fabric_weave_normal.png",
            normal_scale=0.34,
            specular=0.06,
            sheen=0.32,
            sheen_roughness=0.45,
            clearcoat=0.0,
            double_sided=True,
        ),
        "pet_window_frosted": MaterialSpec(
            "WISH_PET_Window_Clear",
            BRAND_HEX["pet_window_frosted"],
            roughness=0.004,
            metallic=0.0,
            alpha=1.0,
            transmission=0.98,
            clearcoat=0.0,
            clearcoat_roughness=0.01,
            double_sided=True,
        ),
        "box_house_l_interior": MaterialSpec(
            "WISH_Box_House_L_Interior",
            "#FFFFFF",
            roughness=0.72,
            texture_file="box_house_l_interior_tex.png",
        ),
        "box_house_s_interior": MaterialSpec(
            "WISH_Box_House_S_Interior",
            "#FFFFFF",
            roughness=0.72,
            texture_file="box_house_s_interior_tex.png",
        ),
        "packaging_folder_a4": MaterialSpec(
            "WISH_Packaging_Folder_A4",
            "#FFFFFF",
            roughness=0.66,
            texture_file="packaging_folder_a4_tex.png",
        ),
        "packaging_envelope_dl": MaterialSpec(
            "WISH_Packaging_Envelope_DL",
            "#FFFFFF",
            roughness=0.68,
            texture_file="packaging_envelope_dl_tex.png",
        ),
        "velvet_pouch": MaterialSpec(
            "WISH_Velvet_Pouch",
            "#F6A2D2",
            roughness=0.86,
            normal_file="velvet_plush_normal.png",
            normal_scale=0.22,
            specular=0.05,
            sheen=0.45,
            sheen_roughness=0.38,
        ),
        "woven_cord_mint": MaterialSpec(
            "WISH_Woven_Cord_Mint",
            BRAND_HEX["mint_ribbon"],
            roughness=0.58,
            normal_file="woven_cord_normal.png",
            orm_file="fabric_weave_orm.png",
            normal_scale=1.10,
            sheen=0.68,
            sheen_roughness=0.38,
        ),
        "woven_cord_pink": MaterialSpec(
            "WISH_Woven_Cord_Pink",
            BRAND_HEX["pink_hot"],
            roughness=0.58,
            normal_file="woven_cord_normal.png",
            orm_file="fabric_weave_orm.png",
            normal_scale=1.10,
            sheen=0.68,
            sheen_roughness=0.38,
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
        "oak": MaterialSpec(
            "WISH_Oak_Timber",
            "#FFFFFF",
            roughness=0.52,
            texture_file="oak_wood_albedo.png",
            normal_file="oak_wood_normal.png",
            orm_file="oak_wood_orm.png",
            normal_scale=0.85,
        ),
        "oak_dark": MaterialSpec(
            "WISH_Walnut_Trim",
            BRAND_HEX["oak_dark"],
            roughness=0.42,
            normal_file="oak_wood_normal.png",
            normal_scale=0.75,
        ),
        "rattan": MaterialSpec(
            "WISH_Woven_Cane",
            "#FFFFFF",
            roughness=0.68,
            texture_file="rattan_cane_albedo.png",
            normal_file="rattan_cane_normal.png",
            orm_file="rattan_cane_orm.png",
            normal_scale=1.10,
            double_sided=True,
        ),
        "ink_steel": MaterialSpec(
            "WISH_Forged_Black_Steel", BRAND_HEX["ink"], roughness=0.34, metallic=0.80
        ),
        "brass": MaterialSpec(
            "WISH_Champagne_Brass", BRAND_HEX["brass"], roughness=0.22, metallic=0.95, specular=0.60
        ),
        "brass_aged": MaterialSpec(
            "WISH_Brass_Aged",
            BRAND_HEX["brass_aged"],
            roughness=0.28,
            metallic=0.93,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.12,
            specular=0.55,
        ),
        "chrome": MaterialSpec(
            "WISH_Polished_Chrome", BRAND_HEX["chrome"], roughness=0.08, metallic=0.98, specular=0.65
        ),
        "satin_steel": MaterialSpec(
            "WISH_Satin_Steel", BRAND_HEX["satin_steel"], roughness=0.26, metallic=0.92, specular=0.58
        ),
        "glass_clear": MaterialSpec(
            "WISH_Clear_Architectural_Glass",
            "#FFFFFF",
            roughness=0.015,
            metallic=0.0,
            alpha=1.0,
            transmission=0.96,
            clearcoat=0.0,
            double_sided=True,
        ),
        "glass_picture": MaterialSpec(
            "WISH_Picture_Frame_Glass",
            "#F3F7F8",
            roughness=0.02,
            metallic=0.0,
            alpha=1.0,
            transmission=0.95,
            clearcoat=0.0,
            double_sided=True,
        ),
        "glass_frosted": MaterialSpec(
            "WISH_Frosted_Reeded_Glass",
            "#EDF2F6",
            roughness=0.34,
            alpha=1.0,
            transmission=0.70,
            normal_file="wall_aqua_tiles_normal.png",
            normal_scale=0.35,
            double_sided=True,
        ),
        "emissive_warm": MaterialSpec(
            "WISH_Warm_LED_Glow",
            "#FFF1D6",
            roughness=0.15,
            emission_hex="#FFE2B3",
            emission_strength=4.8,
        ),
        "emissive_neon_pink": MaterialSpec(
            "WISH_Neon_Pink_Tube",
            BRAND_HEX["pink_hot"],
            roughness=0.12,
            emission_hex="#FF3399",
            emission_strength=3.6,
            clearcoat=1.0,
        ),
        "emissive_neon_cyan": MaterialSpec(
            "WISH_Neon_Cyan_Tube",
            BRAND_HEX["cyan"],
            roughness=0.12,
            emission_hex=BRAND_HEX["cyan"],
            emission_strength=3.2,
            clearcoat=1.0,
        ),
        # High-Resolution Sculpted Confectionery Materials
        "cake_melon_frosting": MaterialSpec(
            "Pastry_Cake_Melon_Tex",
            "#FFFFFF",
            roughness=0.36,
            texture_file="cake_melon_tex.png",
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.82,
            clearcoat=0.16,
            clearcoat_roughness=0.22,
            subsurface=0.40,
            specular=0.58,
        ),
        "cake_banoffee_frosting": MaterialSpec(
            "Pastry_Cake_Banoffee_Tex",
            "#FFFFFF",
            roughness=0.35,
            texture_file="cake_banoffee_tex.png",
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.82,
            clearcoat=0.16,
            clearcoat_roughness=0.22,
            subsurface=0.40,
            specular=0.58,
        ),
        "cake_tux_frosting": MaterialSpec(
            "Pastry_Cake_Tux_Tex",
            "#FFFFFF",
            roughness=0.38,
            texture_file="cake_tux_tex.png",
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.72,
            clearcoat=0.20,
            clearcoat_roughness=0.18,
            subsurface=0.24,
            specular=0.56,
        ),
        "cake_mewi_frosting": MaterialSpec(
            "Pastry_Cake_Mewi_Tex",
            "#FFFFFF",
            roughness=0.35,
            texture_file="cake_mewi_tex.png",
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.78,
            clearcoat=0.16,
            clearcoat_roughness=0.22,
            subsurface=0.40,
            specular=0.58,
        ),
        "melon_teal": MaterialSpec(
            "Pastry_Melon_Teal",
            BRAND_HEX["melon_teal"],
            roughness=0.34,
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.78,
            clearcoat=0.18,
            clearcoat_roughness=0.20,
            subsurface=0.40,
            specular=0.58,
        ),
        "melon_light": MaterialSpec(
            "Pastry_Melon_Light",
            BRAND_HEX["melon_light"],
            roughness=0.36,
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.75,
            clearcoat=0.15,
            clearcoat_roughness=0.22,
            subsurface=0.40,
            specular=0.56,
        ),
        "glaze_caramel": MaterialSpec(
            "Pastry_Glaze_Caramel",
            BRAND_HEX["glaze_caramel"],
            roughness=0.05,
            clearcoat=1.0,
            clearcoat_roughness=0.02,
            subsurface=0.32,
            specular=0.68,
        ),
        "glaze_melon_gloss": MaterialSpec(
            "Pastry_Glaze_Melon_Gloss",
            BRAND_HEX["glaze_melon_gloss"],
            roughness=0.06,
            clearcoat=1.0,
            clearcoat_roughness=0.02,
            subsurface=0.35,
            specular=0.66,
        ),
        "biscuit_crumb": MaterialSpec(
            "Pastry_Biscuit_Crumb",
            BRAND_HEX["biscuit_crumb"],
            roughness=0.86,
            normal_file="biscuit_crumb_normal.png",
            normal_scale=0.95,
            subsurface=0.08,
            specular=0.25,
        ),
        "sponge_crumb": MaterialSpec(
            "Pastry_Sponge_Crumb",
            BRAND_HEX["sponge_crumb"],
            roughness=0.90,
            normal_file="biscuit_crumb_normal.png",
            normal_scale=0.45,
            subsurface=0.25,
            specular=0.28,
        ),
        "cherry_gloss": MaterialSpec(
            "Pastry_Cherry_Gloss",
            BRAND_HEX["cherry"],
            roughness=0.04,
            clearcoat=1.0,
            clearcoat_roughness=0.015,
            subsurface=0.38,
            specular=0.70,
        ),
        "stem_green": MaterialSpec("Pastry_Stem_Green", "#2D6A4F", roughness=0.44, subsurface=0.20),
        "banoffee_caramel": MaterialSpec(
            "Pastry_Caramel_Drip",
            BRAND_HEX["caramel"],
            roughness=0.14,
            clearcoat=0.92,
            clearcoat_roughness=0.05,
            subsurface=0.35,
        ),
        "choco_dark": MaterialSpec(
            "Pastry_Dark_Chocolate",
            "#2B1B17",
            roughness=0.22,
            clearcoat=0.64,
            clearcoat_roughness=0.08,
            subsurface=0.20,
            specular=0.60,
        ),
        "tuxedo_black": MaterialSpec(
            "Pastry_Tuxedo_Cocoa",
            "#221F20",
            roughness=0.40,
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.65,
            subsurface=0.18,
        ),
        "pastry_gold": MaterialSpec(
            "Pastry_Laminated_Crust",
            "#FFFFFF",
            roughness=0.38,
            texture_file="pastry_crust_albedo.png",
            normal_file="pastry_crust_normal.png",
            orm_file="pastry_crust_orm.png",
            normal_scale=1.35,
            clearcoat=0.52,
            clearcoat_roughness=0.12,
            subsurface=0.18,
            specular=0.62,
        ),
        "custard_yellow": MaterialSpec(
            "Pastry_Custard_Blistered",
            "#FFFFFF",
            roughness=0.18,
            texture_file="egg_tart_custard.png",
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.38,
            clearcoat=0.88,
            clearcoat_roughness=0.05,
            subsurface=0.36,
            specular=0.62,
        ),
        "ube_purple": MaterialSpec(
            "Pastry_Ube_Mousse",
            BRAND_HEX["ube_purple"],
            roughness=0.35,
            normal_file="frosting_swirl_normal.png",
            normal_scale=0.70,
            clearcoat=0.18,
            clearcoat_roughness=0.22,
            subsurface=0.38,
            specular=0.56,
        ),
        "strawberry_glaze": MaterialSpec(
            "Pastry_Strawberry_Glaze",
            "#FA5698",
            roughness=0.05,
            clearcoat=1.0,
            clearcoat_roughness=0.02,
            subsurface=0.30,
            specular=0.68,
        ),
        "mint_ribbon": MaterialSpec(
            "Pastry_Mint_Satin_Ribbon",
            BRAND_HEX["mint_ribbon"],
            roughness=0.56,
            normal_file="fabric_weave_normal.png",
            normal_scale=0.38,
            sheen=0.92,
            sheen_roughness=0.28,
            clearcoat=0.0,
        ),
        "syrup_amber": MaterialSpec(
            "Cafe_Syrup_Amber_Glass",
            "#C97A24",
            roughness=0.04,
            transmission=0.84,
            clearcoat=0.95,
            clearcoat_roughness=0.02,
        ),
        "syrup_berry": MaterialSpec(
            "Cafe_Syrup_Berry_Glass",
            "#D82B6A",
            roughness=0.04,
            transmission=0.82,
            clearcoat=0.95,
            clearcoat_roughness=0.02,
        ),
        "syrup_mint": MaterialSpec(
            "Cafe_Syrup_Mint_Glass",
            "#22B89A",
            roughness=0.04,
            transmission=0.84,
            clearcoat=0.95,
            clearcoat_roughness=0.02,
        ),
        "shophouse_ochre": MaterialSpec(
            "Context_Saigon_Ochre",
            BRAND_HEX["shophouse_ochre"],
            roughness=0.82,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.60,
        ),
        "shophouse_terracotta": MaterialSpec(
            "Context_Saigon_Terracotta",
            BRAND_HEX["shophouse_terracotta"],
            roughness=0.76,
            normal_file="stucco_plaster_normal.png",
            normal_scale=0.65,
        ),
        "shophouse_sage": MaterialSpec(
            "Context_Saigon_Sage_Shutter",
            BRAND_HEX["shophouse_sage"],
            roughness=0.60,
            normal_file="oak_wood_normal.png",
            normal_scale=0.40,
        ),
        "latte_foam": MaterialSpec("Cafe_Latte_Crema", "#C9935B", roughness=0.42, subsurface=0.15),
        "foliage": MaterialSpec(
            "Planter_Olive_Leaf", BRAND_HEX["sage"], roughness=0.46, subsurface=0.38, double_sided=True
        ),
        "foliage_deep": MaterialSpec(
            "Planter_Ficus_Leaf", BRAND_HEX["foliage_dark"], roughness=0.42, subsurface=0.35, double_sided=True
        ),
        "dark_soil": MaterialSpec(
            "Planter_Soil",
            BRAND_HEX["soil"],
            roughness=0.92,
            normal_file="stucco_plaster_normal.png",
            normal_scale=1.20,
        ),
    }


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
    bevel: float = 0.0,
    rot_deg: Vec3 = (0.0, 0.0, 0.0),
    uv_mode: str = "box",
    uv_scale: Vec2 = (1.0, 1.0),
    cutaway_hide: bool = False,
) -> MeshItem:
    """Create a sharp box, edge-beveled architectural block (bevel>0), or soft rounded_box (rounded>0)."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    cz = (z0 + z1) * 0.5
    sx = abs(x1 - x0)
    sy = abs(y1 - y0)
    sz = abs(z1 - z0)
    if rounded > 0.0:
        kind = "rounded_box"
        params = {
            "size": (sx, sy, sz),
            "radius": min(rounded, sx * 0.45, sy * 0.45, sz * 0.45),
            "segments": 8,
        }
    elif bevel > 0.0:
        kind = "bevel_box"
        params = {
            "size": (sx, sy, sz),
            "bevel": min(bevel, sx * 0.25, sy * 0.25, sz * 0.25),
        }
    else:
        kind = "box"
        params = {"size": (sx, sy, sz)}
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
    segments: int = 32,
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
