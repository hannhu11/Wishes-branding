"""
WISH Pastry 3D Storefront & Interior — Procedural & Brand Texture Generator.

Generates all 13 crisp, vibrant, lightweight brand & architectural textures into
`blender-wish-store/textures/` matching the exact filenames in `scene_types.py`.

Requirements: Python 3.10+, Pillow (PIL), numpy.
Run:
    python blender-wish-store/scripts/generate_store_textures.py
"""

from __future__ import annotations

import math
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

FONT_DISPLAY_PATH = PROJECT_ROOT / "public" / "fonts" / "AButterflyOnaDaffodil.ttf"
FONT_SANS_PATH = PROJECT_ROOT / "public" / "fonts" / "Epilogue-VariableFont_wght.ttf"
LOGO_PATH = PROJECT_ROOT / "public" / "brand" / "wish-logo.png"
LOYALTY_CARD_PATH = PROJECT_ROOT / "đồ án" / "thẻ tích điểm_trước_90x54.png"
CAMPAIGN_1_PATH = PROJECT_ROOT / "Wishes" / "Hình" / "Campaign" / "W0625.jpg"
CAMPAIGN_2_PATH = PROJECT_ROOT / "public" / "assets" / "wish-club" / "club-hero-table.jpg"

# ---------------------------------------------------------------------------
# Official WISH Palette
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
    "pink_hot": hex_rgb("#FF2E9B"),
    "pink_deep": hex_rgb("#D4167A"),
    "pink_darker": hex_rgb("#B01064"),
    "pink_soft": hex_rgb("#FE82DE"),
    "pink_blush": hex_rgb("#FFD3EE"),
    "pink_stripe": hex_rgb("#FFE4F5"),
    "cyan": hex_rgb("#00E5FF"),
    "cyan_deep": hex_rgb("#007A8C"),
    "cyan_sky": hex_rgb("#5ECAE7"),
    "cyan_box": hex_rgb("#8CE8F7"),
    "cyan_tile": hex_rgb("#82DDF2"),
    "cyan_tile_hi": hex_rgb("#9BE7F7"),
    "cyan_pale": hex_rgb("#ECFDFF"),
    "lime": hex_rgb("#CEFF05"),
    "yellow": hex_rgb("#FFF96D"),
    "gold": hex_rgb("#F7D44C"),
    "white": hex_rgb("#FFFFFF"),
    "cream": hex_rgb("#FFF9F5"),
    "terrazzo": hex_rgb("#F5ECE2"),
    "ink": hex_rgb("#1E1B18"),
    "ink_soft": hex_rgb("#4A3B32"),
    "ink_muted": hex_rgb("#6E5D53"),
    "oak": hex_rgb("#8C6B4F"),
    "brass": hex_rgb("#E3BE62"),
    "neon_bg": hex_rgb("#2A1220"),
}

# ---------------------------------------------------------------------------
# Font & Drawing Helpers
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
    """Load authentic wish-logo.png tightly cropped to its non-transparent alpha bbox."""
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
    """Return (width, height, x0, y0) of tight visual bbox."""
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
    """Draw optically centered text at (cx, cy) with optional tracking and stroke."""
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

    # Tracked glyph-by-glyph rendering for uppercase editorial subheads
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
    """Draw vertically centered text aligned left at x; return right x edge."""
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
    """Draw vertically centered text aligned right at x_right; return left x edge."""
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
    """4-point diamond star sparkle."""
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


def periodic_downsample_2x(img_2x: Image.Image, pad_2x: int = 16) -> Image.Image:
    """
    Downsample a seamlessly tileable (2W, 2H) image to (W, H) with exact periodic
    edge padding so LANCZOS filtering introduces ZERO seam discontinuities.
    """
    w2, h2 = img_2x.size
    w, h = w2 // 2, h2 // 2
    arr = np.array(img_2x, dtype=np.uint8)
    padded = np.pad(arr, ((pad_2x, pad_2x), (pad_2x, pad_2x), (0, 0)), mode="wrap")
    pil_pad = Image.fromarray(padded, mode=img_2x.mode)
    resized = pil_pad.resize((w + pad_2x, h + pad_2x), Image.Resampling.LANCZOS)
    half = pad_2x // 2
    return resized.crop((half, half, half + w, half + h))


