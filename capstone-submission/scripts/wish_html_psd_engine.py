"""
WISH Pastry V5 — High-DPI HTML5/CSS3/SVG Playwright Chromium + Layered PSD Engine.

Replaces rigid mechanical Python ImageDraw layouts with true modern web typography,
optical kerning, CSS3 masks, crisp SVG scalloped Swiss lace, Slide 17 brand motifs,
curated editorial photography, and RTX 3050 path-traced 3D renders exported at
exact 300 DPI pixel dimensions alongside native multi-layer Adobe Photoshop `.psd`
files verified with `validate_psd()`.
"""

from __future__ import annotations

import hashlib
import math
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np
from PIL import Image
from playwright.sync_api import Browser, Playwright, sync_playwright
from scipy import ndimage

SCRIPTS_DIR = Path(__file__).resolve().parent
CAPSTONE_DIR = SCRIPTS_DIR.parent
PROJECT_ROOT = CAPSTONE_DIR.parent
BLENDER_SCRIPTS_DIR = PROJECT_ROOT / "blender-wish-store" / "scripts"

for _p in (SCRIPTS_DIR, BLENDER_SCRIPTS_DIR, CAPSTONE_DIR / "kv_and_social"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from brand_vectors import BRAND_VECTORS  # noqa: E402
from psd_writer import LayerTuple, validate_psd, wrap_layer_group, write_psd  # noqa: E402

# ---------------------------------------------------------------------------
# Workspace Asset Paths
# ---------------------------------------------------------------------------
WISHES_DIR = PROJECT_ROOT / "Wishes"
DO_AN_DIR = PROJECT_ROOT / "đồ án"
CAMPAIGN_DIR = WISHES_DIR / "Hình" / "Campaign"
LOOKBOOK_DIR = CAMPAIGN_DIR / "LookBook"
CATALOGUE_DIR = WISHES_DIR / "Hình" / "Catalogue"

FONT_DAFFODIL = WISHES_DIR / "abutterflyonadaffodil" / "AButterflyOnaDaffodil.ttf"
FONT_EPI_DIR = WISHES_DIR / "Epilogue" / "static"
LOGO_PNG_PATH = WISHES_DIR / "logo wish-15.png"

RENDERS_STORE_DIR = PROJECT_ROOT / "blender-wish-store" / "renders"
RENDERS_PKG_V4_DIR = PROJECT_ROOT / "blender-wish-store" / "renders_pkg_v4"
RENDERS_PKG_V5_DIR = PROJECT_ROOT / "blender-wish-store" / "renders_pkg_v5"

CACHE_DIR = SCRIPTS_DIR / "_asset_cache"
CUTOUT_CACHE_DIR = CACHE_DIR / "cutouts"
LOGO_CACHE_DIR = CACHE_DIR / "logos"
HTML_TMP_DIR = Path(
    r"C:\Users\ADMIN\.gemini\antigravity\brain\e2cade9b-a56e-43e7-b1b9-e61eb53f4cf7\scratch\html_build"
)

# ---------------------------------------------------------------------------
# Official Slide 15 Color Tokens + Accessible Print Inks
# ---------------------------------------------------------------------------
S15 = {
    "white": "#FFFFFF",
    "cyan": "#00E5FF",
    "pink": "#FF2E9B",
    "lime": "#CEFF05",
    "blush": "#FE82DE",
    "yellow": "#FFF96D",
    "ink": "#1E1B18",
    "ink_soft": "#4A3B32",
    "muted": "#5E5650",
    "cyan_deep": "#007A8C",
    "pink_deep": "#C81473",
    "lime_deep": "#4E6300",
    "yellow_deep": "#7A6A00",
    "blush_pale": "#FFF0FA",
    "blush_lace": "#FFD3EE",
    "cyan_pale": "#ECFDFF",
    "cyan_soft": "#B5F7FF",
    "yellow_pale": "#FFFEE8",
    "lime_pale": "#F6FFD1",
}

SLIDE_15_SWATCHES: List[Tuple[str, str, str]] = [
    ("Snow White", "#FFFFFF", "1px solid #D4D8DD"),
    ("Electric Cyan", "#00E5FF", "none"),
    ("Hot Magenta", "#FF2E9B", "none"),
    ("Acid Lime", "#CEFF05", "1px solid #B5DF00"),
    ("Bubblegum Pink", "#FE82DE", "none"),
    ("Lemon Yellow", "#FFF96D", "1px solid #E8DF38"),
]

# Verified canonical WISH brand copy (Website.docx + GFA26GD60 70%.pdf)
BRAND_COPY = {
    "name": "Wish",
    "slogan": "Make a Wish. Take a Bite.",
    "big_idea": "WISH for our WISHES",
    "creative_idea": "The Sweet Revenge of an Adult",
    "address": "Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh",
    "address_short": "Phan Huy Ích, Gò Vấp, Saigon",
    "hours": "08:00 – 21:00 Daily",
    "website": "wishesvn.store",
    "url": "https://wishesvn.store",
    "instagram": "@wish.bake",
    "email": "wishbake@gmail.com",
    "freshness": "Handcrafted Fresh Daily • Best Enjoyed Within 48 Hours",
    "storage": "Keep Refrigerated 2°C – 6°C",
    "delivery": "Đặt trước tối thiểu 2 ngày • Giao bán kính 12km từ WISH Gò Vấp (<10km: 30k | 10–12km: 50k)",
}

# ---------------------------------------------------------------------------
# Strict Font Guard (AButterflyOnaDaffodil = English ONLY!)
# ---------------------------------------------------------------------------
_FORBIDDEN_ASCII_VIETNAMESE = (
    "go vap",
    "phan huy ich",
    "ho chi minh",
    "phuong",
    "banh kem",
    "thiet ke",
    "cua hang",
)


def assert_display_english_only(*texts: str) -> None:
    """Guarantee AButterflyOnaDaffodil never receives Vietnamese diacritics or broken unaccented VN."""
    for t in texts:
        non_ascii = [ch for ch in t if ord(ch) > 127]
        if non_ascii:
            raise ValueError(
                f"AButterflyOnaDaffodil is English-only; found non-ASCII chars {non_ascii!r} in {t!r}"
            )
        low = t.lower()
        for bad in _FORBIDDEN_ASCII_VIETNAMESE:
            if bad in low:
                raise ValueError(
                    f"Do not put ASCII-stripped Vietnamese {bad!r} into AButterflyOnaDaffodil: {t!r}"
                )


def resolve_pkg_render(filename: str) -> Path:
    """Prefer V5 RTX 3050 packaging studio render if present, else fallback cleanly to V4."""
    p5 = RENDERS_PKG_V5_DIR / filename
    if p5.is_file():
        return p5
    p4 = RENDERS_PKG_V4_DIR / filename
    if p4.is_file():
        return p4
    raise FileNotFoundError(f"Missing packaging 3D render {filename} in V5 or V4 render dirs")


def resolve_store_render(filename: str) -> Path:
    """Return store path-traced render from blender-wish-store/renders/."""
    p = RENDERS_STORE_DIR / filename
    if not p.is_file():
        raise FileNotFoundError(f"Missing store 3D render: {p}")
    return p


def file_uri(path: Path) -> str:
    """Return clean file:/// URI for Chromium."""
    return path.resolve().as_uri()


def hex_to_rgb(code: str) -> Tuple[int, int, int]:
    h = code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ---------------------------------------------------------------------------
# Cached High-Res Assets: Recolored Logo & Clean Studio Cutouts
# ---------------------------------------------------------------------------
def wish_logo_uri(color_hex: str = "#FF2E9B", max_height: int = 900) -> str:
    """Create and cache a crisp tightly-cropped transparent PNG of `Wishes/logo wish-15.png`."""
    LOGO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    safe_hex = color_hex.lstrip("#").upper()
    out_path = LOGO_CACHE_DIR / f"wish_logo_{safe_hex}_{max_height}.png"
    if not out_path.is_file() or out_path.stat().st_mtime < LOGO_PNG_PATH.stat().st_mtime:
        with Image.open(LOGO_PNG_PATH) as src:
            im = src.convert("RGBA")
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        if im.height > max_height:
            nw = max(2, int(round(im.width * (max_height / im.height))))
            im = im.resize((nw, max_height), Image.Resampling.LANCZOS)
        r, g, b = hex_to_rgb(color_hex)
        arr = np.array(im, dtype=np.uint8)
        arr[..., 0] = r
        arr[..., 1] = g
        arr[..., 2] = b
        Image.fromarray(arr, mode="RGBA").save(out_path, format="PNG", optimize=True)
    return file_uri(out_path)


def extract_studio_subject_rgba(
    src_path: Path,
    slug: str,
    *,
    max_dim: int = 1800,
    pad_px: int = 24,
    resid_tol: float = 8.5,
    center_rect: Optional[Tuple[float, float, float, float]] = None,
    clean_ribbon_holes: bool = False,
    shadow_chroma_max: float = 7.2,
    shadow_L_min: float = 108.0,
) -> str:
    """
    Extract clean foreground cutout from uniform/vignetted studio-sweep photography:
      1. Fits a 2D quadratic LAB background surface to the outer border ring so top/bottom
         studio lighting falloff never triggers false corners (e.g. Tart.jpg).
      2. Eliminates neutral cast studio-paper shadows around pastry rims & cake boards
         via chroma/lightness separation + Sobel-edge-barrier flood-fill from borders.
      3. Refines silhouette gently via GrabCut with center-core seeds, optional interior
         hole punching, and soft feathered alpha for clean editorial compositing.
    """
    CUTOUT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ver = f"v4_{shadow_chroma_max:.1f}_{shadow_L_min:.0f}" + ("_holes" if clean_ribbon_holes else "")
    sig = hashlib.sha1(f"{ver}:{src_path.name}:{max_dim}:{resid_tol}:{center_rect}".encode()).hexdigest()[:8]
    out_path = CUTOUT_CACHE_DIR / f"{slug}_{sig}.png"
    if out_path.is_file() and out_path.stat().st_mtime >= src_path.stat().st_mtime:
        return file_uri(out_path)

    with Image.open(src_path) as im_src:
        im = im_src.convert("RGB")
    w0, h0 = im.size
    scale = min(1.0, max_dim / float(max(w0, h0)))
    w = max(64, int(round(w0 * scale)))
    h = max(64, int(round(h0 * scale)))
    if scale < 1.0:
        im = im.resize((w, h), Image.Resampling.LANCZOS)

    rgb = np.asarray(im, dtype=np.uint8)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)

    # 1. Fit smooth 2D quadratic surface in LAB over perimeter border pixels
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = (xx / max(1, w - 1)) * 2.0 - 1.0
    yn = (yy / max(1, h - 1)) * 2.0 - 1.0
    b_mask = np.zeros((h, w), dtype=bool)
    bw = max(8, int(min(w, h) * 0.06))
    b_mask[:bw, :] = True
    b_mask[-bw:, :] = True
    b_mask[:, :bw] = True
    b_mask[:, -bw:] = True

    bx = xn[b_mask]
    by = yn[b_mask]
    A_fit = np.column_stack([np.ones_like(bx), bx, by, bx * bx, bx * by, by * by])
    A_full = np.column_stack([np.ones(h * w, dtype=np.float32), xn.ravel(), yn.ravel(), (xn * xn).ravel(), (xn * yn).ravel(), (yn * yn).ravel()])
    bg_fit = np.empty_like(lab)
    for ch in range(3):
        coef, _, _, _ = np.linalg.lstsq(A_fit, lab[b_mask, ch], rcond=None)
        bg_fit[..., ch] = (A_full @ coef).reshape(h, w)

    resid = np.linalg.norm(lab - bg_fit, axis=2)

    # 2. Compute smooth edge magnitude so flood fill stops cleanly at object rim
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    grad = np.hypot(gx, gy) / 4.0

    # Flood-fill from all perimeter edges across smooth low-residual & neutral studio-shadow pixels
    chroma = np.hypot(lab[..., 1] - 128.0, lab[..., 2] - 128.0)
    shadow_neutral = (
        (chroma < shadow_chroma_max)
        & (lab[..., 0] >= shadow_L_min)
        & (lab[..., 0] <= np.minimum(bg_fit[..., 0] - 4.0, 210.0))
        & (lab[..., 2] <= 131.5)
        & (grad < 8.5)
    )
    cool_grey = (
        (lab[..., 2] <= 127.6)
        & (np.abs(lab[..., 2] - 128.0) <= 5.5)
        & (np.abs(lab[..., 1] - 128.0) <= 3.5)
        & (lab[..., 0] < 214.0)
        & (grad < 8.0)
    )
    passable = (((resid < max(resid_tol, 10.0)) | shadow_neutral | (cool_grey if clean_ribbon_holes else False)) & (grad < 8.5)).astype(np.uint8)
    # Force outer 4px rim passable so flood always propagates around borders
    passable[:4, :] = 1
    passable[-4:, :] = 1
    passable[:, :4] = 1
    passable[:, -4:] = 1

    flood = np.zeros((h + 2, w + 2), np.uint8)
    ff = passable.copy()
    cv2.floodFill(ff, flood, (0, 0), 2)
    outer_bg = ff == 2

    core_box = np.zeros((h, w), dtype=bool)
    if center_rect is not None:
        rx0, ry0, rx1, ry1 = [int(v) for v in (center_rect[0] * w, center_rect[1] * h, center_rect[2] * w, center_rect[3] * h)]
        core_box[ry0:ry1, rx0:rx1] = True

    trapped = np.zeros((h, w), dtype=bool)
    if clean_ribbon_holes:
        trapped = (~outer_bg) & (~core_box) & (((resid < 20.0) & (shadow_neutral | cool_grey)) | ((resid < 12.0) & (grad < 5.0)))
        trapped_seed = ndimage.binary_dilation(trapped, iterations=1) & (~core_box) & (resid < 22.0)

    # Build strict GrabCut mask
    gc_mask = np.full((h, w), cv2.GC_PR_FGD, dtype=np.uint8)
    eroded_bg = ndimage.binary_erosion(outer_bg, iterations=3)
    gc_mask[eroded_bg] = cv2.GC_BGD
    gc_mask[outer_bg & (~eroded_bg)] = cv2.GC_PR_BGD
    if clean_ribbon_holes:
        gc_mask[trapped] = cv2.GC_BGD
        gc_mask[trapped_seed & (~trapped)] = cv2.GC_PR_BGD

    # Protect strong non-background interior AND fill interior convex-enclosed holes
    strong_fg = (resid > resid_tol * 2.0) & (~outer_bg) & (~shadow_neutral) & (~trapped)
    if not clean_ribbon_holes:
        strong_fg = ndimage.binary_fill_holes(strong_fg)
    if center_rect is not None:
        strong_fg |= (core_box & (~outer_bg))

    gc_mask[strong_fg] = cv2.GC_FGD

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    cv2.grabCut(bgr, gc_mask, None, bgd_model, fgd_model, 4, cv2.GC_INIT_WITH_MASK)

    fg_bin = (gc_mask == cv2.GC_FGD) | (gc_mask == cv2.GC_PR_FGD)
    # Never lose pixels inside strong_fg (e.g. bright white frosting inside cake!)
    fg_bin |= strong_fg
    fg_bin[outer_bg & shadow_neutral] = False
    if clean_ribbon_holes:
        fg_bin[trapped] = False

    lbl, n_comp = ndimage.label(fg_bin)
    if n_comp > 0:
        sizes = np.bincount(lbl.ravel())
        min_area = max(140, int(w * h * 0.0025))
        keep = sizes >= min_area
        keep[0] = False
        fg_bin = keep[lbl]

    if clean_ribbon_holes:
        filled = ndimage.binary_fill_holes(fg_bin)
        holes = filled & (~fg_bin)
        hl, hnc = ndimage.label(holes)
        if hnc > 0:
            hsizes = np.bincount(hl.ravel())
            fg_bin |= ((hsizes < 110)[hl] & (hl > 0))
    else:
        fg_bin = ndimage.binary_fill_holes(fg_bin)

    fg_u8 = (fg_bin.astype(np.uint8)) * 255
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    fg_u8 = cv2.morphologyEx(fg_u8, cv2.MORPH_CLOSE, kernel)
    alpha = cv2.GaussianBlur(fg_u8.astype(np.float32), (5, 5), 1.1)
    alpha = np.clip(alpha, 0, 255).astype(np.uint8)

    rgba = np.dstack([rgb, alpha])
    out_im = Image.fromarray(rgba, mode="RGBA")
    bbox = out_im.getbbox()
    if bbox:
        x0, y0, x1, y1 = bbox
        x0 = max(0, x0 - pad_px)
        y0 = max(0, y0 - pad_px)
        x1 = min(w, x1 + pad_px)
        y1 = min(h, y1 + pad_px)
        out_im = out_im.crop((x0, y0, x1, y1))

    out_im.save(out_path, format="PNG", optimize=True)
    return file_uri(out_path)


