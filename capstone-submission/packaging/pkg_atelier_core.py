"""
WISH Pastry Couture Packaging V3 — Shared Art Direction & High-Craft Rendering Core.

Unifies the Haute Pâtisserie Sweetcore Maison identity across:
  - 6 Presentation Boards (2400x1350 @ 300 DPI) + Multi-Layer Editable PSDs
  - 6 Standalone Print-Ready 300 DPI Dieline/Hero Sheets
  - 4 Synced 3D UV Textures (1024x1024) for Blender/glTF

Strict Brand Integrity:
  - Authentic assets only: `Wishes/logo wish-15.png`, `brand_vectors.py` (WISH/WISHES/W_STAR_MARK),
    `AButterflyOnaDaffodil.ttf` (English display ONLY), `Epilogue/static/Epilogue-*.ttf` (VI + EN).
  - ZERO clip-art hearts, wings, treble clefs, music notes, or harsh neon primary colors.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Workspace Paths
# ---------------------------------------------------------------------------
PKG_DIR = Path(__file__).resolve().parent
CAPSTONE_DIR = PKG_DIR.parent
PROJECT_ROOT = CAPSTONE_DIR.parent
SCRIPTS_DIR = CAPSTONE_DIR / "scripts"
BLENDER_SCRIPTS_DIR = PROJECT_ROOT / "blender-wish-store" / "scripts"

for _p in (SCRIPTS_DIR, BLENDER_SCRIPTS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from brand_vectors import BRAND_VECTORS  # noqa: E402

WISHES_DIR = PROJECT_ROOT / "Wishes"
LOGO_PNG_PATH = WISHES_DIR / "logo wish-15.png"
FONT_DISPLAY_PATH = WISHES_DIR / "abutterflyonadaffodil" / "AButterflyOnaDaffodil.ttf"
EPILOGUE_DIR = WISHES_DIR / "Epilogue" / "static"
SPOON_CUTOUT_PATH = PKG_DIR / "assets" / "star_spoon_cutout.png"

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]


def hex_rgb(code: str) -> RGB:
    h = code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_rgba(code: str, a: int = 255) -> RGBA:
    r, g, b = hex_rgb(code)
    return (r, g, b, a)


# ---------------------------------------------------------------------------
# Official V3 Haute Pâtisserie Sweetcore Maison Palette
# ---------------------------------------------------------------------------
PALETTE: Dict[str, RGB] = {
    "ivory": hex_rgb("#FAF5F0"),          # Soft Porcelain Ivory canvas
    "alabaster": hex_rgb("#FFFBF7"),      # Clean archival paper stock
    "blush": hex_rgb("#FFE5F3"),          # Blush Pearl satin ground
    "blush_mid": hex_rgb("#F8C9E2"),      # Soft Rose Petal tint
    "blush_deep": hex_rgb("#EBA3C9"),     # Dusty Rose velvet accent
    "aqua": hex_rgb("#D9F6FC"),           # Whisper Aqua pastel
    "aqua_pale": hex_rgb("#ECFBFD"),      # Airy Aqua mist stripe
    "aqua_mid": hex_rgb("#A9E5F2"),       # Subtle Aqua framing tint
    "buttercream": hex_rgb("#FFFCE4"),    # Buttercream lining / tray
    "buttercream_rim": hex_rgb("#EFE5B8"),# Warm cream crease shadow
    "magenta": hex_rgb("#FF2E9B"),        # Accent Wishes Magenta (focal jewel)
    "rose_deep": hex_rgb("#D91E7C"),      # Deep Couture Rose (primary brand ink)
    "rose_velvet": hex_rgb("#B31865"),    # Deep velvety shadow rose
    "cyan_deep": hex_rgb("#007A8C"),      # Deep Parisian Teal-Cyan (legible specs/care)
    "gold": hex_rgb("#C8A048"),           # Champagne Brass Foil
    "gold_hi": hex_rgb("#EAD396"),        # Foil specular highlight
    "gold_lo": hex_rgb("#9B7528"),        # Burnished antique brass
    "espresso": hex_rgb("#432A1E"),       # Dark Espresso Ink (primary editorial text)
    "taupe": hex_rgb("#7A6356"),          # Warm Taupe annotations
    "taupe_light": hex_rgb("#CBBAB0"),    # Subtle rules / hatch
    "cut_line": hex_rgb("#C81473"),       # Technical solid cut dieline
    "fold_line": hex_rgb("#007A8C"),      # Technical dashed fold/crease line
    "velvet_rose": hex_rgb("#EBC2D5"),    # Plush blush velvet keepsake sleeve
    "velvet_shadow": hex_rgb("#C593AC"),  # Velvet fold depth
    "white": hex_rgb("#FFFFFF"),
}

# Authentic Mandatory Copy (100% verified, zero typos)
COPY_SLOGAN = "Make a Wish. Take a Bite."
COPY_FRESHNESS = "Handcrafted Fresh Daily • Best Enjoyed Within 48 Hours"
COPY_STORAGE = "Keep Refrigerated 2°C – 6°C"
COPY_ADDRESS = "EST. 2026 • PHAN HUY ÍCH, GÒ VẤP, SAIGON"
COPY_WEB = "wishesvn.store"
COPY_EMAIL = "wishbake@gmail.com"
COPY_HOURS = "OPEN DAILY 08:00 – 21:00"

# ---------------------------------------------------------------------------
# Font & Asset Caches
# ---------------------------------------------------------------------------
_FONT_CACHE: Dict[Tuple[str, int], ImageFont.FreeTypeFont] = {}
_LOGO_CACHE: Optional[Image.Image] = None


def font_display(size: int) -> ImageFont.FreeTypeFont:
    """Load AButterflyOnaDaffodil.ttf — ENGLISH DISPLAY ONLY (never Vietnamese diacritics!)."""
    key = ("display", int(size))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(str(FONT_DISPLAY_PATH), int(size))
    return _FONT_CACHE[key]


def font_epilogue(size: int, weight: str = "Regular") -> ImageFont.FreeTypeFont:
    """
    Load static Epilogue-*.ttf — supports full Vietnamese diacritics & crisp editorial sans.
    Valid weights: Thin, ExtraLight, Light, Regular, Medium, SemiBold, Bold, ExtraBold, Black,
                   Italic, MediumItalic, SemiBoldItalic, BoldItalic.
    """
    key = (f"epilogue_{weight}", int(size))
    if key not in _FONT_CACHE:
        ttf = EPILOGUE_DIR / f"Epilogue-{weight}.ttf"
        if not ttf.is_file():
            ttf = EPILOGUE_DIR / "Epilogue-Regular.ttf"
        _FONT_CACHE[key] = ImageFont.truetype(str(ttf), int(size))
    return _FONT_CACHE[key]


def load_wish_logo_rgba(recolor: Optional[RGB] = None) -> Image.Image:
    """Load authentic high-res `Wishes/logo wish-15.png` tightly cropped."""
    global _LOGO_CACHE
    if _LOGO_CACHE is None:
        im = Image.open(LOGO_PNG_PATH).convert("RGBA")
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        _LOGO_CACHE = im
    if recolor is None:
        return _LOGO_CACHE.copy()
    arr = np.array(_LOGO_CACHE, dtype=np.uint8)
    arr[..., 0] = recolor[0]
    arr[..., 1] = recolor[1]
    arr[..., 2] = recolor[2]
    return Image.fromarray(arr, mode="RGBA")


def make_foil_gradient(w: int, h: int, angle_deg: float = 32.0) -> Image.Image:
    """Create a gleaming diagonal Champagne Brass metallic foil sheen texture."""
    w = max(1, int(w))
    h = max(1, int(h))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rad = math.radians(angle_deg)
    u = (xx / max(1, w) * math.cos(rad) + yy / max(1, h) * math.sin(rad))
    # Multi-band brushed metallic specular wave
    s = 0.5 + 0.5 * np.sin(u * math.pi * 2.6 - 0.5)
    s2 = 0.5 + 0.5 * np.sin(u * math.pi * 6.2 + 0.9)
    t = np.clip(0.68 * s + 0.32 * s2, 0.0, 1.0)

    c_lo = np.array(PALETTE["gold_lo"], dtype=np.float32)
    c_mid = np.array(PALETTE["gold"], dtype=np.float32)
    c_hi = np.array(PALETTE["gold_hi"], dtype=np.float32)

    low_m = np.clip(t * 2.0, 0.0, 1.0)[..., None]
    hi_m = np.clip((t - 0.5) * 2.0, 0.0, 1.0)[..., None]
    rgb = np.where(
        t[..., None] < 0.5,
        c_lo * (1.0 - low_m) + c_mid * low_m,
        c_mid * (1.0 - hi_m) + c_hi * hi_m,
    )
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")


def apply_foil_to_alpha(alpha_mask: Image.Image, angle_deg: float = 32.0) -> Image.Image:
    """Apply gleaming Champagne Brass foil texture through an L-mode alpha mask."""
    w, h = alpha_mask.size
    foil = make_foil_gradient(w, h, angle_deg=angle_deg).convert("RGBA")
    foil.putalpha(alpha_mask)
    return foil


def render_wish_logo_foil(target_h: int, angle_deg: float = 28.0) -> Image.Image:
    """Render authentic `logo wish-15.png` stamped in gleaming Champagne Brass Foil."""
    raw = load_wish_logo_rgba()
    tw = max(2, int(round(raw.width * (target_h / raw.height))))
    scaled = raw.resize((tw, int(target_h)), Image.Resampling.LANCZOS)
    alpha = scaled.getchannel("A")
    foil = apply_foil_to_alpha(alpha, angle_deg=angle_deg)
    # Subtle micro-deboss dark shadow beneath foil (+1px, +1px)
    out = Image.new("RGBA", (tw + 3, int(target_h) + 3), (0, 0, 0, 0))
    sh = Image.new("RGBA", (tw, int(target_h)), (*PALETTE["gold_lo"], 0))
    sh.putalpha(alpha.point(lambda a: int(a * 0.35)))
    out.alpha_composite(sh, (1, 2))
    out.alpha_composite(foil, (0, 0))
    return out


def render_brand_vector(
    key: str,
    target_h: int,
    fill: Optional[RGB] = None,
    *,
    foil: bool = False,
    ss: int = 3,
) -> Image.Image:
    """
    Render an authentic Bezier vector (`WISH_WORDMARK`, `WISHES_WORDMARK`, `W_STAR_MARK`)
    at supersampled resolution with exact hole subtraction (even-odd) and optional Gold Foil!
    """
    spec = BRAND_VECTORS[key]
    shapes = spec["shapes"]
    xs = [p[0] for sh in shapes for p in sh["outer"]]
    ys = [p[1] for sh in shapes for p in sh["outer"]]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    vw = max_x - min_x
    vh = max_y - min_y

    th = int(target_h)
    tw = max(4, int(round(th * (vw / vh))))
    pad = 4 * ss
    W = tw * ss + 2 * pad
    H = th * ss + 2 * pad

    mask = Image.new("L", (W, H), 0)
    dm = ImageDraw.Draw(mask)
    sc = (th * ss) / vh

    for sh in shapes:
        outer = [(pad + (x - min_x) * sc, pad + (max_y - y) * sc) for x, y in sh["outer"]]
        dm.polygon(outer, fill=255)
        for hole in sh.get("holes", []):
            hpts = [(pad + (x - min_x) * sc, pad + (max_y - y) * sc) for x, y in hole]
            dm.polygon(hpts, fill=0)

    mask_final = mask.resize((tw + 8, th + 8), Image.Resampling.LANCZOS)
    if foil:
        foil_im = apply_foil_to_alpha(mask_final, angle_deg=26.0)
        out = Image.new("RGBA", (tw + 10, th + 10), (0, 0, 0, 0))
        sh = Image.new("RGBA", (tw + 8, th + 8), (*PALETTE["gold_lo"], 0))
        sh.putalpha(mask_final.point(lambda a: int(a * 0.30)))
        out.alpha_composite(sh, (1, 2))
        out.alpha_composite(foil_im, (0, 0))
        return out

    col = fill if fill is not None else PALETTE["rose_deep"]
    out = Image.new("RGBA", (tw + 8, th + 8), (*col, 0))
    out.putalpha(mask_final)
    return out


# ---------------------------------------------------------------------------
# Paper Texture, Pinstripes, Scalloped Porcelain Lace & Maison Toile
# ---------------------------------------------------------------------------


def make_paper_canvas(
    w: int,
    h: int,
    base_rgb: RGB,
    *,
    grain_amp: float = 2.4,
    linen_amp: float = 1.2,
    seed: int = 42,
) -> Image.Image:
    """Generate luxury uncoated cotton-rag / linen archival paper background (RGBA)."""
    rng = np.random.default_rng(seed)
    base = np.empty((h, w, 3), dtype=np.float32)
    base[..., 0] = base_rgb[0]
    base[..., 1] = base_rgb[1]
    base[..., 2] = base_rgb[2]

    # Soft cotton fiber noise (smoothly upsampled from 1/2 res for organic paper pulp feel)
    gh, gw = max(4, h // 2), max(4, w // 2)
    coarse = rng.normal(0.0, grain_amp, (gh, gw)).astype(np.float32)
    coarse_im = Image.fromarray(np.clip(coarse + 128.0, 0, 255).astype(np.uint8), mode="L")
    coarse_up = (
        np.asarray(coarse_im.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) - 128.0
    )

    # Subtle woven linen cross-grain
    yy = np.arange(h, dtype=np.float32)[:, None]
    xx = np.arange(w, dtype=np.float32)[None, :]
    weave = (np.sin(xx * (math.pi / 3.0)) * 0.5 + np.sin(yy * (math.pi / 3.0)) * 0.5) * linen_amp

    # Very subtle radial gallery vignette (warm archival perimeter)
    yn = (yy / max(1, h) - 0.5) * 2.0
    xn = (xx / max(1, w) - 0.5) * 2.0
    vig = -3.8 * np.clip((xn * xn + yn * yn) * 0.5, 0.0, 1.0)

    delta = coarse_up + weave + vig
    base += delta[..., None]
    rgb = np.clip(np.round(base), 0, 255).astype(np.uint8)
    alpha = np.full((h, w, 1), 255, dtype=np.uint8)
    return Image.fromarray(np.concatenate([rgb, alpha], axis=2), mode="RGBA")


def draw_pinstripe_panel(
    canvas: Image.Image,
    rect: Tuple[int, int, int, int],
    col_a: RGB,
    col_b: RGB,
    *,
    stripe_w: int = 16,
    orientation: str = "vertical",
    hairline_col: Optional[RGB] = None,
    paper_seed: int = 101,
) -> None:
    """Fill a rectangular panel with fine Parisian pâtisserie pinstripes + subtle cotton paper grain."""
    x0, y0, x1, y1 = [int(round(v)) for v in rect]
    pw, ph = x1 - x0, y1 - y0
    if pw <= 0 or ph <= 0:
        return

    rng = np.random.default_rng(paper_seed)
    arr = np.empty((ph, pw, 4), dtype=np.uint8)
    arr[..., 3] = 255
    if orientation == "vertical":
        idx = (np.arange(pw) // max(1, stripe_w)) % 2
        stripe_rgb = np.where(idx[:, None] == 0, np.array(col_a), np.array(col_b)).astype(np.float32)
        arr_f = np.broadcast_to(stripe_rgb[None, :, :], (ph, pw, 3)).copy()
        if hairline_col is not None:
            edges = (np.arange(pw) % max(1, stripe_w)) == 0
            arr_f[:, edges, :] = 0.55 * arr_f[:, edges, :] + 0.45 * np.array(hairline_col, dtype=np.float32)
    else:
        idx = (np.arange(ph) // max(1, stripe_w)) % 2
        stripe_rgb = np.where(idx[:, None] == 0, np.array(col_a), np.array(col_b)).astype(np.float32)
        arr_f = np.broadcast_to(stripe_rgb[:, None, :], (ph, pw, 3)).copy()
        if hairline_col is not None:
            edges = (np.arange(ph) % max(1, stripe_w)) == 0
            arr_f[edges, :, :] = 0.55 * arr_f[edges, :, :] + 0.45 * np.array(hairline_col, dtype=np.float32)

    # Subtle uncoated paper tooth
    grain = rng.normal(0.0, 1.8, (ph, pw, 1)).astype(np.float32)
    arr[..., :3] = np.clip(np.round(arr_f + grain), 0, 255).astype(np.uint8)
    patch = Image.fromarray(arr, mode="RGBA")
    canvas.alpha_composite(patch, (x0, y0))


def draw_gingham_panel(
    canvas: Image.Image,
    rect: Tuple[int, int, int, int],
    base_col: RGB,
    tint_col: RGB,
    *,
    cell: int = 18,
    paper_seed: int = 202,
) -> None:
    """Draw a delicate high-craft pastel gingham linen pattern (ideal for Couture interior / Size S)."""
    x0, y0, x1, y1 = [int(round(v)) for v in rect]
    pw, ph = x1 - x0, y1 - y0
    if pw <= 0 or ph <= 0:
        return
    c0 = np.array(base_col, dtype=np.float32)
    c1 = np.array(tint_col, dtype=np.float32)
    c2 = np.clip(c1 * 0.94 + c0 * 0.06 - 8.0, 0, 255)  # Subtle woven overlap square

    gx = ((np.arange(pw) // max(1, cell)) % 2)[None, :]
    gy = ((np.arange(ph) // max(1, cell)) % 2)[:, None]
    s = gx + gy  # 0 = base, 1 = tint, 2 = woven intersection

    arr_f = np.where(s[..., None] == 0, c0, np.where(s[..., None] == 1, c1, c2))
    rng = np.random.default_rng(paper_seed)
    arr_f += rng.normal(0.0, 1.6, (ph, pw, 1)).astype(np.float32)
    rgba = np.empty((ph, pw, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(np.round(arr_f), 0, 255).astype(np.uint8)
    rgba[..., 3] = 255
    canvas.alpha_composite(Image.fromarray(rgba, mode="RGBA"), (x0, y0))


def draw_scalloped_lace(
    canvas: Image.Image,
    x0: float,
    x1: float,
    y: float,
    *,
    count: int = 14,
    fill: RGB = PALETTE["alabaster"],
    outline: Optional[RGB] = PALETTE["gold"],
    dot_fill: Optional[RGB] = PALETTE["rose_deep"],
    direction: str = "down",
    depth_ratio: float = 0.48,
    outline_w: int = 2,
    ss: int = 2,
) -> None:
    """
    Draw razor-sharp 2x supersampled scalloped porcelain lace trim along a horizontal edge.
    direction='down' arcs downward from y; 'up' arcs upward from y.
    """
    span = float(x1 - x0)
    if span <= 4 or count <= 0:
        return
    step = span / count
    rad = step * depth_ratio
    pad = int(math.ceil(rad + outline_w + 6))
    bw = int(math.ceil(span)) + 2 * pad
    bh = int(math.ceil(rad * 2.2)) + 2 * pad

    hi = Image.new("RGBA", (bw * ss, bh * ss), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hi)

    base_y = pad if direction == "down" else bh - pad
    by_s = base_y * ss
    r_s = rad * ss
    step_s = step * ss
    px0_s = pad * ss

    # Draw solid overlapping semicircles
    for i in range(count):
        cx = px0_s + (i + 0.5) * step_s
        if direction == "down":
            dh.pieslice([cx - r_s, by_s - r_s, cx + r_s, by_s + r_s], 0, 180, fill=(*fill, 255))
            if outline is not None:
                dh.arc(
                    [cx - r_s, by_s - r_s, cx + r_s, by_s + r_s],
                    0,
                    180,
                    fill=(*outline, 255),
                    width=max(1, outline_w * ss),
                )
            if dot_fill is not None:
                dr = max(2.0, r_s * 0.16)
                dh.ellipse(
                    [cx - dr, by_s + r_s * 0.42 - dr, cx + dr, by_s + r_s * 0.42 + dr],
                    fill=(*dot_fill, 255),
                )
        else:
            dh.pieslice([cx - r_s, by_s - r_s, cx + r_s, by_s + r_s], 180, 360, fill=(*fill, 255))
            if outline is not None:
                dh.arc(
                    [cx - r_s, by_s - r_s, cx + r_s, by_s + r_s],
                    180,
                    360,
                    fill=(*outline, 255),
                    width=max(1, outline_w * ss),
                )
            if dot_fill is not None:
                dr = max(2.0, r_s * 0.16)
                dh.ellipse(
                    [cx - dr, by_s - r_s * 0.42 - dr, cx + dr, by_s - r_s * 0.42 + dr],
                    fill=(*dot_fill, 255),
                )

    lo = hi.resize((bw, bh), Image.Resampling.LANCZOS)
    paste_x = int(round(x0)) - pad
    paste_y = int(round(y)) - base_y
    canvas.alpha_composite(lo, (paste_x, paste_y))


def draw_sparkle4(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    fill: RGBA | RGB,
    *,
    waist: float = 0.22,
) -> None:
    """Draw a crisp 4-point Parisian atelier celestial sparkle."""
    pts: List[Tuple[float, float]] = []
    for i in range(8):
        ang = math.radians(i * 45.0 - 90.0)
        rad = r if i % 2 == 0 else r * waist
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def draw_star5(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    fill: RGBA | RGB,
    *,
    outline: Optional[RGBA | RGB] = None,
    outline_w: int = 0,
    inner_ratio: float = 0.43,
    rot_deg: float = -90.0,
) -> None:
    """Draw a poised, anti-aliased 5-point WISH brand star."""
    pts: List[Tuple[float, float]] = []
    step = math.pi / 5.0
    start = math.radians(rot_deg)
    for i in range(10):
        rad = r if i % 2 == 0 else r * inner_ratio
        ang = start + i * step
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=fill)
    if outline is not None and outline_w > 0:
        draw.line(pts + [pts[0]], fill=outline, width=outline_w, joint="curve")


def draw_maison_toile_panel(
    canvas: Image.Image,
    rect: Tuple[int, int, int, int],
    *,
    bg_col: RGB = PALETTE["blush"],
    ink_col: RGB = PALETTE["blush_deep"],
    accent_col: RGB = PALETTE["gold"],
    tile_size: int = 112,
    seed: int = 303,
) -> None:
    """
    Fill a rectangle with bespoke WISH Maison Toile de Jouy interior lining:
    delicate fine-line arched pâtisserie windows, authentic `W_STAR_MARK` medallions,
    garland arcs, and tiny 4-pt celestial sparkles. Zero cartoon clip-art!
    """
    x0, y0, x1, y1 = [int(round(v)) for v in rect]
    pw, ph = x1 - x0, y1 - y0
    if pw <= 0 or ph <= 0:
        return

    panel = make_paper_canvas(pw, ph, bg_col, grain_amp=1.6, linen_amp=0.6, seed=seed)
    overlay = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    w_mark = render_brand_vector("W_STAR_MARK", max(14, int(tile_size * 0.24)), fill=ink_col)
    # Soften monogram alpha to refined toile engraving opacity
    w_mark_soft = w_mark.copy()
    w_mark_soft.putalpha(w_mark.getchannel("A").point(lambda a: int(a * 0.62)))

    ink_a = (*ink_col, 130)
    ink_faint = (*ink_col, 72)
    gold_a = (*accent_col, 115)

    cols = pw // tile_size + 2
    rows = ph // tile_size + 2
    for r in range(rows):
        for c in range(cols):
            ox = c * tile_size + (tile_size // 2 if r % 2 else 0)
            oy = r * tile_size
            # Diamond lattice hairline
            d.line([(ox - tile_size // 2, oy), (ox, oy - tile_size // 2)], fill=ink_faint, width=1)
            d.line([(ox, oy - tile_size // 2), (ox + tile_size // 2, oy)], fill=ink_faint, width=1)

            if (r + c) % 2 == 0:
                # Fine-line arched pâtisserie niche frame + W_STAR_MARK inside
                aw = int(tile_size * 0.34)
                ah = int(tile_size * 0.42)
                ax0, ay0 = ox - aw // 2, oy - ah // 2
                ax1, ay1 = ox + aw // 2, oy + ah // 2
                d.arc([ax0, ay0, ax1, ay0 + aw], 180, 360, fill=ink_a, width=1)
                d.line([(ax0, ay0 + aw // 2), (ax0, ay1)], fill=ink_a, width=1)
                d.line([(ax1, ay0 + aw // 2), (ax1, ay1)], fill=ink_a, width=1)
                d.line([(ax0 - 4, ay1), (ax1 + 4, ay1)], fill=gold_a, width=2)
                # Paste authentic W monogram centered inside arch
                mx = int(ox - w_mark_soft.width // 2)
                my = int(oy - w_mark_soft.height // 2 + 3)
                if -w_mark_soft.width < mx < pw and -w_mark_soft.height < my < ph:
                    overlay.alpha_composite(w_mark_soft, (mx, my))
            else:
                # Delicate celestial 4-pt atelier rosette medallion
                rad = tile_size * 0.14
                d.ellipse([ox - rad, oy - rad, ox + rad, oy + rad], outline=gold_a, width=1)
                draw_sparkle4(d, ox, oy, rad * 0.72, ink_a)
                for ang_d in (0, 90, 180, 270):
                    ar = math.radians(ang_d)
                    dx = ox + (rad + 5) * math.cos(ar)
                    dy = oy + (rad + 5) * math.sin(ar)
                    d.ellipse([dx - 1.5, dy - 1.5, dx + 1.5, dy + 1.5], fill=gold_a)

    panel.alpha_composite(overlay, (0, 0))
    canvas.alpha_composite(panel, (x0, y0))


def draw_frosted_arch_window(
    canvas: Image.Image,
    cx: float,
    cy: float,
    w: float,
    h: float,
    *,
    frame_col: RGB = PALETTE["rose_deep"],
    gold_trim: bool = True,
    with_star_accent: bool = True,
    sill_col: Optional[RGB] = PALETTE["blush_mid"],
    ss: int = 2,
) -> None:
    """
    Draw a couture die-cut Frosted PET Arched Display Window with delicate pearlescent
    specular reflection, Champagne Gold inner hairline, and optional top crest star.
    """
    pad = 24
    bw = int(math.ceil(w)) + 2 * pad
    bh = int(math.ceil(h)) + 2 * pad + 18
    hi = Image.new("RGBA", (bw * ss, bh * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(hi)

    x0 = pad * ss
    y0 = pad * ss
    ws = w * ss
    hs = h * ss
    x1 = x0 + ws
    y1 = y0 + hs
    r = ws / 2.0

    # Outer couture border
    bw_px = 5 * ss
    d.pieslice([x0 - bw_px, y0 - bw_px, x1 + bw_px, y0 + ws + bw_px], 180, 360, fill=(*frame_col, 255))
    d.rectangle([x0 - bw_px, y0 + r, x1 + bw_px, y1 + bw_px], fill=(*frame_col, 255))

    # Porcelain inner reveal
    iv_px = 2 * ss
    d.pieslice([x0 - iv_px, y0 - iv_px, x1 + iv_px, y0 + ws + iv_px], 180, 360, fill=(*PALETTE["alabaster"], 255))
    d.rectangle([x0 - iv_px, y0 + r, x1 + iv_px, y1 + iv_px], fill=(*PALETTE["alabaster"], 255))

    # Frosted translucent PET acetate interior
    win_mask = Image.new("L", (bw * ss, bh * ss), 0)
    dm = ImageDraw.Draw(win_mask)
    dm.pieslice([x0, y0, x1, y0 + ws], 180, 360, fill=255)
    dm.rectangle([x0, y0 + r, x1, y1], fill=255)

    glass = Image.new("RGBA", (bw * ss, bh * ss), (242, 250, 252, 232))
    dg = ImageDraw.Draw(glass)
    # Soft diagonal acetate gloss reflection bands
    dg.polygon(
        [(x0 + ws * 0.08, y1), (x0 + ws * 0.34, y1), (x0 + ws * 0.78, y0), (x0 + ws * 0.52, y0)],
        fill=(255, 255, 255, 130),
    )
    dg.polygon(
        [(x0 + ws * 0.42, y1), (x0 + ws * 0.50, y1), (x0 + ws * 0.94, y0), (x0 + ws * 0.86, y0)],
        fill=(255, 255, 255, 95),
    )
    # Delicate fine window muntin lines (subtle translucent frosted etching)
    dg.line([(x0 + ws * 0.5, y0 + 10 * ss), (x0 + ws * 0.5, y1 - 8 * ss)], fill=(*PALETTE["aqua_mid"], 95), width=2 * ss)
    dg.line([(x0 + 10 * ss, y0 + hs * 0.56), (x1 - 10 * ss, y0 + hs * 0.56)], fill=(*PALETTE["aqua_mid"], 95), width=2 * ss)
    glass.putalpha(ImageChops.multiply(glass.getchannel("A"), win_mask))
    hi.alpha_composite(glass, (0, 0))

    # Gold hairline inside arch
    if gold_trim:
        ins = 4 * ss
        d.arc([x0 + ins, y0 + ins, x1 - ins, y0 + ws - ins], 180, 360, fill=(*PALETTE["gold"], 235), width=2 * ss)
        d.line([(x0 + ins, y0 + r), (x0 + ins, y1 - ins)], fill=(*PALETTE["gold"], 235), width=2 * ss)
        d.line([(x1 - ins, y0 + r), (x1 - ins, y1 - ins)], fill=(*PALETTE["gold"], 235), width=2 * ss)
        d.line([(x0 + ins, y1 - ins), (x1 - ins, y1 - ins)], fill=(*PALETTE["gold"], 235), width=2 * ss)

    if with_star_accent:
        draw_sparkle4(d, x0 + ws * 0.5, y0 + r * 0.58, 13 * ss, (*PALETTE["gold"], 220))
        draw_sparkle4(d, x0 + ws * 0.5, y0 + r * 0.58, 6 * ss, (*PALETTE["alabaster"], 255))

    # Refined porcelain & brass architectural window sill (NEVER lime green!)
    if sill_col is not None:
        sy0 = y1 + bw_px + 2 * ss
        sh_px = 9 * ss
        d.rounded_rectangle(
            [x0 - 12 * ss, sy0, x1 + 12 * ss, sy0 + sh_px],
            radius=4 * ss,
            fill=(*sill_col, 255),
            outline=(*PALETTE["gold"], 255),
            width=2 * ss,
        )

    lo = hi.resize((bw, bh), Image.Resampling.LANCZOS)
    canvas.alpha_composite(lo, (int(round(cx - w / 2.0)) - pad, int(round(cy - h / 2.0)) - pad))


def make_foil_seal_badge(
    diameter: int,
    *,
    outer_col: RGB = PALETTE["gold"],
    scallops: int = 20,
    with_monogram: bool = True,
) -> Image.Image:
    """Create a gleaming scalloped Champagne Brass Wax/Foil Medallion Seal with W_STAR_MARK."""
    ss = 2
    D = diameter * ss
    im = Image.new("RGBA", (D + 16, D + 16), (0, 0, 0, 0))
    cx = cy = (D + 16) / 2.0
    r_out = D * 0.45

    # Build scalloped wax/foil silhouette mask
    mask = Image.new("L", im.size, 0)
    dm = ImageDraw.Draw(mask)
    pts: List[Tuple[float, float]] = []
    steps = scallops * 10
    for i in range(steps):
        ang = 2.0 * math.pi * i / steps
        wave = 0.045 * math.cos(ang * scallops)
        rad = r_out * (1.0 + wave)
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    dm.polygon(pts, fill=255)

    # Soft shadow beneath seal
    sh_mask = mask.filter(ImageFilter.GaussianBlur(radius=4))
    sh = Image.new("RGBA", im.size, (*PALETTE["espresso"], 0))
    sh.putalpha(sh_mask.point(lambda a: int(a * 0.28)))
    im.alpha_composite(sh, (2, 4))

    # Metallic foil disc fill
    foil_body = apply_foil_to_alpha(mask, angle_deg=35.0)
    im.alpha_composite(foil_body, (0, 0))

    # Inner embossed double ring
    d = ImageDraw.Draw(im)
    r_in = r_out * 0.80
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=(*PALETTE["gold_lo"], 210), width=2 * ss)
    r_in2 = r_out * 0.75
    d.ellipse([cx - r_in2, cy - r_in2, cx + r_in2, cy + r_in2], outline=(*PALETTE["gold_hi"], 220), width=1 * ss)

    if with_monogram:
        wm_lo = render_brand_vector("W_STAR_MARK", int(D * 0.34), fill=PALETTE["gold_lo"])
        wm_hi = render_brand_vector("W_STAR_MARK", int(D * 0.34), fill=PALETTE["alabaster"])
        wm_hi.putalpha(wm_hi.getchannel("A").point(lambda a: int(a * 0.88)))
        mx = int(round(cx - wm_lo.width / 2.0))
        my = int(round(cy - wm_lo.height / 2.0))
        im.alpha_composite(wm_lo, (mx + 2, my + 2))
        im.alpha_composite(wm_hi, (mx, my))

    return im.resize((diameter + 8, diameter + 8), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Typography, Technical Dieline Strokes & Dimension Callouts
# ---------------------------------------------------------------------------


def measure_text(font: ImageFont.FreeTypeFont, text: str) -> Tuple[int, int, int, int]:
    x0, y0, x1, y1 = font.getbbox(text)
    return (x1 - x0, y1 - y0, x0, y0)


def draw_text_centered(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: RGB | RGBA | int,
    *,
    tracking: float = 0.0,
) -> Tuple[float, float, float, float]:
    rgba_fill = fill if isinstance(fill, int) else (fill if len(fill) == 4 else (*fill, 255))
    if tracking == 0.0:
        w, h, x0, y0 = measure_text(font, text)
        draw.text((cx - w / 2.0 - x0, cy - h / 2.0 - y0), text, font=font, fill=rgba_fill)
        return (cx - w / 2.0, cy - h / 2.0, cx + w / 2.0, cy + h / 2.0)

    advs = [font.getlength(ch) for ch in text]
    total_w = sum(advs) + tracking * max(0, len(text) - 1)
    _, h, _, y0 = measure_text(font, text)
    x = cx - total_w / 2.0
    ty = cy - h / 2.0 - y0
    for ch, adv in zip(text, advs):
        draw.text((x, ty), ch, font=font, fill=rgba_fill)
        x += adv + tracking
    return (cx - total_w / 2.0, cy - h / 2.0, cx + total_w / 2.0, cy + h / 2.0)


def draw_text_left(
    draw: ImageDraw.ImageDraw,
    x: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: RGB | RGBA | int,
    *,
    tracking: float = 0.0,
) -> float:
    rgba_fill = fill if isinstance(fill, int) else (fill if len(fill) == 4 else (*fill, 255))
    w, h, x0, y0 = measure_text(font, text)
    if tracking == 0.0:
        draw.text((x - x0, cy - h / 2.0 - y0), text, font=font, fill=rgba_fill)
        return x + w
    cur = x
    ty = cy - h / 2.0 - y0
    for ch in text:
        draw.text((cur, ty), ch, font=font, fill=rgba_fill)
        cur += font.getlength(ch) + tracking
    return cur - tracking


def draw_text_right(
    draw: ImageDraw.ImageDraw,
    x_right: float,
    cy: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: RGB | RGBA | int,
) -> float:
    rgba_fill = fill if isinstance(fill, int) else (fill if len(fill) == 4 else (*fill, 255))
    w, h, x0, y0 = measure_text(font, text)
    draw.text((x_right - w - x0, cy - h / 2.0 - y0), text, font=font, fill=rgba_fill)
    return x_right - w


def draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    fill: RGB | RGBA,
    *,
    width: int = 2,
    dash: float = 9.0,
    gap: float = 6.0,
) -> None:
    """Draw a crisp technical dashed fold/crease line between p0 and p1."""
    x0, y0 = p0
    x1, y1 = p1
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist < 1e-3:
        return
    ux, uy = (x1 - x0) / dist, (y1 - y0) / dist
    rgba = fill if len(fill) == 4 else (*fill, 255)
    pos = 0.0
    while pos < dist:
        end = min(dist, pos + dash)
        draw.line([(x0 + ux * pos, y0 + uy * pos), (x0 + ux * end, y0 + uy * end)], fill=rgba, width=width)
        pos += dash + gap


def draw_dashed_rect(
    draw: ImageDraw.ImageDraw,
    rect: Tuple[float, float, float, float],
    fill: RGB | RGBA,
    *,
    width: int = 2,
    dash: float = 8.0,
    gap: float = 5.0,
) -> None:
    x0, y0, x1, y1 = rect
    draw_dashed_line(draw, (x0, y0), (x1, y0), fill, width=width, dash=dash, gap=gap)
    draw_dashed_line(draw, (x1, y0), (x1, y1), fill, width=width, dash=dash, gap=gap)
    draw_dashed_line(draw, (x1, y1), (x0, y1), fill, width=width, dash=dash, gap=gap)
    draw_dashed_line(draw, (x0, y1), (x0, y0), fill, width=width, dash=dash, gap=gap)


def draw_glue_tab(
    canvas: Image.Image,
    poly: Sequence[Tuple[float, float]],
    *,
    label: str = "GLUE",
) -> None:
    """Draw a subtle hatched adhesive tab with clean technical cut/crease lines."""
    d = ImageDraw.Draw(canvas)
    d.polygon(list(poly), fill=(*PALETTE["ivory"], 255), outline=(*PALETTE["cut_line"], 210), width=2)
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    min_x, max_x = int(min(xs)), int(max(xs))
    min_y, max_y = int(min(ys)), int(max(ys))
    # Subtle diagonal hatch inside polygon mask
    pw, ph = max(2, max_x - min_x + 2), max(2, max_y - min_y + 2)
    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).polygon([(x - min_x, y - min_y) for x, y in poly], fill=255)
    hatch = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    dh = ImageDraw.Draw(hatch)
    for k in range(-ph, pw + ph, 11):
        dh.line([(k, 0), (k + ph, ph)], fill=(*PALETTE["taupe_light"], 140), width=1)
    hatch.putalpha(ImageChops.multiply(hatch.getchannel("A"), mask))
    canvas.alpha_composite(hatch, (min_x, min_y))
    if label and pw >= 26 and ph >= 18:
        cx = sum(xs) / len(xs)
        cy = sum(ys) / len(ys)
        draw_text_centered(d, cx, cy, label, font_epilogue(10, "Bold"), PALETTE["taupe"])


def draw_dimension_arrow(
    draw: ImageDraw.ImageDraw,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    label: str,
    *,
    color: RGB = PALETTE["taupe"],
    font_size: int = 13,
    offset_label: Tuple[float, float] = (0.0, -13.0),
) -> None:
    """Draw a clean architectural dimension line with ticks and centered measurement text."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 8:
        return
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    col = (*color, 235)
    draw.line([(x0, y0), (x1, y1)], fill=col, width=2)
    # End architectural ticks
    for ex, ey in ((x0, y0), (x1, y1)):
        draw.line([(ex - px * 5, ey - py * 5), (ex + px * 5, ey + py * 5)], fill=col, width=2)
    # Arrowheads
    for (ex, ey), sgn in (((x0, y0), +1), ((x1, y1), -1)):
        a1 = (ex + sgn * ux * 8 + px * 4, ey + sgn * uy * 8 + py * 4)
        a2 = (ex + sgn * ux * 8 - px * 4, ey + sgn * uy * 8 - py * 4)
        draw.polygon([(ex, ey), a1, a2], fill=col)

    mx, my = (x0 + x1) / 2.0 + offset_label[0], (y0 + y1) / 2.0 + offset_label[1]
    draw_text_centered(draw, mx, my, label, font_epilogue(font_size, "SemiBold"), color)


