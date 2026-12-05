"""
WISH Pastry 3D Storefront & Interior — V2 PBR Material & Confectionery Texture Suite.

Generates ALL 41 PBR Albedo, OpenGL/glTF Tangent-Space Normal (`+X right, +Y up`,
flat = `(128, 128, 255)`), Packed glTF ORM (`R=AO, G=Roughness, B=Metallic`),
Bespoke Confectionery Frosting Skins, Calibrated Boutique Signage, Espresso Dial,
Price Tag Print, and RGBA Transparent Neon Decal PNGs into `blender-wish-store/textures/`,
matching EVERY filename referenced in `scene_types.build_default_materials()`.

Requirements: Python 3.10+, Pillow (PIL), numpy.
Run:
    python blender-wish-store/scripts/generate_store_textures.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
STORE_ROOT = SCRIPT_DIR.parent
PROJECT_ROOT = STORE_ROOT.parent
TEX_DIR = STORE_ROOT / "textures"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

FONT_DISPLAY_PATH = PROJECT_ROOT / "public" / "fonts" / "AButterflyOnaDaffodil.ttf"
FONT_SANS_PATH = PROJECT_ROOT / "public" / "fonts" / "Epilogue-VariableFont_wght.ttf"
LOGO_PATH = PROJECT_ROOT / "public" / "brand" / "wish-logo.png"
LOYALTY_CARD_PATH = PROJECT_ROOT / "đồ án" / "thẻ tích điểm_trước_90x54.png"
CAMPAIGN_1_PATH = PROJECT_ROOT / "Wishes" / "Hình" / "Campaign" / "W0625.jpg"
CAMPAIGN_2_PATH = PROJECT_ROOT / "public" / "assets" / "wish-club" / "club-hero-table.jpg"

# ---------------------------------------------------------------------------
# Calibrated V2 WISH Architectural & Confectionery Palette
# (Warm calibrated whites #FAF6F2 / #FAF4EC avoid daylight 1.0 specular clipping)
# ---------------------------------------------------------------------------
RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]


def hex_rgb(code: str) -> RGB:
    h = code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_rgba(code: str, a: int = 255) -> RGBA:
    r, g, b = hex_rgb(code)
    return (r, g, b, a)


COLORS: Dict[str, RGB] = {
    "pink_hot": hex_rgb("#EB338D"),
    "pink_neon": hex_rgb("#FF2E9B"),
    "pink_rose_arch": hex_rgb("#DF428E"),
    "pink_deep": hex_rgb("#B81968"),
    "pink_darker": hex_rgb("#961354"),
    "pink_soft": hex_rgb("#F48EC4"),
    "pink_blush": hex_rgb("#F2D2E1"),
    "pink_stripe": hex_rgb("#F9E6F0"),
    "cyan": hex_rgb("#00D4ED"),
    "cyan_neon": hex_rgb("#00E5FF"),
    "cyan_deep": hex_rgb("#007A8C"),
    "cyan_sky": hex_rgb("#64CBE6"),
    "cyan_box": hex_rgb("#8CE2F2"),
    "cyan_tile": hex_rgb("#88D6E4"),
    "cyan_pale": hex_rgb("#E5F7FA"),
    "lime": hex_rgb("#BBE522"),
    "yellow": hex_rgb("#F7EB6A"),
    "yellow_neon": hex_rgb("#FFF96D"),
    "gold": hex_rgb("#DBB356"),
    "gold_line": hex_rgb("#CFA652"),
    "white": hex_rgb("#FAF6F2"),       # Calibrated warm ivory porcelain white
    "ivory_stripe": hex_rgb("#FAF4EC"),
    "cream": hex_rgb("#F6EFE8"),
    "terrazzo": hex_rgb("#EDE3D8"),
    "paver": hex_rgb("#DFDAD4"),
    "ink": hex_rgb("#201D1B"),
    "ink_soft": hex_rgb("#4A3B32"),
    "ink_muted": hex_rgb("#6E5D53"),
    "oak": hex_rgb("#B48458"),
    "rattan": hex_rgb("#D4B080"),
    "rattan_deep": hex_rgb("#7A5C38"),
    "brass": hex_rgb("#DBB356"),
}

# ---------------------------------------------------------------------------
# Core Periodic Noise, Sobel Normal Map, ORM & Save Utilities
# ---------------------------------------------------------------------------


def periodic_gaussian_blur(arr: np.ndarray, sigma_x: float, sigma_y: Optional[float] = None) -> np.ndarray:
    """Seamlessly periodic 2D Gaussian blur via FFT (zero seam discontinuity)."""
    sy = sigma_x if sigma_y is None else sigma_y
    h, w = arr.shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    filt = np.exp(-2.0 * (math.pi ** 2) * ((fx * sigma_x) ** 2 + (fy * sy) ** 2)).astype(np.float32)
    if arr.ndim == 2:
        return np.fft.ifft2(np.fft.fft2(arr.astype(np.float32)) * filt).real.astype(np.float32)
    out = np.empty_like(arr, dtype=np.float32)
    for c in range(arr.shape[2]):
        out[..., c] = np.fft.ifft2(np.fft.fft2(arr[..., c].astype(np.float32)) * filt).real
    return out


def periodic_grain(
    h: int,
    w: int,
    seed: int,
    amp: float = 1.0,
    sigma_x: float = 1.0,
    sigma_y: Optional[float] = None,
) -> np.ndarray:
    """Generate seamlessly tileable Gaussian-filtered noise normalized to [-amp, +amp] (std=amp)."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    smooth = periodic_gaussian_blur(noise, sigma_x, sigma_y)
    std = float(np.std(smooth)) or 1.0
    return (smooth / std) * float(amp)


def periodic_fbm(
    h: int,
    w: int,
    seed: int,
    sigmas: Sequence[Tuple[float, float, float]],
) -> np.ndarray:
    """
    Seamless multi-octave periodic fBM.
    Each entry in `sigmas` is (sigma_x, sigma_y, weight).
    Returns array normalized roughly to [0.0, 1.0].
    """
    acc = np.zeros((h, w), dtype=np.float32)
    total_w = 0.0
    for idx, (sx, sy, wt) in enumerate(sigmas):
        acc += periodic_grain(h, w, seed + idx * 97, amp=wt, sigma_x=sx, sigma_y=sy)
        total_w += abs(wt)
    if total_w > 0:
        acc /= total_w
    lo = float(np.percentile(acc, 1.0))
    hi = float(np.percentile(acc, 99.0))
    if hi - lo < 1e-6:
        return np.full((h, w), 0.5, dtype=np.float32)
    return np.clip((acc - lo) / (hi - lo), 0.0, 1.0).astype(np.float32)


def height_to_normal(height: np.ndarray, strength: float = 4.0) -> Image.Image:
    """
    Compute seamlessly periodic OpenGL/glTF tangent-space Normal Map via 3x3 Sobel.

    Convention (glTF 2.0 & Blender OpenGL):
      - Flat surface = (128, 128, 255)
      - +X (R > 128) points RIGHT (+U)
      - +Y (G > 128) points UP in image coords (-row / +V_blender)
      - For a raised bump: top slope is GREEN (G>128), right slope is RED (R>128).
    """
    hm = height.astype(np.float32)
    tl = np.roll(np.roll(hm, 1, axis=0), 1, axis=1)
    tc = np.roll(hm, 1, axis=0)
    tr = np.roll(np.roll(hm, 1, axis=0), -1, axis=1)
    ml = np.roll(hm, 1, axis=1)
    mr = np.roll(hm, -1, axis=1)
    bl = np.roll(np.roll(hm, -1, axis=0), 1, axis=1)
    bc = np.roll(hm, -1, axis=0)
    br = np.roll(np.roll(hm, -1, axis=0), -1, axis=1)

    # dh/dx (right minus left) and dh/dy_img (bottom minus top)
    dh_dx = ((tr + 2.0 * mr + br) - (tl + 2.0 * ml + bl)) * 0.125
    dh_dy_img = ((bl + 2.0 * bc + br) - (tl + 2.0 * tc + tr)) * 0.125

    # In OpenGL/glTF, +Y is UP (-y_img), so dy_up = -(h[y+1]-h[y-1]) = -dh_dy_img
    # Surface normal = normalize(-dh_dx * s, -dy_up * s, 1) = normalize(-dh_dx * s, +dh_dy_img * s, 1)
    nx = -dh_dx * float(strength)
    ny = +dh_dy_img * float(strength)
    nz = np.ones_like(nx, dtype=np.float32)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz)
    nx *= inv_len
    ny *= inv_len
    nz *= inv_len

    rgb = np.empty((hm.shape[0], hm.shape[1], 3), dtype=np.uint8)
    rgb[..., 0] = np.clip(np.round(128.0 + 127.0 * nx), 0, 255).astype(np.uint8)
    rgb[..., 1] = np.clip(np.round(128.0 + 127.0 * ny), 0, 255).astype(np.uint8)
    rgb[..., 2] = np.clip(np.round(128.0 + 127.0 * nz), 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def height_to_ao(height: np.ndarray, sigma: float = 5.0, strength: float = 0.45, floor: float = 0.45) -> np.ndarray:
    """Estimate smooth periodic Ambient Occlusion [floor..1.0] from local height crevices."""
    hm = height.astype(np.float32)
    local_mean = periodic_gaussian_blur(hm, sigma)
    crevice = np.clip(local_mean - hm, 0.0, 1.0)
    return np.clip(1.0 - crevice * strength * 2.5, floor, 1.0).astype(np.float32)


def pack_orm(ao: np.ndarray, roughness: np.ndarray, metallic: Optional[np.ndarray] = None) -> Image.Image:
    """Pack glTF 2.0 ORM texture: R = Ambient Occlusion, G = Roughness, B = Metallic."""
    h, w = ao.shape[:2]
    met = np.zeros((h, w), dtype=np.float32) if metallic is None else metallic
    rgb = np.empty((h, w, 3), dtype=np.uint8)
    rgb[..., 0] = np.clip(np.round(ao * 255.0), 0, 255).astype(np.uint8)
    rgb[..., 1] = np.clip(np.round(roughness * 255.0), 0, 255).astype(np.uint8)
    rgb[..., 2] = np.clip(np.round(met * 255.0), 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def periodic_downsample_2x(img_2x: Image.Image, pad_2x: int = 16) -> Image.Image:
    """Downsample seamlessly tileable (2W, 2H) image to (W, H) with zero seam error."""
    w2, h2 = img_2x.size
    w, h = w2 // 2, h2 // 2
    arr = np.array(img_2x, dtype=np.uint8)
    if arr.ndim == 2:
        padded = np.pad(arr, ((pad_2x, pad_2x), (pad_2x, pad_2x)), mode="wrap")
    else:
        padded = np.pad(arr, ((pad_2x, pad_2x), (pad_2x, pad_2x), (0, 0)), mode="wrap")
    pil_pad = Image.fromarray(padded, mode=img_2x.mode)
    resized = pil_pad.resize((w + pad_2x, h + pad_2x), Image.Resampling.LANCZOS)
    half = pad_2x // 2
    return resized.crop((half, half, half + w, half + h))


def periodic_downsample_array_2x(arr_2x: np.ndarray) -> np.ndarray:
    """Exact 2x box-averaged periodic downsample for float32 height/ORM arrays."""
    h2, w2 = arr_2x.shape
    return (
        0.25
        * (
            arr_2x[0:h2:2, 0:w2:2]
            + arr_2x[1:h2:2, 0:w2:2]
            + arr_2x[0:h2:2, 1:w2:2]
            + arr_2x[1:h2:2, 1:w2:2]
        )
    ).astype(np.float32)


def save_png(
    img: Image.Image,
    path: Path,
    *,
    preserve_alpha: bool = False,
    allow_palette_fallback: bool = True,
    max_kb: int = 380,
    dither_fallback: bool = True,
) -> int:
    """
    Save PNG cleanly:
      - `preserve_alpha=True`: ALWAYS saves lossless 32-bit RGBA (for neon decals).
      - `allow_palette_fallback=False`: ALWAYS saves lossless 24-bit RGB (REQUIRED for Normal & ORM maps!).
      - Otherwise saves lossless RGB first and only falls back to 256-color PNG if > max_kb.
    """
    if preserve_alpha:
        rgba = img.convert("RGBA")
        rgba.save(path, format="PNG", optimize=True, compress_level=9)
        return path.stat().st_size

    rgb = img.convert("RGB")
    rgb.save(path, format="PNG", optimize=True, compress_level=9)
    size_bytes = path.stat().st_size
    if allow_palette_fallback and size_bytes > max_kb * 1024:
        dither = Image.Dither.FLOYDSTEINBERG if dither_fallback else Image.Dither.NONE
        pal = rgb.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=dither)
        pal.save(path, format="PNG", optimize=True, compress_level=9)
        size_bytes = path.stat().st_size
    return size_bytes


# ---------------------------------------------------------------------------
# Font & Graphic Drawing Helpers
# ---------------------------------------------------------------------------


def load_display_font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DISPLAY_PATH), size=size)


def load_sans_font(size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(FONT_SANS_PATH), size=size)
    try:
        font.set_variation_by_name(weight)
    except Exception:
        pass
    return font


def load_wish_logo(recolor: Optional[RGB] = None) -> Image.Image:
    """Load authentic wish-logo.png tightly cropped to its non-transparent bbox."""
    im = Image.open(LOGO_PATH).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    if recolor is not None:
        arr = np.array(im, dtype=np.uint8)
        arr[..., 0] = recolor[0]
        arr[..., 1] = recolor[1]
        arr[..., 2] = recolor[2]
        im = Image.fromarray(arr, mode="RGBA")
    return im


def text_size(font: ImageFont.FreeTypeFont, text: str) -> Tuple[int, int, int, int]:
    x0, y0, x1, y1 = font.getbbox(text)
    return (x1 - x0, y1 - y0, x0, y0)


def draw_text_centered(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: RGB | RGBA,
    tracking: float = 0.0,
    stroke_width: int = 0,
    stroke_fill: Optional[RGB | RGBA] = None,
) -> Tuple[float, float, float, float]:
    sf = fill if stroke_fill is None else stroke_fill
    if tracking == 0.0:
        w, h, x0, y0 = text_size(font, text)
        tx = cx - w / 2.0 - x0
        ty = cy - h / 2.0 - y0
        draw.text(
            (tx, ty),
            text,
            font=font,
            fill=fill,
            stroke_width=stroke_width,
            stroke_fill=sf,
        )
        return (cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0)

    advances = [font.getlength(ch) for ch in text]
    total_w = sum(advances) + tracking * max(0, len(text) - 1)
    _, h, _, y0 = text_size(font, text)
    x_cur = cx - total_w / 2.0
    ty = cy - h / 2.0 - y0
    for ch, adv in zip(text, advances):
        draw.text(
            (x_cur, ty),
            ch,
            font=font,
            fill=fill,
            stroke_width=stroke_width,
            stroke_fill=sf,
        )
        x_cur += adv + tracking
    return (cx - total_w / 2.0, cy - h / 2.0, cx + total_w / 2.0, cy + h / 2.0)


def draw_text_left(
    draw: ImageDraw.ImageDraw,
    x: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: RGB | RGBA,
) -> float:
    w, h, x0, y0 = text_size(font, text)
    draw.text((x - x0, cy - h / 2.0 - y0), text, font=font, fill=fill)
    return x + w


def draw_text_right(
    draw: ImageDraw.ImageDraw,
    x_right: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: RGB | RGBA,
) -> float:
    w, h, x0, y0 = text_size(font, text)
    draw.text((x_right - w - x0, cy - h / 2.0 - y0), text, font=font, fill=fill)
    return x_right - w


def star_poly(
    cx: float,
    cy: float,
    outer_r: float,
    inner_r: float,
    points: int = 5,
    rot_deg: float = -90.0,
) -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    step = math.pi / points
    start = math.radians(rot_deg)
    for i in range(2 * points):
        r = outer_r if i % 2 == 0 else inner_r
        ang = start + i * step
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def sparkle4_poly(
    cx: float, cy: float, rx: float, ry: float, waist: float = 0.24
) -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    for i in range(8):
        ang = math.radians(i * 45.0 - 90.0)
        if i % 2 == 0:
            pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
        else:
            pts.append((cx + rx * waist * math.cos(ang), cy + ry * waist * math.sin(ang)))
    return pts


def draw_star(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    fill: RGB | RGBA,
    outline: Optional[RGB | RGBA] = None,
    outline_w: int = 0,
    points: int = 5,
    rot_deg: float = -90.0,
    inner_ratio: float = 0.44,
) -> None:
    pts = star_poly(cx, cy, r, r * inner_ratio, points=points, rot_deg=rot_deg)
    draw.polygon(pts, fill=fill)
    if outline is not None and outline_w > 0:
        draw.line(pts + [pts[0]], fill=outline, width=outline_w, joint="curve")


def draw_heart_poly(
    cx: float, cy: float, scale: float, steps: int = 72
) -> List[Tuple[float, float]]:
    pts: List[Tuple[float, float]] = []
    for i in range(steps):
        t = (2.0 * math.pi * i) / steps
        x = 16.0 * (math.sin(t) ** 3)
        y = -(
            13.0 * math.cos(t)
            - 5.0 * math.cos(2 * t)
            - 2.0 * math.cos(3 * t)
            - math.cos(4 * t)
        )
        pts.append((cx + x * scale / 16.0, cy + y * scale / 16.0))
    return pts


def paint_watercolor_star(
    canvas_rgb: np.ndarray,
    cx: float,
    cy: float,
    radius: float,
    color_rgb: RGB,
    *,
    opacity: float = 0.82,
    points: int = 5,
    rot_deg: float = -90.0,
    inner_ratio: float = 0.43,
    blur_radius: float = 2.0,
    aspect_x: float = 1.0,
    edge_darken: float = 0.16,
    rng: Optional[np.random.Generator] = None,
) -> None:
    """
    Paint an authentic soft-edged watercolor/airbrush star onto a float32 RGB canvas,
    wrapping seamlessly across horizontal U=0 / U=1 boundaries!
    """
    H, W = canvas_rgb.shape[:2]
    mask_im = Image.new("L", (W, H), 0)
    dm = ImageDraw.Draw(mask_im)

    # Generate star points (with optional aspect_x compensation for 2:1 dome UVs)
    base_pts = star_poly(0.0, 0.0, radius, radius * inner_ratio, points=points, rot_deg=rot_deg)
    scaled_pts = [(px * aspect_x, py) for px, py in base_pts]

    for ox in (-W, 0, W):
        if -radius * aspect_x * 2 <= cx + ox <= W + radius * aspect_x * 2:
            pts = [(cx + ox + px, cy + py) for px, py in scaled_pts]
            dm.polygon(pts, fill=255)

    mask_soft = mask_im.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    m_hard = np.array(mask_im, dtype=np.float32) / 255.0
    m_soft = np.array(mask_soft, dtype=np.float32) / 255.0

    # Watercolor pigment edge ring (slightly denser pigment where water dries along border)
    edge_ring = np.clip(m_hard - m_soft * 0.65, 0.0, 1.0)
    if rng is not None:
        brush_var = periodic_grain(H, W, int(rng.integers(1, 99999)), amp=0.14, sigma_x=5.0)
    else:
        brush_var = 0.0

    alpha = np.clip(m_soft * opacity * (1.0 + brush_var), 0.0, 0.96)
    col = np.array(color_rgb, dtype=np.float32)
    col_edge = col * (1.0 - edge_darken)
    pigment = col[None, None, :] * (1.0 - edge_ring[:, :, None]) + col_edge[None, None, :] * edge_ring[:, :, None]

    canvas_rgb[:] = canvas_rgb * (1.0 - alpha[:, :, None]) + pigment * alpha[:, :, None]


