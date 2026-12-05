"""
WISH Pastry V5 — Couture Packaging Boards, 300 DPI Print Sheets & Layered PSD Generator.

Uses high-DPI HTML5/CSS3/SVG + local `@font-face` (`AButterflyOnaDaffodil` English-only +
`Epilogue` VN/EN) + organic CSS masks + scalloped Swiss lace vectors + Slide 15–29 brand
motifs + RTX 3050 Path-Traced 3D renders via headless Playwright Chromium, and exports:
  1. 6 Presentation Boards (2400x1350 @ 300 DPI) -> `public/assets/packaging/`
  2. 1 Storyboard & 3D Boutique Showcase Board -> `public/assets/packaging/packaging-storyboard-showcase.png`
  3. 6 Standalone 300 DPI Technical Print Sheets -> `capstone-submission/packaging/sheets/`
  4. 6 Multi-Layer Editable Adobe Photoshop `.psd` -> `capstone-submission/packaging/psd/`
     verified with `validate_psd()`.
"""

from __future__ import annotations

import argparse
import base64
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.parse import unquote, urlparse

PKG_DIR = Path(__file__).resolve().parent
CAPSTONE_DIR = PKG_DIR.parent
PROJECT_ROOT = CAPSTONE_DIR.parent
SCRIPTS_DIR = CAPSTONE_DIR / "scripts"

