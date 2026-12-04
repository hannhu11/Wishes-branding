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
C_IVORY = (250, 245, 240, 255)        # #FAF5F0 Porcelain Ivory primary canvas
C_WHITE = (255, 255, 255, 255)        # #FFFFFF Gallery white
C_CREAM = (255, 251, 247, 255)        # #FFFBF7 Warm editorial card
C_BLUSH = (255, 232, 244, 255)        # #FFE8F4 Blush Pearl
C_BLUSH_DEEP = (255, 212, 234, 255)   # #FFD4EA Soft Petal
C_AQUA = (220, 246, 252, 255)         # #DCF6FC Whisper Aqua
C_AQUA_SOFT = (237, 251, 254, 255)    # #EDFBFE Pale Aqua tint
C_BUTTER = (255, 251, 227, 255)       # #FFFBE3 Buttercream
C_BRASS = (200, 160, 72, 255)         # #C8A048 Champagne Brass Foil
C_BRASS_DARK = (154, 114, 34, 255)    # #9A7222 Antique Brass (high contrast)
C_BRASS_SOFT = (226, 200, 138, 255)   # #E2C88A Soft Champagne Gold
C_PINK = (255, 46, 155, 255)          # #FF2E9B WISH Signature Magenta (logo/accents)
C_PINK_DEEP = (200, 20, 115, 255)     # #C81473 WCAG AA+ Deep Magenta text
C_CYAN_DEEP = (0, 114, 132, 255)      # #007284 WCAG AA+ Deep Cyan text
C_INK = (58, 36, 26, 255)             # #3A241A Dark Espresso Ink (13.2:1 on Ivory)
C_COCOA = (104, 79, 67, 255)          # #684F43 Soft Cocoa secondary text (6.8:1)
C_HAIRLINE = (212, 186, 146, 255)     # Warm hairline rule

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

    # Group 1: Background
    art.add("Background", "Porcelain Ivory Cotton Paper", make_cotton_paper(W, H, seed=101))
    art.add(
        "Background",
        "Blush Editorial Side Pinstripe",
        draw_pinstripe_band(W, H, (0, 0, 62, H), C_BLUSH, stripe_w=10, gap_w=12, orientation="vertical"),
    )
    # Soft blush glow panel behind right editorial gallery
    bg_right = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(bg_right).rectangle([1078, 0, W, H], fill=(255, 241, 248, 175))
    art.add("Background", "Gallery Right Blush Wash", bg_right)

    # Group 2: Photography (3 authentic high-res campaign frames matching native aspect ratios!)
    # A) Hero pastry table W0653.jpg (1.25 ratio -> 810x680 = 1.19)
    p1_x, p1_y, p1_w, p1_h = 1126, 98, 810, 680
    p1_img = cover_crop(CAMPAIGN_DIR / "W0653.jpg", p1_w, p1_h, focus=(0.50, 0.54), zoom=1.08)
    p1_mask = make_rounded_mask(p1_w, p1_h, 18)
    sh1, sx1, sy1 = make_soft_shadow(p1_w, p1_h, p1_mask, offset=(0, 14), blur=24)
    art.add("Photography", "Shadow Hero Table W0653", sh1, p1_x + sx1, p1_y + sy1)
    art.add("Photography", "Hero Pastry Spread W0653", apply_mask(p1_img, p1_mask), p1_x, p1_y)

    # B) Tall Arched Baker with Giant Blue Star Spoon W0404.jpg (0.80 ratio -> 496x680 = 0.73)
    p2_x, p2_y, p2_w, p2_h = 1966, 98, 496, 680
    p2_img = cover_crop(CAMPAIGN_DIR / "W0404.jpg", p2_w, p2_h, focus=(0.50, 0.48), zoom=1.06)
    p2_mask = make_arch_mask(p2_w, p2_h, top_radius=248, bottom_radius=18)
    sh2, sx2, sy2 = make_soft_shadow(p2_w, p2_h, p2_mask, offset=(0, 14), blur=24)
    art.add("Photography", "Shadow Baker Spoon W0404", sh2, p2_x + sx2, p2_y + sy2)
    art.add("Photography", "Baker Giant Spoon W0404", apply_mask(p2_img, p2_mask), p2_x, p2_y)

    # C) Playful Peeking Baker W0273.jpg (1.25 ratio -> 810x528 = 1.53 cinematic crop around eyes & spoons)
    p3_x, p3_y, p3_w, p3_h = 1126, 812, 810, 528
    p3_img = cover_crop(CAMPAIGN_DIR / "W0273.jpg", p3_w, p3_h, focus=(0.48, 0.46), zoom=1.06)
    p3_mask = make_rounded_mask(p3_w, p3_h, 18)
    sh3, sx3, sy3 = make_soft_shadow(p3_w, p3_h, p3_mask, offset=(0, 14), blur=24)
    art.add("Photography", "Shadow Peeking Baker W0273", sh3, p3_x + sx3, p3_y + sy3)
    art.add("Photography", "Peeking Baker W0273", apply_mask(p3_img, p3_mask), p3_x, p3_y)

    # Group 3: Frames_Ornament
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    # Outer left/whole subtle double champagne brass border
    border = draw_editorial_border(W, H, margin=36, inner_gap=10, color=C_BRASS, corner_stars=True)
    orn.alpha_composite(border, (0, 0))
    # Crisp vertical split rule separating Editorial Ivory & Gallery
    odr.line([(1078, 52), (1078, H - 52)], fill=C_BRASS, width=3)
    # Champagne brass frames around all 3 photographs
    orn.alpha_composite(draw_arch_frame(p1_w + 16, p1_h + 16, top_radius=24, bottom_radius=24, border_color=C_BRASS, stroke=3), (p1_x - 8, p1_y - 8))
    orn.alpha_composite(draw_arch_frame(p2_w + 16, p2_h + 16, top_radius=256, bottom_radius=24, border_color=C_BRASS, stroke=3), (p2_x - 8, p2_y - 8))
    orn.alpha_composite(draw_arch_frame(p3_w + 16, p3_h + 16, top_radius=24, bottom_radius=24, border_color=C_BRASS, stroke=3), (p3_x - 8, p3_y - 8))

    # Bottom-right Editorial Heritage Card (x=1966..2462, y=812..1340) in Whisper Aqua + Brass Frame
    c4_x, c4_y, c4_w, c4_h = 1966, 812, 496, 528
    c4_bg = Image.new("RGBA", (c4_w, c4_h), C_AQUA_SOFT)
    orn.alpha_composite(apply_mask(c4_bg, make_rounded_mask(c4_w, c4_h, 18)), (c4_x, c4_y))
    orn.alpha_composite(
        draw_arch_frame(c4_w, c4_h, top_radius=18, bottom_radius=18, border_color=C_BRASS, stroke=3, double_inset=10),
        (c4_x, c4_y),
    )

    # Top editorial rule on left spread
    odr.line([(120, 148), (1016, 148)], fill=C_HAIRLINE, width=2)
    # Decorative divider below display headline
    div = draw_ornament_divider(560, color=C_BRASS, star_r=11)
    orn.alpha_composite(div, (120, 816))
    # Bottom footer rule on left spread
    odr.line([(120, 1272), (1016, 1272)], fill=C_HAIRLINE, width=2)
    art.add("Frames_Ornament", "Champagne Brass Frames & Rules", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(410, color=C_PINK)
    art.add("Brand_Logo", "WISH Signature Wordmark", logo, 120, 212)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    # Left masthead
    draw_text(tdr, (120, 102), "MAISON WISH PATISSERIE", "semibold", 20, C_COCOA, tracking=4.5)
    draw_text(tdr, (1016, 102), "CAMPAIGN 2026", "semibold", 20, C_BRASS_DARK, align="right", tracking=4.0)

    # Hero Display Headline (AButterflyOnaDaffodil, pure ASCII English)
    draw_text(tdr, (118, 492), "Make a Wish.", "display", 122, C_INK)
    draw_text(tdr, (118, 636), "Take a Bite.", "display", 122, C_PINK_DEEP)

    # Campaign Tagline
    draw_text(tdr, (120, 882), "The Sweet Revenge of an Adult", "semibold_italic", 36, C_CYAN_DEEP)

    # Vietnamese Editorial Copy (Epilogue)
    draw_wrapped(
        tdr,
        120,
        960,
        "Không cần chờ một dịp đặc biệt để tự thưởng cho chính mình. "
        "Mỗi chiếc bánh kem nghệ thuật và bánh nướng tại WISH đều được làm thủ công mới mỗi sáng — ít đường, không hương liệu nhân tạo.",
        "regular",
        25,
        C_COCOA,
        max_width=880,
        line_gap=14,
    )

    # Left bottom brand details
    draw_text(tdr, (120, 1304), "wishesvn.store   •   @wish.bake", "bold", 24, C_INK, tracking=1.0)
    draw_text(tdr, (1016, 1306), "08:00 – 21:00 Daily  •  Gò Vấp", "medium", 22, C_COCOA, align="right")

    # Right bottom card micro-copy under circular seal
    draw_text(tdr, (c4_x + c4_w / 2, c4_y + 372), "ARTISANAL SWEETCORE", "bold", 21, C_CYAN_DEEP, align="center", tracking=3.5)
    draw_text(tdr, (c4_x + c4_w / 2, c4_y + 412), "Handcrafted Fresh Daily", "semibold", 21, C_INK, align="center")
    draw_text(tdr, (c4_x + c4_w / 2, c4_y + 448), "Low Sugar  •  No Artificial Flavor", "regular", 18, C_COCOA, align="center")
    art.add("Typography", "Billboard Editorial Typography", typo)

    # Group 6: Badges
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # Authentic circular Champagne Brass Seal inside bottom-right card
    seal = draw_circular_seal(
        296,
        top_text="MAISON WISH PATISSERIE",
        bottom_text="GO VAP • SAIGON",
        center_top="EST.",
        center_main="2026",
        ring_color=C_BRASS_DARK,
        bg_color=C_CREAM,
    )
    badges.alpha_composite(seal, (c4_x + (c4_w - seal.width) // 2, c4_y + 46))
    # Subtle pill badge on left spread above footer
    draw_pill(
        badges,
        120,
        1196,
        "EST. 2026  •  PHAN HUY ÍCH, GÒ VẤP, HCMC",
        style="semibold",
        size=19,
        bg_color=C_BLUSH,
        text_color=C_PINK_DEEP,
        border_color=C_BRASS,
        pad_x=28,
        pad_y=12,
        tracking=2.2,
        align_x="left",
    )
    # Subtle caption pills on hero photo corners
    draw_pill(
        badges,
        p1_x + 24,
        p1_y + 38,
        "01  •  SIGNATURE TABLE",
        style="semibold",
        size=15,
        bg_color=(250, 245, 240, 232),
        text_color=C_INK,
        border_color=C_BRASS,
        pad_x=18,
        pad_y=8,
        tracking=2.0,
        align_x="left",
    )
    draw_pill(
        badges,
        p3_x + 24,
        p3_y + 38,
        "02  •  PLAYFUL CRAFT",
        style="semibold",
        size=15,
        bg_color=(250, 245, 240, 232),
        text_color=C_INK,
        border_color=C_BRASS,
        pad_x=18,
        pad_y=8,
        tracking=2.0,
        align_x="left",
    )
    art.add("Badges", "Maison Seal & Editorial Tags", badges)
    return art


# ---------------------------------------------------------------------------
# 2. KV_02_POSM_Standee_4x5 (1600 x 2000)
# ---------------------------------------------------------------------------
def build_kv_02() -> LayeredArtwork:
    W, H = 1600, 2000
    art = LayeredArtwork("KV_02_POSM_Standee_4x5", W, H)

    # Group 1: Background (Blush Pearl outer luxury mat + delicate scalloped Ivory card)
    bg = make_cotton_paper(W, H, base_rgb=(255, 234, 245), seed=202)
    art.add("Background", "Blush Pearl Outer Gallery Mat", bg)
    art.add(
        "Background",
        "Subtle Diagonal Lace Pinstripe",
        draw_pinstripe_band(W, H, (0, 0, W, H), (255, 255, 255, 85), stripe_w=8, gap_w=24, orientation="vertical"),
    )
    scallop = draw_scalloped_card(W, H, (56, 56, W - 56, H - 56), fill=C_IVORY, stroke_color=C_BRASS, scallop_r=22, stroke_w=3)
    art.add("Background", "Scalloped Porcelain Lace Card", scallop)

    # Group 2: Photography
    # Main Tall Arched LookBook Model (W0741.jpg 0.80 -> 810x1040 = 0.78)
    m_x, m_y, m_w, m_h = 122, 392, 810, 1040
    m_img = cover_crop(LOOKBOOK_DIR / "W0741.jpg", m_w, m_h, focus=(0.50, 0.49), zoom=1.06, studio_warm_lift=True)
    m_mask = make_arch_mask(m_w, m_h, top_radius=405, bottom_radius=20)
    sh_m, smx, smy = make_soft_shadow(m_w, m_h, m_mask, offset=(0, 12), blur=20)
    art.add("Photography", "Shadow LookBook Model W0741", sh_m, m_x + smx, m_y + smy)
    art.add("Photography", "LookBook Atelier Model W0741", apply_mask(m_img, m_mask), m_x, m_y)

    # Cut-in 1: Dessert Table Macro W0688.jpg (top right — framed to show full Banoffee + Tux Cat + slices)
    c1_x, c1_y, c1_w, c1_h = 974, 392, 504, 368
    c1_img = cover_crop(CAMPAIGN_DIR / "W0688.jpg", c1_w, c1_h, focus=(0.50, 0.35), zoom=1.00)
    c1_mask = make_rounded_mask(c1_w, c1_h, 18)
    sh_c1, s1x, s1y = make_soft_shadow(c1_w, c1_h, c1_mask, offset=(0, 10), blur=16)
    art.add("Photography", "Shadow Dessert Table W0688", sh_c1, c1_x + s1x, c1_y + s1y)
    art.add("Photography", "Dessert Table Cut-In W0688", apply_mask(c1_img, c1_mask), c1_x, c1_y)

    # Cut-in 2: Melon Cheesecake studio macro (middle right — generous headroom above cherry!)
    c2_x, c2_y, c2_w, c2_h = 974, 796, 504, 310
    c2_img = cover_crop(
        CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Melon Cheesecake _ ⌀18cm.jpg",
        c2_w,
        c2_h,
        focus=(0.50, 0.45),
        zoom=1.18,
        studio_warm_lift=True,
    )
    c2_mask = make_rounded_mask(c2_w, c2_h, 18)
    sh_c2, s2x, s2y = make_soft_shadow(c2_w, c2_h, c2_mask, offset=(0, 10), blur=16)
    art.add("Photography", "Shadow Melon Cake Cut-In", sh_c2, c2_x + s2x, c2_y + s2y)
    art.add("Photography", "Melon Cheesecake Cut-In", apply_mask(c2_img, c2_mask), c2_x, c2_y)

    # Group 3: Frames_Ornament
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odr = ImageDraw.Draw(orn)
    # Inner champagne brass rectangle framing the scalloped card interior
    odr.rectangle([94, 94, W - 94, H - 94], outline=(200, 160, 72, 165), width=2)
    # Frames around model & cut-ins
    orn.alpha_composite(draw_arch_frame(m_w + 16, m_h + 16, top_radius=413, bottom_radius=24, border_color=C_BRASS, stroke=3), (m_x - 8, m_y - 8))
    orn.alpha_composite(draw_arch_frame(c1_w + 12, c1_h + 12, top_radius=22, bottom_radius=22, border_color=C_BRASS, stroke=3), (c1_x - 6, c1_y - 6))
    orn.alpha_composite(draw_arch_frame(c2_w + 12, c2_h + 12, top_radius=22, bottom_radius=22, border_color=C_BRASS, stroke=3), (c2_x - 6, c2_y - 6))

    # Tasting Notes Card (bottom right aligned with bottom of LookBook arch y=1142..1432)
    tn_x, tn_y, tn_w, tn_h = 974, 1142, 504, 290
    tn_fill = Image.new("RGBA", (tn_w, tn_h), C_CREAM)
    orn.alpha_composite(apply_mask(tn_fill, make_rounded_mask(tn_w, tn_h, 18)), (tn_x, tn_y))
    orn.alpha_composite(
        draw_arch_frame(tn_w, tn_h, top_radius=18, bottom_radius=18, border_color=C_BRASS, stroke=3, double_inset=9),
        (tn_x, tn_y),
    )
    # Header flanking lines & 4-point sparkles
    odr.line([(140, 232), (558, 232)], fill=C_BRASS, width=2)
    odr.line([(1042, 232), (1460, 232)], fill=C_BRASS, width=2)
    odr.polygon(draw_star4_poly(586, 232, 13, 4), fill=C_BRASS)
    odr.polygon(draw_star4_poly(1014, 232, 13, 4), fill=C_BRASS)
    # Footer brass hairline divider
    odr.line([(122, 1694), (W - 122, 1694)], fill=C_BRASS, width=2)
    art.add("Frames_Ornament", "Arch Frames & Tasting Card", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(356, color=C_PINK)
    art.add("Brand_Logo", "WISH Centerpiece Wordmark", logo, (W - logo.width) // 2, 152)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W / 2, 112), "ATELIER DE PATISSERIE  •  SAIGON  •  EST. 2026", "semibold", 19, C_COCOA, align="center", tracking=4.2)
    draw_text(tdr, (W / 2, 336), "Wish for Every Sweet Moment", "semibold_italic", 27, C_CYAN_DEEP, align="center")

    # Tasting Notes Card copy
    draw_text(tdr, (tn_x + tn_w / 2, tn_y + 28), "TASTING NOTES", "bold", 20, C_BRASS_DARK, align="center", tracking=3.8)
    tdr.line([(tn_x + 58, tn_y + 66), (tn_x + tn_w - 58, tn_y + 66)], fill=C_HAIRLINE, width=2)
    notes = [
        ("Melon Soda Mousse", "Hương dưa lưới thanh mát & kem phô mai mịn"),
        ("Signature Banoffee", "Caramel chuối chín, đế bơ giòn & cacao đắng nhẹ"),
        ("Artisanal Promise", "Ít đường • Không hương liệu nhân tạo mỗi sáng"),
    ]
    ny = tn_y + 84
    for title, desc in notes:
        tdr.polygon(draw_star4_poly(tn_x + 38, ny + 12, 8, 2.5), fill=C_PINK_DEEP)
        draw_text(tdr, (tn_x + 56, ny), title, "bold", 19, C_INK)
        draw_text(tdr, (tn_x + 56, ny + 26), desc, "regular", 16, C_COCOA)
        ny += 64

    # Editorial Quote Band (y=1474..1660)
    draw_text(tdr, (W / 2, 1484), "Make a Wish. Take a Bite.", "display", 82, C_INK, align="center")
    draw_text(
        tdr,
        (W / 2, 1600),
        "Tự trao cho mình những niềm vui ngọt ngào mà tuổi thơ từng phải chờ đợi.",
        "medium",
        24,
        C_COCOA,
        align="center",
    )

    # Footer Boutique Info (left of QR)
    fx = 130
    draw_text(tdr, (fx, 1724), "FLAGSHIP BOUTIQUE", "bold", 18, C_PINK_DEEP, tracking=3.4)
    draw_text(tdr, (fx, 1758), "Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh", "bold", 27, C_INK)
    draw_text(tdr, (fx, 1802), "Mở cửa mỗi ngày: 08:00 – 21:00   •   Giao bánh bán kính 12km", "regular", 21, C_COCOA)
    draw_text(tdr, (fx, 1844), "wishesvn.store   •   @wish.bake   •   wishbake@gmail.com", "semibold", 21, C_CYAN_DEEP)

    # QR Caption right side
    qr_box_x = W - 128 - 166
    draw_text(tdr, (qr_box_x - 26, 1756), "SCAN TO ORDER", "bold", 17, C_BRASS_DARK, align="right", tracking=2.6)
    draw_text(tdr, (qr_box_x - 26, 1788), "wishesvn.store", "bold", 24, C_INK, align="right")
    draw_text(tdr, (qr_box_x - 26, 1824), "Menu • Cake Lab • Wish Club", "regular", 17, C_COCOA, align="right")
    art.add("Typography", "POSM Standee Typography", typo)

    # Group 6: Badges (Cut-in captions + Genuine scannable QR code)
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pill(
        badges,
        c1_x + 18,
        c1_y + c1_h - 30,
        "01  •  CELEBRATION TABLE",
        style="semibold",
        size=14,
        bg_color=(250, 245, 240, 240),
        text_color=C_INK,
        border_color=C_BRASS,
        pad_x=16,
        pad_y=7,
        tracking=1.8,
        align_x="left",
    )
    draw_pill(
        badges,
        c2_x + 18,
        c2_y + 30,
        "02  •  MELON CHEESECAKE",
        style="semibold",
        size=13,
        bg_color=(250, 245, 240, 240),
        text_color=C_CYAN_DEEP,
        border_color=C_BRASS,
        pad_x=14,
        pad_y=6,
        tracking=1.6,
        align_x="left",
    )
    # Genuine ISO/IEC 18004 QR Code card for https://wishesvn.store
    qr_size = 152
    qr_img = render_qr_image("https://wishesvn.store", qr_size, fg=C_INK, bg=C_WHITE)
    qr_card = Image.new("RGBA", (qr_size + 18, qr_size + 18), C_WHITE)
    qr_card.alpha_composite(qr_img, (9, 9))
    ImageDraw.Draw(qr_card).rectangle([0, 0, qr_card.width - 1, qr_card.height - 1], outline=C_BRASS, width=3)
    badges.alpha_composite(qr_card, (W - 126 - qr_card.width, 1712))
    art.add("Badges", "Cut-In Tags & Scannable QR Code", badges)
    return art


# ---------------------------------------------------------------------------
# 3. KV_03_Flagship_Square_1x1 (2048 x 2048)
# ---------------------------------------------------------------------------
def build_kv_03() -> LayeredArtwork:
    W, H = 2048, 2048
    art = LayeredArtwork("KV_03_Flagship_Square_1x1", W, H)

    # Group 1: Background + Symmetrical WISH Star Trellis Grid
    art.add("Background", "Porcelain Ivory Cotton Paper", make_cotton_paper(W, H, seed=303))
    art.add(
        "Background",
        "WISH Star Emblem Trellis Grid",
        draw_star_trellis_bg(W, H, spacing=136, star_r=12.0, color=(200, 160, 72, 30), line_color=(200, 160, 72, 16)),
    )

    # Group 2: Photography (Symmetrical Melon Cheesecake + Signature Banoffee + Ribbon Inset)
    card_w, card_h = 824, 1020
    left_x, right_x = 156, W - 156 - card_w
    card_y = 486
    photo_h = 700
    pad_in = 24

    # Left Cake: Melon Cheesecake
    l_px, l_py, l_pw, l_ph = left_x + pad_in, card_y + pad_in, card_w - 2 * pad_in, photo_h
    l_img = cover_crop(
        CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Melon Cheesecake _ ⌀18cm.jpg",
        l_pw,
        l_ph,
        focus=(0.50, 0.49),
        zoom=1.36,
        studio_warm_lift=True,
    )
    arch_m = make_arch_mask(l_pw, l_ph, top_radius=l_pw // 2, bottom_radius=18)

    # Right Cake: Signature Banoffee (Front)
    r_px, r_py, r_pw, r_ph = right_x + pad_in, card_y + pad_in, card_w - 2 * pad_in, photo_h
    r_img = cover_crop(
        CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Signature Banoffee _ ⌀20cm.jpg",
        r_pw,
        r_ph,
        focus=(0.50, 0.50),
        zoom=1.28,
        studio_warm_lift=True,
    )

    # Bonus Mint Ribbon Back-View Circular Inset on right card
    rib_d = 176
    rib_img = cover_crop(
        CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Signature Banoffee _ ⌀20cm (1).jpg",
        rib_d,
        rib_d,
        focus=(0.50, 0.52),
        zoom=1.32,
        studio_warm_lift=True,
    )
    rib_mask = make_circle_mask(rib_d)

    # Soft card backdrops (under photos, placed in Frames_Ornament below, wait: Photography is Layer 2,
    # so put card base panels in Background so they sit BEHIND Photography!)
    cards_bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    card_mask = make_rounded_mask(card_w, card_h, 28)
    for cx0, tint in [(left_x, C_AQUA_SOFT), (right_x, (255, 241, 248, 255))]:
        sh, sx, sy = make_soft_shadow(card_w, card_h, card_mask, offset=(0, 16), blur=26)
        cards_bg.alpha_composite(sh, (cx0 + sx, card_y + sy))
        panel = Image.new("RGBA", (card_w, card_h), C_WHITE)
        # Soft tinted upper backdrop behind arch
        ImageDraw.Draw(panel).rectangle([0, 0, card_w, photo_h + pad_in + 16], fill=tint)
        cards_bg.alpha_composite(apply_mask(panel, card_mask), (cx0, card_y))
    art.add("Background", "Symmetrical Pedestal Cards", cards_bg)

    art.add("Photography", "Melon Cheesecake 18cm", apply_mask(l_img, arch_m), l_px, l_py)
    art.add("Photography", "Signature Banoffee 20cm", apply_mask(r_img, arch_m), r_px, r_py)
    rib_x, rib_y = r_px + r_pw - rib_d - 16, r_py + r_ph - rib_d - 16
    sh_r, srx, sry = make_soft_shadow(rib_d, rib_d, rib_mask, offset=(0, 6), blur=12)
    art.add("Photography", "Shadow Ribbon Detail Inset", sh_r, rib_x + srx, rib_y + sry)
    art.add("Photography", "Banoffee Mint Ribbon Inset", apply_mask(rib_img, rib_mask), rib_x, rib_y)

    # Group 3: Frames_Ornament
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    orn.alpha_composite(draw_editorial_border(W, H, margin=54, inner_gap=14, color=C_BRASS, corner_stars=True), (0, 0))
    # Pedestal outer frames & inner arched aperture frames
    for cx0, px0 in [(left_x, l_px), (right_x, r_px)]:
        orn.alpha_composite(draw_arch_frame(card_w, card_h, top_radius=28, bottom_radius=28, border_color=C_BRASS, stroke=3), (cx0, card_y))
        orn.alpha_composite(draw_arch_frame(l_pw + 10, l_ph + 10, top_radius=(l_pw + 10) // 2, bottom_radius=20, border_color=C_BRASS, stroke=3), (px0 - 5, l_py - 5))
    # Ribbon inset circular champagne brass ring
    ss = 2
    ring = Image.new("RGBA", ((rib_d + 12) * ss, (rib_d + 12) * ss), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([2, 2, ring.width - 3, ring.height - 3], outline=C_WHITE, width=10)
    ImageDraw.Draw(ring).ellipse([6, 6, ring.width - 7, ring.height - 7], outline=C_BRASS, width=5)
    orn.alpha_composite(ring.resize((rib_d + 12, rib_d + 12), Image.Resampling.LANCZOS), (rib_x - 6, rib_y - 6))

    # Symmetrical header lines & bottom divider
    odr = ImageDraw.Draw(orn)
    odr.line([(160, 232), (790, 232)], fill=C_BRASS, width=2)
    odr.line([(1258, 232), (W - 160, 232)], fill=C_BRASS, width=2)
    odr.polygon(draw_star4_poly(818, 232, 13, 4), fill=C_BRASS)
    odr.polygon(draw_star4_poly(1230, 232, 13, 4), fill=C_BRASS)

    div = draw_ornament_divider(1260, color=C_BRASS, star_r=12)
    orn.alpha_composite(div, ((W - div.width) // 2, 1554))
    odr.line([(160, 1844), (W - 160, 1844)], fill=C_HAIRLINE, width=2)
    art.add("Frames_Ornament", "Symmetrical Couture Borders", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(370, color=C_PINK)
    art.add("Brand_Logo", "WISH Crown Wordmark", logo, (W - logo.width) // 2, 142)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W / 2, 98), "FLAGSHIP CELEBRATION COLLECTION  •  EST. 2026", "semibold", 22, C_CYAN_DEEP, align="center", tracking=4.6)
    draw_text(tdr, (W / 2, 360), "Signature Celebration Cakes", "display", 92, C_INK, align="center")

    # Left Card Placard
    lx_c = left_x + card_w / 2
    draw_text(tdr, (lx_c, card_y + 754), "Melon Cheesecake", "display", 58, C_INK, align="center")
    draw_text(tdr, (lx_c, card_y + 840), "ø18cm   •   450.000đ", "extrabold", 34, C_PINK_DEEP, align="center")
    draw_text(tdr, (lx_c, card_y + 900), "Japanese Melon Soda & Velvety Cream Cheese", "medium", 23, C_COCOA, align="center")
    draw_text(tdr, (lx_c, card_y + 940), "Ít đường  •  Không hương liệu nhân tạo", "regular", 21, C_CYAN_DEEP, align="center")

    # Right Card Placard
    rx_c = right_x + card_w / 2
    draw_text(tdr, (rx_c, card_y + 754), "Signature Banoffee", "display", 58, C_INK, align="center")
    draw_text(tdr, (rx_c, card_y + 840), "ø20cm   •   400.000đ", "extrabold", 34, C_PINK_DEEP, align="center")
    draw_text(tdr, (rx_c, card_y + 900), "Ripe Banana Caramel, Whipped Cream & Cocoa", "medium", 23, C_COCOA, align="center")
    draw_text(tdr, (rx_c, card_y + 940), "Kèm nơ lụa xanh mint thủ công phía sau", "regular", 21, C_PINK_DEEP, align="center")

    # Bottom Editorial Footer
    draw_text(tdr, (W / 2, 1612), "Make a Wish. Take a Bite.", "display", 84, C_PINK_DEEP, align="center")
    draw_text(
        tdr,
        (W / 2, 1738),
        "Đặt trước tối thiểu 2 ngày  •  Giao bán kính 12km từ WISH Gò Vấp (<10km: 30k | 10-12km: 50k)",
        "medium",
        26,
        C_INK,
        align="center",
    )
    draw_text(
        tdr,
        (W / 2, 1882),
        "wishesvn.store    •    @wish.bake    •    Phan Huy Ích, Gò Vấp, HCMC    •    08:00 – 21:00",
        "semibold",
        24,
        C_COCOA,
        align="center",
    )
    art.add("Typography", "Flagship Square Typography", typo)

    # Group 6: Badges (Center Axis WISH House-Star Emblem + Card Status Pills)
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pill(badges, lx_c, card_y + 38, "NEW IN  •  01", style="bold", size=18, bg_color=C_CYAN_DEEP, text_color=C_WHITE, pad_x=28, pad_y=10, tracking=2.4)
    draw_pill(badges, rx_c, card_y + 38, "SIGNATURE  •  02", style="bold", size=18, bg_color=C_PINK_DEEP, text_color=C_WHITE, pad_x=28, pad_y=10, tracking=2.4)

    # Center Axis Maison Medallion floating crisply between the two arches (WISH 5-star + sparkle seal)
    med_d = 152
    med = Image.new("RGBA", (med_d * 2, med_d * 2), (0, 0, 0, 0))
    mdr = ImageDraw.Draw(med)
    mcx, mcy = med.width / 2, med.height / 2
    mdr.ellipse([4, 4, med.width - 5, med.height - 5], fill=C_CREAM, outline=C_BRASS, width=8)
    mdr.ellipse([20, 20, med.width - 21, med.height - 21], outline=(200, 160, 72, 165), width=3)
    # Symmetrical couture WISH 5-point star + golden sparkle core + orbiting micro stars
    mdr.polygon(draw_star5_poly(mcx, mcy - 4, 72, 31), fill=C_PINK_DEEP)
    mdr.polygon(draw_star4_poly(mcx, mcy - 4, 30, 9), fill=C_CREAM)
    for ox, oy in [(-78, -56), (78, -56), (0, 82)]:
        mdr.polygon(draw_star4_poly(mcx + ox, mcy + oy, 13, 4), fill=C_BRASS)
    med = med.resize((med_d, med_d), Image.Resampling.LANCZOS)
    sh_med, smdx, smdy = make_soft_shadow(med_d, med_d, make_circle_mask(med_d), offset=(0, 8), blur=16)
    badges.alpha_composite(sh_med, ((W - med_d) // 2 + smdx, card_y + 340 + smdy))
    badges.alpha_composite(med, ((W - med_d) // 2, card_y + 340))
    art.add("Badges", "Center Emblem & Cake Status Pills", badges)
    return art


# ---------------------------------------------------------------------------
# 4. SOCIAL_01_Brand_Manifesto_4x5 (1080 x 1350)
# ---------------------------------------------------------------------------
def build_social_01() -> LayeredArtwork:
    W, H = 1080, 1350
    art = LayeredArtwork("SOCIAL_01_Brand_Manifesto_4x5", W, H)

    # Group 1: Background
    art.add("Background", "Porcelain Ivory Cotton Paper", make_cotton_paper(W, H, seed=401))
    # Subtle top & bottom Blush Pearl ribbons
    rib = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(rib).rectangle([0, 0, W, 20], fill=C_BLUSH_DEEP)
    ImageDraw.Draw(rib).rectangle([0, H - 20, W, H], fill=C_BLUSH_DEEP)
    art.add("Background", "Top & Bottom Blush Ribbons", rib)

    # Group 2: Photography — W0565.jpg (Baker making a wish over Melon Cheesecake — generous arch headroom!)
    px, py, pw, ph = 92, 152, 896, 686
    p_img = cover_crop(CAMPAIGN_DIR / "W0565.jpg", pw, ph, focus=(0.50, 0.39), zoom=1.08)
    p_mask = make_arch_mask(pw, ph, top_radius=300, bottom_radius=20)
    sh, sx, sy = make_soft_shadow(pw, ph, p_mask, offset=(0, 14), blur=22)
    art.add("Photography", "Shadow Manifesto Hero W0565", sh, px + sx, py + sy)
    art.add("Photography", "Baker Making A Wish W0565", apply_mask(p_img, p_mask), px, py)

    # Group 3: Frames_Ornament
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    orn.alpha_composite(draw_editorial_border(W, H, margin=34, inner_gap=10, color=C_BRASS, corner_stars=True), (0, 0))
    orn.alpha_composite(draw_arch_frame(pw + 16, ph + 16, top_radius=308, bottom_radius=24, border_color=C_BRASS, stroke=3), (px - 8, py - 8))
    div = draw_ornament_divider(480, color=C_BRASS, star_r=9)
    orn.alpha_composite(div, ((W - div.width) // 2, 1088))
    ImageDraw.Draw(orn).line([(96, 1252), (W - 96, 1252)], fill=C_HAIRLINE, width=2)
    art.add("Frames_Ornament", "Arched Gallery Frame & Brass Rules", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(172, color=C_PINK)
    art.add("Brand_Logo", "WISH Header Wordmark", logo, 86, 56)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W - 86, 82), "BRAND MANIFESTO  •  01", "semibold", 18, C_COCOA, align="right", tracking=3.2)

    # Manifesto Headline (2 crisp lines in AButterflyOnaDaffodil)
    draw_text(tdr, (W / 2, 902), "Don't wait for a special occasion.", "display", 60, C_INK, align="center")
    # Line 2 with emphasized magenta "Wish."
    f_d, fp_d = get_font("display", 68)
    s_pre = "Make every Tuesday a "
    s_hi = "Wish."
    assert_glyphs(fp_d, s_pre + s_hi)
    w_pre = f_d.getlength(s_pre)
    w_hi = f_d.getlength(s_hi)
    start_x = (W - (w_pre + w_hi)) / 2
    draw_text(tdr, (start_x, 982), s_pre, "display", 68, C_INK)
    draw_text(tdr, (start_x + w_pre, 982), s_hi, "display", 68, C_PINK_DEEP)

    # Vietnamese Manifesto Insight
    draw_text(
        tdr,
        (W / 2, 1140),
        "Bạn không cần một lý do để tự thưởng cho bản thân.",
        "semibold",
        23,
        C_INK,
        align="center",
    )
    draw_text(
        tdr,
        (W / 2, 1180),
        "Hãy ăn bánh khi vui, khi mệt, hay đơn giản chỉ là lúc thèm.",
        "regular",
        22,
        C_COCOA,
        align="center",
    )

    # Footer
    draw_text(tdr, (96, 1272), "wishesvn.store  •  @wish.bake", "bold", 19, C_INK)
    draw_text(tdr, (W - 96, 1274), "Gò Vấp, HCMC  •  08:00 – 21:00", "medium", 18, C_COCOA, align="right")
    art.add("Typography", "Manifesto Editorial Copy", typo)

    # Group 6: Badges (Floating Champagne Brass pill cleanly bridging photo base & text)
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pill(
        badges,
        W / 2,
        py + ph + 2,
        "THE SWEET REVENGE OF AN ADULT",
        style="bold",
        size=18,
        bg_color=C_CREAM,
        text_color=C_PINK_DEEP,
        border_color=C_BRASS,
        pad_x=30,
        pad_y=12,
        tracking=2.8,
    )
    art.add("Badges", "Campaign Tagline Pill", badges)
    return art


# ---------------------------------------------------------------------------
# 5. SOCIAL_02_CatCake_Menu_4x5 (1080 x 1350)
# ---------------------------------------------------------------------------
def build_social_02() -> LayeredArtwork:
    W, H = 1080, 1350
    art = LayeredArtwork("SOCIAL_02_CatCake_Menu_4x5", W, H)

    # Group 1: Background
    art.add("Background", "Porcelain Ivory Cotton Paper", make_cotton_paper(W, H, seed=402))
    art.add(
        "Background",
        "Subtle Side Pinstripe Accents",
        draw_pinstripe_band(W, H, (0, 0, 24, H), C_BLUSH_DEEP, stripe_w=6, gap_w=6, orientation="vertical"),
    )
    art.add(
        "Background",
        "Subtle Right Pinstripe Accents",
        draw_pinstripe_band(W, H, (W - 24, 0, W, H), C_AQUA, stripe_w=6, gap_w=6, orientation="vertical"),
    )

    # 2x2 Catalogue Card Geometry
    cards = [
        {
            "name": "Melon Cheesecake",
            "meta": "Celebration Cake  •  ø18cm",
            "price": "450.000đ",
            "tag": "NEW IN",
            "tag_bg": C_CYAN_DEEP,
            "tint": C_AQUA_SOFT,
            "photo": CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Melon Cheesecake _ ⌀18cm.jpg",
            "focus": (0.50, 0.46),
            "zoom": 1.26,
        },
        {
            "name": "Signature Banoffee",
            "meta": "Celebration Cake  •  ø20cm",
            "price": "400.000đ",
            "tag": "SIGNATURE",
            "tag_bg": C_PINK_DEEP,
            "tint": (255, 240, 248, 255),
            "photo": CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Signature Banoffee _ ⌀20cm.jpg",
            "focus": (0.50, 0.49),
            "zoom": 1.24,
        },
        {
            "name": "Banoffee Tux Cat",
            "meta": "Petite Cake  •  ø10cm",
            "price": "280.000đ",
            "tag": "PETITE",
            "tag_bg": C_BRASS_DARK,
            "tint": C_BUTTER,
            "photo": CATALOGUE_DIR / "BÁNH KEM NHỎ" / "Banoffee tux cat _ ⌀10cm.jpg",
            "focus": (0.50, 0.52),
            "zoom": 1.50,
        },
        {
            "name": "Mewi Cheesecake",
            "meta": "Petite Cake  •  ø12cm",
            "price": "300.000đ",
            "tag": "NEW IN",
            "tag_bg": C_CYAN_DEEP,
            "tint": (255, 240, 248, 255),
            "photo": CATALOGUE_DIR / "BÁNH KEM NHỎ" / "Mewi Cheesecake _ ⌀12cm.jpg",
            "focus": (0.50, 0.48),
            "zoom": 1.35,
        },
    ]

    cw, ch = 446, 444
    gap_x, gap_y = 28, 28
    gx0 = (W - (2 * cw + gap_x)) // 2
    gy0 = 262
    ph_h = 286
    pad = 14

    # Card white bases in Background
    cards_bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cmask = make_rounded_mask(cw, ch, 20)
    for idx, c in enumerate(cards):
        row, col = divmod(idx, 2)
        cx0 = gx0 + col * (cw + gap_x)
        cy0 = gy0 + row * (ch + gap_y)
        sh, sx, sy = make_soft_shadow(cw, ch, cmask, offset=(0, 10), blur=18)
        cards_bg.alpha_composite(sh, (cx0 + sx, cy0 + sy))
        panel = Image.new("RGBA", (cw, ch), C_WHITE)
        ImageDraw.Draw(panel).rectangle([0, 0, cw, ph_h + pad], fill=c["tint"])
        cards_bg.alpha_composite(apply_mask(panel, cmask), (cx0, cy0))
    art.add("Background", "2x2 Menu Card Surfaces", cards_bg)

    # Group 2: Photography
    pmask = make_rounded_mask(cw - 2 * pad, ph_h - pad, 14)
    for idx, c in enumerate(cards):
        row, col = divmod(idx, 2)
        cx0 = gx0 + col * (cw + gap_x)
        cy0 = gy0 + row * (ch + gap_y)
        img = cover_crop(c["photo"], cw - 2 * pad, ph_h - pad, focus=c["focus"], zoom=c["zoom"], studio_warm_lift=True)
        art.add("Photography", f"Cake {idx+1} {c['name']}", apply_mask(img, pmask), cx0 + pad, cy0 + pad)

    # Group 3: Frames_Ornament
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    orn.alpha_composite(draw_editorial_border(W, H, margin=34, inner_gap=0, color=C_BRASS, corner_stars=False), (0, 0))
    for idx in range(4):
        row, col = divmod(idx, 2)
        cx0 = gx0 + col * (cw + gap_x)
        cy0 = gy0 + row * (ch + gap_y)
        orn.alpha_composite(draw_arch_frame(cw, ch, top_radius=20, bottom_radius=20, border_color=C_BRASS, stroke=2), (cx0, cy0))
    # Footer bar frame
    fb_x, fb_y, fb_w, fb_h = gx0, 1206, 2 * cw + gap_x, 90
    fb_fill = Image.new("RGBA", (fb_w, fb_h), C_BLUSH)
    orn.alpha_composite(apply_mask(fb_fill, make_rounded_mask(fb_w, fb_h, 16)), (fb_x, fb_y))
    orn.alpha_composite(draw_arch_frame(fb_w, fb_h, top_radius=16, bottom_radius=16, border_color=C_BRASS, stroke=2), (fb_x, fb_y))
    art.add("Frames_Ornament", "Menu Grid Hairline Frames", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(156, color=C_PINK)
    art.add("Brand_Logo", "WISH Menu Logo", logo, (W - logo.width) // 2, 54)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (gx0, 74), "CAT CAKE MENU", "semibold", 16, C_COCOA, tracking=3.0)
    draw_text(tdr, (W - gx0, 74), "WISHESVN.STORE", "semibold", 16, C_BRASS_DARK, align="right", tracking=3.0)
    draw_text(tdr, (W / 2, 138), "Signature Cat Cakes", "display", 66, C_INK, align="center")
    draw_text(
        tdr,
        (W / 2, 218),
        "Bánh kem tạo hình thủ công  •  Ít đường, không hương liệu nhân tạo",
        "medium",
        20,
        C_CYAN_DEEP,
        align="center",
    )

    for idx, c in enumerate(cards):
        row, col = divmod(idx, 2)
        cx0 = gx0 + col * (cw + gap_x)
        cy0 = gy0 + row * (ch + gap_y)
        center_x = cx0 + cw / 2
        draw_text(tdr, (center_x, cy0 + ph_h + 18), c["name"], "bold", 26, C_INK, align="center")
        draw_text(tdr, (center_x, cy0 + ph_h + 56), c["meta"], "regular", 18, C_COCOA, align="center")
        draw_text(tdr, (center_x, cy0 + ph_h + 90), c["price"], "extrabold", 30, C_PINK_DEEP, align="center")

    # Footer delivery details (exact Website.docx)
    draw_text(
        tdr,
        (W / 2, fb_y + 18),
        "Đặt trước tối thiểu 2 ngày  •  Giao 12km từ WISH Gò Vấp (<10km: 30k | 10-12km: 50k)",
        "semibold",
        19,
        C_INK,
        align="center",
    )
    draw_text(
        tdr,
        (W / 2, fb_y + 52),
        "wishesvn.store   •   @wish.bake   •   Phan Huy Ích, Gò Vấp   •   08:00 – 21:00",
        "medium",
        18,
        C_PINK_DEEP,
        align="center",
    )
    art.add("Typography", "Cat Cake Menu Prices & Copy", typo)

    # Group 6: Badges
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for idx, c in enumerate(cards):
        row, col = divmod(idx, 2)
        cx0 = gx0 + col * (cw + gap_x)
        cy0 = gy0 + row * (ch + gap_y)
        draw_pill(
            badges,
            cx0 + pad + 14,
            cy0 + pad + 26,
            c["tag"],
            style="bold",
            size=14,
            bg_color=c["tag_bg"],
            text_color=C_WHITE,
            pad_x=16,
            pad_y=6,
            tracking=1.8,
            align_x="left",
        )
    art.add("Badges", "Product Status Badges", badges)
    return art


# ---------------------------------------------------------------------------
# 6. SOCIAL_03_Couture_Packaging_Unboxing_4x5 (1080 x 1350)
# Uses @pkg-atelier-v3's upgraded V3 packaging boards in public/assets/packaging/
# ---------------------------------------------------------------------------
def build_social_03() -> LayeredArtwork:
    W, H = 1080, 1350
    art = LayeredArtwork("SOCIAL_03_Couture_Packaging_Unboxing_4x5", W, H)

    # Resolve V3 packaging sources (prefer clean V3 sheets in public/assets/packaging/)
    pkg_l = PACKAGING_DIR / "packaging-size-l.png"
    pkg_m = PACKAGING_DIR / "packaging-size-m.png"
    pkg_sxs = PACKAGING_DIR / "packaging-size-s-xs.png"
    pkg_spoon = PACKAGING_DIR / "gift-star-spoon.png"

    # Group 1: Background
    art.add("Background", "Porcelain Ivory Cotton Paper", make_cotton_paper(W, H, seed=403))
    art.add(
        "Background",
        "Maison Star Trellis Watermark",
        draw_star_trellis_bg(W, H, spacing=110, star_r=8.5, color=(200, 160, 72, 22), line_color=(200, 160, 72, 12)),
    )

    # Card coordinates:
    # Hero Top Wide (Size L House Box): 920 x 430 (ratio 2.14, fits 2400x1350 = 1.78 cleanly inside padded card!)
    # Middle Row Duo (Size M + Size S/XS): two 448 x 308 cards
    # Bottom Wide Spotlight (Embossed Star Spoon): 920 x 216 horizontal editorial showcase + spec copy
    mx = 80
    top_rect = (mx, 242, 920, 424)
    mid_l_rect = (mx, 690, 448, 302)
    mid_r_rect = (mx + 472, 690, 448, 302)
    bot_rect = (mx, 1016, 920, 214)

    cards_bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for rx, ry, rw, rh in [top_rect, mid_l_rect, mid_r_rect, bot_rect]:
        m = make_rounded_mask(rw, rh, 18)
        sh, sx, sy = make_soft_shadow(rw, rh, m, offset=(0, 10), blur=18)
        cards_bg.alpha_composite(sh, (rx + sx, ry + sy))
        cards_bg.alpha_composite(apply_mask(Image.new("RGBA", (rw, rh), C_WHITE), m), (rx, ry))
    art.add("Background", "Packaging Showcase Card Bases", cards_bg)

    # Group 2: Photography (Surgical crops of @pkg-atelier-v3's 2400x1350 V3 Packaging Boards —
    # strips outer technical board headers/footers so the couture dielines & hero studio spoon shine!)
    # Top Hero: Size L Couture House Cake Box (Exterior + Blush Toile Interior + 3D View + Gold Seal)
    im_l = contain_fit(
        pkg_l,
        top_rect[2] - 20,
        top_rect[3] - 58,
        bg_color=C_IVORY,
        pad=4,
        crop_box=(76, 236, 2328, 1144),
    )
    art.add("Photography", "V3 Size L Couture House Box", apply_mask(im_l, make_rounded_mask(im_l.width, im_l.height, 12)), top_rect[0] + 10, top_rect[1] + 10)

    # Mid Left: Size M Pastry Tray & Couture Sleeve (Inner Buttercream Tray + Outer Lace Sleeve)
    im_m = contain_fit(
        pkg_m,
        mid_l_rect[2] - 16,
        mid_l_rect[3] - 54,
        bg_color=C_IVORY,
        pad=4,
        crop_box=(52, 238, 1732, 1104),
    )
    art.add("Photography", "V3 Size M Pastry Sleeve", apply_mask(im_m, make_rounded_mask(im_m.width, im_m.height, 12)), mid_l_rect[0] + 8, mid_l_rect[1] + 8)

    # Mid Right: Size S Petite Cube & Size XS Boutique Carry Bag (clean full dieline crop)
    im_s = contain_fit(
        pkg_sxs,
        mid_r_rect[2] - 16,
        mid_r_rect[3] - 54,
        bg_color=C_IVORY,
        pad=6,
        crop_box=(292, 174, 2258, 996),
    )
    art.add("Photography", "V3 Size S Cube & XS Bag", apply_mask(im_s, make_rounded_mask(im_s.width, im_s.height, 12)), mid_r_rect[0] + 8, mid_r_rect[1] + 8)

    # Bottom Left inside bot_rect: Macro Studio Hero of Embossed Chrome Star Spoon + Velvet Sleeve + Gold Seal
    sp_w, sp_h = 310, bot_rect[3] - 20
    im_sp = contain_fit(
        pkg_spoon,
        sp_w,
        sp_h,
        bg_color=(252, 246, 248, 255),
        pad=0,
        crop_box=(150, 256, 1500, 1126),
    )
    art.add("Photography", "V3 Embossed Star Spoon", apply_mask(im_sp, make_rounded_mask(sp_w, sp_h, 12)), bot_rect[0] + 10, bot_rect[1] + 10)

    # Group 3: Frames_Ornament
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    orn.alpha_composite(draw_editorial_border(W, H, margin=34, inner_gap=0, color=C_BRASS, corner_stars=True), (0, 0))
    for rx, ry, rw, rh in [top_rect, mid_l_rect, mid_r_rect, bot_rect]:
        orn.alpha_composite(draw_arch_frame(rw, rh, top_radius=18, bottom_radius=18, border_color=C_BRASS, stroke=2), (rx, ry))
    art.add("Frames_Ornament", "Packaging Board Brass Frames", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(156, color=C_PINK)
    art.add("Brand_Logo", "WISH Packaging Header Logo", logo, (W - logo.width) // 2, 52)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (mx, 72), "MAISON UNBOXING", "semibold", 16, C_COCOA, tracking=3.0)
    draw_text(tdr, (W - mx, 72), "V3 COUTURE SYSTEM", "semibold", 16, C_BRASS_DARK, align="right", tracking=2.8)
    draw_text(tdr, (W / 2, 134), "Couture Maison Packaging", "display", 62, C_INK, align="center")
    draw_text(
        tdr,
        (W / 2, 206),
        "Hệ thống bao bì thủ công  •  Porcelain Ivory, Blush Pearl & Champagne Foil",
        "medium",
        19,
        C_CYAN_DEEP,
        align="center",
    )

    # Panel Captions (aligned neatly beside inline size pills — zero overlap over packaging artwork!)
    draw_text(tdr, (top_rect[0] + 152, top_rect[1] + top_rect[3] - 36), "COUTURE HOUSE CAKE BOX (24x24x18 cm)", "bold", 17, C_INK, tracking=1.0)
    draw_text(tdr, (top_rect[0] + top_rect[2] - 20, top_rect[1] + top_rect[3] - 35), "Frosted PET Arch Window", "medium", 16, C_PINK_DEEP, align="right")

    draw_text(tdr, (mid_l_rect[0] + 114, mid_l_rect[1] + mid_l_rect[3] - 36), "PASTRY TRAY & SLEEVE", "bold", 16, C_INK, tracking=0.9)
    draw_text(tdr, (mid_r_rect[0] + 144, mid_r_rect[1] + mid_r_rect[3] - 36), "CUBE & GIFT BAG", "bold", 16, C_INK, tracking=0.9)

    # Bottom Right Spoon Editorial Spec Block
    sx_txt = bot_rect[0] + sp_w + 34
    draw_text(tdr, (sx_txt, bot_rect[1] + 26), "KEEPSAKE GIFT", "bold", 15, C_BRASS_DARK, tracking=3.0)
    draw_text(tdr, (sx_txt, bot_rect[1] + 54), "Embossed Star Spoon", "display", 42, C_INK)
    draw_wrapped(
        tdr,
        sx_txt,
        bot_rect[1] + 114,
        "Thìa thép không gỉ dập nổi biểu tượng ngôi sao WISH, kèm túi nhung hồng pastel & tem niêm phong ánh kim.",
        "regular",
        18,
        C_COCOA,
        max_width=bot_rect[2] - sp_w - 62,
        line_gap=8,
    )

    # Footer
    draw_text(
        tdr,
        (W / 2, 1264),
        "Handcrafted Fresh Daily  •  Best Enjoyed Within 48 Hours  •  Keep Chilled 2°C – 6°C",
        "semibold",
        17,
        C_COCOA,
        align="center",
    )
    draw_text(
        tdr,
        (W / 2, 1296),
        "wishesvn.store   •   @wish.bake   •   Phan Huy Ích, Gò Vấp, Saigon",
        "bold",
        18,
        C_PINK_DEEP,
        align="center",
    )
    art.add("Typography", "Couture Packaging Copy", typo)

    # Group 6: Badges (inline on caption bars so 100% of V3 dieline art stays completely unobstructed!)
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pill(badges, top_rect[0] + 18, top_rect[1] + top_rect[3] - 28, "SIZE L", style="bold", size=14, bg_color=C_PINK_DEEP, text_color=C_WHITE, pad_x=22, pad_y=6, tracking=1.8, align_x="left")
    draw_pill(badges, mid_l_rect[0] + 16, mid_l_rect[1] + mid_l_rect[3] - 28, "SIZE M", style="bold", size=13, bg_color=C_CYAN_DEEP, text_color=C_WHITE, pad_x=16, pad_y=6, tracking=1.6, align_x="left")
    draw_pill(badges, mid_r_rect[0] + 16, mid_r_rect[1] + mid_r_rect[3] - 28, "SIZE S / XS", style="bold", size=13, bg_color=C_BRASS_DARK, text_color=C_WHITE, pad_x=14, pad_y=6, tracking=1.4, align_x="left")
    art.add("Badges", "Packaging Size Badges", badges)
    return art


# ---------------------------------------------------------------------------
# 7. SOCIAL_04_WishClub_Loyalty_1x1 (1200 x 1200)
# Exact Website.docx Loyalty Tiers: 10.000đ = 1 Point | Ode to Wish vs Wish-Chu
# ---------------------------------------------------------------------------
def build_social_04() -> LayeredArtwork:
    W, H = 1200, 1200
    art = LayeredArtwork("SOCIAL_04_WishClub_Loyalty_1x1", W, H)

    # Group 1: Background
    art.add("Background", "Porcelain Ivory Cotton Paper", make_cotton_paper(W, H, seed=404))
    art.add(
        "Background",
        "Maison Star Trellis Watermark",
        draw_star_trellis_bg(W, H, spacing=124, star_r=9.5, color=(200, 160, 72, 24), line_color=(200, 160, 72, 13)),
    )

    # Two Side-by-Side Membership Tier Cards
    cw, ch = 504, 628
    gap = 36
    x_l = (W - (2 * cw + gap)) // 2
    x_r = x_l + cw + gap
    cy0 = 374

    cards_bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cmask = make_rounded_mask(cw, ch, 24)
    # Left Card: Ode to Wish (Whisper Aqua header + Pure White body)
    sh_l, slx, sly = make_soft_shadow(cw, ch, cmask, offset=(0, 12), blur=20)
    cards_bg.alpha_composite(sh_l, (x_l + slx, cy0 + sly))
    p_l = Image.new("RGBA", (cw, ch), C_WHITE)
    ImageDraw.Draw(p_l).rectangle([0, 0, cw, 186], fill=C_AQUA)
    ImageDraw.Draw(p_l).rounded_rectangle([28, 212, cw - 28, 344], radius=16, fill=C_AQUA_SOFT)
    cards_bg.alpha_composite(apply_mask(p_l, cmask), (x_l, cy0))

    # Right Card: Wish-Chu VIP (Blush Pearl header + Warm Ivory body)
    sh_r, srx, sry = make_soft_shadow(cw, ch, cmask, offset=(0, 12), blur=20)
    cards_bg.alpha_composite(sh_r, (x_r + srx, cy0 + sry))
    p_r = Image.new("RGBA", (cw, ch), C_CREAM)
    ImageDraw.Draw(p_r).rectangle([0, 0, cw, 186], fill=C_BLUSH)
    ImageDraw.Draw(p_r).rounded_rectangle([28, 212, cw - 28, 344], radius=16, fill=(255, 242, 249, 255))
    cards_bg.alpha_composite(apply_mask(p_r, cmask), (x_r, cy0))
    art.add("Background", "Membership Tier Card Surfaces", cards_bg)

    # Group 2: Photography (Subtle circular lifestyle vignette in bottom footer strip for human warmth!)
    vig_d = 92
    vig_img = cover_crop(CAMPAIGN_DIR / "W0625.jpg", vig_d, vig_d, focus=(0.45, 0.42), zoom=1.32)
    art.add("Photography", "Wish Club Member Vignette W0625", apply_mask(vig_img, make_circle_mask(vig_d)), x_l + 18, 1034)

    # Group 3: Frames_Ornament
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    orn.alpha_composite(draw_editorial_border(W, H, margin=34, inner_gap=10, color=C_BRASS, corner_stars=True), (0, 0))
    orn.alpha_composite(draw_arch_frame(cw, ch, top_radius=24, bottom_radius=24, border_color=C_CYAN_DEEP, stroke=3), (x_l, cy0))
    orn.alpha_composite(draw_arch_frame(cw, ch, top_radius=24, bottom_radius=24, border_color=C_BRASS, stroke=4, double_inset=8), (x_r, cy0))
    odr = ImageDraw.Draw(orn)
    # Header dividers inside cards
    odr.line([(x_l + 28, cy0 + 186), (x_l + cw - 28, cy0 + 186)], fill=(0, 114, 132, 90), width=2)
    odr.line([(x_r + 28, cy0 + 186), (x_r + cw - 28, cy0 + 186)], fill=(200, 160, 72, 140), width=2)
    # Circular gold ring around bottom vignette
    odr.ellipse([x_l + 15, 1031, x_l + 18 + vig_d + 3, 1034 + vig_d + 3], outline=C_BRASS, width=3)
    # Bottom info card frame
    odr.rounded_rectangle([x_l, 1020, x_r + cw, 1140], radius=20, outline=C_BRASS, width=2)
    art.add("Frames_Ornament", "Loyalty Cards & Brass Frames", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(170, color=C_PINK)
    art.add("Brand_Logo", "WISH Club Wordmark", logo, (W - logo.width) // 2, 56)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W / 2, 144), "Wish Club", "display", 82, C_INK, align="center")
    draw_text(
        tdr,
        (W / 2, 232),
        "Chương trình Khách Hàng Thân Thiết  •  Tích điểm & Đổi quà WISH",
        "medium",
        21,
        C_COCOA,
        align="center",
    )

    # Left Card: Ode to Wish
    lcx = x_l + cw / 2
    draw_text(tdr, (lcx, cy0 + 58), "Ode to Wish", "display", 56, C_CYAN_DEEP, align="center")
    draw_text(tdr, (lcx, cy0 + 132), "Tích lũy dưới 2.000.000đ hoặc 200 điểm", "semibold", 18, C_INK, align="center")
    draw_text(tdr, (lcx, cy0 + 228), "10% OFF", "extrabold", 52, C_CYAN_DEEP, align="center")
    draw_text(tdr, (lcx, cy0 + 294), "Tặng ngay cho hóa đơn đầu tiên", "semibold", 19, C_INK, align="center")

    ode_perks = [
        "Nhận voucher sinh nhật 50.000đ",
        "Tích điểm mọi hóa đơn bánh kem & bánh ngọt",
        "Đăng ký tự động bằng số điện thoại chính chủ",
        "Dùng điểm tích lũy nâng hạng hoặc đổi quà",
    ]
    py_l = cy0 + 368
    for perk in ode_perks:
        tdr.polygon(draw_star4_poly(x_l + 40, py_l + 11, 8, 2.5), fill=C_CYAN_DEEP)
        end_y = draw_wrapped(tdr, x_l + 58, py_l, perk, "medium", 19, C_INK, max_width=cw - 86, line_gap=6)
        py_l = end_y + 22

    # Right Card: Wish-Chu
    rcx = x_r + cw / 2
    draw_text(tdr, (rcx, cy0 + 58), "Wish-Chu", "display", 56, C_PINK_DEEP, align="center")
    draw_text(tdr, (rcx, cy0 + 132), "Tích lũy từ 5.000.000đ hoặc 400 điểm", "semibold", 18, C_INK, align="center")
    draw_text(tdr, (rcx, cy0 + 228), "25% OFF", "extrabold", 52, C_PINK_DEEP, align="center")
    draw_text(tdr, (rcx, cy0 + 294), "Quà lên hạng 1 hóa đơn (tối đa 100.000đ)", "semibold", 18, C_INK, align="center")

    chu_perks = [
        "Nhận voucher sinh nhật 100.000đ",
        "Tích điểm mọi hóa đơn bánh kem & bánh ngọt",
        "Ưu tiên nhận tin bánh mới & ưu đãi độc quyền",
        "Quy đổi điểm nhận merchandise từ WISH",
    ]
    py_r = cy0 + 368
    for perk in chu_perks:
        tdr.polygon(draw_star4_poly(x_r + 40, py_r + 11, 8, 2.5), fill=C_PINK_DEEP)
        end_y = draw_wrapped(tdr, x_r + 58, py_r, perk, "medium", 19, C_INK, max_width=cw - 86, line_gap=6)
        py_r = end_y + 22

    # Bottom Registration Strip
    bx_t = x_l + 130
    draw_text(tdr, (bx_t, 1038), "CÁCH ĐĂNG KÝ WISH CLUB", "bold", 16, C_PINK_DEEP, tracking=2.6)
    draw_text(tdr, (bx_t, 1066), "Tự động kích hoạt bằng số điện thoại ngay hóa đơn đầu tiên tại cửa hàng hoặc online.", "medium", 18, C_INK)
    draw_text(tdr, (bx_t, 1098), "wishesvn.store   •   @wish.bake   •   Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh", "semibold", 18, C_CYAN_DEEP)
    art.add("Typography", "Wish Club Tiers & Benefits", typo)

    # Group 6: Badges (Central 10.000đ = 1 Point Banner + Tier Badges)
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pill(
        badges,
        W / 2,
        308,
        "10.000đ  =  1 POINT   •   ĐỔI QUÀ & NÂNG HẠNG",
        style="bold",
        size=21,
        bg_color=C_INK,
        text_color=C_BUTTER,
        border_color=C_BRASS,
        pad_x=40,
        pad_y=14,
        tracking=2.2,
    )
    draw_pill(badges, lcx, cy0 + 24, "TIER 01  •  WELCOME", style="bold", size=14, bg_color=C_CYAN_DEEP, text_color=C_WHITE, pad_x=22, pad_y=7, tracking=2.0)
    draw_pill(badges, rcx, cy0 + 24, "TIER 02  •  VIP MEMBER", style="bold", size=14, bg_color=C_PINK_DEEP, text_color=C_WHITE, pad_x=22, pad_y=7, tracking=2.0)
    art.add("Badges", "Points Rate Banner & Tier Pills", badges)
    return art


# ---------------------------------------------------------------------------
# 8. SOCIAL_05_GoVap_Boutique_Invite_4x5 (1080 x 1350)
# Framed cleanly around blender-wish-store/renders/01_hero_3quarter_exterior.png
# Modular so re-running after V3 3D Store renders immediately updates it!
# ---------------------------------------------------------------------------
def build_social_05() -> LayeredArtwork:
    W, H = 1080, 1350
    art = LayeredArtwork("SOCIAL_05_GoVap_Boutique_Invite_4x5", W, H)

    render_path = STORE_RENDERS_DIR / "01_hero_3quarter_exterior.png"

    # Group 1: Background
    art.add("Background", "Porcelain Ivory Cotton Paper", make_cotton_paper(W, H, seed=405))
    # Soft Blush top architectural frieze band
    frieze = draw_pinstripe_band(W, H, (0, 0, W, 38), C_BLUSH_DEEP, stripe_w=18, gap_w=18, orientation="vertical")
    art.add("Background", "Awning Stripe Top Frieze", frieze)

    # Group 2: Photography — 3D Flagship Boutique Render (1920x1280 = 1.50 -> exact 936x624 = 1.50!)
    rx, ry, rw, rh = 72, 316, 936, 624
    r_img = cover_crop(render_path, rw, rh, focus=(0.50, 0.50), zoom=1.00)
    r_mask = make_rounded_mask(rw, rh, 20)
    sh, sx, sy = make_soft_shadow(rw, rh, r_mask, offset=(0, 14), blur=22)
    art.add("Photography", "Shadow 3D Boutique Render", sh, rx + sx, ry + sy)
    art.add("Photography", "3D Flagship Boutique Exterior", apply_mask(r_img, r_mask), rx, ry)

    # Group 3: Frames_Ornament
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    orn.alpha_composite(draw_editorial_border(W, H, margin=36, inner_gap=0, color=C_BRASS, corner_stars=False), (0, 0))
    orn.alpha_composite(draw_arch_frame(rw + 16, rh + 16, top_radius=24, bottom_radius=24, border_color=C_BRASS, stroke=3), (rx - 8, ry - 8))

    # Boutique Invitation Architectural Info Card (y=978..1234)
    bx, by, bw, bh = 72, 978, 936, 248
    card_fill = Image.new("RGBA", (bw, bh), C_CREAM)
    orn.alpha_composite(apply_mask(card_fill, make_rounded_mask(bw, bh, 20)), (bx, by))
    orn.alpha_composite(draw_arch_frame(bw, bh, top_radius=20, bottom_radius=20, border_color=C_BRASS, stroke=3, double_inset=8), (bx, by))
    odr = ImageDraw.Draw(orn)
    # Center vertical brass rule splitting Address & Hours
    odr.line([(W // 2, by + 30), (W // 2, by + bh - 30)], fill=C_BRASS, width=2)
    # Clean vector Location Pin & Clock icons
    orn.alpha_composite(draw_pin_icon(34, C_PINK_DEEP), (bx + 44, by + 40))
    orn.alpha_composite(draw_clock_icon(34, C_CYAN_DEEP), (W // 2 + 44, by + 40))
    art.add("Frames_Ornament", "Architectural Mat & Invite Card", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(188, color=C_PINK)
    art.add("Brand_Logo", "WISH Flagship Logo", logo, (W - logo.width) // 2, 92)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W / 2, 58), "FLAGSHIP BOUTIQUE REVEAL  •  SAIGON", "semibold", 17, C_CYAN_DEEP, align="center", tracking=3.8)
    draw_text(tdr, (W / 2, 194), "Visit Our Go Vap Boutique", "display", 62, C_INK, align="center")
    draw_text(tdr, (W / 2, 266), "Góc tiệm bánh thủ công Parisian-Seoul Sweetcore giữa lòng Gò Vấp", "medium_italic", 21, C_COCOA, align="center")

    # Left Column: Location
    draw_text(tdr, (bx + 88, by + 48), "BOUTIQUE ADDRESS", "bold", 16, C_PINK_DEEP, tracking=2.8)
    draw_text(tdr, (bx + 44, by + 98), "Phan Huy Ích, Gò Vấp", "bold", 28, C_INK)
    draw_text(tdr, (bx + 44, by + 138), "TP. Hồ Chí Minh, Việt Nam", "medium", 21, C_COCOA)
    draw_text(tdr, (bx + 44, by + 184), "Giao bánh tươi bán kính 12km", "semibold", 18, C_CYAN_DEEP)

    # Right Column: Hours
    draw_text(tdr, (W // 2 + 88, by + 48), "OPENING HOURS", "bold", 16, C_CYAN_DEEP, tracking=2.8)
    draw_text(tdr, (W // 2 + 44, by + 96), "08:00 – 21:00", "extrabold", 34, C_INK)
    draw_text(tdr, (W // 2 + 44, by + 142), "Mở cửa tất cả các ngày trong tuần", "medium", 20, C_COCOA)
    draw_text(tdr, (W // 2 + 44, by + 184), "Dine-in  •  Takeaway  •  Pre-order", "semibold", 18, C_PINK_DEEP)

    # Footer
    draw_text(tdr, (W / 2, 1264), "wishesvn.store   •   @wish.bake   •   wishbake@gmail.com", "bold", 20, C_INK, align="center")
    art.add("Typography", "Boutique Invite Typography", typo)

    # Group 6: Badges
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pill(
        badges,
        rx + 22,
        ry + 34,
        "FLAGSHIP EXTERIOR  •  EST. 2026",
        style="bold",
        size=14,
        bg_color=(250, 245, 240, 236),
        text_color=C_INK,
        border_color=C_BRASS,
        pad_x=18,
        pad_y=7,
        tracking=2.0,
        align_x="left",
    )
    draw_pill(
        badges,
        rx + rw - 22,
        ry + rh - 34,
        "OPEN DAILY 08:00 – 21:00",
        style="bold",
        size=14,
        bg_color=C_PINK_DEEP,
        text_color=C_WHITE,
        pad_x=18,
        pad_y=7,
        tracking=1.8,
        align_x="right",
    )
    art.add("Badges", "Boutique Reveal Badges", badges)
    return art


# ---------------------------------------------------------------------------
# 9. SOCIAL_06_Story_DailyBakes_9x16 (1080 x 1920)
# Instagram Story Vertical — Fresh Morning Bakes (55k / 45k / 120k)
# Respects IG Story top (140px) & bottom (160px) safe zones!
# ---------------------------------------------------------------------------
def build_social_06() -> LayeredArtwork:
    W, H = 1080, 1920
    art = LayeredArtwork("SOCIAL_06_Story_DailyBakes_9x16", W, H)

    # Group 1: Background
    art.add("Background", "Porcelain Ivory Cotton Paper", make_cotton_paper(W, H, seed=406))
    art.add(
        "Background",
        "Left Blush Stripe Trim",
        draw_pinstripe_band(W, H, (0, 0, 22, H), C_BLUSH_DEEP, stripe_w=7, gap_w=7, orientation="vertical"),
    )
    art.add(
        "Background",
        "Right Aqua Stripe Trim",
        draw_pinstripe_band(W, H, (W - 22, 0, W, H), C_AQUA, stripe_w=7, gap_w=7, orientation="vertical"),
    )

    items = [
        {
            "idx": "01",
            "title": "Cinnamon Roll",
            "price_short": "55k",
            "price_full": "55.000đ / chiếc",
            "tag": "WARM BAKE",
            "tag_bg": C_BRASS_DARK,
            "tint": C_BUTTER,
            "desc": "Bánh cuộn quế mềm xốp, nhân kem cacao–quế thơm ấm, phủ lớp glaze đường mịn.",
            "photo": CATALOGUE_DIR / "BÁNH NƯỚNG" / "Cinnamon Roll.jpg",
            "focus": (0.50, 0.50),
            "zoom": 1.95,
            "photo_left": True,
        },
        {
            "idx": "02",
            "title": "Signature Tart",
            "price_short": "45k",
            "price_full": "45.000đ  •  Combo 3: 120k",
            "tag": "3 FLAVORS",
            "tag_bg": C_CYAN_DEEP,
            "tint": C_AQUA_SOFT,
            "desc": "Vỏ puff pastry giòn xốp ít đường. Đủ 3 vị: Trứng sữa Ube, Kem trứng & Socola.",
            "photo": CATALOGUE_DIR / "BÁNH NƯỚNG" / "Tart.jpg",
            "focus": (0.49, 0.55),
            "zoom": 1.24,
            "photo_left": False,
        },
        {
            "idx": "03",
            "title": "Wishes Cookie",
            "price_short": "120k",
            "price_full": "120.000đ / hộp 6 mẫu (Lẻ 25k)",
            "tag": "BOX OF 6",
            "tag_bg": C_PINK_DEEP,
            "tint": (255, 240, 248, 255),
            "desc": "Bánh quy bơ thủ công ngoài giòn trong dẻo mềm với 6 mẫu tạo hình độc quyền.",
            "photo": CATALOGUE_DIR / "BÁNH NƯỚNG" / "Wishes Cookie.jpg",
            "focus": (0.51, 0.47),
            "zoom": 1.44,
            "photo_left": True,
        },
    ]

    cw, ch = 924, 340
    cx0 = (W - cw) // 2
    y_start = 488
    y_gap = 38
    pw, ph = 338, 304
    ppad = 18

    # Card white bases in Background
    cards_bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cmask = make_rounded_mask(cw, ch, 24)
    for i, it in enumerate(items):
        cy0 = y_start + i * (ch + y_gap)
        sh, sx, sy = make_soft_shadow(cw, ch, cmask, offset=(0, 12), blur=20)
        cards_bg.alpha_composite(sh, (cx0 + sx, cy0 + sy))
        panel = Image.new("RGBA", (cw, ch), C_WHITE)
        if it["photo_left"]:
            ImageDraw.Draw(panel).rectangle([0, 0, pw + ppad * 2, ch], fill=it["tint"])
        else:
            ImageDraw.Draw(panel).rectangle([cw - pw - ppad * 2, 0, cw, ch], fill=it["tint"])
        cards_bg.alpha_composite(apply_mask(panel, cmask), (cx0, cy0))
    art.add("Background", "Daily Bakes Story Card Bases", cards_bg)

    # Group 2: Photography
    pmask = make_rounded_mask(pw, ph, 16)
    for i, it in enumerate(items):
        cy0 = y_start + i * (ch + y_gap)
        px = (cx0 + ppad) if it["photo_left"] else (cx0 + cw - ppad - pw)
        py = cy0 + ppad
        img = cover_crop(it["photo"], pw, ph, focus=it["focus"], zoom=it["zoom"], studio_warm_lift=True)
        art.add("Photography", f"Daily Bake {it['idx']} {it['title']}", apply_mask(img, pmask), px, py)

    # Group 3: Frames_Ornament
    orn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    orn.alpha_composite(draw_editorial_border(W, H, margin=36, inner_gap=0, color=C_BRASS, corner_stars=True), (0, 0))
    for i in range(3):
        cy0 = y_start + i * (ch + y_gap)
        orn.alpha_composite(draw_arch_frame(cw, ch, top_radius=24, bottom_radius=24, border_color=C_BRASS, stroke=3), (cx0, cy0))
    div = draw_ornament_divider(520, color=C_BRASS, star_r=9)
    orn.alpha_composite(div, ((W - div.width) // 2, 438))
    art.add("Frames_Ornament", "Story Brass Frames & Dividers", orn)

    # Group 4: Brand_Logo
    logo = get_wish_logo(224, color=C_PINK)
    art.add("Brand_Logo", "WISH Story Wordmark", logo, (W - logo.width) // 2, 204)

    # Group 5: Typography
    typo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tdr = ImageDraw.Draw(typo)
    draw_text(tdr, (W / 2, 326), "Fresh Morning Bakes", "display", 74, C_INK, align="center")
    draw_text(
        tdr,
        (W / 2, 404),
        "Nướng mới mỗi sáng  •  Ít đường, không chất bảo quản",
        "medium",
        22,
        C_COCOA,
        align="center",
    )

    for i, it in enumerate(items):
        cy0 = y_start + i * (ch + y_gap)
        tx = (cx0 + pw + ppad * 2 + 32) if it["photo_left"] else (cx0 + 36)
        tw_avail = cw - pw - ppad * 2 - 64
        draw_text(tdr, (tx, cy0 + 28), f"{it['idx']}  •  DAILY BAKE", "bold", 16, C_BRASS_DARK, tracking=2.6)
        draw_text(tdr, (tx, cy0 + 58), it["title"], "display", 52, C_INK)
        draw_wrapped(tdr, tx, cy0 + 132, it["desc"], "regular", 20, C_COCOA, max_width=tw_avail, line_gap=7)
        # Price lockup cleanly anchored near bottom of card with dynamic optical gap
        p_box = draw_text(tdr, (tx, cy0 + 252), it["price_short"], "extrabold", 46, C_PINK_DEEP)
        draw_text(tdr, (p_box[2] + 22, cy0 + 270), it["price_full"], "semibold", 19, C_INK)

    # Story Bottom Safe-Zone Footer
    draw_text(
        tdr,
        (W / 2, 1784),
        "Phan Huy Ích, Gò Vấp  •  08:00 – 21:00 Daily  •  @wish.bake",
        "semibold",
        21,
        C_COCOA,
        align="center",
    )
    art.add("Typography", "Story Daily Bakes Menu Copy", typo)

    # Group 6: Badges (Top Freshness Pill + Card Badges + Bottom Story Link Pill)
    badges = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pill(
        badges,
        W / 2,
        162,
        "BAKED FRESH EVERY MORNING  •  08:00 AM",
        style="bold",
        size=17,
        bg_color=C_AQUA,
        text_color=C_CYAN_DEEP,
        border_color=C_BRASS,
        pad_x=28,
        pad_y=10,
        tracking=2.2,
    )
    for i, it in enumerate(items):
        cy0 = y_start + i * (ch + y_gap)
        px = (cx0 + ppad) if it["photo_left"] else (cx0 + cw - ppad - pw)
        draw_pill(
            badges,
            px + 14,
            cy0 + ppad + 26,
            it["tag"],
            style="bold",
            size=14,
            bg_color=it["tag_bg"],
            text_color=C_WHITE,
            pad_x=16,
            pad_y=6,
            tracking=1.8,
            align_x="left",
        )
    # Instagram Story CTA Link Pill (above bottom IG reply bar safe zone)
    draw_pill(
        badges,
        W / 2,
        1710,
        "ORDER FRESH NOW  •  WISHESVN.STORE",
        style="bold",
        size=24,
        bg_color=C_PINK_DEEP,
        text_color=C_WHITE,
        border_color=C_BRASS,
        pad_x=48,
        pad_y=18,
        tracking=2.4,
    )
    art.add("Badges", "Story Pills & Link Sticker CTA", badges)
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