# ===========================================================================
# GROUP 1: ARCHITECTURAL PBR SURFACE SETS (ALBEDO + NORMAL + ORM)
# ===========================================================================


def make_terrazzo_set() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Generate:
      - floor_terrazzo_cream.png (1024x1024)
      - floor_terrazzo_normal.png (512x512)
      - floor_terrazzo_orm.png (512x512)

    Balanced Haute Pâtisserie terrazzo (#EDE3D8 warm cream base) with clearly
    legible 1.2-2.8 cm mineral marble aggregates (dusty-pink, sky-aqua, warm
    caramel/walnut, espresso basalt, & cream limestone flecks) + slim 2x2
    champagne-brass hairline slab expansion joints.
    """
    W, H = 1024, 1024
    S = 2
    W2, H2 = W * S, H * S

    base_col = np.array(COLORS["terrazzo"], dtype=np.float32)  # #EDE3D8
    mat = np.broadcast_to(base_col, (H2, W2, 3)).copy()
    mottle_coarse = periodic_grain(H2, W2, seed=801, amp=3.2, sigma_x=18.0)
    mottle_fine = periodic_grain(H2, W2, seed=802, amp=2.2, sigma_x=2.4)
    mat += (mottle_coarse + mottle_fine)[:, :, None]

    albedo_im = Image.fromarray(np.clip(mat, 0, 255).astype(np.uint8), mode="RGB")
    d_alb = ImageDraw.Draw(albedo_im)

    chip_h_im = Image.new("L", (W, H), 126)        # cement matrix baseline
    chip_r_im = Image.new("L", (W, H), 100)        # honed cream cement roughness (G=100)
    d_h = ImageDraw.Draw(chip_h_im)
    d_r = ImageDraw.Draw(chip_r_im)

    rng = np.random.default_rng(202606)

    # Authentic wish-govap-store.jpg mineral limestone/terrazzo aggregates (subtle, fine-scale, ZERO toy neon confetti!)
    chip_palette: List[Tuple[RGB, float, int, int]] = [
        (hex_rgb("#D8CFC3"), 0.24, 38, 54),   # warm limestone sand
        (hex_rgb("#C4B7A7"), 0.20, 40, 56),   # travertine stone
        (hex_rgb("#F7F3EC"), 0.16, 32, 46),   # ivory calcite fleck
        (hex_rgb("#9B8977"), 0.14, 36, 52),   # warm sandstone mineral
        (hex_rgb("#685A4E"), 0.12, 34, 48),   # roasted umber aggregate
        (hex_rgb("#35302C"), 0.09, 32, 46),   # fine basalt speckle
        (hex_rgb("#D7BEC6"), 0.05, 36, 50),   # ultra-subtle dusty-rose quartz hint
    ]
    weights = np.array([w for _, w, _, _ in chip_palette], dtype=np.float64)
    weights /= weights.sum()

    def draw_toroidal_chip(
        cx: float, cy: float, r_lo: float, r_hi: float, n_verts: int, entry: Tuple[RGB, float, int, int]
    ) -> None:
        col, _, g_lo, g_hi = entry
        angles = np.sort(rng.uniform(0.0, 2.0 * math.pi, size=n_verts))
        elong = float(rng.uniform(0.60, 1.45))
        rot = float(rng.uniform(0.0, math.pi))
        cr, sr = math.cos(rot), math.sin(rot)

        local_pts_1x: List[Tuple[float, float]] = []
        for ang in angles:
            rad = float(rng.uniform(r_lo, r_hi))
            lx = rad * math.cos(ang) * elong
            ly = rad * math.sin(ang)
            local_pts_1x.append((lx * cr - ly * sr, lx * sr + ly * cr))

        jitter = rng.integers(-8, 9, size=3)
        c_final = tuple(int(np.clip(col[k] + int(jitter[k]), 0, 255)) for k in range(3))
        chip_h = int(rng.integers(142, 162))
        chip_g = int(rng.integers(g_lo, g_hi + 1))

        max_r = r_hi * 1.65
        ox_list = [0]
        if cx < max_r:
            ox_list.append(W)
        elif cx > W - max_r:
            ox_list.append(-W)
        oy_list = [0]
        if cy < max_r:
            oy_list.append(H)
        elif cy > H - max_r:
            oy_list.append(-H)

        for ox in ox_list:
            for oy in oy_list:
                pts_2x = [((cx + ox + px) * S, (cy + oy + py) * S) for px, py in local_pts_1x]
                pts_1x = [(cx + ox + px, cy + oy + py) for px, py in local_pts_1x]
                d_alb.polygon(pts_2x, fill=c_final)
                d_h.polygon(pts_1x, fill=chip_h)
                d_r.polygon(pts_1x, fill=chip_g)

    # Fine architectural microcement terrazzo mineral grain (3-9mm refined scale like wish-govap-store.jpg)
    tiers = [
        (360, 2.8, 6.2, 5, 8),
        (1150, 1.5, 3.4, 5, 7),
        (2600, 0.8, 1.8, 4, 6),
    ]
    for count, r_lo, r_hi, v_lo, v_hi in tiers:
        choices = rng.choice(len(chip_palette), size=count, p=weights)
        for idx in choices:
            cx = float(rng.uniform(0.0, W))
            cy = float(rng.uniform(0.0, H))
            nv = int(rng.integers(v_lo, v_hi + 1))
            draw_toroidal_chip(cx, cy, r_lo, r_hi, nv, chip_palette[int(idx)])

    albedo_1x = periodic_downsample_2x(albedo_im, pad_2x=24)
    alb_arr = np.array(albedo_1x, dtype=np.float32)

    h_arr = np.array(chip_h_im, dtype=np.float32) / 255.0
    r_arr = np.array(chip_r_im, dtype=np.float32) / 255.0
    m_arr = np.zeros((H, W), dtype=np.float32)
    ao_arr = np.ones((H, W), dtype=np.float32)

    h_arr += periodic_grain(H, W, seed=809, amp=0.013, sigma_x=1.6)
    r_arr += periodic_grain(H, W, seed=810, amp=0.022, sigma_x=2.5)
    # Subtle natural cement micro-pitting (pinholes in honed terrazzo matrix)
    micro_pits = periodic_grain(H, W, seed=811, amp=1.0, sigma_x=0.85, sigma_y=0.85)
    pit_mask = np.clip((micro_pits - 1.85) / 1.1, 0.0, 1.0) * (h_arr < 0.52)
    h_arr -= pit_mask * 0.12
    r_arr += pit_mask * 0.18
    ao_arr = np.minimum(ao_arr, 1.0 - pit_mask * 0.28)
    alb_arr -= pit_mask[:, :, None] * 18.0

    quad_shifts = [
        (0, 512, 0, 512, np.array([0.8, 0.5, 0.2], dtype=np.float32)),
        (512, 1024, 0, 512, np.array([-1.0, -0.7, -0.4], dtype=np.float32)),
        (0, 512, 512, 1024, np.array([-0.7, -0.5, -0.2], dtype=np.float32)),
        (512, 1024, 512, 1024, np.array([1.0, 0.6, 0.3], dtype=np.float32)),
    ]
    for x0, x1, y0, y1, sh in quad_shifts:
        alb_arr[y0:y1, x0:x1, :] += sh[None, None, :]

    # Subtle hairline pewter/limestone expansion joint (never chunky fake gold stripe!)
    brass_rgb = np.array(hex_rgb("#CBC3B8"), dtype=np.float32)
    joint_dark = np.array(hex_rgb("#BEB5A8"), dtype=np.float32)

    for jc in (0, W // 2):
        for off in (-1, 0, 1):
            idx = (jc + off) % W
            if off == 0:
                alb_arr[:, idx, :] = brass_rgb
                alb_arr[idx, :, :] = brass_rgb
                h_arr[:, idx] = 0.45
                h_arr[idx, :] = 0.45
                r_arr[:, idx] = 0.25
                r_arr[idx, :] = 0.25
                m_arr[:, idx] = 0.88
                m_arr[idx, :] = 0.88
                ao_arr[:, idx] = 0.84
                ao_arr[idx, :] = 0.84
            else:
                alb_arr[:, idx, :] = alb_arr[:, idx, :] * 0.58 + joint_dark * 0.42
                alb_arr[idx, :, :] = alb_arr[idx, :, :] * 0.58 + joint_dark * 0.42
                h_arr[:, idx] = 0.26
                h_arr[idx, :] = 0.26
                r_arr[:, idx] = 0.76
                r_arr[idx, :] = 0.76
                ao_arr[:, idx] = 0.68
                ao_arr[idx, :] = 0.68

    albedo_final = Image.fromarray(np.clip(alb_arr, 0, 255).astype(np.uint8), mode="RGB")

    h_512 = periodic_downsample_array_2x(np.clip(h_arr, 0.0, 1.0))
    r_512 = np.clip(periodic_downsample_array_2x(r_arr), 0.15, 0.88)
    m_512 = np.clip(periodic_downsample_array_2x(m_arr), 0.0, 1.0)
    ao_512 = np.minimum(
        periodic_downsample_array_2x(ao_arr),
        height_to_ao(h_512, sigma=2.5, strength=0.30, floor=0.60),
    )

    normal_512 = height_to_normal(h_512, strength=3.4)
    orm_512 = pack_orm(ao_512, r_512, m_512)
    return albedo_final, normal_512, orm_512


def make_wall_aqua_tiles_set() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Generate:
      - wall_aqua_tiles.png (512x512)
      - wall_aqua_tiles_normal.png (512x512)
      - wall_aqua_tiles_orm.png (512x512)

    6x3 vertical handmade glazed aqua ceramic tiles (#7FD0DF..#9CE3EE) with
    soft pillowed glazed edge bevel in normal map + recessed pale mineral grout!
    """
    W, H = 512, 512
    cols, rows = 16, 3
    grout_rgb = np.array(hex_rgb("#DDDAD4"), dtype=np.float32)

    alb = np.broadcast_to(grout_rgb, (H, W, 3)).copy()
    grout_grain = periodic_grain(H, W, seed=307, amp=1.8, sigma_x=0.9)
    alb += grout_grain[:, :, None]

    height = np.full((H, W), 0.14, dtype=np.float32) + grout_grain * 0.008
    rough = np.full((H, W), 0.84, dtype=np.float32) + periodic_grain(H, W, seed=308, amp=0.03, sigma_x=1.2)
    ao = np.full((H, W), 0.72, dtype=np.float32)

    xs = [int(round(i * W / cols)) for i in range(cols + 1)]
    ys = [int(round(j * H / rows)) for j in range(rows + 1)]

    # Authentic wish-govap-store.jpg desaturated mist-celadon handmade vertical ceramic glazes
    glaze_palette = [
        np.array(hex_rgb("#A3BCC3"), dtype=np.float32),
        np.array(hex_rgb("#ACC3CA"), dtype=np.float32),
        np.array(hex_rgb("#B5CBD2"), dtype=np.float32),
        np.array(hex_rgb("#9CB5BC"), dtype=np.float32),
        np.array(hex_rgb("#BDD0D6"), dtype=np.float32),
        np.array(hex_rgb("#A8BFC6"), dtype=np.float32),
    ]
    rng = np.random.default_rng(7071)

    # Crisp 2px grout seam across slender vertical tiles
    g_lt = 1
    g_rb = 1

    for r in range(rows):
        for c in range(cols):
            x0, x1 = xs[c] + g_lt, xs[c + 1] - g_rb
            y0, y1 = ys[r] + g_lt, ys[r + 1] - g_rb
            tw, th = x1 - x0, y1 - y0
            if tw <= 4 or th <= 4:
                continue

            base_col = glaze_palette[(r * 5 + c * 3 + int(rng.integers(0, 6))) % len(glaze_palette)].copy()
            base_col += rng.uniform(-5.0, 5.0, size=3).astype(np.float32)

            ty, tx = np.mgrid[0:th, 0:tw].astype(np.float32)
            u = tx / max(1.0, tw - 1)
            v = ty / max(1.0, th - 1)

            # Soft rounded corner / pillowed ceramic edge distance
            dx_edge = np.minimum(tx, (tw - 1) - tx)
            dy_edge = np.minimum(ty, (th - 1) - ty)
            bevel_w = 8.5
            bx = np.clip(dx_edge / bevel_w, 0.0, 1.0)
            by = np.clip(dy_edge / bevel_w, 0.0, 1.0)
            # Smooth quarter-ellipse ceramic pillow profile (gives luscious rounded bevel normals!)
            sx = np.sqrt(1.0 - (1.0 - bx) ** 2)
            sy = np.sqrt(1.0 - (1.0 - by) ** 2)
            pillow = sx * sy  # 0 at grout edge -> 1.0 across crowned glazed face

            # Hand-pressed kiln glaze surface undulation
            ph_x = float(rng.uniform(0, 2 * math.pi))
            ph_y = float(rng.uniform(0, 2 * math.pi))
            undul = (
                np.sin(u * math.pi * 2.0 + ph_x) * 0.022
                + np.cos(v * math.pi * 2.5 + ph_y) * 0.024
                + np.sin((u * 1.5 - v * 2.0) * math.pi + ph_x) * 0.014
            )
            tile_h = 0.20 + 0.74 * pillow + undul * pillow

            # Albedo: delicate glaze pooling slightly richer aqua along beveled edges + warm depth
            edge_pool = (1.0 - pillow) * (-11.0)
            glaze_var = undul * 165.0
            # Subtle warm-ivory specular kiln glaze hint along upper sheen
            kiln_sheen = np.exp(-(((u - 0.35) / 0.28) ** 2)) * 5.5 + (1.0 - v) * 3.0

            tile_rgb = base_col[None, None, :] + (edge_pool + glaze_var + kiln_sheen)[:, :, None]
            alb[y0:y1, x0:x1, :] = tile_rgb
            height[y0:y1, x0:x1] = np.clip(tile_h, 0.12, 1.0)

            # Glossy ceramic roughness (G ~ 0.10..0.18), transitioning smoothly at edge
            tile_rough = 0.12 + 0.045 * (1.0 - pillow) + np.abs(undul) * 0.55 + float(rng.uniform(-0.015, 0.015))
            rough[y0:y1, x0:x1] = np.clip(tile_rough, 0.08, 0.24)
            ao[y0:y1, x0:x1] = 0.72 + 0.28 * pillow

    # Crisp subtle pale mineral highlight along grout centerlines
    grout_hi = np.array(hex_rgb("#F1F8FA"), dtype=np.float32)
    for x in xs[:-1]:
        alb[:, x, :] = alb[:, x, :] * 0.6 + grout_hi * 0.4
    for y in ys[:-1]:
        alb[y, :, :] = alb[y, :, :] * 0.6 + grout_hi * 0.4

    ao = np.minimum(ao, height_to_ao(height, sigma=4.0, strength=0.42, floor=0.52))
    albedo_im = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    normal_im = height_to_normal(height, strength=7.5)
    orm_im = pack_orm(ao, np.clip(rough, 0.08, 0.92))
    return albedo_im, normal_im, orm_im


def make_paver_plaza_set() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Generate:
      - paver_plaza_albedo.png (512x512)
      - paver_plaza_normal.png (512x512)
      - paver_plaza_orm.png (512x512)

    Fine European limestone running-bond street plaza pavers (#DFDAD4 subtle
    warm stone variation + chamfered recessed stone joints).
    """
    W, H = 512, 512
    cols, rows = 2, 4  # Large honed 256x128px sidewalk limestone/granite flagstones
    block_w = W // cols
    block_h = H // rows

    mortar_rgb = np.array(hex_rgb("#C4BEB5"), dtype=np.float32)
    base_stone = np.array(COLORS["paver"], dtype=np.float32)  # #DFDAD4

    # Seamless fine limestone surface noise & sedimentary mineral streaks
    stone_vein = periodic_fbm(H, W, seed=411, sigmas=[(22.0, 12.0, 0.45), (7.0, 5.0, 0.35), (2.2, 2.2, 0.20)])
    stone_pits = periodic_grain(H, W, seed=412, amp=0.8, sigma_x=1.2)

    alb = np.broadcast_to(mortar_rgb, (H, W, 3)).copy()
    alb += periodic_grain(H, W, seed=413, amp=4.5, sigma_x=1.0)[:, :, None]

    height = np.full((H, W), 0.18, dtype=np.float32) + periodic_grain(H, W, seed=414, amp=0.015, sigma_x=1.0)
    rough = np.full((H, W), 0.90, dtype=np.float32)
    ao = np.full((H, W), 0.65, dtype=np.float32)

    rng = np.random.default_rng(42026)
    joint_half = 1.4
    chamfer_w = 4.0

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    row_idx = (yy // block_h).astype(np.int32)
    # Subtle running-bond offset on odd rows
    x_shifted = (xx + (row_idx % 2) * (block_w * 0.5)) % W
    col_idx = (x_shifted // block_w).astype(np.int32)

    lx = x_shifted - col_idx * block_w
    ly = yy - row_idx * block_h

    dx_edge = np.minimum(lx, block_w - lx)
    dy_edge = np.minimum(ly, block_h - ly)
    edge_d = np.minimum(dx_edge, dy_edge)

    lum_shift = rng.uniform(-9.0, 8.0, size=(rows, cols, 1)).astype(np.float32)
    warm_drift = rng.uniform(-3.0, 3.2, size=(rows, cols, 1)).astype(np.float32)
    warm_vec = np.array([[[1.0, 0.42, -0.85]]], dtype=np.float32)
    block_rgb_shift = lum_shift + warm_drift * warm_vec
    block_h_off = rng.uniform(-0.04, 0.04, size=(rows, cols)).astype(np.float32)
    block_r_off = rng.uniform(-0.06, 0.06, size=(rows, cols)).astype(np.float32)

    per_px_shift = block_rgb_shift[row_idx, col_idx]
    per_px_h = block_h_off[row_idx, col_idx]
    per_px_r = block_r_off[row_idx, col_idx]

    chamfer_t = np.clip((edge_d - joint_half) / chamfer_w, 0.0, 1.0)
    bevel = chamfer_t * chamfer_t * (3.0 - 2.0 * chamfer_t)
    in_stone = edge_d >= joint_half

    stone_h = 0.28 + (0.64 + per_px_h) * bevel + (stone_vein - 0.5) * 0.06 + np.clip(stone_pits, -2.0, 0.8) * 0.012
    stone_col = (
        base_stone[None, None, :]
        + per_px_shift
        + (stone_vein[:, :, None] - 0.5) * 14.0
        + np.clip(stone_pits, -2.0, 1.2)[:, :, None] * 2.0
    )
    stone_col = stone_col * (0.94 + 0.06 * bevel[:, :, None])

    alb = np.where(in_stone[:, :, None], stone_col, alb)
    height = np.where(in_stone, np.clip(stone_h, 0.08, 1.0), height)
    stone_rough = np.clip(0.70 + per_px_r + (0.5 - stone_vein) * 0.14 + (1.0 - bevel) * 0.18, 0.54, 0.92)
    rough = np.where(in_stone, stone_rough, rough)
    ao = np.where(in_stone, 0.52 + 0.48 * bevel, ao)

    ao = np.minimum(ao, height_to_ao(height, sigma=4.5, strength=0.56, floor=0.35))
    albedo_im = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    normal_im = height_to_normal(height, strength=8.2)
    orm_im = pack_orm(ao, np.clip(rough, 0.50, 0.98))
    return albedo_im, normal_im, orm_im


def make_oak_wood_set() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Generate:
      - oak_wood_albedo.png (512x512)
      - oak_wood_normal.png (512x512)
      - oak_wood_orm.png (512x512)

    Refined Scandinavian/Parisian milled honey white-oak joinery (#BE9264..#AC7E50):
    subtle ~10% contrast fine vertical wood fibers & micro-pores, ZERO thick zebra swirls!
    """
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # Ultra-fine straight-to-gently-flowing vertical oak fibers (seamless X & Y, ZERO wild zebra swirls!)
    drift_x = periodic_grain(H, W, seed=521, amp=3.0, sigma_x=28.0, sigma_y=96.0)
    fine_grain = periodic_grain(H, W, seed=522, amp=1.0, sigma_x=1.4, sigma_y=36.0)
    mid_grain = periodic_grain(H, W, seed=523, amp=1.0, sigma_x=4.5, sigma_y=72.0)

    # Gentle quarter-sawn vertical annual fiber bands + silver medullary ray flecks
    u_wave = (xx + drift_x) / W * 2.0 * math.pi
    fiber_bands = (
        0.52 * np.sin(u_wave * 26.0)
        + 0.30 * np.sin(u_wave * 51.0 + 1.2)
        + 0.18 * np.sin(u_wave * 88.0 - 0.7)
    )
    band_t = np.clip(0.5 + 0.38 * fiber_bands + 0.22 * mid_grain, 0.0, 1.0)

    # Authentic quarter-sawn oak medullary rays (short horizontal-ish satin flecks)
    ray_raw = periodic_grain(H, W, seed=525, amp=1.0, sigma_x=11.0, sigma_y=1.8)
    medullary = np.clip((ray_raw - 1.35) / 1.6, 0.0, 1.0)

    # Distinct oak open vessel pores (slender vertical ticks)
    pores_raw = periodic_grain(H, W, seed=524, amp=1.0, sigma_x=0.80, sigma_y=10.0)
    pores = np.clip((pores_raw - 1.50) / 1.3, 0.0, 1.0)
    # Natural parquet plank tonal variation across 4 fine-joined quarter-sawn boards
    n_planks = 4
    plank_w = W // n_planks
    plank_idx = (xx // plank_w).astype(np.int32)
    lx = xx - plank_idx * plank_w
    board_shifts = np.array(
        [[4.2, 2.8, 1.5], [-4.5, -3.2, -1.8], [2.6, 1.8, 0.8], [-3.2, -2.2, -1.1]],
        dtype=np.float32,
    )

    # Richer honey quarter-sawn white-oak palette (#C29464 earlywood .. #9C6C3F latewood)
    col_early = np.array(hex_rgb("#C29464"), dtype=np.float32)
    col_late = np.array(hex_rgb("#9C6C3F"), dtype=np.float32)
    col_pore = np.array(hex_rgb("#7A522E"), dtype=np.float32)
    col_ray = np.array(hex_rgb("#D2AA7E"), dtype=np.float32)

    alb = col_early[None, None, :] * (1.0 - band_t[:, :, None]) + col_late[None, None, :] * band_t[:, :, None]
    alb = alb * (1.0 - medullary[:, :, None] * 0.24) + col_ray[None, None, :] * (medullary[:, :, None] * 0.24)
    alb += board_shifts[plank_idx]
    alb += fine_grain[:, :, None] * 4.2
    alb = alb * (1.0 - pores[:, :, None] * 0.42) + col_pore[None, None, :] * (pores[:, :, None] * 0.42)

    # Tactile wood-fiber height & satin-oiled roughness
    height = 0.65 + (1.0 - band_t) * 0.065 + medullary * 0.025 + fine_grain * 0.024 - pores * 0.18
    rough = 0.44 + band_t * 0.07 - medullary * 0.05 + pores * 0.22 + np.abs(fine_grain) * 0.022
    ao = 1.0 - pores * 0.14

    # Hairline tight joinery plank seam
    edge_x = np.minimum(lx, plank_w - lx)
    seam_t = np.clip((edge_x - 0.3) / 1.5, 0.0, 1.0)
    seam_s = seam_t * seam_t * (3.0 - 2.0 * seam_t)
    seam_col = np.array(hex_rgb("#7D5533"), dtype=np.float32)
    alb = alb * (0.72 + 0.28 * seam_s[:, :, None]) + seam_col[None, None, :] * (0.28 * (1.0 - seam_s[:, :, None]))
    height = height * (0.70 + 0.30 * seam_s)
    ao = np.minimum(ao, 0.74 + 0.26 * seam_s)

    ao = np.minimum(ao, height_to_ao(height, sigma=3.0, strength=0.28, floor=0.66))
    albedo_im = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    normal_im = height_to_normal(np.clip(height, 0.0, 1.0), strength=3.2)
    orm_im = pack_orm(np.clip(ao, 0.66, 1.0), np.clip(rough, 0.38, 0.72))
    return albedo_im, normal_im, orm_im


def make_rattan_cane_set() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Generate:
      - rattan_cane_albedo.png (512x512)
      - rattan_cane_normal.png (512x512)
      - rattan_cane_orm.png (512x512)

    Tighter, delicate fine French wicker/bistro cane webbing (#D8B788 light honey
    cane over warm medium-tan #94724B shadow pockets — subtle refined contrast,
    ZERO harsh dark leopard/giraffe spots!).
    """
    W, H = 512, 512
    cells = 16  # Tighter crisp 16x16 high-contrast French wicker basketweave
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = (xx / W) * cells
    v = (yy / H) * cells

    def wrap_dist(val: np.ndarray) -> np.ndarray:
        return ((val + 0.5) % 1.0) - 0.5

    fiber_n = periodic_grain(H, W, seed=601, amp=1.0, sigma_x=0.9, sigma_y=0.9)

    hw_orth = 0.095
    hw_diag = 0.088
    inv_s2 = 1.0 / math.sqrt(2.0)

    pi2 = 2.0 * math.pi
    strands = [
        (wrap_dist(u - 0.165), hw_orth, v, 0.66 + 0.15 * np.cos(pi2 * (v - 0.165)), np.array([3.5, 2.2, 0.0])),
        (wrap_dist(u - 0.835), hw_orth, v, 0.66 - 0.15 * np.cos(pi2 * (v - 0.165)), np.array([-2.5, -1.8, 0.5])),
        (wrap_dist(v - 0.165), hw_orth, u, 0.66 - 0.15 * np.cos(pi2 * (u - 0.165)), np.array([1.8, 0.6, -1.2])),
        (wrap_dist(v - 0.835), hw_orth, u, 0.66 + 0.15 * np.cos(pi2 * (u - 0.165)), np.array([-2.8, -2.0, -0.5])),
        (
            wrap_dist(u - v - 0.5) * inv_s2,
            hw_diag,
            (u + v) * 0.5,
            0.72 + 0.16 * np.sin(pi2 * (u + v) * 0.5),
            np.array([4.5, 3.2, 1.0]),
        ),
        (
            wrap_dist(u + v - 0.5) * inv_s2,
            hw_diag,
            (u - v) * 0.5,
            0.72 - 0.16 * np.sin(pi2 * (u - v) * 0.5),
            np.array([-1.2, 0.5, -1.8]),
        ),
    ]

    # Deep warm espresso-walnut recessed open weave pockets (#4E3925 .. #664D34) for crisp high-contrast basketweave
    pocket_deep = np.array(hex_rgb("#4E3925"), dtype=np.float32)
    pocket_rim = np.array(hex_rgb("#684E35"), dtype=np.float32)
    pocket_grad = np.clip(1.0 - np.hypot(wrap_dist(u - 0.5), wrap_dist(v - 0.5)) * 2.2, 0.0, 1.0)
    alb = pocket_rim[None, None, :] * (1.0 - pocket_grad[:, :, None] * 0.65) + pocket_deep[None, None, :] * (
        pocket_grad[:, :, None] * 0.65
    )
    alb += fiber_n[:, :, None] * 2.2

    best_h = np.full((H, W), 0.12, dtype=np.float32)
    rough = np.full((H, W), 0.88, dtype=np.float32)
    ao = np.full((H, W), 0.36, dtype=np.float32)

    cane_hi = np.array(hex_rgb("#EAD0A2"), dtype=np.float32)
    cane_mid = np.array(hex_rgb("#D8B784"), dtype=np.float32)
    cane_edge = np.array(hex_rgb("#A88456"), dtype=np.float32)

    for d_perp, hw, along, weave_z, tint in strands:
        norm_d = np.abs(d_perp) / hw
        inside = norm_d < 1.0
        cyl = np.sqrt(np.clip(1.0 - norm_d * norm_d, 0.0, 1.0))
        striation = np.sin(d_perp / hw * math.pi * 4.5) * 0.022 + np.sin(along * math.pi * 6.0) * 0.010
        strand_h = weave_z * (0.50 + 0.50 * cyl) + striation

        wins = inside & (strand_h > best_h)
        best_h = np.where(wins, strand_h, best_h)

        shade = np.clip(cyl * 0.72 + (weave_z - 0.48) * 0.50, 0.0, 1.0)
        s_col = (
            cane_edge[None, None, :] * (1.0 - shade[:, :, None])
            + (cane_mid * 0.55 + cane_hi * 0.45)[None, None, :] * shade[:, :, None]
            + tint[None, None, :]
            + (striation * 85.0 + fiber_n * 2.4)[:, :, None]
        )
        alb = np.where(wins[:, :, None], s_col, alb)
        s_rough = np.clip(0.54 - cyl * 0.10 + (1.0 - weave_z) * 0.12, 0.40, 0.68)
        rough = np.where(wins, s_rough, rough)
        s_ao = np.clip(0.72 + 0.28 * cyl * (0.76 + 0.24 * weave_z), 0.66, 1.0)
        ao = np.where(wins, s_ao, ao)

    h_smooth = periodic_gaussian_blur(np.clip(best_h, 0.0, 1.0), 0.65)
    ao = np.minimum(ao, height_to_ao(h_smooth, sigma=3.5, strength=0.46, floor=0.38))

    albedo_im = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    normal_im = height_to_normal(h_smooth, strength=6.4)
    orm_im = pack_orm(np.clip(ao, 0.36, 1.0), np.clip(rough, 0.40, 0.90))
    return albedo_im, normal_im, orm_im


def make_stucco_plaster_set() -> Tuple[Image.Image, Image.Image]:
    """
    Generate:
      - stucco_plaster_normal.png (512x512)
      - stucco_plaster_orm.png (512x512)

    Seamless organic troweled Venetian limewash micro-relief!
    """
    W, H = 512, 512
    # Sweeping anisotropic trowel arcs + mid-scale feathered limewash ridges + fine mineral sand grain
    trowel_broad = periodic_fbm(
        H, W, seed=710, sigmas=[(26.0, 15.0, 0.50), (14.0, 22.0, 0.35), (8.0, 6.0, 0.15)]
    )
    # Feathering trowel ridge edge (absolute gradient-like crest)
    trowel_ridge = np.abs(trowel_broad - 0.5) * 2.0
    trowel_mid = periodic_fbm(
        H, W, seed=711, sigmas=[(7.0, 4.5, 0.55), (3.5, 3.5, 0.45)]
    )
    sand = periodic_grain(H, W, seed=712, amp=0.045, sigma_x=1.0)

    height = np.clip(
        0.50 * trowel_broad + 0.18 * (1.0 - trowel_ridge) + 0.24 * trowel_mid + sand,
        0.0,
        1.0,
    )
    ao = height_to_ao(height, sigma=6.0, strength=0.36, floor=0.82)
    # Burnished limewash crests are slightly smoother (~0.64), chalky micro-valleys matte (~0.84)
    rough = np.clip(0.80 - 0.14 * trowel_broad + 0.08 * (1.0 - trowel_mid) + sand * 0.5, 0.60, 0.88)

    normal_im = height_to_normal(height, strength=3.4)
    orm_im = pack_orm(ao, rough)
    return normal_im, orm_im


def make_fabric_weave_set() -> Tuple[Image.Image, Image.Image]:
    """
    Generate:
      - fabric_weave_normal.png (512x512)
      - fabric_weave_orm.png (512x512)

    Ultra-fine tight linen/velvet micro-grain textile weave (6x finer frequency,
    subtle micro-amplitude <= 0.12 -> silky upholstery & tailored drapery,
    ZERO coarse waffle-biscuit grid!).
    """
    W, H = 512, 512
    # High-frequency fine micro-weave (256 threads across 512px + subtle organic linen slub & velvet nap!)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # 2px fine micro-warp/weft + 4px subtle secondary cross-thread harmonic (never looks like waffle squares!)
    micro_warp = np.cos(2.0 * math.pi * xx * 192.0 / W) * 0.35
    micro_weft = np.cos(2.0 * math.pi * yy * 192.0 / H) * 0.35
    # Subtle orthogonal woven linen fiber slubs & velvet pile nap
    slub_x = periodic_grain(H, W, seed=731, amp=0.22, sigma_x=0.9, sigma_y=10.0)
    slub_y = periodic_grain(H, W, seed=732, amp=0.22, sigma_x=10.0, sigma_y=0.9)
    velvet_nap = periodic_grain(H, W, seed=733, amp=0.26, sigma_x=1.4, sigma_y=1.4)
    soft_fold = periodic_grain(H, W, seed=734, amp=0.14, sigma_x=14.0, sigma_y=14.0)

    # Compact amplitude <= 0.12 around 0.50 -> silky fine cloth micro-relief!
    height = np.clip(
        0.50 + 0.055 * (micro_warp + micro_weft) + 0.032 * (slub_x + slub_y) + 0.038 * velvet_nap + 0.025 * soft_fold,
        0.38,
        0.62,
    )

    ao = np.clip(0.92 + 0.08 * ((height - 0.38) / 0.24), 0.90, 1.0)
    rough = np.clip(0.84 - 0.06 * ((height - 0.38) / 0.24) + velvet_nap * 0.03, 0.76, 0.90)

    # Gentle normal amplitude (max slope <= 0.12 from flat (128, 128, 255))
    normal_im = height_to_normal(height, strength=1.15)
    orm_im = pack_orm(ao, rough)
    return normal_im, orm_im


def make_velvet_plush_normal() -> Image.Image:
    """velvet_plush_normal.png (512x512): Diamond-quilted plush velvet pillow tufts + soft velvety micro-nap."""
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Periodic diamond quilting grid (8x8 diamonds across tile)
    u = xx / W * 8.0
    v = yy / H * 8.0
    d1 = np.abs(np.sin(math.pi * (u + v)))
    d2 = np.abs(np.sin(math.pi * (u - v)))
    tuft = (d1 * d2) ** 0.55
    nap = periodic_grain(H, W, seed=761, amp=0.14, sigma_x=1.4, sigma_y=1.4)
    soft_nap = periodic_grain(H, W, seed=762, amp=0.10, sigma_x=4.5, sigma_y=4.5)
    height = np.clip(0.32 + 0.48 * tuft + nap + soft_nap, 0.0, 1.0)
    return height_to_normal(height, strength=3.4)


def make_woven_cord_normal() -> Image.Image:
    """woven_cord_normal.png (512x512): Braided diagonal twisted 3-strand satin cord relief for gift bag/box handles."""
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W * 2.0 * math.pi
    v = yy / H * 2.0 * math.pi
    braid_a = np.cos(10.0 * u + 18.0 * v)
    braid_b = np.cos(10.0 * u - 18.0 * v)
    strand = np.maximum(braid_a, braid_b)
    twist = 0.5 + 0.36 * np.sign(strand) * (np.abs(strand) ** 0.68)
    fiber = periodic_grain(H, W, seed=771, amp=0.06, sigma_x=1.2, sigma_y=3.5)
    height = np.clip(twist + fiber, 0.0, 1.0)
    return height_to_normal(height, strength=5.2)


def make_wall_facade_stripes() -> Image.Image:
    """
    wall_facade_stripes.png (512x512, seamlessly tileable):
    Crisp WISH Couture rose-pink (#EE8DBE) & Warm Linen Ivory (#FAF6F2)
    canvas awning stripes with subtle woven pinstripes & cyan hairline stitch!
    """
    W, H = 512, 512
    n_stripes = 8  # Exact 64px per stripe
    stripe_w = W // n_stripes
    arr = np.zeros((H, W, 3), dtype=np.float32)

    c_rose = np.array(hex_rgb("#EE8BBD"), dtype=np.float32)
    c_ivory = np.array(COLORS["white"], dtype=np.float32)
    c_pin = np.array(hex_rgb("#FFE5F3"), dtype=np.float32)

    for i in range(n_stripes):
        x0 = i * stripe_w
        x1 = (i + 1) * stripe_w
        base = c_rose if i % 2 == 0 else c_ivory
        arr[:, x0:x1, :] = base
        arr[:, x0 : x0 + 2, :] = arr[:, x0 : x0 + 2, :] * 0.72 + c_pin * 0.28
        arr[:, x1 - 1 : x1, :] *= 0.95

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    weave = (
        np.sin(2.0 * math.pi * xx * 72.0 / W) * 1.6
        + np.sin(2.0 * math.pi * yy * 72.0 / H) * 1.6
    )
    grain = periodic_grain(H, W, seed=206, amp=2.2, sigma_x=1.0)
    arr += (weave + grain)[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


def make_wall_pink_stripes() -> Image.Image:
    """
    wall_pink_stripes.png (512x512, seamlessly tileable):
    Tactile delicate Dusty Blush (#F9E6F0 / #F2D2E1) silk-matte boutique stripe wallpaper.
    """
    W, H = 512, 512
    n_stripes = 8
    stripe_w = W // n_stripes
    arr = np.zeros((H, W, 3), dtype=np.float32)

    c0 = np.array(COLORS["pink_stripe"], dtype=np.float32)  # #F9E6F0
    c1 = np.array(COLORS["pink_blush"], dtype=np.float32)   # #F2D2E1
    silk_pin = np.array(hex_rgb("#FCF2F7"), dtype=np.float32)

    for i in range(n_stripes):
        x0 = i * stripe_w
        x1 = (i + 1) * stripe_w
        arr[:, x0:x1, :] = c0 if i % 2 == 0 else c1
        # Delicate silk pinstripe highlight at stripe join
        arr[:, x0 : x0 + 2, :] = arr[:, x0 : x0 + 2, :] * 0.70 + silk_pin * 0.30

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    silk_grain = (
        np.sin(2.0 * math.pi * xx * 128.0 / W) * 0.65
        + np.sin(2.0 * math.pi * yy * 96.0 / H) * 0.65
    )
    grain = periodic_grain(H, W, seed=105, amp=1.5, sigma_x=1.1)
    arr += (silk_grain + grain)[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


# ===========================================================================
# GROUP 2: BESPOKE CONFECTIONERY FROSTING & PASTRY MAPS
# ===========================================================================


def make_frosting_swirl_normal() -> Image.Image:
    """
    frosting_swirl_normal.png (512x512):
    Deeper buttercream pastry-comb ridges + whipped spatula swirl strokes + sugar micro-grain!
    """
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Wavy horizontal pastry-comb grooves (elongated horizontally, seamless X & Y!)
    wave_warp = periodic_grain(H, W, seed=901, amp=5.5, sigma_x=30.0, sigma_y=14.0)
    y_warped = (yy + wave_warp) / H * 2.0 * math.pi

    # Deeper sculpted buttercream comb ridges (rounded crests + distinct trough valleys)
    comb_primary = np.sin(y_warped * 16.0)
    comb_crest = np.sign(comb_primary) * (np.abs(comb_primary) ** 0.72)
    spatula_bands = (
        0.58 * comb_crest
        + 0.28 * np.sin(y_warped * 31.0 + 1.1)
        + 0.14 * np.sin(y_warped * 54.0 - 0.5)
    )
    # Anisotropic horizontal buttercream drag streaks
    streaks = periodic_grain(H, W, seed=902, amp=0.36, sigma_x=24.0, sigma_y=2.0)
    # Fine whipped buttercream / icing sugar micro-grain + subtle air bubbles
    sugar = periodic_grain(H, W, seed=903, amp=0.16, sigma_x=1.1, sigma_y=1.1)
    # Soft hand-smoothed palette-knife undulations
    broad = periodic_grain(H, W, seed=904, amp=0.28, sigma_x=32.0, sigma_y=18.0)

    height = 0.5 + 0.22 * spatula_bands + 0.22 * streaks + 0.13 * broad + 0.09 * sugar
    height = np.clip(height, 0.0, 1.0)
    return height_to_normal(height, strength=5.8)


def make_biscuit_crumb_normal() -> Image.Image:
    """
    biscuit_crumb_normal.png (512x512):
    Granular baked speculoos / graham cookie crumb & aerated sponge micro-relief!
    """
    W, H = 512, 512
    coarse = periodic_fbm(H, W, seed=951, sigmas=[(10.0, 10.0, 0.45), (4.5, 4.5, 0.35), (1.8, 1.8, 0.20)])
    granules = periodic_grain(H, W, seed=952, amp=0.22, sigma_x=1.4, sigma_y=1.4)
    pores_raw = periodic_grain(H, W, seed=953, amp=1.0, sigma_x=1.1, sigma_y=1.1)
    pores = np.clip((pores_raw - 1.1) / 1.5, 0.0, 1.0)
    height = np.clip(0.55 * coarse + 0.28 + granules - 0.26 * pores, 0.0, 1.0)
    return height_to_normal(height, strength=5.2)


def make_cake_melon_tex() -> Image.Image:
    """
    cake_melon_tex.png (1024x512, UV dome wrap: V=0 top crown, V=1 bottom rim, U=0.5 front center):
    Matches `melon-cheesecake-18cm.jpg`:
      - Smooth airbrush emerald-mint #45CEA0 top fading smoothly into #A3EBD0 -> #EFFBF5 bottom
      - Soft turquoise watercolor ray splash & crisp painted yellow/cyan watercolor stars
      - Delicate horizontal buttercream spatula texture + fine airbrush speckles!
    """
    W, H = 1024, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W          # [0..1), 0.5 = front center facing showcase camera
    v = yy / (H - 1.0)  # 0.0 = top crown, 1.0 = bottom rim

    # Smooth organic airbrush gradient perturbation (seamless horizontally!)
    air_noise = periodic_fbm(H, W, seed=1101, sigmas=[(36.0, 22.0, 0.6), (14.0, 10.0, 0.4)])
    v_eff = np.clip(v + (air_noise - 0.5) * 0.085, 0.0, 1.0)

    # Extra pale creamy face highlight right at front center (U~0.5, V~0.50..0.85) matching photo
    du_front = np.abs(((u - 0.5 + 0.5) % 1.0) - 0.5)
    face_glow = np.exp(-((du_front / 0.15) ** 2)) * np.exp(-(((v - 0.64) / 0.28) ** 2))

    c_crown = np.array(hex_rgb("#34C495"), dtype=np.float32)
    c_top = np.array(hex_rgb("#45CEA0"), dtype=np.float32)
    c_mid = np.array(hex_rgb("#A3EBD0"), dtype=np.float32)
    c_bot = np.array(hex_rgb("#EFFBF5"), dtype=np.float32)

    # Piece-wise smooth vertical airbrush blend
    rgb = np.zeros((H, W, 3), dtype=np.float32)
    t1 = np.clip(v_eff / 0.22, 0.0, 1.0)
    t2 = np.clip((v_eff - 0.22) / 0.36, 0.0, 1.0)
    t3 = np.clip((v_eff - 0.58) / 0.42, 0.0, 1.0)

    col_01 = c_crown[None, None, :] * (1.0 - t1[:, :, None]) + c_top[None, None, :] * t1[:, :, None]
    col_12 = col_01 * (1.0 - t2[:, :, None]) + c_mid[None, None, :] * t2[:, :, None]
    rgb = col_12 * (1.0 - t3[:, :, None]) + c_bot[None, None, :] * t3[:, :, None]

    # Blend subtle lighter mint-ivory across front face belly so 3D eyes/mustache pop cleanly
    rgb = rgb * (1.0 - face_glow[:, :, None] * 0.32) + c_bot[None, None, :] * (face_glow[:, :, None] * 0.32)

    # Soft buttercream spatula smoothing texture
    spatula = periodic_grain(H, W, seed=1102, amp=2.4, sigma_x=28.0, sigma_y=2.8)
    sugar = periodic_grain(H, W, seed=1103, amp=1.6, sigma_x=1.4, sigma_y=1.4)
    rgb += (spatula + sugar)[:, :, None]

    rng = np.random.default_rng(1104)

    # Dreamy pale-cyan geometric star-ray airbrush wash on right cheek (signature from melon-cheesecake-18cm.jpg!)
    paint_watercolor_star(
        rgb, W * 0.65, H * 0.68, 92.0, hex_rgb("#54D5F0"),
        opacity=0.38, points=5, rot_deg=-72.0, inner_ratio=0.38, blur_radius=7.0, aspect_x=1.25, edge_darken=0.08, rng=rng,
    )
    # Soft pale aqua wash on back-left for 360-degree harmony
    paint_watercolor_star(
        rgb, W * 0.22, H * 0.58, 76.0, hex_rgb("#5DD9F2"),
        opacity=0.30, points=5, rot_deg=-105.0, inner_ratio=0.40, blur_radius=6.5, aspect_x=1.25, edge_darken=0.08, rng=rng,
    )

    # Crisp painted yellow & cyan watercolor stars (matching photo layout; keeping U=0.43..0.57 V=0.42..0.70 clean for 3D face!)
    # Aspect compensation: on dome UV (2:1 image), near mid-latitude aspect_x ~ 1.15 keeps stars looking round!
    star_specs = [
        # Front showcase view (U ~ 0.32..0.68)
        (0.39, 0.37, 24.0, hex_rgb("#DDE336"), 0.88, -76.0),   # upper-left yellow star (exact photo match!)
        (0.60, 0.39, 20.0, hex_rgb("#E8E642"), 0.85, -104.0),  # upper-right yellow star
        (0.35, 0.72, 18.0, hex_rgb("#2DC0E8"), 0.86, -86.0),   # lower-left cyan star
        (0.50, 0.88, 28.0, hex_rgb("#F2E852"), 0.80, -90.0),   # bottom center yellow star
        (0.68, 0.78, 22.0, hex_rgb("#E2DF3C"), 0.85, -82.0),   # lower-right yellow star
        (0.64, 0.56, 15.0, hex_rgb("#35CCF0"), 0.82, -98.0),   # right cheek cyan sparkle
        # Side & rear wrap (seamless 360 deg!)
        (0.14, 0.44, 24.0, hex_rgb("#ECE648"), 0.84, -84.0),
        (0.25, 0.68, 20.0, hex_rgb("#32C5EB"), 0.82, -100.0),
        (0.05, 0.74, 22.0, hex_rgb("#E5E240"), 0.82, -72.0),
        (0.79, 0.48, 25.0, hex_rgb("#38CAF0"), 0.84, -92.0),
        (0.89, 0.66, 23.0, hex_rgb("#EDE84B"), 0.84, -78.0),
        (0.96, 0.38, 17.0, hex_rgb("#3CD0F2"), 0.80, -108.0),
    ]
    for su, sv, sr, scol, op, rot in star_specs:
        # Gently widen aspect near crown (small v) to offset polar squeeze on dome UV
        ax = 1.10 + (1.0 - sv) * 0.45
        paint_watercolor_star(
            rgb, W * su, H * sv, sr, scol,
            opacity=op, points=5, rot_deg=rot, inner_ratio=0.42, blur_radius=1.8, aspect_x=ax, edge_darken=0.14, rng=rng,
        )

    # Delicate buttercream airbrush speckle mist (tiny mint/yellow/cyan edible dust)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")
    d = ImageDraw.Draw(im)
    speck_cols = [hex_rgb("#35BE94"), hex_rgb("#F2EA60"), hex_rgb("#48D2F0"), hex_rgb("#FFFFFF")]
    for _ in range(420):
        sx = float(rng.uniform(0, W))
        sy = float(rng.uniform(H * 0.08, H * 0.96))
        rad = float(rng.uniform(0.6, 1.8))
        scol = speck_cols[int(rng.integers(0, len(speck_cols)))]
        d.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=scol)
    return im


def make_cake_banoffee_tex() -> Image.Image:
    """
    cake_banoffee_tex.png (1024x512, UV dome wrap: V=0 top crown, V=1 bottom rim, U=0.5 front center):
    Matches `signature-banoffee-20cm.jpg`:
      - Creamy ivory buttercream #F8F4EE
      - Brushed pastel rainbow watercolor star splashes (yellow #F7EB6A, rose #EB338D,
        cyan #00D4ED, lilac #B27CF5, mint #38CE8C) around dome belly + fine confetti airbrush mist!
    """
    W, H = 1024, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = yy / (H - 1.0)

    c_top = np.array(hex_rgb("#F8F4EE"), dtype=np.float32)
    c_bot = np.array(hex_rgb("#F2ECE3"), dtype=np.float32)
    rgb = c_top[None, None, :] * (1.0 - v[:, :, None] * 0.5) + c_bot[None, None, :] * (v[:, :, None] * 0.5)

    # Authentic buttercream spatula drag & fine whipped cream texture
    spatula = periodic_grain(H, W, seed=1201, amp=2.2, sigma_x=26.0, sigma_y=2.6)
    cream_var = periodic_grain(H, W, seed=1202, amp=1.8, sigma_x=14.0, sigma_y=10.0)
    rgb += (spatula + cream_var)[:, :, None]

    rng = np.random.default_rng(1203)

    # Signature rainbow watercolor star clusters matching `signature-banoffee-20cm.jpg`!
    # Keep front center (U=0.43..0.57, V=0.35..0.62) clean creamy ivory for 3D eyes & mustache!
    stars = [
        # Crown-left yellow + rose pair (exact photo match!)
        (0.42, 0.21, 24.0, hex_rgb("#F5D842"), 0.86, -84.0),
        (0.46, 0.17, 19.0, hex_rgb("#EB338D"), 0.78, -100.0),
        # Upper-right temple lilac + cyan + mint + rose cluster (exact photo match!)
        (0.58, 0.28, 34.0, hex_rgb("#9E74EB"), 0.80, -72.0),
        (0.63, 0.35, 19.0, hex_rgb("#00C8E8"), 0.84, -95.0),
        (0.62, 0.43, 14.0, hex_rgb("#2EC984"), 0.85, -80.0),
        (0.66, 0.41, 16.0, hex_rgb("#EB338D"), 0.80, -108.0),
        # Lower-left large vibrant cyan star + rose & mint companions (exact photo match!)
        (0.35, 0.69, 40.0, hex_rgb("#18BCE8"), 0.84, -88.0),
        (0.31, 0.64, 17.0, hex_rgb("#EB338D"), 0.88, -74.0),
        (0.30, 0.53, 15.0, hex_rgb("#28C87A"), 0.85, -102.0),
        (0.38, 0.46, 11.0, hex_rgb("#B27CF5"), 0.78, -90.0),
        # Lower-right large sunshine yellow star + small accents (exact photo match!)
        (0.66, 0.65, 42.0, hex_rgb("#F0CE36"), 0.88, -94.0),
        (0.71, 0.66, 14.0, hex_rgb("#28C87A"), 0.84, -78.0),
        # Tiny belly yellow & rose sparkles
        (0.46, 0.69, 13.0, hex_rgb("#F4D444"), 0.88, -82.0),
        (0.40, 0.84, 14.0, hex_rgb("#F0529C"), 0.80, -96.0),
        # Side & rear 360-deg rainbow star splashes (seamless across U=0/1!)
        (0.18, 0.42, 34.0, hex_rgb("#F4D642"), 0.84, -76.0),
        (0.22, 0.60, 22.0, hex_rgb("#B27CF5"), 0.80, -102.0),
        (0.12, 0.68, 28.0, hex_rgb("#EB338D"), 0.80, -84.0),
        (0.05, 0.46, 30.0, hex_rgb("#00D4ED"), 0.82, -92.0),
        (0.80, 0.50, 36.0, hex_rgb("#B27CF5"), 0.82, -80.0),
        (0.86, 0.70, 28.0, hex_rgb("#00D4ED"), 0.84, -104.0),
        (0.92, 0.44, 24.0, hex_rgb("#EB338D"), 0.82, -74.0),
        (0.75, 0.30, 22.0, hex_rgb("#F7EB6A"), 0.84, -90.0),
        (0.97, 0.66, 26.0, hex_rgb("#F5D844"), 0.84, -86.0),
    ]
    for su, sv, sr, scol, op, rot in stars:
        ax = 1.08 + (1.0 - sv) * 0.48
        paint_watercolor_star(
            rgb, W * su, H * sv, sr, scol,
            opacity=op, points=5, rot_deg=rot, inner_ratio=0.41, blur_radius=2.0, aspect_x=ax, edge_darken=0.18, rng=rng,
        )

    # Delicate edible rainbow airbrush speckle dusting (seen across white frosting in photo!)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")
    d = ImageDraw.Draw(im)
    dust_cols = [
        hex_rgb("#EB338D"),
        hex_rgb("#00D4ED"),
        hex_rgb("#F0CE36"),
        hex_rgb("#B27CF5"),
        hex_rgb("#42CE8C"),
    ]
    for _ in range(560):
        sx = float(rng.uniform(0, W))
        sy = float(rng.uniform(H * 0.10, H * 0.96))
        rad = float(rng.uniform(0.6, 1.7))
        d.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=dust_cols[int(rng.integers(0, len(dust_cols)))])
    return im


def make_cake_tux_tex() -> Image.Image:
    """
    cake_tux_tex.png (512x256, UV dome wrap):
    Matches `banoffee-tux-cat-10cm.jpg`:
      - Velvety rich dark cocoa frosting #221F20 with subtle cocoa spatula grain
      - Subtle starry speckles & cute pink/yellow miniature star accents!
    """
    W, H = 512, 256
    c_base = np.array(hex_rgb("#221F20"), dtype=np.float32)
    rgb = np.broadcast_to(c_base, (H, W, 3)).copy()

    # Soft dark cocoa velvet buttercream texture (keeps form readable under PBR lights!)
    spatula = periodic_grain(H, W, seed=1301, amp=3.2, sigma_x=16.0, sigma_y=2.2)
    velvet = periodic_grain(H, W, seed=1302, amp=2.2, sigma_x=1.4, sigma_y=1.4)
    rgb += (spatula + velvet)[:, :, None]

    rng = np.random.default_rng(1303)

    # Miniature pink & yellow star accents (exact photo inspiration: pink stars on upper cheeks!)
    stars = [
        (0.39, 0.36, 12.0, hex_rgb("#E8448C"), 0.90, -82.0),   # upper-left pink mini star
        (0.57, 0.25, 11.0, hex_rgb("#EB4A92"), 0.90, -100.0),  # upper-right temple pink star
        (0.63, 0.56, 10.0, hex_rgb("#F7EB6A"), 0.88, -76.0),   # right cheek yellow mini star
        (0.35, 0.66, 9.5, hex_rgb("#F7EB6A"), 0.86, -94.0),    # lower-left yellow mini star
        (0.22, 0.44, 12.0, hex_rgb("#F0549E"), 0.86, -86.0),
        (0.11, 0.64, 10.5, hex_rgb("#F7EB6A"), 0.84, -72.0),
        (0.76, 0.42, 12.5, hex_rgb("#F0549E"), 0.86, -98.0),
        (0.88, 0.62, 11.0, hex_rgb("#F7EB6A"), 0.84, -84.0),
        (0.95, 0.34, 9.0, hex_rgb("#68DCF0"), 0.78, -90.0),
        (0.04, 0.38, 9.5, hex_rgb("#EB4A92"), 0.82, -106.0),
    ]
    for su, sv, sr, scol, op, rot in stars:
        ax = 1.10 + (1.0 - sv) * 0.42
        paint_watercolor_star(
            rgb, W * su, H * sv, sr, scol,
            opacity=op, points=5, rot_deg=rot, inner_ratio=0.42, blur_radius=1.2, aspect_x=ax, edge_darken=0.10, rng=rng,
        )

    # Subtle starry edible shimmer speckles on dark cocoa velvet (softly blended, never noisy!)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    speck_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(speck_layer)
    specks = [hex_rgba("#F48EC4", 135), hex_rgba("#F7EB6A", 125), hex_rgba("#8CE8F7", 110), hex_rgba("#EAE0D8", 95)]
    for _ in range(125):
        sx = float(rng.uniform(0, W))
        sy = float(rng.uniform(H * 0.10, H * 0.92))
        rad = float(rng.uniform(0.5, 1.1))
        ds.ellipse([sx - rad, sy - rad, sx + rad, sy + rad], fill=specks[int(rng.integers(0, len(specks)))])
    return Image.alpha_composite(im, speck_layer).convert("RGB")


def make_cake_mewi_tex() -> Image.Image:
    """
    cake_mewi_tex.png (512x256, UV dome wrap):
    Matches `mewi-cheesecake-12cm.jpg`:
      - Soft ivory cream #F8F5F0
      - Coral-blush #F48EC4 / #E98090 watercolor star brush marks & gentle pink cheek glow!
    """
    W, H = 512, 256
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W
    v = yy / (H - 1.0)

    c_ivory = np.array(hex_rgb("#F8F5F0"), dtype=np.float32)
    rgb = np.broadcast_to(c_ivory, (H, W, 3)).copy()

    # Soft whipped buttercream texture
    spatula = periodic_grain(H, W, seed=1401, amp=2.0, sigma_x=16.0, sigma_y=2.2)
    rgb += spatula[:, :, None]

    # Gentle airbrushed pink cheek glow on left & right cheeks + faint baby-blue chin whisper
    blush_col = np.array(hex_rgb("#F6BCD8"), dtype=np.float32)
    chin_blue = np.array(hex_rgb("#D8EEF8"), dtype=np.float32)

    du_l = ((u - 0.37 + 0.5) % 1.0) - 0.5
    du_r = ((u - 0.63 + 0.5) % 1.0) - 0.5
    du_c = ((u - 0.50 + 0.5) % 1.0) - 0.5
    cheek_l = np.exp(-((du_l / 0.075) ** 2 + ((v - 0.56) / 0.16) ** 2))
    cheek_r = np.exp(-((du_r / 0.075) ** 2 + ((v - 0.52) / 0.16) ** 2))
    chin_w = np.exp(-((du_c / 0.10) ** 2 + ((v - 0.72) / 0.14) ** 2))

    cheek_m = np.clip((cheek_l + cheek_r) * 0.42, 0.0, 0.50)
    rgb = rgb * (1.0 - cheek_m[:, :, None]) + blush_col[None, None, :] * cheek_m[:, :, None]
    rgb = rgb * (1.0 - chin_w[:, :, None] * 0.28) + chin_blue[None, None, :] * (chin_w[:, :, None] * 0.28)

    rng = np.random.default_rng(1402)

    # Bold coral-blush watercolor star brush marks on sides + delicate pink/cyan mini accents (exact photo match!)
    stars = [
        (0.64, 0.46, 26.0, hex_rgb("#EC7D94"), 0.78, -78.0),   # right cheek coral-blush star!
        (0.35, 0.64, 24.0, hex_rgb("#F082A2"), 0.76, -102.0),  # left cheek coral-blush star!
        (0.53, 0.15, 9.0, hex_rgb("#58C6EC"), 0.82, -90.0),    # tiny crown sky-blue star
        (0.47, 0.80, 10.0, hex_rgb("#DC3C76"), 0.86, -84.0),   # tiny berry star below chin
        # Sides & back wrap
        (0.20, 0.44, 24.0, hex_rgb("#F48EC4"), 0.72, -88.0),
        (0.08, 0.64, 18.0, hex_rgb("#EC7D94"), 0.74, -74.0),
        (0.79, 0.62, 22.0, hex_rgb("#F48EC4"), 0.74, -96.0),
        (0.90, 0.42, 20.0, hex_rgb("#EC7D94"), 0.72, -82.0),
        (0.96, 0.70, 12.0, hex_rgb("#74CCF0"), 0.74, -104.0),
        (0.26, 0.76, 11.0, hex_rgb("#74CCF0"), 0.72, -90.0),
    ]
    for su, sv, sr, scol, op, rot in stars:
        ax = 1.08 + (1.0 - sv) * 0.42
        paint_watercolor_star(
            rgb, W * su, H * sv, sr, scol,
            opacity=op, points=5, rot_deg=rot, inner_ratio=0.41, blur_radius=2.0, aspect_x=ax, edge_darken=0.16, rng=rng,
        )

    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


def make_pastry_crust_set() -> Tuple[Image.Image, Image.Image, Image.Image]:
    """
    Generate:
      - pastry_crust_albedo.png (512x512)
      - pastry_crust_normal.png (512x512)
      - pastry_crust_orm.png (512x512)

    Golden-brown layered laminated butter-pastry crust (#DF9A47 -> #B0631E)
    with crisp flaky ridges matching `egg-tart-plate.jpg`, `tart.jpg` & `cinnamon-roll.jpg`!
    """
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # Organic wavy warp for laminated puff-pastry layers
    warp_y = periodic_fbm(H, W, seed=1501, sigmas=[(24.0, 14.0, 0.6), (9.0, 6.0, 0.4)])
    warp_x = periodic_grain(H, W, seed=1502, amp=8.0, sigma_x=18.0, sigma_y=12.0)

    # Overlapping flaky laminated dough ridges (sawtooth-like crisp folded puff pastry strata)
    phase = (yy / H * 18.0 + warp_y * 2.8 + np.sin(2.0 * math.pi * (xx + warp_x) / W * 2.0) * 0.55)
    saw = phase % 1.0
    # Crisp raised flake edge followed by recessed laminated shadow valley
    flake_ridge = np.where(saw < 0.76, (saw / 0.76) ** 0.75, ((1.0 - saw) / 0.24) ** 1.4)

    # Secondary fine flaky blisters & crisp baked bubbles
    blister = periodic_fbm(H, W, seed=1503, sigmas=[(10.0, 5.0, 0.5), (3.8, 2.5, 0.35), (1.4, 1.2, 0.15)])
    crumb = periodic_grain(H, W, seed=1504, amp=0.055, sigma_x=1.2)

    height = np.clip(0.54 * flake_ridge + 0.34 * blister + 0.12 + crumb, 0.0, 1.0)

    # Rich baked butter-pastry gradient:
    # Pale buttery dough inside valleys (#EBC074) -> golden crust (#DF9A47) -> caramelized crisp crests (#B0631E) -> toasted tips (#884210)
    c_butter = np.array(hex_rgb("#ECC278"), dtype=np.float32)
    c_gold = np.array(hex_rgb("#DF9A47"), dtype=np.float32)
    c_amber = np.array(hex_rgb("#B0631E"), dtype=np.float32)
    c_toast = np.array(hex_rgb("#864112"), dtype=np.float32)

    # Toasting intensifies on raised flake crests & protruding blister ridges!
    bake_heat = np.clip(height * 0.72 + blister * 0.42 - 0.14, 0.0, 1.0)
    t1 = np.clip(bake_heat / 0.40, 0.0, 1.0)
    t2 = np.clip((bake_heat - 0.40) / 0.38, 0.0, 1.0)
    t3 = np.clip((bake_heat - 0.78) / 0.22, 0.0, 1.0)

    alb = c_butter[None, None, :] * (1.0 - t1[:, :, None]) + c_gold[None, None, :] * t1[:, :, None]
    alb = alb * (1.0 - t2[:, :, None]) + c_amber[None, None, :] * t2[:, :, None]
    alb = alb * (1.0 - t3[:, :, None]) + c_toast[None, None, :] * t3[:, :, None]
    alb += crumb[:, :, None] * 65.0

    ao = height_to_ao(height, sigma=4.0, strength=0.48, floor=0.66)
    # Egg-washed buttery golden ridges are semi-glossy (~0.38..0.48), recessed dry flaky valleys matte (~0.66..0.76)
    rough = np.clip(0.72 - 0.30 * flake_ridge - 0.08 * blister + crumb * 0.5, 0.36, 0.78)

    albedo_im = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8), mode="RGB")
    normal_im = height_to_normal(height, strength=6.4)
    orm_im = pack_orm(ao, rough)
    return albedo_im, normal_im, orm_im


def make_egg_tart_custard() -> Image.Image:
    """
    egg_tart_custard.png (512x512):
    Rich golden baked egg custard #F4C244 with authentic caramelized dark brown
    blister spots matching `egg-tart-plate.jpg`!
    Designed to wrap cleanly AND look authentic on radial cylinder caps or domes.
    """
    W, H = 512, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W
    v = yy / H

    # Silky baked egg custard base with gentle organic golden warmth
    custard_wave = periodic_fbm(H, W, seed=1601, sigmas=[(34.0, 34.0, 0.55), (14.0, 14.0, 0.30), (4.5, 4.5, 0.15)])
    c_pale = np.array(hex_rgb("#FAE078"), dtype=np.float32)
    c_gold = np.array(hex_rgb("#F4C244"), dtype=np.float32)
    c_deep = np.array(hex_rgb("#E39D22"), dtype=np.float32)

    t_low = np.clip(custard_wave * 1.4, 0.0, 1.0)
    t_hi = np.clip((custard_wave - 0.55) / 0.45, 0.0, 1.0)
    rgb = c_pale[None, None, :] * (1.0 - t_low[:, :, None]) + c_gold[None, None, :] * t_low[:, :, None]
    rgb = rgb * (1.0 - t_hi[:, :, None]) + c_deep[None, None, :] * t_hi[:, :, None]

    # Radial warmth gentle boost (richer caramelized cluster near center of custard disc, smooth at edges!)
    r_center = np.hypot(u - 0.5, v - 0.5) * 2.0
    center_warm = np.clip(1.0 - r_center * 0.72, 0.25, 1.0)

    # Multi-scale organic blister field + domain-warped authentic caramelized Maillard spots
    blister_field = periodic_fbm(H, W, seed=1602, sigmas=[(14.0, 14.0, 0.48), (5.5, 5.5, 0.34), (2.2, 2.2, 0.18)])
    warp_dx = periodic_grain(H, W, seed=1605, amp=7.5, sigma_x=9.0, sigma_y=9.0)
    warp_dy = periodic_grain(H, W, seed=1606, amp=7.5, sigma_x=9.0, sigma_y=9.0)
    spot_map = np.zeros((H, W), dtype=np.float32)

    rng = np.random.default_rng(1603)
    # Place ~30 organic caramelized blister spots (clusters near center + scattered outward toroidally!)
    n_spots = 30
    for i in range(n_spots):
        if i < 18:
            # Concentrated appetizing cluster in center-mid custard region (like egg-tart-plate.jpg!)
            ang = float(rng.uniform(0.0, 2.0 * math.pi))
            rad_p = float(rng.uniform(0.03, 0.32))
            sx = (0.5 + rad_p * math.cos(ang)) * W
            sy = (0.5 + rad_p * math.sin(ang)) * H
            rx = float(rng.uniform(13.0, 34.0))
            ry = float(rng.uniform(10.0, 26.0))
            intensity = float(rng.uniform(0.76, 1.15))
        else:
            # Secondary smaller toasted spots toward outer custard so dome UV & edge look rich too
            sx = float(rng.uniform(0.0, W))
            sy = float(rng.uniform(0.0, H))
            rx = float(rng.uniform(9.0, 21.0))
            ry = float(rng.uniform(8.0, 17.0))
            intensity = float(rng.uniform(0.55, 0.90))

        rot = float(rng.uniform(0.0, math.pi))
        cr, sr = math.cos(rot), math.sin(rot)
        # Domain-warped toroidal distance so every Maillard blister has crisp organic craggy edges!
        dx = ((xx + warp_dx - sx + W * 0.5) % W) - W * 0.5
        dy = ((yy + warp_dy - sy + H * 0.5) % H) - H * 0.5
        ex = (dx * cr + dy * sr) / rx
        ey = (-dx * sr + dy * cr) / ry
        d2 = ex * ex + ey * ey
        blob = np.exp(-d2 * 1.45) * intensity
        spot_map = np.maximum(spot_map, blob)

    # Modulate spot edges with organic noise so blisters look organically baked, never circular stamps!
    organic_blister = np.clip(spot_map * (0.65 + 0.72 * blister_field) + np.clip(blister_field - 0.72, 0.0, 1.0) * center_warm * 1.25, 0.0, 1.0)

    # Color ramp: Custard Gold -> Caramel Amber (#C56414) -> Rich Roasted Brown (#732D0A) -> Dark Blister Core (#341305)
    c_amber = np.array(hex_rgb("#C96816"), dtype=np.float32)
    c_brown = np.array(hex_rgb("#742E0B"), dtype=np.float32)
    c_char = np.array(hex_rgb("#351305"), dtype=np.float32)

    m1 = np.clip((organic_blister - 0.14) / 0.28, 0.0, 1.0)
    m2 = np.clip((organic_blister - 0.38) / 0.28, 0.0, 1.0)
    m3 = np.clip((organic_blister - 0.64) / 0.28, 0.0, 1.0)

    rgb = rgb * (1.0 - m1[:, :, None]) + c_amber[None, None, :] * m1[:, :, None]
    rgb = rgb * (1.0 - m2[:, :, None]) + c_brown[None, None, :] * m2[:, :, None]
    rgb = rgb * (1.0 - m3[:, :, None]) + c_char[None, None, :] * m3[:, :, None]

    # Subtle glossy egg-custard micro-speckle sheen
    rgb += periodic_grain(H, W, seed=1604, amp=2.2, sigma_x=1.4)[:, :, None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


# ===========================================================================
# GROUP 3: CRISP GRAPHIC SIGNAGE, PACKAGING, POSTERS & TRANSPARENT RGBA NEON
# ===========================================================================


def make_sign_main_fascia() -> Image.Image:
    """
    sign_main_fascia.png (1600x320):
    Warm ivory porcelain panel (#FAF6F2), delicate double-lined champagne gold &
    WISH Rose border, cropped crisp wish-logo.png, sharp legible
    'Make a Wish. Take a Bite.' + 'EST. 2026 • PHAN HUY ICH, GO VAP' in #B81968/#007A8C.
    """
    W, H = 1600, 320
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#FAF6F2"))
    d = ImageDraw.Draw(im)

    # Delicate double-lined champagne gold + WISH Rose architectural molding frame
    pad_outer = 10 * S
    d.rectangle(
        [pad_outer, pad_outer, W * S - pad_outer, H * S - pad_outer],
        outline=COLORS["pink_rose_arch"],
        width=8 * S,
    )
    pad_gold = 22 * S
    d.rectangle(
        [pad_gold, pad_gold, W * S - pad_gold, H * S - pad_gold],
        outline=COLORS["gold_line"],
        width=3 * S,
    )
    pad_inner = 31 * S
    d.rectangle(
        [pad_inner, pad_inner, W * S - pad_inner, H * S - pad_inner],
        outline=COLORS["pink_blush"],
        width=2 * S,
    )

    # Corner boutique gold & rose starburst medallions
    for cx, cy in [
        (pad_gold, pad_gold),
        (W * S - pad_gold, pad_gold),
        (pad_gold, H * S - pad_gold),
        (W * S - pad_gold, H * S - pad_gold),
    ]:
        draw_star(d, cx, cy, 11 * S, fill=COLORS["pink_deep"], points=4, inner_ratio=0.38)
        draw_star(d, cx, cy, 5 * S, fill=COLORS["gold"], points=4, inner_ratio=0.38)

    # Authentic tightly cropped wish-logo.png
    logo = load_wish_logo()
    logo_h = int(176 * S)
    logo_w = int(round(logo.width * (logo_h / logo.height)))
    logo_resized = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)

    f_slogan = load_display_font(76 * S)
    f_sub = load_sans_font(23 * S, weight="Bold")
    slogan_text = "Make a Wish. Take a Bite."
    sub_text = "EST. 2026  •  PHAN HUY ICH, GO VAP"
    sub_tracking = 3.2 * S

    sw, _, _, _ = text_size(f_slogan, slogan_text)
    sub_adv = sum(f_sub.getlength(c) for c in sub_text) + sub_tracking * (len(sub_text) - 1)
    text_block_w = max(sw, sub_adv)

    divider_gap = 66 * S
    total_lockup_w = logo_w + divider_gap + text_block_w
    left_x = (W * S - total_lockup_w) / 2.0

    logo_x = int(round(left_x))
    logo_y = int(round((H * S - logo_h) / 2.0 - 2 * S))
    im.alpha_composite(logo_resized, (logo_x, logo_y))

    # Champagne gold divider rule + aqua/yellow star medallion
    div_x = left_x + logo_w + divider_gap / 2.0
    d.line([(div_x, 74 * S), (div_x, H * S - 74 * S)], fill=COLORS["gold_line"], width=3 * S)
    draw_star(
        d, div_x, H * S / 2.0, 15 * S,
        fill=COLORS["cyan"], outline=COLORS["white"], outline_w=2 * S, points=5, rot_deg=-90,
    )
    draw_star(d, div_x, H * S / 2.0, 7 * S, fill=COLORS["yellow"], points=5, rot_deg=-90)

    # Sharp legible headline in calibrated WISH Rose/Deep (#DF428E / #B81968) + #007A8C subtitle
    text_cx = left_x + logo_w + divider_gap + text_block_w / 2.0
    slogan_cy = H * S * 0.42
    sub_cy = H * S * 0.72

    draw_text_centered(
        d, text_cx + 3 * S, slogan_cy + 3 * S, slogan_text, f_slogan,
        COLORS["pink_blush"], stroke_width=2 * S, stroke_fill=COLORS["pink_blush"],
    )
    draw_text_centered(
        d, text_cx, slogan_cy, slogan_text, f_slogan,
        COLORS["pink_deep"], stroke_width=2 * S, stroke_fill=COLORS["pink_deep"],
    )
    draw_text_centered(d, text_cx, sub_cy, sub_text, f_sub, COLORS["cyan_deep"], tracking=sub_tracking)

    # Flanking champagne gold, aqua, & rose star accents
    flank_stars = [
        (98 * S, 118 * S, 19 * S, COLORS["yellow"], COLORS["gold_line"], 5, -12),
        (136 * S, 212 * S, 13 * S, COLORS["cyan"], COLORS["cyan_deep"], 4, 0),
        (78 * S, 224 * S, 9 * S, COLORS["pink_soft"], None, 5, 18),
        (W * S - 98 * S, 122 * S, 19 * S, COLORS["cyan"], COLORS["cyan_deep"], 5, 14),
        (W * S - 136 * S, 214 * S, 14 * S, COLORS["yellow"], COLORS["gold_line"], 4, 0),
        (W * S - 78 * S, 222 * S, 9 * S, COLORS["pink_rose_arch"], None, 5, -18),
    ]
    for sx, sy, sr, col, out_c, pts, rot in flank_stars:
        draw_star(
            d, sx, sy, sr, fill=col, outline=out_c,
            outline_w=2 * S if out_c else 0, points=pts, rot_deg=-90 + rot,
        )

    out = im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    # Ultra-subtle porcelain satin micro-grain so ivory panel feels physical
    arr = np.array(out, dtype=np.float32)
    arr += periodic_grain(H, W, seed=1701, amp=1.0, sigma_x=1.4)[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


def make_sign_neon_slogan() -> Image.Image:
    """
    sign_neon_slogan.png (1024x320 — 32-BIT RGBA TRANSPARENT BACKGROUND!!):
    Crisp, high-contrast saturated hot-pink neon script ('Make a Wish. Take a Bite.')
    in #E6197F / #FF2E9B with subtle deep-berry #9D0E54 edge outline + soft rose
    halo + bold cyan/yellow neon stars floating cleanly on RGBA alpha=0 background
    (NEVER pale white letters that vanish on light pink striped walls!).
    """
    W, H = 1024, 320

    pre_rgb = np.zeros((H, W, 3), dtype=np.float32)
    alpha_acc = np.zeros((H, W), dtype=np.float32)

    def composite_layer(mask_f: np.ndarray, col_t: RGB) -> None:
        nonlocal pre_rgb, alpha_acc
        col = np.array(col_t, dtype=np.float32)[None, None, :] / 255.0
        a = np.clip(mask_f, 0.0, 1.0)
        inv_a = 1.0 - a
        pre_rgb = col * a[:, :, None] + pre_rgb * inv_a[:, :, None]
        alpha_acc = a + alpha_acc * inv_a

    def add_high_contrast_neon(
        draw_outline_fn,
        draw_core_fn,
        halo_rgb: RGB,
        outline_rgb: RGB,
        core_rgb: RGB,
        inner_hi_rgb: RGB,
        radii: Tuple[float, float] = (18.0, 7.0),
    ) -> None:
        # Crisp 2x anti-aliased masks for outer edge rim + saturated hot neon body
        out_2x = Image.new("L", (W * 2, H * 2), 0)
        draw_outline_fn(ImageDraw.Draw(out_2x), 2)
        out_im = out_2x.resize((W, H), Image.Resampling.LANCZOS)

        core_2x = Image.new("L", (W * 2, H * 2), 0)
        draw_core_fn(ImageDraw.Draw(core_2x), 2)
        core_im = core_2x.resize((W, H), Image.Resampling.LANCZOS)

        # 1) Soft feathered rose/cyan/gold neon outer glow halo (smooth cutoff to exact 0!)
        m_wide = np.array(core_im.filter(ImageFilter.GaussianBlur(radius=radii[0])), dtype=np.float32) / 255.0
        m_mid = np.array(core_im.filter(ImageFilter.GaussianBlur(radius=radii[1])), dtype=np.float32) / 255.0
        a_wide = np.clip((m_wide * 1.15 - 0.020) / 0.980, 0.0, 0.58) ** 1.15
        a_mid = np.clip(m_mid * 0.95, 0.0, 0.78)
        composite_layer(a_wide, halo_rgb)
        composite_layer(a_mid, halo_rgb)

        # 2) Crisp deep #9D0E54 (or deep teal/gold) high-contrast tube edge outline for razor legibility!
        m_out = np.array(out_im, dtype=np.float32) / 255.0
        composite_layer(m_out, outline_rgb)

        # 3) Bold vivid #E6197F / #FF2E9B saturated neon tube core
        m_core = np.array(core_im, dtype=np.float32) / 255.0
        composite_layer(m_core, core_rgb)

        # 4) Subtle bright luminous center filament inside the saturated pink tube (keeps rich pink, never whiteout!)
        m_inner = np.clip((m_core - 0.55) / 0.45, 0.0, 1.0) * 0.55
        composite_layer(m_inner, inner_hi_rgb)

    # 1. Generously Spaced Hot-Pink Calligraphy: 'Make a Wish. Take a Bite.'
    # Render glyph-by-glyph with open letter tracking + clear word gaps and crisp thin stroke
    # so EVERY counter hole & letter reads cleanly at Cam_03 / Cam_06 distance!
    def draw_spaced_slogan(dm: ImageDraw.ImageDraw, S: int, sw_px: int) -> None:
        f = load_display_font(74 * S)
        words = ["Make", "a", "Wish.", "Take", "a", "Bite."]
        letter_track = 3.2 * S
        word_gap = 26.0 * S

        def word_width(word: str) -> float:
            return sum(f.getlength(ch) for ch in word) + letter_track * max(0, len(word) - 1)

        total_w = sum(word_width(w) for w in words) + word_gap * (len(words) - 1)
        _, h_ref, _, y0_ref = text_size(f, "Make a Wish. Take a Bite.")
        x_cur = (W * S - total_w) / 2.0
        ty = (H * S - h_ref) / 2.0 - y0_ref

        for wi, word in enumerate(words):
            for ci, ch in enumerate(word):
                dm.text((x_cur, ty), ch, font=f, fill=255, stroke_width=sw_px, stroke_fill=255)
                x_cur += f.getlength(ch)
                if ci < len(word) - 1:
                    x_cur += letter_track
            if wi < len(words) - 1:
                x_cur += word_gap

    def draw_slogan_outline(dm: ImageDraw.ImageDraw, S: int) -> None:
        draw_spaced_slogan(dm, S, sw_px=2 * S)

    def draw_slogan_core(dm: ImageDraw.ImageDraw, S: int) -> None:
        draw_spaced_slogan(dm, S, sw_px=1 * S)

    add_high_contrast_neon(
        draw_slogan_outline,
        draw_slogan_core,
        halo_rgb=hex_rgb("#FF2E9B"),
        outline_rgb=hex_rgb("#A80F5B"),
        core_rgb=hex_rgb("#D4167A"),
        inner_hi_rgb=hex_rgb("#FF2E9B"),
        radii=(14.0, 5.0),
    )

    # 2. Floating Saturated Aqua/Cyan Neon Stars (clear of generously tracked text)
    def draw_cyan_out(dm: ImageDraw.ImageDraw, S: int) -> None:
        draw_star(dm, 56 * S, 96 * S, 22 * S, fill=255, points=5, rot_deg=-102)
        dm.polygon(sparkle4_poly(104 * S, 232 * S, 15 * S, 19 * S), fill=255)
        draw_star(dm, W * S - 56 * S, 224 * S, 21 * S, fill=255, points=5, rot_deg=-76)
        dm.polygon(sparkle4_poly(W * S - 104 * S, 88 * S, 14 * S, 18 * S), fill=255)

    def draw_cyan_core(dm: ImageDraw.ImageDraw, S: int) -> None:
        draw_star(dm, 56 * S, 96 * S, 19 * S, fill=255, points=5, rot_deg=-102)
        dm.polygon(sparkle4_poly(104 * S, 232 * S, 12 * S, 16 * S), fill=255)
        draw_star(dm, W * S - 56 * S, 224 * S, 18 * S, fill=255, points=5, rot_deg=-76)
        dm.polygon(sparkle4_poly(W * S - 104 * S, 88 * S, 11 * S, 15 * S), fill=255)

    add_high_contrast_neon(
        draw_cyan_out,
        draw_cyan_core,
        halo_rgb=hex_rgb("#00D4ED"),
        outline_rgb=hex_rgb("#006A7A"),
        core_rgb=hex_rgb("#00BFE0"),
        inner_hi_rgb=hex_rgb("#5CEAFF"),
        radii=(13.0, 4.5),
    )

    # 3. Floating Saturated Warm Gold/Yellow Neon Stars
    def draw_yellow_out(dm: ImageDraw.ImageDraw, S: int) -> None:
        draw_star(dm, 48 * S, 226 * S, 17 * S, fill=255, points=5, rot_deg=-80)
        dm.polygon(sparkle4_poly(242 * S, 54 * S, 13 * S, 16 * S), fill=255)
        draw_star(dm, W * S - 50 * S, 94 * S, 17 * S, fill=255, points=5, rot_deg=-98)
        dm.polygon(sparkle4_poly(W * S - 242 * S, 266 * S, 13 * S, 16 * S), fill=255)

    def draw_yellow_core(dm: ImageDraw.ImageDraw, S: int) -> None:
        draw_star(dm, 48 * S, 226 * S, 14 * S, fill=255, points=5, rot_deg=-80)
        dm.polygon(sparkle4_poly(242 * S, 54 * S, 10 * S, 13 * S), fill=255)
        draw_star(dm, W * S - 50 * S, 94 * S, 14 * S, fill=255, points=5, rot_deg=-98)
        dm.polygon(sparkle4_poly(W * S - 242 * S, 266 * S, 10 * S, 13 * S), fill=255)

    add_high_contrast_neon(
        draw_yellow_out,
        draw_yellow_core,
        halo_rgb=hex_rgb("#FFD838"),
        outline_rgb=hex_rgb("#A67200"),
        core_rgb=hex_rgb("#F5C820"),
        inner_hi_rgb=hex_rgb("#FFF078"),
        radii=(13.0, 4.5),
    )

    safe_a = np.maximum(alpha_acc, 1e-4)
    straight_rgb = np.clip(pre_rgb / safe_a[:, :, None], 0.0, 1.0)
    pink_bg = np.array(hex_rgb("#E6197F"), dtype=np.float32)[None, None, :] / 255.0
    straight_rgb = np.where(alpha_acc[:, :, None] > 0.002, straight_rgb, pink_bg)
    alpha_clean = np.where(alpha_acc > 0.004, alpha_acc, 0.0)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    edge_d = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy))
    alpha_clean *= np.clip(edge_d / 6.0, 0.0, 1.0)

    rgba = np.empty((H, W, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(np.round(straight_rgb * 255.0), 0, 255).astype(np.uint8)
    rgba[..., 3] = np.clip(np.round(alpha_clean * 255.0), 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, mode="RGBA")


def make_espresso_gauge() -> Image.Image:
    """
    espresso_gauge.png (256x256):
    Classic round analog La Marzocco espresso pressure gauge dial:
    #FAF6F2 porcelain dial face, brass & ink tick ring (0..16 BAR),
    aqua optimal-brew & WISH rose high-pressure arcs, crisp black needle!
    """
    W, H = 256, 256
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#D8DCE0"))
    d = ImageDraw.Draw(im)

    cx, cy = W * S / 2.0, H * S / 2.0

    # Brushed chrome outer housing + champagne brass inner bezel ring
    d.ellipse([6 * S, 6 * S, W * S - 6 * S, H * S - 6 * S], fill=hex_rgb("#BFC5CB"), outline=hex_rgb("#687078"), width=3 * S)
    d.ellipse([16 * S, 16 * S, W * S - 16 * S, H * S - 16 * S], fill=COLORS["gold"], outline=hex_rgb("#96742E"), width=2 * S)
    # Warm ivory porcelain dial face (#FAF6F2)
    r_face = 104 * S
    d.ellipse(
        [cx - r_face, cy - r_face, cx + r_face, cy + r_face],
        fill=COLORS["white"], outline=COLORS["ink"], width=3 * S,
    )

    # Colored pressure zone arcs (angle convention in PIL: 0 deg = 3 o'clock, clockwise!)
    # Scale runs from 135 deg (7:30 o'clock = 0 BAR) clockwise 270 deg to 405 deg (4:30 o'clock = 16 BAR)
    def bar_to_pil_deg(bar: float) -> float:
        return 135.0 + (bar / 16.0) * 270.0

    arc_r = 84 * S
    arc_box = [cx - arc_r, cy - arc_r, cx + arc_r, cy + arc_r]
    # Optimal espresso brew zone (8..10.5 BAR) in WISH Aqua
    d.arc(arc_box, start=bar_to_pil_deg(8.0), end=bar_to_pil_deg(10.5), fill=COLORS["cyan_deep"], width=11 * S)
    d.arc(arc_box, start=bar_to_pil_deg(8.2), end=bar_to_pil_deg(10.3), fill=COLORS["cyan"], width=7 * S)
    # High-pressure zone (12..16 BAR) in WISH Rose
    d.arc(arc_box, start=bar_to_pil_deg(12.0), end=bar_to_pil_deg(16.0), fill=COLORS["pink_rose_arch"], width=10 * S)

    # Precision major & minor tick marks around dial perimeter
    for step in range(33):  # every 0.5 BAR from 0 to 16
        bar = step * 0.5
        ang = math.radians(bar_to_pil_deg(bar))
        is_major = (step % 4 == 0)  # every 2 BAR
        is_mid = (step % 2 == 0)
        r_out = 96 * S
        r_in = (74 if is_major else (81 if is_mid else 86)) * S
        w_tick = (4 if is_major else 2) * S
        col_t = COLORS["pink_deep"] if bar >= 12.0 else COLORS["ink"]
        d.line(
            [(cx + r_in * math.cos(ang), cy + r_in * math.sin(ang)),
             (cx + r_out * math.cos(ang), cy + r_out * math.sin(ang))],
            fill=col_t, width=w_tick,
        )

    # Crisp numeric labels (0, 4, 8, 12, 16) + 'BAR' + tiny WISH mark
    f_num = load_sans_font(17 * S, weight="ExtraBold")
    f_lbl = load_sans_font(13 * S, weight="Bold")
    for val in (0, 4, 8, 12, 16):
        ang = math.radians(bar_to_pil_deg(float(val)))
        rn = 59 * S
        nx = cx + rn * math.cos(ang)
        ny = cy + rn * math.sin(ang)
        draw_text_centered(d, nx, ny, str(val), f_num, COLORS["pink_deep"] if val >= 12 else COLORS["ink"])

    draw_text_centered(d, cx, cy - 26 * S, "WISH", load_sans_font(14 * S, weight="ExtraBold"), COLORS["pink_deep"], tracking=2.0 * S)
    draw_text_centered(d, cx, cy + 44 * S, "BAR", f_lbl, COLORS["cyan_deep"], tracking=2.0 * S)
    draw_text_centered(d, cx, cy + 62 * S, "BREW • 9.0", load_sans_font(10 * S, weight="Bold"), COLORS["ink_muted"])

    # Sharp tapered black steel indicator needle pointing right at optimal 9.2 BAR!
    ang_n = math.radians(bar_to_pil_deg(9.2))
    ca, sa = math.cos(ang_n), math.sin(ang_n)
    pa, pb = -sa, ca  # perpendicular
    tip = (cx + 80 * S * ca, cy + 80 * S * sa)
    tail = (cx - 24 * S * ca, cy - 24 * S * sa)
    bl = (cx - 12 * S * ca + 5.5 * S * pa, cy - 12 * S * sa + 5.5 * S * pb)
    br = (cx - 12 * S * ca - 5.5 * S * pa, cy - 12 * S * sa - 5.5 * S * pb)
    d.polygon([tip, bl, tail, br], fill=COLORS["ink"])

    # Brushed brass center pivot cap
    d.ellipse([cx - 12 * S, cy - 12 * S, cx + 12 * S, cy + 12 * S], fill=COLORS["ink"])
    d.ellipse([cx - 8 * S, cy - 8 * S, cx + 8 * S, cy + 8 * S], fill=COLORS["gold"])
    d.ellipse([cx - 3 * S, cy - 3 * S, cx + 3 * S, cy + 3 * S], fill=COLORS["white"])

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


def make_price_tags_sheet() -> Image.Image:
    """
    price_tags_sheet.png (512x192):
    Crisp boutique porcelain vitrine price-tag graphic:
    WISH PASTRY micro-rose stripe header + bold high-contrast '450.000đ • SIGNATURE'
    typography on warm ivory #FAF6F2 with champagne-gold hairline frame.
    """
    W, H = 512, 192
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#FAF6F2"))
    d = ImageDraw.Draw(im)

    # Top WISH Rose micro-stripe header band
    hdr_h = 54 * S
    n_st = 16
    sw = (W * S) / n_st
    for i in range(n_st):
        x0 = int(round(i * sw))
        x1 = int(round((i + 1) * sw))
        d.rectangle([x0, 0, x1, hdr_h], fill=COLORS["pink_rose_arch"] if i % 2 == 0 else hex_rgb("#EE6CAE"))
    d.line([(0, hdr_h), (W * S, hdr_h)], fill=COLORS["gold_line"], width=3 * S)

    f_hdr = load_sans_font(22 * S, weight="ExtraBold")
    draw_text_centered(d, W * S / 2.0, hdr_h / 2.0, "WISH PASTRY", f_hdr, COLORS["white"], tracking=4.5 * S)
    draw_star(d, 54 * S, hdr_h / 2.0, 12 * S, fill=COLORS["yellow"], points=5)
    draw_star(d, W * S - 54 * S, hdr_h / 2.0, 12 * S, fill=COLORS["cyan"], points=5)

    # Outer & inner champagne gold / blush porcelain frame
    d.rectangle([6 * S, hdr_h, W * S - 6 * S, H * S - 6 * S], outline=COLORS["pink_rose_arch"], width=4 * S)
    d.rectangle([14 * S, hdr_h + 8 * S, W * S - 14 * S, H * S - 14 * S], outline=COLORS["gold_line"], width=2 * S)

    # Bold high-contrast price & signature line (super legible on tiny vitrine cards!)
    f_price = load_sans_font(34 * S, weight="ExtraBold")
    f_sub = load_sans_font(17 * S, weight="Bold")
    draw_text_centered(
        d, W * S / 2.0, hdr_h + 52 * S,
        "450.000đ • SIGNATURE", f_price, COLORS["ink"],
    )
    # Rose accent rule + bottom boutique line
    rule_y = hdr_h + 88 * S
    d.line([(68 * S, rule_y), (W * S - 68 * S, rule_y)], fill=COLORS["pink_blush"], width=2 * S)
    draw_text_centered(
        d, W * S / 2.0, hdr_h + 112 * S,
        "FRESHLY BAKED DAILY  •  GO VAP", f_sub, COLORS["cyan_deep"], tracking=1.8 * S,
    )

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


def make_sign_menu_board() -> Image.Image:
    """
    sign_menu_board.png (1024x1280):
    Warm calibrated ivory (#FAF6F2), refined architectural Rose stripes header,
    crisp high-contrast typography & Wish Club loyalty footer.
    """
    W, H = 1024, 1280
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#FAF6F2"))
    d = ImageDraw.Draw(im)

    # Top Striped Header Banner
    header_h = 190 * S
    n_stripes = 16
    stripe_w = (W * S) / n_stripes
    for i in range(n_stripes):
        x0 = int(round(i * stripe_w))
        x1 = int(round((i + 1) * stripe_w))
        col = COLORS["pink_rose_arch"] if i % 2 == 0 else hex_rgb("#EC68A8")
        d.rectangle([x0, 0, x1, header_h], fill=col)

    # Scalloped valance bottom edge
    n_scallops = 20
    sc_w = (W * S) / n_scallops
    sc_r = sc_w * 0.52
    for i in range(n_scallops):
        cx = (i + 0.5) * sc_w
        cy = header_h
        d.ellipse(
            [cx - sc_r, cy - sc_r, cx + sc_r, cy + sc_r],
            fill=COLORS["pink_rose_arch"] if i % 2 == 0 else hex_rgb("#EC68A8"),
        )
    d.line([(0, header_h - 8 * S), (W * S, header_h - 8 * S)], fill=COLORS["pink_blush"], width=3 * S)

    # Warm ivory WISH script logo centered in header
    logo_w_img = load_wish_logo(recolor=COLORS["white"])
    logo_shadow = load_wish_logo(recolor=COLORS["pink_darker"])
    lh = 98 * S
    lw = int(round(logo_w_img.width * (lh / logo_w_img.height)))
    lx = (W * S - lw) // 2
    ly = 24 * S
    im.alpha_composite(logo_shadow.resize((lw, lh), Image.Resampling.LANCZOS), (lx + 3 * S, ly + 4 * S))
    im.alpha_composite(logo_w_img.resize((lw, lh), Image.Resampling.LANCZOS), (lx, ly))

    # Subtitle pill inside header
    f_hdr_sub = load_sans_font(20 * S, weight="Bold")
    pill_w, pill_h = 440 * S, 36 * S
    px0 = (W * S - pill_w) // 2
    py0 = 136 * S
    d.rounded_rectangle([px0, py0, px0 + pill_w, py0 + pill_h], radius=18 * S, fill=COLORS["white"])
    draw_text_centered(
        d, W * S / 2.0, py0 + pill_h / 2.0,
        "BOUTIQUE MENU  •  GO VAP", f_hdr_sub, COLORS["pink_deep"], tracking=2.4 * S,
    )

    draw_star(d, 110 * S, 90 * S, 24 * S, fill=COLORS["yellow"], points=5, rot_deg=-100)
    draw_star(d, 174 * S, 134 * S, 14 * S, fill=COLORS["cyan"], points=4)
    draw_star(d, W * S - 110 * S, 90 * S, 24 * S, fill=COLORS["cyan"], points=5, rot_deg=-80)
    draw_star(d, W * S - 174 * S, 134 * S, 14 * S, fill=COLORS["yellow"], points=4)

    # Outer boutique frame border
    d.line([(16 * S, header_h), (16 * S, H * S - 16 * S)], fill=COLORS["pink_rose_arch"], width=6 * S)
    d.line([(W * S - 16 * S, header_h), (W * S - 16 * S, H * S - 16 * S)], fill=COLORS["pink_rose_arch"], width=6 * S)
    d.line([(13 * S, H * S - 16 * S), (W * S - 13 * S, H * S - 16 * S)], fill=COLORS["pink_rose_arch"], width=6 * S)
    d.rectangle([28 * S, 224 * S, W * S - 28 * S, H * S - 28 * S], outline=COLORS["gold_line"], width=2 * S)

    f_sec = load_display_font(44 * S)
    f_item = load_sans_font(24 * S, weight="SemiBold")
    f_meta = load_sans_font(19 * S, weight="Medium")
    f_price = load_sans_font(26 * S, weight="Bold")

    def draw_section(
        col_x0: float,
        col_x1: float,
        y_top: float,
        title: str,
        accent_star: RGB,
        items: Sequence[Tuple[str, str, str]],
    ) -> float:
        star_out = COLORS["pink_deep"] if accent_star == COLORS["yellow"] else COLORS["cyan_deep"]
        draw_star(
            d, col_x0 + 13 * S, y_top + 22 * S, 13 * S,
            fill=accent_star, outline=star_out, outline_w=2 * S, points=5,
        )
        draw_text_left(d, col_x0 + 36 * S, y_top + 22 * S, title, f_sec, COLORS["pink_deep"])

        rule_y = y_top + 56 * S
        d.line([(col_x0, rule_y), (col_x1, rule_y)], fill=COLORS["pink_rose_arch"], width=3 * S)
        d.line([(col_x0, rule_y + 5 * S), (col_x1, rule_y + 5 * S)], fill=COLORS["gold_line"], width=1 * S)

        y = rule_y + 42 * S
        row_step = 74 * S
        for name, size_note, price in items:
            right_of_name = draw_text_left(d, col_x0, y, name, f_item, COLORS["ink"])
            if size_note:
                right_of_name = draw_text_left(d, right_of_name + 10 * S, y + 1 * S, size_note, f_meta, COLORS["cyan_deep"])
            left_of_price = draw_text_right(d, col_x1, y, price, f_price, COLORS["pink_deep"])

            dot_x = right_of_name + 14 * S
            dot_end = left_of_price - 14 * S
            while dot_x < dot_end:
                d.ellipse([dot_x - 2 * S, y + 4 * S, dot_x + 2 * S, y + 8 * S], fill=COLORS["pink_blush"])
                dot_x += 11 * S

            d.line([(col_x0, y + 32 * S), (col_x1, y + 32 * S)], fill=hex_rgb("#EFE2E8"), width=1 * S)
            y += row_step
        return y

    col_mid = W * S / 2.0
    d.line([(col_mid, 252 * S), (col_mid, 988 * S)], fill=COLORS["pink_blush"], width=3 * S)

    left_x0, left_x1 = 56 * S, col_mid - 32 * S
    right_x0, right_x1 = col_mid + 32 * S, W * S - 56 * S

    y_l = draw_section(
        left_x0, left_x1, 252 * S, "Celebration Cakes", COLORS["yellow"],
        [("Melon Cheesecake", "18cm", "450k"), ("Signature Banoffee", "20cm", "400k")],
    )
    draw_section(
        left_x0, left_x1, y_l + 28 * S, "Petite Cakes", COLORS["cyan"],
        [
            ("Banoffee tux cat", "10cm", "280k"),
            ("Mewi Cheesecake", "12cm", "300k"),
            ("Banoffee Slice", "", "90k"),
            ("Cheesecake Slice", "", "85k"),
        ],
    )

    y_r = draw_section(
        right_x0, right_x1, 252 * S, "Combo", COLORS["cyan"],
        [("Combo 3 Tart", "", "120k"), ("Wishes Cookie Box", "", "120k")],
    )
    y_r2 = draw_section(
        right_x0, right_x1, y_r + 28 * S, "Daily Bakes", COLORS["yellow"],
        [("Cinnamon Roll", "", "55k"), ("Tart", "", "45k"), ("Wishes Cookie", "", "25k")],
    )

    # Freshness info badge
    badge_y0, badge_y1 = y_r2 + 22 * S, 982 * S
    d.rounded_rectangle(
        [right_x0, badge_y0, right_x1, badge_y1], radius=18 * S,
        fill=COLORS["cyan_pale"], outline=COLORS["cyan_tile"], width=3 * S,
    )
    draw_text_centered(
        d, (right_x0 + right_x1) / 2.0, badge_y0 + (badge_y1 - badge_y0) * 0.36,
        "Make a Wish. Take a Bite.", load_display_font(30 * S), COLORS["pink_deep"],
    )
    draw_text_centered(
        d, (right_x0 + right_x1) / 2.0, badge_y0 + (badge_y1 - badge_y0) * 0.72,
        "Baked Fresh Daily • Open 8:00 - 21:00", load_sans_font(19 * S, weight="SemiBold"), COLORS["cyan_deep"],
    )

    # Bottom Full-Width Wish Club Feature Card
    wc_x0, wc_y0, wc_x1, wc_y1 = 54 * S, 1018 * S, W * S - 54 * S, 1228 * S
    d.rounded_rectangle(
        [wc_x0, wc_y0, wc_x1, wc_y1], radius=24 * S,
        fill=COLORS["pink_stripe"], outline=COLORS["pink_rose_arch"], width=4 * S,
    )
    d.rounded_rectangle(
        [wc_x0 + 10 * S, wc_y0 + 10 * S, wc_x1 - 10 * S, wc_y1 - 10 * S],
        radius=18 * S, outline=COLORS["white"], width=2 * S,
    )

    draw_text_centered(d, W * S / 2.0, wc_y0 + 54 * S, "Wish Club", load_display_font(48 * S), COLORS["pink_deep"])
    draw_star(d, W * S / 2.0 - 146 * S, wc_y0 + 54 * S, 16 * S, fill=COLORS["yellow"], outline=COLORS["pink_deep"], outline_w=2 * S)
    draw_star(d, W * S / 2.0 + 146 * S, wc_y0 + 54 * S, 16 * S, fill=COLORS["cyan"], outline=COLORS["cyan_deep"], outline_w=2 * S)
    draw_text_centered(
        d, W * S / 2.0, wc_y0 + 122 * S,
        "10.000đ = 1 Point  •  Ode to Wish & Wish-Chu",
        load_sans_font(28 * S, weight="Bold"), COLORS["ink"],
    )
    draw_text_centered(
        d, W * S / 2.0, wc_y0 + 168 * S,
        "SWEET REWARDS LOYALTY  •  PHAN HUY ICH, GO VAP  •  @WISHES.PASTRY",
        load_sans_font(20 * S, weight="Medium"), COLORS["cyan_deep"], tracking=1.4 * S,
    )

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


def make_sign_aframe_street() -> Image.Image:
    """
    sign_aframe_street.png (640x960):
    Warm calibrated ivory #FAF6F2 street A-frame with scalloped lace border,
    authentic logo, bold high-contrast slogan & hours.
    """
    W, H = 640, 960
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#FAF6F2"))
    d = ImageDraw.Draw(im)

    d.rectangle([0, 0, W * S, H * S], fill=COLORS["pink_stripe"])

    m = 36 * S
    d.rounded_rectangle(
        [m, m, W * S - m, H * S - m], radius=26 * S,
        fill=COLORS["white"], outline=COLORS["pink_rose_arch"], width=5 * S,
    )

    sc_r = 16 * S
    for i in range(17):
        cx = m + 20 * S + i * ((W * S - 2 * m - 40 * S) / 16.0)
        for cy in (m, H * S - m):
            d.ellipse([cx - sc_r, cy - sc_r, cx + sc_r, cy + sc_r], fill=COLORS["pink_blush"], outline=COLORS["pink_rose_arch"], width=2 * S)
            d.ellipse([cx - 4 * S, cy - 4 * S, cx + 4 * S, cy + 4 * S], fill=COLORS["white"])
    for j in range(25):
        cy = m + 20 * S + j * ((H * S - 2 * m - 40 * S) / 24.0)
        for cx in (m, W * S - m):
            d.ellipse([cx - sc_r, cy - sc_r, cx + sc_r, cy + sc_r], fill=COLORS["pink_blush"], outline=COLORS["pink_rose_arch"], width=2 * S)
            d.ellipse([cx - 4 * S, cy - 4 * S, cx + 4 * S, cy + 4 * S], fill=COLORS["white"])

    d.rounded_rectangle(
        [m + 6 * S, m + 6 * S, W * S - m - 6 * S, H * S - m - 6 * S],
        radius=20 * S, fill=COLORS["white"], outline=COLORS["gold_line"], width=2 * S,
    )

    band_x0, band_x1 = m + 28 * S, W * S - m - 28 * S
    band_y0, band_y1 = 76 * S, 134 * S
    d.rounded_rectangle([band_x0, band_y0, band_x1, band_y1], radius=29 * S, fill=COLORS["pink_rose_arch"])
    draw_text_centered(
        d, W * S / 2.0, (band_y0 + band_y1) / 2.0,
        "WISH PASTRY", load_sans_font(25 * S, weight="ExtraBold"), COLORS["white"], tracking=5.5 * S,
    )

    halo_cx, halo_cy = W * S / 2.0, 290 * S
    d.ellipse(
        [halo_cx - 210 * S, halo_cy - 118 * S, halo_cx + 210 * S, halo_cy + 118 * S],
        fill=COLORS["pink_stripe"], outline=COLORS["pink_blush"], width=3 * S,
    )
    logo = load_wish_logo()
    lw = 356 * S
    lh = int(round(logo.height * (lw / logo.width)))
    im.alpha_composite(
        logo.resize((lw, lh), Image.Resampling.LANCZOS),
        (int(halo_cx - lw / 2), int(halo_cy - lh / 2)),
    )

    f_slogan = load_display_font(62 * S)
    for y_pos, fill_c in ((476 * S, COLORS["pink_rose_arch"]), (548 * S, COLORS["pink_deep"])):
        txt = "Make a Wish." if y_pos == 476 * S else "Take a Bite."
        draw_text_centered(
            d, W * S / 2.0 + 2 * S, y_pos + 3 * S, txt, f_slogan,
            COLORS["pink_blush"], stroke_width=2 * S, stroke_fill=COLORS["pink_blush"],
        )
        draw_text_centered(
            d, W * S / 2.0, y_pos, txt, f_slogan,
            fill_c, stroke_width=2 * S, stroke_fill=COLORS["pink_deep"],
        )

    pill_y0, pill_y1 = 606 * S, 654 * S
    d.rounded_rectangle(
        [96 * S, pill_y0, W * S - 96 * S, pill_y1], radius=24 * S,
        fill=COLORS["cyan_pale"], outline=COLORS["cyan_tile"], width=3 * S,
    )
    draw_text_centered(
        d, W * S / 2.0, (pill_y0 + pill_y1) / 2.0,
        "CAKES  •  TARTS  •  COOKIES  •  GIFTS",
        load_sans_font(18 * S, weight="Bold"), COLORS["cyan_deep"], tracking=1.5 * S,
    )

    box_x0, box_y0, box_x1, box_y1 = 84 * S, 690 * S, W * S - 84 * S, 876 * S
    d.rounded_rectangle(
        [box_x0, box_y0, box_x1, box_y1], radius=22 * S,
        fill=COLORS["cream"], outline=COLORS["pink_blush"], width=4 * S,
    )
    draw_text_centered(d, W * S / 2.0, box_y0 + 38 * S, "OPEN DAILY", load_sans_font(22 * S, weight="ExtraBold"), COLORS["pink_deep"], tracking=3.0 * S)
    draw_text_centered(d, W * S / 2.0, box_y0 + 82 * S, "8:00 AM - 9:00 PM", load_sans_font(30 * S, weight="Bold"), COLORS["ink"])

    div_y = box_y0 + 118 * S
    d.line([(box_x0 + 38 * S, div_y), (W * S / 2.0 - 24 * S, div_y)], fill=COLORS["gold_line"], width=2 * S)
    d.line([(W * S / 2.0 + 24 * S, div_y), (box_x1 - 38 * S, div_y)], fill=COLORS["gold_line"], width=2 * S)
    draw_star(d, W * S / 2.0, div_y, 11 * S, fill=COLORS["yellow"], outline=COLORS["pink_deep"], outline_w=2 * S)

    draw_text_centered(
        d, W * S / 2.0, box_y0 + 154 * S,
        "PHAN HUY ICH, GO VAP", load_sans_font(21 * S, weight="Bold"), COLORS["cyan_deep"], tracking=2.0 * S,
    )

    stars = [
        (114 * S, 184 * S, 20 * S, COLORS["yellow"], COLORS["pink_deep"], 5, -12),
        (W * S - 114 * S, 188 * S, 18 * S, COLORS["cyan"], COLORS["cyan_deep"], 5, 16),
        (106 * S, 412 * S, 15 * S, COLORS["cyan"], None, 4, 0),
        (W * S - 106 * S, 416 * S, 16 * S, COLORS["yellow"], COLORS["pink_deep"], 4, 0),
        (104 * S, 558 * S, 13 * S, COLORS["pink_soft"], None, 5, 22),
        (W * S - 102 * S, 552 * S, 14 * S, COLORS["lime"], COLORS["cyan_deep"], 5, -18),
    ]
    for sx, sy, sr, col, out_c, pts, rot in stars:
        draw_star(d, sx, sy, sr, fill=col, outline=out_c, outline_w=2 * S if out_c else 0, points=pts, rot_deg=-90 + rot)

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


def make_box_house_pink_tex() -> Image.Image:
    """box_house_pink_tex.png (512x512) with calibrated warm ivory #FAF6F2."""
    W, H = 512, 512
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#FAF6F2"))
    d = ImageDraw.Draw(im)

    n_stripes = 12
    sw = (W * S) / n_stripes
    for i in range(n_stripes):
        x0 = int(round(i * sw))
        x1 = int(round((i + 1) * sw))
        if i % 2 == 1:
            d.rectangle([x0, 0, x1, H * S], fill=COLORS["cyan_box"])
            inset = int(sw * 0.22)
            d.rectangle([x0 + inset, 0, x1 - inset, H * S], fill=hex_rgb("#68DCF0"))

    top_h = 84 * S
    d.rectangle([0, 0, W * S, top_h], fill=COLORS["pink_rose_arch"])
    n_sc = 10
    sc_w = (W * S) / n_sc
    sc_r = sc_w * 0.54
    for i in range(n_sc):
        cx = (i + 0.5) * sc_w
        d.ellipse([cx - sc_r, top_h - sc_r, cx + sc_r, top_h + sc_r], fill=COLORS["pink_rose_arch"])
        d.ellipse([cx - 5 * S, top_h + 4 * S, cx + 5 * S, top_h + 14 * S], fill=COLORS["white"])

    logo_w_img = load_wish_logo(recolor=COLORS["white"])
    lh = 52 * S
    lw = int(round(logo_w_img.width * (lh / logo_w_img.height)))
    im.alpha_composite(logo_w_img.resize((lw, lh), Image.Resampling.LANCZOS), ((W * S - lw) // 2, 16 * S))

    f_tiny = load_sans_font(12 * S, weight="Bold")
    d.text((18 * S, 122 * S), "EST. 2026", font=f_tiny, fill=COLORS["pink_deep"])
    d.text((18 * S, 138 * S), "WISH", font=f_tiny, fill=COLORS["pink_rose_arch"])

    win_cx, win_cy = W * S / 2.0, 260 * S
    win_w, win_h = 156 * S, 164 * S
    wx0, wx1 = win_cx - win_w / 2.0, win_cx + win_w / 2.0
    wy_arch = win_cy - win_h / 2.0
    wy_bot = win_cy + win_h / 2.0
    arch_r = win_w / 2.0

    d.pieslice([wx0 - 6 * S, wy_arch - 6 * S, wx1 + 6 * S, wy_arch + win_w + 6 * S], 180, 360, fill=COLORS["pink_rose_arch"])
    d.rectangle([wx0 - 6 * S, wy_arch + arch_r, wx1 + 6 * S, wy_bot + 6 * S], fill=COLORS["pink_rose_arch"])
    d.pieslice([wx0, wy_arch, wx1, wy_arch + win_w], 180, 360, fill=COLORS["white"])
    d.rectangle([wx0, wy_arch + arch_r, wx1, wy_bot], fill=COLORS["white"])

    d.line([(win_cx, wy_arch + 12 * S), (win_cx, wy_bot - 12 * S)], fill=COLORS["pink_blush"], width=4 * S)
    d.line([(wx0 + 14 * S, win_cy + 14 * S), (wx1 - 14 * S, win_cy + 14 * S)], fill=COLORS["pink_blush"], width=4 * S)

    draw_star(d, win_cx, wy_arch + arch_r * 0.85, 32 * S, fill=COLORS["gold"], outline=COLORS["pink_deep"], outline_w=3 * S, points=5)
    draw_star(d, win_cx, wy_arch + arch_r * 0.85, 16 * S, fill=COLORS["yellow"], points=5)

    sill_y = wy_bot + 8 * S
    d.rounded_rectangle([wx0 - 16 * S, sill_y, wx1 + 16 * S, sill_y + 16 * S], radius=8 * S, fill=COLORS["lime"], outline=COLORS["cyan_deep"], width=2 * S)

    draw_star(d, 96 * S, 232 * S, 20 * S, fill=COLORS["yellow"], outline=COLORS["pink_deep"], outline_w=2 * S)
    draw_star(d, 108 * S, 318 * S, 14 * S, fill=COLORS["pink_rose_arch"], points=5, rot_deg=-70)
    draw_star(d, W * S - 96 * S, 224 * S, 21 * S, fill=COLORS["pink_soft"], outline=COLORS["pink_deep"], outline_w=2 * S)
    draw_star(d, W * S - 108 * S, 322 * S, 15 * S, fill=COLORS["lime"], outline=COLORS["cyan_deep"], outline_w=2 * S)

    pil_y0, pil_y1 = 398 * S, 456 * S
    d.rounded_rectangle([44 * S, pil_y0, W * S - 44 * S, pil_y1], radius=28 * S, fill=COLORS["white"], outline=COLORS["pink_rose_arch"], width=3 * S)
    draw_text_centered(d, W * S / 2.0, (pil_y0 + pil_y1) / 2.0, "Make a wish. Take a bite.", load_display_font(38 * S), COLORS["pink_deep"])

    d.rectangle([0, H * S - 28 * S, W * S, H * S], fill=COLORS["pink_rose_arch"])
    for i in range(16):
        dx = (i + 0.5) * (W * S / 16.0)
        d.ellipse([dx - 5 * S, H * S - 19 * S, dx + 5 * S, H * S - 9 * S], fill=COLORS["yellow"])

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


def make_box_house_blue_tex() -> Image.Image:
    """box_house_blue_tex.png (512x512) with calibrated warm ivory #FAF6F2."""
    W, H = 512, 512
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#64CBE6"))
    d = ImageDraw.Draw(im)

    dot_step = 48 * S
    for row in range(12):
        for col in range(12):
            cx = col * dot_step + (dot_step / 2.0 if row % 2 else 0.0)
            cy = row * dot_step + 24 * S
            if 56 * S < cy < H * S - 52 * S:
                r = 7.5 * S if (row + col) % 3 != 0 else 5.0 * S
                col_dot = COLORS["yellow"] if (row + col) % 4 != 0 else hex_rgb("#A6E9F5")
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col_dot)

    top_h = 54 * S
    d.rectangle([0, 0, W * S, top_h], fill=COLORS["pink_rose_arch"])
    n_sc = 14
    sc_w = (W * S) / n_sc
    sc_r = sc_w * 0.54
    for i in range(n_sc):
        cx = (i + 0.5) * sc_w
        d.ellipse([cx - sc_r, top_h - sc_r, cx + sc_r, top_h + sc_r], fill=COLORS["pink_rose_arch"])

    bot_y0 = H * S - 46 * S
    d.rectangle([0, bot_y0, W * S, H * S], fill=COLORS["white"])
    n_bs = 16
    bsw = (W * S) / n_bs
    for i in range(n_bs):
        if i % 2 == 0:
            d.rectangle([int(i * bsw), bot_y0, int((i + 1) * bsw), H * S], fill=COLORS["yellow"])
    d.line([(0, bot_y0), (W * S, bot_y0)], fill=COLORS["pink_rose_arch"], width=3 * S)

    logo_w_img = load_wish_logo(recolor=COLORS["white"])
    logo_sh = load_wish_logo(recolor=COLORS["cyan_deep"])
    lh = 64 * S
    lw = int(round(logo_w_img.width * (lh / logo_w_img.height)))
    lx = (W * S - lw) // 2
    ly = 90 * S
    im.alpha_composite(logo_sh.resize((lw, lh), Image.Resampling.LANCZOS), (lx + 2 * S, ly + 3 * S))
    im.alpha_composite(logo_w_img.resize((lw, lh), Image.Resampling.LANCZOS), (lx, ly))

    hcx, hcy = W * S / 2.0, 294 * S

    def draw_wing(side: int) -> None:
        feathers = [(108, -26, 72, 22, -16), (116, -2, 64, 20, -4), (104, 20, 52, 18, 10)]
        for dx, dy, fw, fh, ang_deg in feathers:
            fx = hcx + side * dx * S
            fy = hcy + dy * S
            ang = math.radians(side * ang_deg)
            ca, sa = math.cos(ang), math.sin(ang)
            fpts = []
            for k in range(28):
                t = 2.0 * math.pi * k / 28
                lx_p = fw * S * 0.5 * math.cos(t)
                ly_p = fh * S * 0.5 * math.sin(t)
                fpts.append((fx + lx_p * ca - ly_p * sa, fy + lx_p * sa + ly_p * ca))
            d.polygon(fpts, fill=COLORS["white"])
            d.line(fpts + [fpts[0]], fill=COLORS["pink_rose_arch"], width=4 * S, joint="curve")

    draw_wing(-1)
    draw_wing(+1)

    d.polygon(draw_heart_poly(hcx, hcy, 104 * S), fill=COLORS["pink_rose_arch"])
    d.polygon(draw_heart_poly(hcx, hcy, 94 * S), fill=COLORS["white"])
    d.polygon(draw_heart_poly(hcx, hcy, 84 * S), fill=COLORS["pink_stripe"])

    draw_text_centered(d, hcx, hcy - 20 * S, "Make a Wish!", load_display_font(28 * S), COLORS["pink_deep"])
    draw_text_centered(d, hcx, hcy + 18 * S, "WISH PASTRY", load_sans_font(15 * S, weight="Bold"), COLORS["cyan_deep"], tracking=2.0 * S)
    draw_star(d, hcx, hcy + 46 * S, 12 * S, fill=COLORS["yellow"], outline=COLORS["pink_deep"], outline_w=2 * S)

    draw_star(d, 74 * S, 140 * S, 18 * S, fill=COLORS["yellow"], outline=COLORS["pink_deep"], outline_w=2 * S)
    draw_star(d, W * S - 74 * S, 140 * S, 18 * S, fill=COLORS["pink_rose_arch"], outline=COLORS["white"], outline_w=2 * S)
    draw_star(d, 82 * S, 412 * S, 15 * S, fill=COLORS["white"], outline=COLORS["pink_deep"], outline_w=2 * S)
    draw_star(d, W * S - 82 * S, 412 * S, 15 * S, fill=COLORS["yellow"], outline=COLORS["pink_deep"], outline_w=2 * S)

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


def make_card_loyalty_tex() -> Image.Image:
    """card_loyalty_tex.png (512x320) — Official V5 Wish Club VIP Card (Slide 15 + curly Wish mark, NO legacy WISHES!)."""
    W, H = 512, 320
    S = 2
    im = Image.new("RGBA", (W * S, H * S), (*hex_rgb("#FFFFFF"), 255))
    d = ImageDraw.Draw(im)

    # Electric Cyan (#00E5FF) & Snow White (#FFFFFF) vertical couture stripes + Hot Magenta border
    sw = 24 * S
    for ix in range(0, W * S, sw):
        if (ix // sw) % 2 == 0:
            d.rectangle([ix, 0, ix + sw, H * S], fill=(*hex_rgb("#D8FAFF"), 255))

    # Top Hot Magenta header band with scalloped edge & Acid-Lime accent bar
    d.rectangle([0, 0, W * S, 64 * S], fill=(*hex_rgb("#FF2E9B"), 255))
    d.rectangle([0, 64 * S, W * S, 70 * S], fill=(*hex_rgb("#CEFF05"), 255))

    # Central crisp white scalloped crest card
    pad = 22 * S
    d.rounded_rectangle([pad, 86 * S, W * S - pad, H * S - 28 * S], radius=18 * S, fill=(255, 255, 255, 250), outline=(*hex_rgb("#FF2E9B"), 255), width=3 * S)

    # Curly Wish logo centered in crest
    logo = load_wish_logo(recolor=hex_rgb("#FF2E9B"))
    lh = 76 * S
    lw = max(2, int(round(logo.width * (lh / logo.height))))
    logo_r = logo.resize((lw, lh), Image.Resampling.LANCZOS)
    im.alpha_composite(logo_r, ((W * S - lw) // 2, 100 * S))

    f_hdr = load_sans_font(15 * S, "Bold")
    f_disp = load_display_font(28 * S)
    f_sub = load_sans_font(13 * S, "Bold")
    f_sm = load_sans_font(11 * S, "SemiBold")

    draw_text_centered(d, W * S / 2.0, 32 * S, "WISH CLUB  •  ODE TO WISH & WISH-CHU", f_hdr, hex_rgb("#FFFFFF"))
    draw_text_centered(d, W * S / 2.0, 200 * S, "Make a Wish. Take a Bite.", f_disp, hex_rgb("#FF2E9B"))
    draw_text_centered(d, W * S / 2.0, 240 * S, "10.000đ = 1 POINT   •   REDEEM UP TO 25% OFF", f_sub, hex_rgb("#007A8C"))
    draw_text_centered(d, W * S / 2.0, 266 * S, "PHAN HUY ÍCH, GÒ VẤP  •  wishesvn.store", f_sm, hex_rgb("#1E1B18"))

    # Slide 15 Star accents (Acid Lime #CEFF05, Lemon Yellow #FFF96D, Cyan #00E5FF)
    draw_star(d, 54 * S, 134 * S, 16 * S, fill=hex_rgb("#CEFF05"), outline=hex_rgb("#1E1B18"), outline_w=1 * S)
    draw_star(d, W * S - 54 * S, 134 * S, 16 * S, fill=hex_rgb("#FFF96D"), outline=hex_rgb("#FF2E9B"), outline_w=1 * S)
    draw_star(d, 44 * S, 32 * S, 12 * S, fill=hex_rgb("#FFF96D"))
    draw_star(d, W * S - 44 * S, 32 * S, 12 * S, fill=hex_rgb("#00E5FF"))

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


def make_framed_campaign_poster(
    src_path: Path,
    *,
    vertical_bias: float = 0.5,
    color_boost: float = 1.12,
    contrast_boost: float = 1.12,
    brightness_boost: float = 1.00,
) -> Image.Image:
    """640x480 gallery-matted editorial poster with warm #FAF6F2 museum mat."""
    W, H = 640, 480
    mat = 18
    inner_w = W - 2 * mat
    inner_h = H - 2 * mat
    inner_aspect = inner_w / inner_h

    src = Image.open(src_path).convert("RGB")
    src_aspect = src.width / src.height

    if src_aspect > inner_aspect:
        crop_w = int(round(src.height * inner_aspect))
        x0 = (src.width - crop_w) // 2
        cropped = src.crop((x0, 0, x0 + crop_w, src.height))
    else:
        crop_h = int(round(src.width / inner_aspect))
        excess = src.height - crop_h
        y0 = int(round(excess * vertical_bias))
        cropped = src.crop((0, y0, src.width, y0 + crop_h))

    art = cropped.resize((inner_w, inner_h), Image.Resampling.LANCZOS)
    art = ImageEnhance.Color(art).enhance(color_boost)
    art = ImageEnhance.Brightness(art).enhance(brightness_boost)
    art = ImageEnhance.Contrast(art).enhance(contrast_boost)
    art = ImageEnhance.Sharpness(art).enhance(1.12)

    poster = Image.new("RGB", (W, H), COLORS["white"])  # Warm #FAF6F2 gallery mat
    d = ImageDraw.Draw(poster)
    d.rectangle([0, 0, W - 1, H - 1], outline=hex_rgb("#E2D6D0"), width=2)
    d.rectangle([mat - 3, mat - 3, W - mat + 2, H - mat + 2], outline=COLORS["gold_line"], width=1)
    d.rectangle([mat - 2, mat - 2, W - mat + 1, H - mat + 1], outline=COLORS["pink_blush"], width=1)
    poster.paste(art, (mat, mat))
    return poster


# ===========================================================================
# Main Runner & Automatic Scene Material Contract Verification
# ===========================================================================


def generate_all() -> List[Tuple[str, str, Tuple[int, int], int]]:
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    results: List[Tuple[str, str, Tuple[int, int], int]] = []

    def record(
        filename: str,
        img: Image.Image,
        *,
        preserve_alpha: bool = False,
        allow_pal: bool = True,
        max_kb: int = 380,
        dither: bool = True,
    ) -> None:
        out_path = TEX_DIR / filename
        nbytes = save_png(
            img,
            out_path,
            preserve_alpha=preserve_alpha,
            allow_palette_fallback=allow_pal,
            max_kb=max_kb,
            dither_fallback=dither,
        )
        results.append((filename, img.mode, img.size, nbytes))

    # --- Group 1: Architectural PBR Surface Sets ---
    t_alb, t_nrm, t_orm = make_terrazzo_set()
    record("floor_terrazzo_cream.png", t_alb, allow_pal=True, max_kb=540, dither=False)
    record("floor_terrazzo_normal.png", t_nrm, allow_pal=False)
    record("floor_terrazzo_orm.png", t_orm, allow_pal=False)

    q_alb, q_nrm, q_orm = make_wall_aqua_tiles_set()
    record("wall_aqua_tiles.png", q_alb, allow_pal=True, max_kb=320, dither=False)
    record("wall_aqua_tiles_normal.png", q_nrm, allow_pal=False)
    record("wall_aqua_tiles_orm.png", q_orm, allow_pal=False)

    p_alb, p_nrm, p_orm = make_paver_plaza_set()
    record("paver_plaza_albedo.png", p_alb, allow_pal=True, max_kb=360, dither=True)
    record("paver_plaza_normal.png", p_nrm, allow_pal=False)
    record("paver_plaza_orm.png", p_orm, allow_pal=False)

    o_alb, o_nrm, o_orm = make_oak_wood_set()
    record("oak_wood_albedo.png", o_alb, allow_pal=True, max_kb=360, dither=True)
    record("oak_wood_normal.png", o_nrm, allow_pal=False)
    record("oak_wood_orm.png", o_orm, allow_pal=False)

    r_alb, r_nrm, r_orm = make_rattan_cane_set()
    record("rattan_cane_albedo.png", r_alb, allow_pal=True, max_kb=360, dither=False)
    record("rattan_cane_normal.png", r_nrm, allow_pal=False)
    record("rattan_cane_orm.png", r_orm, allow_pal=False)

    s_nrm, s_orm = make_stucco_plaster_set()
    record("stucco_plaster_normal.png", s_nrm, allow_pal=False)
    record("stucco_plaster_orm.png", s_orm, allow_pal=False)

    f_nrm, f_orm = make_fabric_weave_set()
    record("fabric_weave_normal.png", f_nrm, allow_pal=False)
    record("fabric_weave_orm.png", f_orm, allow_pal=False)
    record("velvet_plush_normal.png", make_velvet_plush_normal(), allow_pal=False)
    record("woven_cord_normal.png", make_woven_cord_normal(), allow_pal=False)

    record("wall_facade_stripes.png", make_wall_facade_stripes(), allow_pal=True, max_kb=220, dither=False)
    record("wall_pink_stripes.png", make_wall_pink_stripes(), allow_pal=True, max_kb=220, dither=False)

    # --- Group 2: Bespoke Confectionery Frosting & Pastry Maps ---
    record("frosting_swirl_normal.png", make_frosting_swirl_normal(), allow_pal=False)
    record("biscuit_crumb_normal.png", make_biscuit_crumb_normal(), allow_pal=False)
    record("cake_melon_tex.png", make_cake_melon_tex(), allow_pal=True, max_kb=420, dither=True)
    record("cake_banoffee_tex.png", make_cake_banoffee_tex(), allow_pal=True, max_kb=420, dither=True)
    record("cake_tux_tex.png", make_cake_tux_tex(), allow_pal=True, max_kb=240, dither=True)
    record("cake_mewi_tex.png", make_cake_mewi_tex(), allow_pal=True, max_kb=240, dither=True)

    c_alb, c_nrm, c_orm = make_pastry_crust_set()
    record("pastry_crust_albedo.png", c_alb, allow_pal=True, max_kb=360, dither=True)
    record("pastry_crust_normal.png", c_nrm, allow_pal=False)
    record("pastry_crust_orm.png", c_orm, allow_pal=False)

    record("egg_tart_custard.png", make_egg_tart_custard(), allow_pal=True, max_kb=360, dither=True)

    # --- Group 3: Crisp Graphic Signage, Packaging, Posters, Gauge, Price Tag & Transparent RGBA Neon ---
    record("sign_main_fascia.png", make_sign_main_fascia(), allow_pal=True, max_kb=340, dither=False)
    record("sign_neon_slogan.png", make_sign_neon_slogan(), preserve_alpha=True)
    record("espresso_gauge.png", make_espresso_gauge(), allow_pal=True, max_kb=160, dither=False)
    record("price_tags_sheet.png", make_price_tags_sheet(), allow_pal=True, max_kb=180, dither=False)
    record("sign_menu_board.png", make_sign_menu_board(), allow_pal=True, max_kb=380, dither=False)
    record("sign_aframe_street.png", make_sign_aframe_street(), allow_pal=True, max_kb=340, dither=False)
    record("box_house_pink_tex.png", make_box_house_pink_tex(), allow_pal=True, max_kb=260, dither=False)
    record("box_house_blue_tex.png", make_box_house_blue_tex(), allow_pal=True, max_kb=260, dither=False)
    record("card_loyalty_tex.png", make_card_loyalty_tex(), allow_pal=True, max_kb=260, dither=True)
    record(
        "poster_campaign_1.png",
        make_framed_campaign_poster(
            CAMPAIGN_1_PATH, vertical_bias=0.22, color_boost=1.12, contrast_boost=1.12, brightness_boost=1.00
        ),
        allow_pal=True,
        max_kb=420,
        dither=True,
    )
    record(
        "poster_campaign_2.png",
        make_framed_campaign_poster(
            CAMPAIGN_2_PATH, vertical_bias=0.68, color_boost=1.12, contrast_boost=1.12, brightness_boost=1.00
        ),
        allow_pal=True,
        max_kb=420,
        dither=True,
    )

    # Optionally pick up V3 couture packaging UV textures from packaging_textures_v3.py
    try:
        import packaging_textures_v3  # type: ignore

        v3_res = packaging_textures_v3.generate_v3_packaging_textures()
        if isinstance(v3_res, list):
            v3_entries: Dict[str, Tuple[str, str, Tuple[int, int], int]] = {}
            for entry in v3_res:
                if isinstance(entry, tuple) and len(entry) == 4:
                    v3_entries[entry[0]] = entry
                elif isinstance(entry, dict) and "filename" in entry:
                    fname = str(entry["filename"])
                    sz = tuple(entry.get("size", (1024, 1024)))
                    nbytes = int(entry.get("bytes", (TEX_DIR / fname).stat().st_size))
                    v3_entries[fname] = (fname, "RGB", (int(sz[0]), int(sz[1])), nbytes)
            if v3_entries:
                results = [r for r in results if r[0] not in v3_entries]
                results.extend(v3_entries.values())
    except ImportError:
        # Ensure V3 packaging texture paths referenced in scene_types exist before pkg-atelier-v3 lands
        for fallback_name, bg_hex in (
            ("packaging_couture_m_tex.png", "#FAF5F0"),
            ("packaging_bag_xs_tex.png", "#FFE5F3"),
        ):
            fb_path = TEX_DIR / fallback_name
            if not fb_path.is_file():
                fb_img = Image.new("RGB", (512, 512), hex_rgb(bg_hex))
                record(fallback_name, fb_img, allow_pal=True, max_kb=120, dither=False)

    return results


def verify_against_scene_types() -> None:
    """Verify every texture referenced in `scene_types.build_default_materials()` exists & passes checks."""
    from scene_types import build_default_materials

    mats = build_default_materials()
    expected: set[str] = set()
    for spec in mats.values():
        for fname in (spec.texture_file, spec.normal_file, spec.orm_file):
            if fname:
                expected.add(fname)

    missing = sorted(f for f in expected if not (TEX_DIR / f).is_file())
    if missing:
        raise FileNotFoundError(f"Missing textures required by scene_types.py: {missing}")

    # Verify neon transparency invariant
    neon_path = TEX_DIR / "sign_neon_slogan.png"
    with Image.open(neon_path) as neon:
        assert neon.mode == "RGBA", f"sign_neon_slogan.png must be RGBA, got {neon.mode}"
        a_min, a_max = neon.getchannel("A").getextrema()
        assert a_min == 0 and a_max == 255, f"sign_neon_slogan.png alpha range must be (0, 255), got ({a_min}, {a_max})"

    # Verify all normal & ORM maps are full 24-bit RGB (not quantized palette)
    for fname in sorted(expected):
        if fname.endswith("_normal.png") or fname.endswith("_orm.png"):
            with Image.open(TEX_DIR / fname) as im:
                assert im.mode == "RGB", f"{fname} must be lossless RGB, got {im.mode}"

    total_bytes = sum(p.stat().st_size for p in TEX_DIR.glob("*.png"))
    total_mb = total_bytes / (1024.0 * 1024.0)
    assert total_mb < 16.0, f"Total textures size {total_mb:.2f} MB exceeds 16 MB budget!"
    print(
        f"Verification PASS: {len(expected)}/{len(expected)} scene_types textures present, "
        f"sign_neon_slogan.png RGBA alpha=(0..255), total={total_mb:.2f} MB (<16 MB)."
    )


if __name__ == "__main__":
    summary = generate_all()
    total_bytes = sum(b for _, _, _, b in summary)
    print(f"Generated {len(summary)} textures in {TEX_DIR}:")
    for fname, mode, (w, h), nbytes in summary:
        print(f"  - {fname:30s}  {mode:4s}  {w:4d}x{h:<4d}  {nbytes / 1024.0:6.1f} KB")
    print(f"Total generated size: {total_bytes / 1024.0:.1f} KB ({total_bytes / (1024.0 * 1024.0):.2f} MB)")
    verify_against_scene_types()