for _p in (PKG_DIR, SCRIPTS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from pkg_svg_dielines import (  # noqa: E402
    blueprint_star_spoon_svg,
    build_size_l_assembly_svg,
    dieline_cip_envelope_svg,
    dieline_cip_folder_svg,
    dieline_size_l_svg,
    dieline_size_m_svg,
    dieline_size_s_xs_svg,
    wrap_prepress_sheet_svg,
)
from wish_html_psd_engine import (  # noqa: E402
    BRAND_COPY,
    CAMPAIGN_DIR,
    S15,
    PsdLayerSpec,
    WishChromiumPsdRenderer,
    assert_display_english_only,
    build_base_css,
    file_uri,
    resolve_pkg_render,
    resolve_store_render,
    slide15_palette_bar_html,
    studio_edge_bg_css,
    svg_curved_foil_seal,
    svg_house_asym,
    svg_house_gable,
    svg_scalloped_heart,
    svg_scalloped_lace_band,
    svg_sparkle4,
    svg_star5,
    wish_logo_uri,
)

PUBLIC_PKG_DIR = PROJECT_ROOT / "public" / "assets" / "packaging"
SHEETS_DIR = PKG_DIR / "sheets"
PSD_DIR = PKG_DIR / "psd"

BOARD_W = 2400
BOARD_H = 1350


def _spec_rows_html(specs: Sequence[Tuple[str, str, str, str]]) -> str:
    """Render clean Swiss editorial spec rows at print-legible 20-23px sizing (zero AI rounded cards!)."""
    out = []
    for tag, title, desc, accent in specs:
        out.append(
            f"""
            <div style="border-top:2px solid rgba(30,27,24,0.14);padding:10px 0 8px 0;">
              <div style="display:flex;align-items:baseline;gap:10px;">
                <span style="font-size:15px;font-weight:900;letter-spacing:1.4px;color:{accent};flex-shrink:0;">● {tag}</span>
                <span style="font-size:22px;font-weight:800;color:#1E1B18;line-height:1.18;">{title}</span>
              </div>
              <div style="font-size:18.5px;font-weight:500;color:#4A3B32;margin-top:4px;line-height:1.3;">{desc}</div>
            </div>
            """
        )
    return "".join(out)


def _board_shell_html(
    *,
    sheet_code: str,
    title_en: str,
    title_sub_vi: str,
    dimensions_badge: str,
    materials: Sequence[str],
    dieline_html: str,
    showcase_html: str,
    badges_html: str,
    sheet_extra_css: str = "",
    show_dieline_key: bool = True,
    footer_right_text: Optional[str] = None,
) -> str:
    """Build cohesive high-DPI HTML5/CSS3/SVG Couture Packaging Board."""
    assert_display_english_only(title_en)
    logo_uri = wish_logo_uri(S15["pink"], 260)
    lace_top = svg_scalloped_lace_band(
        BOARD_W, 38, "#FFFFFF", dot_fill="#00E5FF", band_h=4.0, direction="down"
    )
    right_badge_default = (
        footer_right_text
        or "COMPLIMENTARY COLLECTOR EDITION • Included with Celebration Cakes &amp; Gift Sets"
    )
    key_html = (
        """
        <div style="display:flex;align-items:center;gap:20px;font-size:17px;font-weight:800;color:#1E1B18;white-space:nowrap;">
          <span style="display:inline-flex;align-items:center;gap:6px;"><span style="width:26px;height:3px;background:#FF2E9B;display:inline-block;"></span>Die-Cut Trim</span>
          <span style="display:inline-flex;align-items:center;gap:6px;"><span style="width:26px;border-top:2.5px dashed #007A8C;display:inline-block;"></span>Fold Score</span>
          <span style="display:inline-flex;align-items:center;gap:6px;"><span style="width:18px;height:14px;background:#CEFF05;border:1px solid #4E6300;display:inline-block;"></span>Acid Lime</span>
          <span style="display:inline-flex;align-items:center;gap:6px;"><span style="width:18px;height:14px;background:#E7FDFF;border:1px solid #007A8C;display:inline-block;"></span>Frosted PET</span>
        </div>
        """
        if show_dieline_key
        else f"""
        <div style="font-size:17px;font-weight:800;color:#C81473;white-space:nowrap;">
          {right_badge_default}
        </div>
        """
    )

    mat_items = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:6px;font-size:17.5px;font-weight:600;color:#1E1B18;">'
        f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:{c};flex-shrink:0;"></span><span>{m}</span></span>'
        for m, c in zip(materials[:2], ("#00E5FF", "#FF2E9B"))
    )

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<style>
{build_base_css(BOARD_W, BOARD_H)}
.bg-canvas {{
  background:
    radial-gradient(circle at 12% 24%, rgba(0,229,255,0.065) 0%, transparent 42%),
    radial-gradient(circle at 86% 74%, rgba(254,130,222,0.095) 0%, transparent 46%),
    radial-gradient(circle at 52% 92%, rgba(206,255,5,0.055) 0%, transparent 38%),
    #FFFFFF;
}}
.top-awning {{
  position: absolute; top: 0; left: 0; right: 0; height: 14px;
  display: flex;
}}
.awning-cyan {{
  flex: 1; height: 14px;
  background: repeating-linear-gradient(90deg, #00E5FF 0px, #00E5FF 24px, #FFFFFF 24px, #FFFFFF 48px);
}}
.awning-pink {{
  flex: 1; height: 14px;
  background: repeating-linear-gradient(90deg, #FF2E9B 0px, #FF2E9B 24px, #FFFFFF 24px, #FFFFFF 48px);
}}
.sheet-canvas {{
  position: absolute;
  inset: 0;
}}
body.mode-sheet .sheet-canvas {{
  background: #FFFFFF !important;
}}
{sheet_extra_css}
</style>
</head>
<body>
  <div class="canvas-root">
    <!-- GROUP 1: Background -->
    <div class="psd-layer bg-canvas" data-psd-id="bg_canvas"></div>
    <div class="psd-layer" data-psd-id="bg_awning" data-sheet-exclude="true">
      <div class="top-awning"><div class="awning-cyan"></div><div class="awning-pink"></div></div>
      <div style="position:absolute;top:14px;left:0;opacity:0.9;">{lace_top}</div>
    </div>

    <!-- GROUP 2: Technical Dielines & Print Artwork (kept razor-sharp on print sheets!) -->
    <div class="psd-layer sheet-canvas" data-psd-id="dieline_svg">
      {dieline_html}
    </div>

    <!-- GROUP 3: RTX 3050 3D Studio & Campaign Photography Showcase -->
    <div class="psd-layer" data-psd-id="studio_3d_stage" data-sheet-exclude="true">
      {showcase_html}
    </div>

    <!-- GROUP 4: Foil Stamps & Slide 17 Brand Motifs -->
    <div class="psd-layer" data-psd-id="badges_seals" data-sheet-exclude="true">
      {badges_html}
    </div>

    <!-- GROUP 5: Editorial Masthead & Print-Legible Slide 15 Spec Footer -->
    <div class="psd-layer" data-psd-id="masthead_specs" data-sheet-exclude="true">
      <header style="position:absolute;top:26px;left:64px;right:64px;height:136px;display:flex;align-items:center;justify-content:space-between;border-bottom:1.5px solid rgba(30,27,24,0.14);padding-bottom:12px;">
        <div style="display:flex;align-items:center;gap:26px;">
          <img src="{logo_uri}" alt="Wish" style="height:88px;width:auto;object-fit:contain;"/>
          <div>
            <div style="font-size:15px;font-weight:900;letter-spacing:2.0px;color:#007A8C;">{sheet_code}</div>
            <h1 class="font-display" style="font-size:52px;line-height:1.05;color:#1E1B18;margin-top:2px;">{title_en}</h1>
            <p style="font-size:18.5px;font-weight:600;color:#4A3B32;margin-top:3px;">{title_sub_vi}</p>
          </div>
        </div>
        <div style="text-align:right;">
          <div style="display:inline-flex;align-items:center;gap:10px;padding:7px 18px;background:#FFF0FA;border-left:4px solid #FF2E9B;border-bottom:1.5px solid #FE82DE;">
            <span style="width:10px;height:10px;border-radius:50%;background:#CEFF05;border:1px solid #4E6300;"></span>
            <span style="font-size:19px;font-weight:900;color:#1E1B18;">{dimensions_badge}</span>
          </div>
          <div style="font-size:15px;font-weight:900;letter-spacing:1.4px;color:#C81473;margin-top:8px;">300 DPI PRINT ARCHITECTURE  •  RTX 3050 STUDIO</div>
          <div style="font-size:16px;font-weight:700;color:#4A3B32;margin-top:2px;">EST. 2026 • PHAN HUY ÍCH, GÒ VẤP • wishesvn.store</div>
        </div>
      </header>

      <footer style="position:absolute;bottom:0;left:64px;right:64px;height:142px;border-top:1.5px solid rgba(30,27,24,0.14);display:flex;flex-direction:column;justify-content:center;gap:14px;">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:24px;">
          <div style="display:flex;align-items:center;gap:20px;flex-wrap:nowrap;overflow:hidden;">
            <span style="font-size:15px;font-weight:900;letter-spacing:1.4px;color:#C81473;flex-shrink:0;">SPECS:</span>
            {mat_items}
          </div>
          {key_html}
        </div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:24px;">
          {slide15_palette_bar_html()}
          <div style="font-size:17.5px;font-weight:800;color:#007A8C;white-space:nowrap;">WISH PASTRY • EST. 2026 • PHAN HUY ÍCH, GÒ VẤP • wishesvn.store</div>
        </div>
      </footer>
    </div>
  </div>
</body>
</html>"""


# ---------------------------------------------------------------------------
# 6 Packaging Builders + 1 Storyboard/3D Showcase
# ---------------------------------------------------------------------------
def build_01_size_l(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    hero3d_path = resolve_pkg_render("hero_size_l.png")
    hero3d = file_uri(hero3d_path)
    hero3d_bg = studio_edge_bg_css(hero3d_path)
    proto_photo = file_uri(CAMPAIGN_DIR / "W0625.jpg")
    seal_svg = svg_curved_foil_seal(152, "MAISON WISH PASTRY", "EST. 2026 • SIZE L")

    dieline_html = f"""
    <div id="dieline-box-1" style="position:absolute;left:58px;top:174px;width:1540px;height:560px;">
      {dieline_size_l_svg()}
    </div>
    <div data-sheet-exclude="true" style="position:absolute;left:58px;top:744px;width:1540px;height:172px;border-top:1.5px solid rgba(0,122,140,0.18);padding-top:8px;">
      {build_size_l_assembly_svg()}
    </div>
    <div data-sheet-exclude="true" style="position:absolute;left:62px;top:928px;width:1524px;display:grid;grid-template-columns:repeat(3,1fr);gap:24px;">
      {_spec_rows_html([
          ("DOLLHOUSE", "Slide 26 Pitched Roof", "Vertical #00E5FF stripes, pink gable roof slopes & hinged front gate.", S15["pink_deep"]),
          ("LIME AWNING", "Scalloped #CEFF05 PET", "Acid-lime awning over frosted display window + star cutout side wall.", S15["lime_deep"]),
          ("INTERIOR", "Bakery Shelves & Clock", "Blush interior with awning shelves, star clock & stitched yellow star mat.", S15["cyan_deep"]),
      ])}
    </div>
    """

    showcase_html = f"""
    <div style="position:absolute;left:1632px;top:184px;width:704px;height:574px;">
      <!-- Organic scalloped pastel backdrop stage (zero clunky grey 1px border box!) -->
      <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 45%,#FFF0FA 0%,#ECFDFF 72%,transparent 100%);border-radius:36px 36px 24px 24px;"></div>
      <div style="position:relative;width:100%;height:508px;border-radius:28px;overflow:hidden;box-shadow:0 22px 44px -18px rgba(30,27,24,0.22);border:2.5px solid #FE82DE;background:{hero3d_bg};">
        <img src="{hero3d}" alt="V5 3D Size L" style="width:100%;height:100%;object-fit:contain;object-position:50% 50%;-webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);"/>
      </div>
      <div style="position:relative;z-index:2;display:flex;align-items:center;justify-content:space-between;margin-top:10px;padding:0 4px;">
        <div>
          <span style="font-size:15px;font-weight:900;letter-spacing:1.4px;color:#C81473;">RTX 3050 PATH-TRACED STUDIO</span>
          <div style="font-size:18px;font-weight:700;color:#1E1B18;">24 × 24 × 18 cm • Frosted PET &amp; Organza Bow</div>
        </div>
        <span style="font-size:15px;font-weight:800;color:#007A8C;">AGX PBR</span>
      </div>
    </div>

    <!-- Real Physical Prototype Cameo (W0625.jpg) in playful oval/arch cameo -->
    <div style="position:absolute;left:1632px;top:790px;width:460px;height:392px;display:flex;gap:20px;align-items:center;">
      <div style="width:230px;height:348px;border-radius:115px 115px 24px 24px;overflow:hidden;border:3px solid #00E5FF;box-shadow:0 16px 32px -14px rgba(0,122,140,0.28);flex-shrink:0;">
        <img src="{proto_photo}" alt="Physical Box" style="width:100%;height:100%;object-fit:cover;object-position:54% 58%;"/>
      </div>
      <div style="display:flex;flex-direction:column;gap:8px;">
        <span style="font-size:15px;font-weight:900;letter-spacing:1.4px;color:#007A8C;">PROTOTYPE</span>
        <div class="font-display" style="font-size:32px;line-height:1.05;color:#FF2E9B;">Real Shoot Validation</div>
        <p style="font-size:18.5px;font-weight:600;color:#4A3B32;line-height:1.38;">Vừa bánh kem ⌀18–20cm. Giữ lạnh 2–6°C, dùng ngon trong 48h.</p>
      </div>
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;right:78px;top:824px;filter:drop-shadow(0 12px 20px rgba(200,20,115,0.25));">{seal_svg}</div>
    <div style="position:absolute;right:86px;top:1006px;text-align:center;width:168px;">
      <div style="font-size:16px;font-weight:900;color:#1E1B18;">Ø 28 mm Seal</div>
      <div style="font-size:15px;font-weight:600;color:#5E5650;">Hot-Rose Foil</div>
    </div>
    <div style="position:absolute;left:1608px;top:164px;">{svg_house_asym(62, "#CEFF05")}</div>
    <div style="position:absolute;right:56px;top:730px;">{svg_scalloped_heart(54, "#FF2E9B", inner_star="#FFF96D")}</div>
    <div style="position:absolute;left:1566px;top:760px;">{svg_star5(40, "#FFF96D", offset_shadow="#00E5FF")}</div>
    """

    html = _board_shell_html(
        sheet_code="WISH PASTRY  •  PACKAGING ARCHITECTURE  •  SIZE L  •  V5",
        title_en="Couture House Cake Box",
        title_sub_vi="Hộp Bánh Kem Ngôi Nhà Mái Hồng • Sọc Xanh Cyan, Mái Hiên Acid Lime & Nội Thất Tiệm Bánh Slide 26",
        dimensions_badge="24 × 24 × 18 cm (Celebration Cakes)",
        materials=[
            "350gsm Snow White Cotton Board (#FFFFFF) + Acid-Lime (#CEFF05) Auto-Lock Base",
            "Hot-Rose (#FF2E9B) Lace Roof Gables, Cyan (#00E5FF) Stripes & Dollhouse Bakery Interior",
            "0.25mm Frosted PET Arch & Star Windows + Translucent Organza Top Bow & Foil Seal",
        ],
        dieline_html=dieline_html,
        showcase_html=showcase_html,
        badges_html=badges_html,
        sheet_extra_css="""
        body.mode-sheet #dieline-box-1 {
          left: 60px !important; top: 40px !important;
          width: 2280px !important; height: 830px !important;
        }
        """,
    )

    return r.render_design(
        slug="pkg_01_size_l",
        html=html,
        width=BOARD_W,
        height=BOARD_H,
        out_png=PUBLIC_PKG_DIR / "packaging-size-l.png",
        out_psd=PSD_DIR / "WISH_Pkg_01_SizeL_HouseBox.psd",
        psd_groups=[
            ("Background_Editorial_Canvas", [PsdLayerSpec("bg_canvas", "Coated_Paper_Base"), PsdLayerSpec("bg_awning", "Top_Awning_and_Lace")]),
            ("Dieline_Technical_Art", [PsdLayerSpec("dieline_svg", "Size_L_Dieline_and_Interior")]),
            ("Studio_3D_PathTraced", [PsdLayerSpec("studio_3d_stage", "RTX3050_3D_and_Prototype")]),
            ("Foil_Badges_and_Seals", [PsdLayerSpec("badges_seals", "Tamper_Seal_and_Motifs")]),
            ("Editorial_Masthead_Specs", [PsdLayerSpec("masthead_specs", "Masthead_and_S15_Palette")]),
        ],
    )


def build_02_size_m(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    hero3d_path = resolve_pkg_render("hero_size_m.png")
    hero3d = file_uri(hero3d_path)
    hero3d_bg = studio_edge_bg_css(hero3d_path)
    seal_svg = svg_curved_foil_seal(138, "MUSIC BOX EDITION", "PASTRY SLEEVE • M")

    dieline_html = f"""
    <div id="dieline-box-2" style="position:absolute;left:54px;top:186px;width:1540px;height:680px;">
      {dieline_size_m_svg()}
    </div>
    <div data-sheet-exclude="true" style="position:absolute;left:64px;top:906px;width:1516px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px;">
      {_spec_rows_html([
          ("MUSIC BOX", "Slide 27 Treble Clef & Notes", "Horizontal #00E5FF cyan pinstripes with pink star-head eighth notes & #CEFF05 bar.", S15["pink_deep"]),
          ("CLOUD ARCH", "Frosted Window + Lime Mullions", "Puffy cloud corner cutout framing Cinnamon Roll, Tart & Cookie gift box.", S15["cyan_deep"]),
          ("PULL TRAY", "Hot-Rose Bed & Confetti Wings", "Greaseproof 220×140mm tray with yellow-star pull tab & satin grosgrain bow.", S15["lime_deep"]),
      ])}
    </div>
    """

    showcase_html = f"""
    <div style="position:absolute;left:1630px;top:196px;width:706px;height:520px;">
      <div style="width:100%;height:452px;border-radius:30px;overflow:hidden;border:2.5px solid #00E5FF;box-shadow:0 22px 44px -18px rgba(0,122,140,0.24);background:{hero3d_bg};">
        <img src="{hero3d}" alt="V5 3D Size M" style="width:100%;height:100%;object-fit:contain;object-position:50% 50%;-webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);"/>
      </div>
      <div style="position:relative;z-index:2;margin-top:12px;display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div style="font-size:10.5px;font-weight:900;letter-spacing:1.8px;color:#007A8C;">RTX 3050 PATH-TRACED STUDIO</div>
          <div style="font-size:12.5px;font-weight:700;color:#1E1B18;">22 × 14 × 9 cm • Pull-Out Tray &amp; Woven Satin Ribbon</div>
        </div>
      </div>
    </div>
    <div style="position:absolute;left:1630px;top:746px;width:706px;">
      {_spec_rows_html([
          ("CAPACITY", "Combo 3 Tarts / 6 Wishes Cookies / 2 Rolls", "Engineered internal dividers prevent icing smear during 12km Saigon courier transit.", S15["pink_deep"]),
          ("LACE TRIM", "Double Scalloped Cyan Ribbon Spine", "Crisp die-cut scalloped lace frames the WISH wordmark & 48H freshness pledge.", S15["cyan_deep"]),
          ("STORAGE", "Keep Refrigerated 2°C – 6°C • Best in 48H", "High-contrast Epilogue nutrition & allergen colophon printed on base.", S15["pink_deep"]),
      ])}
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;right:82px;top:216px;filter:drop-shadow(0 10px 18px rgba(200,20,115,0.25));">{seal_svg}</div>
    <div style="position:absolute;left:1606px;top:174px;">{svg_scalloped_heart(50, "#FF2E9B", inner_star="#FFFFFF")}</div>
    <div style="position:absolute;right:58px;top:628px;">{svg_star5(42, "#CEFF05", offset_shadow="#FF2E9B")}</div>
    """

    html = _board_shell_html(
        sheet_code="WISH PASTRY  •  PACKAGING ARCHITECTURE  •  SIZE M  •  V5",
        title_en="Music-Box Pastry Sleeve & Tray",
        title_sub_vi="Hộp Khay Trượt Pastry (Cinnamon Roll, Tart, Cookie) • Khóa Nhạc Slide 27, Cửa Sổ Mây & Ren Sứ",
        dimensions_badge="22 × 14 × 9 cm (Pastry Combo)",
        materials=[
            "Outer Sleeve: 330gsm Snow White Art Card + Horizontal Cyan Stripes, Treble Clef & Acid-Lime Bar",
            "Inner Tray: 350gsm Greaseproof Food-Safe Board + Star Confetti Wings & Thumb Pull Tab",
            "Finishing: Cloud-Frame Frosted PET Window + 18mm Satin Grosgrain Bow",
        ],
        dieline_html=dieline_html,
        showcase_html=showcase_html,
        badges_html=badges_html,
        sheet_extra_css="""
        body.mode-sheet #dieline-box-2 {
          left: 110px !important; top: 28px !important;
          width: 2180px !important; height: 960px !important;
        }
        """,
    )

    return r.render_design(
        slug="pkg_02_size_m",
        html=html,
        width=BOARD_W,
        height=BOARD_H,
        out_png=PUBLIC_PKG_DIR / "packaging-size-m.png",
        out_psd=PSD_DIR / "WISH_Pkg_02_SizeM_PastrySleeve.psd",
        psd_groups=[
            ("Background_Editorial_Canvas", [PsdLayerSpec("bg_canvas", "Coated_Paper_Base"), PsdLayerSpec("bg_awning", "Top_Awning_and_Lace")]),
            ("Dieline_Technical_Art", [PsdLayerSpec("dieline_svg", "Size_M_Tray_and_MusicBox_Sleeve")]),
            ("Studio_3D_PathTraced", [PsdLayerSpec("studio_3d_stage", "RTX3050_3D_and_Specs")]),
            ("Foil_Badges_and_Seals", [PsdLayerSpec("badges_seals", "Collector_Seal_and_Motifs")]),
            ("Editorial_Masthead_Specs", [PsdLayerSpec("masthead_specs", "Masthead_and_S15_Palette")]),
        ],
    )


def build_03_size_s_xs(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    hero3d_path = resolve_pkg_render("hero_size_s_xs.png")
    hero3d = file_uri(hero3d_path)
    hero3d_bg = studio_edge_bg_css(hero3d_path)
    seal_svg = svg_curved_foil_seal(128, "PETITE & CARRY", "SIZE S • SIZE XS")

    dieline_html = f"""
    <div id="dieline-box-3" style="position:absolute;left:48px;top:184px;width:1548px;height:746px;">
      {dieline_size_s_xs_svg()}
    </div>
    <div data-sheet-exclude="true" style="position:absolute;left:56px;top:960px;width:1530px;display:grid;grid-template-columns:repeat(3,1fr);gap:24px;">
      {_spec_rows_html([
          ("SIZE S PIANO", "Slide 28 Lime Base & Piano Keys", "#CEFF05 acid-lime floor framed by pink piano keys, music staff & winged heart.", S15["lime_deep"]),
          ("OUTER SLEEVE", "Cyan Polka-Dot + Star Lining", "Paired with polka-dot outer sleeve & pink-star interior card variant.", S15["pink_deep"]),
          ("SIZE XS BAG", "Cyan Gable House & Yellow Skirt", "Tall pink cutout handles, star & arch PET windows, yellow/white striped base.", S15["cyan_deep"]),
      ])}
    </div>
    """

    showcase_html = f"""
    <div style="position:absolute;left:1630px;top:194px;width:706px;height:660px;">
      <div style="width:100%;height:572px;border-radius:30px;overflow:hidden;border:2.5px solid #FE82DE;box-shadow:0 22px 44px -18px rgba(30,27,24,0.22);background:{hero3d_bg};">
        <img src="{hero3d}" alt="V5 3D Size S and XS" style="width:100%;height:100%;object-fit:contain;object-position:50% 50%;-webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 8%,#000 92%,transparent 100%);mask-image:linear-gradient(90deg,transparent 0%,#000 8%,#000 92%,transparent 100%);"/>
      </div>
      <div style="position:relative;z-index:2;margin-top:12px;">
        <div style="font-size:10.5px;font-weight:900;letter-spacing:1.8px;color:#C81473;">RTX 3050 PATH-TRACED DUO</div>
        <div style="font-size:12.5px;font-weight:700;color:#1E1B18;">Size S Petite Cube (12×12×10 cm) &amp; Size XS House Bag (15×10×20 cm)</div>
      </div>
    </div>
    <div style="position:absolute;left:1630px;top:882px;width:706px;">
      {_spec_rows_html([
          ("PETITE DUO", "Size S (ø10–12cm) &amp; XS Takeaway Bag", "Size S cube fits Banoffee Tux ø10cm &amp; Mewi ø12cm; XS gable bag carries single petite pastries cleanly.", S15["pink_deep"]),
          ("CARE BADGE", "Winged Heart 48H Freshness Seal", "Crystal-clear food storage guidance: 2°C – 6°C, Enjoy Within 48 Hours.", S15["cyan_deep"]),
      ])}
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;right:78px;top:214px;filter:drop-shadow(0 10px 18px rgba(200,20,115,0.24));">{seal_svg}</div>
    <div style="position:absolute;left:1606px;top:172px;">{svg_house_gable(50, "#00E5FF", door_cutout="#FFFFFF")}</div>
    <div style="position:absolute;right:64px;top:738px;">{svg_star5(40, "#FFF96D", offset_shadow="#FF2E9B")}</div>
    """

    html = _board_shell_html(
        sheet_code="WISH PASTRY  •  PACKAGING ARCHITECTURE  •  SIZE S & XS  •  V5",
        title_en="Petite Cube (S) & House Bag (XS)",
        title_sub_vi="Hộp Bánh Mini Phím Đàn Acid Lime (S) & Túi Xách Ngôi Nhà Xanh Cyan Quai Hồng (XS) • Slide 28",
        dimensions_badge="S: 12×12×10 cm • XS: 15×10×20 cm",
        materials=[
            "Size S: 330gsm Snow White Board + #CEFF05 Acid-Lime Base, Pink Piano Keys & Polka-Dot Sleeve",
            "Size XS: 280gsm Electric Cyan (#00E5FF) Gable Bag + Hot-Rose Cutout Handles & Yellow-Striped Base",
            "Finishing: Star & Arch Frosted PET Display Windows + Winged-Heart 48H Care Plaque",
        ],
        dieline_html=dieline_html,
        showcase_html=showcase_html,
        badges_html=badges_html,
        sheet_extra_css="""
        body.mode-sheet #dieline-box-3 {
          left: 110px !important; top: 22px !important;
          width: 2180px !important; height: 990px !important;
        }
        """,
    )

    return r.render_design(
        slug="pkg_03_size_s_xs",
        html=html,
        width=BOARD_W,
        height=BOARD_H,
        out_png=PUBLIC_PKG_DIR / "packaging-size-s-xs.png",
        out_psd=PSD_DIR / "WISH_Pkg_03_SizeS_XS_CubeAndBag.psd",
        psd_groups=[
            ("Background_Editorial_Canvas", [PsdLayerSpec("bg_canvas", "Coated_Paper_Base"), PsdLayerSpec("bg_awning", "Top_Awning_and_Lace")]),
            ("Dieline_Technical_Art", [PsdLayerSpec("dieline_svg", "Size_S_and_XS_Dielines")]),
            ("Studio_3D_PathTraced", [PsdLayerSpec("studio_3d_stage", "RTX3050_3D_Duo_and_Specs")]),
            ("Foil_Badges_and_Seals", [PsdLayerSpec("badges_seals", "Collector_Seal_and_Motifs")]),
            ("Editorial_Masthead_Specs", [PsdLayerSpec("masthead_specs", "Masthead_and_S15_Palette")]),
        ],
    )


def build_04_cip_folder(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    hero3d_path = resolve_pkg_render("hero_stationery.png")
    hero3d = file_uri(hero3d_path)
    hero3d_bg = studio_edge_bg_css(hero3d_path)
    seal_svg = svg_curved_foil_seal(136, "CORPORATE IDENTITY", "A4 FOLDER • CIP")

    dieline_html = f"""
    <div id="dieline-box-4" style="position:absolute;left:54px;top:184px;width:1540px;height:720px;">
      {dieline_cip_folder_svg()}
    </div>
    <div data-sheet-exclude="true" style="position:absolute;left:62px;top:946px;width:1520px;display:grid;grid-template-columns:repeat(3,1fr);gap:24px;">
      {_spec_rows_html([
          ("STAR HOUSE", "Slide 22 Dotted House & Heart", "Cyan vertical pinstripes with dotted star-house frame & scalloped heart W★ crest.", S15["cyan_deep"]),
          ("CLOSURE TAB", "Die-Cut Star-Silhouette Flap", "Interlocking hot-magenta flap with cyan/lime stars & Phan Huy Ích boutique info.", S15["pink_deep"]),
          ("CARD SYNC", "Unified Curly Wish Star-House Card", "Replaces legacy 30% block mark with official curly Wish wordmark & wishesvn.store.", S15["lime_deep"]),
      ])}
    </div>
    """

    showcase_html = f"""
    <div style="position:absolute;left:1630px;top:196px;width:706px;height:520px;">
      <div style="width:100%;height:452px;border-radius:30px;overflow:hidden;border:2.5px solid #00E5FF;box-shadow:0 22px 44px -18px rgba(0,122,140,0.22);background:{hero3d_bg};">
        <img src="{hero3d}" alt="V5 3D Stationery" style="width:100%;height:100%;object-fit:contain;object-position:50% 50%;-webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);"/>
      </div>
      <div style="position:relative;z-index:2;margin-top:12px;">
        <div style="font-size:10.5px;font-weight:900;letter-spacing:1.8px;color:#007A8C;">RTX 3050 STATIONERY SUITE</div>
        <div style="font-size:12.5px;font-weight:700;color:#1E1B18;">A4 Folder, DL Envelope &amp; Star-House Card • Unified Curly Wish Identity</div>
      </div>
    </div>
    <div style="position:absolute;left:1630px;top:744px;width:706px;">
      {_spec_rows_html([
          ("STOCK & COAT", "350gsm Matte Velvet Laminated Board", "Scratch-resistant soft-touch finish with hot-rose foil & crisp twin-score spine.", S15["pink_deep"]),
          ("SCALLOP POCKET", "Scalloped Swiss Lace Pocket Edge", "Deep A4 pocket decorated with scalloped pink heart & Make a Wish script.", S15["cyan_deep"]),
          ("DOSSIER USE", "Brand Dossier, Menu Insert & Gift Care", "Holds 25+ A4 sheets + die-cut business card cleanly without spine crack.", S15["lime_deep"]),
      ])}
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;right:80px;top:214px;filter:drop-shadow(0 10px 18px rgba(200,20,115,0.25));">{seal_svg}</div>
    <div style="position:absolute;left:1606px;top:174px;">{svg_scalloped_heart(48, "#FF2E9B", inner_star="#FFF96D")}</div>
    <div style="position:absolute;right:64px;top:628px;">{svg_star5(40, "#CEFF05", offset_shadow="#00E5FF")}</div>
    """

    html = _board_shell_html(
        sheet_code="WISH PASTRY  •  CORPORATE IDENTITY  •  CIP A4 FOLDER  •  V5",
        title_en="A4 Couture Presentation Folder",
        title_sub_vi="Bìa Hồ Sơ A4 Sọc Xanh Cyan, Ngôi Nhà Sao Chấm Bi & Khóa Cài Ngôi Sao Độc Quyền • Slide 22",
        dimensions_badge="22 × 31 cm Closed • 44.5 × 31 cm Open",
        materials=[
            "350gsm Snow White Cotton Board (#FFFFFF) with Matte Velvet Lamination",
            "Slide 22 Cyan Striped Spread + Dotted Star-House Motifs & Die-Cut Star Interlock Tab",
            "Unified Curly Wish Identity (Wishes/logo wish-15.png) Across Folder, Pocket & Card",
        ],
        dieline_html=dieline_html,
        showcase_html=showcase_html,
        badges_html=badges_html,
        sheet_extra_css="""
        body.mode-sheet #dieline-box-4 {
          left: 140px !important; top: 24px !important;
          width: 2120px !important; height: 980px !important;
        }
        """,
    )

    return r.render_design(
        slug="pkg_04_cip_folder",
        html=html,
        width=BOARD_W,
        height=BOARD_H,
        out_png=PUBLIC_PKG_DIR / "cip-folder.png",
        out_psd=PSD_DIR / "WISH_Pkg_04_CIP_Folder_A4.psd",
        psd_groups=[
            ("Background_Editorial_Canvas", [PsdLayerSpec("bg_canvas", "Coated_Paper_Base"), PsdLayerSpec("bg_awning", "Top_Awning_and_Lace")]),
            ("Dieline_Technical_Art", [PsdLayerSpec("dieline_svg", "A4_Folder_and_Card_Dieline")]),
            ("Studio_3D_PathTraced", [PsdLayerSpec("studio_3d_stage", "RTX3050_Stationery_and_Specs")]),
            ("Foil_Badges_and_Seals", [PsdLayerSpec("badges_seals", "Collector_Seal_and_Motifs")]),
            ("Editorial_Masthead_Specs", [PsdLayerSpec("masthead_specs", "Masthead_and_S15_Palette")]),
        ],
    )


def build_05_cip_envelope(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    hero3d_path = resolve_pkg_render("hero_stationery.png")
    hero3d = file_uri(hero3d_path)
    hero3d_bg = studio_edge_bg_css(hero3d_path)
    house_env_ref = file_uri(PROJECT_ROOT / "đồ án" / "Envelope_29x11cm.png")
    seal_svg = svg_curved_foil_seal(142, "GIFT STATIONERY", "W-STAR SEAL • DL")

    dieline_html = f"""
    <div id="dieline-box-5" style="position:absolute;left:50px;top:184px;width:1544px;height:716px;">
      {dieline_cip_envelope_svg()}
    </div>
    <div data-sheet-exclude="true" style="position:absolute;left:60px;top:940px;width:1520px;display:grid;grid-template-columns:repeat(3,1fr);gap:24px;">
      {_spec_rows_html([
          ("EURO FLAP", "Slide 23 Cyan Scalloped Flap", "Hot-rose body paired with electric cyan triangular scalloped flap & heart crest.", S15["pink_deep"]),
          ("HOUSE LINER", "Pink Striped House Interior", "Unfolding reveals cyan border framing pink pinstripe house & For You script.", S15["cyan_deep"]),
          ("STANDARD DL", "220 × 110 mm Gift Letter Format", "Fits WISH thank-you notes, A4 tri-fold gift letters & loyalty vouchers cleanly.", S15["lime_deep"]),
      ])}
    </div>
    """

    showcase_html = f"""
    <div style="position:absolute;left:1630px;top:194px;width:706px;height:470px;">
      <div style="width:100%;height:408px;border-radius:30px;overflow:hidden;border:2.5px solid #FE82DE;box-shadow:0 22px 44px -18px rgba(30,27,24,0.22);background:{hero3d_bg};">
        <img src="{hero3d}" alt="V5 3D Stationery" style="width:100%;height:100%;object-fit:contain;object-position:50% 50%;-webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);"/>
      </div>
      <div style="margin-top:10px;font-size:11.5px;font-weight:700;color:#1E1B18;">
        <span style="font-size:10px;font-weight:900;letter-spacing:1.6px;color:#C81473;">RTX 3050 STUDIO • </span>DL Envelope, Folder &amp; VIP Stationery
      </div>
    </div>

    <div style="position:absolute;left:1630px;top:692px;width:706px;height:480px;display:flex;gap:20px;align-items:center;">
      <div style="width:320px;height:450px;border-radius:24px;overflow:hidden;border:2px solid #00E5FF;background:#FFFFFF;padding:10px;box-shadow:0 16px 30px -14px rgba(0,122,140,0.2);">
        <img src="{house_env_ref}" alt="Dollhouse Envelope Study" style="width:100%;height:100%;object-fit:contain;"/>
      </div>
      <div style="flex:1;">
        <span style="font-size:10px;font-weight:900;letter-spacing:1.8px;color:#007A8C;">COMPANION STUDY • ARCHIVE</span>
        <h3 class="font-display" style="font-size:28px;color:#FF2E9B;line-height:1.08;margin-top:4px;">House Post &amp; Note Card</h3>
        <p style="font-size:11.5px;font-weight:600;color:#4A3B32;line-height:1.45;margin-top:8px;">
          Đồng bộ bộ bao thư minh họa ngôi nhà mái hồng – tường xanh sao vàng và thiệp cảm ơn A4 <em>"Gửi Minh Anh thân mến"</em> kèm seal dập nổi ngôi sao.
        </p>
      </div>
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;right:82px;top:716px;filter:drop-shadow(0 12px 20px rgba(200,20,115,0.25));">{seal_svg}</div>
    <div style="position:absolute;left:1604px;top:174px;">{svg_house_asym(54, "#CEFF05")}</div>
    <div style="position:absolute;right:78px;top:616px;">{svg_star5(38, "#FFF96D", offset_shadow="#FF2E9B")}</div>
    """

    html = _board_shell_html(
        sheet_code="WISH PASTRY  •  CORPORATE IDENTITY  •  CIP DL ENVELOPE  •  V5",
        title_en="Couture Gift Envelope Suite",
        title_sub_vi="Bao Thư Quà Tặng Ren Sò Slide 23 & Bộ Thiệp Ngôi Nhà DL (22 × 11 cm) • Seal Ngôi Sao Dập Nổi",
        dimensions_badge="22 × 11 cm DL • Diamond Flap",
        materials=[
            "160gsm Uncoated Snow White Cotton-Rag Stock + Hot-Rose (#FF2E9B) Exterior Flood",
            "110gsm Sky Cyan (#00E5FF) & Pink-Striped House Interior Flap Liner",
            "Closure: Peel-and-Seal + Ø 24 mm Embossed Scalloped Hot-Rose W-Star Foil Seal",
        ],
        dieline_html=dieline_html,
        showcase_html=showcase_html,
        badges_html=badges_html,
        sheet_extra_css="""
        body.mode-sheet #dieline-box-5 {
          left: 120px !important; top: 24px !important;
          width: 2160px !important; height: 980px !important;
        }
        """,
    )

    return r.render_design(
        slug="pkg_05_cip_envelope",
        html=html,
        width=BOARD_W,
        height=BOARD_H,
        out_png=PUBLIC_PKG_DIR / "cip-envelope.png",
        out_psd=PSD_DIR / "WISH_Pkg_05_CIP_Envelope_DL.psd",
        psd_groups=[
            ("Background_Editorial_Canvas", [PsdLayerSpec("bg_canvas", "Coated_Paper_Base"), PsdLayerSpec("bg_awning", "Top_Awning_and_Lace")]),
            ("Dieline_Technical_Art", [PsdLayerSpec("dieline_svg", "Diamond_and_DL_Envelope_Dieline")]),
            ("Studio_3D_PathTraced", [PsdLayerSpec("studio_3d_stage", "RTX3050_and_House_Envelope")]),
            ("Foil_Badges_and_Seals", [PsdLayerSpec("badges_seals", "WStar_Foil_Seal_and_Motifs")]),
            ("Editorial_Masthead_Specs", [PsdLayerSpec("masthead_specs", "Masthead_and_S15_Palette")]),
        ],
    )


def build_06_star_spoon(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    hero3d_path = resolve_pkg_render("hero_star_spoon.png")
    hero3d = file_uri(hero3d_path)
    hero3d_bg = studio_edge_bg_css(hero3d_path)
    seal_svg = svg_curved_foil_seal(154, "304 MIRROR CHROME", "COLLECTOR GIFT")

    dieline_html = f"""
    <div id="spoon-sheet-wrap" style="position:absolute;left:1490px;top:724px;width:846px;height:444px;">
      <div style="width:100%;height:100%;border:2px solid #007A8C;background:#FFFFFF;padding:14px 16px;">
        {blueprint_star_spoon_svg()}
      </div>
    </div>
    """

    showcase_html = f"""
    <div id="spoon-hero-stage" style="position:absolute;left:64px;top:186px;width:1388px;height:982px;">
      <div class="spoon-img-box" style="position:relative;width:100%;height:912px;border-radius:42px 42px 28px 28px;overflow:hidden;border:3px solid #FF2E9B;box-shadow:0 26px 54px -20px rgba(30,27,24,0.26);background:{hero3d_bg};">
        <img src="{hero3d}" alt="V5 3D Star Spoon" style="width:100%;height:100%;object-fit:contain;object-position:50% 50%;-webkit-mask-image:linear-gradient(180deg,transparent 0%,#000 6%,#000 94%,transparent 100%);mask-image:linear-gradient(180deg,transparent 0%,#000 6%,#000 94%,transparent 100%);"/>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-top:14px;padding:0 6px;">
        <div>
          <span style="font-size:15px;font-weight:900;letter-spacing:1.4px;color:#C81473;">RTX 3050 PATH-TRACED STUDIO  •  SLIDE 29 EDITION</span>
          <div style="font-size:19px;font-weight:700;color:#1E1B18;">Single-Piece Mirror 304 Chrome Star Spoon &amp; Blush Velvet Sleeve</div>
        </div>
        <span style="font-size:15px;font-weight:800;color:#007A8C;">NEGATIVE-FILL STUDIO HDRI</span>
      </div>
    </div>

    <div id="spoon-right-specs" data-sheet-exclude="true" style="position:absolute;left:1490px;top:186px;width:846px;">
      <div style="font-size:15px;font-weight:900;letter-spacing:2.0px;color:#007A8C;">SIGNATURE COLLECTOR'S ACCESSORY</div>
      <h2 class="font-display" style="font-size:52px;line-height:1.05;color:#FF2E9B;margin-top:4px;">Star-Handle Spoon</h2>
      <div style="font-size:19px;font-weight:900;color:#1E1B18;letter-spacing:0.6px;margin-top:2px;margin-bottom:10px;">THÌA NGÔI SAO DẬP NỔI LOGO WISH</div>
      {_spec_rows_html([
          ("304 STEEL", "Sculpted Mirror Stainless Chrome", "Single-piece bevel star ring (3.2mm / R1.2mm), oval stem & 8.5mm bowl (138mm • 28g).", S15["cyan_deep"]),
          ("VELVET POUCH", "Blush Suede Sleeve (165 × 48 mm)", "Plush blush suede keepsake sleeve with satin drawstring cord & Ø 22 mm gold wax seal.", S15["pink_deep"]),
          ("MEDALLION", "Scalloped Gold & W-Star Seal", "Die-struck collector foil seal included with Celebration Cakes & Couture Gift Sets.", S15["lime_deep"]),
      ])}
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;left:1302px;top:210px;filter:drop-shadow(0 12px 22px rgba(200,20,115,0.28));">{seal_svg}</div>
    <div style="position:absolute;left:46px;top:166px;">{svg_star5(48, "#CEFF05", offset_shadow="#FF2E9B")}</div>
    <div style="position:absolute;right:56px;top:186px;">{svg_sparkle4(36, "#00E5FF")}</div>
    """

    html = _board_shell_html(
        sheet_code="WISH PASTRY  •  SIGNATURE GIFT ACCESSORY  •  STAR SPOON  •  V5",
        title_en="WISH Embossed Chrome Star Spoon",
        title_sub_vi="Thìa Ngôi Sao Dập Nổi Độc Quyền Slide 29 • Thép 304 Tráng Gương, Bao Nhung Hồng & Seal W-Star",
        dimensions_badge="138 mm Spoon • 165×48 mm Sleeve",
        materials=[
            "Spoon: Food-Grade 304 Mirror-Polished Stainless Chrome (Sculpted Single-Piece Star Crown)",
            "Sleeve: Soft-Touch Blush Pearl Velveteen Pouch + Hot-Rose Foil Stamping (#FF2E9B)",
            "Seal: Ø 24 mm Die-Struck Hot-Rose Scalloped W-Star Keepsake Medallion",
        ],
        dieline_html=dieline_html,
        showcase_html=showcase_html,
        badges_html=badges_html,
        show_dieline_key=False,
        sheet_extra_css="""
        body.mode-sheet #spoon-hero-stage {
          left: 48px !important; top: 36px !important;
          width: 1080px !important; height: 760px !important;
        }
        body.mode-sheet #spoon-hero-stage .spoon-img-box {
          height: 688px !important;
        }
        body.mode-sheet #spoon-sheet-wrap {
          left: 1164px !important; top: 36px !important;
          width: 1188px !important; height: 760px !important;
        }
        """,
    )
    # Keep studio_3d_stage visible in mode-sheet (inner #spoon-right-specs is excluded via data-sheet-exclude)
    html = html.replace('data-psd-id="studio_3d_stage" data-sheet-exclude="true"', 'data-psd-id="studio_3d_stage"')

    return r.render_design(
        slug="pkg_06_star_spoon",
        html=html,
        width=BOARD_W,
        height=BOARD_H,
        out_png=PUBLIC_PKG_DIR / "gift-star-spoon.png",
        out_psd=PSD_DIR / "WISH_Pkg_06_Gift_StarSpoon.psd",
        psd_groups=[
            ("Background_Editorial_Canvas", [PsdLayerSpec("bg_canvas", "Coated_Paper_Base"), PsdLayerSpec("bg_awning", "Top_Awning_and_Lace")]),
            ("Studio_3D_PathTraced", [PsdLayerSpec("studio_3d_stage", "RTX3050_Spoon_and_Specs")]),
            ("Dieline_Technical_Art", [PsdLayerSpec("dieline_svg", "Orthographic_138mm_Blueprint")]),
            ("Foil_Badges_and_Seals", [PsdLayerSpec("badges_seals", "Collector_Seal_and_Motifs")]),
            ("Editorial_Masthead_Specs", [PsdLayerSpec("masthead_specs", "Masthead_and_S15_Palette")]),
        ],
    )


def build_07_storyboard_showcase(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    """Bonus Board for @webqa's new `/packaging/` Storyboard & 3D Boutique tab."""
    p_s1 = file_uri(CAMPAIGN_DIR / "W0625.jpg")
    p_s2 = file_uri(CAMPAIGN_DIR / "W0404.jpg")
    p_s3 = file_uri(CAMPAIGN_DIR / "W0561.jpg")
    p_3d_ext = file_uri(resolve_store_render("01_hero_3quarter_exterior.png"))
    p_3d_int = file_uri(resolve_store_render("03_interior_counter_showcase.png"))
    p_3d_pkg_path = resolve_store_render("10_packaging_open_hero.png")
    p_3d_pkg = file_uri(p_3d_pkg_path)
    p_3d_pkg_bg = studio_edge_bg_css(p_3d_pkg_path)

    dieline_html = f"""
    <!-- Top Row: 3-Act Campaign Storyboard (Slides 46-53) — Open Editorial Filmstrip -->
    <div style="position:absolute;left:64px;top:186px;width:2272px;height:470px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px;">
      <div style="position:relative;display:grid;grid-template-columns:256px 1fr;gap:22px;align-items:center;background:linear-gradient(180deg,#FFF0FA 0%,#FFFFFF 100%);border-top:4px solid #FF2E9B;border-bottom:1.5px solid #FE82DE;padding:18px 16px;">
        <div style="height:412px;border-radius:128px 128px 20px 20px;overflow:hidden;border:2.5px solid #FF2E9B;box-shadow:0 16px 32px -14px rgba(200,20,115,0.25);">
          <img src="{p_s1}" alt="Scene 1 After Work" style="width:100%;height:100%;object-fit:cover;object-position:52% 52%;"/>
        </div>
        <div>
          <span style="font-size:14.5px;font-weight:900;letter-spacing:1.8px;color:#C81473;">ACT I • AFTER WORK</span>
          <h2 class="font-display" style="font-size:42px;color:#1E1B18;line-height:1.05;margin:6px 0;">Tired to Sweet</h2>
          <p style="font-size:16.5px;font-weight:600;color:#4A3B32;line-height:1.45;">Trở về nhà sau giờ tan làm với chiếc hộp ngôi nhà mái hồng WISH trên tay. Một ánh nhìn qua ô cửa sổ vòm đủ xoa dịu mọi mệt nhoài.</p>
        </div>
      </div>

      <div style="position:relative;display:grid;grid-template-columns:256px 1fr;gap:22px;align-items:center;background:linear-gradient(180deg,#ECFDFF 0%,#FFFFFF 100%);border-top:4px solid #00E5FF;border-bottom:1.5px solid #007A8C;padding:18px 16px;">
        <div style="height:412px;border-radius:24px 128px 24px 24px;overflow:hidden;border:2.5px solid #007A8C;box-shadow:0 16px 32px -14px rgba(0,122,140,0.25);">
          <img src="{p_s2}" alt="Scene 2 A Wish Come True" style="width:100%;height:100%;object-fit:cover;object-position:50% 24%;"/>
        </div>
        <div>
          <span style="font-size:14.5px;font-weight:900;letter-spacing:1.8px;color:#007A8C;">ACT II • A WISH COME TRUE</span>
          <h2 class="font-display" style="font-size:42px;color:#FF2E9B;line-height:1.05;margin:6px 0;">Whimsical Craft</h2>
          <p style="font-size:16.5px;font-weight:600;color:#4A3B32;line-height:1.45;">Thế giới Sweetcore siêu thực: thìa ngôi sao khổng lồ, kem tươi phết tay, cốm sao lấp lánh và hộp quà thủ công đầy bất ngờ.</p>
        </div>
      </div>

      <div style="position:relative;display:grid;grid-template-columns:256px 1fr;gap:22px;align-items:center;background:linear-gradient(180deg,#F6FFD1 0%,#FFFFFF 100%);border-top:4px solid #CEFF05;border-bottom:1.5px solid #4E6300;padding:18px 16px;">
        <div style="height:412px;border-radius:24px 24px 128px 24px;overflow:hidden;border:2.5px solid #4E6300;box-shadow:0 16px 32px -14px rgba(78,99,0,0.22);">
          <img src="{p_s3}" alt="Scene 3 Enjoy The Moment" style="width:100%;height:100%;object-fit:cover;object-position:50% 35%;"/>
        </div>
        <div>
          <span style="font-size:14.5px;font-weight:900;letter-spacing:1.8px;color:#4E6300;">ACT III • ENJOY THE MOMENT</span>
          <h2 class="font-display" style="font-size:42px;color:#1E1B18;line-height:1.05;margin:6px 0;">Sweet Revenge</h2>
          <p style="font-size:16.5px;font-weight:600;color:#4A3B32;line-height:1.45;">Không cần chờ dịp đặc biệt. Tự trao cho bản thân niềm vui ngọt ngào trọn vẹn — "Make a Wish. Take a Bite."</p>
        </div>
      </div>
    </div>

    <!-- Bottom Row: V5 Path-Traced 3D Boutique & Packaging Lineup -->
    <div style="position:absolute;left:64px;top:686px;width:2272px;height:494px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px;">
      <div style="display:flex;flex-direction:column;gap:10px;">
        <div style="flex:1;border-radius:26px;overflow:hidden;border:2px solid #00E5FF;box-shadow:0 18px 36px -16px rgba(0,122,140,0.22);">
          <img src="{p_3d_ext}" alt="3D Store Exterior" style="width:100%;height:100%;object-fit:cover;"/>
        </div>
        <div style="font-size:15.5px;font-weight:800;color:#007A8C;">01 • GÒ VẤP BOUTIQUE EXTERIOR (RTX 3050 PATH-TRACED)</div>
      </div>

      <div style="display:flex;flex-direction:column;gap:10px;">
        <div style="flex:1;border-radius:26px;overflow:hidden;border:2px solid #FF2E9B;box-shadow:0 18px 36px -16px rgba(200,20,115,0.22);">
          <img src="{p_3d_int}" alt="3D Interior Counter" style="width:100%;height:100%;object-fit:cover;"/>
        </div>
        <div style="font-size:15.5px;font-weight:800;color:#C81473;">02 • ARTISANAL VITRINE &amp; PASTRY COUNTER</div>
      </div>

      <div style="display:flex;flex-direction:column;gap:10px;">
        <div style="flex:1;border-radius:26px;overflow:hidden;border:2px solid #FE82DE;background:{p_3d_pkg_bg};box-shadow:0 18px 36px -16px rgba(30,27,24,0.2);">
          <img src="{p_3d_pkg}" alt="3D Couture Packaging Open Hero" style="width:100%;height:100%;object-fit:cover;object-position:50% 56%;"/>
        </div>
        <div style="font-size:15.5px;font-weight:800;color:#1E1B18;">03 • COUTURE DOLLHOUSE &amp; MUSIC-BOX PACKAGING</div>
      </div>
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;left:42px;top:646px;">{svg_star5(42, "#CEFF05", offset_shadow="#FF2E9B")}</div>
    <div style="position:absolute;right:44px;top:646px;">{svg_scalloped_heart(46, "#FF2E9B", inner_star="#FFF96D")}</div>
    """

    html = _board_shell_html(
        sheet_code="WISH PASTRY  •  CAMPAIGN STORYBOARD & 3D BOUTIQUE SHOWCASE  •  V5",
        title_en="Brand Film & Boutique Lookbook",
        title_sub_vi="Hành Trình Trải Nghiệm Từ Phim Ngắn TVC Đến Không Gian Tiệm Bánh 3D Gò Vấp & Hệ Bao Bì Couture",
        dimensions_badge="3-Act TVC • RTX 3050 3D Flagship",
        materials=[
            "Storyboard Slides 46–53: After Work -> A Wish Come True -> The Sweet Revenge of an Adult",
            "3D Storefront & Interior: Saigon-Parisian Shophouse Streetscape, Patisserie Counter & Neon Slogan",
            "Synchronized Slide 15 Sweetcore Palette (#FFFFFF, #00E5FF, #FF2E9B, #CEFF05, #FE82DE, #FFF96D)",
        ],
        dieline_html=dieline_html,
        showcase_html="",
        badges_html=badges_html,
        show_dieline_key=False,
        footer_right_text="OFFICIAL CAMPAIGN LOOKBOOK • 3-ACT TVC STORYBOARD &amp; RTX 3050 3D STORE",
    )

    return r.render_design(
        slug="pkg_07_storyboard_showcase",
        html=html,
        width=BOARD_W,
        height=BOARD_H,
        out_png=PUBLIC_PKG_DIR / "packaging-storyboard-showcase.png",
    )


