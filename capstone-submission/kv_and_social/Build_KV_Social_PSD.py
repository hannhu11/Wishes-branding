#!/usr/bin/env python3
"""
WISH Pastry — Master Key Visual (KV) & Social Media Campaign Generator
======================================================================
Generates 300 DPI editorial PNGs AND multi-layer editable Adobe Photoshop (.psd)
files organized into 6 semantic layer groups:
  1. Background
  2. Photography
  3. Frames_Ornament
  4. Brand_Logo
  5. Typography
  6. Badges

Strict Brand & Craft Compliance:
- Palette harmonized with WISH V3 Maison Couture Identity:
    Porcelain Ivory #FAF5F0 | Blush Pearl #FFE8F4 | Whisper Aqua #DCF6FC
    Buttercream #FFFBE3 | Champagne Brass #C8A048 | Deep Espresso Ink #3A241A
    WISH Signature Magenta #FF2E9B | Deep Magenta #C81473 | Deep Cyan #007A8C
- Authentic high-resolution WISH Campaign & Catalogue photography (zero distortion).
- Strict TTF glyph verification: AButterflyOnaDaffodil (English display ONLY),
  Epilogue static family (Vietnamese + English editorial copy).
- Pure-Python ISO/IEC 18004 QR Code encoder for https://wishesvn.store.
- Imports capstone-submission/scripts/psd_writer.py for native layered .psd export.

Usage:
  python Build_KV_Social_PSD.py                     # Build all ready deliverables
  python Build_KV_Social_PSD.py --only KV_01 KV_02  # Build specific targets
  python Build_KV_Social_PSD.py --include-social03  # Include SOCIAL_03 (after V3 packaging lands)
  python Build_KV_Social_PSD.py --skip-psd          # Render PNGs only (preview pass)
"""

from __future__ import annotations

import argparse
import math
import os
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Paths & Environment
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
CAPSTONE_DIR = SCRIPT_DIR.parent
ROOT_DIR = CAPSTONE_DIR.parent
PSD_OUT_DIR = SCRIPT_DIR / "psd"
SCRIPTS_DIR = CAPSTONE_DIR / "scripts"
WISHES_DIR = ROOT_DIR / "Wishes"
CAMPAIGN_DIR = WISHES_DIR / "Hình" / "Campaign"
LOOKBOOK_DIR = CAMPAIGN_DIR / "LookBook"
CATALOGUE_DIR = WISHES_DIR / "Hình" / "Catalogue"
PACKAGING_DIR = ROOT_DIR / "public" / "assets" / "packaging"
STORE_RENDERS_DIR = ROOT_DIR / "blender-wish-store" / "renders"

FONT_DAFFODIL = WISHES_DIR / "abutterflyonadaffodil" / "AButterflyOnaDaffodil.ttf"
FONT_EPI_DIR = WISHES_DIR / "Epilogue" / "static"
LOGO_PATH = WISHES_DIR / "logo wish-15.png"

# Import authentic extracted WISH vector emblems if available
sys.path.insert(0, str(ROOT_DIR / "blender-wish-store" / "scripts"))
try:
    from brand_vectors import BRAND_VECTORS
except Exception:
    BRAND_VECTORS = {}

# ---------------------------------------------------------------------------
# Unified V3 Maison Couture Color System (RGBA)
# ---------------------------------------------------------------------------
C_IVORY = (255, 255, 255, 255)        # #FFFFFF Pure coated gallery canvas (replaces V3 warm beige AI tint)
C_WHITE = (255, 255, 255, 255)        # #FFFFFF Pure gallery white
C_CREAM = (255, 255, 255, 255)        # #FFFFFF Clean editorial surface
C_BLUSH = (254, 130, 222, 255)        # #FE82DE Official Slide 15 Sweetcore Pink
C_BLUSH_SOFT = (255, 232, 246, 255)   # #FFE8F6 Airy pastel blossom tint
C_BLUSH_DEEP = (255, 46, 155, 255)    # #FF2E9B Signature WISH Hot Pink
C_AQUA = (0, 229, 255, 255)           # #00E5FF Official Slide 15 Electric Aqua
C_AQUA_SOFT = (224, 251, 255, 255)    # #E0FBFF Whisper Glacier Sky tint
C_BUTTER = (255, 249, 109, 255)       # #FFF96D Official Slide 15 Starlight Yellow
C_LIME = (206, 255, 5, 255)           # #CEFF05 Official Slide 15 Zest Lime micro-sparkle
C_BRASS = (255, 46, 155, 255)         # Deprecated brass remapped -> #FF2E9B Signature Rose
C_BRASS_DARK = (0, 122, 140, 255)     # Deprecated dark brass remapped -> #007A8C Teal-Cyan Ink
C_BRASS_SOFT = (254, 130, 222, 255)   # Deprecated soft brass remapped -> #FE82DE Blush Pink
C_PINK = (255, 46, 155, 255)          # #FF2E9B WISH Signature Magenta
C_PINK_DEEP = (200, 20, 115, 255)     # #C81473 WCAG AA+ Deep Rose text
C_CYAN_DEEP = (0, 122, 140, 255)      # #007A8C WCAG AA+ Deep Cyan text
C_INK = (30, 27, 24, 255)             # #1E1B18 Architectural Neutral Charcoal Ink
C_COCOA = (94, 86, 80, 255)           # #5E5650 Clean Neutral Cool Slate copy
C_HAIRLINE = (222, 226, 232, 255)     # Crisp hairline silver divider
PKG_SOLO_DIR = ROOT_DIR / "blender-wish-store" / "renders_pkg_v4"

# ---------------------------------------------------------------------------
# Font Management + Strict TTF Cmap Verification (Zero Tofu Guarantee)
# ---------------------------------------------------------------------------
_CMAP_CACHE: Dict[Path, set] = {}
_FONT_CACHE: Dict[Tuple[Path, int], ImageFont.FreeTypeFont] = {}


def _load_ttf_cmap(path: Path) -> set:
    if path in _CMAP_CACHE:
        return _CMAP_CACHE[path]
    data = path.read_bytes()
    num_tables = struct.unpack(">H", data[4:6])[0]
    cmap_off = None
    for i in range(num_tables):
        tag, _, off, _ = struct.unpack(">4sIII", data[12 + i * 16 : 28 + i * 16])
        if tag == b"cmap":
            cmap_off = off
            break
    chars = set()
    if cmap_off is not None:
        n_sub = struct.unpack(">H", data[cmap_off + 2 : cmap_off + 4])[0]
        for i in range(n_sub):
            _, _, off = struct.unpack(">HHI", data[cmap_off + 4 + i * 8 : cmap_off + 12 + i * 8])
            sub = cmap_off + off
            fmt = struct.unpack(">H", data[sub : sub + 2])[0]
            if fmt == 4:
                seg_cnt = struct.unpack(">H", data[sub + 6 : sub + 8])[0] // 2
                ends = struct.unpack(f">{seg_cnt}H", data[sub + 14 : sub + 14 + seg_cnt * 2])
                starts = struct.unpack(
                    f">{seg_cnt}H",
                    data[sub + 16 + seg_cnt * 2 : sub + 16 + seg_cnt * 4],
                )
                for s, e in zip(starts, ends):
                    if s != 0xFFFF:
                        chars.update(range(s, e + 1))
            elif fmt == 12:
                ng = struct.unpack(">I", data[sub + 12 : sub + 16])[0]
                for g in range(ng):
                    s, e, _ = struct.unpack(">III", data[sub + 16 + g * 12 : sub + 28 + g * 12])
                    chars.update(range(s, e + 1))
    _CMAP_CACHE[path] = chars
    return chars


