"""
WISH Pastry 3D Storefront & Packaging Showcase — V3 Couture Packaging UV Texture Sync.

Exports 4 ultra-crisp 1024x1024 UV-aligned textures directly into `blender-wish-store/textures/`,
completely replacing the rejected legacy neon/winged-heart packaging artwork with our
Haute Pâtisserie Sweetcore Maison V3 identity:
  1. `box_house_pink_tex.png`      (1024x1024) — Size L Couture House Cake Box (Blush/Aqua pinstripe & rose lace)
  2. `box_house_blue_tex.png`      (1024x1024) — Size S Couture Aqua Edition Box (NO winged heart! Pastel gingham & gold oval crest)
  3. `packaging_couture_m_tex.png` (1024x1024) — Size M Signature Pastry Sleeve & Buttercream Trim
  4. `packaging_bag_xs_tex.png`    (1024x1024) — Size XS Standing Boutique Carry Bag (Aqua pinstripe, Blush scalloped cuff, Brass grommets & frosted arch/star medallion)

Idempotent entry point:
    from packaging_textures_v3 import generate_v3_packaging_textures
    generate_v3_packaging_textures()

CLI:
    python blender-wish-store/scripts/packaging_textures_v3.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw

THIS_DIR = Path(__file__).resolve().parent
STORE_ROOT = THIS_DIR.parent
PROJECT_ROOT = STORE_ROOT.parent
TEX_DIR = STORE_ROOT / "textures"
PKG_ATELIER_DIR = PROJECT_ROOT / "capstone-submission" / "packaging"

for _p in (THIS_DIR, PKG_ATELIER_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from pkg_atelier_core import (  # noqa: E402
    COPY_ADDRESS,
    COPY_FRESHNESS,
    COPY_SLOGAN,
    COPY_STORAGE,
    COPY_WEB,
    PALETTE,
    draw_frosted_arch_window,
    draw_gingham_panel,
    draw_maison_toile_panel,
    draw_pinstripe_panel,
    draw_scalloped_lace,
    draw_sparkle4,
    draw_star5,
    draw_text_centered,
    draw_text_left,
    font_display,
    font_epilogue,
    hex_rgb,
    load_wish_logo_rgba,
    make_paper_canvas,
    render_brand_vector,
    render_wish_logo_foil,
)

TEX_SIZE = 1024


def make_v3_box_house_pink_tex() -> Image.Image:
    """
    `box_house_pink_tex.png` (1024x1024):
    V3 Couture Size L House Cake Box front/wall wrap matching `packaging-size-l.png`.
    Warm Alabaster & Whisper Aqua refined fine pinstripes, Deep Couture Rose scalloped
    lace gable frieze with Champagne Gold foil `WISH` logo, frosted arch emblem,
    clean ivory slogan cartouche, and delicate Blush Pearl bottom molding.
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, PALETTE["white"], grain_amp=1.4, linen_amp=0.6, seed=901)

    # Crisp snow-white cotton card with sky-aqua pinstripes (W0518.jpg & 70% PDF Size L DNA!)
    draw_pinstripe_panel(
        im,
        (0, 0, W, H),
        PALETTE["white"],
        hex_rgb("#9BF3FF"),
        stripe_w=32,
        orientation="vertical",
        hairline_col=hex_rgb("#C9F9FF"),
        paper_seed=902,
    )

    d = ImageDraw.Draw(im)

    # Top Signature Hot Pink scalloped cornice eaves (y = 0 .. 178)
    top_h = 178
    d.rectangle([0, 0, W, top_h], fill=(*PALETTE["magenta"], 255))
    d.line([(0, 20), (W, 20)], fill=(*PALETTE["white"], 220), width=3)
    draw_scalloped_lace(
        im,
        0,
        W,
        top_h,
        count=12,
        fill=PALETTE["magenta"],
        outline=PALETTE["white"],
        dot_fill=PALETTE["white"],
        direction="down",
        depth_ratio=0.45,
        outline_w=4,
    )

    # Crisp Snow-White Embossed WISH logo centered on pink cornice eaves
    raw_logo = load_wish_logo_rgba(recolor=PALETTE["white"])
    lh = 104
    lw = max(2, int(round(raw_logo.width * (lh / raw_logo.height))))
    logo_top = raw_logo.resize((lw, lh), Image.Resampling.LANCZOS)
    im.alpha_composite(logo_top, ((W - logo_top.width) // 2, 34))

    # Clean minimal gable front around arched window (authentic W0518.jpg luxury restraint)
    draw_frosted_arch_window(
        im,
        W / 2.0,
        516,
        304,
        308,
        frame_col=PALETTE["magenta"],
        gold_trim=False,
        with_star_accent=True,
        sill_col=PALETTE["white"],
    )

    # Delicate butter-yellow starlight sparkles flanking the arch
    for sx, sy, sr in ((176, 456, 20), (192, 608, 12), (W - 176, 456, 20), (W - 192, 608, 12)):
        draw_sparkle4(d, sx, sy, sr, (*PALETTE["buttercream"], 255))
        draw_sparkle4(d, sx, sy, sr * 0.42, (*PALETTE["magenta"], 255))

    # Clean White Cotton Slogan Ribbon Band (uncluttered, crisp magenta type)
    c_y0, c_y1 = 776, 884
    d.rounded_rectangle(
        [92, c_y0, W - 92, c_y1],
        radius=50,
        fill=(*PALETTE["white"], 252),
        outline=(*PALETTE["blush_mid"], 245),
        width=3,
    )
    draw_text_centered(d, W / 2.0, (c_y0 + c_y1) / 2.0, COPY_SLOGAN, font_display(70), PALETTE["magenta"])

    # Clean Soft Pink Base Rim (y = 936 .. 1024)
    d.rectangle([0, 936, W, H], fill=(*PALETTE["blush"], 255))
    d.line([(0, 936), (W, 936)], fill=(*PALETTE["blush_mid"], 220), width=3)
    draw_text_centered(
        d,
        W / 2.0,
        980,
        f"{COPY_ADDRESS}   •   {COPY_WEB}",
        font_epilogue(18, "Bold"),
        PALETTE["espresso"],
        tracking=1.2,
    )

    return im.convert("RGB")


def make_v3_box_house_blue_tex() -> Image.Image:
    """
    `box_house_blue_tex.png` (1024x1024):
    V4 Size S Petite Cake Box skin aligned with 70% PDF + W0518.jpg:
    Crisp pure white + sky-aqua (#B5F7FF) pastel gingham, whisper blush scalloped eaves,
    clean white arched shield with hot-pink (#FF2E9B) WISH script mark, and butter-yellow base trim.
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, PALETTE["white"], grain_amp=1.3, linen_amp=0.5, seed=911)

    draw_gingham_panel(im, (0, 0, W, H), PALETTE["white"], hex_rgb("#BFF6FF"), cell=36, paper_seed=912)
    d = ImageDraw.Draw(im)

    # Top Whisper Blush Scalloped Lace Cornice (clean soft contrast, zero muddy gold boxes)
    top_h = 136
    d.rectangle([0, 0, W, top_h], fill=(*PALETTE["blush"], 255))
    draw_scalloped_lace(
        im,
        0,
        W,
        top_h,
        count=14,
        fill=PALETTE["blush"],
        outline=PALETTE["blush_mid"],
        dot_fill=PALETTE["white"],
        direction="down",
        depth_ratio=0.42,
        outline_w=3,
    )
    draw_text_centered(
        d,
        W / 2.0,
        70,
        "WISH PASTRY  •  PETITE EDITION",
        font_epilogue(22, "ExtraBold"),
        PALETTE["magenta"],
        tracking=2.8,
    )

    # Crisp Snow-White Arched Crest (clean hairline, zero clutter)
    cx = W / 2.0
    aw, ah = 576, 540
    ax0, ay0 = int(cx - aw / 2), 232
    ax1, ay1 = ax0 + aw, ay0 + ah
    r = aw // 2

    d.pieslice([ax0 - 5, ay0 - 5, ax1 + 5, ay0 + aw + 5], 180, 360, fill=(*PALETTE["blush_mid"], 255))
    d.rectangle([ax0 - 5, ay0 + r, ax1 + 5, ay1 + 5], fill=(*PALETTE["blush_mid"], 255))
    d.pieslice([ax0, ay0, ax1, ay0 + aw], 180, 360, fill=(*PALETTE["white"], 255))
    d.rectangle([ax0, ay0 + r, ax1, ay1], fill=(*PALETTE["white"], 255))

    draw_sparkle4(d, cx, ay0 + 74, 20, (*PALETTE["buttercream"], 255))
    draw_sparkle4(d, cx, ay0 + 74, 9, (*PALETTE["magenta"], 255))

    raw_w = load_wish_logo_rgba(recolor=PALETTE["magenta"])
    lh = 138
    lw = max(2, int(round(raw_w.width * (lh / raw_w.height))))
    logo_c = raw_w.resize((lw, lh), Image.Resampling.LANCZOS)
    im.alpha_composite(logo_c, (int(cx - logo_c.width / 2), ay0 + 132))

    draw_text_centered(d, cx, ay0 + 308, "PATISSERIE & BOUTIQUE  •  SAIGON", font_epilogue(19, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.4)
    d.line([(cx - 160, ay0 + 340), (cx + 160, ay0 + 340)], fill=(*PALETTE["aqua_mid"], 180), width=2)
    draw_text_centered(d, cx, ay0 + 394, COPY_SLOGAN, font_display(46), PALETTE["magenta"])
    draw_text_centered(d, cx, ay0 + 468, "Handcrafted Fresh Daily • Enjoy Within 48H", font_epilogue(18, "Bold"), PALETTE["espresso"])

    # Delicate butter-yellow & cyan flanking 4-pt stars
    for sx, sy, sr in ((128, 360, 18), (W - 128, 360, 18), (128, 700, 14), (W - 128, 700, 14)):
        draw_sparkle4(d, sx, sy, sr, (*PALETTE["buttercream"], 255))
        draw_sparkle4(d, sx, sy, sr * 0.42, (*PALETTE["cyan_deep"], 220))

    # Crisp Pastel Yellow (#FFF96D) Base Starlight Plinth Rim (matching W0518.jpg yellow accent)
    draw_pinstripe_panel(im, (0, 906, W, H), hex_rgb("#FFF96D"), PALETTE["white"], stripe_w=28, orientation="vertical", paper_seed=914)
    d.line([(0, 906), (W, 906)], fill=(*PALETTE["magenta"], 220), width=4)
    draw_text_centered(
        d,
        W / 2.0,
        966,
        f"{COPY_ADDRESS}   •   {COPY_WEB}",
        font_epilogue(18, "Bold"),
        PALETTE["espresso"],
        tracking=1.0,
    )

    return im.convert("RGB")


def make_v3_packaging_couture_m_tex() -> Image.Image:
    """
    `packaging_couture_m_tex.png` (1024x1024):
    V4 Size M Signature Pastry Sleeve & Folder skin synced with 70% PDF (#FFFFFF, #FF2E9B, #FE82DE, #00E5FF).
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, PALETTE["white"], grain_amp=1.3, linen_amp=0.5, seed=921)

    # Crisp White & Sky-Aqua Horizontal Pinstripe Borders (top & bottom)
    draw_pinstripe_panel(im, (0, 0, W, 212), hex_rgb("#BFF6FF"), PALETTE["white"], stripe_w=22, orientation="horizontal", paper_seed=922)
    draw_pinstripe_panel(im, (0, 812, W, H), hex_rgb("#BFF6FF"), PALETTE["white"], stripe_w=22, orientation="horizontal", paper_seed=923)

    # Center Hero Band: Soft Pink (#FFE5F4) & Pure White Vertical Pinstripes
    draw_pinstripe_panel(
        im,
        (0, 212, W, 812),
        PALETTE["blush"],
        PALETTE["white"],
        stripe_w=28,
        orientation="vertical",
        hairline_col=hex_rgb("#FFC4E7"),
        paper_seed=924,
    )

    d = ImageDraw.Draw(im)
    # Clean Hot-Pink Scalloped Porcelain Lace Dividers
    d.rectangle([0, 198, W, 224], fill=(*PALETTE["magenta"], 255))
    d.rectangle([0, 800, W, 826], fill=(*PALETTE["magenta"], 255))
    draw_scalloped_lace(im, 0, W, 224, count=16, fill=PALETTE["magenta"], outline=PALETTE["white"], dot_fill=PALETTE["white"], direction="down", depth_ratio=0.40, outline_w=3)
    draw_scalloped_lace(im, 0, W, 800, count=16, fill=PALETTE["magenta"], outline=PALETTE["white"], dot_fill=PALETTE["white"], direction="up", depth_ratio=0.40, outline_w=3)

    # Clean Top & Bottom White Ribbons
    d.rounded_rectangle([108, 66, W - 108, 142], radius=38, fill=(*PALETTE["white"], 252), outline=(*PALETTE["aqua_mid"], 220), width=3)
    draw_text_centered(d, W / 2.0, 104, COPY_FRESHNESS, font_epilogue(21, "Bold"), PALETTE["espresso"])

    d.rounded_rectangle([136, 882, W - 136, 958], radius=38, fill=(*PALETTE["white"], 252), outline=(*PALETTE["blush_mid"], 220), width=3)
    draw_text_centered(d, W / 2.0, 920, f"{COPY_STORAGE}   •   {COPY_WEB}", font_epilogue(21, "Bold"), PALETTE["cyan_deep"])

    # Central Crisp Pure-White Maison Crest Medallion (clean minimalist elevation)
    cx, cy = W / 2.0, 512
    d.rounded_rectangle([168, cy - 170, W - 168, cy + 170], radius=44, fill=(*PALETTE["white"], 255), outline=(*PALETTE["blush_mid"], 240), width=4)

    raw_m = load_wish_logo_rgba(recolor=PALETTE["magenta"])
    lhm = 126
    lwm = max(2, int(round(raw_m.width * (lhm / raw_m.height))))
    logo_m = raw_m.resize((lwm, lhm), Image.Resampling.LANCZOS)
    im.alpha_composite(logo_m, (int(cx - logo_m.width / 2), int(cy - 134)))
    draw_text_centered(d, cx, cy + 16, "SIGNATURE PASTRY COLLECTION", font_epilogue(21, "ExtraBold"), PALETTE["cyan_deep"], tracking=3.0)
    d.line([(cx - 180, cy + 48), (cx + 180, cy + 48)], fill=(*PALETTE["blush_mid"], 200), width=2)
    draw_text_centered(d, cx, cy + 104, COPY_SLOGAN, font_display(60), PALETTE["magenta"])

    for sx in (88, W - 88):
        draw_sparkle4(d, sx, cy, 22, (*PALETTE["buttercream"], 255))
        draw_sparkle4(d, sx, cy, 10, (*PALETTE["magenta"], 255))

    return im.convert("RGB")


def make_v3_packaging_bag_xs_tex() -> Image.Image:
    """
    `packaging_bag_xs_tex.png` (1024x1024):
    V4 Size XS Carry Bag skin synced with 70% PDF (#FFFFFF, #9BF3FF, #FF2E9B, #FFF96D).
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, PALETTE["white"], grain_amp=1.3, linen_amp=0.5, seed=931)

    draw_pinstripe_panel(
        im,
        (0, 0, W, H),
        PALETTE["white"],
        hex_rgb("#A8F4FF"),
        stripe_w=30,
        orientation="vertical",
        hairline_col=hex_rgb("#D2FAFF"),
        paper_seed=932,
    )
    d = ImageDraw.Draw(im)

    # Top Soft Blush Pink Turnover Cuff + Scalloped White Trim
    cuff_h = 160
    d.rectangle([0, 0, W, cuff_h], fill=(*PALETTE["blush"], 255))
    draw_scalloped_lace(
        im,
        0,
        W,
        cuff_h,
        count=12,
        fill=PALETTE["blush"],
        outline=PALETTE["blush_mid"],
        dot_fill=PALETTE["white"],
        direction="down",
        depth_ratio=0.42,
        outline_w=3,
    )

    # Satin Rose & Pearl Ribbon Eyelets
    for gx in (310, W - 310):
        gy = 84
        d.ellipse([gx - 28, gy - 28, gx + 28, gy + 28], fill=(*PALETTE["magenta"], 255))
        d.ellipse([gx - 22, gy - 22, gx + 22, gy + 22], fill=(*PALETTE["white"], 255))
        d.ellipse([gx - 14, gy - 14, gx + 14, gy + 14], fill=(*PALETTE["espresso"], 255))

    raw_b = load_wish_logo_rgba(recolor=PALETTE["magenta"])
    lhb = 112
    lwb = max(2, int(round(raw_b.width * (lhb / raw_b.height))))
    logo_b = raw_b.resize((lwb, lhb), Image.Resampling.LANCZOS)
    im.alpha_composite(logo_b, ((W - logo_b.width) // 2, 224))

    draw_frosted_arch_window(
        im,
        W / 2.0,
        548,
        336,
        326,
        frame_col=PALETTE["magenta"],
        gold_trim=False,
        with_star_accent=True,
        sill_col=PALETTE["white"],
    )

    for sx, sy, sr in ((170, 494, 20), (W - 170, 494, 20), (190, 640, 12), (W - 190, 640, 12)):
        draw_sparkle4(d, sx, sy, sr, (*PALETTE["buttercream"], 255))
        draw_sparkle4(d, sx, sy, sr * 0.42, (*PALETTE["magenta"], 255))

    # Crisp Snow-White Slogan Pill
    d.rounded_rectangle([120, 774, W - 120, 870], radius=46, fill=(*PALETTE["white"], 255), outline=(*PALETTE["blush_mid"], 240), width=3)
    draw_text_centered(d, W / 2.0, 822, COPY_SLOGAN, font_display(64), PALETTE["magenta"])

    # Bottom Starlight Butter-Yellow (#FFF96D) Base Band + Clean Ink Provenance
    d.rectangle([0, 916, W, H], fill=(*hex_rgb("#FFF96D"), 255))
    d.line([(0, 916), (W, 916)], fill=(*PALETTE["magenta"], 220), width=4)
    draw_text_centered(d, W / 2.0, 956, COPY_ADDRESS, font_epilogue(19, "Bold"), PALETTE["espresso"], tracking=1.0)
    draw_text_centered(d, W / 2.0, 990, f"{COPY_FRESHNESS}   •   {COPY_WEB}", font_epilogue(15, "SemiBold"), PALETTE["cyan_deep"])

    return im.convert("RGB")


def generate_v3_packaging_textures() -> List[Dict[str, object]]:
    """
    Idempotently generate & save all 4 V3 Couture 1024x1024 3D UV packaging textures
    into `blender-wish-store/textures/`.
    """
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    specs: List[Tuple[str, Image.Image]] = [
        ("box_house_pink_tex.png", make_v3_box_house_pink_tex()),
        ("box_house_blue_tex.png", make_v3_box_house_blue_tex()),
        ("packaging_couture_m_tex.png", make_v3_packaging_couture_m_tex()),
        ("packaging_bag_xs_tex.png", make_v3_packaging_bag_xs_tex()),
    ]
    report: List[Dict[str, object]] = []
    for fname, img in specs:
        assert img.size == (TEX_SIZE, TEX_SIZE), f"{fname} expected {TEX_SIZE}x{TEX_SIZE}, got {img.size}"
        assert img.mode == "RGB", f"{fname} expected RGB, got {img.mode}"
        out_path = TEX_DIR / fname
        img.save(out_path, format="PNG", optimize=True, compress_level=9)
        size_b = out_path.stat().st_size
        report.append({"filename": fname, "path": str(out_path), "size": img.size, "bytes": size_b})
        print(f"[TEX V3] {fname:30s} {img.size[0]}x{img.size[1]} RGB  {size_b / 1024.0:6.1f} KB")
    return report


if __name__ == "__main__":
    generate_v3_packaging_textures()