def _inline_file_uris(svg_text: str) -> str:
    """Replace local file:/// image links with inline data URIs so SVG masters open anywhere."""
    def _sub(m: re.Match[str]) -> str:
        uri = m.group(1)
        p = Path(unquote(urlparse(uri).path).lstrip("/"))
        if p.is_file():
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            return f'href="data:image/png;base64,{b64}"'
        return m.group(0)
    return re.sub(r'href="(file://[^"]+\.png)"', _sub, svg_text)


PREPRESS_SPECS = [
    ("WISH_Print_01_SizeL_HouseBox", "WISH-PKG-L", "SIZE L COUTURE HOUSE CAKE BOX (240×240×180 MM)", 960.0, 864.0, dieline_size_l_svg),
    ("WISH_Print_02_SizeM_PastrySleeve", "WISH-PKG-M", "SIZE M MUSIC-BOX PASTRY SLEEVE & TRAY (220×140×90 MM)", 220.0, 264.0, dieline_size_m_svg),
    ("WISH_Print_03_SizeS_XS_CubeAndBag", "WISH-PKG-S/XS", "SIZE S CUBE (120×120×100) & XS BAG (150×100×200 MM)", 200.0, 224.0, dieline_size_s_xs_svg),
    ("WISH_Print_04_CIP_Folder_A4", "WISH-CIP-A4", "A4 COUTURE FOLDER & STAR-HOUSE CARD (220×310 MM CLOSED)", 310.0, 456.0, dieline_cip_folder_svg),
    ("WISH_Print_05_CIP_Envelope_DL", "WISH-CIP-DL", "4-FLAP SQUARE-FOLD & STANDARD DL ENVELOPE (220×110 MM)", 220.0, 460.0, dieline_cip_envelope_svg),
    ("WISH_Print_06_Gift_StarSpoon", "WISH-GIFT-SPN", "2-VIEW ORTHOGRAPHIC 304 CHROME SPOON & 165×48 MM VELVET SLEEVE", 138.0, 626.0, blueprint_star_spoon_svg),
]