def get_font(style: str, size: int) -> Tuple[ImageFont.FreeTypeFont, Path]:
    """Load WISH brand font. style='display' uses AButterflyOnaDaffodil; else Epilogue static."""
    if style == "display":
        path = FONT_DAFFODIL
    else:
        weight_map = {
            "regular": "Epilogue-Regular.ttf",
            "medium": "Epilogue-Medium.ttf",
            "semibold": "Epilogue-SemiBold.ttf",
            "bold": "Epilogue-Bold.ttf",
            "extrabold": "Epilogue-ExtraBold.ttf",
            "italic": "Epilogue-Italic.ttf",
            "medium_italic": "Epilogue-MediumItalic.ttf",
            "semibold_italic": "Epilogue-SemiBoldItalic.ttf",
            "bold_italic": "Epilogue-BoldItalic.ttf",
        }
        path = FONT_EPI_DIR / weight_map[style]
    key = (path, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(str(path), size)
    return _FONT_CACHE[key], path


def assert_glyphs(path: Path, text: str) -> None:
    cmap = _load_ttf_cmap(path)
    missing = [ch for ch in text if ch not in (" ", "\n", "\t") and ord(ch) not in cmap]
    if missing:
        raise ValueError(
            f"Missing glyph(s) {[(c, hex(ord(c))) for c in sorted(set(missing))]} "
            f"in font {path.name} for text: {text!r}"
        )


# ---------------------------------------------------------------------------
# Layered Artwork Model (6 Semantic Photoshop Layer Groups)
# ---------------------------------------------------------------------------
GROUP_ORDER = [
    "Background",
    "Photography",
    "Frames_Ornament",
    "Brand_Logo",
    "Typography",
    "Badges",
]


@dataclass
class LayerItem:
    name: str
    image: Image.Image
    x: int = 0
    y: int = 0
    opacity: int = 255
    visible: bool = True


@dataclass
class LayeredArtwork:
    slug: str
    width: int
    height: int
    dpi: int = 300
    groups: Dict[str, List[LayerItem]] = field(
        default_factory=lambda: {g: [] for g in GROUP_ORDER}
    )

    def add(
        self,
        group: str,
        name: str,
        img: Image.Image,
        x: int = 0,
        y: int = 0,
        opacity: int = 255,
        visible: bool = True,
    ) -> None:
        if group not in self.groups:
            raise ValueError(f"Unknown Photoshop layer group: {group}")
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        # Trim transparent bounds to keep PSD lean while preserving exact (x, y) placement
        bbox = img.getbbox()
        if bbox is None:
            return
        if bbox != (0, 0, img.width, img.height):
            img = img.crop(bbox)
            x += bbox[0]
            y += bbox[1]
        self.groups[group].append(LayerItem(name, img, int(x), int(y), int(opacity), bool(visible)))

    def composite(self) -> Image.Image:
        canvas = Image.new("RGBA", (self.width, self.height), C_IVORY)
        for group in GROUP_ORDER:
            for item in self.groups[group]:
                if not item.visible:
                    continue
                layer = item.image
                if item.opacity < 255:
                    r, g, b, a = layer.split()
                    a = a.point(lambda p: int(p * item.opacity / 255))
                    layer = Image.merge("RGBA", (r, g, b, a))
                canvas.alpha_composite(layer, (item.x, item.y))
        return canvas.convert("RGB")

    def psd_grouped_layers(self, wrap_fn=None) -> List[Tuple[str, Optional[Image.Image], int, int, int, bool]]:
        """Return bottom-to-top layers wrapped in native Photoshop lsct layer groups."""
        out: List[Tuple[str, Optional[Image.Image], int, int, int, bool]] = []
        for group in GROUP_ORDER:
            items = self.groups[group]
            if not items:
                continue
            children = [(it.name, it.image, it.x, it.y, it.opacity, it.visible) for it in items]
            if wrap_fn is not None:
                out.extend(wrap_fn(group, children))
            else:
                out.extend(
                    (f"{group} / {it.name}", it.image, it.x, it.y, it.opacity, it.visible)
                    for it in items
                )
        return out


# ---------------------------------------------------------------------------
# Pure-Python ISO/IEC 18004 QR Code Generator (Version 2-M, 25x25 modules)
# Encodes https://wishesvn.store (22 bytes <= 28-byte V2-M capacity) genuinely!
# ---------------------------------------------------------------------------
def _gf_mul(a: int, b: int) -> int:
    res = 0
    while b:
        if b & 1:
            res ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11D
        b >>= 1
    return res


def _rs_encode(data: List[int], ec_len: int) -> List[int]:
    # Build generator polynomial (x - 2^0)(x - 2^1)...(x - 2^(ec_len-1))
    gen = [1]
    p = 1
    for _ in range(ec_len):
        nxt = [0] * (len(gen) + 1)
        for i, c in enumerate(gen):
            nxt[i] ^= c
            nxt[i + 1] ^= _gf_mul(c, p)
        gen = nxt
        p = _gf_mul(p, 2)
    rem = list(data) + [0] * ec_len
    for i in range(len(data)):
        coef = rem[i]
        if coef != 0:
            for j in range(1, len(gen)):
                rem[i + j] ^= _gf_mul(gen[j], coef)
    return rem[len(data) :]


def generate_qr_matrix(url: str) -> List[List[int]]:
    """Generate genuine scannable ISO/IEC 18004 Version 2-M QR code (25x25)."""
    payload = url.encode("utf-8")
    assert len(payload) <= 28, "URL exceeds Version 2-M byte capacity"
    # Byte mode (0100), 8-bit length, payload bytes, terminator + padding to 28 codewords
    bits: List[int] = []

    def push_bits(val: int, count: int) -> None:
        for i in range(count - 1, -1, -1):
            bits.append((val >> i) & 1)

    push_bits(0b0100, 4)
    push_bits(len(payload), 8)
    for b in payload:
        push_bits(b, 8)
    # Terminator up to 4 zero bits
    term = min(4, 28 * 8 - len(bits))
    push_bits(0, term)
    while len(bits) % 8 != 0:
        bits.append(0)
    codewords = [
        int("".join(str(b) for b in bits[i : i + 8]), 2) for i in range(0, len(bits), 8)
    ]
    pad_bytes = [0xEC, 0x11]
    idx = 0
    while len(codewords) < 28:
        codewords.append(pad_bytes[idx % 2])
        idx += 1
    # Version 2-M: 1 block, 28 data codewords, 16 EC codewords -> 44 total (352 bits + 7 rem)
    ec = _rs_encode(codewords, 16)
    all_cw = codewords + ec
    bitstream: List[int] = []
    for cw in all_cw:
        for i in range(7, -1, -1):
            bitstream.append((cw >> i) & 1)
    bitstream.extend([0] * 7)

    size = 25
    mat = [[-1] * size for _ in range(size)]
    is_func = [[False] * size for _ in range(size)]

    def set_func(r: int, c: int, val: int) -> None:
        if 0 <= r < size and 0 <= c < size:
            mat[r][c] = val
            is_func[r][c] = True

    # Finder patterns + separators
    for fr, fc in ((0, 0), (0, size - 7), (size - 7, 0)):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = fr + dr, fc + dc
                if 0 <= r < size and 0 <= c < size:
                    in_outer = 0 <= dr <= 6 and 0 <= dc <= 6
                    on_border = dr in (0, 6) or dc in (0, 6)
                    in_center = 2 <= dr <= 4 and 2 <= dc <= 4
                    set_func(r, c, 1 if (in_outer and (on_border or in_center)) else 0)

    # Alignment pattern at (18, 18) for Version 2
    for dr in range(-2, 3):
        for dc in range(-2, 3):
            v = 1 if (abs(dr) == 2 or abs(dc) == 2 or (dr == 0 and dc == 0)) else 0
            set_func(18 + dr, 18 + dc, v)

    # Timing patterns
    for i in range(8, size - 8):
        v = 1 if i % 2 == 0 else 0
        set_func(6, i, v)
        set_func(i, 6, v)

    # Dark module + reserve format areas
    set_func(4 * 2 + 9, 8, 1)
    for i in range(9):
        if not is_func[8][i]:
            set_func(8, i, 0)
        if not is_func[i][8]:
            set_func(i, 8, 0)
    for i in range(8):
        set_func(8, size - 1 - i, 0)
    for i in range(7):
        set_func(size - 1 - i, 8, 0)

    # Place data bits in zigzag columns
    bi = 0
    up = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if up else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not is_func[r][c]:
                    mat[r][c] = bitstream[bi] if bi < len(bitstream) else 0
                    bi += 1
        col -= 2
        up = not up

    # Mask pattern 0: (r + c) % 2 == 0 (evaluate all 8 masks for lowest penalty)
    mask_fns = [
        lambda r, c: (r + c) % 2 == 0,
        lambda r, c: r % 2 == 0,
        lambda r, c: c % 3 == 0,
        lambda r, c: (r + c) % 3 == 0,
        lambda r, c: ((r // 2) + (c // 3)) % 2 == 0,
        lambda r, c: ((r * c) % 2) + ((r * c) % 3) == 0,
        lambda r, c: (((r * c) % 2) + ((r * c) % 3)) % 2 == 0,
        lambda r, c: (((r + c) % 2) + ((r * c) % 3)) % 2 == 0,
    ]

    def format_bits(ec_bits: int, mask_id: int) -> int:
        data5 = (ec_bits << 3) | mask_id
        rem = data5 << 10
        for i in range(14, 9, -1):
            if rem & (1 << i):
                rem ^= 0x537 << (i - 10)
        return ((data5 << 10) | rem) ^ 0x5412

    def apply_mask(mask_id: int) -> List[List[int]]:
        fn = mask_fns[mask_id]
        out = [row[:] for row in mat]
        for r in range(size):
            for c in range(size):
                if not is_func[r][c] and fn(r, c):
                    out[r][c] ^= 1
        # EC level M = 00
        fb = format_bits(0b00, mask_id)
        fcoords1 = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
                    (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
        fcoords2 = [(size - 1 - i, 8) for i in range(7)] + [(8, size - 8 + i) for i in range(8)]
        for i in range(15):
            bit = (fb >> (14 - i)) & 1
            r1, c1 = fcoords1[i]
            r2, c2 = fcoords2[i]
            out[r1][c1] = bit
            out[r2][c2] = bit
        return out

    def penalty(grid: List[List[int]]) -> int:
        score = 0
        # Rule 1: runs >= 5
        for line in grid + [[grid[r][c] for r in range(size)] for c in range(size)]:
            run = 1
            for i in range(1, size):
                if line[i] == line[i - 1]:
                    run += 1
                    if run == 5:
                        score += 3
                    elif run > 5:
                        score += 1
                else:
                    run = 1
        # Rule 2: 2x2 blocks
        for r in range(size - 1):
            for c in range(size - 1):
                if grid[r][c] == grid[r][c + 1] == grid[r + 1][c] == grid[r + 1][c + 1]:
                    score += 3
        # Rule 4: balance
        dark = sum(sum(row) for row in grid)
        pct = dark * 100 / (size * size)
        score += int(abs(pct - 50) // 5) * 10
        return score

    best = min((apply_mask(m) for m in range(8)), key=penalty)
    return best


def render_qr_image(url: str, px_size: int, fg=C_INK, bg=C_WHITE) -> Image.Image:
    mat = generate_qr_matrix(url)
    n = len(mat)
    quiet = 2
    total = n + quiet * 2
    scale = max(2, px_size // total)
    raw = Image.new("RGBA", (total * scale, total * scale), bg)
    dr = ImageDraw.Draw(raw)
    for r in range(n):
        for c in range(n):
            if mat[r][c]:
                x0 = (c + quiet) * scale
                y0 = (r + quiet) * scale
                dr.rectangle([x0, y0, x0 + scale - 1, y0 + scale - 1], fill=fg)
    if raw.width != px_size:
        raw = raw.resize((px_size, px_size), Image.Resampling.NEAREST)
    return raw


# ---------------------------------------------------------------------------
# Craft & Graphics Primitives (2x Supersampled Anti-Aliased Vector Drawing)
# ---------------------------------------------------------------------------
def make_cotton_paper(
    width: int,
    height: int,
    base_rgb: Tuple[int, int, int] = (250, 245, 240),
    seed: int = 2026,
    grain_sigma: float = 1.9,
) -> Image.Image:
    """Create archival 350gsm warm French cotton paper texture."""
    rng = np.random.default_rng(seed)
    # Generate at half-res and smooth subtly for organic paper fibers
    gw, gh = max(64, width // 2), max(64, height // 2)
    noise = rng.normal(0.0, grain_sigma, (gh, gw, 1)).astype(np.float32)
    base = np.zeros((gh, gw, 3), dtype=np.float32)
    base[:, :, 0] = base_rgb[0]
    base[:, :, 1] = base_rgb[1]
    base[:, :, 2] = base_rgb[2]
    # Subtle warm radial light lift from upper center
    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    dx = (xx / gw - 0.5) * 1.4
    dy = (yy / gh - 0.35) * 1.4
    vig = np.clip(1.0 - 0.025 * (dx * dx + dy * dy), 0.96, 1.01)[:, :, None]
    arr = np.clip(base * vig + noise, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr, mode="RGB").resize((width, height), Image.Resampling.BILINEAR)
    return img.convert("RGBA")


def draw_pinstripe_band(
    width: int,
    height: int,
    rect: Tuple[int, int, int, int],
    stripe_color: Tuple[int, int, int, int],
    stripe_w: int = 12,
    gap_w: int = 16,
    orientation: str = "vertical",
) -> Image.Image:
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = rect
    step = stripe_w + gap_w
    if orientation == "vertical":
        x = x0
        while x < x1:
            dr.rectangle([x, y0, min(x + stripe_w - 1, x1), y1], fill=stripe_color)
            x += step
    else:
        y = y0
        while y < y1:
            dr.rectangle([x0, y, x1, min(y + stripe_w - 1, y1)], fill=stripe_color)
            y += step
    return layer


def draw_star4_poly(cx: float, cy: float, r_outer: float, r_inner: float) -> List[Tuple[float, float]]:
    pts = []
    for i in range(8):
        ang = -math.pi / 2 + i * math.pi / 4
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def draw_star5_poly(cx: float, cy: float, r_outer: float, r_inner: float) -> List[Tuple[float, float]]:
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def draw_star_trellis_bg(
    width: int,
    height: int,
    spacing: int = 120,
    star_r: float = 11.0,
    color: Tuple[int, int, int, int] = (200, 160, 72, 24),
    line_color: Tuple[int, int, int, int] = (200, 160, 72, 13),
) -> Image.Image:
    """Delicate Parisian-Maison diagonal diamond hairline & 4-point star wallpaper."""
    ss = 2
    img = Image.new("RGBA", (width * ss, height * ss), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    sp = spacing * ss
    # Subtle diagonal trellis lines
    for offset in range(-height * ss, width * ss + height * ss, sp):
        dr.line([(offset, 0), (offset + height * ss, height * ss)], fill=line_color, width=2)
        dr.line([(offset, height * ss), (offset + height * ss, 0)], fill=line_color, width=2)
    # 4-point stars at lattice nodes
    for row, y in enumerate(range(sp // 2, height * ss, sp // 2)):
        x_start = sp // 2 if row % 2 == 0 else sp
        for x in range(x_start, width * ss, sp):
            dr.polygon(draw_star4_poly(x, y, star_r * ss, star_r * 0.28 * ss), fill=color)
    return img.resize((width, height), Image.Resampling.LANCZOS)


def draw_brand_vector_icon(
    key: str,
    size: int,
    color: Tuple[int, int, int, int],
) -> Image.Image:
    """Render an authentic extracted WISH Bezier emblem from brand_vectors.py at 2x SSAA."""
    ss = 2
    S = size * ss
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if key not in BRAND_VECTORS:
        dr = ImageDraw.Draw(img)
        dr.polygon(draw_star4_poly(S / 2, S / 2, S * 0.42, S * 0.14), fill=color)
        return img.resize((size, size), Image.Resampling.LANCZOS)

    spec = BRAND_VECTORS[key]
    all_pts = [p for sh in spec["shapes"] for p in sh["outer"]]
    xs = [p[0] for p in all_pts]
    ys = [p[1] for p in all_pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span = max(max_x - min_x, max_y - min_y, 1e-6)
    pad = S * 0.10
    scale = (S - 2 * pad) / span
    cx = (min_x + max_x) / 2
    cy = (min_y + max_y) / 2

    def to_px(pt):
        return (S / 2 + (pt[0] - cx) * scale, S / 2 - (pt[1] - cy) * scale)

    mask = Image.new("L", (S, S), 0)
    mdr = ImageDraw.Draw(mask)
    for sh in spec["shapes"]:
        mdr.polygon([to_px(p) for p in sh["outer"]], fill=255)
        for hole in sh.get("holes", []):
            mdr.polygon([to_px(p) for p in hole], fill=0)
    solid = Image.new("RGBA", (S, S), color)
    img.paste(solid, (0, 0), mask)
    return img.resize((size, size), Image.Resampling.LANCZOS)


_TRIMMED_LOGO_CACHE: Optional[Image.Image] = None


def get_wish_logo(target_width: int, color: Optional[Tuple[int, int, int, int]] = None) -> Image.Image:
    """Load authentic high-res Wishes/logo wish-15.png, trimmed cleanly & optionally tinted."""
    global _TRIMMED_LOGO_CACHE
    if _TRIMMED_LOGO_CACHE is None:
        raw = Image.open(LOGO_PATH).convert("RGBA")
        bbox = raw.getbbox()
        _TRIMMED_LOGO_CACHE = raw.crop(bbox) if bbox else raw
    src = _TRIMMED_LOGO_CACHE
    ratio = src.height / src.width
    th = max(1, int(round(target_width * ratio)))
    resized = src.resize((target_width, th), Image.Resampling.LANCZOS)
    if color is not None:
        _, _, _, alpha = resized.split()
        solid = Image.new("RGBA", resized.size, (color[0], color[1], color[2], 255))
        if color[3] < 255:
            alpha = alpha.point(lambda p: int(p * color[3] / 255))
        solid.putalpha(alpha)
        return solid
    return resized


# ---------------------------------------------------------------------------
# Smart Photographic Cropping & Studio Harmonization (Zero Distortion)
# ---------------------------------------------------------------------------
def cover_crop(
    path: Path,
    tw: int,
    th: int,
    focus: Tuple[float, float] = (0.5, 0.5),
    zoom: float = 1.0,
    studio_warm_lift: bool = False,
) -> Image.Image:
    """Aspect-preserving Lanczos cover crop centered on normalized focus=(fx, fy)."""
    with Image.open(path) as im:
        im = im.convert("RGB")
        sw, sh = im.size
        target_ratio = tw / th
        src_ratio = sw / sh
        if src_ratio > target_ratio:
            crop_h = sh / zoom
            crop_w = crop_h * target_ratio
        else:
            crop_w = sw / zoom
            crop_h = crop_w / target_ratio
        crop_w = min(crop_w, sw)
        crop_h = min(crop_h, sh)
        cx = focus[0] * sw
        cy = focus[1] * sh
        x0 = max(0.0, min(sw - crop_w, cx - crop_w / 2))
        y0 = max(0.0, min(sh - crop_h, cy - crop_h / 2))
        cropped = im.crop((int(round(x0)), int(round(y0)), int(round(x0 + crop_w)), int(round(y0 + crop_h))))
        out = cropped.resize((tw, th), Image.Resampling.LANCZOS)
        if studio_warm_lift:
            # Harmonize cool studio seamless gray gently toward warm porcelain editorial light
            arr = np.asarray(out, dtype=np.float32)
            # Subtle warm highlight lift preserving dark chocolate & vivid frosting hues
            lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]) / 255.0
            bg_w = np.clip((lum - 0.68) / 0.25, 0.0, 1.0)[:, :, None]
            arr[:, :, 0] = np.clip(arr[:, :, 0] + 15.0 * bg_w[:, :, 0], 0, 255)
            arr[:, :, 1] = np.clip(arr[:, :, 1] + 11.0 * bg_w[:, :, 0], 0, 255)
            arr[:, :, 2] = np.clip(arr[:, :, 2] + 5.0 * bg_w[:, :, 0], 0, 255)
            out = Image.fromarray(arr.astype(np.uint8), mode="RGB")
            out = ImageEnhance.Contrast(out).enhance(1.04)
            out = ImageEnhance.Color(out).enhance(1.05)
        return out.convert("RGBA")


def contain_fit(
    path: Path,
    tw: int,
    th: int,
    bg_color: Tuple[int, int, int, int] = C_WHITE,
    pad: int = 12,
    crop_box: Optional[Tuple[int, int, int, int]] = None,
) -> Image.Image:
    """Aspect-preserving contain fit (optionally cropping to an exact inner artwork region)."""
    with Image.open(path) as im:
        im = im.convert("RGBA")
        if crop_box is not None:
            im = im.crop(crop_box)
        avail_w = max(1, tw - 2 * pad)
        avail_h = max(1, th - 2 * pad)
        scale = min(avail_w / im.width, avail_h / im.height)
        nw = max(1, int(round(im.width * scale)))
        nh = max(1, int(round(im.height * scale)))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (tw, th), bg_color)
        canvas.alpha_composite(resized, ((tw - nw) // 2, (th - nh) // 2))
        return canvas


def make_arch_mask(w: int, h: int, top_radius: Optional[int] = None, bottom_radius: int = 16) -> Image.Image:
    """Smooth 2x SSAA Parisian pâtisserie arched window alpha mask."""
    ss = 2
    W, H = w * ss, h * ss
    r_top = (W // 2) if top_radius is None else min(W // 2, top_radius * ss)
    r_bot = min(W // 4, bottom_radius * ss)
    mask = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(mask)
    # Upper rounded dome / arch
    dr.pieslice([0, 0, r_top * 2, r_top * 2], 180, 270, fill=255)
    dr.pieslice([W - r_top * 2, 0, W, r_top * 2], 270, 360, fill=255)
    dr.rectangle([r_top, 0, W - r_top, r_top], fill=255)
    # Body + bottom rounded corners
    dr.rectangle([0, r_top, W, H - r_bot], fill=255)
    dr.rectangle([r_bot, H - r_bot, W - r_bot, H], fill=255)
    if r_bot > 0:
        dr.pieslice([0, H - r_bot * 2, r_bot * 2, H], 90, 180, fill=255)
        dr.pieslice([W - r_bot * 2, H - r_bot * 2, W, H], 0, 90, fill=255)
    return mask.resize((w, h), Image.Resampling.LANCZOS)


def make_rounded_mask(w: int, h: int, radius: int) -> Image.Image:
    ss = 2
    mask = Image.new("L", (w * ss, h * ss), 0)
    dr = ImageDraw.Draw(mask)
    dr.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=radius * ss, fill=255)
    return mask.resize((w, h), Image.Resampling.LANCZOS)


def make_circle_mask(d: int) -> Image.Image:
    ss = 2
    mask = Image.new("L", (d * ss, d * ss), 0)
    dr = ImageDraw.Draw(mask)
    dr.ellipse([0, 0, d * ss - 1, d * ss - 1], fill=255)
    return mask.resize((d, d), Image.Resampling.LANCZOS)


def apply_mask(img: Image.Image, mask: Image.Image) -> Image.Image:
    out = img.convert("RGBA").copy()
    existing_a = out.split()[3]
    combined_a = ImageChops.multiply(existing_a, mask)
    out.putalpha(combined_a)
    return out


def make_soft_shadow(
    w: int,
    h: int,
    mask: Image.Image,
    offset: Tuple[int, int] = (0, 12),
    blur: int = 22,
    color: Tuple[int, int, int, int] = (68, 42, 30, 34),
) -> Tuple[Image.Image, int, int]:
    pad = blur * 2 + max(abs(offset[0]), abs(offset[1])) + 8
    sw, sh = w + pad * 2, h + pad * 2
    sh_alpha = Image.new("L", (sw, sh), 0)
    sh_alpha.paste(mask, (pad + offset[0], pad + offset[1]))
    sh_alpha = sh_alpha.filter(ImageFilter.GaussianBlur(blur))
    sh_alpha = sh_alpha.point(lambda p: int(p * color[3] / 255))
    shadow = Image.new("RGBA", (sw, sh), (color[0], color[1], color[2], 255))
    shadow.putalpha(sh_alpha)
    return shadow, -pad, -pad


def draw_arch_frame(
    w: int,
    h: int,
    top_radius: Optional[int],
    bottom_radius: int,
    border_color: Tuple[int, int, int, int] = C_BRASS,
    stroke: int = 3,
    double_inset: int = 0,
    fill_color: Optional[Tuple[int, int, int, int]] = None,
) -> Image.Image:
    """Draw crisp 2x SSAA arched border frame (optionally double-lined)."""
    ss = 2
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    def _draw_one(inset: int, col, sw_px: int, fill=None):
        x0, y0 = inset, inset
        x1, y1 = W - 1 - inset, H - 1 - inset
        rw = x1 - x0
        r_top = (rw // 2) if top_radius is None else min(rw // 2, max(1, top_radius * ss - inset))
        r_bot = max(0, bottom_radius * ss - inset)
        if fill is not None:
            m = make_arch_mask(
                max(2, (x1 - x0) // ss),
                max(2, (y1 - y0) // ss),
                None if top_radius is None else max(1, top_radius - inset // ss),
                max(0, bottom_radius - inset // ss),
            ).resize((x1 - x0 + 1, y1 - y0 + 1), Image.Resampling.BILINEAR)
            f = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 1), fill)
            img.paste(f, (x0, y0), m)
        # Draw arc & straight edges cleanly
        dr.arc([x0, y0, x0 + 2 * r_top, y0 + 2 * r_top], 180, 270, fill=col, width=sw_px)
        dr.arc([x1 - 2 * r_top, y0, x1, y0 + 2 * r_top], 270, 360, fill=col, width=sw_px)
        if x0 + r_top < x1 - r_top:
            dr.line([(x0 + r_top, y0 + sw_px // 2), (x1 - r_top, y0 + sw_px // 2)], fill=col, width=sw_px)
        dr.line([(x0 + sw_px // 2, y0 + r_top), (x0 + sw_px // 2, y1 - r_bot)], fill=col, width=sw_px)
        dr.line([(x1 - sw_px // 2, y0 + r_top), (x1 - sw_px // 2, y1 - r_bot)], fill=col, width=sw_px)
        if r_bot > 0:
            dr.arc([x0, y1 - 2 * r_bot, x0 + 2 * r_bot, y1], 90, 180, fill=col, width=sw_px)
            dr.arc([x1 - 2 * r_bot, y1 - 2 * r_bot, x1, y1], 0, 90, fill=col, width=sw_px)
        dr.line([(x0 + r_bot, y1 - sw_px // 2), (x1 - r_bot, y1 - sw_px // 2)], fill=col, width=sw_px)

    _draw_one(0, border_color, stroke * ss, fill=fill_color)
    if double_inset > 0:
        _draw_one(double_inset * ss, border_color, max(2, (stroke - 1) * ss), fill=None)
    return img.resize((w, h), Image.Resampling.LANCZOS)


def draw_scalloped_card(
    width: int,
    height: int,
    rect: Tuple[int, int, int, int],
    fill: Tuple[int, int, int, int] = C_IVORY,
    stroke_color: Tuple[int, int, int, int] = C_BRASS,
    scallop_r: int = 18,
    stroke_w: int = 2,
) -> Image.Image:
    """Delicate Parisian porcelain scalloped lace gallery card drawn at 2x SSAA."""
    ss = 2
    W, H = width * ss, height * ss
    x0, y0, x1, y1 = [v * ss for v in rect]
    r = scallop_r * ss
    step = int(r * 1.68)

    # First draw outer brass silhouette, then inset fill silhouette for razor-clean continuous scalloped border
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def build_scallop_mask(expand: int) -> Image.Image:
        m = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(m)
        ix0, iy0, ix1, iy1 = x0 - expand, y0 - expand, x1 + expand, y1 + expand
        dr.rectangle([ix0 + r, iy0 + r, ix1 - r, iy1 - r], fill=255)
        rr = r + expand
        # Top & bottom scallops
        nx = max(2, int((x1 - x0 - 2 * r) / step))
        xs = np.linspace(x0 + r, x1 - r, nx + 1)
        for cx in xs:
            dr.ellipse([cx - rr, y0 + r - rr, cx + rr, y0 + r + rr], fill=255)
            dr.ellipse([cx - rr, y1 - r - rr, cx + rr, y1 - r + rr], fill=255)
        # Left & right scallops
        ny = max(2, int((y1 - y0 - 2 * r) / step))
        ys = np.linspace(y0 + r, y1 - r, ny + 1)
        for cy in ys:
            dr.ellipse([x0 + r - rr, cy - rr, x0 + r + rr, cy + rr], fill=255)
            dr.ellipse([x1 - r - rr, cy - rr, x1 - r + rr, cy + rr], fill=255)
        return m

    sw = stroke_w * ss
    outer_m = build_scallop_mask(sw)
    inner_m = build_scallop_mask(0)
    out.paste(Image.new("RGBA", (W, H), stroke_color), (0, 0), outer_m)
    out.paste(Image.new("RGBA", (W, H), fill), (0, 0), inner_m)
    return out.resize((width, height), Image.Resampling.LANCZOS)


def draw_editorial_border(
    width: int,
    height: int,
    margin: int = 38,
    inner_gap: int = 12,
    color: Tuple[int, int, int, int] = C_BRASS,
    corner_stars: bool = True,
) -> Image.Image:
    """Double Champagne Brass editorial hairline border with optional 4-point corner stars."""
    ss = 2
    W, H = width * ss, height * ss
    m = margin * ss
    g = inner_gap * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    dr.rectangle([m, m, W - 1 - m, H - 1 - m], outline=color, width=3)
    if inner_gap > 0:
        dr.rectangle([m + g, m + g, W - 1 - m - g, H - 1 - m - g], outline=(color[0], color[1], color[2], 145), width=2)
    if corner_stars:
        sr = 13 * ss
        for cx, cy in [
            (m + g, m + g),
            (W - 1 - m - g, m + g),
            (m + g, H - 1 - m - g),
            (W - 1 - m - g, H - 1 - m - g),
        ]:
            # Clear tiny square under corner star for luxury print engraving finish
            dr.ellipse([cx - sr * 0.9, cy - sr * 0.9, cx + sr * 0.9, cy + sr * 0.9], fill=C_IVORY)
            dr.polygon(draw_star4_poly(cx, cy, sr, sr * 0.30), fill=color)
    return img.resize((width, height), Image.Resampling.LANCZOS)


def draw_ornament_divider(
    length: int,
    color: Tuple[int, int, int, int] = C_BRASS,
    star_r: int = 10,
) -> Image.Image:
    """Horizontal champagne brass hairline centered with a crisp 4-point Maison star."""
    ss = 2
    h = max(32, star_r * 3)
    W, H = length * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    cy = H // 2
    gap = int(star_r * 2.2 * ss)
    dr.line([(0, cy), (W // 2 - gap, cy)], fill=color, width=3)
    dr.line([(W // 2 + gap, cy), (W, cy)], fill=color, width=3)
    dr.polygon(draw_star4_poly(W / 2, cy, star_r * ss, star_r * 0.28 * ss), fill=color)
    # Tiny flanking dots
    for dx in (-gap + 10, gap - 10):
        dr.ellipse([W / 2 + dx - 4, cy - 4, W / 2 + dx + 4, cy + 4], fill=color)
    return img.resize((length, h), Image.Resampling.LANCZOS)


def draw_circular_seal(
    diameter: int,
    top_text: str,
    bottom_text: str,
    center_top: str,
    center_main: str,
    ring_color: Tuple[int, int, int, int] = C_BRASS_DARK,
    bg_color: Tuple[int, int, int, int] = C_CREAM,
) -> Image.Image:
    """Luxury circular embossed pâtisserie Maison stamp seal."""
    ss = 2
    D = diameter * ss
    img = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    cx, cy = D / 2, D / 2
    # Background disc
    dr.ellipse([6, 6, D - 7, D - 7], fill=bg_color, outline=ring_color, width=4)
    dr.ellipse([18, 18, D - 19, D - 19], outline=(ring_color[0], ring_color[1], ring_color[2], 170), width=2)
    # Inner dotted/solid ring
    r_inner = int(D * 0.34)
    dr.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], outline=(ring_color[0], ring_color[1], ring_color[2], 140), width=2)

    # Top and bottom crisp horizontal mini labels inside upper/lower arcs
    f_arc, fp_arc = get_font("semibold", int(D * 0.068))
    f_small, fp_small = get_font("semibold", int(D * 0.062))
    f_main, fp_main = get_font("bold", int(D * 0.135))
    for fp, t in [(fp_arc, top_text), (fp_arc, bottom_text), (fp_small, center_top), (fp_main, center_main)]:
        assert_glyphs(fp, t)

    # Draw proportional-advance curved characters along top & bottom rings
    def draw_arc_chars(text: str, radius: float, center_deg: float, span_deg: float, flip: bool = False):
        if not text:
            return
        advs = [max(f_arc.getlength(ch), D * 0.030) for ch in text]
        total_adv = sum(advs)
        # Convert cumulative character centers into smooth angular offsets
        cum = 0.0
        for ch, adv in zip(text, advs):
            frac = (cum + adv * 0.5) / total_adv - 0.5
            cum += adv
            if ch == " ":
                continue
            ang_deg = (center_deg + frac * span_deg) if not flip else (center_deg - frac * span_deg)
            rad = math.radians(ang_deg)
            tx = cx + radius * math.cos(rad)
            ty = cy + radius * math.sin(rad)
            tile = Image.new("RGBA", (int(D * 0.18), int(D * 0.18)), (0, 0, 0, 0))
            tdr = ImageDraw.Draw(tile)
            bb = f_arc.getbbox(ch)
            cw, ch_h = bb[2] - bb[0], bb[3] - bb[1]
            tdr.text(((tile.width - cw) / 2 - bb[0], (tile.height - ch_h) / 2 - bb[1]), ch, font=f_arc, fill=ring_color)
            rot = -(ang_deg + 90) if not flip else -(ang_deg - 90)
            tile = tile.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)
            img.alpha_composite(tile, (int(tx - tile.width / 2), int(ty - tile.height / 2)))

    r_text = D * 0.415
    draw_arc_chars(top_text, r_text, -90.0, 126.0, flip=False)
    draw_arc_chars(bottom_text, r_text, 90.0, 108.0, flip=True)

    # Flanking tiny 4-point stars at 9 o'clock & 3 o'clock
    for sx in (cx - r_text, cx + r_text):
        dr.polygon(draw_star4_poly(sx, cy, D * 0.032, D * 0.010), fill=C_PINK_DEEP)

    # Center text block
    bb1 = f_small.getbbox(center_top)
    w1, h1 = bb1[2] - bb1[0], bb1[3] - bb1[1]
    dr.text((cx - w1 / 2 - bb1[0], cy - D * 0.145 - bb1[1]), center_top, font=f_small, fill=C_COCOA)

    bb2 = f_main.getbbox(center_main)
    w2, h2 = bb2[2] - bb2[0], bb2[3] - bb2[1]
    dr.text((cx - w2 / 2 - bb2[0], cy - h2 * 0.35 - bb2[1]), center_main, font=f_main, fill=C_INK)

    # Tiny bottom 4-point star inside core
    dr.polygon(draw_star4_poly(cx, cy + D * 0.175, D * 0.038, D * 0.012), fill=C_BRASS)
    return img.resize((diameter, diameter), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# Typography Helpers (Optical Centering, Letter Tracking, Wrapping)
# ---------------------------------------------------------------------------
def measure_text(font: ImageFont.FreeTypeFont, text: str, tracking: float = 0.0) -> Tuple[int, int, int]:
    """Return (width, height, top_offset) for crisp optical positioning."""
    if tracking == 0.0:
        bb = font.getbbox(text)
        return bb[2] - bb[0], bb[3] - bb[1], bb[1]
    total_w = 0.0
    min_y, max_y = 9999, -9999
    for idx, ch in enumerate(text):
        adv = font.getlength(ch)
        bb = font.getbbox(ch)
        if bb[3] > bb[1]:
            min_y = min(min_y, bb[1])
            max_y = max(max_y, bb[3])
        total_w += adv + (tracking if idx < len(text) - 1 else 0.0)
    if min_y > max_y:
        min_y, max_y = 0, 0
    return int(round(total_w)), int(round(max_y - min_y)), int(min_y)


def draw_text(
    draw: ImageDraw.ImageDraw,
    pos: Tuple[float, float],
    text: str,
    style: str,
    size: int,
    fill: Tuple[int, int, int, int],
    align: str = "left",
    tracking: float = 0.0,
) -> Tuple[int, int, int, int]:
    """Draw verified text with optional horizontal alignment ('left'|'center'|'right') and tracking."""
    font, fp = get_font(style, size)
    assert_glyphs(fp, text)
    tw, th, top_off = measure_text(font, text, tracking=tracking)
    x, y = pos
    if align == "center":
        x -= tw / 2.0
    elif align == "right":
        x -= tw
    if tracking == 0.0:
        bb = font.getbbox(text)
        draw.text((x - bb[0], y - top_off), text, font=font, fill=fill)
    else:
        cx = x
        for ch in text:
            draw.text((cx, y - top_off), ch, font=font, fill=fill)
            cx += font.getlength(ch) + tracking
    return (int(round(x)), int(round(y)), int(round(x + tw)), int(round(y + th)))


def wrap_text(text: str, style: str, size: int, max_width: int) -> List[str]:
    font, fp = get_font(style, size)
    assert_glyphs(fp, text)
    words = text.split()
    lines: List[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if font.getlength(cand) <= max_width or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    text: str,
    style: str,
    size: int,
    fill: Tuple[int, int, int, int],
    max_width: int,
    line_gap: int = 10,
    align: str = "left",
) -> int:
    lines = wrap_text(text, style, size, max_width)
    font, _ = get_font(style, size)
    _, sample_h, _ = measure_text(font, "AgđÊ")
    cy = y
    for line in lines:
        draw_text(draw, (x, cy), line, style, size, fill, align=align)
        cy += sample_h + line_gap
    return int(round(cy - line_gap))


def draw_pill(
    layer: Image.Image,
    cx: float,
    cy: float,
    text: str,
    style: str = "semibold",
    size: int = 18,
    bg_color: Tuple[int, int, int, int] = C_PINK_DEEP,
    text_color: Tuple[int, int, int, int] = C_WHITE,
    border_color: Optional[Tuple[int, int, int, int]] = None,
    pad_x: int = 24,
    pad_y: int = 10,
    tracking: float = 1.8,
    align_x: str = "center",
) -> Tuple[int, int, int, int]:
    """Draw razor-sharp optically centered pill badge onto an RGBA layer."""
    font, fp = get_font(style, size)
    assert_glyphs(fp, text)
    tw, th, _ = measure_text(font, text, tracking=tracking)
    pw = tw + pad_x * 2
    ph = th + pad_y * 2
    if align_x == "center":
        x0 = int(round(cx - pw / 2))
    elif align_x == "left":
        x0 = int(round(cx))
    else:
        x0 = int(round(cx - pw))
    y0 = int(round(cy - ph / 2))

    ss = 2
    pill_img = Image.new("RGBA", (pw * ss, ph * ss), (0, 0, 0, 0))
    pdr = ImageDraw.Draw(pill_img)
    pdr.rounded_rectangle(
        [0, 0, pw * ss - 1, ph * ss - 1],
        radius=(ph * ss) // 2,
        fill=bg_color,
        outline=border_color,
        width=3 if border_color else 0,
    )
    pill_img = pill_img.resize((pw, ph), Image.Resampling.LANCZOS)
    layer.alpha_composite(pill_img, (x0, y0))
    dr = ImageDraw.Draw(layer)
    draw_text(
        dr,
        (x0 + pw / 2, y0 + (ph - th) / 2),
        text,
        style,
        size,
        text_color,
        align="center",
        tracking=tracking,
    )
    return (x0, y0, x0 + pw, y0 + ph)


def draw_pin_icon(size: int, color: Tuple[int, int, int, int]) -> Image.Image:
    ss = 2
    S = size * ss
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    cx = S / 2
    r = S * 0.30
    cy = S * 0.36
    dr.polygon([(cx - r * 0.88, cy + r * 0.42), (cx + r * 0.88, cy + r * 0.42), (cx, S * 0.92)], fill=color)
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    ir = r * 0.40
    dr.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=C_CREAM)
    return img.resize((size, size), Image.Resampling.LANCZOS)


def draw_clock_icon(size: int, color: Tuple[int, int, int, int]) -> Image.Image:
    ss = 2
    S = size * ss
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)
    pad = S * 0.10
    dr.ellipse([pad, pad, S - pad, S - pad], outline=color, width=max(4, S // 12))
    cx, cy = S / 2, S / 2
    dr.line([(cx, cy), (cx, cy - S * 0.24)], fill=color, width=max(4, S // 12))
    dr.line([(cx, cy), (cx + S * 0.18, cy + S * 0.10)], fill=color, width=max(4, S // 12))
    dr.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=color)
    return img.resize((size, size), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# 1. KV_01_Hero_Billboard_16x9 (2560 x 1440)
# ---------------------------------------------------------------------------
def build_kv_01() -> LayeredArtwork:
    W, H = 2560, 1440
    art = LayeredArtwork("KV_01_Hero_Billboard_16x9", W, H)

    # Group 1: Background (Pure Coated White Gallery Canvas + Signature Left Vertical Accent Stripe)
    art.add("Background", "Pure White Editorial Gallery", make_cotton_paper(W, H, base_rgb=(255, 255, 255), seed=101, grain_sigma=1.0))
    trim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(trim)
    td.rectangle([0, 0, 22, H // 2], fill=C_AQUA)
    td.rectangle([0, H // 2, 22, H], fill=C_PINK)
    td.rectangle([22, 0, 1084, 10], fill=C_BUTTER)
    art.add("Background", "Signature Brand Trim", trim)

    # Group 2: Photography — Bold Full-Bleed Edge Editorial Spread (Zero Rounded Box Borders!)
    # Right 57% Full-Bleed Campaign Hero (W0581.jpg: Blue-haired patissiere + House Cake Box + Pastel Cakes)
    p1_x, p1_y, p1_w, p1_h = 1084, 0, W - 1084, H
    p1_img = cover_crop(CAMPAIGN_DIR / "W0581.jpg", p1_w, p1_h, focus=(0.48, 0.45), zoom=1.00)
    art.add("Photography", "Full-Bleed Campaign Hero W0581", p1_img, p1_x, p1_y)

    # Floating Crisp Offset Editorial Cut-In Bottom-Left of Photo Seam (W0301.jpg playful spoons portrait)
    p2_x, p2_y, p2_w, p2_h = 840, 888, 396, 464
    p2_img = cover_crop(CAMPAIGN_DIR / "W0301.jpg", p2_w, p2_h, focus=(0.55, 0.48), zoom=1.18)
    p2_mask = make_rounded_mask(p2_w, p2_h, 0)
    sh2, sx2, sy2 = make_soft_shadow(p2_w, p2_h, p2_mask, offset=(-12, 16), blur=26, color=(30, 27, 24, 48))
    art.add("Photography", "Shadow Inset W0301", sh2, p2_x + sx2, p2_y + sy2)
    # Crisp 10px gallery white matte cut-out seam around insert
    mat2 = Image.new("RGBA", (p2_w + 20, p2_h + 20), C_WHITE)
    art.add("Photography", "White Mat Frame W0301", mat2, p2_x - 10, p2_y - 10)
    art.add("Photography", "Playful Baker Inset W0301", p2_img, p2_x, p2_y)

    # Group 3: Frames_Ornament (Minimal hairline typographic rules + star accents ONLY, zero bronze boxes!)
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    odr.line([(106, 136), (984, 136)], fill=C_HAIRLINE, width=2)
    odr.line([(106, 1296), (780, 1296)], fill=C_HAIRLINE, width=2)
    odr.polygon(draw_star4_poly(784, 520, 18, 5), fill=C_BUTTER)
    odr.polygon(draw_star4_poly(784, 520, 10, 3), fill=C_PINK)
    odr.polygon(draw_star4_poly(138, 1218, 12, 3.5), fill=C_LIME)
    art.add("Frames_Ornament", "Minimal Editorial Rules & Stars", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(380, color=C_PINK)
    art.add("Brand_Logo", "WISH Signature Wordmark", logo, 106, 198)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (106, 92), "WISH PASTRY  •  SAIGON", "bold", 20, C_CYAN_DEEP, tracking=4.2)
    draw_text(tdr, (984, 92), "ARTISANAL SWEETCORE 2026", "bold", 18, C_PINK_DEEP, align="right", tracking=3.2)

    # Bold Asymmetric Display Headlines
    draw_text(tdr, (104, 476), "Make a Wish.", "display", 134, C_INK)
    draw_text(tdr, (104, 628), "Take a Bite.", "display", 134, C_PINK)

    # Campaign Tagline
    draw_text(tdr, (108, 822), "The Sweet Revenge of an Adult", "semibold_italic", 36, C_CYAN_DEEP)

    # Concise Vietnamese Editorial Copy
    draw_wrapped(
        tdr,
        108,
        896,
        "Không cần chờ một dịp đặc biệt để tự thưởng cho bản thân. "
        "Mỗi chiếc bánh kem nghệ thuật và bánh nướng tại WISH đều được làm thủ công mới mỗi sáng — ít đường, không hương liệu nhân tạo.",
        "regular",
        24,
        C_COCOA,
        max_width=680,
        line_gap=14,
    )

    draw_text(tdr, (108, 1326), "wishesvn.store   •   @wish.bake   •   Phan Huy Ích, Gò Vấp", "bold", 19, C_INK, tracking=0.4)
    art.add("Typography", "Billboard Editorial Typography", typo)

    # Group 6: Badges (Clean Highlight Strip + Scannable QR Code bottom left)
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    qr_img = render_qr_image("https://wishesvn.store", 122, fg=C_INK, bg=C_WHITE)
    badges.alpha_composite(qr_img, (108, 1142))
    draw_text(ImageDraw.Draw(badges), (252, 1180), "ORDER ARTISANAL CAKES ONLINE", "bold", 16, C_PINK_DEEP, tracking=2.4)
    draw_text(ImageDraw.Draw(badges), (252, 1212), "Handcrafted Fresh Daily • Enjoy Within 48 Hours", "semibold", 18, C_INK)
    art.add("Badges", "Clean Brand QR Lockup", badges)
    return art


# ---------------------------------------------------------------------------
# 2. KV_02_POSM_Standee_4x5 (1600 x 2000)
# ---------------------------------------------------------------------------
def build_kv_02() -> LayeredArtwork:
    W, H = 1600, 2000
    art = LayeredArtwork("KV_02_POSM_Standee_4x5", W, H)

    # Group 1: Background (Clean Full-White Gallery Base + Bottom Aqua/Pink Asymmetric Ribbon Accent)
    art.add("Background", "Pure Coated White Base", make_cotton_paper(W, H, base_rgb=(255, 255, 255), seed=202, grain_sigma=0.9))
    acc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(acc)
    ad.rectangle([0, 1298, W // 2, 1314], fill=C_AQUA)
    ad.rectangle([W // 2, 1298, W, 1314], fill=C_PINK)
    ad.rectangle([0, H - 14, W, H], fill=C_BUTTER)
    art.add("Background", "Editorial Ribbon Dividers", acc)

    # Group 2: Photography — Bold Full-Bleed Upper Key Shot (W0404.jpg: Blue-haired baker + oversized star spoon!)
    h_hero = 1298
    m_img = cover_crop(CAMPAIGN_DIR / "W0404.jpg", W, h_hero, focus=(0.50, 0.44), zoom=1.00)
    art.add("Photography", "Full-Bleed Campaign Hero W0404", m_img, 0, 0)

    # Secondary Clean Square Cut-In on Right Editorial Zone (W0697.jpg real pastry showcase!)
    c_x, c_y, c_w, c_h = 1044, 1348, 468, 326
    c_img = cover_crop(CAMPAIGN_DIR / "W0697.jpg", c_w, c_h, focus=(0.48, 0.54), zoom=1.08)
    art.add("Photography", "Signature Pastry Table W0697", c_img, c_x, c_y)

    # Group 3: Frames_Ornament (Floating translucent white masthead strip & crisp minimal typographic hairlines ONLY!)
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    # Minimal hairline above footer
    odr.line([(88, 1714), (W - 88, 1714)], fill=C_HAIRLINE, width=2)
    odr.polygon(draw_star4_poly(964, 1412, 16, 4.5), fill=C_BUTTER)
    odr.polygon(draw_star4_poly(964, 1412, 8, 2.5), fill=C_PINK)
    art.add("Frames_Ornament", "Minimal Editorial Hairlines", orn)

    # Group 4: Brand_Logo (Commanding WISH Wordmark anchored cleanly over pale sky upper-left sky!)
    logo = get_wish_logo(330, color=C_PINK)
    art.add("Brand_Logo", "WISH Poster Wordmark", logo, 82, 72)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W - 82, 92), "WHIMSICAL  •  PLAYFUL  •  HYPERREAL", "bold", 19, C_INK, align="right", tracking=3.2)

    # Oversized Poster Display Type in clean White Zone (x = 88 .. 980, y = 1356 .. 1680)
    draw_text(tdr, (86, 1354), "Make a Wish.", "display", 104, C_INK)
    draw_text(tdr, (86, 1468), "Take a Bite.", "display", 104, C_PINK)
    draw_text(tdr, (88, 1592), "The Sweet Revenge of an Adult", "semibold_italic", 30, C_CYAN_DEEP)
    draw_text(tdr, (88, 1638), "Tự trao cho mình niềm vui ngọt ngào — làm thủ công mới mỗi sáng.", "medium", 22, C_COCOA)

    # Clean Unboxed Boutique Footer + QR
    fx = 88
    draw_text(tdr, (fx, 1744), "FLAGSHIP BOUTIQUE  •  GÒ VẤP", "extrabold", 17, C_PINK_DEEP, tracking=2.8)
    draw_text(tdr, (fx, 1778), "Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh", "bold", 28, C_INK)
    draw_text(tdr, (fx, 1824), "Mở cửa mỗi ngày: 08:00 – 21:00   •   Đặt bánh trước 2 ngày", "regular", 21, C_COCOA)
    draw_text(tdr, (fx, 1864), "wishesvn.store   •   @wish.bake   •   wishbake@gmail.com", "bold", 21, C_CYAN_DEEP)

    qr_x = W - 88 - 170
    draw_text(tdr, (qr_x - 24, 1782), "SCAN TO ORDER", "extrabold", 17, C_CYAN_DEEP, align="right", tracking=2.2)
    draw_text(tdr, (qr_x - 24, 1814), "wishesvn.store", "bold", 24, C_INK, align="right")
    draw_text(tdr, (qr_x - 24, 1850), "Menu  •  Cake Lab  •  Wish Club", "regular", 17, C_COCOA, align="right")
    art.add("Typography", "POSM Editorial Typography", typo)

    # Group 6: Badges (Scannable QR Code — zero AI pill clutter!)
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    qr_img = render_qr_image("https://wishesvn.store", 168, fg=C_INK, bg=C_WHITE)
    badges.alpha_composite(qr_img, (qr_x, 1746))
    art.add("Badges", "Scannable QR Lockup", badges)
    return art


# ---------------------------------------------------------------------------
# 3. KV_03_Flagship_Square_1x1 (2048 x 2048)
# ---------------------------------------------------------------------------
def build_kv_03() -> LayeredArtwork:
    W, H = 2048, 2048
    art = LayeredArtwork("KV_03_Flagship_Square_1x1", W, H)

    # Group 1: Background (Crisp Pure Coated White Split Canvas + Soft Sky & Blossom Halves)
    art.add("Background", "Pure White Editorial Sheet", make_cotton_paper(W, H, base_rgb=(255, 255, 255), seed=303, grain_sigma=0.9))
    split = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(split)
    sd.rectangle([0, 380, W // 2, 1520], fill=C_AQUA_SOFT)
    sd.rectangle([W // 2, 380, W, 1520], fill=C_BLUSH_SOFT)
    sd.rectangle([0, 0, W // 2, 10], fill=C_AQUA)
    sd.rectangle([W // 2, 0, W, 10], fill=C_PINK)
    art.add("Background", "Split Color Stage", split)

    # Group 2: Photography — Crisp Unframed Studio Product Duet (Melon Cheesecake vs Signature Banoffee + Lookbook Crop)
    col_w = 880
    lx0, rx0 = 96, W - 96 - col_w
    py0, ph = 440, 840

    l_img = cover_crop(
        CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Melon Cheesecake _ ⌀18cm.jpg",
        col_w, ph, focus=(0.50, 0.49), zoom=1.28, studio_warm_lift=False,
    )
    r_img = cover_crop(
        CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Signature Banoffee _ ⌀20cm.jpg",
        col_w, ph, focus=(0.50, 0.50), zoom=1.22, studio_warm_lift=False,
    )
    art.add("Photography", "Melon Cheesecake 18cm Studio", l_img, lx0, py0)
    art.add("Photography", "Signature Banoffee 20cm Studio", r_img, rx0, py0)

    # Circular mint ribbon detail inset cleanly overlapped on right edge
    rib_d = 216
    rib_img = cover_crop(
        CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Signature Banoffee _ ⌀20cm (1).jpg",
        rib_d, rib_d, focus=(0.50, 0.52), zoom=1.26, studio_warm_lift=False,
    )
    rib_m = make_circle_mask(rib_d)
    rib_x, rib_y = rx0 + col_w - rib_d - 28, py0 + ph - rib_d - 28
    art.add("Photography", "Banoffee Mint Ribbon Inset", apply_mask(rib_img, rib_m), rib_x, rib_y)

    # Group 3: Frames_Ornament (Minimal architectural hairlines ONLY — zero bronze borders!)
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    odr.ellipse([rib_x - 4, rib_y - 4, rib_x + rib_d + 4, rib_y + rib_d + 4], outline=C_WHITE, width=8)
    odr.line([(96, 1558), (W - 96, 1558)], fill=C_HAIRLINE, width=2)
    odr.line([(96, 1864), (W - 96, 1864)], fill=C_HAIRLINE, width=2)
    odr.polygon(draw_star4_poly(W // 2, 1558, 16, 4.5), fill=C_BUTTER)
    odr.polygon(draw_star4_poly(W // 2, 1558, 8, 2.5), fill=C_PINK)
    art.add("Frames_Ornament", "Clean Architectural Divider Rules", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(336, color=C_PINK)
    art.add("Brand_Logo", "WISH Crown Wordmark", logo, (W - logo.width) // 2, 72)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (96, 108), "CELEBRATION COLLECTION", "extrabold", 19, C_CYAN_DEEP, tracking=3.2)
    draw_text(tdr, (W - 96, 108), "EST. 2026  •  SAIGON", "extrabold", 19, C_PINK_DEEP, align="right", tracking=3.2)
    draw_text(tdr, (W / 2, 246), "Signature Celebration Cakes", "display", 94, C_INK, align="center")

    # Open Unboxed Captions Beneath Clean Photography Plates
    draw_text(tdr, (lx0 + 18, py0 + ph + 34), "Melon Cheesecake", "display", 56, C_INK)
    draw_text(tdr, (lx0 + col_w - 18, py0 + ph + 44), "ø18cm  •  450.000đ", "extrabold", 30, C_CYAN_DEEP, align="right")
    draw_text(tdr, (lx0 + 18, py0 + ph + 114), "Dưa lưới Nhật thanh mát & kem phô mai mịn — ít đường", "medium", 23, C_COCOA)

    draw_text(tdr, (rx0 + 18, py0 + ph + 34), "Signature Banoffee", "display", 56, C_INK)
    draw_text(tdr, (rx0 + col_w - 18, py0 + ph + 44), "ø20cm  •  400.000đ", "extrabold", 30, C_PINK_DEEP, align="right")
    draw_text(tdr, (rx0 + 18, py0 + ph + 114), "Caramel chuối chín, cacao đắng nhẹ & nơ lụa xanh mint", "medium", 23, C_COCOA)

    # Bottom Campaign Manifesto + Logistics
    draw_text(tdr, (W / 2, 1612), "Make a Wish. Take a Bite.", "display", 88, C_PINK, align="center")
    draw_text(
        tdr,
        (W / 2, 1742),
        "Đặt trước tối thiểu 2 ngày  •  Giao bán kính 12km từ WISH Gò Vấp (<10km: 30k | 10-12km: 50k)",
        "semibold",
        25,
        C_INK,
        align="center",
    )
    draw_text(
        tdr,
        (W / 2, 1906),
        "wishesvn.store   •   @wish.bake   •   Phan Huy Ích, Gò Vấp   •   08:00 – 21:00",
        "bold",
        23,
        C_CYAN_DEEP,
        align="center",
    )
    art.add("Typography", "Flagship Square Editorial Copy", typo)

    # Group 6: Badges (Subtle corner category micro-tags)
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pill(badges, lx0 + 24, py0 + 36, "MELON SODA MOUSSE", style="bold", size=15, bg_color=C_INK, text_color=C_AQUA, pad_x=20, pad_y=8, tracking=1.8, align_x="left")
    draw_pill(badges, rx0 + 24, py0 + 36, "CARAMEL BANOFFEE", style="bold", size=15, bg_color=C_PINK, text_color=C_WHITE, pad_x=20, pad_y=8, tracking=1.8, align_x="left")
    art.add("Badges", "Product Flavor Accents", badges)
    return art


# ---------------------------------------------------------------------------
# 4. SOCIAL_01_Brand_Manifesto_4x5 (1080 x 1350)
# ---------------------------------------------------------------------------
def build_social_01() -> LayeredArtwork:
    W, H = 1080, 1350
    art = LayeredArtwork("SOCIAL_01_Brand_Manifesto_4x5", W, H)

    # Group 1: Background
    art.add("Background", "Pure White Editorial Paper", make_cotton_paper(W, H, base_rgb=(255, 255, 255), seed=401, grain_sigma=0.9))
    rib = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(rib).rectangle([0, 0, W, 10], fill=C_AQUA)
    ImageDraw.Draw(rib).rectangle([0, H - 10, W, H], fill=C_PINK)
    art.add("Background", "Top & Bottom Brand Edge Bars", rib)

    # Group 2: Photography — Full-Bleed Top Editorial Shot (W0565.jpg: joyful wish ceremony over cake)
    ph = 796
    p_img = cover_crop(CAMPAIGN_DIR / "W0565.jpg", W, ph, focus=(0.50, 0.36), zoom=1.02)
    art.add("Photography", "Full-Bleed Campaign Hero W0565", p_img, 0, 0)

    # Secondary Clean LookBook Portrait Cut-In on Bottom Right (LookBook/W0759.jpg waist-up hero crop!)
    lk_w, lk_h = 248, 304
    lk_x, lk_y = W - 64 - lk_w, ph + 54
    lk_img = cover_crop(LOOKBOOK_DIR / "W0759.jpg", lk_w, lk_h, focus=(0.50, 0.36), zoom=1.45)
    art.add("Photography", "Uniform LookBook Accent W0759", lk_img, lk_x, lk_y)

    # Group 3: Frames_Ornament (Pure hairline footer rule + starlight accent, ZERO border boxes!)
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    odr.line([(64, 1254), (W - 64, 1254)], fill=C_HAIRLINE, width=2)
    odr.polygon(draw_star4_poly(64, ph + 32, 14, 4), fill=C_PINK)
    art.add("Frames_Ornament", "Minimal Typographic Rule", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(174, color=C_PINK)
    art.add("Brand_Logo", "WISH Manifesto Wordmark", logo, 64, 48)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W - 64, 72), "Make a Wish. Take a Bite.", "display", 34, C_INK, align="right")

    # Left Asymmetric Manifesto Headline & Copy
    draw_text(tdr, (64, ph + 54), "Don't wait for a special occasion.", "display", 52, C_INK)
    f_d, fp_d = get_font("display", 58)
    s_pre = "Make every Tuesday a "
    s_hi = "Wish."
    assert_glyphs(fp_d, s_pre + s_hi)
    w_pre = f_d.getlength(s_pre)
    draw_text(tdr, (64, ph + 118), s_pre, "display", 58, C_INK)
    draw_text(tdr, (64 + w_pre, ph + 118), s_hi, "display", 58, C_PINK)

    draw_wrapped(
        tdr,
        64,
        ph + 206,
        "Bạn không cần một lý do để tự thưởng cho bản thân. Hãy ăn bánh khi vui, khi mệt, hay đơn giản chỉ là lúc thèm.",
        "regular",
        21,
        C_COCOA,
        max_width=648,
        line_gap=10,
    )
    draw_text(tdr, (64, ph + 320), "THE SWEET REVENGE OF AN ADULT", "extrabold", 16, C_CYAN_DEEP, tracking=2.6)

    # Footer
    draw_text(tdr, (64, 1276), "wishesvn.store   •   @wish.bake", "bold", 19, C_INK)
    draw_text(tdr, (W - 64, 1278), "Phan Huy Ích, Gò Vấp   •   08:00 – 21:00", "semibold", 18, C_PINK_DEEP, align="right")
    art.add("Typography", "Manifesto Editorial Copy", typo)

    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    art.add("Badges", "Clean Typographic Layer", badges)
    return art


# ---------------------------------------------------------------------------
# 5. SOCIAL_02_CatCake_Menu_4x5 (1080 x 1350)
# ---------------------------------------------------------------------------
def build_social_02() -> LayeredArtwork:
    W, H = 1080, 1350
    art = LayeredArtwork("SOCIAL_02_CatCake_Menu_4x5", W, H)

    # Group 1: Background (Clean Pure White Gallery Canvas + Edge Brand Strip)
    art.add("Background", "Pure Coated White Paper", make_cotton_paper(W, H, base_rgb=(255, 255, 255), seed=402, grain_sigma=0.9))
    acc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(acc).rectangle([0, 0, W, 10], fill=C_PINK)
    art.add("Background", "Top Pink Trim", acc)

    cards = [
        {
            "name": "Melon Cheesecake",
            "meta": "Celebration  •  ø18cm",
            "price": "450.000đ",
            "photo": CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Melon Cheesecake _ ⌀18cm.jpg",
            "focus": (0.50, 0.46),
            "zoom": 1.24,
        },
        {
            "name": "Signature Banoffee",
            "meta": "Celebration  •  ø20cm",
            "price": "400.000đ",
            "photo": CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Signature Banoffee _ ⌀20cm.jpg",
            "focus": (0.50, 0.49),
            "zoom": 1.22,
        },
        {
            "name": "Banoffee Tux Cat",
            "meta": "Petite  •  ø10cm",
            "price": "280.000đ",
            "photo": CATALOGUE_DIR / "BÁNH KEM NHỎ" / "Banoffee tux cat _ ⌀10cm.jpg",
            "focus": (0.50, 0.52),
            "zoom": 1.46,
        },
        {
            "name": "Mewi Cheesecake",
            "meta": "Petite  •  ø12cm",
            "price": "300.000đ",
            "photo": CATALOGUE_DIR / "BÁNH KEM NHỎ" / "Mewi Cheesecake _ ⌀12cm.jpg",
            "focus": (0.50, 0.48),
            "zoom": 1.32,
        },
    ]

    cw, ch = 452, 434
    gap_x, gap_y = 32, 34
    gx0 = (W - (2 * cw + gap_x)) // 2
    gy0 = 264
    ph_h = 316

    # Group 2: Photography (Unboxed crisp rectangular editorial studio plates!)
    for idx, c in enumerate(cards):
        row, col = divmod(idx, 2)
        cx0 = gx0 + col * (cw + gap_x)
        cy0 = gy0 + row * (ch + gap_y)
        img = cover_crop(c["photo"], cw, ph_h, focus=c["focus"], zoom=c["zoom"], studio_warm_lift=False)
        art.add("Photography", f"Cake {idx+1} {c['name']}", img, cx0, cy0)

    # Group 3: Frames_Ornament (Minimal hairlines below each caption — zero rounded borders or pill badges!)
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    for idx in range(4):
        row, col = divmod(idx, 2)
        cx0 = gx0 + col * (cw + gap_x)
        cy0 = gy0 + row * (ch + gap_y)
        odr.line([(cx0, cy0 + ch - 4), (cx0 + cw, cy0 + ch - 4)], fill=C_HAIRLINE, width=2)
    odr.line([(gx0, 1218), (W - gx0, 1218)], fill=C_PINK, width=2)
    art.add("Frames_Ornament", "Clean Editorial Grid Rules", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(152, color=C_PINK)
    art.add("Brand_Logo", "WISH Menu Logo", logo, (W - logo.width) // 2, 48)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (gx0, 72), "CAT CAKE COLLECTION", "bold", 15, C_CYAN_DEEP, tracking=2.8)
    draw_text(tdr, (W - gx0, 72), "WISHESVN.STORE", "bold", 15, C_PINK_DEEP, align="right", tracking=2.8)
    draw_text(tdr, (W / 2, 134), "Signature Cat Cakes", "display", 68, C_INK, align="center")
    draw_text(tdr, (W / 2, 214), "Bánh kem tạo hình thủ công mỗi sáng  •  Ít đường, không hương liệu nhân tạo", "medium", 20, C_COCOA, align="center")

    for idx, c in enumerate(cards):
        row, col = divmod(idx, 2)
        cx0 = gx0 + col * (cw + gap_x)
        cy0 = gy0 + row * (ch + gap_y)
        draw_text(tdr, (cx0, cy0 + ph_h + 18), c["name"], "extrabold", 25, C_INK)
        draw_text(tdr, (cx0, cy0 + ph_h + 52), c["meta"], "medium", 18, C_COCOA)
        draw_text(tdr, (cx0 + cw, cy0 + ph_h + 30), c["price"], "extrabold", 28, C_PINK_DEEP, align="right")

    draw_text(tdr, (W / 2, 1244), "Đặt trước tối thiểu 2 ngày  •  Giao 12km từ WISH Gò Vấp (<10km: 30k | 10-12km: 50k)", "semibold", 19, C_INK, align="center")
    draw_text(tdr, (W / 2, 1280), "wishesvn.store   •   @wish.bake   •   Phan Huy Ích, Gò Vấp   •   08:00 – 21:00", "bold", 18, C_CYAN_DEEP, align="center")
    art.add("Typography", "Cat Cake Menu Prices & Copy", typo)

    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    art.add("Badges", "Zero-Clutter Layer", badges)
    return art


# ---------------------------------------------------------------------------
# 6. SOCIAL_03_Couture_Packaging_Unboxing_4x5 (1080 x 1350)
# Uses @pkg-atelier-v3's upgraded V3 packaging boards in public/assets/packaging/
# ---------------------------------------------------------------------------
def build_social_03() -> LayeredArtwork:
    W, H = 1080, 1350
    art = LayeredArtwork("SOCIAL_03_Couture_Packaging_Unboxing_4x5", W, H)

    # V4 Real Path-Traced 3D Studio Photography + Authentic Campaign Shoot (zero flat beige CAD cards!)
    pkg_lineup = STORE_RENDERS_DIR / "09_packaging_lineup_studio.png"
    pkg_solo_l = PKG_SOLO_DIR / "hero_size_l.png"
    pkg_solo_m = PKG_SOLO_DIR / "hero_size_m.png"
    pkg_solo_sxs = PKG_SOLO_DIR / "hero_size_s_xs.png"
    pkg_spoon = PKG_SOLO_DIR / "hero_star_spoon.png"
    fallback_photo = CAMPAIGN_DIR / "W0518.jpg"

    art.add("Background", "Pure White Studio Sheet", make_cotton_paper(W, H, base_rgb=(255, 255, 255), seed=403, grain_sigma=0.9))
    acc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(acc)
    ad.rectangle([0, 0, W // 2, 10], fill=C_AQUA)
    ad.rectangle([W // 2, 0, W, 10], fill=C_PINK)
    ad.rectangle([0, 260, W, 718], fill=C_AQUA_SOFT)
    art.add("Background", "Studio Packaging Color Bands", acc)

    # Hero Studio Lineup (full bleed width x=64..1016, y=260..718)
    hero_src = pkg_lineup if pkg_lineup.is_file() else fallback_photo
    hero_im = cover_crop(hero_src, W - 128, 458, focus=(0.50, 0.56), zoom=1.06, studio_warm_lift=False)
    art.add("Photography", "3D Path-Traced Packaging Studio Lineup", hero_im, 64, 260)

    # Bottom 3 Solo Macro Studio Tiles (L | M | S & XS + Spoon)
    cols = [
        ("Size L House", pkg_solo_l if pkg_solo_l.is_file() else CAMPAIGN_DIR / "W0565.jpg"),
        ("Size M Sleeve", pkg_solo_m if pkg_solo_m.is_file() else CAMPAIGN_DIR / "W0688.jpg"),
        ("Size S/XS + Spoon", pkg_solo_sxs if pkg_solo_sxs.is_file() else pkg_spoon if pkg_spoon.is_file() else CAMPAIGN_DIR / "W0404.jpg"),
    ]
    cw = 296
    ch = 248
    gap = 32
    x0 = 64
    y_row = 762
    for idx, (lbl, src) in enumerate(cols):
        cx = x0 + idx * (cw + gap)
        im = cover_crop(src, cw, ch, focus=(0.50, 0.50), zoom=1.08, studio_warm_lift=False)
        art.add("Photography", f"Packaging Trio {idx+1} {lbl}", im, cx, y_row)

    # Clean minimal architectural rules (zero heavy rounded frames!)
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    odr.line([(64, 1146), (W - 64, 1146)], fill=C_HAIRLINE, width=2)
    odr.line([(64, 1252), (W - 64, 1252)], fill=C_HAIRLINE, width=2)
    art.add("Frames_Ornament", "Clean Studio Rules", orn)

    logo = get_wish_logo(156, color=C_PINK)
    art.add("Brand_Logo", "WISH Packaging Header Logo", logo, 64, 48)

    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W - 64, 70), "3D STUDIO & PRINT ARCHITECTURE", "bold", 16, C_CYAN_DEEP, align="right", tracking=2.6)
    draw_text(tdr, (W - 64, 102), "Size L  •  Size M  •  Size S  •  Size XS", "extrabold", 18, C_PINK_DEEP, align="right", tracking=1.5)
    draw_text(tdr, (64, 148), "Unwrap Your Wish.", "display", 74, C_INK)

    specs = [
        ("HOUSE BOX (SIZE L)", "24 × 24 × 18 cm • Celebration"),
        ("PASTRY SLEEVE (SIZE M)", "22 × 14 × 9 cm • Ribbon Tray"),
        ("PETITE & BAG (S / XS)", "Gingham Cube • Carry Bag + Spoon"),
    ]
    for idx, (head, sub) in enumerate(specs):
        cx = x0 + idx * (cw + gap)
        draw_text(tdr, (cx, y_row + ch + 18), head, "extrabold", 17, C_INK, tracking=0.8)
        draw_text(tdr, (cx, y_row + ch + 46), sub, "medium", 16, C_COCOA)

    draw_text(tdr, (64, 1172), "Make a Wish. Take a Bite.", "display", 42, C_PINK)
    draw_text(tdr, (W - 64, 1184), "Handcrafted Fresh Daily • Best Within 48 Hours", "semibold", 18, C_INK, align="right")
    draw_text(tdr, (64, 1278), "wishesvn.store   •   @wish.bake   •   Phan Huy Ích, Gò Vấp, Saigon", "bold", 19, C_CYAN_DEEP)
    art.add("Typography", "Packaging Showcase Copy", typo)

    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    art.add("Badges", "Clean Brand Layer", badges)
    return art


def build_social_04() -> LayeredArtwork:
    W, H = 1200, 1200
    art = LayeredArtwork("SOCIAL_04_WishClub_Loyalty_1x1", W, H)

    art.add("Background", "Pure White Loyalty Canvas", make_cotton_paper(W, H, base_rgb=(255, 255, 255), seed=404, grain_sigma=0.9))
    bands = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bands)
    # Bold unboxed split blocks in official WISH #00E5FF / #FE82DE / #FFF96D tints
    bd.rectangle([0, 0, W, 10], fill=C_AQUA)
    bd.rectangle([68, 376, 578, 996], fill=C_AQUA_SOFT)
    bd.rectangle([622, 376, W - 68, 996], fill=C_BLUSH_SOFT)
    bd.rectangle([68, 294, W - 68, 350], fill=C_INK)
    art.add("Background", "Swiss Color Block Columns", bands)

    # Human Lifestyle Accent Vignette at bottom right
    vig_d = 96
    vig_img = cover_crop(CAMPAIGN_DIR / "W0625.jpg", vig_d, vig_d, focus=(0.45, 0.42), zoom=1.30)
    art.add("Photography", "Wish Club Lifestyle W0625", apply_mask(vig_img, make_circle_mask(vig_d)), W - 68 - vig_d, 1036)

    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    odr.line([(68, 376), (578, 376)], fill=C_AQUA, width=6)
    odr.line([(622, 376), (W - 68, 376)], fill=C_PINK, width=6)
    odr.line([(68, 1020), (W - 68, 1020)], fill=C_HAIRLINE, width=2)
    art.add("Frames_Ornament", "Clean Geometric Accent Bars", orn)

    logo = get_wish_logo(170, color=C_PINK)
    art.add("Brand_Logo", "WISH Club Wordmark", logo, 68, 48)

    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W - 68, 72), "MEMBERSHIP & REWARDS", "extrabold", 17, C_CYAN_DEEP, align="right", tracking=2.6)
    draw_text(tdr, (W / 2, 134), "Wish Club", "display", 94, C_INK, align="center")
    draw_text(tdr, (W / 2, 232), "Chương trình Khách Hàng Thân Thiết  •  Tích điểm & Đổi quà WISH", "medium", 21, C_COCOA, align="center")
    draw_text(tdr, (W / 2, 322), "10.000đ  =  1 POINT   •   TỰ ĐỘNG KÍCH HOẠT BẰNG SỐ ĐIỆN THOẠI", "extrabold", 20, C_BUTTER, align="center", tracking=1.6)

    # Left Column: Ode to Wish
    lx = 104
    draw_text(tdr, (lx, 412), "WELCOME TIER", "extrabold", 15, C_CYAN_DEEP, tracking=2.4)
    draw_text(tdr, (lx, 444), "Ode to Wish", "display", 60, C_INK)
    draw_text(tdr, (lx, 520), "Tích lũy < 2.000.000đ (200 điểm)", "semibold", 18, C_COCOA)
    draw_text(tdr, (lx, 578), "10% OFF", "extrabold", 58, C_CYAN_DEEP)
    draw_text(tdr, (lx, 646), "Tặng ngay cho hóa đơn đầu tiên", "bold", 19, C_INK)
    ode_perks = [
        "Nhận voucher sinh nhật 50.000đ",
        "Tích điểm mọi hóa đơn bánh kem & bánh ngọt",
        "Đăng ký tự động bằng số điện thoại chính chủ",
        "Quy đổi điểm nâng hạng hoặc đổi quà WISH",
    ]
    py_l = 714
    for perk in ode_perks:
        tdr.polygon(draw_star4_poly(lx + 8, py_l + 10, 7, 2.5), fill=C_CYAN_DEEP)
        end_y = draw_wrapped(tdr, lx + 26, py_l, perk, "medium", 19, C_INK, max_width=418, line_gap=6)
        py_l = end_y + 20

    # Right Column: Wish-Chu VIP
    rx = 658
    draw_text(tdr, (rx, 412), "VIP TIER", "extrabold", 15, C_PINK_DEEP, tracking=2.4)
    draw_text(tdr, (rx, 444), "Wish-Chu", "display", 60, C_PINK)
    draw_text(tdr, (rx, 520), "Tích lũy ≥ 5.000.000đ (400 điểm)", "semibold", 18, C_COCOA)
    draw_text(tdr, (rx, 578), "25% OFF", "extrabold", 58, C_PINK_DEEP)
    draw_text(tdr, (rx, 646), "Quà lên hạng 1 hóa đơn (tối đa 100.000đ)", "bold", 18, C_INK)
    chu_perks = [
        "Nhận voucher sinh nhật 100.000đ",
        "Tích điểm mọi hóa đơn bánh kem & bánh ngọt",
        "Ưu tiên nhận tin bánh mới & ưu đãi độc quyền",
        "Quy đổi điểm nhận merchandise từ WISH",
    ]
    py_r = 714
    for perk in chu_perks:
        tdr.polygon(draw_star4_poly(rx + 8, py_r + 10, 7, 2.5), fill=C_PINK)
        end_y = draw_wrapped(tdr, rx + 26, py_r, perk, "medium", 19, C_INK, max_width=418, line_gap=6)
        py_r = end_y + 20

    draw_text(tdr, (68, 1044), "JOIN AT WISHESVN.STORE", "extrabold", 16, C_PINK_DEEP, tracking=2.4)
    draw_text(tdr, (68, 1076), "Tự động kích hoạt bằng SĐT ngay từ hóa đơn đầu tiên tại cửa hàng hoặc đặt bánh online.", "medium", 19, C_INK)
    draw_text(tdr, (68, 1110), "wishesvn.store   •   @wish.bake   •   Phan Huy Ích, Gò Vấp   •   08:00 – 21:00", "bold", 18, C_CYAN_DEEP)
    art.add("Typography", "Wish Club Tiers & Benefits", typo)

    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    art.add("Badges", "Clean Brand Layer", badges)
    return art


def build_social_05() -> LayeredArtwork:
    W, H = 1080, 1350
    art = LayeredArtwork("SOCIAL_05_GoVap_Boutique_Invite_4x5", W, H)

    ext_path = STORE_RENDERS_DIR / "01_hero_3quarter_exterior.png"
    int_path = STORE_RENDERS_DIR / "03_interior_counter_showcase.png"

    art.add("Background", "Pure White Boutique Card", make_cotton_paper(W, H, base_rgb=(255, 255, 255), seed=405, grain_sigma=0.9))
    acc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(acc).rectangle([0, 0, W, 10], fill=C_PINK)
    art.add("Background", "Top Boutique Bar", acc)

    # Full-Bleed Architectural Exterior V4 Path-Traced Render + Interior Strip Preview
    r_img = cover_crop(ext_path, W - 128, 566, focus=(0.50, 0.50), zoom=1.04)
    art.add("Photography", "3D Flagship Boutique Exterior V4", r_img, 64, 286)

    if int_path.is_file():
        i_img = cover_crop(int_path, W - 128, 224, focus=(0.50, 0.54), zoom=1.06)
        art.add("Photography", "3D Boutique Interior Counter V4", i_img, 64, 868)

    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    odr.line([(64, 1126), (W - 64, 1126)], fill=C_HAIRLINE, width=2)
    odr.line([(W // 2, 1144), (W // 2, 1244)], fill=C_HAIRLINE, width=2)
    orn.alpha_composite(draw_pin_icon(30, C_PINK_DEEP), (64, 1146))
    orn.alpha_composite(draw_clock_icon(30, C_CYAN_DEEP), (W // 2 + 32, 1146))
    art.add("Frames_Ornament", "Clean Architectural Dividers", orn)

    logo = get_wish_logo(172, color=C_PINK)
    art.add("Brand_Logo", "WISH Flagship Logo", logo, 64, 48)

    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W - 64, 72), "SAIGON FLAGSHIP  •  BLENDER 3D ARCHITECTURAL LOOKDEV", "bold", 15, C_CYAN_DEEP, align="right", tracking=2.0)
    draw_text(tdr, (64, 146), "Visit Our Go Vap Boutique", "display", 70, C_INK)
    draw_text(tdr, (64, 228), "Góc tiệm bánh thủ công Parisian-Seoul Sweetcore giữa lòng Gò Vấp", "medium_italic", 21, C_COCOA)

    draw_text(tdr, (104, 1152), "Phan Huy Ích, Gò Vấp", "extrabold", 26, C_INK)
    draw_text(tdr, (104, 1188), "TP. Hồ Chí Minh • Giao tươi bán kính 12km", "medium", 19, C_COCOA)

    draw_text(tdr, (W // 2 + 72, 1152), "08:00 – 21:00 Daily", "extrabold", 26, C_INK)
    draw_text(tdr, (W // 2 + 72, 1188), "Dine-in  •  Takeaway  •  Pre-order", "medium", 19, C_PINK_DEEP)

    draw_text(tdr, (W / 2, 1278), "wishesvn.store   •   @wish.bake   •   wishbake@gmail.com", "bold", 20, C_CYAN_DEEP, align="center")
    art.add("Typography", "Boutique Invite Copy", typo)

    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    art.add("Badges", "Clean Brand Layer", badges)
    return art


def build_social_06() -> LayeredArtwork:
    W, H = 1080, 1920
    art = LayeredArtwork("SOCIAL_06_Story_DailyBakes_9x16", W, H)

    art.add("Background", "Pure White Vertical Story Canvas", make_cotton_paper(W, H, base_rgb=(255, 255, 255), seed=406, grain_sigma=0.9))
    bg_blk = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bg_blk)
    bd.rectangle([0, 0, W, 12], fill=C_AQUA)
    items = [
        {"title": "Cinnamon Roll", "price": "55.000đ", "meta": "WARM BAKE • Cacao Quế", "desc": "Bánh cuộn quế mềm xốp, nhân kem cacao-quế thơm ấm, phủ glaze đường mịn.", "photo": CATALOGUE_DIR / "BÁNH NƯỚNG" / "Cinnamon Roll.jpg", "focus": (0.50, 0.50), "zoom": 1.85, "bg": C_AQUA_SOFT, "accent": C_CYAN_DEEP},
        {"title": "Signature Tart", "price": "45.000đ", "meta": "COMBO 3: 120.000đ", "desc": "Vỏ puff pastry giòn xốp ít đường. 3 vị: Trứng sữa Ube, Kem trứng & Socola.", "photo": CATALOGUE_DIR / "BÁNH NƯỚNG" / "Tart.jpg", "focus": (0.49, 0.55), "zoom": 1.24, "bg": C_BLUSH_SOFT, "accent": C_PINK_DEEP},
        {"title": "Wishes Cookie", "price": "120.000đ", "meta": "BOX 6 MẪU (LẺ 25K)", "desc": "Bánh quy bơ thủ công ngoài giòn trong dẻo mềm với 6 tạo hình độc quyền.", "photo": CATALOGUE_DIR / "BÁNH NƯỚNG" / "Wishes Cookie.jpg", "focus": (0.51, 0.47), "zoom": 1.44, "bg": (255, 252, 224, 255), "accent": C_INK},
    ]
    y_start = 468
    ch = 356
    gap = 36
    for i, it in enumerate(items):
        cy0 = y_start + i * (ch + gap)
        bd.rectangle([64, cy0, W - 64, cy0 + ch], fill=it["bg"])
    art.add("Background", "Editorial Story Color Blocks", bg_blk)

    pw, ph = 384, ch
    for i, it in enumerate(items):
        cy0 = y_start + i * (ch + gap)
        px = 64 if i % 2 == 0 else (W - 64 - pw)
        img = cover_crop(it["photo"], pw, ph, focus=it["focus"], zoom=it["zoom"], studio_warm_lift=False)
        art.add("Photography", f"Story Item {i+1} {it['title']}", img, px, cy0)

    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    odr.line([(64, 428), (W - 64, 428)], fill=C_HAIRLINE, width=2)
    art.add("Frames_Ornament", "Clean Story Rule", orn)

    logo = get_wish_logo(206, color=C_PINK)
    art.add("Brand_Logo", "WISH Story Wordmark", logo, (W - logo.width) // 2, 162)

    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W / 2, 286), "Fresh Morning Bakes", "display", 80, C_INK, align="center")
    draw_text(tdr, (W / 2, 376), "Nướng mới mỗi sáng 08:00 AM  •  Ít đường, không chất bảo quản", "medium", 21, C_COCOA, align="center")

    for i, it in enumerate(items):
        cy0 = y_start + i * (ch + gap)
        tx = (64 + pw + 38) if i % 2 == 0 else 96
        tw = W - 128 - pw - 68
        draw_text(tdr, (tx, cy0 + 36), it["meta"], "extrabold", 16, it["accent"], tracking=2.0)
        draw_text(tdr, (tx, cy0 + 70), it["title"], "display", 54, C_INK)
        draw_wrapped(tdr, tx, cy0 + 144, it["desc"], "regular", 20, C_COCOA, max_width=tw, line_gap=8)
        draw_text(tdr, (tx, cy0 + 266), it["price"], "extrabold", 42, C_PINK_DEEP)

    draw_text(tdr, (W / 2, 1784), "Phan Huy Ích, Gò Vấp  •  08:00 – 21:00 Daily  •  @wish.bake", "semibold", 21, C_INK, align="center")
    art.add("Typography", "Story Daily Bakes Menu Copy", typo)

    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pill(badges, W / 2, 1704, "ORDER FRESH NOW  •  WISHESVN.STORE", style="bold", size=24, bg_color=C_PINK, text_color=C_WHITE, pad_x=48, pad_y=18, tracking=2.2)
    art.add("Badges", "Story CTA Link Pill", badges)
    return art


# ---------------------------------------------------------------------------
# Export Pipeline (300 DPI PNG + Layered Adobe Photoshop .PSD via psd_writer.py)
# ---------------------------------------------------------------------------
BUILDERS = {
    "KV_01": build_kv_01,
    "KV_02": build_kv_02,
    "KV_03": build_kv_03,
    "SOCIAL_01": build_social_01,
    "SOCIAL_02": build_social_02,
    "SOCIAL_03": build_social_03,
    "SOCIAL_04": build_social_04,
    "SOCIAL_05": build_social_05,
    "SOCIAL_06": build_social_06,
}


def load_psd_writer():
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))
    try:
        import psd_writer  # type: ignore

        return psd_writer
    except ImportError:
        return None


def export_artwork(art: LayeredArtwork, write_psd_file: bool = True) -> Tuple[Path, Optional[Path]]:
    SCRIPT_DIR.mkdir(parents=True, exist_ok=True)
    PSD_OUT_DIR.mkdir(parents=True, exist_ok=True)

    png_path = SCRIPT_DIR / f"{art.slug}.png"
    merged = art.composite()
    merged.save(png_path, format="PNG", dpi=(art.dpi, art.dpi), optimize=True)

    psd_path: Optional[Path] = None
    if write_psd_file:
        pw = load_psd_writer()
        if pw is None:
            print(f"  [WARN] capstone-submission/scripts/psd_writer.py not found yet; skipped PSD for {art.slug}")
        else:
            psd_path = PSD_OUT_DIR / f"{art.slug}.psd"
            wrap_fn = getattr(pw, "wrap_layer_group", None)
            layers = art.psd_grouped_layers(wrap_fn=wrap_fn)
            pw.write_psd(str(psd_path), art.width, art.height, layers, dpi=art.dpi, compression="rle")
            # Validate PSD structure + verify PIL.Image.open() composite
            if hasattr(pw, "validate_psd"):
                pw.validate_psd(str(psd_path))
            with Image.open(psd_path) as check:
                assert check.size == (art.width, art.height), (
                    f"PSD verify mismatch for {psd_path.name}: {check.size} != {(art.width, art.height)}"
                )
    return png_path, psd_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Build WISH Pastry Master KVs & Social Media PNGs + PSDs")
    parser.add_argument("--only", nargs="*", help="Subset of keys to build (e.g. KV_01 SOCIAL_03 SOCIAL_05)")
    parser.add_argument(
        "--include-social03",
        action="store_true",
        help="Include SOCIAL_03 (use only after @pkg-atelier-v3 completes V3 packaging sheets)",
    )
    parser.add_argument("--skip-psd", action="store_true", help="Skip PSD generation (PNG preview pass)")
    args = parser.parse_args()

    if args.only:
        targets = [k.upper() for k in args.only]
    else:
        targets = list(BUILDERS.keys())

    for key in targets:
        if key not in BUILDERS:
            raise SystemExit(f"Unknown target key: {key}. Valid: {', '.join(BUILDERS.keys())}")
        art = BUILDERS[key]()
        png_path, psd_path = export_artwork(art, write_psd_file=not args.skip_psd)
        layer_count = sum(len(v) for v in art.groups.values())
        psd_info = f" | PSD={psd_path.stat().st_size // 1024:,} KB" if psd_path else " | PSD=deferred"
        print(
            f"[OK] {art.slug}: {art.width}x{art.height} @300DPI | "
            f"{layer_count} layers (6 groups) | PNG={png_path.stat().st_size // 1024:,} KB{psd_info}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