def periodic_grain(
    h: int, w: int, seed: int, amp: float = 3.0, smooth_sigma: float = 0.8
) -> np.ndarray:
    """Generate seamlessly tileable fine surface grain in [-amp, +amp]."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    # Periodic low-pass filter in frequency domain for smooth seamless wrap
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    r2 = fx * fx + fy * fy
    filt = np.exp(-2.0 * (math.pi ** 2) * (smooth_sigma ** 2) * r2)
    smooth = np.fft.ifft2(np.fft.fft2(noise) * filt).real
    std = float(np.std(smooth)) or 1.0
    return (smooth / std) * amp


def save_optimized_png(
    img: Image.Image,
    path: Path,
    *,
    max_kb: int = 440,
    allow_palette_fallback: bool = True,
    dither_fallback: bool = True,
) -> int:
    """Save crisp RGB PNG under max_kb with lossless priority and clean fallback."""
    rgb = img.convert("RGB")
    rgb.save(path, format="PNG", optimize=True, compress_level=9)
    size_bytes = path.stat().st_size
    if size_bytes > max_kb * 1024 and allow_palette_fallback:
        dither = (
            Image.Dither.FLOYDSTEINBERG if dither_fallback else Image.Dither.NONE
        )
        pal = rgb.quantize(
            colors=256, method=Image.Quantize.FASTOCTREE, dither=dither
        )
        pal.save(path, format="PNG", optimize=True, compress_level=9)
        size_bytes = path.stat().st_size
    return size_bytes


# ---------------------------------------------------------------------------
# 1. sign_main_fascia.png (1600x320)
# ---------------------------------------------------------------------------


def make_sign_main_fascia() -> Image.Image:
    W, H = 1600, 320
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#FFFFFF"))
    d = ImageDraw.Draw(im)

    # Crisp #FF2E9B outer trim border + delicate pastel blush inner rule
    pad = 12 * S
    border_w = 10 * S
    d.rectangle(
        [pad, pad, W * S - pad, H * S - pad],
        outline=COLORS["pink_hot"],
        width=border_w,
    )
    inner_pad = 28 * S
    d.rectangle(
        [inner_pad, inner_pad, W * S - inner_pad, H * S - inner_pad],
        outline=COLORS["pink_blush"],
        width=3 * S,
    )

    # Corner boutique pink-and-cyan diamond medallions
    for cx, cy in [
        (inner_pad, inner_pad),
        (W * S - inner_pad, inner_pad),
        (inner_pad, H * S - inner_pad),
        (W * S - inner_pad, H * S - inner_pad),
    ]:
        draw_star(d, cx, cy, 11 * S, fill=COLORS["pink_hot"], points=4, inner_ratio=0.38)
        draw_star(d, cx, cy, 5 * S, fill=COLORS["yellow"], points=4, inner_ratio=0.38)

    # Load authentic wish-logo.png cropped cleanly
    logo = load_wish_logo()
    logo_h = int(178 * S)
    logo_w = int(round(logo.width * (logo_h / logo.height)))
    logo_resized = logo.resize((logo_w, logo_h), Image.Resampling.LANCZOS)

    # Typography sizing & exact lockup centering
    f_slogan = load_display_font(76 * S)
    f_sub = load_sans_font(23 * S, weight="Bold")
    slogan_text = "Make a Wish. Take a Bite."
    sub_text = "EST. 2026  •  PHAN HUY ICH, GO VAP"
    sub_tracking = 3.2 * S

    sw, sh, _, _ = text_size(f_slogan, slogan_text)
    sub_adv = sum(f_sub.getlength(c) for c in sub_text) + sub_tracking * (len(sub_text) - 1)
    text_block_w = max(sw, sub_adv)

    divider_gap = 64 * S
    total_lockup_w = logo_w + divider_gap + text_block_w
    left_x = (W * S - total_lockup_w) / 2.0

    # Paste authentic WISH logo on left of lockup
    logo_x = int(round(left_x))
    logo_y = int(round((H * S - logo_h) / 2.0 - 2 * S))
    im.alpha_composite(logo_resized, (logo_x, logo_y))

    # Slender pastel divider + bright cyan/yellow star accent
    div_x = left_x + logo_w + divider_gap / 2.0
    d.line(
        [(div_x, 76 * S), (div_x, H * S - 76 * S)],
        fill=COLORS["pink_blush"],
        width=3 * S,
    )
    draw_star(
        d,
        div_x,
        H * S / 2.0,
        15 * S,
        fill=COLORS["cyan"],
        outline=COLORS["white"],
        outline_w=2 * S,
        points=5,
        rot_deg=-90,
    )
    draw_star(
        d,
        div_x,
        H * S / 2.0,
        7 * S,
        fill=COLORS["yellow"],
        points=5,
        rot_deg=-90,
    )

    # Right text block centered vertically
    text_cx = left_x + logo_w + divider_gap + text_block_w / 2.0
    slogan_cy = H * S * 0.42
    sub_cy = H * S * 0.72

    # Soft blush offset drop shadow + bold saturated cursive lettering for street legibility
    draw_text_centered(
        d,
        text_cx + 3 * S,
        slogan_cy + 4 * S,
        slogan_text,
        f_slogan,
        COLORS["pink_blush"],
        stroke_width=2 * S,
        stroke_fill=COLORS["pink_blush"],
    )
    draw_text_centered(
        d,
        text_cx,
        slogan_cy,
        slogan_text,
        f_slogan,
        COLORS["pink_hot"],
        stroke_width=2 * S,
        stroke_fill=COLORS["pink_deep"],
    )
    draw_text_centered(
        d, text_cx, sub_cy, sub_text, f_sub, COLORS["cyan_deep"], tracking=sub_tracking
    )

    # Whimsical flanking pastel stars on outer left and right ends
    flank_stars = [
        (96 * S, 118 * S, 20 * S, COLORS["yellow"], COLORS["pink_hot"], 5, -12),
        (134 * S, 212 * S, 14 * S, COLORS["cyan"], None, 4, 0),
        (78 * S, 224 * S, 9 * S, COLORS["pink_soft"], None, 5, 18),
        (W * S - 96 * S, 122 * S, 20 * S, COLORS["cyan"], COLORS["cyan_deep"], 5, 14),
        (W * S - 134 * S, 214 * S, 15 * S, COLORS["yellow"], COLORS["pink_hot"], 4, 0),
        (W * S - 78 * S, 222 * S, 10 * S, COLORS["pink_hot"], None, 5, -18),
    ]
    for sx, sy, sr, col, out_c, pts, rot in flank_stars:
        draw_star(
            d,
            sx,
            sy,
            sr,
            fill=col,
            outline=out_c,
            outline_w=2 * S if out_c else 0,
            points=pts,
            rot_deg=-90 + rot,
        )

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# 2. sign_neon_slogan.png (1024x320)
# ---------------------------------------------------------------------------


def make_sign_neon_slogan() -> Image.Image:
    W, H = 1024, 320
    # Deep blush-plum translucent acrylic glow card with warm central magenta aura
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W * 0.5) / (W * 0.46)
    ny = (yy - H * 0.5) / (H * 0.52)
    dist = np.sqrt(nx * nx + ny * ny)
    radial = np.clip(1.0 - dist * 0.72, 0.0, 1.0) ** 1.7

    bg_dark = np.array([42, 18, 32], dtype=np.float32)   # #2A1220
    bg_glow = np.array([112, 26, 74], dtype=np.float32)  # rich warm rose glow
    bg = bg_dark[None, None, :] + (bg_glow - bg_dark)[None, None, :] * radial[:, :, None]
    base = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # Helper to add multi-pass neon layer (additive/alpha glow + hot white core)
    def add_neon_element(
        canvas: Image.Image,
        draw_fn,
        glow_rgb: RGB,
        mid_rgb: RGB,
        core_rgb: RGB,
        radii: Tuple[int, int, int] = (20, 8, 2),
    ) -> Image.Image:
        # Render crisp element on a 2x alpha mask then downsample for smooth edges
        mask_2x = Image.new("L", (W * 2, H * 2), 0)
        dm = ImageDraw.Draw(mask_2x)
        draw_fn(dm, 2)
        mask = mask_2x.resize((W, H), Image.Resampling.LANCZOS)

        # Wide saturated aura
        aura = mask.filter(ImageFilter.GaussianBlur(radius=radii[0]))
        aura_arr = np.array(aura, dtype=np.float32)
        aura_alpha = np.clip(aura_arr * 2.1, 0, 255).astype(np.uint8)
        layer_wide = Image.new("RGBA", (W, H), glow_rgb + (0,))
        layer_wide.putalpha(Image.fromarray(aura_alpha, mode="L"))

        # Mid bright halo
        mid = mask.filter(ImageFilter.GaussianBlur(radius=radii[1]))
        mid_arr = np.array(mid, dtype=np.float32)
        mid_alpha = np.clip(mid_arr * 1.65, 0, 255).astype(np.uint8)
        layer_mid = Image.new("RGBA", (W, H), mid_rgb + (0,))
        layer_mid.putalpha(Image.fromarray(mid_alpha, mode="L"))

        # Tight tube bloom
        tight = mask.filter(ImageFilter.GaussianBlur(radius=radii[2]))
        layer_tight = Image.new("RGBA", (W, H), mid_rgb + (0,))
        layer_tight.putalpha(tight)

        # Crisp hot white filament core
        layer_core = Image.new("RGBA", (W, H), core_rgb + (0,))
        layer_core.putalpha(mask)

        out = Image.alpha_composite(canvas, layer_wide)
        out = Image.alpha_composite(out, layer_mid)
        out = Image.alpha_composite(out, layer_tight)
        out = Image.alpha_composite(out, layer_core)
        return out

    # Subtle glowing rounded neon border tube
    def draw_border(dm: ImageDraw.ImageDraw, S: int) -> None:
        m = 20 * S
        dm.rounded_rectangle(
            [m, m, W * S - m, H * S - m], radius=28 * S, outline=200, width=4 * S
        )

    base = add_neon_element(
        base,
        draw_border,
        glow_rgb=COLORS["pink_hot"],
        mid_rgb=hex_rgb("#FF6CC0"),
        core_rgb=hex_rgb("#FFD8EE"),
        radii=(14, 5, 1),
    )

    # Main glowing calligraphy: 'Make a Wish. Take a Bite.'
    def draw_slogan(dm: ImageDraw.ImageDraw, S: int) -> None:
        f = load_display_font(78 * S)
        # Slightly thicken tube stroke via subtle 1px stroke_width so neon filament reads bold
        text = "Make a Wish. Take a Bite."
        w, h, x0, y0 = text_size(f, text)
        tx = (W * S - w) / 2.0 - x0
        ty = (H * S - h) / 2.0 - y0
        dm.text((tx, ty), text, font=f, fill=255, stroke_width=2 * S, stroke_fill=255)

    base = add_neon_element(
        base,
        draw_slogan,
        glow_rgb=COLORS["pink_hot"],
        mid_rgb=hex_rgb("#FF66BA"),
        core_rgb=COLORS["white"],
        radii=(22, 9, 2),
    )

    # Flanking cyan neon stars (#00E5FF)
    def draw_cyan_stars(dm: ImageDraw.ImageDraw, S: int) -> None:
        draw_star(dm, 90 * S, 118 * S, 24 * S, fill=255, points=5, rot_deg=-102)
        dm.polygon(sparkle4_poly(132 * S, 214 * S, 15 * S, 19 * S), fill=255)
        draw_star(dm, W * S - 90 * S, 200 * S, 23 * S, fill=255, points=5, rot_deg=-76)
        dm.polygon(sparkle4_poly(W * S - 134 * S, 102 * S, 14 * S, 18 * S), fill=255)

    base = add_neon_element(
        base,
        draw_cyan_stars,
        glow_rgb=COLORS["cyan"],
        mid_rgb=hex_rgb("#7CF2FF"),
        core_rgb=COLORS["white"],
        radii=(16, 6, 2),
    )

    # Flanking warm yellow neon stars (#FFF96D)
    def draw_yellow_stars(dm: ImageDraw.ImageDraw, S: int) -> None:
        draw_star(dm, 74 * S, 210 * S, 16 * S, fill=255, points=5, rot_deg=-80)
        dm.polygon(sparkle4_poly(238 * S, 64 * S, 12 * S, 15 * S), fill=255)
        draw_star(dm, W * S - 76 * S, 108 * S, 17 * S, fill=255, points=5, rot_deg=-98)
        dm.polygon(sparkle4_poly(W * S - 242 * S, 254 * S, 12 * S, 15 * S), fill=255)

    base = add_neon_element(
        base,
        draw_yellow_stars,
        glow_rgb=COLORS["yellow"],
        mid_rgb=hex_rgb("#FFFBA8"),
        core_rgb=COLORS["white"],
        radii=(14, 5, 1),
    )

    return base.convert("RGB")


# ---------------------------------------------------------------------------
# 3. sign_menu_board.png (1024x1280)
# ---------------------------------------------------------------------------


def make_sign_menu_board() -> Image.Image:
    W, H = 1024, 1280
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#FFF9F5"))
    d = ImageDraw.Draw(im)

    # --- Top Striped Header Banner (y = 0 .. 196) ---
    header_h = 190 * S
    n_stripes = 16
    stripe_w = (W * S) / n_stripes
    for i in range(n_stripes):
        x0 = int(round(i * stripe_w))
        x1 = int(round((i + 1) * stripe_w))
        col = COLORS["pink_hot"] if i % 2 == 0 else hex_rgb("#FF5EB2")
        d.rectangle([x0, 0, x1, header_h], fill=col)

    # Scalloped valance bottom edge along header
    n_scallops = 20
    sc_w = (W * S) / n_scallops
    sc_r = sc_w * 0.52
    for i in range(n_scallops):
        cx = (i + 0.5) * sc_w
        cy = header_h
        d.ellipse(
            [cx - sc_r, cy - sc_r, cx + sc_r, cy + sc_r],
            fill=COLORS["pink_hot"] if i % 2 == 0 else hex_rgb("#FF5EB2"),
        )
    # Crisp white stitching trim line just above scallops
    d.line([(0, header_h - 8 * S), (W * S, header_h - 8 * S)], fill=COLORS["pink_blush"], width=3 * S)

    # White WISH script logo centered in header
    logo_w_img = load_wish_logo(recolor=COLORS["white"])
    logo_shadow = load_wish_logo(recolor=COLORS["pink_darker"])
    lh = 98 * S
    lw = int(round(logo_w_img.width * (lh / logo_w_img.height)))
    logo_w_res = logo_w_img.resize((lw, lh), Image.Resampling.LANCZOS)
    logo_s_res = logo_shadow.resize((lw, lh), Image.Resampling.LANCZOS)
    lx = (W * S - lw) // 2
    ly = 24 * S
    im.alpha_composite(logo_s_res, (lx + 3 * S, ly + 4 * S))
    im.alpha_composite(logo_w_res, (lx, ly))

    # Subtitle pill inside header
    f_hdr_sub = load_sans_font(20 * S, weight="Bold")
    pill_w, pill_h = 440 * S, 36 * S
    px0 = (W * S - pill_w) // 2
    py0 = 136 * S
    d.rounded_rectangle(
        [px0, py0, px0 + pill_w, py0 + pill_h],
        radius=18 * S,
        fill=COLORS["white"],
    )
    draw_text_centered(
        d,
        W * S / 2.0,
        py0 + pill_h / 2.0,
        "BOUTIQUE MENU  •  GO VAP",
        f_hdr_sub,
        COLORS["pink_deep"],
        tracking=2.4 * S,
    )

    # Header stars
    draw_star(d, 110 * S, 90 * S, 24 * S, fill=COLORS["yellow"], points=5, rot_deg=-100)
    draw_star(d, 174 * S, 134 * S, 14 * S, fill=COLORS["cyan"], points=4)
    draw_star(d, W * S - 110 * S, 90 * S, 24 * S, fill=COLORS["cyan"], points=5, rot_deg=-80)
    draw_star(d, W * S - 174 * S, 134 * S, 14 * S, fill=COLORS["yellow"], points=4)

    # Outer cream-body boutique frame border (starts cleanly under striped header)
    d.line([(16 * S, header_h), (16 * S, H * S - 16 * S)], fill=COLORS["pink_hot"], width=6 * S)
    d.line([(W * S - 16 * S, header_h), (W * S - 16 * S, H * S - 16 * S)], fill=COLORS["pink_hot"], width=6 * S)
    d.line([(13 * S, H * S - 16 * S), (W * S - 13 * S, H * S - 16 * S)], fill=COLORS["pink_hot"], width=6 * S)
    d.rectangle(
        [28 * S, 224 * S, W * S - 28 * S, H * S - 28 * S],
        outline=COLORS["pink_blush"],
        width=3 * S,
    )

    # Fonts for menu body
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
        """Render a section heading + menu rows with dotted leaders; return bottom y."""
        # Mini star + section title
        star_out = COLORS["pink_hot"] if accent_star == COLORS["yellow"] else COLORS["cyan_deep"]
        draw_star(
            d,
            col_x0 + 13 * S,
            y_top + 22 * S,
            13 * S,
            fill=accent_star,
            outline=star_out,
            outline_w=2 * S,
            points=5,
        )
        draw_text_left(d, col_x0 + 36 * S, y_top + 22 * S, title, f_sec, COLORS["pink_deep"])

        # Crisp pastel underline rule
        rule_y = y_top + 56 * S
        d.line([(col_x0, rule_y), (col_x1, rule_y)], fill=COLORS["pink_hot"], width=3 * S)
        d.line([(col_x0, rule_y + 5 * S), (col_x1, rule_y + 5 * S)], fill=COLORS["pink_blush"], width=2 * S)

        y = rule_y + 42 * S
        row_step = 74 * S
        for name, size_note, price in items:
            # Item title
            right_of_name = draw_text_left(d, col_x0, y, name, f_item, COLORS["ink"])
            if size_note:
                right_of_name = draw_text_left(
                    d, right_of_name + 10 * S, y + 1 * S, size_note, f_meta, COLORS["cyan_deep"]
                )
            # Price right-aligned
            left_of_price = draw_text_right(d, col_x1, y, price, f_price, COLORS["pink_deep"])

            # Dotted leader between name and price
            dot_x = right_of_name + 14 * S
            dot_end = left_of_price - 14 * S
            while dot_x < dot_end:
                d.ellipse(
                    [dot_x - 2 * S, y + 4 * S, dot_x + 2 * S, y + 8 * S],
                    fill=COLORS["pink_blush"],
                )
                dot_x += 11 * S

            # Subtle row divider hairline
            d.line(
                [(col_x0, y + 32 * S), (col_x1, y + 32 * S)],
                fill=hex_rgb("#F4E4EC"),
                width=1 * S,
            )
            y += row_step
        return y

    # Vertical center rule separating 2 columns
    col_mid = W * S / 2.0
    d.line([(col_mid, 252 * S), (col_mid, 988 * S)], fill=COLORS["pink_blush"], width=3 * S)

    left_x0, left_x1 = 56 * S, col_mid - 32 * S
    right_x0, right_x1 = col_mid + 32 * S, W * S - 56 * S

    # Left Column: Celebration Cakes + Petite Cakes
    y_l = draw_section(
        left_x0,
        left_x1,
        252 * S,
        "Celebration Cakes",
        COLORS["yellow"],
        [
            ("Melon Cheesecake", "18cm", "450k"),
            ("Signature Banoffee", "20cm", "400k"),
        ],
    )
    draw_section(
        left_x0,
        left_x1,
        y_l + 28 * S,
        "Petite Cakes",
        COLORS["cyan"],
        [
            ("Banoffee tux cat", "10cm", "280k"),
            ("Mewi Cheesecake", "12cm", "300k"),
            ("Banoffee Slice", "", "90k"),
            ("Cheesecake Slice", "", "85k"),
        ],
    )

    # Right Column: Combo + Daily Bakes + Freshness Badge
    y_r = draw_section(
        right_x0,
        right_x1,
        252 * S,
        "Combo",
        COLORS["cyan"],
        [
            ("Combo 3 Tart", "", "120k"),
            ("Wishes Cookie Box", "", "120k"),
        ],
    )
    y_r2 = draw_section(
        right_x0,
        right_x1,
        y_r + 28 * S,
        "Daily Bakes",
        COLORS["yellow"],
        [
            ("Cinnamon Roll", "", "55k"),
            ("Tart", "", "45k"),
            ("Wishes Cookie", "", "25k"),
        ],
    )

    # Balancing sweet boutique info card below Daily Bakes
    badge_y0 = y_r2 + 22 * S
    badge_y1 = 982 * S
    d.rounded_rectangle(
        [right_x0, badge_y0, right_x1, badge_y1],
        radius=18 * S,
        fill=COLORS["cyan_pale"],
        outline=COLORS["cyan_tile"],
        width=3 * S,
    )
    f_badge_title = load_display_font(30 * S)
    f_badge_sub = load_sans_font(19 * S, weight="SemiBold")
    draw_text_centered(
        d,
        (right_x0 + right_x1) / 2.0,
        badge_y0 + (badge_y1 - badge_y0) * 0.36,
        "Make a Wish. Take a Bite.",
        f_badge_title,
        COLORS["pink_deep"],
    )
    draw_text_centered(
        d,
        (right_x0 + right_x1) / 2.0,
        badge_y0 + (badge_y1 - badge_y0) * 0.72,
        "Baked Fresh Daily • Open 8:00 - 21:00",
        f_badge_sub,
        COLORS["cyan_deep"],
    )

    # --- Bottom Full-Width Wish Club Feature Card (y = 1018 .. 1226) ---
    wc_x0, wc_y0, wc_x1, wc_y1 = 54 * S, 1018 * S, W * S - 54 * S, 1228 * S
    d.rounded_rectangle(
        [wc_x0, wc_y0, wc_x1, wc_y1],
        radius=24 * S,
        fill=COLORS["pink_stripe"],
        outline=COLORS["pink_hot"],
        width=4 * S,
    )
    # Inner white decorative dotted border
    d.rounded_rectangle(
        [wc_x0 + 10 * S, wc_y0 + 10 * S, wc_x1 - 10 * S, wc_y1 - 10 * S],
        radius=18 * S,
        outline=COLORS["white"],
        width=2 * S,
    )

    f_wc_title = load_display_font(48 * S)
    f_wc_main = load_sans_font(28 * S, weight="Bold")
    f_wc_sub = load_sans_font(20 * S, weight="Medium")

    draw_text_centered(d, W * S / 2.0, wc_y0 + 54 * S, "Wish Club", f_wc_title, COLORS["pink_deep"])
    draw_star(d, W * S / 2.0 - 146 * S, wc_y0 + 54 * S, 16 * S, fill=COLORS["yellow"], outline=COLORS["pink_hot"], outline_w=2 * S)
    draw_star(d, W * S / 2.0 + 146 * S, wc_y0 + 54 * S, 16 * S, fill=COLORS["cyan"], outline=COLORS["cyan_deep"], outline_w=2 * S)

    draw_text_centered(
        d,
        W * S / 2.0,
        wc_y0 + 122 * S,
        "10.000đ = 1 Point  •  Ode to Wish & Wish-Chu",
        f_wc_main,
        COLORS["ink"],
    )
    draw_text_centered(
        d,
        W * S / 2.0,
        wc_y0 + 168 * S,
        "SWEET REWARDS LOYALTY  •  PHAN HUY ICH, GO VAP  •  @WISHES.PASTRY",
        f_wc_sub,
        COLORS["cyan_deep"],
        tracking=1.4 * S,
    )

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# 4. sign_aframe_street.png (640x960)
# ---------------------------------------------------------------------------


def make_sign_aframe_street() -> Image.Image:
    W, H = 640, 960
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#FFF9F5"))
    d = ImageDraw.Draw(im)

    # Soft pink border backing frame
    d.rectangle([0, 0, W * S, H * S], fill=COLORS["pink_stripe"])

    # Scalloped pastel lace border around central cream panel
    m = 36 * S
    d.rounded_rectangle(
        [m, m, W * S - m, H * S - m],
        radius=26 * S,
        fill=COLORS["cream"],
        outline=COLORS["pink_hot"],
        width=5 * S,
    )

    # Repeating lace scallops along all 4 outer edges of inner panel
    sc_r = 16 * S
    # Top & bottom lace scallops
    n_h = 17
    for i in range(n_h):
        cx = m + 20 * S + i * ((W * S - 2 * m - 40 * S) / (n_h - 1))
        for cy in (m, H * S - m):
            d.ellipse([cx - sc_r, cy - sc_r, cx + sc_r, cy + sc_r], fill=COLORS["pink_blush"], outline=COLORS["pink_hot"], width=2 * S)
            d.ellipse([cx - 4 * S, cy - 4 * S, cx + 4 * S, cy + 4 * S], fill=COLORS["white"])
    # Left & right lace scallops
    n_v = 25
    for j in range(n_v):
        cy = m + 20 * S + j * ((H * S - 2 * m - 40 * S) / (n_v - 1))
        for cx in (m, W * S - m):
            d.ellipse([cx - sc_r, cy - sc_r, cx + sc_r, cy + sc_r], fill=COLORS["pink_blush"], outline=COLORS["pink_hot"], width=2 * S)
            d.ellipse([cx - 4 * S, cy - 4 * S, cx + 4 * S, cy + 4 * S], fill=COLORS["white"])

    # Clean cream interior panel covering inner halves of scallops
    d.rounded_rectangle(
        [m + 6 * S, m + 6 * S, W * S - m - 6 * S, H * S - m - 6 * S],
        radius=20 * S,
        fill=COLORS["cream"],
        outline=COLORS["pink_blush"],
        width=3 * S,
    )

    # Top candy-stripe ribbon header inside panel
    band_x0, band_x1 = m + 28 * S, W * S - m - 28 * S
    band_y0, band_y1 = 76 * S, 134 * S
    d.rounded_rectangle(
        [band_x0, band_y0, band_x1, band_y1],
        radius=29 * S,
        fill=COLORS["pink_hot"],
    )
    f_top = load_sans_font(25 * S, weight="ExtraBold")
    draw_text_centered(
        d,
        W * S / 2.0,
        (band_y0 + band_y1) / 2.0,
        "WISH PASTRY",
        f_top,
        COLORS["white"],
        tracking=5.5 * S,
    )

    # Soft blush medallion halo behind authentic wish-logo.png
    halo_cx, halo_cy = W * S / 2.0, 290 * S
    d.ellipse(
        [halo_cx - 210 * S, halo_cy - 118 * S, halo_cx + 210 * S, halo_cy + 118 * S],
        fill=COLORS["pink_stripe"],
        outline=COLORS["pink_blush"],
        width=3 * S,
    )
    logo = load_wish_logo()
    lw = 356 * S
    lh = int(round(logo.height * (lw / logo.width)))
    logo_res = logo.resize((lw, lh), Image.Resampling.LANCZOS)
    im.alpha_composite(logo_res, (int(halo_cx - lw / 2), int(halo_cy - lh / 2)))

    # Slogan in AButterflyOnaDaffodil (bold saturated cursive for high street legibility)
    f_slogan = load_display_font(62 * S)
    draw_text_centered(
        d,
        W * S / 2.0 + 2 * S,
        476 * S + 3 * S,
        "Make a Wish.",
        f_slogan,
        COLORS["pink_blush"],
        stroke_width=2 * S,
        stroke_fill=COLORS["pink_blush"],
    )
    draw_text_centered(
        d,
        W * S / 2.0,
        476 * S,
        "Make a Wish.",
        f_slogan,
        COLORS["pink_hot"],
        stroke_width=2 * S,
        stroke_fill=COLORS["pink_deep"],
    )
    draw_text_centered(
        d,
        W * S / 2.0 + 2 * S,
        548 * S + 3 * S,
        "Take a Bite.",
        f_slogan,
        COLORS["pink_blush"],
        stroke_width=2 * S,
        stroke_fill=COLORS["pink_blush"],
    )
    draw_text_centered(
        d,
        W * S / 2.0,
        548 * S,
        "Take a Bite.",
        f_slogan,
        COLORS["pink_deep"],
        stroke_width=2 * S,
        stroke_fill=COLORS["pink_deep"],
    )

    # Cyan pastel accent pill
    pill_y0, pill_y1 = 606 * S, 654 * S
    d.rounded_rectangle(
        [96 * S, pill_y0, W * S - 96 * S, pill_y1],
        radius=24 * S,
        fill=COLORS["cyan_pale"],
        outline=COLORS["cyan_tile"],
        width=3 * S,
    )
    f_pill = load_sans_font(18 * S, weight="Bold")
    draw_text_centered(
        d,
        W * S / 2.0,
        (pill_y0 + pill_y1) / 2.0,
        "CAKES  •  TARTS  •  COOKIES  •  GIFTS",
        f_pill,
        COLORS["cyan_deep"],
        tracking=1.5 * S,
    )

    # Bottom Welcome Info Box (Hours + Address)
    box_x0, box_y0, box_x1, box_y1 = 84 * S, 690 * S, W * S - 84 * S, 876 * S
    d.rounded_rectangle(
        [box_x0, box_y0, box_x1, box_y1],
        radius=22 * S,
        fill=COLORS["white"],
        outline=COLORS["pink_blush"],
        width=4 * S,
    )
    f_open = load_sans_font(22 * S, weight="ExtraBold")
    f_hrs = load_sans_font(30 * S, weight="Bold")
    f_addr = load_sans_font(21 * S, weight="Bold")

    draw_text_centered(
        d, W * S / 2.0, box_y0 + 38 * S, "OPEN DAILY", f_open, COLORS["pink_hot"], tracking=3.0 * S
    )
    draw_text_centered(
        d, W * S / 2.0, box_y0 + 82 * S, "8:00 AM - 9:00 PM", f_hrs, COLORS["ink"]
    )
    # Star divider
    div_y = box_y0 + 118 * S
    d.line([(box_x0 + 38 * S, div_y), (W * S / 2.0 - 24 * S, div_y)], fill=COLORS["pink_blush"], width=2 * S)
    d.line([(W * S / 2.0 + 24 * S, div_y), (box_x1 - 38 * S, div_y)], fill=COLORS["pink_blush"], width=2 * S)
    draw_star(d, W * S / 2.0, div_y, 11 * S, fill=COLORS["yellow"], outline=COLORS["pink_hot"], outline_w=2 * S)

    draw_text_centered(
        d,
        W * S / 2.0,
        box_y0 + 154 * S,
        "PHAN HUY ICH, GO VAP",
        f_addr,
        COLORS["cyan_deep"],
        tracking=2.0 * S,
    )

    # Scattered whimsical pastel stars
    stars = [
        (114 * S, 184 * S, 20 * S, COLORS["yellow"], COLORS["pink_hot"], 5, -12),
        (W * S - 114 * S, 188 * S, 18 * S, COLORS["cyan"], COLORS["cyan_deep"], 5, 16),
        (106 * S, 412 * S, 15 * S, COLORS["cyan"], None, 4, 0),
        (W * S - 106 * S, 416 * S, 16 * S, COLORS["yellow"], COLORS["pink_hot"], 4, 0),
        (104 * S, 558 * S, 13 * S, COLORS["pink_soft"], None, 5, 22),
        (W * S - 102 * S, 552 * S, 14 * S, COLORS["lime"], COLORS["cyan_deep"], 5, -18),
    ]
    for sx, sy, sr, col, out_c, pts, rot in stars:
        draw_star(
            d,
            sx,
            sy,
            sr,
            fill=col,
            outline=out_c,
            outline_w=2 * S if out_c else 0,
            points=pts,
            rot_deg=-90 + rot,
        )

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# 5. wall_pink_stripes.png (512x512, seamlessly tileable)
# ---------------------------------------------------------------------------


def make_wall_pink_stripes() -> Image.Image:
    W, H = 512, 512
    n_stripes = 8  # Exact 64px per stripe
    stripe_w = W // n_stripes
    arr = np.zeros((H, W, 3), dtype=np.float32)

    c0 = np.array(COLORS["pink_stripe"], dtype=np.float32)  # #FFE4F5
    c1 = np.array(COLORS["pink_blush"], dtype=np.float32)   # #FFD3EE
    sheen = np.array([255.0, 240.0, 249.0], dtype=np.float32)

    for i in range(n_stripes):
        x0 = i * stripe_w
        x1 = (i + 1) * stripe_w
        arr[:, x0:x1, :] = c0 if i % 2 == 0 else c1
        # Delicate 1px satin wallpaper seam highlight
        arr[:, x0 : x0 + 1, :] = arr[:, x0 : x0 + 1, :] * 0.72 + sheen * 0.28

    # Subtle periodic linen/matte paper weave
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    weave = (
        np.sin(2.0 * math.pi * xx * (W / 4.0) / W) * 0.6
        + np.sin(2.0 * math.pi * yy * (H / 6.0) / H) * 0.6
    )
    grain = periodic_grain(H, W, seed=105, amp=1.6, smooth_sigma=1.0)
    arr += (weave + grain)[:, :, None]

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


# ---------------------------------------------------------------------------
# 6. wall_facade_stripes.png (512x512, seamlessly tileable)
# ---------------------------------------------------------------------------


def make_wall_facade_stripes() -> Image.Image:
    W, H = 512, 512
    n_stripes = 8  # Exact 64px per stripe: 4 hot pink + 4 white alternating
    stripe_w = W // n_stripes
    arr = np.zeros((H, W, 3), dtype=np.float32)

    c_pink = np.array(COLORS["pink_hot"], dtype=np.float32)  # #FF2E9B
    c_white = np.array(COLORS["white"], dtype=np.float32)    # #FFFFFF

    for i in range(n_stripes):
        x0 = i * stripe_w
        x1 = (i + 1) * stripe_w
        arr[:, x0:x1, :] = c_pink if i % 2 == 0 else c_white

    # Subtle periodic fabric/canvas/exterior paint micro-grain (keeps whites bright & pinks vivid)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    canvas_weave = (
        np.sin(2.0 * math.pi * xx * 64.0 / W) * 1.1
        + np.sin(2.0 * math.pi * yy * 64.0 / H) * 1.1
    )
    grain = periodic_grain(H, W, seed=206, amp=2.2, smooth_sigma=0.9)
    arr += (canvas_weave + grain)[:, :, None]

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


# ---------------------------------------------------------------------------
# 7. wall_aqua_tiles.png (512x512, seamlessly tileable)
# ---------------------------------------------------------------------------


def make_wall_aqua_tiles() -> Image.Image:
    W, H = 512, 512
    cols, rows = 6, 3  # 6 columns x 3 stacked vertical ceramic tiles matching wish-govap-store.jpg
    grout_rgb = np.array(hex_rgb("#E8F9FD"), dtype=np.float32)
    grout_hi = np.array(COLORS["white"], dtype=np.float32)

    arr = np.broadcast_to(grout_rgb, (H, W, 3)).copy()
    # Slight grout texture
    arr += periodic_grain(H, W, seed=307, amp=2.0, smooth_sigma=0.8)[:, :, None]

    # Exact grid boundaries wrapping seamlessly at 0 and 512
    xs = [int(round(i * W / cols)) for i in range(cols + 1)]
    ys = [int(round(j * H / rows)) for j in range(rows + 1)]

    # Handcrafted ceramic glaze palette (#82DDF2 / #9BE7F7 natural variation)
    glaze_palette = [
        np.array(hex_rgb("#82DDF2"), dtype=np.float32),
        np.array(hex_rgb("#8EE3F5"), dtype=np.float32),
        np.array(hex_rgb("#9BE7F7"), dtype=np.float32),
        np.array(hex_rgb("#78D5EC"), dtype=np.float32),
        np.array(hex_rgb("#88E0F4"), dtype=np.float32),
        np.array(hex_rgb("#94E5F6"), dtype=np.float32),
    ]
    rng = np.random.default_rng(707)

    # 3px crisp grout lines split as 1px on left/top + 2px on right/bottom (1 + 2 = 3px across every seam)
    g_lt = 1
    g_rb = 2

    for r in range(rows):
        for c in range(cols):
            x0, x1 = xs[c] + g_lt, xs[c + 1] - g_rb
            y0, y1 = ys[r] + g_lt, ys[r + 1] - g_rb
            tw = x1 - x0
            th = y1 - y0
            if tw <= 2 or th <= 2:
                continue

            base_col = glaze_palette[(r * 5 + c * 3 + int(rng.integers(0, 6))) % len(glaze_palette)].copy()
            # Natural subtle per-tile tonal variation
            base_col += rng.uniform(-5.5, 5.5, size=3).astype(np.float32)

            ty, tx = np.mgrid[0:th, 0:tw].astype(np.float32)
            u = tx / max(1.0, tw - 1)
            v = ty / max(1.0, th - 1)

            # Soft glossy ceramic glaze gradient + organic hand-fired ripple
            phase_x = float(rng.uniform(0, 2 * math.pi))
            phase_y = float(rng.uniform(0, 2 * math.pi))
            ripple = (
                np.sin(u * math.pi * 2.0 + phase_x) * 2.2
                + np.cos(v * math.pi * 1.5 + phase_y) * 2.4
            )
            # Glossy soft vertical sheen band
            sheen = np.exp(-(((u - 0.36) / 0.24) ** 2)) * 9.5 + (1.0 - v) * 4.5

            # Subtle dark-aqua glazed edge pooling + 2px top-left glossy bevel highlight
            edge_dist = np.minimum(np.minimum(tx, tw - 1 - tx), np.minimum(ty, th - 1 - ty))
            edge_shade = np.where(edge_dist < 2.0, -7.5, np.where(edge_dist < 4.0, -2.5, 0.0))
            bevel_hi = np.where((tx <= 2.0) | (ty <= 2.0), 8.0, 0.0)

            tile = (
                base_col[None, None, :]
                + (ripple + sheen + edge_shade + bevel_hi)[:, :, None]
            )
            arr[y0:y1, x0:x1, :] = tile

    # Highlight center 1px of grout joints crisp white-aqua for clean tile separation
    for x in xs[:-1]:
        arr[:, x, :] = arr[:, x, :] * 0.55 + grout_hi * 0.45
    for y in ys[:-1]:
        arr[y, :, :] = arr[y, :, :] * 0.55 + grout_hi * 0.45

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


# ---------------------------------------------------------------------------
# 8. floor_terrazzo_cream.png (1024x1024, seamlessly tileable mod W/H)
# ---------------------------------------------------------------------------


def make_floor_terrazzo_cream() -> Image.Image:
    W, H = 1024, 1024
    S = 2
    W2, H2 = W * S, H * S

    # Warm cream terrazzo cement matrix (#F5ECE2)
    base_col = np.array(COLORS["terrazzo"], dtype=np.float32)
    mat = np.broadcast_to(base_col, (H2, W2, 3)).copy()

    # Subtle seamless cement mottling & fine sand aggregate
    mat += periodic_grain(H2, W2, seed=801, amp=3.2, smooth_sigma=9.0)[:, :, None]
    mat += periodic_grain(H2, W2, seed=802, amp=2.4, smooth_sigma=1.6)[:, :, None]
    canvas = Image.fromarray(np.clip(mat, 0, 255).astype(np.uint8), mode="RGB")
    d = ImageDraw.Draw(canvas)

    rng = np.random.default_rng(2026)

    # Balanced boutique terrazzo aggregate palette: warm neutrals + WISH pink/cyan/oak/lime flecks
    chip_palette: List[Tuple[RGB, float]] = [
        (hex_rgb("#E5D5C5"), 0.17),  # warm sand stone
        (hex_rgb("#D6C2AE"), 0.14),  # taupe pebble
        (hex_rgb("#FBF5EE"), 0.08),  # ivory marble
        (hex_rgb("#8C6B4F"), 0.14),  # warm oak brown
        (hex_rgb("#A98464"), 0.10),  # light caramel stone
        (hex_rgb("#6F523A"), 0.05),  # espresso fleck
        (hex_rgb("#FF2E9B"), 0.07),  # WISH hot pink
        (hex_rgb("#FE82DE"), 0.07),  # WISH pastel pink
        (hex_rgb("#FFB5DE"), 0.04),  # blush pink
        (hex_rgb("#00E5FF"), 0.04),  # WISH cyan
        (hex_rgb("#82DDF2"), 0.06),  # sky aqua
        (hex_rgb("#CEFF05"), 0.02),  # WISH lime accent
        (hex_rgb("#EFE47A"), 0.02),  # warm butter yellow
    ]
    colors_list = [c for c, _ in chip_palette]
    weights = np.array([w for _, w in chip_palette], dtype=np.float64)
    weights /= weights.sum()

    def draw_toroidal_chip(
        cx: float,
        cy: float,
        rad_min: float,
        rad_max: float,
        n_verts: int,
        col: RGB,
    ) -> None:
        # Organic irregular faceted stone polygon
        angles = np.sort(rng.uniform(0.0, 2.0 * math.pi, size=n_verts))
        elong = float(rng.uniform(0.62, 1.45))
        rot = float(rng.uniform(0.0, math.pi))
        cr, sr = math.cos(rot), math.sin(rot)

        local_pts: List[Tuple[float, float]] = []
        for ang in angles:
            r = float(rng.uniform(rad_min, rad_max))
            lx = r * math.cos(ang) * elong
            ly = r * math.sin(ang)
            rx = lx * cr - ly * sr
            ry = lx * sr + ly * cr
            local_pts.append((rx, ry))

        # Slight natural mineral tone jitter
        jitter = rng.integers(-8, 9, size=3)
        c_final = tuple(int(np.clip(col[k] + int(jitter[k]), 0, 255)) for k in range(3))

        # Wrap seamlessly across all 9 toroidal copies if near border
        max_r = rad_max * 1.6
        ox_list = [0]
        if cx < max_r:
            ox_list.append(W2)
        elif cx > W2 - max_r:
            ox_list.append(-W2)
        oy_list = [0]
        if cy < max_r:
            oy_list.append(H2)
        elif cy > H2 - max_r:
            oy_list.append(-H2)

        for ox in ox_list:
            for oy in oy_list:
                pts = [(cx + ox + px, cy + oy + py) for px, py in local_pts]
                d.polygon(pts, fill=c_final)

    # 3 tiers of terrazzo chips (drawn coarse -> fine so small mineral grains sit naturally)
    tiers = [
        (165, 11.0 * S, 24.0 * S, 6, 8),   # Large stone chips
        (460, 5.5 * S, 12.5 * S, 5, 7),    # Medium terrazzo chips
        (980, 2.0 * S, 5.5 * S, 4, 6),     # Fine mineral speckles
    ]
    for count, r_lo, r_hi, v_lo, v_hi in tiers:
        idx_choices = rng.choice(len(colors_list), size=count, p=weights)
        for idx in idx_choices:
            cx = float(rng.uniform(0.0, W2))
            cy = float(rng.uniform(0.0, H2))
            nv = int(rng.integers(v_lo, v_hi + 1))
            draw_toroidal_chip(cx, cy, r_lo, r_hi, nv, colors_list[int(idx)])

    return periodic_downsample_2x(canvas, pad_2x=24)


# ---------------------------------------------------------------------------
# 9. box_house_pink_tex.png (512x512)
# ---------------------------------------------------------------------------


def make_box_house_pink_tex() -> Image.Image:
    W, H = 512, 512
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#FFFFFF"))
    d = ImageDraw.Draw(im)

    # Vertical #FFFFFF & sky-cyan (#8CE8F7 / #00E5FF) stripes matching Size L packaging
    n_stripes = 12
    sw = (W * S) / n_stripes
    for i in range(n_stripes):
        x0 = int(round(i * sw))
        x1 = int(round((i + 1) * sw))
        if i % 2 == 1:
            d.rectangle([x0, 0, x1, H * S], fill=COLORS["cyan_box"])
            # Subtle bright #00E5FF center accent stripe shimmer
            inset = int(sw * 0.22)
            d.rectangle([x0 + inset, 0, x1 - inset, H * S], fill=hex_rgb("#5CE4FA"))

    # Scalloped top pink border (#FF2E9B)
    top_h = 84 * S
    d.rectangle([0, 0, W * S, top_h], fill=COLORS["pink_hot"])
    n_sc = 10
    sc_w = (W * S) / n_sc
    sc_r = sc_w * 0.54
    for i in range(n_sc):
        cx = (i + 0.5) * sc_w
        d.ellipse([cx - sc_r, top_h - sc_r, cx + sc_r, top_h + sc_r], fill=COLORS["pink_hot"])
    # Delicate white scalloped edge dots
    for i in range(n_sc):
        cx = (i + 0.5) * sc_w
        d.ellipse([cx - 5 * S, top_h + 4 * S, cx + 5 * S, top_h + 14 * S], fill=COLORS["white"])

    # Small white WISH logo centered in pink top band
    logo_w_img = load_wish_logo(recolor=COLORS["white"])
    lh = 52 * S
    lw = int(round(logo_w_img.width * (lh / logo_w_img.height)))
    im.alpha_composite(
        logo_w_img.resize((lw, lh), Image.Resampling.LANCZOS),
        ((W * S - lw) // 2, 16 * S),
    )

    # Top-left tiny 'EST. 2026 WISH' stamp like packaging-size-l.png
    f_tiny = load_sans_font(12 * S, weight="Bold")
    d.text((18 * S, 122 * S), "EST. 2026", font=f_tiny, fill=COLORS["pink_deep"])
    d.text((18 * S, 138 * S), "WISH", font=f_tiny, fill=COLORS["pink_hot"])

    # Centered tiny white arched house window + lime-yellow mini awning + gold star
    win_cx, win_cy = W * S / 2.0, 260 * S
    win_w, win_h = 156 * S, 164 * S
    wx0, wx1 = win_cx - win_w / 2.0, win_cx + win_w / 2.0
    wy_arch = win_cy - win_h / 2.0
    wy_bot = win_cy + win_h / 2.0
    arch_r = win_w / 2.0

    # Window outer blush shadow + crisp white arch fill + hot pink trim
    d.pieslice([wx0 - 6 * S, wy_arch - 6 * S, wx1 + 6 * S, wy_arch + win_w + 6 * S], 180, 360, fill=COLORS["pink_hot"])
    d.rectangle([wx0 - 6 * S, wy_arch + arch_r, wx1 + 6 * S, wy_bot + 6 * S], fill=COLORS["pink_hot"])

    d.pieslice([wx0, wy_arch, wx1, wy_arch + win_w], 180, 360, fill=COLORS["white"])
    d.rectangle([wx0, wy_arch + arch_r, wx1, wy_bot], fill=COLORS["white"])

    # Window mullions (sweet cottage pane lines)
    d.line([(win_cx, wy_arch + 12 * S), (win_cx, wy_bot - 12 * S)], fill=COLORS["pink_blush"], width=4 * S)
    d.line([(wx0 + 14 * S, win_cy + 14 * S), (wx1 - 14 * S, win_cy + 14 * S)], fill=COLORS["pink_blush"], width=4 * S)

    # Bright gold star perched inside/above window arch
    draw_star(
        d,
        win_cx,
        wy_arch + arch_r * 0.85,
        32 * S,
        fill=COLORS["gold"],
        outline=COLORS["pink_hot"],
        outline_w=3 * S,
        points=5,
    )
    draw_star(d, win_cx, wy_arch + arch_r * 0.85, 16 * S, fill=COLORS["yellow"], points=5)

    # Lime-green scalloped sill strip under window (signature detail from packaging-size-l.png!)
    sill_y = wy_bot + 8 * S
    d.rounded_rectangle(
        [wx0 - 16 * S, sill_y, wx1 + 16 * S, sill_y + 16 * S],
        radius=8 * S,
        fill=COLORS["lime"],
        outline=COLORS["cyan_deep"],
        width=2 * S,
    )

    # Flanking playful stars & pastel dots
    draw_star(d, 96 * S, 232 * S, 20 * S, fill=COLORS["yellow"], outline=COLORS["pink_hot"], outline_w=2 * S)
    draw_star(d, 108 * S, 318 * S, 14 * S, fill=COLORS["pink_hot"], points=5, rot_deg=-70)
    draw_star(d, W * S - 96 * S, 224 * S, 21 * S, fill=COLORS["pink_soft"], outline=COLORS["pink_hot"], outline_w=2 * S)
    draw_star(d, W * S - 108 * S, 322 * S, 15 * S, fill=COLORS["lime"], outline=COLORS["cyan_deep"], outline_w=2 * S)

    # Crisp white ribbon pill near bottom for slogan 'Make a wish. Take a bite.'
    pil_y0, pil_y1 = 398 * S, 456 * S
    d.rounded_rectangle(
        [44 * S, pil_y0, W * S - 44 * S, pil_y1],
        radius=28 * S,
        fill=COLORS["white"],
        outline=COLORS["pink_hot"],
        width=3 * S,
    )
    f_box_slogan = load_display_font(38 * S)
    draw_text_centered(
        d, W * S / 2.0, (pil_y0 + pil_y1) / 2.0, "Make a wish. Take a bite.", f_box_slogan, COLORS["pink_hot"]
    )

    # Bottom hot pink base border stripe
    d.rectangle([0, H * S - 28 * S, W * S, H * S], fill=COLORS["pink_hot"])
    for i in range(16):
        dx = (i + 0.5) * (W * S / 16.0)
        d.ellipse([dx - 5 * S, H * S - 19 * S, dx + 5 * S, H * S - 9 * S], fill=COLORS["yellow"])

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# 10. box_house_blue_tex.png (512x512)
# ---------------------------------------------------------------------------


def make_box_house_blue_tex() -> Image.Image:
    W, H = 512, 512
    S = 2
    im = Image.new("RGBA", (W * S, H * S), hex_rgba("#5ECAE7"))
    d = ImageDraw.Draw(im)

    # Regular whimsical #FFF96D polka-dot backdrop across sky cyan field
    dot_step = 48 * S
    for row in range(12):
        for col in range(12):
            cx = col * dot_step + (dot_step / 2.0 if row % 2 else 0.0)
            cy = row * dot_step + 24 * S
            if 56 * S < cy < H * S - 52 * S:
                r = 7.5 * S if (row + col) % 3 != 0 else 5.0 * S
                col_dot = COLORS["yellow"] if (row + col) % 4 != 0 else hex_rgb("#9EEBF9")
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col_dot)

    # Top pink scalloped trim matching packaging-size-s-xs.png
    top_h = 54 * S
    d.rectangle([0, 0, W * S, top_h], fill=COLORS["pink_hot"])
    n_sc = 14
    sc_w = (W * S) / n_sc
    sc_r = sc_w * 0.54
    for i in range(n_sc):
        cx = (i + 0.5) * sc_w
        d.ellipse([cx - sc_r, top_h - sc_r, cx + sc_r, top_h + sc_r], fill=COLORS["pink_hot"])

    # Bottom yellow & white striped base trim (direct signature from Size XS dieline!)
    bot_y0 = H * S - 46 * S
    d.rectangle([0, bot_y0, W * S, H * S], fill=COLORS["white"])
    n_bs = 16
    bsw = (W * S) / n_bs
    for i in range(n_bs):
        if i % 2 == 0:
            d.rectangle([int(i * bsw), bot_y0, int((i + 1) * bsw), H * S], fill=COLORS["yellow"])
    d.line([(0, bot_y0), (W * S, bot_y0)], fill=COLORS["pink_hot"], width=3 * S)

    # Tiny white WISH script logo perched above winged heart crest
    logo_w_img = load_wish_logo(recolor=COLORS["white"])
    logo_sh = load_wish_logo(recolor=COLORS["cyan_deep"])
    lh = 64 * S
    lw = int(round(logo_w_img.width * (lh / logo_w_img.height)))
    lx = (W * S - lw) // 2
    ly = 90 * S
    im.alpha_composite(logo_sh.resize((lw, lh), Image.Resampling.LANCZOS), (lx + 2 * S, ly + 3 * S))
    im.alpha_composite(logo_w_img.resize((lw, lh), Image.Resampling.LANCZOS), (lx, ly))

    # --- Centerpiece: Pink-Outlined White Winged Heart Crest ---
    hcx, hcy = W * S / 2.0, 294 * S

    # Symmetrical angel wings on left & right
    def draw_wing(side: int) -> None:
        # side = -1 (left), +1 (right)
        feathers = [
            (108, -26, 72, 22, -16),
            (116, -2, 64, 20, -4),
            (104, 20, 52, 18, 10),
        ]
        for dx, dy, fw, fh, ang_deg in feathers:
            fx = hcx + side * dx * S
            fy = hcy + dy * S
            # Draw plump feather oval via polygon rotated by angle
            ang = math.radians(side * ang_deg)
            ca, sa = math.cos(ang), math.sin(ang)
            fpts = []
            for k in range(28):
                t = 2.0 * math.pi * k / 28
                lx = fw * S * 0.5 * math.cos(t)
                ly = fh * S * 0.5 * math.sin(t)
                fpts.append((fx + lx * ca - ly * sa, fy + lx * sa + ly * ca))
            d.polygon(fpts, fill=COLORS["white"])
            d.line(fpts + [fpts[0]], fill=COLORS["pink_hot"], width=4 * S, joint="curve")

    draw_wing(-1)
    draw_wing(+1)

    # Soft pink outer halo heart + crisp white inner heart with hot pink outline
    heart_outer = draw_heart_poly(hcx, hcy, 104 * S)
    heart_inner = draw_heart_poly(hcx, hcy, 94 * S)
    d.polygon(heart_outer, fill=COLORS["pink_hot"])
    d.polygon(heart_inner, fill=COLORS["white"])
    d.polygon(draw_heart_poly(hcx, hcy, 84 * S), fill=COLORS["pink_stripe"])

    # Delicate text inside the winged heart crest
    f_crest = load_display_font(28 * S)
    f_crest_sub = load_sans_font(15 * S, weight="Bold")
    draw_text_centered(d, hcx, hcy - 20 * S, "Make a Wish!", f_crest, COLORS["pink_deep"])
    draw_text_centered(d, hcx, hcy + 18 * S, "WISH PASTRY", f_crest_sub, COLORS["cyan_deep"], tracking=2.0 * S)
    draw_star(d, hcx, hcy + 46 * S, 12 * S, fill=COLORS["yellow"], outline=COLORS["pink_hot"], outline_w=2 * S)

    # Corner stars framing the crest
    draw_star(d, 74 * S, 140 * S, 18 * S, fill=COLORS["yellow"], outline=COLORS["pink_hot"], outline_w=2 * S)
    draw_star(d, W * S - 74 * S, 140 * S, 18 * S, fill=COLORS["pink_hot"], outline=COLORS["white"], outline_w=2 * S)
    draw_star(d, 82 * S, 412 * S, 15 * S, fill=COLORS["white"], outline=COLORS["pink_hot"], outline_w=2 * S)
    draw_star(d, W * S - 82 * S, 412 * S, 15 * S, fill=COLORS["yellow"], outline=COLORS["pink_hot"], outline_w=2 * S)

    return im.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# 11. card_loyalty_tex.png (512x320)
# ---------------------------------------------------------------------------


def make_card_loyalty_tex() -> Image.Image:
    W, H = 512, 320
    src = Image.open(LOYALTY_CARD_PATH).convert("RGB")
    target_aspect = W / H
    src_aspect = src.width / src.height

    if src_aspect > target_aspect:
        new_w = int(round(src.height * target_aspect))
        x0 = (src.width - new_w) // 2
        src = src.crop((x0, 0, x0 + new_w, src.height))
    else:
        new_h = int(round(src.width / target_aspect))
        y0 = (src.height - new_h) // 2
        src = src.crop((0, y0, src.width, y0 + new_h))

    out = src.resize((W, H), Image.Resampling.LANCZOS)
    out = ImageEnhance.Sharpness(out).enhance(1.12)
    return out


# ---------------------------------------------------------------------------
# 12 & 13. poster_campaign_1.png & poster_campaign_2.png (640x480)
# ---------------------------------------------------------------------------


def make_framed_campaign_poster(
    src_path: Path,
    *,
    vertical_bias: float = 0.5,
    color_boost: float = 1.12,
    contrast_boost: float = 1.12,
    brightness_boost: float = 1.00,
) -> Image.Image:
    """
    Create a vibrant 640x480 gallery-matted editorial poster from a campaign photo.
    vertical_bias: 0.0 = crop from very top, 0.5 = center, 1.0 = crop from bottom.
    """
    W, H = 640, 480
    mat = 18  # Crisp gallery white/cream mat width in px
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

    poster = Image.new("RGB", (W, H), COLORS["cream"])
    d = ImageDraw.Draw(poster)

    # Subtle outer frame edge + inner bevel mat hairline
    d.rectangle([0, 0, W - 1, H - 1], outline=hex_rgb("#E8DCE2"), width=2)
    d.rectangle([mat - 3, mat - 3, W - mat + 2, H - mat + 2], outline=COLORS["pink_blush"], width=2)
    poster.paste(art, (mat, mat))

    return poster


# ---------------------------------------------------------------------------
# Main Runner & Verification
# ---------------------------------------------------------------------------


def generate_all() -> List[Tuple[str, Tuple[int, int], int]]:
    TEX_DIR.mkdir(parents=True, exist_ok=True)

    specs = [
        ("sign_main_fascia.png", make_sign_main_fascia, True, False),
        ("sign_neon_slogan.png", make_sign_neon_slogan, True, True),
        ("sign_menu_board.png", make_sign_menu_board, True, False),
        ("sign_aframe_street.png", make_sign_aframe_street, True, False),
        ("wall_pink_stripes.png", make_wall_pink_stripes, True, False),
        ("wall_facade_stripes.png", make_wall_facade_stripes, True, False),
        ("wall_aqua_tiles.png", make_wall_aqua_tiles, True, False),
        ("floor_terrazzo_cream.png", make_floor_terrazzo_cream, True, False),
        ("box_house_pink_tex.png", make_box_house_pink_tex, True, False),
        ("box_house_blue_tex.png", make_box_house_blue_tex, True, False),
        ("card_loyalty_tex.png", make_card_loyalty_tex, True, False),
        (
            "poster_campaign_1.png",
            lambda: make_framed_campaign_poster(
                CAMPAIGN_1_PATH,
                vertical_bias=0.22,
                color_boost=1.12,
                contrast_boost=1.12,
                brightness_boost=1.00,
            ),
            True,
            True,
        ),
        (
            "poster_campaign_2.png",
            lambda: make_framed_campaign_poster(
                CAMPAIGN_2_PATH,
                vertical_bias=0.68,
                color_boost=1.12,
                contrast_boost=1.12,
                brightness_boost=1.00,
            ),
            True,
            True,
        ),
    ]

    results: List[Tuple[str, Tuple[int, int], int]] = []
    for filename, builder, allow_pal, dither in specs:
        img = builder()
        out_path = TEX_DIR / filename
        nbytes = save_optimized_png(
            img,
            out_path,
            max_kb=440,
            allow_palette_fallback=allow_pal,
            dither_fallback=dither,
        )
        results.append((filename, img.size, nbytes))

    return results


if __name__ == "__main__":
    summary = generate_all()
    total_bytes = sum(b for _, _, b in summary)
    print(f"Generated {len(summary)} textures in {TEX_DIR}:")
    for fname, (w, h), nbytes in summary:
        print(f"  - {fname:26s}  {w:4d}x{h:<4d}  {nbytes / 1024.0:6.1f} KB")
    print(f"Total size: {total_bytes / 1024.0:.1f} KB ({total_bytes / (1024.0 * 1024.0):.2f} MB)")