def studio_edge_bg_css(img_path: Path) -> str:
    """Sample perimeter studio cyclorama tone so `object-fit:contain` matches seamlessly."""
    with Image.open(img_path) as im:
        arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    top_rgb = 0.5 * (arr[:14, :14].mean(axis=(0, 1)) + arr[:14, -14:].mean(axis=(0, 1)))
    bot_rgb = 0.5 * (arr[-14:, :14].mean(axis=(0, 1)) + arr[-14:, -14:].mean(axis=(0, 1)))
    t = tuple(int(round(v)) for v in top_rgb)
    b = tuple(int(round(v)) for v in bot_rgb)
    return f"linear-gradient(180deg, rgb{t} 0%, rgb{b} 100%)"


# ---------------------------------------------------------------------------
# Font CSS & Base Reset
# ---------------------------------------------------------------------------
def build_font_css() -> str:
    """Emit @font-face declarations for local AButterflyOnaDaffodil + all Epilogue static weights."""
    epi_map = [
        ("300", "normal", "Epilogue-Light.ttf"),
        ("400", "normal", "Epilogue-Regular.ttf"),
        ("400", "italic", "Epilogue-Italic.ttf"),
        ("500", "normal", "Epilogue-Medium.ttf"),
        ("500", "italic", "Epilogue-MediumItalic.ttf"),
        ("600", "normal", "Epilogue-SemiBold.ttf"),
        ("600", "italic", "Epilogue-SemiBoldItalic.ttf"),
        ("700", "normal", "Epilogue-Bold.ttf"),
        ("700", "italic", "Epilogue-BoldItalic.ttf"),
        ("800", "normal", "Epilogue-ExtraBold.ttf"),
        ("900", "normal", "Epilogue-Black.ttf"),
    ]
    blocks = [
        f"""
        @font-face {{
          font-family: 'WISHDisplay';
          src: url('{file_uri(FONT_DAFFODIL)}') format('truetype');
          font-weight: 400;
          font-style: normal;
          font-display: block;
        }}
        """
    ]
    for weight, style, fname in epi_map:
        fpath = FONT_EPI_DIR / fname
        if fpath.is_file():
            blocks.append(
                f"""
                @font-face {{
                  font-family: 'Epilogue';
                  src: url('{file_uri(fpath)}') format('truetype');
                  font-weight: {weight};
                  font-style: {style};
                  font-display: block;
                }}
                """
            )
    return "\n".join(blocks)