def build_all_prepress_sheets(r: WishChromiumPsdRenderer) -> None:
    """Export all 6 prepress technical sheets at 300 DPI PNG + self-contained Vector .SVG."""
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    SW, SH = 2360, 1220
    for stem, code, title, real_mm, vb_units, svg_fn in PREPRESS_SPECS:
        inner = svg_fn()
        m_vb = re.search(r'viewBox="[-0-9.]+\s+[-0-9.]+\s+([0-9.]+)\s+([0-9.]+)"', inner)
        vb_w, vb_h = (float(m_vb.group(1)), float(m_vb.group(2))) if m_vb else (1500.0, 680.0)
        sc = min((SW - 216.0) / vb_w, (SH - 210.0) / vb_h)
        printed_mm = (vb_units * sc) / 11.8110236
        ratio = real_mm / max(1.0, printed_mm)
        scale_lbl = f"PROOF SCALE 1:{ratio:.2f} ({real_mm:.0f}MM={printed_mm:.1f}MM PRINTED)"
        framed_svg = wrap_prepress_sheet_svg(inner, sheet_code=code, title=title, proof_scale=scale_lbl, out_w_px=SW, out_h_px=SH)
        svg_out = SHEETS_DIR / f"{stem}_vector.svg"
        svg_out.write_text(_inline_file_uris(framed_svg), encoding="utf-8")
        html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"/><style>{build_base_css(SW, SH)}</style></head>
        <body><div class="canvas-root">{framed_svg}</div></body></html>"""
        png_out = SHEETS_DIR / f"{stem}_300dpi.png"
        res = r.render_design(slug=f"sheet_{stem}", html=html, width=SW, height=SH, out_png=png_out)
        print(f"  -> Sheet PNG: {png_out.name} {res['size']} ({res['png_bytes']/1024:.1f} KB) [{scale_lbl}] + {svg_out.name}")


BUILDERS = {
    "01": ("01 Size L House Cake Box", build_01_size_l),
    "02": ("02 Size M Music-Box Sleeve", build_02_size_m),
    "03": ("03 Size S Cube & XS Bag", build_03_size_s_xs),
    "04": ("04 CIP A4 Presentation Folder", build_04_cip_folder),
    "05": ("05 CIP DL Gift Envelope", build_05_cip_envelope),
    "06": ("06 Gift Mirror Chrome Star Spoon", build_06_star_spoon),
    "07": ("07 Storyboard & 3D Boutique Board", build_07_storyboard_showcase),
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build WISH V5 Couture Packaging Boards, Sheets & PSDs")
    parser.add_argument("--only", nargs="*", help="Build only specific target keys (e.g. 01 02)")
    parser.add_argument("--sheets-only", action="store_true", help="Build only standalone prepress 300 DPI sheets & vector SVGs")
    args = parser.parse_args()

    keys = list(BUILDERS.keys()) if not args.only else args.only
    with WishChromiumPsdRenderer() as renderer:
        if not args.only:
            print("[PACKAGING V5] Exporting 6 Standalone 300 DPI Prepress Sheets + Vector .SVGs ...")
            build_all_prepress_sheets(renderer)
        if args.sheets_only:
            return
        for k in keys:
            if k not in BUILDERS:
                raise ValueError(f"Unknown target key {k!r}; valid: {list(BUILDERS.keys())}")
            label, fn = BUILDERS[k]
            print(f"[PACKAGING V5] Building {label} ...")
            res = fn(renderer)
            psd = res.get("psd")
            psd_msg = (
                f" | PSD: {Path(psd['path']).name} ({psd['bytes']/1024:.1f} KB, "
                f"{psd['layer_count']} layers, {psd['dpi']} DPI, PIL={psd['size']})"
                if psd
                else ""
            )
            print(f"  -> PNG: {Path(res['png']).name} ({res['png_bytes']/1024:.1f} KB){psd_msg}")


if __name__ == "__main__":
    main()