def draw_callout_pin(
    draw: ImageDraw.ImageDraw,
    target: Tuple[float, float],
    anchor: Tuple[float, float],
    num: str,
    title: str,
    subtitle: str = "",
    *,
    align: str = "left",
) -> None:
    """Draw a delicate numbered architectural callout pin with Champagne Gold hairline leader."""
    tx, ty = target
    ax, ay = anchor
    draw.line([(tx, ty), (ax, ay)], fill=(*PALETTE["gold"], 220), width=2)
    draw.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill=(*PALETTE["rose_deep"], 255), outline=(*PALETTE["alabaster"], 255), width=2)

    r = 14
    draw.ellipse([ax - r, ay - r, ax + r, ay + r], fill=(*PALETTE["rose_deep"], 255), outline=(*PALETTE["gold_hi"], 255), width=2)
    draw_text_centered(draw, ax, ay, num, font_epilogue(12, "Bold"), PALETTE["alabaster"])

    f_t = font_epilogue(13, "Bold")
    f_s = font_epilogue(11, "Medium")
    if align == "left":
        draw_text_left(draw, ax + r + 8, ay - (6 if subtitle else 0), title, f_t, PALETTE["espresso"])
        if subtitle:
            draw_text_left(draw, ax + r + 8, ay + 10, subtitle, f_s, PALETTE["taupe"])
    else:
        draw_text_right(draw, ax - r - 8, ay - (6 if subtitle else 0), title, f_t, PALETTE["espresso"])
        if subtitle:
            draw_text_right(draw, ax - r - 8, ay + 10, subtitle, f_s, PALETTE["taupe"])