def build_base_css(width: int, height: int) -> str:
    """Shared reset + PSD isolation & print-sheet visibility CSS."""
    return f"""
    {build_font_css()}
    *, *::before, *::after {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}
    html, body {{
      width: {width}px;
      height: {height}px;
      overflow: hidden;
      background: #FFFFFF;
      color: #1E1B18;
      font-family: 'Epilogue', system-ui, sans-serif;
      -webkit-font-smoothing: antialiased;
      text-rendering: geometricPrecision;
    }}
    .canvas-root {{
      position: relative;
      width: {width}px;
      height: {height}px;
      overflow: hidden;
    }}
    .psd-layer {{
      position: absolute;
      inset: 0;
      pointer-events: none;
    }}
    body.psd-isolate, html.psd-isolate {{
      background: transparent !important;
    }}
    body.psd-isolate .canvas-root {{
      background: transparent !important;
    }}
    body.psd-isolate .psd-layer {{
      visibility: hidden !important;
    }}
    body.psd-isolate .psd-layer.psd-active {{
      visibility: visible !important;
    }}
    body.mode-sheet [data-sheet-exclude="true"] {{
      display: none !important;
    }}
    .font-display {{
      font-family: 'WISHDisplay', cursive;
      font-weight: 400;
    }}
    .font-sans {{
      font-family: 'Epilogue', sans-serif;
    }}
    """


