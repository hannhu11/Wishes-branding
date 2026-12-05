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

    # Crisp snow-white card with vivid #00E5FF cyan vertical stripes FULL-HEIGHT (Slide 26!)
    draw_pinstripe_panel(
        im,
        (0, 0, W, H),
        PALETTE["white"],
        hex_rgb("#5CEBFF"),
        stripe_w=36,
        orientation="vertical",
        hairline_col=hex_rgb("#B5F7FF"),
        paper_seed=902,
    )

    d = ImageDraw.Draw(im)

    # Delicate Hot-Pink Scalloped Frieze Trim (only top 76px so cyan/white stripes dominate!)
    top_h = 76
    d.rectangle([0, 0, W, top_h], fill=(*PALETTE["magenta"], 255))
    draw_scalloped_lace(
        im,
        0,
        W,
        top_h,
        count=14,
        fill=PALETTE["magenta"],
        outline=PALETTE["white"],
        dot_fill=PALETTE["white"],
        direction="down",
        depth_ratio=0.45,
        outline_w=3,
    )

    # Crisp Hot-Pink WISH badge on white scalloped cloud pill
    raw_logo = load_wish_logo_rgba(recolor=PALETTE["magenta"])
    lh = 92
    lw = max(2, int(round(raw_logo.width * (lh / raw_logo.height))))
    logo_top = raw_logo.resize((lw, lh), Image.Resampling.LANCZOS)
    d.rounded_rectangle([(W - lw) // 2 - 44, 118, (W + lw) // 2 + 44, 240], radius=56, fill=(255, 255, 255, 252), outline=(*PALETTE["magenta"], 255), width=4)
    im.alpha_composite(logo_top, ((W - logo_top.width) // 2, 132))

    # Clean minimal gable front around arched window with Slide 26 Acid-Lime (#CEFF05) Scalloped Awning!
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
    # Slide 26 Acid-Lime (#CEFF05) scalloped awning band across top of window
    aw_x0, aw_x1, aw_y0, aw_y1 = int(W / 2.0 - 178), int(W / 2.0 + 178), 328, 366
    d.rounded_rectangle([aw_x0, aw_y0, aw_x1, aw_y1], radius=12, fill=(*hex_rgb("#CEFF05"), 255), outline=(*PALETTE["magenta"], 255), width=3)
    draw_scalloped_lace(
        im,
        aw_x0 + 4,
        aw_x1 - 4,
        aw_y1,
        count=8,
        fill=hex_rgb("#CEFF05"),
        outline=PALETTE["magenta"],
        dot_fill=PALETTE["white"],
        direction="down",
        depth_ratio=0.45,
        outline_w=2,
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
    V5 Size S Petite Cake Box exterior matching Slide 28:
    Vivid #00E5FF cyan + polka-dot pattern, hot-pink scalloped gable crest with curly `Wish` mark,
    #CEFF05 acid-lime accent trim, and crisp white & pink piano-key rim!
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, hex_rgb("#7BEFFF"), grain_amp=1.2, linen_amp=0.5, seed=911)
    d = ImageDraw.Draw(im)

    # Slide 28 Cyan Polka-Dot Wallpaper across exterior box walls
    d.rectangle([0, 0, W, H], fill=(*hex_rgb("#5CEAFF"), 255))
    for row_i, py in enumerate(range(48, H - 120, 72)):
        off_x = 36 if row_i % 2 == 1 else 0
        for px in range(36 + off_x, W, 72):
            d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(255, 255, 255, 215))

    # Top Hot-Pink Scalloped Lace Cornice
    top_h = 132
    d.rectangle([0, 0, W, top_h], fill=(*PALETTE["magenta"], 255))
    draw_scalloped_lace(
        im,
        0,
        W,
        top_h,
        count=14,
        fill=PALETTE["magenta"],
        outline=PALETTE["white"],
        dot_fill=hex_rgb("#CEFF05"),
        direction="down",
        depth_ratio=0.42,
        outline_w=3,
    )
    draw_text_centered(
        d,
        W / 2.0,
        66,
        "WISH PASTRY  •  PETITE EDITION",
        font_epilogue(22, "ExtraBold"),
        PALETTE["white"],
        tracking=2.6,
    )

    # Crisp Snow-White Scalloped Crest Shield with Hot-Pink Wish Script & Acid-Lime Stars
    cx = W / 2.0
    aw, ah = 560, 520
    ax0, ay0 = int(cx - aw / 2), 216
    ax1, ay1 = ax0 + aw, ay0 + ah
    r = aw // 2
    d.pieslice([ax0 - 6, ay0 - 6, ax1 + 6, ay0 + aw + 6], 180, 360, fill=(*PALETTE["magenta"], 255))
    d.rectangle([ax0 - 6, ay0 + r, ax1 + 6, ay1 + 6], fill=(*PALETTE["magenta"], 255))
    d.pieslice([ax0, ay0, ax1, ay0 + aw], 180, 360, fill=(*PALETTE["white"], 255))
    d.rectangle([ax0, ay0 + r, ax1, ay1], fill=(*PALETTE["white"], 255))

    raw_w = load_wish_logo_rgba(recolor=PALETTE["magenta"])
    lh = 136
    lw = max(2, int(round(raw_w.width * (lh / raw_w.height))))
    logo_c = raw_w.resize((lw, lh), Image.Resampling.LANCZOS)
    im.alpha_composite(logo_c, (int(cx - logo_c.width / 2), ay0 + 116))

    draw_text_centered(d, cx, ay0 + 286, "PATISSERIE & BOUTIQUE  •  SAIGON", font_epilogue(19, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.2)
    draw_text_centered(d, cx, ay0 + 368, COPY_SLOGAN, font_display(48), PALETTE["magenta"])
    draw_text_centered(d, cx, ay0 + 444, "Handcrafted Fresh Daily • Enjoy Within 48H", font_epilogue(18, "Bold"), PALETTE["espresso"])

    for sx, sy, sr, sc in ((118, 350, 22, "#CEFF05"), (W - 118, 350, 22, "#CEFF05"), (118, 690, 18, "#FFF96D"), (W - 118, 690, 18, "#FFF96D")):
        draw_star5(d, sx, sy, sr, (*hex_rgb(sc), 255), outline=(*PALETTE["magenta"], 255), outline_w=2)

    # Bottom Slide 28 Acid-Lime (#CEFF05) + Hot-Pink & White Piano-Key Trim Band!
    d.rectangle([0, 880, W, 916], fill=(*hex_rgb("#CEFF05"), 255))
    key_w = W // 16
    for ki in range(16):
        kcol = PALETTE["magenta"] if ki % 2 == 0 else PALETTE["white"]
        d.rectangle([ki * key_w, 916, (ki + 1) * key_w, H], fill=(*kcol, 255))
    d.rectangle([160, 938, W - 160, 1002], fill=(*PALETTE["white"], 248), outline=(*PALETTE["magenta"], 255), width=3)
    draw_text_centered(d, W / 2.0, 970, f"{COPY_ADDRESS}   •   {COPY_WEB}", font_epilogue(17, "Bold"), PALETTE["espresso"])
    return im.convert("RGB")


def make_v3_packaging_couture_m_tex() -> Image.Image:
    """
    `packaging_couture_m_tex.png` (1024x1024):
    V5 Size M Music-Box Couture Tray & Sleeve synced 100% with Slide 27 (`p70_27.png`):
    Hot-pink top band, #CEFF05 acid-lime divider bar, cyan/white horizontal stripes,
    musical treble clef + star notes, arched window frame, scalloped cyan lace & curly `Wish`!
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, PALETTE["white"], grain_amp=1.2, linen_amp=0.5, seed=921)
    d = ImageDraw.Draw(im)

    # Top Hot-Pink header + Acid-Lime (#CEFF05) rule bar (exact Slide 27 layout!)
    d.rectangle([0, 0, W, 206], fill=(*PALETTE["magenta"], 255))
    d.rectangle([0, 206, W, 230], fill=(*hex_rgb("#CEFF05"), 255))
    draw_text_centered(d, W / 2.0, 62, "SIGNATURE PASTRY COLLECTION", font_epilogue(24, "ExtraBold"), PALETTE["white"], tracking=3.2)
    draw_text_centered(d, W / 2.0, 132, COPY_SLOGAN, font_display(64), hex_rgb("#FFF96D"))

    # Horizontal Electric Cyan & White Stripes (Slide 27 music-box sleeve)
    draw_pinstripe_panel(im, (0, 230, W, 836), hex_rgb("#6DF0FF"), PALETTE["white"], stripe_w=26, orientation="horizontal", paper_seed=922)

    # Center Electric Cyan Band with Bold Scalloped White Lace Dividers
    d.rectangle([0, 444, W, 622], fill=(*hex_rgb("#00E5FF"), 255))
    draw_scalloped_lace(im, 0, W, 444, count=16, fill=PALETTE["white"], outline=PALETTE["cyan_deep"], dot_fill=PALETTE["magenta"], direction="up", depth_ratio=0.38, outline_w=3)
    draw_scalloped_lace(im, 0, W, 622, count=16, fill=PALETTE["white"], outline=PALETTE["cyan_deep"], dot_fill=PALETTE["magenta"], direction="down", depth_ratio=0.38, outline_w=3)

    raw_m = load_wish_logo_rgba(recolor=PALETTE["white"])
    lhm = 122
    lwm = max(2, int(round(raw_m.width * (lhm / raw_m.height))))
    logo_m = raw_m.resize((lwm, lhm), Image.Resampling.LANCZOS)
    im.alpha_composite(logo_m, ((W - logo_m.width) // 2, 472))

    # Slide 27 Arched Cloud Window (positioned clear of left ribbon bow) with #00E5FF frame, #CEFF05 mullions & fluffy white cloud!
    wx0, wy0, wx1, wy1 = 278, 258, 418, 386
    wr = (wx1 - wx0) // 2
    d.pieslice([wx0, wy0, wx1, wy0 + wr * 2], 180, 360, fill=(255, 255, 255, 255), outline=(*hex_rgb("#00E5FF"), 255), width=7)
    d.rectangle([wx0, wy0 + wr, wx1, wy1], fill=(255, 255, 255, 255), outline=(*hex_rgb("#00E5FF"), 255), width=7)
    d.line([((wx0 + wx1) // 2, wy0 + 6), ((wx0 + wx1) // 2, wy1 - 6)], fill=(*hex_rgb("#CEFF05"), 255), width=7)
    d.line([(wx0 + 6, (wy0 + wy1) // 2 + 8), (wx1 - 6, (wy0 + wy1) // 2 + 8)], fill=(*hex_rgb("#CEFF05"), 255), width=7)
    for cx_c, cy_c, cr_c in ((276, 380, 26), (304, 370, 30), (334, 382, 24)):
        d.ellipse([cx_c - cr_c, cy_c - cr_c, cx_c + cr_c, cy_c + cr_c], fill=(255, 255, 255, 255), outline=(*hex_rgb("#00E5FF"), 255), width=4)

    # Slide 27 Bold Hot-Pink Treble Clef (upper-right) + Musical Star Notes!
    tcx, tcy = 810, 330
    d.arc([tcx - 24, tcy - 92, tcx + 24, tcy - 20], 180, 360, fill=(*PALETTE["magenta"], 255), width=10)
    d.line([(tcx + 20, tcy - 56), (tcx - 8, tcy + 78)], fill=(*PALETTE["magenta"], 255), width=10)
    d.ellipse([tcx - 32, tcy + 58, tcx - 2, tcy + 88], fill=(*PALETTE["magenta"], 255))
    d.arc([tcx - 42, tcy - 18, tcx + 42, tcy + 56], -40, 240, fill=(*PALETTE["magenta"], 255), width=10)
    d.arc([tcx - 28, tcy - 52, tcx + 28, tcy + 14], 70, 270, fill=(*PALETTE["magenta"], 255), width=9)

    for nx, ny, ncol in ((420, 342, PALETTE["magenta"]), (580, 308, hex_rgb("#CEFF05")), (240, 728, PALETTE["magenta"]), (520, 742, hex_rgb("#007A8C")), (780, 730, hex_rgb("#FFF96D"))):
        draw_star5(d, nx, ny, 24, (*ncol, 255))
        d.line([(nx + 15, ny - 6), (nx + 15, ny - 74)], fill=(*ncol, 255), width=7)
        d.line([(nx + 15, ny - 74), (nx + 48, ny - 58)], fill=(*ncol, 255), width=7)

    # Bottom Hot-Pink Band + White Spec Pill
    d.rectangle([0, 836, W, H], fill=(*PALETTE["magenta"], 255))
    d.rounded_rectangle([110, 882, W - 110, 972], radius=40, fill=(*PALETTE["white"], 255))
    draw_text_centered(d, W / 2.0, 927, f"{COPY_FRESHNESS}   •   {COPY_WEB}", font_epilogue(18, "Bold"), PALETTE["espresso"])
    return im.convert("RGB")


def make_v3_packaging_bag_xs_tex() -> Image.Image:
    """
    `packaging_bag_xs_tex.png` (1024x1024):
    V5 Size XS Carry Bag synced with Slide 28 & `đồ án\\túi xs_*.png`:
    Vivid #00E5FF cyan body with #FFF96D & #CEFF05 scattered stars, #FF2E9B hot-pink scalloped top cuff,
    curly `Wish` logo, frosted arch window, and crisp yellow/white striped base!
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, hex_rgb("#2AEBFF"), grain_amp=1.2, linen_amp=0.5, seed=931)
    d = ImageDraw.Draw(im)

    d.rectangle([0, 0, W, H], fill=(*hex_rgb("#35ECFF"), 255))

    # Scattered Lemon-Yellow (#FFF96D) & Acid-Lime (#CEFF05) Stars across Cyan bag body (exact đồ án\túi xs DNA!)
    star_spots = [
        (110, 270, 26, "#FFF96D"), (890, 260, 26, "#FFF96D"),
        (150, 440, 20, "#CEFF05"), (870, 460, 22, "#CEFF05"),
        (120, 660, 24, "#FFF96D"), (900, 670, 24, "#FFF96D"),
        (230, 820, 18, "#CEFF05"), (790, 820, 18, "#CEFF05"),
    ]
    for sx, sy, sr, scol in star_spots:
        draw_star5(d, sx, sy, sr, (*hex_rgb(scol), 255))

    # Top Hot-Pink Scalloped Roof Eave Trim (clean gable bag without 2D eyelet dots)
    cuff_h = 158
    d.rectangle([0, 0, W, cuff_h], fill=(*PALETTE["magenta"], 255))
    draw_scalloped_lace(
        im,
        0,
        W,
        cuff_h,
        count=12,
        fill=PALETTE["magenta"],
        outline=PALETTE["white"],
        dot_fill=hex_rgb("#CEFF05"),
        direction="down",
        depth_ratio=0.42,
        outline_w=3,
    )

    raw_b = load_wish_logo_rgba(recolor=PALETTE["white"])
    lhb = 114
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

    d.rounded_rectangle([120, 774, W - 120, 868], radius=46, fill=(*PALETTE["white"], 255), outline=(*PALETTE["magenta"], 255), width=4)
    draw_text_centered(d, W / 2.0, 821, COPY_SLOGAN, font_display(62), PALETTE["magenta"])

    # Bottom Yellow/White Striped Base Band (exact Slide 28 Size XS!)
    draw_pinstripe_panel(im, (0, 912, W, H), hex_rgb("#FFF96D"), PALETTE["white"], stripe_w=32, orientation="vertical", paper_seed=934)
    d.line([(0, 912), (W, 912)], fill=(*PALETTE["magenta"], 255), width=4)
    d.rounded_rectangle([150, 928, W - 150, 1006], radius=24, fill=(*PALETTE["white"], 242))
    draw_text_centered(d, W / 2.0, 954, COPY_ADDRESS, font_epilogue(18, "Bold"), PALETTE["espresso"])
    draw_text_centered(d, W / 2.0, 986, f"{COPY_FRESHNESS}  •  {COPY_WEB}", font_epilogue(14, "SemiBold"), PALETTE["cyan_deep"])
    return im.convert("RGB")


def make_v5_box_house_l_interior_tex() -> Image.Image:
    """
    `box_house_l_interior_tex.png` (1024x1024):
    Authentic Slide 26 (`p70_26.png`) & `W0561.jpg` Dollhouse Bakery Interior!
    Saturated pastel-pink walls (#F8B8D8), prominent upper bakery shelves + striped awning
    placed high so cake in front never obscures them, large cyan star clock & bold polka-dot baseboard.
    """
    W = H = TEX_SIZE
    im = make_paper_canvas(W, H, hex_rgb("#F8B8D8"), grain_amp=0.6, linen_amp=0.2, seed=941)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(*hex_rgb("#F8B8D8"), 255))

    # Top pastel pink frieze
    d.rectangle([0, 0, W, 96], fill=(*hex_rgb("#FF2E9B"), 255))
    draw_scalloped_lace(im, 0, W, 96, count=14, fill=hex_rgb("#FF2E9B"), outline=PALETTE["white"], dot_fill=PALETTE["white"], direction="down", depth_ratio=0.38, outline_w=3)
    raw_l = load_wish_logo_rgba(recolor=PALETTE["white"])
    lh = 64
    lw = max(2, int(round(raw_l.width * (lh / raw_l.height))))
    im.alpha_composite(raw_l.resize((lw, lh), Image.Resampling.LANCZOS), ((W - lw) // 2, 16))

    # Large Cyan Star Clock on upper left (placed high & visible above left cake ear!)
    clk_x, clk_y, clk_r = 186, 236, 92
    d.ellipse([clk_x - clk_r, clk_y - clk_r, clk_x + clk_r, clk_y + clk_r], fill=(*hex_rgb("#00E5FF"), 255), outline=(255, 255, 255, 255), width=7)
    draw_star5(d, clk_x, clk_y, 64, (255, 255, 255, 255))
    d.line([(clk_x, clk_y), (clk_x, clk_y - 40)], fill=(*PALETTE["magenta"], 255), width=7)
    d.line([(clk_x, clk_y), (clk_x + 32, clk_y + 12)], fill=(*PALETTE["magenta"], 255), width=7)

    # Two White Scalloped Bakery Shelves high on right/center with Bold Striped Awning (`W0561.jpg`!)
    sx0, sx1 = 380, 920
    n_aw = 15
    aw_w = (sx1 - sx0) // n_aw
    for ai in range(n_aw):
        ac = hex_rgb("#FF2E9B") if ai % 3 == 0 else (hex_rgb("#00E5FF") if ai % 3 == 1 else (255, 255, 255))
        d.rectangle([sx0 + ai * aw_w, 152, sx0 + (ai + 1) * aw_w, 258], fill=(*ac, 255))
    for sy_sh in (262, 466):
        d.rounded_rectangle([sx0 - 18, sy_sh, sx1 + 18, sy_sh + 38], radius=12, fill=(255, 255, 255, 255), outline=(*PALETTE["magenta"], 255), width=4)
        draw_scalloped_lace(im, sx0 - 14, sx1 + 14, sy_sh + 38, count=12, fill=(255, 255, 255), outline=PALETTE["magenta"], dot_fill=PALETTE["magenta"], direction="down", depth_ratio=0.45, outline_w=2)

    # Bold Cyan Polka-Dot Baseboard along bottom (y = 780 .. 1024)
    d.rectangle([0, 780, W, H], fill=(*hex_rgb("#F8B8D8"), 255))
    d.line([(0, 780), (W, 780)], fill=(*hex_rgb("#00E5FF"), 255), width=6)
    for row_i, py in enumerate((830, 898, 966)):
        off_x = 38 if row_i % 2 == 1 else 0
        for px in range(38 + off_x, W, 76):
            d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=(*hex_rgb("#00E5FF"), 255))
    return im.convert("RGB")


def make_v5_box_house_s_interior_tex() -> Image.Image:
    """
    `box_house_s_interior_tex.png` (1024x1024):
    Slide 28 + `đồ án\\hộp size s_mặt trong10x12.png`:
    #CEFF05 Acid-Lime floor framed by crisp #FF2E9B & #FFFFFF piano keys & scattered pink 5-point stars!
    """
    W = H = TEX_SIZE
    im = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)

    # White field with hot-pink scattered 5-point stars (`hộp size s_mặt trong10x12.png`)
    for ry in range(64, H, 160):
        off = 80 if (ry // 160) % 2 == 1 else 0
        for rx in range(64 + off, W, 160):
            draw_star5(d, rx, ry, 36, (*PALETTE["magenta"], 255))

    # Central Acid-Lime (#CEFF05) Stage + Hot-Pink & White Piano Key Border (Slide 28!)
    pad = 190
    d.rectangle([pad - 44, pad - 44, W - pad + 44, H - pad + 44], fill=(255, 255, 255, 255), outline=(*PALETTE["magenta"], 255), width=4)
    key_step = 48
    for kx in range(pad - 44, W - pad + 44, key_step):
        if ((kx - (pad - 44)) // key_step) % 2 == 0:
            d.rectangle([kx, pad - 44, min(kx + key_step, W - pad + 44), pad], fill=(*PALETTE["magenta"], 255))
            d.rectangle([kx, H - pad, min(kx + key_step, W - pad + 44), H - pad + 44], fill=(*PALETTE["magenta"], 255))
    d.rectangle([pad, pad, W - pad, H - pad], fill=(*hex_rgb("#CEFF05"), 255))
    return im.convert("RGB")


def make_v5_packaging_folder_a4_tex() -> Image.Image:
    """
    `packaging_folder_a4_tex.png` (1024x1024):
    Slide 22 (`p70_22.png`) A4 Folder: #00E5FF cyan vertical stripes, dotted star-house crest,
    scalloped #FF2E9B pocket with curly `Wish` & stars!
    """
    W = H = TEX_SIZE
    im = Image.new("RGBA", (W, H), (*hex_rgb("#00E5FF"), 255))
    draw_pinstripe_panel(im, (0, 0, W, H), hex_rgb("#00E5FF"), hex_rgb("#48EEFF"), stripe_w=36, orientation="vertical", paper_seed=951)
    d = ImageDraw.Draw(im)

    # Top dotted house silhouette + heart/W badge (Slide 22)
    hx, hy = W // 2, 270
    house_pts = [(hx - 170, hy - 20), (hx, hy - 160), (hx + 170, hy - 20), (hx + 170, hy + 150), (hx - 170, hy + 150)]
    d.polygon(house_pts, outline=(255, 255, 255, 240), width=6)
    d.ellipse([hx - 88, hy - 58, hx + 88, hy + 118], fill=(255, 255, 255, 255), outline=(*PALETTE["magenta"], 255), width=5)
    raw_f = load_wish_logo_rgba(recolor=PALETTE["magenta"])
    lhf = 62
    lwf = max(2, int(round(raw_f.width * (lhf / raw_f.height))))
    im.alpha_composite(raw_f.resize((lwf, lhf), Image.Resampling.LANCZOS), (hx - lwf // 2, hy + 2))

    # Lower Scalloped Hot-Pink Pocket (y = 540..1024)
    d.rectangle([0, 540, W, H], fill=(*PALETTE["magenta"], 255))
    draw_scalloped_lace(im, 0, W, 540, count=14, fill=(255, 255, 255), outline=PALETTE["magenta"], dot_fill=hex_rgb("#CEFF05"), direction="up", depth_ratio=0.40, outline_w=3)
    raw_fw = load_wish_logo_rgba(recolor=PALETTE["white"])
    lhw = 148
    lww = max(2, int(round(raw_fw.width * (lhw / raw_fw.height))))
    im.alpha_composite(raw_fw.resize((lww, lhw), Image.Resampling.LANCZOS), ((W - lww) // 2, 660))
    draw_text_centered(d, W / 2.0, 848, COPY_SLOGAN, font_display(54), hex_rgb("#FFF96D"))
    draw_text_centered(d, W / 2.0, 940, f"{COPY_ADDRESS}  •  {COPY_WEB}", font_epilogue(18, "Bold"), PALETTE["white"])
    for sx, sy, sr, scol in ((160, 660, 26, "#CEFF05"), (W - 160, 660, 26, "#CEFF05"), (160, 840, 20, "#00E5FF"), (W - 160, 840, 20, "#00E5FF")):
        draw_star5(d, sx, sy, sr, (*hex_rgb(scol), 255))
    return im.convert("RGB")


def make_v5_packaging_envelope_dl_tex() -> Image.Image:
    """
    `packaging_envelope_dl_tex.png` (1024x1024):
    Slide 23 (`p70_23.png`) Gift Envelope: #FF2E9B hot-pink body, #00E5FF scalloped flap,
    dotted white star-house address cartouche, #CEFF05 star sparks & curly `Wish`!
    """
    W = H = TEX_SIZE
    im = Image.new("RGBA", (W, H), (*PALETTE["magenta"], 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 240], fill=(*hex_rgb("#00E5FF"), 255))
    draw_scalloped_lace(im, 0, W, 240, count=14, fill=(255, 255, 255), outline=PALETTE["magenta"], dot_fill=hex_rgb("#CEFF05"), direction="down", depth_ratio=0.38, outline_w=3)
    raw_ew = load_wish_logo_rgba(recolor=PALETTE["white"])
    lhe = 128
    lwe = max(2, int(round(raw_ew.width * (lhe / raw_ew.height))))
    im.alpha_composite(raw_ew.resize((lwe, lhe), Image.Resampling.LANCZOS), (96, 330))
    d.rounded_rectangle([420, 390, 920, 790], radius=28, fill=(255, 255, 255, 250), outline=(*hex_rgb("#CEFF05"), 255), width=5)
    draw_text_centered(d, 670, 510, "TO:  ____________________", font_epilogue(24, "Bold"), PALETTE["espresso"])
    draw_text_centered(d, 670, 610, "FROM:  WISH PASTRY", font_epilogue(24, "Bold"), PALETTE["magenta"])
    draw_text_centered(d, 670, 700, COPY_WEB, font_epilogue(20, "Bold"), PALETTE["cyan_deep"])
    for sx, sy, sr, scol in ((160, 720, 34, "#00E5FF"), (260, 840, 24, "#CEFF05"), (880, 120, 28, "#FFF96D")):
        draw_star5(d, sx, sy, sr, (*hex_rgb(scol), 255))
    return im.convert("RGB")


def generate_v3_packaging_textures() -> List[Dict[str, object]]:
    """
    Idempotently generate & save all V5 Couture 1024x1024 3D UV packaging textures
    into `blender-wish-store/textures/`.
    """
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    specs: List[Tuple[str, Image.Image]] = [
        ("box_house_pink_tex.png", make_v3_box_house_pink_tex()),
        ("box_house_blue_tex.png", make_v3_box_house_blue_tex()),
        ("packaging_couture_m_tex.png", make_v3_packaging_couture_m_tex()),
        ("packaging_bag_xs_tex.png", make_v3_packaging_bag_xs_tex()),
        ("box_house_l_interior_tex.png", make_v5_box_house_l_interior_tex()),
        ("box_house_s_interior_tex.png", make_v5_box_house_s_interior_tex()),
        ("packaging_folder_a4_tex.png", make_v5_packaging_folder_a4_tex()),
        ("packaging_envelope_dl_tex.png", make_v5_packaging_envelope_dl_tex()),
    ]
    report: List[Dict[str, object]] = []
    for fname, img in specs:
        assert img.size == (TEX_SIZE, TEX_SIZE), f"{fname} expected {TEX_SIZE}x{TEX_SIZE}, got {img.size}"
        assert img.mode == "RGB", f"{fname} expected RGB, got {img.mode}"
        out_path = TEX_DIR / fname
        img.save(out_path, format="PNG", optimize=True, compress_level=9)
        size_b = out_path.stat().st_size
        report.append({"filename": fname, "path": str(out_path), "size": img.size, "bytes": size_b})
        print(f"[TEX V5] {fname:32s} {img.size[0]}x{img.size[1]} RGB  {size_b / 1024.0:6.1f} KB")
    return report


if __name__ == "__main__":
    generate_v3_packaging_textures()