def add_soft_drop_shadow(
    artwork: Image.Image,
    *,
    offset: Tuple[int, int] = (0, 8),
    blur: float = 12.0,
    opacity: float = 0.16,
    color: RGB = PALETTE["espresso"],
) -> Image.Image:
    """Return a soft drop-shadow RGBA layer matching the exact silhouette of `artwork`."""
    alpha = artwork.getchannel("A")
    blurred = alpha.filter(ImageFilter.GaussianBlur(radius=blur))
    sh = Image.new("RGBA", artwork.size, (*color, 0))
    sh.putalpha(blurred.point(lambda a: int(a * opacity)))
    out = Image.new("RGBA", artwork.size, (0, 0, 0, 0))
    out.alpha_composite(sh, offset)
    return out


# ---------------------------------------------------------------------------
# Unified Editorial Presentation Board Chrome (2400 x 1350 @ 300 DPI)
# ---------------------------------------------------------------------------
BOARD_W = 2400
BOARD_H = 1350


def build_board_background_layer(seed: int = 11) -> Image.Image:
    """Layer 1: Porcelain Ivory archival board with Champagne Gold double frame."""
    bg = make_paper_canvas(BOARD_W, BOARD_H, PALETTE["ivory"], grain_amp=2.2, linen_amp=1.0, seed=seed)
    frame_ovr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(frame_ovr)
    # Subtle outer border frame (alpha-composited so background stays 100% opaque alpha=255!)
    d.rectangle([28, 28, BOARD_W - 28, BOARD_H - 28], outline=(*PALETTE["gold"], 195), width=2)
    d.rectangle([36, 36, BOARD_W - 36, BOARD_H - 36], outline=(*PALETTE["blush_mid"], 210), width=1)

    # Corner delicate 4-point gold atelier rosettes
    for cx, cy in ((36, 36), (BOARD_W - 36, 36), (36, BOARD_H - 36), (BOARD_W - 36, BOARD_H - 36)):
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(*PALETTE["ivory"], 255))
        draw_sparkle4(d, cx, cy, 8, (*PALETTE["gold"], 235))
    bg.alpha_composite(frame_ovr, (0, 0))
    return bg