# ---------------------------------------------------------------------------
# Authentic WISH SVG Vectors, Slide 17 Motifs, Lace, Seals & QR Code
# ---------------------------------------------------------------------------
def svg_brand_vector(
    key: str,
    fill: str,
    width: float,
    *,
    stroke: str = "none",
    stroke_width: float = 0.0,
    extra_style: str = "",
) -> str:
    """Convert `BRAND_VECTORS[key]` Bezier contours into crisp scalable inline `<svg>`."""
    spec = BRAND_VECTORS[key]
    shapes = spec["shapes"]
    xs = [p[0] for sh in shapes for p in sh["outer"]]
    ys = [p[1] for sh in shapes for p in sh["outer"]]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    vw = max_x - min_x
    vh = max_y - min_y
    h = width * (vh / vw)

    paths: List[str] = []
    for sh in shapes:
        d_parts = []
        pts_o = sh["outer"]
        d_parts.append(
            "M " + " L ".join(f"{x:.5f} {(-y):.5f}" for x, y in pts_o) + " Z"
        )
        for hole in sh.get("holes", []):
            d_parts.append(
                "M " + " L ".join(f"{x:.5f} {(-y):.5f}" for x, y in hole) + " Z"
            )
        paths.append(
            f'<path d="{" ".join(d_parts)}" fill="{fill}" fill-rule="evenodd" '
            f'stroke="{stroke}" stroke-width="{stroke_width}"/>'
        )
    vb = f"{min_x:.5f} {-max_y:.5f} {vw:.5f} {vh:.5f}"
    style_attr = f' style="{extra_style}"' if extra_style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.1f}" height="{h:.1f}" '
        f'viewBox="{vb}"{style_attr}>{"".join(paths)}</svg>'
    )


