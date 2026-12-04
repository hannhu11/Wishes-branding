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
    im = make_paper_canvas(W, H, PALETTE["alabaster"], grain_amp=1.8, linen_amp=0.8, seed=901)

    # Refined fine-gauge vertical Whisper Aqua & Warm Alabaster Parisian pinstripes
    draw_pinstripe_panel(
        im,
        (0, 0, W, H),
        PALETTE["alabaster"],
        PALETTE["aqua"],
        stripe_w=32,
        orientation="vertical",
        hairline_col=PALETTE["aqua_mid"],
        paper_seed=902,
    )

    d = ImageDraw.Draw(im)

    # Top Couture Deep Rose scalloped cornice eaves (y = 0 .. 184)
    top_h = 178
    d.rectangle([0, 0, W, top_h], fill=(*PALETTE["rose_deep"], 255))
    # Subtle fluted cornice shading lines
    for x in range(0, W, 64):
        d.line([(x, 0), (x, top_h)], fill=(*PALETTE["rose_velvet"], 90), width=3)
    d.line([(0, 22), (W, 22)], fill=(*PALETTE["gold_hi"], 220), width=3)
    draw_scalloped_lace(
        im,
        0,
        W,
        top_h,
        count=12,
        fill=PALETTE["rose_deep"],
        outline=PALETTE["gold_hi"],
        dot_fill=PALETTE["alabaster"],
        direction="down",
        depth_ratio=0.45,
        outline_w=3,
    )

    # Foil-stamped WISH logo centered on cornice eaves
    logo_top = render_wish_logo_foil(108)
    im.alpha_composite(logo_top, ((W - logo_top.width) // 2, 36))

    # Subtle top-left provenance micro-mark (legible, understated)
    draw_text_left(d, 38, 250, "EST. 2026", font_epilogue(20, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.0)
    draw_text_left(d, 38, 276, "MAISON WISH", font_epilogue(16, "Bold"), PALETTE["rose_deep"], tracking=1.6)

    # Center Frosted Arch Display Window Frame (NO neon lime sill!)
    draw_frosted_arch_window(
        im,
        W / 2.0,
        526,
        304,
        312,
        frame_col=PALETTE["rose_deep"],
        gold_trim=True,
        with_star_accent=True,
        sill_col=PALETTE["blush"],
    )

    # Flanking poised Champagne Gold atelier 4-point sparkles
    for sx, sy, sr in ((176, 464, 22), (192, 622, 13), (W - 176, 464, 22), (W - 192, 622, 13)):
        draw_sparkle4(d, sx, sy, sr, (*PALETTE["gold"], 235))
        draw_sparkle4(d, sx, sy, sr * 0.45, (*PALETTE["alabaster"], 255))

    # Clean Porcelain Ivory Slogan Cartouche below window
    c_y0, c_y1 = 774, 886
    d.rounded_rectangle(
        [84, c_y0, W - 84, c_y1],
        radius=52,
        fill=(*PALETTE["alabaster"], 252),
        outline=(*PALETTE["gold"], 245),
        width=5,
    )
    d.rounded_rectangle(
        [94, c_y0 + 10, W - 94, c_y1 - 10],
        radius=44,
        outline=(*PALETTE["blush_mid"], 220),
        width=2,
    )
    draw_text_centered(d, W / 2.0, (c_y0 + c_y1) / 2.0, COPY_SLOGAN, font_display(72), PALETTE["rose_deep"])

    # Refined Blush Pearl & Gold Plinth Footer Molding (y = 936 .. 1024)
    d.rectangle([0, 936, W, H], fill=(*PALETTE["blush"], 255))
    d.line([(0, 936), (W, 936)], fill=(*PALETTE["gold"], 245), width=4)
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
    COMPLETELY REPLACES old winged-heart + yellow polka-dot art!
    V3 Couture Size S / Aqua Edition Maison Box:
    Whisper Aqua & Alabaster luxury pastel gingham linen, Blush Pearl scalloped lace eaves,
    Champagne Gold double-framed Arched Maison Crest with authentic `WISH` logo,
    `"Make a Wish. Take a Bite."`, `"Handcrafted Fresh Daily • Best Enjoyed Within 48 Hours"`,
    and Buttercream & Gold bottom plinth trim!
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, PALETTE["alabaster"], grain_amp=1.8, linen_amp=0.8, seed=911)

    # Delicate Whisper Aqua & Warm Alabaster Pastel Gingham Linen
    draw_gingham_panel(im, (0, 0, W, H), PALETTE["alabaster"], PALETTE["aqua"], cell=36, paper_seed=912)
    d = ImageDraw.Draw(im)

    # Top Blush Pearl & Rose Scalloped Porcelain Lace Cornice (y = 0 .. 148)
    top_h = 144
    d.rectangle([0, 0, W, top_h], fill=(*PALETTE["blush"], 255))
    d.line([(0, 20), (W, 20)], fill=(*PALETTE["gold"], 225), width=3)
    draw_scalloped_lace(
        im,
        0,
        W,
        top_h,
        count=14,
        fill=PALETTE["blush"],
        outline=PALETTE["gold"],
        dot_fill=PALETTE["rose_deep"],
        direction="down",
        depth_ratio=0.45,
        outline_w=3,
    )
    draw_text_centered(
        d,
        W / 2.0,
        78,
        "MAISON WISH PASTRY  •  PETITE EDITION",
        font_epilogue(22, "ExtraBold"),
        PALETTE["rose_deep"],
        tracking=3.0,
    )

    # Centered Luxury Porcelain Ivory Arched Maison Crest (ZERO winged heart!)
    cx = W / 2.0
    aw, ah = 592, 566
    ax0, ay0 = int(cx - aw / 2), 230
    ax1, ay1 = ax0 + aw, ay0 + ah
    r = aw // 2

    # Champagne Gold Outer Frame
    d.pieslice([ax0 - 10, ay0 - 10, ax1 + 10, ay0 + aw + 10], 180, 360, fill=(*PALETTE["gold"], 255))
    d.rectangle([ax0 - 10, ay0 + r, ax1 + 10, ay1 + 10], fill=(*PALETTE["gold"], 255))
    # Alabaster Plaque Fill
    d.pieslice([ax0, ay0, ax1, ay0 + aw], 180, 360, fill=(*PALETTE["alabaster"], 255))
    d.rectangle([ax0, ay0 + r, ax1, ay1], fill=(*PALETTE["alabaster"], 255))
    # Inner Rose Petal Double Hairline
    d.arc([ax0 + 18, ay0 + 18, ax1 - 18, ay0 + aw - 18], 180, 360, fill=(*PALETTE["blush_mid"], 240), width=3)
    d.line(
        [(ax0 + 18, ay0 + r), (ax0 + 18, ay1 - 18), (ax1 - 18, ay1 - 18), (ax1 - 18, ay0 + r)],
        fill=(*PALETTE["blush_mid"], 240),
        width=3,
    )

    # Top Atelier Sparkle inside Crest
    draw_sparkle4(d, cx, ay0 + 78, 22, (*PALETTE["gold"], 245))
    draw_sparkle4(d, cx, ay0 + 78, 9, (*PALETTE["alabaster"], 255))

    # Crisp Foil WISH Logo inside Crest
    logo_c = render_wish_logo_foil(140)
    im.alpha_composite(logo_c, (int(cx - logo_c.width / 2), ay0 + 138))

    draw_text_centered(d, cx, ay0 + 314, "HAUTE PÂTISSERIE  •  SAIGON", font_epilogue(20, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.6)
    d.line([(cx - 176, ay0 + 346), (cx + 176, ay0 + 346)], fill=(*PALETTE["gold"], 220), width=2)
    draw_text_centered(d, cx, ay0 + 402, COPY_SLOGAN, font_display(46), PALETTE["rose_deep"])
    draw_text_centered(d, cx, ay0 + 474, "Handcrafted Fresh Daily • Enjoy Within 48 Hours", font_epilogue(18, "Bold"), PALETTE["espresso"])
    draw_text_centered(d, cx, ay0 + 508, COPY_STORAGE, font_epilogue(16, "SemiBold"), PALETTE["cyan_deep"])

    # Delicate corner flanking gold 4-pt stars (poised & airy)
    for sx, sy, sr in ((128, 360, 20), (W - 128, 360, 20), (128, 720, 16), (W - 128, 720, 16)):
        draw_sparkle4(d, sx, sy, sr, (*PALETTE["gold"], 235))

    # Bottom Buttercream & Champagne Gold Base Plinth Molding (y = 900 .. 1024)
    draw_pinstripe_panel(im, (0, 900, W, H), PALETTE["buttercream"], PALETTE["alabaster"], stripe_w=28, orientation="vertical", paper_seed=914)
    d.line([(0, 900), (W, 900)], fill=(*PALETTE["gold"], 245), width=5)
    d.line([(0, 912), (W, 912)], fill=(*PALETTE["rose_deep"], 210), width=2)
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
    V3 Couture Size M Signature Pastry Sleeve & Tray wrap matching `packaging-size-m.png`.
    Coordinated Blush Pearl & Whisper Aqua dual-band pinstripes, scalloped porcelain lace,
    Champagne Gold emblem frame with foil WISH wordmark, and verified 48h freshness copy.
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, PALETTE["alabaster"], grain_amp=1.8, linen_amp=0.8, seed=921)

    # Top & Bottom Whisper Aqua Pastel Horizontal Pinstripe Bands (y = 0..220 & 804..1024)
    draw_pinstripe_panel(im, (0, 0, W, 224), PALETTE["aqua"], PALETTE["aqua_pale"], stripe_w=20, orientation="horizontal", paper_seed=922)
    draw_pinstripe_panel(im, (0, 800, W, H), PALETTE["aqua"], PALETTE["aqua_pale"], stripe_w=20, orientation="horizontal", paper_seed=923)

    # Center Hero Band: Blush Pearl & Alabaster Vertical Pinstripes (y = 224..800)
    draw_pinstripe_panel(
        im,
        (0, 224, W, 800),
        PALETTE["blush"],
        PALETTE["alabaster"],
        stripe_w=28,
        orientation="vertical",
        hairline_col=PALETTE["blush_mid"],
        paper_seed=924,
    )

    d = ImageDraw.Draw(im)
    # Deep Rose & Gold Scalloped Porcelain Lace Dividers at y = 224 & y = 800
    d.rectangle([0, 200, W, 240], fill=(*PALETTE["rose_deep"], 255))
    d.rectangle([0, 784, W, 824], fill=(*PALETTE["rose_deep"], 255))
    draw_scalloped_lace(im, 0, W, 240, count=16, fill=PALETTE["rose_deep"], outline=PALETTE["gold_hi"], dot_fill=PALETTE["alabaster"], direction="down", depth_ratio=0.42, outline_w=3)
    draw_scalloped_lace(im, 0, W, 784, count=16, fill=PALETTE["rose_deep"], outline=PALETTE["gold_hi"], dot_fill=PALETTE["alabaster"], direction="up", depth_ratio=0.42, outline_w=3)

    # Top & Bottom Aqua Band Legible Ivory Cartouches
    d.rounded_rectangle([92, 62, W - 92, 146], radius=40, fill=(*PALETTE["alabaster"], 250), outline=(*PALETTE["gold"], 235), width=3)
    draw_text_centered(d, W / 2.0, 104, COPY_FRESHNESS, font_epilogue(22, "Bold"), PALETTE["espresso"])

    d.rounded_rectangle([120, 878, W - 120, 962], radius=40, fill=(*PALETTE["alabaster"], 250), outline=(*PALETTE["gold"], 235), width=3)
    draw_text_centered(d, W / 2.0, 920, f"{COPY_STORAGE}   •   {COPY_WEB}", font_epilogue(22, "Bold"), PALETTE["cyan_deep"])

    # Central Couture Gold-Framed Medallion on Blush Band
    cx, cy = W / 2.0, 512
    d.rounded_rectangle([156, cy - 178, W - 156, cy + 178], radius=48, fill=(*PALETTE["alabaster"], 252), outline=(*PALETTE["gold"], 248), width=6)
    d.rounded_rectangle([174, cy - 160, W - 174, cy + 160], radius=36, outline=(*PALETTE["blush_mid"], 235), width=2)

    logo_m = render_wish_logo_foil(128)
    im.alpha_composite(logo_m, (int(cx - logo_m.width / 2), int(cy - 134)))
    draw_text_centered(d, cx, cy + 16, "SIGNATURE PASTRY COLLECTION", font_epilogue(22, "ExtraBold"), PALETTE["cyan_deep"], tracking=3.2)
    d.line([(cx - 196, cy + 48), (cx + 196, cy + 48)], fill=(*PALETTE["gold"], 220), width=2)
    draw_text_centered(d, cx, cy + 106, COPY_SLOGAN, font_display(62), PALETTE["rose_deep"])

    # Flanking golden 4-pt atelier sparkles
    for sx in (82, W - 82):
        draw_sparkle4(d, sx, cy, 24, (*PALETTE["gold"], 240))
        draw_sparkle4(d, sx, cy, 10, (*PALETTE["alabaster"], 255))

    return im.convert("RGB")


def make_v3_packaging_bag_xs_tex() -> Image.Image:
    """
    `packaging_bag_xs_tex.png` (1024x1024):
    V3 Couture Size XS Boutique Carry Bag front texture matching `packaging-size-s-xs.png`.
    Whisper Aqua & Alabaster refined vertical pinstripes, Blush Pearl scalloped turnover cuff
    with twin Champagne Brass Grommets, foil WISH logo crown, Frosted Arch & Star Window
    medallion (ZERO winged heart!), and verified Saigon provenance footer.
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, PALETTE["alabaster"], grain_amp=1.8, linen_amp=0.8, seed=931)

    # Whisper Aqua & Warm Alabaster Refined Vertical Pinstripes
    draw_pinstripe_panel(
        im,
        (0, 0, W, H),
        PALETTE["alabaster"],
        PALETTE["aqua"],
        stripe_w=30,
        orientation="vertical",
        hairline_col=PALETTE["aqua_mid"],
        paper_seed=932,
    )
    d = ImageDraw.Draw(im)

    # Top Blush Pearl Reinforced Scalloped Turnover Cuff (y = 0 .. 168)
    cuff_h = 166
    d.rectangle([0, 0, W, cuff_h], fill=(*PALETTE["blush"], 255))
    d.line([(0, 22), (W, 22)], fill=(*PALETTE["gold"], 225), width=3)
    draw_scalloped_lace(
        im,
        0,
        W,
        cuff_h,
        count=12,
        fill=PALETTE["blush"],
        outline=PALETTE["gold"],
        dot_fill=PALETTE["rose_deep"],
        direction="down",
        depth_ratio=0.44,
        outline_w=3,
    )

    # Twin Metallic Champagne Brass Handle Eyelets / Grommets
    for gx in (310, W - 310):
        gy = 86
        d.ellipse([gx - 30, gy - 30, gx + 30, gy + 30], fill=(*PALETTE["gold_lo"], 255))
        d.ellipse([gx - 25, gy - 25, gx + 25, gy + 25], fill=(*PALETTE["gold_hi"], 255))
        d.ellipse([gx - 15, gy - 15, gx + 15, gy + 15], fill=(*PALETTE["espresso"], 255))

    # Upper Crown Foil WISH Logo
    logo_b = render_wish_logo_foil(114)
    im.alpha_composite(logo_b, ((W - logo_b.width) // 2, 226))

    # Signature Frosted Arch & 5-Point Star Window Medallion (ZERO winged heart!)
    draw_frosted_arch_window(
        im,
        W / 2.0,
        558,
        336,
        326,
        frame_col=PALETTE["rose_deep"],
        gold_trim=True,
        with_star_accent=True,
        sill_col=PALETTE["blush"],
    )

    # Flanking Champagne Gold 4-pt Sparkles
    for sx, sy, sr in ((170, 500, 22), (W - 170, 500, 22), (190, 646, 13), (W - 190, 646, 13)):
        draw_sparkle4(d, sx, sy, sr, (*PALETTE["gold"], 235))

    # Crisp Alabaster Slogan Cartouche
    d.rounded_rectangle([120, 774, W - 120, 872], radius=46, fill=(*PALETTE["alabaster"], 252), outline=(*PALETTE["gold"], 240), width=4)
    draw_text_centered(d, W / 2.0, 823, COPY_SLOGAN, font_display(64), PALETTE["rose_deep"])

    # Bottom Buttercream & Gold Plinth Trim + Provenance Copy
    d.rectangle([0, 916, W, H], fill=(*PALETTE["buttercream"], 255))
    d.line([(0, 916), (W, 916)], fill=(*PALETTE["gold"], 245), width=4)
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