def build_board_header_and_footer_layer(
    *,
    sheet_code: str,
    title_en: str,
    title_sub: str,
    dimensions_badge: str,
    materials: Sequence[str],
    swatches: Sequence[Tuple[str, RGB]],
    show_dieline_legend: bool = True,
) -> Image.Image:
    """Layer: Editorial top masthead + bottom architectural specification & swatch bar."""
    lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lyr)

    # --- Top Masthead Band (y = 54 .. 168) ---
    logo = load_wish_logo_rgba(recolor=PALETTE["rose_deep"])
    lh = 64
    lw = int(round(logo.width * (lh / logo.height)))
    lyr.alpha_composite(logo.resize((lw, lh), Image.Resampling.LANCZOS), (68, 66))

    div_x = 68 + lw + 26
    d.line([(div_x, 66), (div_x, 134)], fill=(*PALETTE["gold"], 220), width=2)

    tx = div_x + 26
    draw_text_left(
        d,
        tx,
        74,
        "MAISON WISH PASTRY  •  COUTURE PACKAGING SYSTEM V3",
        font_epilogue(13, "Bold"),
        PALETTE["cyan_deep"],
        tracking=2.2,
    )
    draw_text_left(d, tx, 108, title_en, font_epilogue(31, "ExtraBold"), PALETTE["espresso"])
    draw_text_left(d, tx, 142, title_sub, font_epilogue(15, "Medium"), PALETTE["taupe"])

    # Top-right Sheet & Dimensions Pill
    pill_w = 548
    pill_x0 = BOARD_W - 68 - pill_w
    pill_y0, pill_y1 = 64, 138
    d.rounded_rectangle(
        [pill_x0, pill_y0, pill_x0 + pill_w, pill_y1],
        radius=16,
        fill=(*PALETTE["alabaster"], 255),
        outline=(*PALETTE["gold"], 210),
        width=2,
    )
    # Left crimson accent strip inside badge
    d.rounded_rectangle(
        [pill_x0 + 10, pill_y0 + 10, pill_x0 + 150, pill_y1 - 10],
        radius=10,
        fill=(*PALETTE["rose_deep"], 255),
    )
    draw_text_centered(d, pill_x0 + 80, (pill_y0 + pill_y1) / 2.0, sheet_code, font_epilogue(15, "ExtraBold"), PALETTE["alabaster"], tracking=1.2)
    draw_text_left(d, pill_x0 + 170, pill_y0 + 25, dimensions_badge, font_epilogue(16, "Bold"), PALETTE["espresso"])
    draw_text_left(d, pill_x0 + 170, pill_y0 + 50, "300 DPI PRINT-READY  •  CMYK + GOLD FOIL", font_epilogue(11, "SemiBold"), PALETTE["taupe"], tracking=0.9)

    # Hairline divider under masthead
    d.line([(68, 166), (BOARD_W - 68, 166)], fill=(*PALETTE["gold"], 165), width=2)

    # --- Bottom Architectural Specification Bar (y = 1178 .. 1298) ---
    bar_y0, bar_y1 = 1176, 1296
    d.rounded_rectangle(
        [68, bar_y0, BOARD_W - 68, bar_y1],
        radius=16,
        fill=(*PALETTE["alabaster"], 245),
        outline=(*PALETTE["blush_mid"], 230),
        width=2,
    )
    d.line([(68, bar_y0), (BOARD_W - 68, bar_y0)], fill=(*PALETTE["gold"], 175), width=2)

    # Col 1: Material & Finish Specs (x = 92 .. 870)
    draw_text_left(d, 96, bar_y0 + 24, "MATERIALS & FINISHING SPECIFICATIONS", font_epilogue(12, "Bold"), PALETTE["rose_deep"], tracking=1.8)
    for idx, line in enumerate(materials[:3]):
        draw_sparkle4(d, 102, bar_y0 + 50 + idx * 23, 5, (*PALETTE["gold"], 240))
        draw_text_left(d, 116, bar_y0 + 50 + idx * 23, line, font_epilogue(13, "Medium"), PALETTE["espresso"])

    # Divider 1
    d.line([(900, bar_y0 + 18), (900, bar_y1 - 18)], fill=(*PALETTE["gold"], 150), width=1)

    # Col 2: Official V3 Color Swatches (x = 926 .. 1545)
    draw_text_left(d, 926, bar_y0 + 24, "HAUTE PÂTISSERIE PALETTE SWATCHES", font_epilogue(12, "Bold"), PALETTE["cyan_deep"], tracking=1.8)
    sx = 926
    for name, rgb in swatches[:6]:
        # Swatch circle + hex tag
        d.ellipse([sx, bar_y0 + 44, sx + 34, bar_y0 + 78], fill=(*rgb, 255), outline=(*PALETTE["taupe_light"], 255), width=2)
        draw_text_centered(d, sx + 17, bar_y0 + 95, name, font_epilogue(10, "Bold"), PALETTE["espresso"])
        hex_code = f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
        draw_text_centered(d, sx + 17, bar_y0 + 109, hex_code, font_epilogue(9, "Medium"), PALETTE["taupe"])
        sx += 100

    # Divider 2
    d.line([(1550, bar_y0 + 18), (1550, bar_y1 - 18)], fill=(*PALETTE["gold"], 150), width=1)

    # Col 3: Dieline Legend or Craft Note + Boutique Colophon (x = 1576 .. 2306)
    if show_dieline_legend:
        draw_text_left(d, 1576, bar_y0 + 24, "DIELINE PRODUCTION KEY", font_epilogue(12, "Bold"), PALETTE["espresso"], tracking=1.8)
        # Solid Cut Line
        d.line([(1576, bar_y0 + 50), (1628, bar_y0 + 50)], fill=(*PALETTE["cut_line"], 255), width=3)
        draw_text_left(d, 1638, bar_y0 + 50, "Die-Cut Trim", font_epilogue(12, "SemiBold"), PALETTE["espresso"])
        # Dashed Crease
        draw_dashed_line(d, (1760, bar_y0 + 50), (1812, bar_y0 + 50), PALETTE["fold_line"], width=3, dash=7, gap=5)
        draw_text_left(d, 1822, bar_y0 + 50, "Score / Fold", font_epilogue(12, "SemiBold"), PALETTE["espresso"])
        # Foil Accent
        d.rectangle([1946, bar_y0 + 44, 1986, bar_y0 + 56], fill=(*PALETTE["gold"], 255), outline=(*PALETTE["gold_lo"], 255), width=1)
        draw_text_left(d, 1996, bar_y0 + 50, "Hot Foil Stamp", font_epilogue(12, "SemiBold"), PALETTE["espresso"])
        # Frosted PET
        d.rectangle([2132, bar_y0 + 44, 2172, bar_y0 + 56], fill=(*PALETTE["aqua_pale"], 255), outline=(*PALETTE["cyan_deep"], 200), width=1)
        draw_text_left(d, 2182, bar_y0 + 50, "Frosted PET", font_epilogue(12, "SemiBold"), PALETTE["espresso"])
    else:
        draw_text_left(d, 1576, bar_y0 + 24, "COMPLIMENTARY COLLECTOR'S EDITION", font_epilogue(12, "Bold"), PALETTE["rose_deep"], tracking=1.8)
        draw_text_left(d, 1576, bar_y0 + 50, "Included with Celebration Cakes (Size L) & Couture Gift Sets", font_epilogue(12, "Medium"), PALETTE["espresso"])

    # Mandatory Brand Footer Line (bottom right inside spec bar)
    d.line([(1576, bar_y0 + 74), (2306, bar_y0 + 74)], fill=(*PALETTE["blush_mid"], 180), width=1)
    draw_text_left(d, 1576, bar_y0 + 96, f"{COPY_ADDRESS}   •   {COPY_WEB}", font_epilogue(12, "Bold"), PALETTE["cyan_deep"], tracking=0.9)

    return lyr