def svg_star5(
    size: float,
    fill: str,
    *,
    stroke: str = "none",
    stroke_w: float = 0.0,
    offset_shadow: Optional[str] = None,
    rotate_deg: float = 0.0,
    cls: str = "",
    style: str = "",
) -> str:
    """Crisp 5-point WISH star SVG with optional pop-pastel offset shadow."""
    r_out = 42.0
    r_in = 17.5
    pts: List[str] = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{50 + r * math.cos(ang):.2f},{50 + r * math.sin(ang):.2f}")
    poly_pts = " ".join(pts)
    sh_svg = ""
    if offset_shadow:
        sh_svg = (
            f'<polygon points="{poly_pts}" transform="translate(6,6)" '
            f'fill="{offset_shadow}"/>'
        )
    rot_tf = f' transform="rotate({rotate_deg} 50 50)"' if rotate_deg else ""
    cls_attr = f' class="{cls}"' if cls else ""
    style_attr = f' style="{style}"' if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size:.1f}" height="{size:.1f}" '
        f'viewBox="0 0 100 100"{cls_attr}{style_attr}>'
        f'<g{rot_tf}>{sh_svg}'
        f'<polygon points="{poly_pts}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}" '
        f'stroke-linejoin="round"/></g></svg>'
    )


def svg_sparkle4(size: float, fill: str, style: str = "") -> str:
    """Crisp 4-point editorial diamond sparkle SVG."""
    style_attr = f' style="{style}"' if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size:.1f}" height="{size:.1f}" '
        f'viewBox="0 0 100 100"{style_attr}>'
        f'<path d="M50 4 Q53 47 96 50 Q53 53 50 96 Q47 53 4 50 Q47 47 50 4 Z" fill="{fill}"/>'
        f"</svg>"
    )


def svg_house_gable(width: float, fill: str, *, door_cutout: str = "", style: str = "") -> str:
    """Slide 17 symmetric gable house silhouette (#00E5FF)."""
    h = width * 1.18
    door = (
        f'<path d="M38 118 V86 A12 12 0 0 1 62 86 V118 Z" fill="{door_cutout}"/>'
        if door_cutout
        else ""
    )
    style_attr = f' style="{style}"' if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.1f}" height="{h:.1f}" '
        f'viewBox="0 0 100 118"{style_attr}>'
        f'<path d="M50 6 L96 42 L96 114 Q96 118 92 118 L8 118 Q4 118 4 114 L4 42 Z" fill="{fill}"/>'
        f"{door}</svg>"
    )


def svg_house_asym(width: float, fill: str, style: str = "") -> str:
    """Slide 17 asymmetric pitched-eave house silhouette (#CEFF05 Acid Lime)."""
    h = width * 0.96
    style_attr = f' style="{style}"' if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.1f}" height="{h:.1f}" '
        f'viewBox="0 0 120 115"{style_attr}>'
        f'<path d="M40 8 L114 48 Q119 52 115 58 L104 60 L104 106 Q104 112 98 112 '
        f'L20 112 Q14 112 14 106 L14 60 L6 57 Q1 53 5 47 Z" fill="{fill}"/>'
        f"</svg>"
    )


