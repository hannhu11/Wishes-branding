"""
WISH Pastry — Couture Packaging V3 Master Generator.

Builds and verifies:
  1. 6 High-Res Presentation Boards (2400x1350 @ 300 DPI) overwriting `public/assets/packaging/`:
       - packaging-size-l.png
       - packaging-size-m.png
       - packaging-size-s-xs.png
       - cip-folder.png
       - cip-envelope.png
       - gift-star-spoon.png
  2. 6 Standalone 300 DPI Print Sheets in `capstone-submission/packaging/sheets/`
  3. 6 Multi-Layer Editable Adobe Photoshop `.psd` files in `capstone-submission/packaging/psd/`
     using `capstone-submission/scripts/psd_writer.py`, verified with `validate_psd()`.

Run:
    python capstone-submission/packaging/build_packaging_v3.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

THIS_DIR = Path(__file__).resolve().parent
CAPSTONE_DIR = THIS_DIR.parent
PROJECT_ROOT = CAPSTONE_DIR.parent
SCRIPTS_DIR = CAPSTONE_DIR / "scripts"

for _p in (THIS_DIR, SCRIPTS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from pkg_atelier_core import (  # noqa: E402
    BOARD_H,
    BOARD_W,
    COPY_ADDRESS,
    COPY_EMAIL,
    COPY_FRESHNESS,
    COPY_HOURS,
    COPY_SLOGAN,
    COPY_STORAGE,
    COPY_WEB,
    PALETTE,
    SPOON_CUTOUT_PATH,
    add_soft_drop_shadow,
    apply_foil_to_alpha,
    build_board_background_layer,
    build_board_header_and_footer_layer,
    draw_callout_pin,
    draw_dashed_line,
    draw_dashed_rect,
    draw_dimension_arrow,
    draw_feature_badge_card,
    draw_frosted_arch_window,
    draw_gingham_panel,
    draw_glue_tab,
    draw_iso_bag_and_cube_card,
    draw_iso_house_box_card,
    draw_iso_sleeve_box_card,
    draw_maison_toile_panel,
    draw_pinstripe_panel,
    draw_scalloped_lace,
    draw_section_label_pill,
    draw_sparkle4,
    draw_star5,
    draw_text_centered,
    draw_text_left,
    draw_text_right,
    font_display,
    font_epilogue,
    load_wish_logo_rgba,
    make_foil_gradient,
    make_foil_seal_badge,
    make_paper_canvas,
    measure_text,
    render_brand_vector,
    render_wish_logo_foil,
)
from psd_writer import LayerTuple, validate_psd, wrap_layer_group, write_psd  # noqa: E402

PUBLIC_PKG_DIR = PROJECT_ROOT / "public" / "assets" / "packaging"
SHEETS_DIR = THIS_DIR / "sheets"
PSD_DIR = THIS_DIR / "psd"

V3_CORE_SWATCHES = [
    ("Ivory", PALETTE["ivory"]),
    ("Blush", PALETTE["blush"]),
    ("Aqua", PALETTE["aqua"]),
    ("Rose", PALETTE["rose_deep"]),
    ("Gold Foil", PALETTE["gold"]),
    ("Espresso", PALETTE["espresso"]),
]


def _composite_stack(w: int, h: int, layers: Sequence[LayerTuple]) -> Image.Image:
    """Flatten our ordered LayerTuple stack to an RGB PIL Image matching write_psd."""
    canvas = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    for name, img, x, y, opacity, visible in layers:
        if img is None or not visible or opacity <= 0:
            continue
        im = img.convert("RGBA")
        if opacity < 255:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda a: int(a * (opacity / 255.0))))
        canvas.alpha_composite(im, (int(x), int(y)))
    return canvas.convert("RGB")


def _export_board_sheet_and_psd(
    *,
    public_filename: str,
    sheet_filename: str,
    psd_filename: str,
    bg_layer: Image.Image,
    artwork_groups: List[Tuple[str, List[LayerTuple]]],
    header_footer_layer: Image.Image,
    sheet_crop: Tuple[int, int, int, int] = (56, 178, BOARD_W - 56, 1166),
) -> Dict[str, object]:
    """Save 2400x1350 presentation PNG, clean standalone 300 DPI print sheet PNG, and verified layered PSD."""
    PUBLIC_PKG_DIR.mkdir(parents=True, exist_ok=True)
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    PSD_DIR.mkdir(parents=True, exist_ok=True)

    # Assemble complete Photoshop layer hierarchy (bottom-to-top)
    all_layers: List[LayerTuple] = [
        ("Background_Porcelain_Board", bg_layer, 0, 0, 255, True),
    ]
    sheet_layers: List[LayerTuple] = [
        ("Sheet_Paper_Base", make_paper_canvas(BOARD_W, BOARD_H, PALETTE["alabaster"], grain_amp=1.2, linen_amp=0.4, seed=77), 0, 0, 255, True),
    ]
    for grp_name, children in artwork_groups:
        all_layers.extend(wrap_layer_group(grp_name, children))
        if grp_name != "Assembly_3D_Preview":
            sheet_layers.extend(children)

    all_layers.extend(
        wrap_layer_group(
            "Editorial_Masthead_Specs",
            [("Masthead_and_Spec_Bar", header_footer_layer, 0, 0, 255, True)],
        )
    )

    # 1. Save Presentation Board PNG (2400x1350 @ 300 DPI) -> public/assets/packaging/
    board_rgb = _composite_stack(BOARD_W, BOARD_H, all_layers)
    pub_path = PUBLIC_PKG_DIR / public_filename
    board_rgb.save(pub_path, format="PNG", dpi=(300, 300), optimize=True)

    # 2. Save Standalone Print Sheet PNG (300 DPI, clean artwork crop with crisp margin)
    sheet_full = _composite_stack(BOARD_W, BOARD_H, sheet_layers)
    sheet_cropped = sheet_full.crop(sheet_crop)
    sheet_path = SHEETS_DIR / sheet_filename
    sheet_cropped.save(sheet_path, format="PNG", dpi=(300, 300), optimize=True)

    # 3. Write Multi-Layer Editable Adobe Photoshop .psd & Validate!
    psd_path = PSD_DIR / psd_filename
    write_psd(psd_path, BOARD_W, BOARD_H, all_layers, dpi=300, compression="rle", trim_transparent=True)
    psd_info = validate_psd(psd_path)

    return {
        "public_png": str(pub_path),
        "public_bytes": pub_path.stat().st_size,
        "sheet_png": str(sheet_path),
        "sheet_size": sheet_cropped.size,
        "sheet_bytes": sheet_path.stat().st_size,
        "psd": psd_info,
    }


# ===========================================================================
# 01. SIZE L — COUTURE HOUSE CAKE BOX (24 × 24 × 18 cm)
# ===========================================================================


def build_size_l_house_box() -> Dict[str, object]:
    bg = build_board_background_layer(seed=101)

    ext_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    int_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    foil_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    guide_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    preview_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))

    # --- EXTERIOR DIELINE (Left: x = 148..1492) ---
    pw = 336  # 240mm scaled
    ph = 266  # 180mm wall height
    roof_h = 148
    bot_h = 186
    x_start = 152
    y_wall0 = 414
    y_wall1 = y_wall0 + ph
    y_roof0 = y_wall0 - roof_h
    y_bot1 = y_wall1 + bot_h

    # Glue tab on far left
    draw_glue_tab(
        ext_lyr,
        [(x_start - 46, y_wall0 + 18), (x_start, y_wall0), (x_start, y_wall1), (x_start - 46, y_wall1 - 18)],
        label="GLUE",
    )

    # 4 Exterior Wall Panels (Seamless Parisian Whisper Aqua & Alabaster Fine Pinstripe)
    for idx in range(4):
        px0 = x_start + idx * pw
        px1 = px0 + pw
        draw_pinstripe_panel(
            ext_lyr,
            (px0, y_wall0, px1, y_wall1),
            PALETTE["alabaster"],
            PALETTE["aqua"],
            stripe_w=14,
            orientation="vertical",
            hairline_col=PALETTE["aqua_mid"],
            paper_seed=110 + idx,
        )

        # Roof Gables (Panels 0 & 2 = Deep Rose pitched roof eaves; Panels 1 & 3 = Blush dust flaps)
        d_ext = ImageDraw.Draw(ext_lyr)
        if idx in (0, 2):
            roof_poly = [(px0, y_wall0), (px0 + 48, y_roof0), (px1 - 48, y_roof0), (px1, y_wall0)]
            d_ext.polygon(roof_poly, fill=(*PALETTE["rose_deep"], 255))
            # Subtle fluted vertical roof pleats
            for fl in range(1, 9):
                fx = px0 + fl * (pw / 9.0)
                t_top_x = px0 + 48 + fl * ((pw - 96) / 9.0)
                d_ext.line([(fx, y_wall0), (t_top_x, y_roof0 + 6)], fill=(*PALETTE["rose_velvet"], 110), width=2)
            # Subtle gold gable inner line
            d_ext.line(
                [(px0 + 16, y_wall0 - 8), (px0 + 54, y_roof0 + 12), (px1 - 54, y_roof0 + 12), (px1 - 16, y_wall0 - 8)],
                fill=(*PALETTE["gold_hi"], 210),
                width=2,
            )
            # Scalloped porcelain lace along eave!
            draw_scalloped_lace(
                ext_lyr,
                px0 + 2,
                px1 - 2,
                y_wall0,
                count=10,
                fill=PALETTE["rose_deep"],
                outline=PALETTE["gold_hi"],
                dot_fill=PALETTE["alabaster"],
                direction="down",
                depth_ratio=0.44,
                outline_w=2,
            )
            # Foil-stamped WISH logo on gable!
            logo_f = render_wish_logo_foil(60)
            foil_lyr.alpha_composite(logo_f, (int((px0 + px1 - logo_f.width) / 2), int(y_roof0 + 44)))
        else:
            flap_poly = [(px0 + 8, y_wall0), (px0 + 40, y_roof0 + 26), (px1 - 40, y_roof0 + 26), (px1 - 8, y_wall0)]
            d_ext.polygon(flap_poly, fill=(*PALETTE["blush"], 255))
            d_ext.line(
                [(px0 + 22, y_wall0 - 10), (px0 + 48, y_roof0 + 38), (px1 - 48, y_roof0 + 38), (px1 - 22, y_wall0 - 10)],
                fill=(*PALETTE["gold"], 180),
                width=2,
            )
            draw_scalloped_lace(
                ext_lyr,
                px0 + 2,
                px1 - 2,
                y_wall0,
                count=10,
                fill=PALETTE["blush"],
                outline=PALETTE["gold"],
                dot_fill=PALETTE["rose_deep"],
                direction="down",
                depth_ratio=0.42,
                outline_w=2,
            )
            df = ImageDraw.Draw(foil_lyr)
            draw_text_centered(
                df,
                (px0 + px1) / 2.0,
                y_roof0 + 84,
                "A Little Wish Inside",
                font_display(24),
                PALETTE["rose_deep"],
            )

        # Bottom Auto-Lock Structural Flaps (Buttercream & Alabaster)
        b_col = PALETTE["buttercream"] if idx % 2 == 0 else PALETTE["alabaster"]
        bot_poly = [(px0 + 4, y_wall1), (px1 - 4, y_wall1), (px1 - 26, y_bot1), (px0 + 26, y_bot1)]
        d_ext.polygon(bot_poly, fill=(*b_col, 255))
        d_ext.rectangle([px0, y_wall1 - 14, px1, y_wall1], fill=(*PALETTE["blush"], 255))
        d_ext.line([(px0, y_wall1 - 14), (px1, y_wall1 - 14)], fill=(*PALETTE["gold"], 230), width=2)

    # --- Panel 0 (Front Face): Frosted Arch Window + Slogan Cartouche ---
    p0_cx = x_start + pw * 0.5
    draw_frosted_arch_window(
        ext_lyr,
        p0_cx,
        y_wall0 + 124,
        134,
        132,
        frame_col=PALETTE["rose_deep"],
        gold_trim=True,
        with_star_accent=True,
        sill_col=PALETTE["blush"],
    )
    df = ImageDraw.Draw(foil_lyr)
    # Clean ivory cartouche below window so script slogan reads effortlessly
    c_x0, c_x1 = x_start + 26, x_start + pw - 26
    c_y0, c_y1 = y_wall1 - 58, y_wall1 - 22
    df.rounded_rectangle([c_x0, c_y0, c_x1, c_y1], radius=16, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 235), width=2)
    draw_text_centered(df, p0_cx, (c_y0 + c_y1) / 2.0, COPY_SLOGAN, font_display(24), PALETTE["rose_deep"])
    # Subtle EST. 2026 top-left pill
    draw_text_left(df, x_start + 16, y_wall0 + 36, "EST. 2026", font_epilogue(11, "ExtraBold"), PALETTE["cyan_deep"], tracking=1.4)

    # --- Panel 1 (Right Side): Haute Pâtisserie Care Cartouche (48 Hours!) ---
    p1_cx = x_start + pw * 1.5
    d_ext = ImageDraw.Draw(ext_lyr)
    k_x0, k_y0, k_x1, k_y1 = x_start + pw + 26, y_wall0 + 44, x_start + 2 * pw - 26, y_wall1 - 28
    d_ext.rounded_rectangle([k_x0, k_y0, k_x1, k_y1], radius=18, fill=(*PALETTE["alabaster"], 250), outline=(*PALETTE["gold"], 235), width=2)
    d_ext.rounded_rectangle([k_x0 + 6, k_y0 + 6, k_x1 - 6, k_y1 - 6], radius=14, outline=(*PALETTE["blush_mid"], 230), width=1)
    wm1 = render_brand_vector("W_STAR_MARK", 38, foil=True)
    foil_lyr.alpha_composite(wm1, (int(p1_cx - wm1.width / 2), k_y0 + 16))
    draw_text_centered(df, p1_cx, k_y0 + 74, "ATELIER CARE NOTE", font_epilogue(11, "ExtraBold"), PALETTE["rose_deep"], tracking=2.0)
    df.line([(k_x0 + 36, k_y0 + 88), (k_x1 - 36, k_y0 + 88)], fill=(*PALETTE["gold"], 190), width=1)
    draw_text_centered(df, p1_cx, k_y0 + 110, "Handcrafted Fresh Daily", font_epilogue(13, "Bold"), PALETTE["espresso"])
    draw_text_centered(df, p1_cx, k_y0 + 130, "Best Enjoyed Within 48 Hours", font_epilogue(13, "Bold"), PALETTE["rose_deep"])
    draw_text_centered(df, p1_cx, k_y0 + 158, COPY_STORAGE, font_epilogue(12, "SemiBold"), PALETTE["cyan_deep"])
    draw_text_centered(df, p1_cx, k_y0 + 178, COPY_WEB, font_epilogue(11, "Bold"), PALETTE["taupe"], tracking=1.0)

    # --- Panel 2 (Back Face): Boutique Provenance & Production Date ---
    p2_cx = x_start + pw * 2.5
    b_x0, b_y0, b_x1, b_y1 = x_start + 2 * pw + 26, y_wall0 + 44, x_start + 3 * pw - 26, y_wall1 - 28
    d_ext.rounded_rectangle([b_x0, b_y0, b_x1, b_y1], radius=18, fill=(*PALETTE["alabaster"], 250), outline=(*PALETTE["gold"], 235), width=2)
    d_ext.rounded_rectangle([b_x0 + 6, b_y0 + 6, b_x1 - 6, b_y1 - 6], radius=14, outline=(*PALETTE["blush_mid"], 230), width=1)
    logo_sm = load_wish_logo_rgba(recolor=PALETTE["rose_deep"])
    ls_h = 34
    ls_w = int(round(logo_sm.width * (ls_h / logo_sm.height)))
    foil_lyr.alpha_composite(logo_sm.resize((ls_w, ls_h), Image.Resampling.LANCZOS), (int(p2_cx - ls_w / 2), b_y0 + 16))
    draw_text_centered(df, p2_cx, b_y0 + 68, "PHAN HUY ÍCH, GÒ VẤP, SAIGON", font_epilogue(11, "Bold"), PALETTE["espresso"], tracking=0.8)
    draw_text_centered(df, p2_cx, b_y0 + 88, f"EST. 2026  •  {COPY_WEB}", font_epilogue(11, "SemiBold"), PALETTE["cyan_deep"])
    # Clean Production Date & Best Before Stamp Box
    df.rounded_rectangle([b_x0 + 22, b_y0 + 108, b_x1 - 22, b_y0 + 168], radius=10, fill=(*PALETTE["ivory"], 255), outline=(*PALETTE["gold"], 200), width=1)
    draw_text_left(df, b_x0 + 34, b_y0 + 126, "BAKED DATE:", font_epilogue(10, "Bold"), PALETTE["taupe"])
    draw_dashed_line(df, (b_x0 + 124, b_y0 + 130), (b_x1 - 34, b_y0 + 130), PALETTE["taupe_light"], width=1, dash=4, gap=3)
    draw_text_left(df, b_x0 + 34, b_y0 + 150, "BEST BEFORE:", font_epilogue(10, "Bold"), PALETTE["taupe"])
    draw_dashed_line(df, (b_x0 + 130, b_y0 + 154), (b_x1 - 34, b_y0 + 154), PALETTE["taupe_light"], width=1, dash=4, gap=3)

    # --- Panel 3 (Left Side): Signature Frosted Star Medallion ---
    p3_cx = x_start + pw * 3.5
    p3_cy = y_wall0 + ph * 0.48
    d_ext.ellipse([p3_cx - 72, p3_cy - 72, p3_cx + 72, p3_cy + 72], fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 235), width=3)
    d_ext.ellipse([p3_cx - 62, p3_cy - 62, p3_cx + 62, p3_cy + 62], fill=(*PALETTE["aqua_pale"], 245), outline=(*PALETTE["rose_deep"], 220), width=2)
    draw_star5(d_ext, p3_cx, p3_cy, 38, (*PALETTE["white"], 240), outline=(*PALETTE["gold"], 245), outline_w=3)
    draw_sparkle4(d_ext, p3_cx, p3_cy, 12, (*PALETTE["rose_deep"], 210))
    draw_text_centered(df, p3_cx, y_wall1 - 36, "CELEBRATION CAKE EDITION", font_epilogue(10, "ExtraBold"), PALETTE["cyan_deep"], tracking=1.4)

    # Base floor stamp inside bottom flap 0
    draw_text_centered(df, p0_cx, y_wall1 + bot_h * 0.50, "AUTO-LOCK BASE • 240 × 240 mm", font_epilogue(11, "Bold"), PALETTE["taupe"])
    draw_text_centered(df, p2_cx, y_wall1 + bot_h * 0.50, "FOOD-SAFE 350GSM COTTON BOARD", font_epilogue(11, "Bold"), PALETTE["taupe"])

    # --- INTERIOR TOILE PANORAMA (Right-Top: x = 1580..2304, y = 240..640) ---
    ix0, iy0, ix1, iy1 = 1580, 240, 2304, 640
    draw_maison_toile_panel(int_lyr, (ix0, iy0, ix1, iy1), bg_col=PALETTE["blush"], ink_col=PALETTE["blush_deep"], accent_col=PALETTE["gold"], tile_size=92, seed=404)
    # Interior top scalloped trim
    d_int = ImageDraw.Draw(int_lyr)
    d_int.rectangle([ix0, iy0, ix1, iy0 + 28], fill=(*PALETTE["buttercream"], 255))
    draw_scalloped_lace(int_lyr, ix0, ix1, iy0 + 28, count=18, fill=PALETTE["buttercream"], outline=PALETTE["gold"], dot_fill=PALETTE["rose_deep"], direction="down", depth_ratio=0.42, outline_w=2)
    # Subtle fold panel divisions inside interior strip
    for k in (1, 2):
        fx = ix0 + k * ((ix1 - ix0) / 3.0)
        draw_dashed_line(d_int, (fx, iy0), (fx, iy1), PALETTE["fold_line"], width=2, dash=8, gap=6)
    # Centered interior welcome plaque
    icx, icy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0 + 18
    d_int.rounded_rectangle([icx - 190, icy - 76, icx + 190, icy + 76], radius=20, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 240), width=2)
    d_int.rounded_rectangle([icx - 182, icy - 68, icx + 182, icy + 68], radius=15, outline=(*PALETTE["blush_mid"], 230), width=1)
    draw_text_centered(d_int, icx, icy - 36, "UNBOXING MOMENT", font_epilogue(11, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.2)
    draw_text_centered(d_int, icx, icy + 2, COPY_SLOGAN, font_display(32), PALETTE["rose_deep"])
    draw_text_centered(d_int, icx, icy + 42, COPY_FRESHNESS, font_epilogue(10, "SemiBold"), PALETTE["espresso"])
    d_int.rectangle([ix0, iy0, ix1, iy1], outline=(*PALETTE["cut_line"], 220), width=2)

    # --- TECHNICAL DIELINE CUT / FOLD LINES & CALLOUTS ---
    dg = ImageDraw.Draw(guide_lyr)
    draw_section_label_pill(dg, 106, 192, "EXTERIOR FLAT DIELINE  •  SCALE 1:4", bg=PALETTE["aqua"], fg=PALETTE["cyan_deep"])
    draw_section_label_pill(dg, 1580, 192, "INTERIOR LINING  •  BLUSH PEARL MAISON TOILE", bg=PALETTE["blush"], fg=PALETTE["rose_deep"])

    # Outer Cut lines & Inner Fold lines on Exterior Dieline
    for idx in range(4):
        px0 = x_start + idx * pw
        px1 = px0 + pw
        # Roof cut lines
        if idx in (0, 2):
            dg.line([(px0, y_wall0), (px0 + 48, y_roof0), (px1 - 48, y_roof0), (px1, y_wall0)], fill=(*PALETTE["cut_line"], 225), width=2)
        else:
            dg.line([(px0 + 8, y_wall0), (px0 + 40, y_roof0 + 26), (px1 - 40, y_roof0 + 26), (px1 - 8, y_wall0)], fill=(*PALETTE["cut_line"], 225), width=2)
        # Bottom flap cut lines
        dg.line([(px0 + 4, y_wall1), (px0 + 26, y_bot1), (px1 - 26, y_bot1), (px1 - 4, y_wall1)], fill=(*PALETTE["cut_line"], 225), width=2)
        # Horizontal crease folds
        draw_dashed_line(dg, (px0, y_wall0), (px1, y_wall0), PALETTE["fold_line"], width=2)
        draw_dashed_line(dg, (px0, y_wall1), (px1, y_wall1), PALETTE["fold_line"], width=2)
        # Vertical panel fold creases
        if idx > 0:
            draw_dashed_line(dg, (px0, y_wall0), (px0, y_wall1), PALETTE["fold_line"], width=2)
    # Far right vertical cut
    dg.line([(x_start + 4 * pw, y_wall0), (x_start + 4 * pw, y_wall1)], fill=(*PALETTE["cut_line"], 225), width=2)
    draw_dashed_line(dg, (x_start, y_wall0), (x_start, y_wall1), PALETTE["fold_line"], width=2)

    # Dimension arrows
    draw_dimension_arrow(dg, (x_start, y_bot1 + 36), (x_start + 4 * pw, y_bot1 + 36), "960 mm FLAT BODY SPAN  (4 × 240 mm)", offset_label=(0, 18))
    draw_dimension_arrow(dg, (x_start, y_roof0 - 24), (x_start + pw, y_roof0 - 24), "240 mm", offset_label=(0, -14))
    draw_dimension_arrow(dg, (x_start - 72, y_wall0), (x_start - 72, y_wall1), "180 mm", offset_label=(-36, 0))

    # Numbered Couture Feature Badges cleanly aligned below dieline (zero lines crossing artwork!)
    draw_feature_badge_card(dg, 118, 976, 440, 68, "01", "Scalloped Porcelain Lace Eaves", "2x smooth die-cut rose cornice + gold foil stitch")
    draw_feature_badge_card(dg, 582, 976, 444, 68, "02", "Verified 48-Hour Freshness Plaque", "High-contrast Epilogue ink on clean ivory card")
    draw_feature_badge_card(dg, 1050, 976, 444, 68, "03", "Frosted PET Arch & Star Windows", "Food-safe matte acetate with gold inner trim")

    # --- 3D ASSEMBLED PREVIEW + FOIL SEAL CARD (Right-Bottom: y = 710..1138) ---
    draw_iso_house_box_card(preview_lyr, 1580, 710, 444, 428)

    # Foil Tamper Seal Card (Rightmost bottom)
    sx0, sy0, sw, sh = 2046, 710, 258, 428
    dp = ImageDraw.Draw(preview_lyr)
    dp.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=18, fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["gold"], 210), width=2)
    dp.rounded_rectangle([sx0 + 8, sy0 + 8, sx0 + sw - 8, sy0 + sh - 8], radius=12, fill=(*PALETTE["ivory"], 255), outline=(*PALETTE["blush_mid"], 160), width=1)
    draw_text_centered(dp, sx0 + sw / 2, sy0 + 32, "GOLD FOIL SEAL", font_epilogue(12, "ExtraBold"), PALETTE["rose_deep"], tracking=1.6)
    seal = make_foil_seal_badge(152)
    preview_lyr.alpha_composite(seal, (int(sx0 + (sw - seal.width) / 2), sy0 + 82))
    draw_text_centered(dp, sx0 + sw / 2, sy0 + 278, "Ø 28 mm Scalloped", font_epilogue(13, "Bold"), PALETTE["espresso"])
    draw_text_centered(dp, sx0 + sw / 2, sy0 + 298, "Champagne Brass Foil", font_epilogue(12, "Medium"), PALETTE["taupe"])
    dp.line([(sx0 + 36, sy0 + 324), (sx0 + sw - 36, sy0 + 324)], fill=(*PALETTE["gold"], 180), width=1)
    draw_text_centered(dp, sx0 + sw / 2, sy0 + 350, "W-Star Monogram", font_epilogue(12, "Bold"), PALETTE["cyan_deep"])
    draw_text_centered(dp, sx0 + sw / 2, sy0 + 372, "Tamper-Evident Closure", font_epilogue(11, "Medium"), PALETTE["taupe"])

    # Soft paper shadow beneath dielines
    shadow_lyr = add_soft_drop_shadow(ext_lyr, offset=(0, 8), blur=12.0, opacity=0.14)
    shadow_lyr.alpha_composite(add_soft_drop_shadow(int_lyr, offset=(0, 8), blur=12.0, opacity=0.14))

    header_footer = build_board_header_and_footer_layer(
        sheet_code="SIZE L • 01/06",
        title_en="Couture House Cake Box",
        title_sub="Hộp Bánh Kem Ngôi Nhà Mái Hồng • Interior Maison Toile & Frosted Arch Display Window",
        dimensions_badge="24 × 24 × 18 cm  (Celebration Cakes)",
        materials=[
            "350gsm Uncoated Ivory Cotton Board + Soft-Touch Matte Food-Safe Interior",
            "Hot-Stamped Champagne Brass Foil (#C8A048) Logo & Scalloped Gable Eaves",
            "0.25mm Frosted PET Arch Display Window + Blush Satin Grosgrain Top Bow",
        ],
        swatches=V3_CORE_SWATCHES,
    )

    return _export_board_sheet_and_psd(
        public_filename="packaging-size-l.png",
        sheet_filename="WISH_Print_01_SizeL_HouseBox_300dpi.png",
        psd_filename="WISH_Pkg_01_SizeL_HouseBox.psd",
        bg_layer=bg,
        artwork_groups=[
            ("Dieline_Paper_Shadows", [("Drop_Shadows", shadow_lyr, 0, 0, 255, True)]),
            ("Dieline_Exterior", [("Exterior_House_Panels", ext_lyr, 0, 0, 255, True)]),
            ("Dieline_Interior_Toile", [("Interior_Toile_Strip", int_lyr, 0, 0, 255, True)]),
            ("Foil_and_Brand_Marks", [("Champagne_Foil_and_Copy", foil_lyr, 0, 0, 255, True)]),
            ("Dieline_Cut_Fold_Guides", [("Cut_Fold_Dimensions_Pins", guide_lyr, 0, 0, 255, True)]),
            ("Assembly_3D_Preview", [("Isometric_House_and_Seal", preview_lyr, 0, 0, 255, True)]),
        ],
        header_footer_layer=header_footer,
    )


# ===========================================================================
# 02. SIZE M — SIGNATURE PASTRY SLEEVE & TRAY (22 × 14 × 9 cm)
# ===========================================================================


def build_size_m_pastry_sleeve() -> Dict[str, object]:
    bg = build_board_background_layer(seed=202)

    tray_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    sleeve_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    foil_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    guide_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    preview_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))

    # --- LEFT: RIGID BUTTERCREAM PULL-OUT TRAY DIELINE (cx = 515, cy = 620) ---
    tw, th = 408, 260  # 220 x 140 mm
    wall = 148         # 90 mm depth
    tx0, ty0 = 515 - tw // 2, 620 - th // 2
    tx1, ty1 = tx0 + tw, ty0 + th

    dt = ImageDraw.Draw(tray_lyr)
    # Center tray floor (Buttercream linen)
    tray_floor = make_paper_canvas(tw, th, PALETTE["buttercream"], grain_amp=1.5, linen_amp=0.8, seed=210)
    tray_lyr.alpha_composite(tray_floor, (tx0, ty0))
    dt.rectangle([tx0 + 14, ty0 + 14, tx1 - 14, ty1 - 14], outline=(*PALETTE["gold"], 175), width=2)

    # Top & Bottom Tray Walls (Alabaster with Blush scalloped interior rim)
    for wy0, wy1, sc_dir, sc_y in (
        (ty0 - wall, ty0, "down", ty0 - wall + 26),
        (ty1, ty1 + wall, "up", ty1 + wall - 26),
    ):
        draw_pinstripe_panel(tray_lyr, (tx0, wy0, tx1, wy1), PALETTE["alabaster"], PALETTE["ivory"], stripe_w=16, orientation="vertical", paper_seed=212)
        dt.rectangle([tx0, wy0 if sc_dir == "down" else wy1 - 26, tx1, wy0 + 26 if sc_dir == "down" else wy1], fill=(*PALETTE["blush"], 255))
        draw_scalloped_lace(tray_lyr, tx0, tx1, sc_y, count=12, fill=PALETTE["blush"], outline=PALETTE["gold"], dot_fill=PALETTE["rose_deep"], direction=sc_dir, depth_ratio=0.40, outline_w=2)

    # Left & Right Tray Walls + Tapered Corner Locking Ear Tabs
    for lx0, lx1, is_left in ((tx0 - wall, tx0, True), (tx1, tx1 + wall, False)):
        draw_pinstripe_panel(tray_lyr, (lx0, ty0, lx1, ty1), PALETTE["buttercream"], PALETTE["alabaster"], stripe_w=14, orientation="horizontal", paper_seed=215)
        # Locking corner tabs (top & bottom of side wall)
        if is_left:
            tab_t = [(lx0 + 18, ty0), (lx1, ty0), (lx1, ty0 - 52), (lx0 + 44, ty0 - 52)]
            tab_b = [(lx0 + 18, ty1), (lx1, ty1), (lx1, ty1 + 52), (lx0 + 44, ty1 + 52)]
            # Gold thumb-pull notch on left front lip
            dt.pieslice([lx0 - 18, (ty0 + ty1) / 2 - 28, lx0 + 24, (ty0 + ty1) / 2 + 28], 270, 90, fill=(*PALETTE["gold_hi"], 255), outline=(*PALETTE["gold_lo"], 255), width=2)
        else:
            tab_t = [(lx0, ty0), (lx1 - 18, ty0), (lx1 - 44, ty0 - 52), (lx0, ty0 - 52)]
            tab_b = [(lx0, ty1), (lx1 - 18, ty1), (lx1 - 44, ty1 + 52), (lx0, ty1 + 52)]
        draw_glue_tab(tray_lyr, tab_t, label="LOCK")
        draw_glue_tab(tray_lyr, tab_b, label="LOCK")

    # Embossed W monogram & label on tray floor
    wm_tray = render_brand_vector("W_STAR_MARK", 66, fill=PALETTE["gold"])
    wm_tray.putalpha(wm_tray.getchannel("A").point(lambda a: int(a * 0.55)))
    foil_lyr.alpha_composite(wm_tray, (int(515 - wm_tray.width / 2), int(620 - wm_tray.height / 2 - 14)))
    df = ImageDraw.Draw(foil_lyr)
    draw_text_centered(df, 515, 620 + 46, "GREASEPROOF PASTRY TRAY  •  220 × 140 mm", font_epilogue(11, "Bold"), PALETTE["taupe"], tracking=1.0)
    draw_text_centered(df, 515, ty0 - wall + 86, "Handcrafted Fresh Daily • Cinnamon Rolls, Tarts & Cookies", font_epilogue(12, "SemiBold"), PALETTE["espresso"])
    draw_text_centered(df, 515, ty1 + wall - 86, COPY_SLOGAN, font_display(28), PALETTE["rose_deep"])

    # --- CENTER: COUTURE OUTER WRAP SLEEVE DIELINE (x = 1045..1655) ---
    sx0, sx1 = 1045, 1655  # w = 610 px
    scx = (sx0 + sx1) / 2.0
    y_glue0, y_glue1 = 246, 294
    y_s1_0, y_s1_1 = 294, 434    # Side A (90 mm)
    y_top0, y_top1 = 434, 718    # Hero Showcase Top (140 mm)
    y_s2_0, y_s2_1 = 718, 858    # Side B (90 mm)
    y_bot0, y_bot1 = 858, 1086   # Base Panel (140 mm)

    # Top adhesive seam tab
    draw_glue_tab(
        sleeve_lyr,
        [(sx0 + 24, y_glue0), (sx1 - 24, y_glue0), (sx1, y_glue1), (sx0, y_glue1)],
        label="ADHESIVE SEAM TAB (25 mm)",
    )

    # Side Wall A (Whisper Aqua fine horizontal pinstripe)
    draw_pinstripe_panel(sleeve_lyr, (sx0, y_s1_0, sx1, y_s1_1), PALETTE["aqua"], PALETTE["aqua_pale"], stripe_w=12, orientation="horizontal", paper_seed=220)
    ds = ImageDraw.Draw(sleeve_lyr)
    ds.rounded_rectangle([sx0 + 52, y_s1_0 + 42, sx1 - 52, y_s1_1 - 42], radius=24, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 230), width=2)
    draw_text_centered(df, scx, (y_s1_0 + y_s1_1) / 2.0, COPY_FRESHNESS, font_epilogue(13, "Bold"), PALETTE["espresso"])

    # Hero Top Showcase Panel (Blush Pearl couture pinstripe + Lace + Foil Crest + Frosted Window!)
    draw_pinstripe_panel(sleeve_lyr, (sx0, y_top0, sx1, y_top1), PALETTE["blush"], PALETTE["alabaster"], stripe_w=16, orientation="vertical", hairline_col=PALETTE["blush_mid"], paper_seed=222)
    # Rose ribbon lockup accent stripe along top & bottom edges of showcase panel
    ds.rectangle([sx0, y_top0, sx1, y_top0 + 22], fill=(*PALETTE["rose_deep"], 255))
    ds.rectangle([sx0, y_top1 - 22, sx1, y_top1], fill=(*PALETTE["rose_deep"], 255))
    draw_scalloped_lace(sleeve_lyr, sx0, sx1, y_top0 + 22, count=18, fill=PALETTE["rose_deep"], outline=PALETTE["gold_hi"], dot_fill=PALETTE["alabaster"], direction="down", depth_ratio=0.42, outline_w=2)
    draw_scalloped_lace(sleeve_lyr, sx0, sx1, y_top1 - 22, count=18, fill=PALETTE["rose_deep"], outline=PALETTE["gold_hi"], dot_fill=PALETTE["alabaster"], direction="up", depth_ratio=0.42, outline_w=2)

    # Left half of Top Showcase: Couture Gold-Framed Medallion Crest
    mcx, mcy = sx0 + 188, (y_top0 + y_top1) / 2.0
    ds.rounded_rectangle([mcx - 144, mcy - 88, mcx + 144, mcy + 88], radius=26, fill=(*PALETTE["alabaster"], 250), outline=(*PALETTE["gold"], 245), width=3)
    ds.rounded_rectangle([mcx - 136, mcy - 80, mcx + 136, mcy + 80], radius=20, outline=(*PALETTE["blush_mid"], 230), width=1)
    logo_m = render_wish_logo_foil(56)
    foil_lyr.alpha_composite(logo_m, (int(mcx - logo_m.width / 2), int(mcy - 68)))
    draw_text_centered(df, mcx, mcy + 6, "SIGNATURE PASTRY COLLECTION", font_epilogue(10, "ExtraBold"), PALETTE["cyan_deep"], tracking=1.6)
    df.line([(mcx - 86, mcy + 22), (mcx + 86, mcy + 22)], fill=(*PALETTE["gold"], 200), width=1)
    draw_text_centered(df, mcx, mcy + 48, COPY_SLOGAN, font_display(24), PALETTE["rose_deep"])

    # Right half of Top Showcase: Frosted Arch Peek Window (for Tarts & Cinnamon Rolls!)
    draw_frosted_arch_window(
        sleeve_lyr,
        sx1 - 142,
        (y_top0 + y_top1) / 2.0 + 2,
        166,
        156,
        frame_col=PALETTE["rose_deep"],
        gold_trim=True,
        with_star_accent=True,
        sill_col=None,
    )

    # Side Wall B (Whisper Aqua pinstripe + Storage & Web pill)
    draw_pinstripe_panel(sleeve_lyr, (sx0, y_s2_0, sx1, y_s2_1), PALETTE["aqua"], PALETTE["aqua_pale"], stripe_w=12, orientation="horizontal", paper_seed=224)
    ds.rounded_rectangle([sx0 + 78, y_s2_0 + 42, sx1 - 78, y_s2_1 - 42], radius=24, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 230), width=2)
    draw_text_centered(df, scx, (y_s2_0 + y_s2_1) / 2.0, f"{COPY_STORAGE}   •   {COPY_WEB}", font_epilogue(13, "Bold"), PALETTE["cyan_deep"])

    # Bottom Base Panel (Alabaster architectural colophon)
    base_p = make_paper_canvas(sx1 - sx0, y_bot1 - y_bot0, PALETTE["alabaster"], grain_amp=1.4, linen_amp=0.6, seed=226)
    sleeve_lyr.alpha_composite(base_p, (sx0, y_bot0))
    ds.rectangle([sx0 + 22, y_bot0 + 18, sx1 - 22, y_bot1 - 18], outline=(*PALETTE["gold"], 190), width=2)
    draw_text_centered(df, scx, y_bot0 + 50, "MAISON WISH PASTRY  •  ARTISANAL BAKERY", font_epilogue(12, "ExtraBold"), PALETTE["rose_deep"], tracking=2.0)
    draw_text_centered(df, scx, y_bot0 + 82, COPY_ADDRESS, font_epilogue(13, "Bold"), PALETTE["espresso"], tracking=0.8)
    draw_text_centered(df, scx, y_bot0 + 108, f"{COPY_HOURS}   •   {COPY_WEB}", font_epilogue(12, "SemiBold"), PALETTE["cyan_deep"])
    draw_text_centered(df, scx, y_bot0 + 140, "Allergens: Contains Wheat, Dairy, Eggs & Tree Nuts. Store chilled for optimal glaze.", font_epilogue(11, "Medium"), PALETTE["taupe"])
    # Clean Production Date & Batch Stamp
    ds.rounded_rectangle([scx - 165, y_bot0 + 160, scx + 165, y_bot1 - 30], radius=10, fill=(*PALETTE["ivory"], 255), outline=(*PALETTE["blush_mid"], 220), width=1)
    draw_text_centered(df, scx, y_bot0 + 180, "BAKED FRESH: ____ / ____ / 2026     •     ENJOY WITHIN 48H", font_epilogue(10, "Bold"), PALETTE["espresso"])

    # --- TECHNICAL GUIDES & DIMENSIONS ---
    dg = ImageDraw.Draw(guide_lyr)
    draw_section_label_pill(dg, 118, 192, "INNER PASTRY TRAY  •  BUTTERCREAM LINEN", bg=PALETTE["buttercream"], fg=PALETTE["espresso"])
    draw_section_label_pill(dg, 1045, 192, "OUTER COUTURE SLEEVE  •  BLUSH & AQUA", bg=PALETTE["blush"], fg=PALETTE["rose_deep"])

    # Tray Cut/Fold lines
    draw_dashed_rect(dg, (tx0, ty0, tx1, ty1), PALETTE["fold_line"], width=2)
    dg.rectangle([tx0, ty0 - wall, tx1, ty0], outline=(*PALETTE["cut_line"], 220), width=2)
    dg.rectangle([tx0, ty1, tx1, ty1 + wall], outline=(*PALETTE["cut_line"], 220), width=2)
    dg.rectangle([tx0 - wall, ty0, tx0, ty1], outline=(*PALETTE["cut_line"], 220), width=2)
    dg.rectangle([tx1, ty0, tx1 + wall, ty1], outline=(*PALETTE["cut_line"], 220), width=2)

    # Sleeve Cut/Fold lines
    dg.rectangle([sx0, y_s1_0, sx1, y_bot1], outline=(*PALETTE["cut_line"], 225), width=2)
    for fy in (y_s1_0, y_top0, y_s2_0, y_bot0):
        draw_dashed_line(dg, (sx0, fy), (sx1, fy), PALETTE["fold_line"], width=2)

    # Dimension arrows (positioned clear of corner LOCK glue tabs!)
    draw_dimension_arrow(dg, (tx0, ty1 + wall + 36), (tx1, ty1 + wall + 36), "220 mm", offset_label=(0, 16))
    draw_dimension_arrow(dg, (tx0 - wall - 34, ty0), (tx0 - wall - 34, ty1), "140 mm", offset_label=(-38, 0))
    draw_dimension_arrow(dg, (tx0 - wall, ty0 - 74), (tx0, ty0 - 74), "90 mm", offset_label=(0, -14))
    draw_dimension_arrow(dg, (sx1 + 28, y_top0), (sx1 + 28, y_top1), "140 mm", offset_label=(42, 0))
    draw_dimension_arrow(dg, (sx1 + 28, y_s1_0), (sx1 + 28, y_s1_1), "90 mm", offset_label=(38, 0))

    # --- RIGHT: 3D SLEEVE-AND-TRAY PREVIEW + CRAFT DETAILS CARD ---
    draw_iso_sleeve_box_card(preview_lyr, 1796, 236, 514, 434)

    cx0, cy0, cw, ch = 1796, 696, 514, 430
    dp = ImageDraw.Draw(preview_lyr)
    dp.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=18, fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["gold"], 210), width=2)
    dp.rounded_rectangle([cx0 + 8, cy0 + 8, cx0 + cw - 8, cy0 + ch - 8], radius=12, fill=(*PALETTE["ivory"], 255), outline=(*PALETTE["blush_mid"], 160), width=1)
    draw_text_centered(dp, cx0 + cw / 2, cy0 + 34, "COUTURE DESIGN HIGHLIGHTS", font_epilogue(12, "ExtraBold"), PALETTE["rose_deep"], tracking=1.8)
    dp.line([(cx0 + 38, cy0 + 54), (cx0 + cw - 38, cy0 + 54)], fill=(*PALETTE["gold"], 180), width=1)

    notes = [
        ("01", "Zero Clip-Art Refinement", "Replaced neon cyan & treble clefs with Blush/Aqua pinstripes"),
        ("02", "Greaseproof Buttercream Tray", "Food-safe PE-free barrier protects Cinnamon Roll & Tart glaze"),
        ("03", "Double Scalloped Porcelain Lace", "2x smooth scalloped borders trimmed with Champagne Gold"),
        ("04", "Rose Grosgrain Ribbon Lockup", "18 mm satin bow secures the slide-drawer unboxing ritual"),
    ]
    for idx, (num, head, desc) in enumerate(notes):
        ny = cy0 + 96 + idx * 82
        dp.ellipse([cx0 + 28, ny - 16, cx0 + 60, ny + 16], fill=(*PALETTE["rose_deep"], 255), outline=(*PALETTE["gold_hi"], 255), width=2)
        draw_text_centered(dp, cx0 + 44, ny, num, font_epilogue(12, "Bold"), PALETTE["alabaster"])
        draw_text_left(dp, cx0 + 76, ny - 10, head, font_epilogue(14, "Bold"), PALETTE["espresso"])
        draw_text_left(dp, cx0 + 76, ny + 12, desc, font_epilogue(11, "Medium"), PALETTE["taupe"])

    shadow_lyr = add_soft_drop_shadow(tray_lyr, offset=(0, 8), blur=12.0, opacity=0.14)
    shadow_lyr.alpha_composite(add_soft_drop_shadow(sleeve_lyr, offset=(0, 8), blur=12.0, opacity=0.14))

    header_footer = build_board_header_and_footer_layer(
        sheet_code="SIZE M • 02/06",
        title_en="Signature Pastry Sleeve & Tray",
        title_sub="Hộp Khay Trượt Pastry (Cinnamon Roll, Tart, Cookie) • Coordinated Pastel Aqua & Rose Ribbon Lockup",
        dimensions_badge="22 × 14 × 9 cm  (Pastry Combo)",
        materials=[
            "Outer Sleeve: 330gsm Ivory Cotton Board + Blush/Aqua Pinstripe & Gold Foil",
            "Inner Tray: 350gsm Buttercream Food-Safe Grease-Resistant Board + Gold Pull Notch",
            "Finishing: Frosted PET Arch Peek Window + 18mm Rose Satin Grosgrain Ribbon",
        ],
        swatches=[
            ("Blush", PALETTE["blush"]),
            ("Aqua", PALETTE["aqua"]),
            ("Buttercream", PALETTE["buttercream"]),
            ("Rose", PALETTE["rose_deep"]),
            ("Gold Foil", PALETTE["gold"]),
            ("Teal Ink", PALETTE["cyan_deep"]),
        ],
    )

    return _export_board_sheet_and_psd(
        public_filename="packaging-size-m.png",
        sheet_filename="WISH_Print_02_SizeM_PastrySleeve_300dpi.png",
        psd_filename="WISH_Pkg_02_SizeM_PastrySleeve.psd",
        bg_layer=bg,
        artwork_groups=[
            ("Dieline_Paper_Shadows", [("Drop_Shadows", shadow_lyr, 0, 0, 255, True)]),
            ("Dieline_Inner_Tray", [("Buttercream_Pastry_Tray", tray_lyr, 0, 0, 255, True)]),
            ("Dieline_Outer_Sleeve", [("Couture_Blush_Aqua_Sleeve", sleeve_lyr, 0, 0, 255, True)]),
            ("Foil_and_Brand_Marks", [("Champagne_Foil_and_Copy", foil_lyr, 0, 0, 255, True)]),
            ("Dieline_Cut_Fold_Guides", [("Cut_Fold_and_Dimensions", guide_lyr, 0, 0, 255, True)]),
            ("Assembly_3D_Preview", [("Isometric_Sleeve_and_Notes", preview_lyr, 0, 0, 255, True)]),
        ],
        header_footer_layer=header_footer,
    )


# ===========================================================================
# 03. SIZE S (PETITE CAKE CUBE 12×12×10) & SIZE XS (BOUTIQUE CARRY BAG 15×10×20)
# ===========================================================================


def build_size_s_and_xs() -> Dict[str, object]:
    bg = build_board_background_layer(seed=303)

    size_s_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    size_xs_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    foil_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    guide_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    preview_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))

    df = ImageDraw.Draw(foil_lyr)

    # =======================================================================
    # LEFT HALF: SIZE S — PETITE CAKE CUBE (12 × 12 × 10 cm)
    # =======================================================================
    scx, scy = 610, 668
    cw = 228   # 120 mm
    ch = 188   # 100 mm
    lid_h = 156
    bx0, by0 = scx - cw // 2, scy - cw // 2
    bx1, by1 = bx0 + cw, by0 + cw

    # Base floor: Soft Buttercream linen (NO toxic lime green!)
    base_s = make_paper_canvas(cw, cw, PALETTE["buttercream"], grain_amp=1.5, linen_amp=0.8, seed=310)
    size_s_lyr.alpha_composite(base_s, (bx0, by0))
    ds = ImageDraw.Draw(size_s_lyr)
    ds.rectangle([bx0 + 12, by0 + 12, bx1 - 12, by1 - 12], outline=(*PALETTE["gold"], 185), width=2)
    wm_s = render_brand_vector("W_STAR_MARK", 54, fill=PALETTE["gold"])
    wm_s.putalpha(wm_s.getchannel("A").point(lambda a: int(a * 0.58)))
    foil_lyr.alpha_composite(wm_s, (int(scx - wm_s.width / 2), int(scy - wm_s.height / 2 - 10)))
    draw_text_centered(df, scx, scy + 42, "120 × 120 mm BASE", font_epilogue(10, "Bold"), PALETTE["taupe"], tracking=1.0)

    # Top Wall (Back Wall — Blush Pearl fine pinstripe + 48h Care Cartouche)
    draw_pinstripe_panel(size_s_lyr, (bx0, by0 - ch, bx1, by0), PALETTE["blush"], PALETTE["alabaster"], stripe_w=12, orientation="vertical", paper_seed=311)
    ds.rounded_rectangle([bx0 + 14, by0 - ch + 26, bx1 - 14, by0 - 20], radius=14, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 220), width=2)
    draw_text_centered(df, scx, by0 - ch + 52, "PETITE CAKE CARE", font_epilogue(10, "ExtraBold"), PALETTE["rose_deep"], tracking=1.4)
    draw_text_centered(df, scx, by0 - ch + 78, "Handcrafted Fresh Daily", font_epilogue(11, "Bold"), PALETTE["espresso"])
    draw_text_centered(df, scx, by0 - ch + 96, "Best Enjoyed Within 48 Hours", font_epilogue(10, "Bold"), PALETTE["rose_deep"])
    draw_text_centered(df, scx, by0 - ch + 122, COPY_STORAGE, font_epilogue(10, "SemiBold"), PALETTE["cyan_deep"])
    draw_text_centered(df, scx, by0 - ch + 144, COPY_WEB, font_epilogue(10, "Bold"), PALETTE["taupe"])

    # Top Hinged Lid above Back Wall + Gold Star Latch Tab!
    lid_y0 = by0 - ch - lid_h
    draw_maison_toile_panel(size_s_lyr, (bx0, lid_y0, bx1, by0 - ch), bg_col=PALETTE["blush"], ink_col=PALETTE["blush_deep"], accent_col=PALETTE["gold"], tile_size=64, seed=312)
    ds.rounded_rectangle([scx - 84, lid_y0 + 36, scx + 84, by0 - ch - 36], radius=16, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 235), width=2)
    logo_s = render_wish_logo_foil(42)
    foil_lyr.alpha_composite(logo_s, (int(scx - logo_s.width / 2), int(lid_y0 + 50)))
    draw_text_centered(df, scx, lid_y0 + 106, "PETITE EDITION", font_epilogue(9, "ExtraBold"), PALETTE["cyan_deep"], tracking=1.4)
    # Star tuck tab at very top of lid
    tuck_poly = [(bx0 + 34, lid_y0), (bx0 + 56, lid_y0 - 32), (bx1 - 56, lid_y0 - 32), (bx1 - 34, lid_y0)]
    ds.polygon(tuck_poly, fill=(*PALETTE["rose_deep"], 255))
    draw_star5(ds, scx, lid_y0 - 16, 10, (*PALETTE["gold_hi"], 255))

    # Bottom Wall (Front Showcase Wall — Blush pinstripe + Lace + Frosted Arch Window)
    draw_pinstripe_panel(size_s_lyr, (bx0, by1, bx1, by1 + ch), PALETTE["blush"], PALETTE["alabaster"], stripe_w=12, orientation="vertical", paper_seed=313)
    draw_scalloped_lace(size_s_lyr, bx0, bx1, by1 + ch - 16, count=9, fill=PALETTE["rose_deep"], outline=PALETTE["gold_hi"], dot_fill=PALETTE["alabaster"], direction="up", depth_ratio=0.38, outline_w=2)
    draw_frosted_arch_window(size_s_lyr, scx, by1 + 66, 98, 94, frame_col=PALETTE["rose_deep"], gold_trim=True, with_star_accent=True, sill_col=None)
    ds.rounded_rectangle([bx0 + 18, by1 + 124, bx1 - 18, by1 + 154], radius=12, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 220), width=1)
    draw_text_centered(df, scx, by1 + 139, COPY_SLOGAN, font_display(17), PALETTE["rose_deep"])

    # Left & Right Walls (Whisper Aqua delicate pastel gingham + brand crests)
    for lx0, lx1, is_left in ((bx0 - ch, bx0, True), (bx1, bx1 + ch, False)):
        draw_gingham_panel(size_s_lyr, (lx0, by0, lx1, by1), PALETTE["alabaster"], PALETTE["aqua"], cell=16, paper_seed=315 if is_left else 316)
        cx_w = (lx0 + lx1) / 2.0
        ds.rounded_rectangle([cx_w - 64, scy - 68, cx_w + 64, scy + 68], radius=16, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 230), width=2)
        if is_left:
            wm_l = render_brand_vector("WISH_WORDMARK", 32, fill=PALETTE["rose_deep"])
            foil_lyr.alpha_composite(wm_l, (int(cx_w - wm_l.width / 2), int(scy - 36)))
            draw_text_centered(df, cx_w, scy + 18, "EST. 2026", font_epilogue(10, "ExtraBold"), PALETTE["cyan_deep"], tracking=1.4)
            draw_text_centered(df, cx_w, scy + 38, "GÒ VẤP, SAIGON", font_epilogue(9, "Bold"), PALETTE["espresso"])
        else:
            wm_r = render_brand_vector("W_STAR_MARK", 42, foil=True)
            foil_lyr.alpha_composite(wm_r, (int(cx_w - wm_r.width / 2), int(scy - 42)))
            draw_text_centered(df, cx_w, scy + 22, "MINI CAKES", font_epilogue(10, "ExtraBold"), PALETTE["rose_deep"], tracking=1.2)
            draw_text_centered(df, cx_w, scy + 40, "Tux Cat • Mewi", font_epilogue(10, "SemiBold"), PALETTE["taupe"])
        # Side corner dust tabs
        if is_left:
            draw_glue_tab(size_s_lyr, [(lx0 + 20, by0), (lx1, by0), (lx1, by0 - 44), (lx0 + 44, by0 - 44)], label="TAB")
            draw_glue_tab(size_s_lyr, [(lx0 + 20, by1), (lx1, by1), (lx1, by1 + 44), (lx0 + 44, by1 + 44)], label="TAB")
        else:
            draw_glue_tab(size_s_lyr, [(lx0, by0), (lx1 - 20, by0), (lx1 - 44, by0 - 44), (lx0, by0 - 44)], label="TAB")
            draw_glue_tab(size_s_lyr, [(lx0, by1), (lx1 - 20, by1), (lx1 - 44, by1 + 44), (lx0, by1 + 44)], label="TAB")

    # =======================================================================
    # RIGHT HALF: SIZE XS — BOUTIQUE CARRY BAG (15 × 10 × 20 cm)
    # =======================================================================
    bag_x0 = 1268
    bag_y0 = 368
    bw_front = 282   # 150 mm
    bw_gusset = 188  # 100 mm
    bh_body = 382    # 200 mm
    cuff_h = 66
    bot_bag_h = 122
    bag_y1 = bag_y0 + bh_body
    bag_y_bot = bag_y1 + bot_bag_h

    # Panel widths: Front(282) + Gusset1(188) + Back(282) + Gusset2(188) = 940 px -> x = 1268..2208 + Glue Tab(44)
    p_defs = [
        ("front", bag_x0, bag_x0 + bw_front),
        ("gusset1", bag_x0 + bw_front, bag_x0 + bw_front + bw_gusset),
        ("back", bag_x0 + bw_front + bw_gusset, bag_x0 + 2 * bw_front + bw_gusset),
        ("gusset2", bag_x0 + 2 * bw_front + bw_gusset, bag_x0 + 2 * bw_front + 2 * bw_gusset),
    ]

    dxs = ImageDraw.Draw(size_xs_lyr)
    for kind, px0, px1 in p_defs:
        pcx = (px0 + px1) / 2.0
        if kind in ("front", "back"):
            # Twisted Rose Grosgrain Rope Handle arching cleanly above top edge!
            hx0, hx1 = pcx - 66, pcx + 66
            # Outer dark rose shadow + inner twisted grosgrain texture + gold sheen
            dxs.arc([hx0, bag_y0 - 118, hx1, bag_y0 + 36], 180, 360, fill=(*PALETTE["rose_velvet"], 255), width=11)
            dxs.arc([hx0 + 2, bag_y0 - 116, hx1 - 2, bag_y0 + 34], 180, 360, fill=(*PALETTE["rose_deep"], 255), width=7)
            dxs.arc([hx0 + 4, bag_y0 - 114, hx1 - 4, bag_y0 + 32], 180, 360, fill=(*PALETTE["blush_mid"], 230), width=2)

            # Main Body: Whisper Aqua & Alabaster Fine Pinstripe
            draw_pinstripe_panel(size_xs_lyr, (px0, bag_y0, px1, bag_y1), PALETTE["alabaster"], PALETTE["aqua"], stripe_w=13, orientation="vertical", hairline_col=PALETTE["aqua_mid"], paper_seed=330 if kind == "front" else 331)

            # Reinforced Blush Pearl Scalloped Turnover Cuff at Top
            dxs.rectangle([px0, bag_y0, px1, bag_y0 + cuff_h], fill=(*PALETTE["blush"], 255))
            dxs.line([(px0, bag_y0 + 6), (px1, bag_y0 + 6)], fill=(*PALETTE["gold"], 210), width=2)
            draw_scalloped_lace(size_xs_lyr, px0, px1, bag_y0 + cuff_h, count=9, fill=PALETTE["blush"], outline=PALETTE["gold"], dot_fill=PALETTE["rose_deep"], direction="down", depth_ratio=0.40, outline_w=2)

            # Twin Metallic Champagne Brass Eyelets / Grommets
            for gx in (hx0 + 4, hx1 - 4):
                gy = bag_y0 + 32
                dxs.ellipse([gx - 11, gy - 11, gx + 11, gy + 11], fill=(*PALETTE["gold_lo"], 255))
                dxs.ellipse([gx - 9, gy - 9, gx + 9, gy + 9], fill=(*PALETTE["gold_hi"], 255))
                dxs.ellipse([gx - 5, gy - 5, gx + 5, gy + 5], fill=(*PALETTE["espresso"], 255))

            if kind == "front":
                # Upper crown foil WISH logo
                l_bag = render_wish_logo_foil(46)
                foil_lyr.alpha_composite(l_bag, (int(pcx - l_bag.width / 2), bag_y0 + cuff_h + 22))
                # Signature Frosted Arch & Star Display Window (ZERO winged heart!)
                draw_frosted_arch_window(size_xs_lyr, pcx, bag_y0 + cuff_h + 158, 128, 134, frame_col=PALETTE["rose_deep"], gold_trim=True, with_star_accent=True, sill_col=PALETTE["blush"])
                # Crisp Alabaster slogan cartouche below window
                dxs.rounded_rectangle([px0 + 20, bag_y1 - 66, px1 - 20, bag_y1 - 24], radius=16, fill=(*PALETTE["alabaster"], 250), outline=(*PALETTE["gold"], 235), width=2)
                draw_text_centered(df, pcx, bag_y1 - 45, COPY_SLOGAN, font_display(21), PALETTE["rose_deep"])
            else:
                # Back Face: Clean Luxury Atelier Care & Provenance Plaque (ZERO "with 5 days" typo!)
                dxs.rounded_rectangle([px0 + 20, bag_y0 + cuff_h + 28, px1 - 20, bag_y1 - 26], radius=18, fill=(*PALETTE["alabaster"], 250), outline=(*PALETTE["gold"], 235), width=2)
                dxs.rounded_rectangle([px0 + 27, bag_y0 + cuff_h + 35, px1 - 27, bag_y1 - 33], radius=13, outline=(*PALETTE["blush_mid"], 220), width=1)
                wm_b = render_brand_vector("W_STAR_MARK", 40, foil=True)
                foil_lyr.alpha_composite(wm_b, (int(pcx - wm_b.width / 2), bag_y0 + cuff_h + 46))
                draw_text_centered(df, pcx, bag_y0 + cuff_h + 104, "MAISON WISH PASTRY", font_epilogue(11, "ExtraBold"), PALETTE["rose_deep"], tracking=1.6)
                df.line([(px0 + 48, bag_y0 + cuff_h + 118), (px1 - 48, bag_y0 + cuff_h + 118)], fill=(*PALETTE["gold"], 180), width=1)
                draw_text_centered(df, pcx, bag_y0 + cuff_h + 140, "Handcrafted Fresh Daily", font_epilogue(12, "Bold"), PALETTE["espresso"])
                draw_text_centered(df, pcx, bag_y0 + cuff_h + 160, "Best Enjoyed Within 48 Hours", font_epilogue(11, "Bold"), PALETTE["rose_deep"])
                draw_text_centered(df, pcx, bag_y0 + cuff_h + 188, COPY_STORAGE, font_epilogue(11, "SemiBold"), PALETTE["cyan_deep"])
                draw_text_centered(df, pcx, bag_y0 + cuff_h + 216, "EST. 2026 • PHAN HUY ÍCH", font_epilogue(10, "Bold"), PALETTE["espresso"])
                draw_text_centered(df, pcx, bag_y0 + cuff_h + 234, "GÒ VẤP, SAIGON", font_epilogue(10, "Bold"), PALETTE["espresso"])
                draw_text_centered(df, pcx, bag_y0 + cuff_h + 258, COPY_WEB, font_epilogue(11, "Bold"), PALETTE["cyan_deep"], tracking=0.8)
        else:
            # Side Gussets: Blush Pearl Maison Toile lining
            draw_maison_toile_panel(size_xs_lyr, (px0, bag_y0, px1, bag_y1), bg_col=PALETTE["blush"], ink_col=PALETTE["blush_deep"], accent_col=PALETTE["gold"], tile_size=76, seed=340 if kind == "gusset1" else 341)
            dxs.rectangle([px0, bag_y0, px1, bag_y0 + cuff_h], fill=(*PALETTE["rose_deep"], 255))
            draw_scalloped_lace(size_xs_lyr, px0, px1, bag_y0 + cuff_h, count=6, fill=PALETTE["rose_deep"], outline=PALETTE["gold_hi"], dot_fill=PALETTE["alabaster"], direction="down", depth_ratio=0.40, outline_w=2)
            wm_g = render_brand_vector("W_STAR_MARK", 42, foil=True)
            foil_lyr.alpha_composite(wm_g, (int(pcx - wm_g.width / 2), int(bag_y0 + bh_body * 0.52)))

        # Bottom Gusset Base Fold Flaps (Buttercream reinforced card)
        dxs.rectangle([px0, bag_y1, px1, bag_y_bot], fill=(*PALETTE["buttercream"], 255))
        dxs.line([(px0, bag_y1 - 12), (px1, bag_y1 - 12)], fill=(*PALETTE["gold"], 220), width=2)

    # Rightmost Bag Side Glue Tab
    bag_right = p_defs[-1][2]
    draw_glue_tab(
        size_xs_lyr,
        [(bag_right, bag_y0), (bag_right + 42, bag_y0 + 18), (bag_right + 42, bag_y_bot - 18), (bag_right, bag_y_bot)],
        label="GLUE",
    )
    draw_text_centered(df, bag_x0 + bw_front / 2, bag_y1 + bot_bag_h / 2, "REINFORCED BASE • 150 × 100 mm", font_epilogue(10, "Bold"), PALETTE["taupe"])

    # --- TECHNICAL DIELINES, DIVIDER, DIMENSIONS & 3D CORNER PREVIEWS ---
    dg = ImageDraw.Draw(guide_lyr)
    # Center vertical couture gold divider separating Size S and Size XS
    dg.line([(1186, 196), (1186, 1144)], fill=(*PALETTE["gold"], 170), width=2)
    draw_sparkle4(dg, 1186, 668, 9, (*PALETTE["gold"], 235))

    draw_section_label_pill(dg, 92, 192, "SIZE S  •  PETITE CAKE CUBE (12 × 12 × 10 CM)", bg=PALETTE["blush"], fg=PALETTE["rose_deep"])
    draw_section_label_pill(dg, 1228, 192, "SIZE XS  •  BOUTIQUE CARRY BAG (15 × 10 × 20 CM)", bg=PALETTE["aqua"], fg=PALETTE["cyan_deep"])

    # Size S cut/fold strokes
    draw_dashed_rect(dg, (bx0, by0, bx1, by1), PALETTE["fold_line"], width=2)
    dg.rectangle([bx0, by0 - ch, bx1, by0], outline=(*PALETTE["cut_line"], 220), width=2)
    dg.rectangle([bx0, lid_y0, bx1, by0 - ch], outline=(*PALETTE["cut_line"], 220), width=2)
    draw_dashed_line(dg, (bx0, by0 - ch), (bx1, by0 - ch), PALETTE["fold_line"], width=2)
    draw_dashed_line(dg, (bx0, lid_y0), (bx1, lid_y0), PALETTE["fold_line"], width=2)
    dg.rectangle([bx0, by1, bx1, by1 + ch], outline=(*PALETTE["cut_line"], 220), width=2)
    dg.rectangle([bx0 - ch, by0, bx0, by1], outline=(*PALETTE["cut_line"], 220), width=2)
    dg.rectangle([bx1, by0, bx1 + ch, by1], outline=(*PALETTE["cut_line"], 220), width=2)

    # Size S dimensions
    draw_dimension_arrow(dg, (bx0, by1 + ch + 30), (bx1, by1 + ch + 30), "120 mm", offset_label=(0, 16))
    draw_dimension_arrow(dg, (bx1 + ch + 28, by0), (bx1 + ch + 28, by1), "120 mm", offset_label=(40, 0))
    draw_dimension_arrow(dg, (bx1, by0 - ch - 22), (bx1 + ch, by0 - ch - 22), "100 mm", offset_label=(0, -14))

    # Size XS cut/fold strokes + gusset center crease lines
    dg.rectangle([bag_x0, bag_y0, bag_right, bag_y_bot], outline=(*PALETTE["cut_line"], 220), width=2)
    draw_dashed_line(dg, (bag_x0, bag_y0 + cuff_h), (bag_right, bag_y0 + cuff_h), PALETTE["fold_line"], width=1)
    draw_dashed_line(dg, (bag_x0, bag_y1), (bag_right, bag_y1), PALETTE["fold_line"], width=2)
    for kind, px0, px1 in p_defs:
        if px0 > bag_x0:
            draw_dashed_line(dg, (px0, bag_y0), (px0, bag_y_bot), PALETTE["fold_line"], width=2)
        if kind.startswith("gusset"):
            mid_g = (px0 + px1) / 2.0
            draw_dashed_line(dg, (mid_g, bag_y0), (mid_g, bag_y_bot), PALETTE["fold_line"], width=1, dash=5, gap=5)
            # Gusset bottom V-fold creases
            draw_dashed_line(dg, (px0, bag_y1), (mid_g, bag_y_bot), PALETTE["fold_line"], width=1)
            draw_dashed_line(dg, (px1, bag_y1), (mid_g, bag_y_bot), PALETTE["fold_line"], width=1)

    # Size XS dimensions
    draw_dimension_arrow(dg, (bag_x0, bag_y_bot + 32), (bag_x0 + bw_front, bag_y_bot + 32), "150 mm FRONT", offset_label=(0, 16))
    draw_dimension_arrow(dg, (bag_x0 + bw_front, bag_y_bot + 32), (bag_x0 + bw_front + bw_gusset, bag_y_bot + 32), "100 mm", offset_label=(0, 16))
    draw_dimension_arrow(dg, (bag_x0 - 30, bag_y0), (bag_x0 - 30, bag_y1), "200 mm", offset_label=(-38, 0))

    # Clean Corner 3D Assembly Previews (in open bottom corners!)
    draw_iso_bag_and_cube_card(preview_lyr, 92, 876, 250, 260, mode="cube")
    draw_iso_bag_and_cube_card(preview_lyr, 2036, 902, 270, 238, mode="bag")

    # Compact Uncrossed Feature Badges under Size XS left-bottom
    draw_feature_badge_card(dg, 1268, 964, 738, 68, "01", "Brass Grommets & Twisted Rose Grosgrain Handles", "5 mm satin cord rope • 3 kg boutique load rated • zero plastic clip-ins")
    draw_feature_badge_card(dg, 1268, 1046, 738, 68, "02", "Frosted Arch & Star Window + 48-Hour Freshness Plaque", "Replaces legacy winged heart & typo with crisp Epilogue care copy")

    shadow_lyr = add_soft_drop_shadow(size_s_lyr, offset=(0, 8), blur=12.0, opacity=0.14)
    shadow_lyr.alpha_composite(add_soft_drop_shadow(size_xs_lyr, offset=(0, 8), blur=12.0, opacity=0.14))

    header_footer = build_board_header_and_footer_layer(
        sheet_code="S & XS • 03/06",
        title_en="Petite Cake Cube (S) & Boutique Carry Bag (XS)",
        title_sub="Hộp Bánh Mini Vuông Size S & Túi Xách Quà Tặng Size XS • Twisted Grosgrain Handles & Frosted Arch Window",
        dimensions_badge="S: 12×12×10 cm  •  XS: 15×10×20 cm",
        materials=[
            "Size S: 330gsm Ivory/Buttercream Linen Board + Blush Toile Lid & Gold Star Tab",
            "Size XS: 280gsm Aqua Pinstripe Art Card + Blush Scalloped Turnover Cuff",
            "Hardware: Champagne Brass Grommets + 5mm Twisted Rose Grosgrain Rope Handles",
        ],
        swatches=V3_CORE_SWATCHES,
    )

    return _export_board_sheet_and_psd(
        public_filename="packaging-size-s-xs.png",
        sheet_filename="WISH_Print_03_SizeS_XS_CubeAndBag_300dpi.png",
        psd_filename="WISH_Pkg_03_SizeS_XS_CubeAndBag.psd",
        bg_layer=bg,
        artwork_groups=[
            ("Dieline_Paper_Shadows", [("Drop_Shadows", shadow_lyr, 0, 0, 255, True)]),
            ("Dieline_Size_S_Cube", [("Petite_Cake_Cube_S", size_s_lyr, 0, 0, 255, True)]),
            ("Dieline_Size_XS_Bag", [("Boutique_Carry_Bag_XS", size_xs_lyr, 0, 0, 255, True)]),
            ("Foil_and_Brand_Marks", [("Champagne_Foil_and_Copy", foil_lyr, 0, 0, 255, True)]),
            ("Dieline_Cut_Fold_Guides", [("Cut_Fold_and_Dimensions", guide_lyr, 0, 0, 255, True)]),
            ("Assembly_3D_Preview", [("Isometric_Cube_and_Bag", preview_lyr, 0, 0, 255, True)]),
        ],
        header_footer_layer=header_footer,
    )


# ===========================================================================
# 04. CIP — A4 COUTURE PRESENTATION FOLDER (22 × 31 cm Closed / 44 × 31 cm Open)
# ===========================================================================


def build_cip_folder() -> Dict[str, object]:
    bg = build_board_background_layer(seed=404)

    out_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    in_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    foil_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    guide_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))

    df = ImageDraw.Draw(foil_lyr)

    # Exact A4 Folder Spread geometry (440 x 310 mm -> 990 x 698 px each spread!)
    pw = 488
    spine = 14
    fh = 698
    y0 = 248
    y1 = y0 + fh

    # --- LEFT SPREAD: OUTSIDE (BACK COVER + SPINE + FRONT COVER) ---
    ox0 = 114
    o_sp0 = ox0 + pw
    o_sp1 = o_sp0 + spine
    ox1 = o_sp1 + pw

    # Back Cover (Left: Warm Porcelain Ivory Cotton Board — calm luxury contrast!)
    back_cv = make_paper_canvas(pw, fh, PALETTE["alabaster"], grain_amp=1.6, linen_amp=0.8, seed=410)
    out_lyr.alpha_composite(back_cv, (ox0, y0))
    do = ImageDraw.Draw(out_lyr)
    do.rectangle([ox0 + 22, y0 + 22, o_sp0 - 22, y1 - 22], outline=(*PALETTE["gold"], 190), width=2)
    do.rectangle([ox0 + 30, y0 + 30, o_sp0 - 30, y1 - 30], outline=(*PALETTE["blush_mid"], 180), width=1)

    bcx = (ox0 + o_sp0) / 2.0
    wm_back = render_brand_vector("W_STAR_MARK", 72, foil=True)
    foil_lyr.alpha_composite(wm_back, (int(bcx - wm_back.width / 2), y0 + 188))
    draw_text_centered(df, bcx, y0 + 292, "MAISON WISH PASTRY", font_epilogue(13, "ExtraBold"), PALETTE["rose_deep"], tracking=2.6)
    df.line([(bcx - 86, y0 + 314), (bcx + 86, y0 + 314)], fill=(*PALETTE["gold"], 195), width=1)
    draw_text_centered(df, bcx, y0 + 344, "The Sweet Revenge of an Adult", font_display(28), PALETTE["espresso"])

    # Clean upright bottom colophon on back cover
    draw_text_centered(df, bcx, y1 - 122, COPY_ADDRESS, font_epilogue(11, "Bold"), PALETTE["espresso"], tracking=0.8)
    draw_text_centered(df, bcx, y1 - 98, COPY_HOURS, font_epilogue(11, "SemiBold"), PALETTE["taupe"], tracking=1.0)
    draw_text_centered(df, bcx, y1 - 72, f"{COPY_WEB}   •   {COPY_EMAIL}", font_epilogue(11, "Bold"), PALETTE["cyan_deep"])

    # Spine (Blush Pearl with subtle gold hairline)
    do.rectangle([o_sp0, y0, o_sp1, y1], fill=(*PALETTE["blush"], 255))

    # Front Cover (Right: Couture Blush Pearl Pinstripe + Deep Rose Scalloped Cornice + Upright Arched Crest!)
    draw_pinstripe_panel(out_lyr, (o_sp1, y0, ox1, y1), PALETTE["blush"], PALETTE["alabaster"], stripe_w=16, orientation="vertical", hairline_col=PALETTE["blush_mid"], paper_seed=412)
    # Top cornice band
    do.rectangle([o_sp1, y0, ox1, y0 + 78], fill=(*PALETTE["rose_deep"], 255))
    do.line([(o_sp1 + 20, y0 + 18), (ox1 - 20, y0 + 18)], fill=(*PALETTE["gold_hi"], 220), width=2)
    draw_scalloped_lace(out_lyr, o_sp1, ox1, y0 + 78, count=12, fill=PALETTE["rose_deep"], outline=PALETTE["gold_hi"], dot_fill=PALETTE["alabaster"], direction="down", depth_ratio=0.42, outline_w=2)

    fcx = (o_sp1 + ox1) / 2.0
    # Lower Whisper Aqua satin accent band
    do.rectangle([o_sp1, y1 - 122, ox1, y1 - 52], fill=(*PALETTE["aqua"], 255))
    do.line([(o_sp1, y1 - 122), (ox1, y1 - 122)], fill=(*PALETTE["gold"], 220), width=2)
    do.line([(o_sp1, y1 - 52), (ox1, y1 - 52)], fill=(*PALETTE["gold"], 220), width=2)
    draw_text_centered(df, fcx, y1 - 87, "BRAND DOSSIER & GIFT CARE GUIDE", font_epilogue(12, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.2)

    # Central Sculpted Arched Maison Crest on Front Cover (100% UPRIGHT!)
    aw, ah = 336, 366
    ax0, ay0 = int(fcx - aw / 2), y0 + 162
    ax1, ay1 = ax0 + aw, ay0 + ah
    r_arch = aw // 2
    # Outer Gold Frame
    do.pieslice([ax0 - 6, ay0 - 6, ax1 + 6, ay0 + aw + 6], 180, 360, fill=(*PALETTE["gold"], 255))
    do.rectangle([ax0 - 6, ay0 + r_arch, ax1 + 6, ay1 + 6], fill=(*PALETTE["gold"], 255))
    # Alabaster Plaque Fill
    do.pieslice([ax0, ay0, ax1, ay0 + aw], 180, 360, fill=(*PALETTE["alabaster"], 255))
    do.rectangle([ax0, ay0 + r_arch, ax1, ay1], fill=(*PALETTE["alabaster"], 255))
    # Inner Blush hairline
    do.arc([ax0 + 10, ay0 + 10, ax1 - 10, ay0 + aw - 10], 180, 360, fill=(*PALETTE["blush_mid"], 240), width=2)
    do.line([(ax0 + 10, ay0 + r_arch), (ax0 + 10, ay1 - 10), (ax1 - 10, ay1 - 10), (ax1 - 10, ay0 + r_arch)], fill=(*PALETTE["blush_mid"], 240), width=2)

    draw_sparkle4(df, fcx, ay0 + 54, 12, (*PALETTE["gold"], 245))
    logo_fc = render_wish_logo_foil(88)
    foil_lyr.alpha_composite(logo_fc, (int(fcx - logo_fc.width / 2), ay0 + 96))
    draw_text_centered(df, fcx, ay0 + 212, "HAUTE PÂTISSERIE  •  SAIGON", font_epilogue(12, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.0)
    df.line([(fcx - 94, ay0 + 234), (fcx + 94, ay0 + 234)], fill=(*PALETTE["gold"], 210), width=1)
    draw_text_centered(df, fcx, ay0 + 272, COPY_SLOGAN, font_display(27), PALETTE["rose_deep"])
    draw_text_centered(df, fcx, ay0 + 322, "EST. 2026", font_epilogue(11, "Bold"), PALETTE["taupe"], tracking=2.6)

    # --- RIGHT SPREAD: INSIDE (TOILE LINING + CURVED DIE-CUT POCKET & CARD SLITS) ---
    ix0 = 1288
    i_sp0 = ix0 + pw
    i_sp1 = i_sp0 + spine
    ix1 = i_sp1 + pw

    # Inside Left: Blush Pearl Maison Toile de Jouy
    draw_maison_toile_panel(in_lyr, (ix0, y0, i_sp0, y1), bg_col=PALETTE["blush"], ink_col=PALETTE["blush_deep"], accent_col=PALETTE["gold"], tile_size=92, seed=420)
    di = ImageDraw.Draw(in_lyr)
    il_cx = (ix0 + i_sp0) / 2.0
    di.rounded_rectangle([il_cx - 178, y0 + 240, il_cx + 178, y0 + 448], radius=22, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 235), width=2)
    di.rounded_rectangle([il_cx - 170, y0 + 248, il_cx + 170, y0 + 440], radius=16, outline=(*PALETTE["blush_mid"], 210), width=1)
    draw_text_centered(df, il_cx, y0 + 286, "WELCOME TO MAISON WISH", font_epilogue(11, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.0)
    draw_text_centered(df, il_cx, y0 + 330, COPY_SLOGAN, font_display(30), PALETTE["rose_deep"])
    draw_text_centered(df, il_cx, y0 + 372, "You don't need a special occasion", font_epilogue(12, "Medium"), PALETTE["espresso"])
    draw_text_centered(df, il_cx, y0 + 392, "to treat yourself to something sweet.", font_epilogue(12, "Medium"), PALETTE["espresso"])
    draw_text_centered(df, il_cx, y0 + 422, COPY_FRESHNESS, font_epilogue(9, "Bold"), PALETTE["taupe"])

    # Inside Spine
    di.rectangle([i_sp0, y0, i_sp1, y1], fill=(*PALETTE["ivory"], 255))

    # Inside Right: Whisper Aqua subtle pinstripe + Die-Cut Curved Pocket + Business Card Slit!
    draw_pinstripe_panel(in_lyr, (i_sp1, y0, ix1, y1), PALETTE["aqua_pale"], PALETTE["aqua"], stripe_w=16, orientation="vertical", paper_seed=422)
    # Pocket base (y = y1 - 242 .. y1) with elegant sweeping curve
    pkt_y = y1 - 246
    pts_pkt: List[Tuple[float, float]] = [(i_sp1, pkt_y + 34)]
    for k in range(32):
        t = k / 31.0
        px = i_sp1 + t * pw
        # Graceful S-curve dip across pocket mouth
        py = pkt_y + 34 * math.cos(t * math.pi) * 0.55 + 18 * (1.0 - t)
        pts_pkt.append((px, py))
    pts_pkt.extend([(ix1, y1), (i_sp1, y1)])
    di.polygon(pts_pkt, fill=(*PALETTE["alabaster"], 255))
    di.line(pts_pkt[:-2], fill=(*PALETTE["gold"], 245), width=3)
    # Side pocket glue flap extending right
    draw_glue_tab(in_lyr, [(ix1, pkt_y + 4), (ix1 + 36, pkt_y + 24), (ix1 + 36, y1 - 18), (ix1, y1)], label="GLUE")

    # Realistic inserted WISH Mini Business Card in Die-Cut Corner Slits!
    ir_cx = (i_sp1 + ix1) / 2.0
    card_w, card_h = 224, 134
    cx_card = ir_cx - card_w / 2
    cy_card = pkt_y + 72
    # Soft card shadow
    di.rounded_rectangle([cx_card + 3, cy_card + 5, cx_card + card_w + 3, cy_card + card_h + 5], radius=10, fill=(*PALETTE["espresso"], 28))
    di.rounded_rectangle([cx_card, cy_card, cx_card + card_w, cy_card + card_h], radius=10, fill=(*PALETTE["ivory"], 255), outline=(*PALETTE["gold"], 230), width=2)
    l_card = load_wish_logo_rgba(recolor=PALETTE["rose_deep"])
    lc_h = 34
    lc_w = int(round(l_card.width * (lc_h / l_card.height)))
    foil_lyr.alpha_composite(l_card.resize((lc_w, lc_h), Image.Resampling.LANCZOS), (int(ir_cx - lc_w / 2), int(cy_card + 22)))
    draw_text_centered(df, ir_cx, cy_card + 76, "PHAN HUY ÍCH, GÒ VẤP", font_epilogue(10, "Bold"), PALETTE["espresso"], tracking=1.0)
    draw_text_centered(df, ir_cx, cy_card + 96, COPY_WEB, font_epilogue(10, "Bold"), PALETTE["cyan_deep"])
    # Die-cut diagonal corner slits holding the card
    for sx_a, sy_a, sx_b, sy_b in (
        (cx_card - 10, cy_card + 24, cx_card + 24, cy_card - 10),
        (cx_card + card_w - 24, cy_card + card_h + 10, cx_card + card_w + 10, cy_card + card_h - 24),
    ):
        di.line([(sx_a, sy_a), (sx_b, sy_b)], fill=(*PALETTE["cut_line"], 225), width=2)

    # Top right subtle embossed emblem on inside right panel
    wm_ir = render_brand_vector("W_STAR_MARK", 46, fill=PALETTE["cyan_deep"])
    wm_ir.putalpha(wm_ir.getchannel("A").point(lambda a: int(a * 0.42)))
    foil_lyr.alpha_composite(wm_ir, (int(ir_cx - wm_ir.width / 2), y0 + 168))

    # --- TECHNICAL DIELINE CUTS, SCORES & CALLOUTS ---
    dg = ImageDraw.Draw(guide_lyr)
    draw_section_label_pill(dg, ox0, 192, "OUTSIDE SPREAD  •  BACK COVER + FRONT COVER (440 × 310 MM)", bg=PALETTE["blush"], fg=PALETTE["rose_deep"])
    draw_section_label_pill(dg, ix0, 192, "INSIDE SPREAD  •  MAISON TOILE + DIE-CUT POCKET", bg=PALETTE["aqua"], fg=PALETTE["cyan_deep"])

    for sx0, sp0, sp1, sx1 in ((ox0, o_sp0, o_sp1, ox1), (ix0, i_sp0, i_sp1, ix1)):
        dg.rectangle([sx0, y0, sx1, y1], outline=(*PALETTE["cut_line"], 225), width=2)
        draw_dashed_line(dg, (sp0, y0), (sp0, y1), PALETTE["fold_line"], width=2)
        draw_dashed_line(dg, (sp1, y0), (sp1, y1), PALETTE["fold_line"], width=2)
    draw_dashed_line(dg, (i_sp1, y1), (ix1, y1), PALETTE["fold_line"], width=2)

    # Dimensions & Callouts cleanly below spreads (y = 970..1130)
    draw_dimension_arrow(dg, (ox0, y1 + 32), (o_sp0, y1 + 32), "220 mm BACK", offset_label=(0, 16))
    draw_dimension_arrow(dg, (o_sp1, y1 + 32), (ox1, y1 + 32), "220 mm FRONT", offset_label=(0, 16))
    draw_dimension_arrow(dg, (ox0 - 34, y0), (ox0 - 34, y1), "310 mm", offset_label=(-36, 0))
    draw_dimension_arrow(dg, (ix0, y1 + 32), (ix1, y1 + 32), "445 mm OPEN SPREAD  (5 mm TWIN-SCORE SPINE)", offset_label=(0, 16))

    draw_feature_badge_card(dg, 114, 1048, 684, 68, "01", "100% Upright Couture Typography & Calm Ivory Palette", "Eliminates inverted lettering & neon cyan eye-strain completely")
    draw_feature_badge_card(dg, 836, 1048, 684, 68, "02", "5 mm Twin-Score Spine + Maison Toile Interior Lining", "Holds 25+ A4 dossier sheets cleanly without board cracking")
    draw_feature_badge_card(dg, 1558, 1048, 704, 68, "03", "Curved Die-Cut Presentation Pocket + Business Card Slits", "Precision diagonal corner slits fit 90 × 54 mm WISH Boutique Cards")

    shadow_lyr = add_soft_drop_shadow(out_lyr, offset=(0, 8), blur=12.0, opacity=0.14)
    shadow_lyr.alpha_composite(add_soft_drop_shadow(in_lyr, offset=(0, 8), blur=12.0, opacity=0.14))

    header_footer = build_board_header_and_footer_layer(
        sheet_code="CIP A4 • 04/06",
        title_en="A4 Couture Presentation Folder",
        title_sub="Bìa Hồ Sơ & Thiệp Quà Tặng A4 • Calm Porcelain Ivory, Blush Pinstripe, Foil Crest & Toile Interior",
        dimensions_badge="22 × 31 cm Closed  •  44.5 × 31 cm Open",
        materials=[
            "350gsm Archival Ivory Cotton Board with Soft-Touch Matte Velvet Lamination",
            "Front Arched Crest: Hot-Stamped Champagne Brass Foil (#C8A048) + Blind Deboss",
            "Inside Right: Die-Cut Curved Presentation Pocket + 90×54mm Business Card Slits",
        ],
        swatches=V3_CORE_SWATCHES,
    )

    return _export_board_sheet_and_psd(
        public_filename="cip-folder.png",
        sheet_filename="WISH_Print_04_CIP_Folder_A4_300dpi.png",
        psd_filename="WISH_Pkg_04_CIP_Folder_A4.psd",
        bg_layer=bg,
        artwork_groups=[
            ("Dieline_Paper_Shadows", [("Drop_Shadows", shadow_lyr, 0, 0, 255, True)]),
            ("Folder_Outside_Spread", [("Outside_Back_and_Front", out_lyr, 0, 0, 255, True)]),
            ("Folder_Inside_Spread", [("Inside_Toile_and_Pocket", in_lyr, 0, 0, 255, True)]),
            ("Foil_and_Brand_Marks", [("Champagne_Foil_and_Copy", foil_lyr, 0, 0, 255, True)]),
            ("Dieline_Cut_Fold_Guides", [("Cut_Fold_Dimensions_Pins", guide_lyr, 0, 0, 255, True)]),
        ],
        header_footer_layer=header_footer,
    )


# ===========================================================================
# 05. CIP — DL GIFT ENVELOPE (22 × 11 cm)
# ===========================================================================


def build_cip_envelope() -> Dict[str, object]:
    bg = build_board_background_layer(seed=505)

    dieline_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    mockup_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    foil_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    guide_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))

    df = ImageDraw.Draw(foil_lyr)

    # --- LEFT: UNFOLDED FLAT DL ENVELOPE DIELINE (220 × 110 mm -> 700 × 350 px) ---
    ec_x = 684
    ew, eh = 688, 344
    ex0, ey0 = ec_x - ew // 2, 506
    ex1, ey1 = ex0 + ew, ey0 + eh
    flap_h = 224
    bot_h = 190
    wing_w = 136

    dd = ImageDraw.Draw(dieline_lyr)
    # 1. Center Front Panel (Warm Porcelain Ivory cotton stock)
    env_body = make_paper_canvas(ew, eh, PALETTE["alabaster"], grain_amp=1.6, linen_amp=0.8, seed=510)
    dieline_lyr.alpha_composite(env_body, (ex0, ey0))
    dd.rectangle([ex0 + 18, ey0 + 18, ex1 - 18, ey1 - 18], outline=(*PALETTE["blush_mid"], 210), width=1)

    # 2. Left & Right Wing Flaps (Porcelain Ivory with tapered shoulders)
    wing_l = [(ex0, ey0), (ex0 - wing_w, ey0 + 48), (ex0 - wing_w, ey1 - 48), (ex0, ey1)]
    wing_r = [(ex1, ey0), (ex1 + wing_w, ey0 + 48), (ex1 + wing_w, ey1 - 48), (ex1, ey1)]
    dd.polygon(wing_l, fill=(*PALETTE["ivory"], 255))
    dd.polygon(wing_r, fill=(*PALETTE["ivory"], 255))
    # Subtle adhesive edge tabs on wings
    draw_glue_tab(dieline_lyr, [(ex0 - wing_w, ey0 + 48), (ex0 - wing_w + 30, ey0 + 38), (ex0 - wing_w + 30, ey1 - 38), (ex0 - wing_w, ey1 - 48)], label="")
    draw_glue_tab(dieline_lyr, [(ex1 + wing_w - 30, ey0 + 38), (ex1 + wing_w, ey0 + 48), (ex1 + wing_w, ey1 - 48), (ex1 + wing_w - 30, ey1 - 38)], label="")

    # 3. Bottom Flap (Tapered trapezoidal back flap)
    bot_poly = [(ex0, ey1), (ex1, ey1), (ex1 - 88, ey1 + bot_h), (ex0 + 88, ey1 + bot_h)]
    dd.polygon(bot_poly, fill=(*PALETTE["ivory"], 255))
    draw_text_centered(df, ec_x, ey1 + bot_h - 46, f"{COPY_ADDRESS}   •   {COPY_WEB}", font_epilogue(11, "Bold"), PALETTE["cyan_deep"], tracking=0.8)

    # 4. Top Pointed Euro-Flap with INTERIOR STRIPED FLAP LINER!
    apex = (ec_x, ey0 - flap_h)
    flap_outer = [(ex0, ey0), (ex0 + 34, ey0 - 44), (ec_x - 36, ey0 - flap_h + 12), (ec_x, ey0 - flap_h), (ec_x + 36, ey0 - flap_h + 12), (ex1 - 34, ey0 - 44), (ex1, ey0)]
    dd.polygon(flap_outer, fill=(*PALETTE["alabaster"], 255))

    # Build clipped interior striped liner (Whisper Aqua & Blush Pearl Parisian pinstripes!)
    liner_poly = [(ex0 + 24, ey0), (ex0 + 50, ey0 - 38), (ec_x - 24, ey0 - flap_h + 26), (ec_x, ey0 - flap_h + 18), (ec_x + 24, ey0 - flap_h + 26), (ex1 - 50, ey0 - 38), (ex1 - 24, ey0)]
    liner_mask = Image.new("L", (ew, flap_h + 10), 0)
    ImageDraw.Draw(liner_mask).polygon([(px - ex0, py - (ey0 - flap_h)) for px, py in liner_poly], fill=255)
    liner_pat = Image.new("RGBA", (ew, flap_h + 10), (0, 0, 0, 0))
    draw_pinstripe_panel(liner_pat, (0, 0, ew, flap_h + 10), PALETTE["aqua"], PALETTE["blush"], stripe_w=16, orientation="vertical", hairline_col=PALETTE["alabaster"], paper_seed=514)
    liner_pat.putalpha(liner_mask)
    dieline_lyr.alpha_composite(liner_pat, (ex0, ey0 - flap_h))
    # Gold outline on liner & scalloped lace along fold edge
    dd.line(liner_poly, fill=(*PALETTE["gold"], 230), width=2)
    draw_scalloped_lace(dieline_lyr, ex0 + 24, ex1 - 24, ey0, count=18, fill=PALETTE["alabaster"], outline=PALETTE["gold"], dot_fill=PALETTE["rose_deep"], direction="up", depth_ratio=0.38, outline_w=2)

    # Interior Flap Liner Ribbon Tag: "For You, With a Wish"
    dd.rounded_rectangle([ec_x - 148, ey0 - 118, ec_x + 148, ey0 - 66], radius=24, fill=(*PALETTE["alabaster"], 248), outline=(*PALETTE["gold"], 235), width=2)
    draw_text_centered(df, ec_x, ey0 - 92, "For You, With a Wish", font_display(28), PALETTE["rose_deep"])

    # Center Dieline Watermark + Upright Logo
    logo_dl = render_wish_logo_foil(60)
    foil_lyr.alpha_composite(logo_dl, (int(ec_x - logo_dl.width / 2), ey0 + 114))
    draw_text_centered(df, ec_x, ey0 + 202, "DL GIFT ENVELOPE  •  220 × 110 mm", font_epilogue(12, "Bold"), PALETTE["espresso"], tracking=2.0)
    draw_text_centered(df, ec_x, ey0 + 230, "160gsm Archival Cotton Stock + Pinstripe Liner", font_epilogue(11, "Medium"), PALETTE["taupe"])

    # --- RIGHT: CLOSED FRONT & BACK STUDIO PREVIEWS (x = 1438 .. 2260) ---
    mx0 = 1446
    mw, mh = 780, 390  # Exact 2:1 DL proportion!

    # 1. Closed Front Face (y = 248 .. 638)
    fy0 = 248
    fy1 = fy0 + mh
    front_env = make_paper_canvas(mw, mh, PALETTE["alabaster"], grain_amp=1.5, linen_amp=0.8, seed=520)
    mockup_lyr.alpha_composite(front_env, (mx0, fy0))
    dm = ImageDraw.Draw(mockup_lyr)
    dm.rectangle([mx0, fy0, mx0 + mw, fy1], outline=(*PALETTE["gold"], 210), width=2)
    dm.rectangle([mx0 + 14, fy0 + 14, mx0 + mw - 14, fy1 - 14], outline=(*PALETTE["blush_mid"], 220), width=2)
    # Subtle aqua & blush corner stripes inside top edge
    dm.rectangle([mx0 + 14, fy0 + 14, mx0 + mw - 14, fy0 + 24], fill=(*PALETTE["blush"], 255))
    dm.rectangle([mx0 + 14, fy0 + 24, mx0 + mw - 14, fy0 + 30], fill=(*PALETTE["aqua"], 255))

    # Top-left WISH foil wordmark
    logo_f = render_wish_logo_foil(58)
    foil_lyr.alpha_composite(logo_f, (mx0 + 46, fy0 + 54))
    draw_text_left(df, mx0 + 48, fy0 + 128, "HAUTE PÂTISSERIE  •  GIFT STATIONERY", font_epilogue(10, "ExtraBold"), PALETTE["cyan_deep"], tracking=1.8)

    # Top-right Atelier Stamp Frame
    st_x0, st_y0, st_x1, st_y1 = mx0 + mw - 126, fy0 + 50, mx0 + mw - 42, fy0 + 146
    draw_dashed_rect(dm, (st_x0, st_y0, st_x1, st_y1), PALETTE["gold"], width=2, dash=5, gap=4)
    wm_st = render_brand_vector("W_STAR_MARK", 34, fill=PALETTE["rose_deep"])
    foil_lyr.alpha_composite(wm_st, (int((st_x0 + st_x1 - wm_st.width) / 2), st_y0 + 22))
    draw_text_centered(df, (st_x0 + st_x1) / 2, st_y1 - 20, "SAIGON", font_epilogue(9, "Bold"), PALETTE["taupe"], tracking=1.6)

    # Lower-right delicate gold address lines
    for idx_l, lbl in enumerate(("TO:", "", "")):
        ly = fy0 + 222 + idx_l * 40
        if lbl:
            draw_text_left(df, mx0 + 362, ly - 8, lbl, font_epilogue(11, "Bold"), PALETTE["rose_deep"], tracking=1.4)
        draw_dashed_line(dm, (mx0 + 398 if lbl else mx0 + 362, ly), (mx0 + mw - 48, ly), PALETTE["gold"], width=2, dash=4, gap=4)

    # Bottom-left boutique colophon
    draw_text_left(df, mx0 + 46, fy1 - 66, "PHAN HUY ÍCH, GÒ VẤP, SAIGON", font_epilogue(11, "Bold"), PALETTE["espresso"], tracking=0.8)
    draw_text_left(df, mx0 + 46, fy1 - 44, f"{COPY_WEB}   •   {COPY_EMAIL}", font_epilogue(11, "SemiBold"), PALETTE["cyan_deep"])

    # 2. Closed Back Face with Pointed Flap + Embossed Gold Star Seal (y = 716 .. 1106)
    by0 = 716
    by1 = by0 + mh
    back_env = make_paper_canvas(mw, mh, PALETTE["ivory"], grain_amp=1.5, linen_amp=0.8, seed=522)
    mockup_lyr.alpha_composite(back_env, (mx0, by0))
    dm.rectangle([mx0, by0, mx0 + mw, by1], outline=(*PALETTE["gold"], 210), width=2)

    # Subtle side & bottom closed flap seam lines
    dm.line([(mx0, by1), (mx0 + 122, by0 + 184), (mx0 + mw - 122, by0 + 184), (mx0 + mw, by1)], fill=(*PALETTE["taupe_light"], 210), width=2)
    # Closed pointed top flap with soft cast shadow
    flap_tip = (mx0 + mw / 2.0, by0 + 234)
    closed_flap = [(mx0, by0), (mx0 + mw, by0), (mx0 + mw - 30, by0 + 44), (flap_tip[0] + 24, flap_tip[1] - 12), flap_tip, (flap_tip[0] - 24, flap_tip[1] - 12), (mx0 + 30, by0 + 44)]
    # Cast shadow under closed flap
    sh_flap = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    ImageDraw.Draw(sh_flap).polygon([(x, y + 8) for x, y in closed_flap], fill=(*PALETTE["espresso"], 54))
    mockup_lyr.alpha_composite(sh_flap.filter(ImageFilter.GaussianBlur(6)), (0, 0))
    dm = ImageDraw.Draw(mockup_lyr)
    # Tiny peek of pastel aqua-blush liner under edge of top flap
    dm.line([(mx0 + 28, by0 + 46), (flap_tip[0], flap_tip[1] + 2), (mx0 + mw - 28, by0 + 46)], fill=(*PALETTE["aqua_mid"], 200), width=4)
    dm.polygon(closed_flap, fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["gold"], 220))
    # Upright slogan printed cleanly on flap
    draw_text_centered(df, mx0 + mw / 2.0, by0 + 98, COPY_SLOGAN, font_display(32), PALETTE["rose_deep"])
    draw_text_centered(df, mx0 + mw / 2.0, by0 + 142, "HANDCRAFTED GIFT STATIONERY  •  EST. 2026", font_epilogue(10, "Bold"), PALETTE["taupe"], tracking=1.8)

    # Embossed Champagne Gold Scalloped Star Seal locking the flap tip!
    seal_env = make_foil_seal_badge(108)
    foil_lyr.alpha_composite(seal_env, (int(flap_tip[0] - seal_env.width / 2), int(flap_tip[1] - seal_env.height / 2 + 4)))

    draw_text_centered(df, mx0 + mw / 2.0, by1 - 36, f"{COPY_ADDRESS}   •   {COPY_WEB}", font_epilogue(11, "Bold"), PALETTE["cyan_deep"], tracking=0.8)

    # --- TECHNICAL DIELINE CUTS, SCORES & DIMENSIONS ---
    dg = ImageDraw.Draw(guide_lyr)
    draw_section_label_pill(dg, 148, 192, "UNFOLDED FLAT DIELINE  •  INTERIOR STRIPED FLAP LINER", bg=PALETTE["aqua"], fg=PALETTE["cyan_deep"])
    draw_section_label_pill(dg, mx0, 192, "CLOSED FRONT FACE  •  220 × 110 MM", bg=PALETTE["blush"], fg=PALETTE["rose_deep"])
    draw_section_label_pill(dg, mx0, 666, "CLOSED BACK FACE  •  CHAMPAGNE GOLD STAR SEAL", bg=PALETTE["buttercream"], fg=PALETTE["espresso"])

    # Outer Cut lines
    dg.line(flap_outer, fill=(*PALETTE["cut_line"], 225), width=2)
    dg.line(wing_l, fill=(*PALETTE["cut_line"], 225), width=2)
    dg.line(wing_r, fill=(*PALETTE["cut_line"], 225), width=2)
    dg.line(bot_poly, fill=(*PALETTE["cut_line"], 225), width=2)
    # 4 Inner Fold creases
    draw_dashed_rect(dg, (ex0, ey0, ex1, ey1), PALETTE["fold_line"], width=2)

    # Dimension arrows
    draw_dimension_arrow(dg, (ex0, ey1 + bot_h + 32), (ex1, ey1 + bot_h + 32), "220 mm DL WIDTH", offset_label=(0, 16))
    draw_dimension_arrow(dg, (ex0 - wing_w - 30, ey0), (ex0 - wing_w - 30, ey1), "110 mm", offset_label=(-36, 0))
    draw_dimension_arrow(dg, (ex1 + 26, ey0 - flap_h), (ex1 + 26, ey0), "72 mm FLAP", offset_label=(48, 0))

    shadow_lyr = add_soft_drop_shadow(dieline_lyr, offset=(0, 8), blur=12.0, opacity=0.14)
    shadow_lyr.alpha_composite(add_soft_drop_shadow(mockup_lyr, offset=(0, 10), blur=16.0, opacity=0.18))

    header_footer = build_board_header_and_footer_layer(
        sheet_code="CIP DL • 05/06",
        title_en="DL Couture Gift Envelope",
        title_sub="Bao Thư Quà Tặng Tiêu Chuẩn DL (22 × 11 cm) • Crisp Upright Typography, Striped Flap Liner & Gold Star Seal",
        dimensions_badge="22 × 11 cm  (Standard DL Gift Card)",
        materials=[
            "160gsm Uncoated Porcelain Ivory Cotton-Rag Envelope Stock (Acid-Free Archival)",
            "Interior Flap Liner: 110gsm Whisper Aqua & Blush Pearl Parisian Pinstripe Insert",
            "Closure: Peel-and-Seal Strip + Ø 24 mm Embossed Champagne Gold W-Star Foil Seal",
        ],
        swatches=V3_CORE_SWATCHES,
    )

    return _export_board_sheet_and_psd(
        public_filename="cip-envelope.png",
        sheet_filename="WISH_Print_05_CIP_Envelope_DL_300dpi.png",
        psd_filename="WISH_Pkg_05_CIP_Envelope_DL.psd",
        bg_layer=bg,
        artwork_groups=[
            ("Dieline_Paper_Shadows", [("Drop_Shadows", shadow_lyr, 0, 0, 255, True)]),
            ("Envelope_Flat_Dieline", [("DL_Unfolded_with_Liner", dieline_lyr, 0, 0, 255, True)]),
            ("Envelope_Closed_Previews", [("Front_and_Back_Mockups", mockup_lyr, 0, 0, 255, True)]),
            ("Foil_and_Brand_Marks", [("Champagne_Foil_Seal_and_Copy", foil_lyr, 0, 0, 255, True)]),
            ("Dieline_Cut_Fold_Guides", [("Cut_Fold_and_Dimensions", guide_lyr, 0, 0, 255, True)]),
        ],
        header_footer_layer=header_footer,
    )


# ===========================================================================
# 06. GIFT — STUDIO HERO PRESENTATION BOARD: EMBOSSED CHROME STAR SPOON
#            + BLUSH VELVET KEEPSAKE SLEEVE & CHAMPAGNE BRASS SEAL
# ===========================================================================


def _render_velvet_keepsake_sleeve(w: int = 330, h: int = 790) -> Image.Image:
    """Render a tactile plush Blush Pearl / Dusty Rose Velvet Keepsake Sleeve with gold foil & top-stitching."""
    pad = 40
    W, H = w + 2 * pad, h + 2 * pad
    # Velvet micro-nap gradient shading (soft cylindrical pillow highlight across width)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = (xx / max(1, w) - 0.45) * 2.0
    yn = (yy / max(1, h) - 0.50) * 2.0
    pillow = np.exp(-(xn * xn) * 0.95) * 0.90 + 0.10
    vert_light = 1.0 - 0.14 * (yn + 0.35) ** 2

    c_hi = np.array(PALETTE["blush"], dtype=np.float32)
    c_mid = np.array(PALETTE["velvet_rose"], dtype=np.float32)
    c_sh = np.array(PALETTE["velvet_shadow"], dtype=np.float32)

    t = np.clip(pillow * vert_light, 0.0, 1.0)
    t1 = np.clip(t * 2.0, 0.0, 1.0)[..., None]
    t2 = np.clip((t - 0.5) * 2.0, 0.0, 1.0)[..., None]
    rgb = np.where(
        t[..., None] < 0.5,
        c_sh * (1.0 - t1) + c_mid * t1,
        c_mid * (1.0 - t2) + c_hi * t2,
    )
    # Fine tactile velvet nap micro-grain
    rng = np.random.default_rng(612)
    rgb += rng.normal(0.0, 2.8, (h, w, 1)).astype(np.float32)
    velvet_rect = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # Rounded sleeve silhouette with curved thumb-notch opening at top
    mask = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(mask)
    dm.rounded_rectangle([0, 0, w - 1, h - 1], radius=44, fill=255)
    # Soft recessed curved scoop at top pocket mouth
    dm.pieslice([w * 0.22, -46, w * 0.78, 56], 0, 180, fill=0)

    velvet_rect.putalpha(mask)

    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # Subtle dark satin interior lining tucked cleanly behind the curved thumb-notch only
    d_out = ImageDraw.Draw(out)
    d_out.pieslice([pad + w * 0.20, pad - 50, pad + w * 0.80, pad + 60], 0, 180, fill=(*PALETTE["rose_velvet"], 255))
    d_out.pieslice([pad + w * 0.24, pad - 44, pad + w * 0.76, pad + 52], 0, 180, fill=(*PALETTE["espresso"], 115))
    out.alpha_composite(velvet_rect, (pad, pad))

    # Perimeter delicate Champagne Gold saddle-stitching!
    d_st = ImageDraw.Draw(out)
    ins = 16
    # Left, bottom, right dashed gold stitch
    draw_dashed_line(d_st, (pad + ins, pad + 42), (pad + ins, pad + h - 42), PALETTE["gold_hi"], width=2, dash=7, gap=5)
    draw_dashed_line(d_st, (pad + w - ins, pad + 42), (pad + w - ins, pad + h - 42), PALETTE["gold_hi"], width=2, dash=7, gap=5)
    draw_dashed_line(d_st, (pad + 42, pad + h - ins), (pad + w - 42, pad + h - ins), PALETTE["gold_hi"], width=2, dash=7, gap=5)
    # Pocket lip subtle embossed gold trim arc
    d_st.arc([pad + w * 0.22, pad - 44, pad + w * 0.78, pad + 58], 10, 170, fill=(*PALETTE["gold_hi"], 230), width=3)

    # Gold-foil stamped WISH logo & typography on velvet sleeve
    cx = pad + w / 2.0
    l_vel = render_wish_logo_foil(78, angle_deg=24.0)
    out.alpha_composite(l_vel, (int(cx - l_vel.width / 2), pad + 178))

    # Delicate foil divider + typography rendered cleanly in gleaming Champagne Gold
    txt_mask = Image.new("L", (W, H), 0)
    dtm = ImageDraw.Draw(txt_mask)
    dtm.line([(cx - 88, pad + 284), (cx + 88, pad + 284)], fill=230, width=2)
    draw_sparkle4(dtm, cx, pad + 284, 8, 255)
    draw_text_centered(dtm, cx, pad + 318, "KEEPSAKE EDITION", font_epilogue(14, "ExtraBold"), 255, tracking=2.6)
    draw_text_centered(dtm, cx, pad + 362, COPY_SLOGAN, font_display(22), 255)
    draw_text_centered(dtm, cx, pad + h - 118, "STAR-HANDLE SPOON", font_epilogue(12, "Bold"), 240, tracking=2.0)
    draw_text_centered(dtm, cx, pad + h - 92, "EST. 2026  •  SAIGON", font_epilogue(11, "SemiBold"), 225, tracking=1.6)
    draw_text_centered(dtm, cx, pad + h - 68, COPY_WEB, font_epilogue(11, "Bold"), 235, tracking=1.2)

    foil_txt = apply_foil_to_alpha(txt_mask, angle_deg=28.0)
    # Subtle blind-deboss depth shadow under foil lettering
    sh_txt = Image.new("RGBA", (W, H), (*PALETTE["rose_velvet"], 0))
    sh_txt.putalpha(txt_mask.point(lambda a: int(a * 0.42)))
    out.alpha_composite(sh_txt, (1, 2))
    out.alpha_composite(foil_txt, (0, 0))

    return out


def build_gift_star_spoon() -> Dict[str, object]:
    bg = build_board_background_layer(seed=606)

    plinth_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    velvet_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    spoon_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    foil_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))
    specs_lyr = Image.new("RGBA", (BOARD_W, BOARD_H), (0, 0, 0, 0))

    # --- LEFT-CENTER: MUSEUM PORCELAIN MARBLE STUDIO PLINTH (x = 84..1524, y = 196..1146) ---
    px0, py0, px1, py1 = 84, 196, 1524, 1146
    pw, ph = px1 - px0, py1 - py0

    # Soft studio radial light gradient + subtle warm travertine/porcelain marble veining
    yy, xx = np.mgrid[0:ph, 0:pw].astype(np.float32)
    xn = (xx / pw - 0.48) * 2.0
    yn = (yy / ph - 0.44) * 2.0
    rad_glow = np.exp(-(xn * xn * 0.55 + yn * yn * 0.70))

    c_center = np.array((255.0, 252.0, 249.0), dtype=np.float32)
    c_edge = np.array((244.0, 232.0, 236.0), dtype=np.float32)  # Whisper blush studio falloff
    stage = c_edge[None, None, :] * (1.0 - rad_glow[..., None]) + c_center[None, None, :] * rad_glow[..., None]

    # Delicate diagonal warm champagne marble veins (ultra-subtle luxury studio plinth!)
    vein = np.sin((xx * 0.0085 + yy * 0.0055) + np.sin(yy * 0.011) * 1.4)
    vein_line = np.exp(-((vein) ** 2) * 38.0) * 6.5
    stage[..., 0] -= vein_line * 0.65
    stage[..., 1] -= vein_line * 0.85
    stage[..., 2] -= vein_line * 0.90

    rng = np.random.default_rng(601)
    stage += rng.normal(0.0, 1.2, (ph, pw, 1)).astype(np.float32)
    plinth_im = Image.fromarray(np.clip(stage, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")

    # Clip to rounded studio frame
    pmask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(pmask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=26, fill=255)
    plinth_im.putalpha(pmask)
    plinth_lyr.alpha_composite(plinth_im, (px0, py0))

    dp = ImageDraw.Draw(plinth_lyr)
    dp.rounded_rectangle([px0, py0, px1, py1], radius=26, outline=(*PALETTE["gold"], 215), width=2)
    dp.rounded_rectangle([px0 + 12, py0 + 12, px1 - 12, py1 - 12], radius=20, outline=(*PALETTE["blush_mid"], 180), width=1)

    # Subtle architectural studio plinth horizon line & pedestal ellipse shadow
    dp.ellipse([px0 + 180, py1 - 210, px1 - 180, py1 - 54], fill=(*PALETTE["blush"], 75))
    draw_section_label_pill(dp, px0 + 28, py0 + 24, "STUDIO HERO PRESENTATION  •  EDITION 2026", bg=PALETTE["alabaster"], fg=PALETTE["rose_deep"])

    # --- BLUSH VELVET KEEPSAKE SLEEVE (Tilted -15° on Left-Center of Studio Plinth) ---
    sleeve_raw = _render_velvet_keepsake_sleeve(300, 740)
    sleeve_rot = sleeve_raw.rotate(15.0, resample=Image.Resampling.BICUBIC, expand=True)
    sv_x, sv_y = px0 + 148, py0 + 74
    # Soft studio ambient shadow + grounded contact shadow beneath velvet sleeve
    sv_sh1 = add_soft_drop_shadow(sleeve_rot, offset=(16, 26), blur=22.0, opacity=0.22)
    sv_sh2 = add_soft_drop_shadow(sleeve_rot, offset=(6, 10), blur=7.0, opacity=0.18)
    velvet_lyr.alpha_composite(sv_sh1, (sv_x, sv_y))
    velvet_lyr.alpha_composite(sv_sh2, (sv_x, sv_y))
    velvet_lyr.alpha_composite(sleeve_rot, (sv_x, sv_y))

    # --- AUTHENTIC WISH EMBOSSED CHROME STAR SPOON (Right-Center Foreground!) ---
    spoon_src = Image.open(SPOON_CUTOUT_PATH).convert("RGBA")
    # Gently polish metallic contrast & cool-champagne specular brightness while preserving authentic embossed WISH mark!
    sp_rgb = spoon_src.convert("RGB")
    sp_rgb = ImageEnhance.Contrast(sp_rgb).enhance(1.14)
    sp_rgb = ImageEnhance.Brightness(sp_rgb).enhance(1.07)
    sp_rgb = ImageEnhance.Sharpness(sp_rgb).enhance(1.18)
    spoon_polished = sp_rgb.convert("RGBA")
    spoon_polished.putalpha(spoon_src.getchannel("A"))

    # Resize to commanding hero scale (~800 px tall) & stage elegantly beside velvet sleeve
    sp_h = 808
    sp_w = int(round(spoon_polished.width * (sp_h / spoon_polished.height)))
    spoon_hero = spoon_polished.resize((sp_w, sp_h), Image.Resampling.LANCZOS)
    # Slight graceful rotation (-4°) for poised editorial balance with the velvet sleeve
    spoon_hero = spoon_hero.rotate(-4.0, resample=Image.Resampling.BICUBIC, expand=True)

    sp_x = px0 + 628
    sp_y = py0 + 62
    # Realistic two-tier studio cast shadow (wide soft ambient + tight crisp rim shadow)
    sp_sh_amb = add_soft_drop_shadow(spoon_hero, offset=(22, 34), blur=26.0, opacity=0.24)
    sp_sh_con = add_soft_drop_shadow(spoon_hero, offset=(8, 12), blur=7.0, opacity=0.22)
    spoon_lyr.alpha_composite(sp_sh_amb, (sp_x, sp_y))
    spoon_lyr.alpha_composite(sp_sh_con, (sp_x, sp_y))
    spoon_lyr.alpha_composite(spoon_hero, (sp_x, sp_y))

    # --- MINIATURE KEEPSAKE GIFT CARD + CHAMPAGNE BRASS SEAL (Foreground Right) ---
    card_w, card_h = 316, 178
    card_im = make_paper_canvas(card_w, card_h, PALETTE["alabaster"], grain_amp=1.2, linen_amp=0.6, seed=618)
    dc = ImageDraw.Draw(card_im)
    dc.rectangle([0, 0, card_w - 1, card_h - 1], outline=(*PALETTE["gold"], 230), width=2)
    dc.rectangle([10, 10, card_w - 11, card_h - 11], outline=(*PALETTE["blush_mid"], 210), width=1)
    draw_text_centered(dc, card_w / 2, 42, "COMPLIMENTARY GIFT", font_epilogue(10, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.0)
    draw_text_centered(dc, card_w / 2, 84, COPY_SLOGAN, font_display(28), PALETTE["rose_deep"])
    dc.line([(54, 112), (card_w - 54, 112)], fill=(*PALETTE["gold"], 195), width=1)
    draw_text_centered(dc, card_w / 2, 134, "Handcrafted Keepsake • 304 Chrome", font_epilogue(10, "SemiBold"), PALETTE["espresso"])
    draw_text_centered(dc, card_w / 2, 152, COPY_WEB, font_epilogue(10, "Bold"), PALETTE["taupe"])
    card_rot = card_im.rotate(-4.5, resample=Image.Resampling.BICUBIC, expand=True)
    cx_c, cy_c = px1 - 404, py1 - 246
    foil_lyr.alpha_composite(add_soft_drop_shadow(card_rot, offset=(8, 14), blur=14.0, opacity=0.18), (cx_c, cy_c))
    foil_lyr.alpha_composite(card_rot, (cx_c, cy_c))

    # Gleaming Champagne Brass Collector's Seal perched neatly at upper-right corner (zero text overlap!)
    seal_hero = make_foil_seal_badge(136)
    sl_x, sl_y = px1 - 196, py1 - 372
    foil_lyr.alpha_composite(add_soft_drop_shadow(seal_hero, offset=(8, 12), blur=12.0, opacity=0.22), (sl_x, sl_y))
    foil_lyr.alpha_composite(seal_hero, (sl_x, sl_y))

    # Delicate Atelier Sparkle Glint near spoon star handle
    df = ImageDraw.Draw(foil_lyr)
    draw_sparkle4(df, sp_x + 216, sp_y + 72, 14, (*PALETTE["gold_hi"], 235))
    draw_sparkle4(df, sp_x + 216, sp_y + 72, 6, (*PALETTE["white"], 255))

    # --- RIGHT COLUMN: EDITORIAL CRAFT & TECHNICAL BLUEPRINT (x = 1564..2316, y = 196..1146) ---
    rx0, ry0, rx1, ry1 = 1564, 196, 2316, 1146
    rw = rx1 - rx0
    ds = ImageDraw.Draw(specs_lyr)

    # Editorial Title Header
    draw_text_left(ds, rx0 + 4, ry0 + 20, "SIGNATURE COLLECTOR'S ACCESSORY", font_epilogue(12, "ExtraBold"), PALETTE["cyan_deep"], tracking=2.2)
    draw_text_left(ds, rx0 + 2, ry0 + 68, "Star-Handle Spoon", font_display(54), PALETTE["rose_deep"])
    draw_text_left(ds, rx0 + 4, ry0 + 114, "THÌA NGÔI SAO DẬP NỔI LOGO WISH", font_epilogue(18, "ExtraBold"), PALETTE["espresso"], tracking=0.8)
    ds.line([(rx0 + 4, ry0 + 138), (rx1 - 4, ry0 + 138)], fill=(*PALETTE["gold"], 210), width=2)

    # 3 Craftsmanship Spec Cards
    craft_cards = [
        (
            "01",
            "Mirror-Polished 304 Stainless Chrome",
            "Hollow 5-point signature star crown with precision-embossed",
            "WISH wordmark along the ergonomic neck (138 mm • 28g).",
        ),
        (
            "02",
            "Blush Pearl Velvet Keepsake Sleeve",
            "Plush rosewater velveteen protective sleeve (165 × 48 mm)",
            "with gold top-stitching & hot-stamped Champagne Brass logo.",
        ),
        (
            "03",
            "Champagne Brass Collector's Seal",
            "Die-struck Ø 24 mm scalloped Maison W-Star seal included",
            "with every Celebration Cake (Size L) & Couture Gift Box.",
        ),
    ]
    cy_card_cur = ry0 + 162
    for num, title, l1, l2 in craft_cards:
        ch_card = 132
        ds.rounded_rectangle([rx0, cy_card_cur, rx1, cy_card_cur + ch_card], radius=16, fill=(*PALETTE["alabaster"], 250), outline=(*PALETTE["blush_mid"], 230), width=2)
        ds.ellipse([rx0 + 22, cy_card_cur + 24, rx0 + 62, cy_card_cur + 64], fill=(*PALETTE["rose_deep"], 255), outline=(*PALETTE["gold_hi"], 255), width=2)
        draw_text_centered(ds, rx0 + 42, cy_card_cur + 44, num, font_epilogue(14, "ExtraBold"), PALETTE["alabaster"])
        draw_text_left(ds, rx0 + 82, cy_card_cur + 38, title, font_epilogue(16, "Bold"), PALETTE["espresso"])
        draw_text_left(ds, rx0 + 82, cy_card_cur + 72, l1, font_epilogue(13, "Medium"), PALETTE["taupe"])
        draw_text_left(ds, rx0 + 82, cy_card_cur + 94, l2, font_epilogue(13, "Medium"), PALETTE["taupe"])
        cy_card_cur += ch_card + 18

    # Lower Technical Orthographic Blueprint Card (y = 812 .. 1146)
    bp_y0, bp_y1 = 812, 1146
    ds.rounded_rectangle([rx0, bp_y0, rx1, bp_y1], radius=18, fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["gold"], 215), width=2)
    ds.rounded_rectangle([rx0 + 10, bp_y0 + 10, rx1 - 10, bp_y1 - 10], radius=12, fill=(*PALETTE["ivory"], 255), outline=(*PALETTE["blush_mid"], 170), width=1)
    draw_text_left(ds, rx0 + 28, bp_y0 + 34, "ORTHOGRAPHIC TECHNICAL SPECIFICATIONS", font_epilogue(12, "ExtraBold"), PALETTE["cyan_deep"], tracking=1.6)

    # Clean horizontal blueprint drawing of Spoon (138 mm) & Velvet Sleeve (165 × 48 mm)
    # 1. Spoon technical silhouette (horizontal at y = bp_y0 + 114)
    sy_sp = bp_y0 + 118
    sx_l, sx_r = rx0 + 86, rx1 - 86
    # Hollow Star Handle at left
    draw_star5(ds, sx_l + 32, sy_sp, 32, (*PALETTE["ivory"], 255), outline=(*PALETTE["espresso"], 230), outline_w=2, rot_deg=-18)
    draw_star5(ds, sx_l + 32, sy_sp, 15, (*PALETTE["ivory"], 255), outline=(*PALETTE["rose_deep"], 210), outline_w=2, rot_deg=-18)
    # Stem
    ds.rectangle([sx_l + 58, sy_sp - 8, sx_r - 134, sy_sp + 8], fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["espresso"], 230), width=2)
    draw_text_centered(ds, (sx_l + 58 + sx_r - 134) / 2, sy_sp, "EMBOSSED WISH", font_epilogue(9, "Bold"), PALETTE["rose_deep"], tracking=1.4)
    # Spoon Bowl at right
    ds.ellipse([sx_r - 140, sy_sp - 30, sx_r, sy_sp + 30], fill=(*PALETTE["alabaster"], 255), outline=(*PALETTE["espresso"], 230), width=2)
    ds.ellipse([sx_r - 126, sy_sp - 20, sx_r - 12, sy_sp + 20], outline=(*PALETTE["taupe_light"], 220), width=1)
    # Blueprint dimension arrow above spoon
    draw_dimension_arrow(ds, (sx_l, sy_sp - 48), (sx_r, sy_sp - 48), "138 mm TOTAL SPOON LENGTH  •  Ø 32 mm BOWL", color=PALETTE["taupe"], font_size=11, offset_label=(0, -14))

    # 2. Velvet Sleeve schematic below (y = bp_y0 + 204 .. 278)
    vy0, vy1 = bp_y0 + 198, bp_y0 + 266
    ds.rounded_rectangle([sx_l - 24, vy0, sx_r + 24, vy1], radius=16, fill=(*PALETTE["blush"], 220), outline=(*PALETTE["rose_deep"], 220), width=2)
    draw_dashed_rect(ds, (sx_l - 16, vy0 + 8, sx_r + 16, vy1 - 8), PALETTE["gold"], width=1, dash=5, gap=4)
    draw_text_centered(ds, (sx_l + sx_r) / 2, (vy0 + vy1) / 2, "BLUSH VELVET KEEPSAKE SLEEVE  •  165 × 48 mm", font_epilogue(11, "Bold"), PALETTE["espresso"], tracking=1.0)
    draw_dimension_arrow(ds, (sx_l - 24, vy1 + 26), (sx_r + 24, vy1 + 26), "165 mm SLEEVE LENGTH  •  FOOD-SAFE GIFT PRESENTATION", color=PALETTE["taupe"], font_size=11, offset_label=(0, 16))

    header_footer = build_board_header_and_footer_layer(
        sheet_code="GIFT • 06/06",
        title_en="WISH Embossed Chrome Star Spoon",
        title_sub="Thìa Ngôi Sao Dập Nổi Độc Quyền • Mirror-Polished Chrome, Blush Velvet Keepsake Sleeve & Brass Seal",
        dimensions_badge="138 mm Spoon  •  165×48 mm Sleeve",
        materials=[
            "Spoon: Food-Grade 304 Mirror-Polished Stainless Chrome + Embossed WISH Stem",
            "Sleeve: Soft-Touch Blush Pearl Velveteen Pouch + Champagne Brass Foil Stamping",
            "Seal: Ø 24 mm Die-Struck Champagne Gold Scalloped W-Star Keepsake Medallion",
        ],
        swatches=[
            ("Chrome", (158, 146, 152)),
            ("Velvet", PALETTE["velvet_rose"]),
            ("Blush", PALETTE["blush"]),
            ("Ivory", PALETTE["ivory"]),
            ("Gold Foil", PALETTE["gold"]),
            ("Rose", PALETTE["rose_deep"]),
        ],
        show_dieline_legend=False,
    )

    return _export_board_sheet_and_psd(
        public_filename="gift-star-spoon.png",
        sheet_filename="WISH_Print_06_Gift_StarSpoon_300dpi.png",
        psd_filename="WISH_Pkg_06_Gift_StarSpoon.psd",
        bg_layer=bg,
        artwork_groups=[
            ("Studio_Porcelain_Plinth", [("Porcelain_Marble_Stage", plinth_lyr, 0, 0, 255, True)]),
            ("Blush_Velvet_Sleeve", [("Velvet_Keepsake_Sleeve", velvet_lyr, 0, 0, 255, True)]),
            ("Hero_Chrome_Star_Spoon", [("WISH_Embossed_Chrome_Spoon", spoon_lyr, 0, 0, 255, True)]),
            ("Foil_and_Brand_Marks", [("Brass_Seal_and_Gift_Card", foil_lyr, 0, 0, 255, True)]),
            ("Craft_Technical_Specs", [("Editorial_Specs_and_Blueprint", specs_lyr, 0, 0, 255, True)]),
        ],
        header_footer_layer=header_footer,
    )


def build_all_packaging_v3() -> List[Dict[str, object]]:
    builders = [
        ("01 Size L House Cake Box", build_size_l_house_box),
        ("02 Size M Signature Pastry Sleeve", build_size_m_pastry_sleeve),
        ("03 Size S Cube & Size XS Carry Bag", build_size_s_and_xs),
        ("04 CIP A4 Presentation Folder", build_cip_folder),
        ("05 CIP DL Gift Envelope", build_cip_envelope),
        ("06 Gift Star Spoon Hero Board", build_gift_star_spoon),
    ]
    results = []
    for label, fn in builders:
        print(f"[BUILD] {label} ...")
        res = fn()
        psd = res["psd"]
        print(
            f"  -> PNG: {Path(res['public_png']).name} ({res['public_bytes']/1024:.1f} KB) | "
            f"Sheet: {Path(res['sheet_png']).name} {res['sheet_size']} ({res['sheet_bytes']/1024:.1f} KB) | "
            f"PSD: {Path(psd['path']).name} ({psd['bytes']/1024:.1f} KB, {psd['layer_count']} layers, "
            f"{psd['dpi']} DPI, PIL={psd['size']} meanRGB={psd['mean_rgb']})"
        )
        results.append(res)
    return results


if __name__ == "__main__":
    build_all_packaging_v3()