# ---------------------------------------------------------------------------
# Shaded Isometric 3D Assembly Preview Renderers (Clean Corner Badges!)
# ---------------------------------------------------------------------------


def draw_section_label_pill(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    *,
    bg: RGB = PALETTE["blush"],
    fg: RGB = PALETTE["rose_deep"],
    border: RGB = PALETTE["gold"],
) -> None:
    """Draw a sleek small architectural label pill above a dieline section."""
    f = font_epilogue(12, "ExtraBold")
    tracking = 1.0
    tw = sum(f.getlength(ch) for ch in text) + tracking * max(0, len(text) - 1)
    pw = tw + 36
    ph = 28
    draw.rounded_rectangle([x, y, x + pw, y + ph], radius=14, fill=(*bg, 255), outline=(*border, 220), width=1)
    draw_text_centered(draw, x + pw / 2.0, y + ph / 2.0, text, f, fg, tracking=tracking)


def draw_feature_badge_card(
    draw: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    w: float,
    h: float,
    num: str,
    title: str,
    subtitle: str,
) -> None:
    """Draw a crisp uncrossed architectural feature callout card (zero lines slashing across artwork)."""
    draw.rounded_rectangle(
        [x0, y0, x0 + w, y0 + h],
        radius=14,
        fill=(*PALETTE["alabaster"], 248),
        outline=(*PALETTE["blush_mid"], 230),
        width=2,
    )
    cx_b = x0 + 28
    cy_b = y0 + h / 2.0
    draw.ellipse([cx_b - 15, cy_b - 15, cx_b + 15, cy_b + 15], fill=(*PALETTE["rose_deep"], 255), outline=(*PALETTE["gold_hi"], 255), width=2)
    draw_text_centered(draw, cx_b, cy_b, num, font_epilogue(12, "ExtraBold"), PALETTE["alabaster"])
    draw_text_left(draw, x0 + 54, cy_b - 10, title, font_epilogue(13, "Bold"), PALETTE["espresso"])
    draw_text_left(draw, x0 + 54, cy_b + 11, subtitle, font_epilogue(11, "Medium"), PALETTE["taupe"])