def svg_scalloped_heart(size: float, fill: str, *, inner_star: str = "", style: str = "") -> str:
    """Slide 17 scalloped-edge heart motif (#FF2E9B)."""
    h = size * 0.94
    pts: List[str] = []
    # Parametric heart with gentle lace scallop modulation
    n_pts = 160
    for i in range(n_pts):
        t = (i / n_pts) * 2.0 * math.pi
        hx = 16.0 * (math.sin(t) ** 3)
        hy = -(
            13.0 * math.cos(t)
            - 5.0 * math.cos(2 * t)
            - 2.0 * math.cos(3 * t)
            - math.cos(4 * t)
        )
        # Outward normal approximation for subtle crisp scallop ripples
        scallop = 0.65 * abs(math.sin(t * 16.0))
        mag = math.hypot(hx, hy) or 1.0
        sx = 50.0 + (hx + (hx / mag) * scallop) * 2.45
        sy = 49.0 + (hy + (hy / mag) * scallop) * 2.45
        pts.append(f"{sx:.2f},{sy:.2f}")
    star_in = ""
    if inner_star:
        s_pts = []
        for k in range(10):
            a = math.radians(-90 + k * 36)
            r = 16 if k % 2 == 0 else 7
            s_pts.append(f"{50 + r * math.cos(a):.1f},{52 + r * math.sin(a):.1f}")
        star_in = f'<polygon points="{" ".join(s_pts)}" fill="{inner_star}"/>'
    style_attr = f' style="{style}"' if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size:.1f}" height="{h:.1f}" '
        f'viewBox="0 0 100 94"{style_attr}>'
        f'<polygon points="{" ".join(pts)}" fill="{fill}"/>{star_in}</svg>'
    )


def svg_scalloped_lace_band(
    width: float,
    scallop_w: float,
    fill: str,
    *,
    dot_fill: str = "#FFFFFF",
    stroke: str = "none",
    stroke_w: float = 0.0,
    band_h: float = 14.0,
    direction: str = "down",
    style: str = "",
) -> str:
    """Crisp vector Swiss scalloped lace strip with eyelet dots."""
    count = max(2, int(round(width / scallop_w)))
    sw = width / count
    r = sw * 0.5
    total_h = band_h + r + 4.0
    if direction == "down":
        d = [f"M 0 0 L {width:.2f} 0 L {width:.2f} {band_h:.2f}"]
        for i in range(count - 1, -1, -1):
            x0 = i * sw
            d.append(f"A {r:.2f} {r:.2f} 0 0 1 {x0:.2f} {band_h:.2f}")
        d.append("Z")
        dots = "".join(
            f'<circle cx="{(i + 0.5) * sw:.2f}" cy="{band_h + r * 0.34:.2f}" '
            f'r="{max(2.0, r * 0.16):.2f}" fill="{dot_fill}"/>'
            for i in range(count)
        )
    else:
        y_base = total_h - band_h
        d = [f"M 0 {total_h:.2f} L 0 {y_base:.2f}"]
        for i in range(count):
            x1 = (i + 1) * sw
            d.append(f"A {r:.2f} {r:.2f} 0 0 1 {x1:.2f} {y_base:.2f}")
        d.append(f"L {width:.2f} {total_h:.2f} Z")
        dots = "".join(
            f'<circle cx="{(i + 0.5) * sw:.2f}" cy="{y_base - r * 0.34:.2f}" '
            f'r="{max(2.0, r * 0.16):.2f}" fill="{dot_fill}"/>'
            for i in range(count)
        )
    style_attr = f' style="{style}"' if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.1f}" height="{total_h:.1f}" '
        f'viewBox="0 0 {width:.1f} {total_h:.1f}"{style_attr}>'
        f'<path d="{" ".join(d)}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>'
        f"{dots}</svg>"
    )


def svg_curved_foil_seal(
    size: float = 168.0,
    top_text: str = "MAISON WISH PASTRY",
    bottom_text: str = "EST. 2026 • SAIGON",
    *,
    bg_a: str = "#FF2E9B",
    bg_b: str = "#C81473",
    rim: str = "#FE82DE",
    style: str = "",
) -> str:
    """Scalloped hot-rose satin seal with curved SVG circular <textPath> and W-Star core."""
    uid = hashlib.sha1(f"{top_text}:{bottom_text}:{bg_a}:{size}".encode()).hexdigest()[:6]
    # 22-lobe scalloped rosette polygon
    n_pts = 176
    pts: List[str] = []
    for i in range(n_pts):
        ang = (i / n_pts) * 2.0 * math.pi
        rad = 84.0 + 5.5 * math.cos(22 * ang)
        pts.append(f"{100 + rad * math.cos(ang):.2f},{100 + rad * math.sin(ang):.2f}")
    # Embed tiny crisp W_STAR_MARK inside center
    spec = BRAND_VECTORS["W_STAR_MARK"]
    w_paths = []
    for sh in spec["shapes"]:
        d_p = ["M " + " L ".join(f"{100 + x * 64:.2f} {102 - y * 64:.2f}" for x, y in sh["outer"]) + " Z"]
        for h in sh.get("holes", []):
            d_p.append("M " + " L ".join(f"{100 + x * 64:.2f} {102 - y * 64:.2f}" for x, y in h) + " Z")
        w_paths.append(f'<path d="{" ".join(d_p)}" fill="#FFFFFF" fill-rule="evenodd"/>')

    style_attr = f' style="{style}"' if style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size:.1f}" height="{size:.1f}" '
        f'viewBox="0 0 200 200"{style_attr}>'
        f"<defs>"
        f'<linearGradient id="foil_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{rim}"/><stop offset="42%" stop-color="{bg_a}"/>'
        f'<stop offset="100%" stop-color="{bg_b}"/></linearGradient>'
        f'<path id="arcT_{uid}" d="M 38,100 A 62,62 0 1,1 162,100"/>'
        f'<path id="arcB_{uid}" d="M 32,106 A 68,68 0 0,0 168,106"/>'
        f"</defs>"
        f'<polygon points="{" ".join(pts)}" fill="url(#foil_{uid})" stroke="#FFFFFF" stroke-width="2.5"/>'
        f'<circle cx="100" cy="100" r="72" fill="none" stroke="rgba(255,255,255,0.65)" stroke-width="1.2" stroke-dasharray="3 3"/>'
        f'<circle cx="100" cy="100" r="46" fill="rgba(200,20,115,0.32)" stroke="rgba(255,255,255,0.8)" stroke-width="1.5"/>'
        f'<text fill="#FFFFFF" font-family="Epilogue,sans-serif" font-size="11.5" font-weight="800" letter-spacing="2.2">'
        f'<textPath href="#arcT_{uid}" startOffset="50%" text-anchor="middle">{top_text}</textPath></text>'
        f'<text fill="#FFF96D" font-family="Epilogue,sans-serif" font-size="10.5" font-weight="800" letter-spacing="2.0">'
        f'<textPath href="#arcB_{uid}" startOffset="50%" text-anchor="middle">{bottom_text}</textPath></text>'
        f'{"".join(w_paths)}'
        f"</svg>"
    )