def draw_iso_house_box_card(
    canvas: Image.Image,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    title: str = "3D ASSEMBLED VIEW",
    subtitle: str = "24 × 24 × 18 cm • Satin Bow Closure",
) -> None:
    """Draw a refined corner archival preview card showing the folded 3D Couture House Box."""
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(card)
    dc.rounded_rectangle([0, 0, w - 1, h - 1], radius=18, fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["gold"], 210), width=2)
    dc.rounded_rectangle([8, 8, w - 9, h - 9], radius=12, fill=(*PALETTE["ivory"], 255), outline=(*PALETTE["blush_mid"], 160), width=1)

    draw_text_centered(dc, w / 2.0, 28, title, font_epilogue(12, "ExtraBold"), PALETTE["rose_deep"], tracking=1.8)
    draw_text_centered(dc, w / 2.0, h - 22, subtitle, font_epilogue(11, "Medium"), PALETTE["taupe"])

    # Shaded isometric house box geometry
    cx = w * 0.50
    base_y = h * 0.78
    bw = w * 0.30
    bd = w * 0.22
    bh = h * 0.30
    rh = h * 0.16

    # Soft floor cast shadow
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - bw * 1.15, base_y - 16, cx + bd * 1.25, base_y + 22], fill=(*PALETTE["espresso"], 38))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    card.alpha_composite(sh, (0, 0))
    dc = ImageDraw.Draw(card)

    # Isometric vertices
    p_bot = (cx, base_y)
    p_fl = (cx - bw, base_y - bw * 0.36)
    p_fr = (cx + bd, base_y - bd * 0.38)
    p_top = (cx, base_y - bh)
    p_tl = (p_fl[0], p_fl[1] - bh)
    p_tr = (p_fr[0], p_fr[1] - bh)
    # Gable ridge front & back
    p_ridge_f = ((p_tl[0] + p_top[0]) / 2.0, (p_tl[1] + p_top[1]) / 2.0 - rh)
    p_ridge_b = (p_ridge_f[0] + bd, p_ridge_f[1] - bd * 0.38)

    # Front wall (aqua-ivory pinstripe approximation)
    dc.polygon([p_fl, p_bot, p_top, p_tl], fill=(*PALETTE["aqua_pale"], 255), outline=(*PALETTE["taupe"], 170))
    # Subtle vertical pinstripes on front wall
    for k in range(1, 8, 2):
        t0, t1 = k / 8.0, (k + 0.85) / 8.0
        q0 = (p_fl[0] + (p_bot[0] - p_fl[0]) * t0, p_fl[1] + (p_bot[1] - p_fl[1]) * t0)
        q1 = (p_fl[0] + (p_bot[0] - p_fl[0]) * t1, p_fl[1] + (p_bot[1] - p_fl[1]) * t1)
        dc.polygon([q0, q1, (q1[0], q1[1] - bh), (q0[0], q0[1] - bh)], fill=(*PALETTE["aqua"], 255))

    # Side wall (slightly shaded blush-aqua)
    dc.polygon([p_bot, p_fr, p_tr, p_top], fill=(*PALETTE["blush"], 255), outline=(*PALETTE["taupe"], 170))
    # Front gable triangle
    dc.polygon([p_tl, p_top, p_ridge_f], fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["gold"], 200))
    # Roof plane (Deep Couture Rose with satin sheen)
    dc.polygon([p_top, p_tr, p_ridge_b, p_ridge_f], fill=(*PALETTE["rose_deep"], 255), outline=(*PALETTE["rose_velvet"], 255))
    # Left roof eave edge
    dc.line([p_tl, p_ridge_f], fill=(*PALETTE["rose_velvet"], 255), width=5)
    dc.line([p_ridge_f, p_ridge_b], fill=(*PALETTE["gold_hi"], 255), width=3)

    # Mini frosted arch window on front face
    wcx = (p_fl[0] + p_bot[0]) / 2.0
    wcy = (p_fl[1] + p_bot[1]) / 2.0 - bh * 0.46
    ww, wh = bw * 0.34, bh * 0.42
    dc.pieslice([wcx - ww / 2, wcy - wh / 2, wcx + ww / 2, wcy - wh / 2 + ww], 180, 360, fill=(*PALETTE["white"], 240), outline=(*PALETTE["rose_deep"], 255), width=2)
    dc.rectangle([wcx - ww / 2, wcy - wh / 2 + ww / 2, wcx + ww / 2, wcy + wh / 2], fill=(*PALETTE["white"], 240), outline=(*PALETTE["rose_deep"], 255), width=2)
    draw_sparkle4(dc, wcx, wcy - 2, 7, (*PALETTE["gold"], 235))

    # Champagne satin top bow seated flush on roof ridge + draping ribbon tails
    bx, by = (p_ridge_f[0] + p_ridge_b[0]) * 0.42, (p_ridge_f[1] + p_ridge_b[1]) * 0.42 + 4
    dc.line([(bx, by + 2), (bx - 16, by + 24)], fill=(*PALETTE["gold"], 240), width=4)
    dc.line([(bx, by + 2), (bx + 18, by + 22)], fill=(*PALETTE["gold"], 240), width=4)
    dc.ellipse([bx - 24, by - 11, bx - 2, by + 6], fill=(*PALETTE["blush"], 255), outline=(*PALETTE["gold"], 255), width=2)
    dc.ellipse([bx + 2, by - 11, bx + 24, by + 6], fill=(*PALETTE["blush"], 255), outline=(*PALETTE["gold"], 255), width=2)
    dc.ellipse([bx - 6, by - 5, bx + 6, by + 7], fill=(*PALETTE["gold"], 255))

    canvas.alpha_composite(card, (x0, y0))