def svg_qr_code(
    url: str = "https://wishesvn.store",
    size: float = 136.0,
    fg: str = "#1E1B18",
    bg: str = "#FFFFFF",
) -> str:
    """Emit genuine scannable ISO/IEC 18004 QR Code as crisp inline SVG."""
    from Build_KV_Social_PSD import generate_qr_matrix  # noqa: E402

    mat = generate_qr_matrix(url)
    n = len(mat)
    q = 2
    tot = n + 2 * q
    rects = [f'<rect width="{tot}" height="{tot}" fill="{bg}" rx="1.4"/>']
    for r in range(n):
        for c in range(n):
            if mat[r][c]:
                rects.append(f'<rect x="{c + q}" y="{r + q}" width="1.02" height="1.02" fill="{fg}"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size:.1f}" height="{size:.1f}" '
        f'viewBox="0 0 {tot} {tot}" shape-rendering="crispEdges">{"".join(rects)}</svg>'
    )


def slide15_palette_bar_html() -> str:
    """Render official 6-color Slide 15 palette legend at print-legible 17-19px sizing."""
    items = []
    for label, hx, border in SLIDE_15_SWATCHES:
        items.append(
            f'<div style="display:flex;align-items:center;gap:8px;">'
            f'<span style="display:inline-block;width:22px;height:22px;border-radius:50%;'
            f'background:{hx};border:{border};flex-shrink:0;"></span>'
            f'<div style="line-height:1.12;">'
            f'<div style="font-size:16px;font-weight:800;color:#1E1B18;white-space:nowrap;">{label}</div>'
            f'<div style="font-size:14px;font-weight:700;color:#4A3B32;font-family:monospace;">{hx}</div>'
            f"</div></div>"
        )
    return (
        '<div style="display:flex;align-items:center;gap:22px;flex-wrap:nowrap;">'
        + "".join(items)
        + "</div>"
    )


# ---------------------------------------------------------------------------
# Playwright Chromium Renderer + Multi-Layer PSD Exporter
# ---------------------------------------------------------------------------
@dataclass
class PsdLayerSpec:
    dom_id: str
    layer_name: str
    opacity: int = 255
    visible: bool = True