def draw_iso_sleeve_box_card(
    canvas: Image.Image,
    x0: int,
    y0: int,
    w: int,
    h: int,
) -> None:
    """Draw shaded isometric 3D preview of Size M Signature Pastry Sleeve + half-pulled Buttercream Tray."""
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(card)
    dc.rounded_rectangle([0, 0, w - 1, h - 1], radius=18, fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["gold"], 210), width=2)
    dc.rounded_rectangle([8, 8, w - 9, h - 9], radius=12, fill=(*PALETTE["ivory"], 255), outline=(*PALETTE["blush_mid"], 160), width=1)
    draw_text_centered(dc, w / 2.0, 28, "3D SLIDE-TRAY ASSEMBLY", font_epilogue(12, "ExtraBold"), PALETTE["rose_deep"], tracking=1.6)
    draw_text_centered(dc, w / 2.0, h - 22, "22 × 14 × 9 cm • Rose Grosgrain Ribbon", font_epilogue(11, "Medium"), PALETTE["taupe"])

    cx, cy = w * 0.52, h * 0.62
    # Shadow
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - 125, cy + 12, cx + 115, cy + 62], fill=(*PALETTE["espresso"], 34))
    card.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (0, 0))
    dc = ImageDraw.Draw(card)

    # Pulled-out Buttercream Tray (left-front)
    t_off = (-42, 20)
    # Tray floor & walls
    tf0 = (cx - 72 + t_off[0], cy + 20 + t_off[1])
    tf1 = (cx + 12 + t_off[0], cy + 52 + t_off[1])
    tf2 = (cx + 76 + t_off[0], cy + 20 + t_off[1])
    tf3 = (cx - 8 + t_off[0], cy - 12 + t_off[1])
    th_px = 42
    dc.polygon([tf0, tf1, (tf1[0], tf1[1] - th_px), (tf0[0], tf0[1] - th_px)], fill=(*PALETTE["buttercream"], 255), outline=(*PALETTE["gold"], 210))
    dc.polygon([tf1, tf2, (tf2[0], tf2[1] - th_px), (tf1[0], tf1[1] - th_px)], fill=(*PALETTE["buttercream_rim"], 255), outline=(*PALETTE["gold"], 210))
    dc.polygon([(tf0[0], tf0[1] - th_px), (tf1[0], tf1[1] - th_px), (tf2[0], tf2[1] - th_px), (tf3[0], tf3[1] - th_px)], fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["gold"], 210))

    # Outer Couture Sleeve (Blush top + Aqua side)
    s0 = (cx - 50, cy + 12)
    s1 = (cx + 38, cy + 44)
    s2 = (cx + 112, cy + 8)
    s3 = (cx + 24, cy - 24)
    sh_px = 48
    dc.polygon([s1, s2, (s2[0], s2[1] - sh_px), (s1[0], s1[1] - sh_px)], fill=(*PALETTE["aqua"], 255), outline=(*PALETTE["cyan_deep"], 180))
    dc.polygon([(s0[0], s0[1] - sh_px), (s1[0], s1[1] - sh_px), (s2[0], s2[1] - sh_px), (s3[0], s3[1] - sh_px)], fill=(*PALETTE["blush"], 255), outline=(*PALETTE["rose_deep"], 200))
    # Satin Rose Ribbon band across sleeve top
    m0 = ((s0[0] + s1[0]) / 2, (s0[1] + s1[1]) / 2 - sh_px)
    m1 = ((s3[0] + s2[0]) / 2, (s3[1] + s2[1]) / 2 - sh_px)
    dc.line([m0, m1], fill=(*PALETTE["rose_deep"], 255), width=12)
    dc.line([m0, m1], fill=(*PALETTE["gold_hi"], 220), width=2)
    # Bow center on sleeve
    bx, by = (m0[0] + m1[0]) / 2, (m0[1] + m1[1]) / 2 - 2
    dc.ellipse([bx - 18, by - 10, bx - 2, by + 4], fill=(*PALETTE["rose_deep"], 255), outline=(*PALETTE["gold_hi"], 255), width=2)
    dc.ellipse([bx + 2, by - 10, bx + 18, by + 4], fill=(*PALETTE["rose_deep"], 255), outline=(*PALETTE["gold_hi"], 255), width=2)
    dc.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(*PALETTE["gold"], 255))

    canvas.alpha_composite(card, (x0, y0))


def draw_iso_bag_and_cube_card(
    canvas: Image.Image,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    mode: str = "bag",
) -> None:
    """Draw a compact shaded 3D preview badge for Size S Cube or Size XS Boutique Carry Bag."""
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(card)
    dc.rounded_rectangle([0, 0, w - 1, h - 1], radius=16, fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["gold"], 210), width=2)

    if mode == "cube":
        draw_text_centered(dc, w / 2.0, 22, "3D CUBE PREVIEW", font_epilogue(11, "ExtraBold"), PALETTE["rose_deep"], tracking=1.4)
        cx, by = w * 0.50, h * 0.80
        bw, bd, bh = 54, 42, 64
        p_bot = (cx, by)
        p_fl = (cx - bw, by - 18)
        p_fr = (cx + bd, by - 18)
        p_top = (cx, by - bh)
        p_tl = (p_fl[0], p_fl[1] - bh)
        p_tr = (p_fr[0], p_fr[1] - bh)
        p_tb = (cx - bw + bd, by - 36 - bh)
        dc.polygon([p_fl, p_bot, p_top, p_tl], fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["rose_deep"], 200))
        dc.polygon([p_bot, p_fr, p_tr, p_top], fill=(*PALETTE["blush"], 255), outline=(*PALETTE["rose_deep"], 200))
        dc.polygon([p_tl, p_top, p_tr, p_tb], fill=(*PALETTE["buttercream"], 255), outline=(*PALETTE["gold"], 220))
        draw_sparkle4(dc, (p_tl[0] + p_tr[0]) / 2, (p_top[1] + p_tb[1]) / 2, 10, (*PALETTE["gold"], 240))
        # Tiny front window
        wcx, wcy = (p_fl[0] + p_bot[0]) / 2, (p_fl[1] + p_bot[1]) / 2 - bh * 0.45
        dc.rounded_rectangle([wcx - 12, wcy - 16, wcx + 12, wcy + 14], radius=10, fill=(*PALETTE["aqua_pale"], 255), outline=(*PALETTE["gold"], 230), width=2)
    else:
        draw_text_centered(dc, w / 2.0, 22, "3D BAG PREVIEW", font_epilogue(11, "ExtraBold"), PALETTE["cyan_deep"], tracking=1.4)
        cx, by = w * 0.50, h * 0.86
        bw, bd, bh = 54, 34, 96
        p_bot = (cx, by)
        p_fl = (cx - bw, by - 14)
        p_fr = (cx + bd, by - 14)
        p_top = (cx, by - bh)
        p_tl = (p_fl[0], p_fl[1] - bh)
        p_tr = (p_fr[0], p_fr[1] - bh)
        # Grosgrain twisted handles behind & front
        hx0, hy0 = p_tl[0] + 16, p_tl[1] + 2
        hx1, hy1 = p_top[0] - 12, p_top[1] + 2
        dc.arc([hx0 - 2, hy0 - 34, hx1 + 2, hy1 + 14], 180, 360, fill=(*PALETTE["rose_deep"], 255), width=4)
        dc.polygon([p_fl, p_bot, p_top, p_tl], fill=(*PALETTE["aqua"], 255), outline=(*PALETTE["cyan_deep"], 180))
        dc.polygon([p_bot, p_fr, p_tr, p_top], fill=(*PALETTE["blush"], 255), outline=(*PALETTE["rose_deep"], 180))
        # Top Blush cuff
        dc.polygon([p_tl, p_top, (p_top[0], p_top[1] + 18), (p_tl[0], p_tl[1] + 18)], fill=(*PALETTE["blush"], 255), outline=(*PALETTE["gold"], 210))
        # Arched window
        wcx, wcy = (p_fl[0] + p_bot[0]) / 2, (p_fl[1] + p_bot[1]) / 2 - bh * 0.42
        dc.rounded_rectangle([wcx - 14, wcy - 20, wcx + 14, wcy + 18], radius=12, fill=(*PALETTE["white"], 240), outline=(*PALETTE["gold"], 240), width=2)
        draw_star5(dc, wcx, wcy - 2, 8, (*PALETTE["rose_deep"], 230))

    canvas.alpha_composite(card, (x0, y0))