class WishChromiumPsdRenderer:
    """Manages one Chromium instance for blazing-fast 300 DPI PNG + multi-layer PSD exports."""

    def __init__(self) -> None:
        self._pw: Optional[Playwright] = None
        self._browser: Optional[Browser] = None

    def __enter__(self) -> "WishChromiumPsdRenderer":
        self._pw = sync_playwright().start()
        launch_args = [
            "--allow-file-access-from-files",
            "--disable-web-security",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--disable-features=CDPScreenshotNewSurface",
            "--font-render-hinting=none",
        ]
        try:
            # Prefer Playwright's isolated headless shell first so user's live Chrome/Edge GPU tracer never contends
            self._browser = self._pw.chromium.launch(args=launch_args)
        except Exception:
            for ch in ("chrome", "msedge"):
                try:
                    self._browser = self._pw.chromium.launch(channel=ch, args=launch_args)
                    break
                except Exception:
                    continue
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        import os
        import threading

        watchdog = None
        if exc_type is None:
            sys.stdout.flush()
            sys.stderr.flush()
            watchdog = threading.Timer(6.0, os._exit, args=(0,))
            watchdog.daemon = True
            watchdog.start()
        try:
            if self._browser is not None:
                self._browser.close()
            if self._pw is not None:
                self._pw.stop()
        finally:
            if watchdog is not None:
                watchdog.cancel()

    def render_design(
        self,
        *,
        slug: str,
        html: str,
        width: int,
        height: int,
        out_png: Path,
        out_psd: Optional[Path] = None,
        psd_groups: Optional[Sequence[Tuple[str, Sequence[PsdLayerSpec]]]] = None,
        sheet_png: Optional[Path] = None,
        sheet_selector: Optional[str] = None,
        sheet_crop: Optional[Tuple[int, int, int, int]] = None,
        dpi: int = 300,
    ) -> Dict[str, Any]:
        assert self._browser is not None, "Use inside `with WishChromiumPsdRenderer() as r:`"
        HTML_TMP_DIR.mkdir(parents=True, exist_ok=True)
        out_png.parent.mkdir(parents=True, exist_ok=True)

        tmp_html = HTML_TMP_DIR / f"{slug}.html"
        tmp_html.write_text(html, encoding="utf-8")

        page = self._browser.new_page(
            viewport={"width": width, "height": height},
            device_scale_factor=1,
        )
        page.set_default_timeout(120000)
        result: Dict[str, Any] = {"slug": slug, "size": (width, height)}
        try:
            page.goto(tmp_html.as_uri(), wait_until="load", timeout=120000)
            page.evaluate(
                """async () => {
                    await document.fonts.ready;
                    await Promise.all(Array.from(document.images).map(img =>
                        img.complete ? Promise.resolve() : new Promise(res => {
                            img.addEventListener('load', res, {once: true});
                            img.addEventListener('error', res, {once: true});
                        })
                    ));
                }"""
            )
            page.wait_for_timeout(80)

            # 1. Main Full-Composition 300 DPI PNG
            raw_main = HTML_TMP_DIR / f"{slug}_main.png"
            page.screenshot(path=str(raw_main), omit_background=False, animations="disabled", timeout=90000)
            with Image.open(raw_main) as im_m:
                rgb_main = im_m.convert("RGB")
                rgb_main.save(out_png, format="PNG", dpi=(dpi, dpi), optimize=True)
            result["png"] = str(out_png)
            result["png_bytes"] = out_png.stat().st_size

            # 2. Optional Standalone Technical Print Sheet (clean dieline only)
            if sheet_png is not None:
                sheet_png.parent.mkdir(parents=True, exist_ok=True)
                page.evaluate(
                    """() => {
                        document.body.classList.add('mode-sheet');
                        document.documentElement.style.background = '#FFFFFF';
                        document.body.style.background = '#FFFFFF';
                    }"""
                )
                page.wait_for_timeout(50)
                raw_sheet = HTML_TMP_DIR / f"{slug}_sheet.png"
                if sheet_selector:
                    loc = page.locator(sheet_selector).first
                    loc.screenshot(path=str(raw_sheet), omit_background=False, animations="disabled", timeout=90000)
                    with Image.open(raw_sheet) as im_s:
                        im_s.convert("RGB").save(sheet_png, format="PNG", dpi=(dpi, dpi), optimize=True)
                else:
                    page.screenshot(path=str(raw_sheet), omit_background=False, animations="disabled", timeout=90000)
                    with Image.open(raw_sheet) as im_s:
                        im_rgb = im_s.convert("RGB")
                        if sheet_crop:
                            im_rgb = im_rgb.crop(sheet_crop)
                        im_rgb.save(sheet_png, format="PNG", dpi=(dpi, dpi), optimize=True)
                with Image.open(sheet_png) as im_check:
                    result["sheet_png"] = str(sheet_png)
                    result["sheet_size"] = im_check.size
                    result["sheet_bytes"] = sheet_png.stat().st_size
                page.evaluate("() => document.body.classList.remove('mode-sheet')")

            # 3. Layered Native Photoshop .psd Export (DOM-isolated RGBA per semantic layer)
            if out_psd is not None and psd_groups:
                out_psd.parent.mkdir(parents=True, exist_ok=True)
                page.evaluate(
                    """() => {
                        document.documentElement.classList.add('psd-isolate');
                        document.body.classList.add('psd-isolate');
                    }"""
                )
                psd_layers: List[LayerTuple] = []
                for grp_name, specs in psd_groups:
                    children: List[LayerTuple] = []
                    for spec in specs:
                        found = page.evaluate(
                            """(domId) => {
                                document.querySelectorAll('.psd-layer').forEach(el => el.classList.remove('psd-active'));
                                const target = document.querySelector(`[data-psd-id="${domId}"]`);
                                if (!target) return false;
                                target.classList.add('psd-active');
                                return true;
                            }""",
                            spec.dom_id,
                        )
                        if not found:
                            raise ValueError(f"Missing DOM layer data-psd-id={spec.dom_id!r} in {slug}")
                        page.wait_for_timeout(15)
                        lyr_png = HTML_TMP_DIR / f"{slug}_lyr_{spec.dom_id}.png"
                        page.screenshot(path=str(lyr_png), omit_background=True, animations="disabled", timeout=90000)
                        with Image.open(lyr_png) as im_l:
                            rgba_l = im_l.convert("RGBA")
                        # Skip completely empty layers
                        if rgba_l.getbbox() is not None:
                            children.append((spec.layer_name, rgba_l, 0, 0, spec.opacity, spec.visible))
                    if children:
                        psd_layers.extend(wrap_layer_group(grp_name, children))

                write_psd(
                    out_psd,
                    width,
                    height,
                    psd_layers,
                    dpi=dpi,
                    compression="rle",
                    trim_transparent=True,
                )
                psd_info = validate_psd(out_psd)
                result["psd"] = psd_info
        finally:
            page.close()
        return result
