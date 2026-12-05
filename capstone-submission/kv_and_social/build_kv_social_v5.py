"""
WISH Pastry V5 — Couture Master Key Visuals (3) & Social Posters (6) + Layered PSD Generator.

Replaces rigid Python ImageDraw boxes with modern high-DPI HTML5/CSS3/SVG + local
`@font-face` (`AButterflyOnaDaffodil` English-only + `Epilogue` VN/EN) + Slide 15-17
palette & graphic silhouettes + scalloped Swiss lace + transparent cake/model cutouts +
Campaign photography + RTX 3050 Path-Traced 3D renders, exported at exact 300 DPI
dimensions via Playwright Chromium alongside 6-group native Photoshop `.psd` sources.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

KV_DIR = Path(__file__).resolve().parent
CAPSTONE_DIR = KV_DIR.parent
PROJECT_ROOT = CAPSTONE_DIR.parent
SCRIPTS_DIR = CAPSTONE_DIR / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from wish_html_psd_engine import (  # noqa: E402
    BRAND_COPY,
    CAMPAIGN_DIR,
    CATALOGUE_DIR,
    LOOKBOOK_DIR,
    S15,
    PsdLayerSpec,
    WishChromiumPsdRenderer,
    assert_display_english_only,
    build_base_css,
    extract_studio_subject_rgba,
    file_uri,
    resolve_pkg_render,
    resolve_store_render,
    studio_edge_bg_css,
    svg_curved_foil_seal,
    svg_house_asym,
    svg_house_gable,
    svg_qr_code,
    svg_scalloped_heart,
    svg_scalloped_lace_band,
    svg_sparkle4,
    svg_star5,
    wish_logo_uri,
)

PSD_OUT_DIR = KV_DIR / "psd"


def _kv_shell(
    *,
    width: int,
    height: int,
    bg_html: str,
    photo_html: str,
    ornament_html: str,
    logo_html: str,
    typo_html: str,
    badges_html: str,
    extra_css: str = "",
) -> str:
    """Assemble 6 semantic Photoshop Layer Groups inside exact-pixel Chromium HTML."""
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<style>
{build_base_css(width, height)}
.awning-top-cyan {{
  background: repeating-linear-gradient(90deg, #00E5FF 0px, #00E5FF 26px, #FFFFFF 26px, #FFFFFF 52px);
}}
.awning-top-pink {{
  background: repeating-linear-gradient(90deg, #FF2E9B 0px, #FF2E9B 26px, #FFFFFF 26px, #FFFFFF 52px);
}}
.pinstripe-blush {{
  background: repeating-linear-gradient(90deg, #FFFFFF 0px, #FFFFFF 22px, #FFF0FA 22px, #FFF0FA 44px);
}}
.pinstripe-aqua {{
  background: repeating-linear-gradient(90deg, #FFFFFF 0px, #FFFFFF 22px, #ECFDFF 22px, #ECFDFF 44px);
}}
{extra_css}
</style>
</head>
<body>
  <div class="canvas-root">
    <div class="psd-layer" data-psd-id="grp_bg">{bg_html}</div>
    <div class="psd-layer" data-psd-id="grp_photo">{photo_html}</div>
    <div class="psd-layer" data-psd-id="grp_ornament">{ornament_html}</div>
    <div class="psd-layer" data-psd-id="grp_logo">{logo_html}</div>
    <div class="psd-layer" data-psd-id="grp_typo">{typo_html}</div>
    <div class="psd-layer" data-psd-id="grp_badges">{badges_html}</div>
  </div>
</body>
</html>"""


STANDARD_GROUPS: List[Tuple[str, Sequence[PsdLayerSpec]]] = [
    ("Background", [PsdLayerSpec("grp_bg", "Background_Canvas")]),
    ("Photography", [PsdLayerSpec("grp_photo", "Campaign_and_3D_Photography")]),
    ("Frames_Ornament", [PsdLayerSpec("grp_ornament", "Lace_Awning_and_Motifs")]),
    ("Brand_Logo", [PsdLayerSpec("grp_logo", "WISH_Wordmark")]),
    ("Typography", [PsdLayerSpec("grp_typo", "Display_and_Editorial_Copy")]),
    ("Badges", [PsdLayerSpec("grp_badges", "Foil_Seals_Stars_and_QR")]),
]


# ---------------------------------------------------------------------------
# 1. KV_01_Hero_Billboard_16x9 (2560 x 1440)
# ---------------------------------------------------------------------------
def build_kv_01(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    W, H = 2560, 1440
    assert_display_english_only("Make a Wish.", "Take a Bite.")
    p_hero = file_uri(CAMPAIGN_DIR / "W0565.jpg")
    p_sub = file_uri(CAMPAIGN_DIR / "W0301.jpg")
    logo_pink = wish_logo_uri("#FF2E9B", 360)
    seal = svg_curved_foil_seal(178, "WISH FOR OUR WISHES", "SAIGON • EST. 2026")
    qr = svg_qr_code(BRAND_COPY["url"], 144)
    lace_v = svg_scalloped_lace_band(H, 48, "#FFFFFF", dot_fill="#00E5FF", band_h=8, direction="down")

    bg_html = """
    <div style="position:absolute;inset:0;background:
      radial-gradient(circle at 18% 22%, rgba(0,229,255,0.12) 0%, transparent 44%),
      radial-gradient(circle at 26% 84%, rgba(254,130,222,0.18) 0%, transparent 45%),
      radial-gradient(circle at 8% 72%, rgba(206,255,5,0.12) 0%, transparent 34%),
      #FFFFFF;"></div>
    <div class="awning-top-cyan" style="position:absolute;top:0;left:0;width:1180px;height:20px;"></div>
    <div class="awning-top-pink" style="position:absolute;top:0;left:1180px;right:0;height:20px;"></div>
    """

    photo_html = f"""
    <!-- Giant Organic Scalloped-Arch Hero Stage sweeping across right 60% -->
    <div style="position:absolute;right:48px;top:52px;width:1460px;height:1336px;border-radius:730px 730px 64px 260px;overflow:hidden;border:6px solid #FFFFFF;box-shadow:0 36px 80px -24px rgba(200,20,115,0.28);">
      <img src="{p_hero}" alt="WISH Campaign Hero" style="width:100%;height:100%;object-fit:cover;object-position:50% 24%;"/>
    </div>
    <!-- Playful Angled Lookbook Cameo positioned cleanly above footer -->
    <div style="position:absolute;left:776px;top:772px;width:396px;height:444px;transform:rotate(-4deg);background:#FFFFFF;padding:12px 12px 44px 12px;border:3px solid #FF2E9B;box-shadow:0 28px 54px -18px rgba(30,27,24,0.32);">
      <img src="{p_sub}" alt="Table Peek" style="width:100%;height:100%;object-fit:cover;object-position:50% 34%;"/>
      <div style="position:absolute;bottom:10px;left:12px;right:12px;text-align:center;font-size:12px;font-weight:900;letter-spacing:1.8px;color:#007A8C;">WHIMSICAL • PLAYFUL • HYPERREAL</div>
    </div>
    """

    ornament_html = f"""
    <!-- Slide 17 House & Heart Cutouts + Lace Strip -->
    <div style="position:absolute;left:556px;top:184px;">{svg_house_asym(96, "#CEFF05")}</div>
    <div style="position:absolute;left:954px;top:62px;">{svg_house_gable(96, "#00E5FF", door_cutout="#FFFFFF")}</div>
    <div style="position:absolute;left:744px;top:750px;width:118px;height:32px;background:#00E5FF;transform:rotate(-26deg);opacity:0.92;"></div>
    <div style="position:absolute;left:1066px;top:742px;width:116px;height:32px;background:#CEFF05;transform:rotate(24deg);opacity:0.95;"></div>
    <div style="position:absolute;left:64px;bottom:48px;width:640px;height:3px;background:linear-gradient(90deg,#FF2E9B,#00E5FF,#CEFF05);"></div>
    """

    logo_html = f"""
    <img src="{logo_pink}" alt="Wish" style="position:absolute;left:92px;top:148px;height:196px;width:auto;"/>
    """

    typo_html = f"""
    <div style="position:absolute;left:96px;top:82px;font-size:14px;font-weight:900;letter-spacing:3.4px;color:#007A8C;">
      HAUTE PÂTISSERIE SWEETCORE • SAIGON FLAGSHIP 2026
    </div>
    <div style="position:absolute;left:92px;top:376px;width:960px;">
      <div class="font-display" style="font-size:112px;line-height:0.98;color:#1E1B18;">Make a Wish.</div>
      <div class="font-display" style="font-size:118px;line-height:1.02;color:#FF2E9B;margin-top:6px;">Take a Bite.</div>
    </div>
    <div style="position:absolute;left:96px;top:646px;display:inline-block;background:#FFF96D;padding:8px 20px;border-left:5px solid #FF2E9B;">
      <span style="font-size:18px;font-weight:900;letter-spacing:1.4px;color:#1E1B18;font-style:italic;">THE SWEET REVENGE OF AN ADULT</span>
    </div>
    <p style="position:absolute;left:96px;top:716px;width:636px;font-size:21px;font-weight:600;line-height:1.52;color:#4A3B32;">
      Không cần chờ một dịp đặc biệt để tự thưởng cho bản thân. Mỗi chiếc bánh kem nghệ thuật &amp; pastry thủ công tại WISH đều được làm mới mỗi sáng – ít đường, không hương liệu nhân tạo.
    </p>
    <div style="position:absolute;left:96px;bottom:78px;font-size:17px;font-weight:800;color:#007A8C;">
      {BRAND_COPY["website"]}  •  {BRAND_COPY["instagram"]}  •  {BRAND_COPY["address"]}  •  {BRAND_COPY["hours"]}
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;left:94px;top:924px;display:flex;align-items:center;gap:22px;background:#FFFFFF;padding:16px 24px 16px 16px;border:2.5px solid #00E5FF;box-shadow:0 14px 30px -12px rgba(0,122,140,0.22);">
      {qr}
      <div>
        <div style="font-size:12px;font-weight:900;letter-spacing:2px;color:#C81473;">ORDER ARTISANAL CAKES</div>
        <div style="font-size:24px;font-weight:900;color:#1E1B18;margin-top:2px;">wishesvn.store</div>
        <div style="font-size:13px;font-weight:700;color:#4A3B32;margin-top:4px;">Đặt trước 2 ngày • Giao 12km TP.HCM</div>
      </div>
    </div>
    <div style="position:absolute;right:84px;top:76px;filter:drop-shadow(0 16px 26px rgba(200,20,115,0.34));">{seal}</div>
    <div style="position:absolute;left:678px;top:372px;">{svg_star5(62, "#FFF96D", offset_shadow="#FF2E9B")}</div>
    <div style="position:absolute;right:96px;bottom:86px;">{svg_scalloped_heart(88, "#FF2E9B", inner_star="#FFF96D")}</div>
    <div style="position:absolute;left:708px;top:514px;">{svg_sparkle4(44, "#00E5FF")}</div>
    """

    html = _kv_shell(
        width=W,
        height=H,
        bg_html=bg_html,
        photo_html=photo_html,
        ornament_html=ornament_html,
        logo_html=logo_html,
        typo_html=typo_html,
        badges_html=badges_html,
    )
    return r.render_design(
        slug="KV_01_Hero_Billboard_16x9",
        html=html,
        width=W,
        height=H,
        out_png=KV_DIR / "KV_01_Hero_Billboard_16x9.png",
        out_psd=PSD_OUT_DIR / "KV_01_Hero_Billboard_16x9.psd",
        psd_groups=STANDARD_GROUPS,
    )


# ---------------------------------------------------------------------------
# 2. KV_02_POSM_Standee_4x5 (1600 x 2000)
# ---------------------------------------------------------------------------
def build_kv_02(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    W, H = 1600, 2000
    assert_display_english_only("Make a Wish.", "Take a Bite.")
    p_hero = file_uri(CAMPAIGN_DIR / "W0404.jpg")
    p_table = file_uri(CAMPAIGN_DIR / "W0697.jpg")
    logo_pink = wish_logo_uri("#FF2E9B", 340)
    seal = svg_curved_foil_seal(172, "BOUTIQUE FLAGSHIP", "GÒ VẤP • SAIGON")
    qr = svg_qr_code(BRAND_COPY["url"], 154)
    lace_band = svg_scalloped_lace_band(W, 54, "#FFFFFF", dot_fill="#00E5FF", band_h=24, direction="up")

    bg_html = """
    <div style="position:absolute;inset:0;background:
      radial-gradient(circle at 80% 85%, rgba(254,130,222,0.2) 0%, transparent 45%),
      radial-gradient(circle at 12% 72%, rgba(206,255,5,0.16) 0%, transparent 42%),
      #FFFFFF;"></div>
    <div class="awning-top-cyan" style="position:absolute;top:0;left:0;right:0;height:24px;"></div>
    """

    photo_html = f"""
    <div style="position:absolute;left:52px;top:48px;right:52px;height:1260px;border-radius:748px 748px 40px 40px;overflow:hidden;border:4px solid #FE82DE;box-shadow:0 28px 60px -24px rgba(200,20,115,0.26);">
      <img src="{p_hero}" alt="Standee Hero" style="width:100%;height:100%;object-fit:cover;object-position:50% 24%;"/>
    </div>
    <div style="position:absolute;right:68px;top:1346px;width:472px;height:316px;transform:rotate(2.2deg);border-radius:24px;overflow:hidden;border:5px solid #FFFFFF;outline:2.5px solid #00E5FF;box-shadow:0 22px 44px -14px rgba(0,122,140,0.32);">
      <img src="{p_table}" alt="Cake Spread" style="width:100%;height:100%;object-fit:cover;object-position:50% 48%;"/>
    </div>
    """

    ornament_html = f"""
    <div style="position:absolute;left:0;top:1244px;">{lace_band}</div>
    <div style="position:absolute;left:64px;top:1168px;">{svg_house_asym(110, "#CEFF05")}</div>
    <div style="position:absolute;right:74px;top:186px;">{svg_house_gable(94, "#00E5FF", door_cutout="#FFFFFF")}</div>
    <div style="position:absolute;left:0;right:0;bottom:0;height:18px;background:linear-gradient(90deg,#00E5FF 0%,#00E5FF 33%,#FF2E9B 33%,#FF2E9B 66%,#CEFF05 66%,#CEFF05 100%);"></div>
    """

    logo_html = f"""
    <img src="{logo_pink}" alt="Wish" style="position:absolute;left:84px;top:94px;height:184px;width:auto;filter:drop-shadow(0 8px 18px rgba(255,255,255,0.92));"/>
    """

    typo_html = f"""
    <div style="position:absolute;right:84px;top:92px;background:#FFFFFF;padding:8px 18px;border-left:4px solid #FF2E9B;">
      <span style="font-size:14px;font-weight:900;letter-spacing:2.4px;color:#007A8C;">WHIMSICAL • PLAYFUL • HYPERREAL</span>
    </div>
    <div style="position:absolute;left:76px;top:1346px;width:960px;">
      <div class="font-display" style="font-size:98px;line-height:0.98;color:#1E1B18;">Make a Wish.</div>
      <div class="font-display" style="font-size:104px;line-height:1.02;color:#FF2E9B;">Take a Bite.</div>
      <div style="font-size:21px;font-weight:900;color:#007A8C;font-style:italic;margin-top:14px;">The Sweet Revenge of an Adult</div>
      <p style="font-size:19px;font-weight:600;color:#4A3B32;margin-top:8px;">Tự trao cho mình niềm vui ngọt ngào – làm thủ công mới mỗi sáng.</p>
    </div>
    <div style="position:absolute;left:76px;bottom:62px;">
      <div style="font-size:12px;font-weight:900;letter-spacing:2.2px;color:#C81473;">FLAGSHIP BOUTIQUE • SAIGON</div>
      <div style="font-size:25px;font-weight:900;color:#1E1B18;margin-top:4px;">{BRAND_COPY["address"]}</div>
      <div style="font-size:17px;font-weight:700;color:#007A8C;margin-top:6px;">{BRAND_COPY["hours"]} • {BRAND_COPY["instagram"]} • {BRAND_COPY["email"]}</div>
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;right:74px;bottom:56px;display:flex;align-items:center;gap:18px;background:#ECFDFF;padding:16px 20px;border:2.5px solid #00E5FF;">
      <div style="text-align:right;">
        <div style="font-size:12px;font-weight:900;letter-spacing:1.8px;color:#007A8C;">SCAN TO ORDER</div>
        <div style="font-size:22px;font-weight:900;color:#1E1B18;margin-top:2px;">wishesvn.store</div>
        <div style="font-size:12.5px;font-weight:700;color:#C81473;margin-top:2px;">Menu • Cake Lab • Wish Club</div>
      </div>
      {qr}
    </div>
    <div style="position:absolute;left:64px;top:300px;filter:drop-shadow(0 12px 22px rgba(200,20,115,0.28));">{seal}</div>
    <div style="position:absolute;left:904px;top:1430px;">{svg_star5(62, "#FFF96D", offset_shadow="#FF2E9B")}</div>
    <div style="position:absolute;right:56px;top:1318px;">{svg_scalloped_heart(68, "#FF2E9B", inner_star="#FFF96D")}</div>
    """

    html = _kv_shell(
        width=W,
        height=H,
        bg_html=bg_html,
        photo_html=photo_html,
        ornament_html=ornament_html,
        logo_html=logo_html,
        typo_html=typo_html,
        badges_html=badges_html,
    )
    return r.render_design(
        slug="KV_02_POSM_Standee_4x5",
        html=html,
        width=W,
        height=H,
        out_png=KV_DIR / "KV_02_POSM_Standee_4x5.png",
        out_psd=PSD_OUT_DIR / "KV_02_POSM_Standee_4x5.psd",
        psd_groups=STANDARD_GROUPS,
    )


# ---------------------------------------------------------------------------
# 3. KV_03_Flagship_Square_1x1 (2048 x 2048) — Zero grey boxes, floating cake cutouts!
# ---------------------------------------------------------------------------
def build_kv_03(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    W, H = 2048, 2048
    assert_display_english_only("Signature Celebration Cakes", "Melon Cheesecake", "Signature Banoffee", "Make a Wish. Take a Bite.")
    c_melon = extract_studio_subject_rgba(
        CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Melon Cheesecake _ ⌀18cm.jpg",
        "melon_cheesecake_v5clean",
        max_dim=1500,
        center_rect=(0.35, 0.40, 0.65, 0.62),
        clean_ribbon_holes=False,
    )
    c_banoffee = extract_studio_subject_rgba(
        CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Signature Banoffee _ ⌀20cm.jpg",
        "signature_banoffee_v5clean",
        max_dim=1500,
        center_rect=(0.30, 0.42, 0.70, 0.62),
        clean_ribbon_holes=False,
    )
    logo_pink = wish_logo_uri("#FF2E9B", 340)
    seal_m = svg_curved_foil_seal(206, "MELON CHEESECAKE", "Ø18CM • 450.000Đ", bg_a="#00E5FF", bg_b="#007A8C", rim="#B5F7FF")
    seal_b = svg_curved_foil_seal(206, "CARAMEL BANOFFEE", "Ø20CM • 400.000Đ", bg_a="#FF2E9B", bg_b="#C81473", rim="#FE82DE")
    lace_top = svg_scalloped_lace_band(W, 48, "#FFFFFF", dot_fill="#FF2E9B", band_h=8, direction="down")

    bg_html = """
    <div style="position:absolute;inset:0;background:#FFFFFF;"></div>
    <div class="awning-top-pink" style="position:absolute;top:0;left:0;right:0;height:22px;"></div>
    <!-- Diagonal/Organic Dual Sweetcore Stage aligned cleanly to cake baselines -->
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2048 2048" style="position:absolute;inset:0;width:100%;height:100%;">
      <path d="M 0 430 Q 520 360 1024 440 L 940 1680 Q 480 1750 0 1670 Z" fill="#ECFDFF"/>
      <path d="M 1024 440 Q 1540 520 2048 420 L 2048 1690 Q 1500 1620 940 1680 Z" fill="#FFF0FA"/>
      <ellipse cx="520" cy="1338" rx="355" ry="48" fill="#CEFF05" fill-opacity="0.42"/>
      <ellipse cx="520" cy="1340" rx="338" ry="16" fill="#007A8C" fill-opacity="0.24"/>
      <ellipse cx="1512" cy="1338" rx="400" ry="48" fill="#FFF96D" fill-opacity="0.62"/>
      <ellipse cx="1512" cy="1340" rx="382" ry="16" fill="#8C5675" fill-opacity="0.24"/>
    </svg>
    """

    photo_html = f"""
    <!-- Floating Spotless Real Cake Cutouts bottom-aligned cleanly onto pedestal contact planes! -->
    <img src="{c_melon}" alt="Melon Cheesecake" style="position:absolute;left:110px;top:504px;width:820px;height:860px;object-fit:contain;object-position:50% 100%;filter:drop-shadow(0 10px 14px rgba(0,122,140,0.22));"/>
    <img src="{c_banoffee}" alt="Signature Banoffee" style="position:absolute;right:96px;top:506px;width:880px;height:860px;object-fit:contain;object-position:50% 100%;filter:drop-shadow(0 10px 14px rgba(200,20,115,0.22));"/>
    """

    ornament_html = f"""
    <div style="position:absolute;top:22px;left:0;">{lace_top}</div>
    <div style="position:absolute;left:96px;top:94px;">{svg_house_asym(110, "#CEFF05")}</div>
    <div style="position:absolute;right:104px;top:92px;">{svg_house_gable(94, "#00E5FF", door_cutout="#FFFFFF")}</div>
    <div style="position:absolute;left:954px;top:514px;">{svg_scalloped_heart(122, "#FF2E9B", inner_star="#FFF96D")}</div>
    """

    logo_html = f"""
    <img src="{logo_pink}" alt="Wish" style="position:absolute;left:50%;transform:translateX(-50%);top:72px;height:148px;width:auto;"/>
    """

    typo_html = f"""
    <div style="position:absolute;left:0;right:0;top:234px;text-align:center;">
      <h1 class="font-display" style="font-size:102px;line-height:1.05;color:#1E1B18;">Signature Celebration Cakes</h1>
      <div style="font-size:16px;font-weight:900;letter-spacing:3.2px;color:#007A8C;margin-top:6px;">HANDCRAFTED ARTISANAL CAT CAKES • SAIGON</div>
    </div>

    <div style="position:absolute;left:110px;top:1416px;width:820px;text-align:center;">
      <div class="font-display" style="font-size:72px;color:#1E1B18;">Melon Cheesecake</div>
      <div style="font-size:30px;font-weight:900;color:#007A8C;margin-top:6px;">ø18cm  •  450.000đ</div>
      <div style="font-size:21px;font-weight:600;color:#4A3B32;margin-top:10px;">Dưa lưới Nhật thanh mát &amp; kem phô mai mịn – ít đường</div>
    </div>

    <div style="position:absolute;right:110px;top:1416px;width:820px;text-align:center;">
      <div class="font-display" style="font-size:72px;color:#1E1B18;">Signature Banoffee</div>
      <div style="font-size:30px;font-weight:900;color:#C81473;margin-top:6px;">ø20cm  •  400.000đ</div>
      <div style="font-size:21px;font-weight:600;color:#4A3B32;margin-top:10px;">Caramel chuối chín, kem tươi béo mịn &amp; cacao đắng nhẹ</div>
    </div>

    <footer style="position:absolute;left:96px;right:96px;bottom:64px;text-align:center;border-top:2px solid rgba(30,27,24,0.12);padding-top:34px;">
      <div class="font-display" style="font-size:74px;color:#FF2E9B;">Make a Wish. Take a Bite.</div>
      <div style="font-size:21px;font-weight:700;color:#1E1B18;margin-top:10px;">{BRAND_COPY["delivery"]}</div>
      <div style="font-size:19px;font-weight:800;color:#007A8C;margin-top:12px;">{BRAND_COPY["website"]}  •  {BRAND_COPY["instagram"]}  •  {BRAND_COPY["address"]}  •  {BRAND_COPY["hours"]}</div>
    </footer>
    """

    badges_html = f"""
    <div style="position:absolute;left:98px;top:454px;filter:drop-shadow(0 12px 22px rgba(0,122,140,0.32));">{seal_m}</div>
    <div style="position:absolute;right:98px;top:454px;filter:drop-shadow(0 12px 22px rgba(200,20,115,0.32));">{seal_b}</div>
    <div style="position:absolute;left:984px;top:1272px;">{svg_star5(76, "#CEFF05", offset_shadow="#FF2E9B")}</div>
    <div style="position:absolute;left:764px;top:468px;">{svg_sparkle4(48, "#FFF96D")}</div>
    """

    html = _kv_shell(
        width=W,
        height=H,
        bg_html=bg_html,
        photo_html=photo_html,
        ornament_html=ornament_html,
        logo_html=logo_html,
        typo_html=typo_html,
        badges_html=badges_html,
    )
    return r.render_design(
        slug="KV_03_Flagship_Square_1x1",
        html=html,
        width=W,
        height=H,
        out_png=KV_DIR / "KV_03_Flagship_Square_1x1.png",
        out_psd=PSD_OUT_DIR / "KV_03_Flagship_Square_1x1.psd",
        psd_groups=STANDARD_GROUPS,
    )


# ---------------------------------------------------------------------------
# 4. SOCIAL_01_Brand_Manifesto_4x5 (1080 x 1350)
# ---------------------------------------------------------------------------
def build_social_01(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    W, H = 1080, 1350
    assert_display_english_only("Make a Wish. Take a Bite.", "Don't wait for a special occasion.", "Make every Tuesday a Wish.")
    p_hero = file_uri(CAMPAIGN_DIR / "W0581.jpg")
    chef_cut = extract_studio_subject_rgba(LOOKBOOK_DIR / "W0741.jpg", "lookbook_chef_w0741", max_dim=1200, center_rect=(0.38, 0.22, 0.62, 0.72))
    logo_pink = wish_logo_uri("#FF2E9B", 240)
    lace_wave = svg_scalloped_lace_band(W, 44, "#FFFFFF", dot_fill="#FF2E9B", band_h=20, direction="up")

    bg_html = """
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,#FFF0FA 0%,#FFFFFF 68%,#ECFDFF 100%);"></div>
    <div class="awning-top-pink" style="position:absolute;top:0;left:0;right:0;height:14px;"></div>
    """

    photo_html = f"""
    <div style="position:absolute;left:36px;top:36px;right:36px;height:790px;border-radius:504px 504px 36px 36px;overflow:hidden;border:4px solid #00E5FF;box-shadow:0 22px 48px -18px rgba(0,122,140,0.28);">
      <img src="{p_hero}" alt="Make a Wish" style="width:100%;height:100%;object-fit:cover;object-position:50% 24%;"/>
    </div>
    <!-- Floating Pastry Chef Cutout standing cleanly BELOW scalloped lace band! -->
    <img src="{chef_cut}" alt="WISH Pastry Chef" style="position:absolute;right:26px;top:844px;height:444px;width:auto;object-fit:contain;filter:drop-shadow(-8px 18px 26px rgba(30,27,24,0.24));"/>
    """

    ornament_html = f"""
    <div style="position:absolute;left:0;top:790px;">{lace_wave}</div>
    <div style="position:absolute;left:48px;top:734px;">{svg_house_asym(82, "#CEFF05")}</div>
    <div style="position:absolute;right:56px;top:126px;">{svg_house_gable(74, "#00E5FF", door_cutout="#FFFFFF")}</div>
    <div style="position:absolute;left:0;right:0;bottom:0;height:12px;background:#FF2E9B;"></div>
    """

    logo_html = f"""
    <img src="{logo_pink}" alt="Wish" style="position:absolute;left:64px;top:72px;height:126px;width:auto;filter:drop-shadow(0 6px 14px rgba(255,255,255,0.92));"/>
    """

    typo_html = f"""
    <div style="position:absolute;right:64px;top:78px;background:#FFFFFF;padding:6px 14px;border-left:4px solid #00E5FF;">
      <span class="font-display" style="font-size:24px;color:#1E1B18;">Make a Wish. Take a Bite.</span>
    </div>
    <div style="position:absolute;left:56px;top:874px;width:676px;">
      <div class="font-display" style="font-size:52px;line-height:1.12;color:#1E1B18;">Don't wait for a special occasion.</div>
      <div class="font-display" style="font-size:56px;line-height:1.12;color:#FF2E9B;margin-top:4px;">Make every Tuesday a Wish.</div>
      <p style="font-size:17.5px;font-weight:600;line-height:1.5;color:#4A3B32;margin-top:16px;">
        Bạn không cần một lý do để tự thưởng cho bản thân. Hãy ăn bánh khi vui, khi mệt, hay đơn giản chỉ là lúc thèm.
      </p>
      <div style="display:inline-block;margin-top:16px;background:#FFF96D;padding:6px 14px;border-left:4px solid #007A8C;">
        <span style="font-size:12.5px;font-weight:900;letter-spacing:2px;color:#1E1B18;">THE SWEET REVENGE OF AN ADULT</span>
      </div>
    </div>
    <div style="position:absolute;left:56px;right:56px;bottom:34px;border-top:1.5px solid rgba(30,27,24,0.12);padding-top:14px;display:flex;justify-content:space-between;font-size:13.5px;font-weight:800;">
      <span style="color:#1E1B18;">{BRAND_COPY["website"]}  •  {BRAND_COPY["instagram"]}</span>
      <span style="color:#C81473;">Phan Huy Ích, Gò Vấp  •  08:00 – 21:00</span>
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;left:592px;top:1102px;">{svg_star5(48, "#FFF96D", offset_shadow="#FF2E9B")}</div>
    <div style="position:absolute;right:54px;top:678px;">{svg_scalloped_heart(58, "#FF2E9B", inner_star="#FFF96D")}</div>
    """

    html = _kv_shell(
        width=W, height=H, bg_html=bg_html, photo_html=photo_html, ornament_html=ornament_html,
        logo_html=logo_html, typo_html=typo_html, badges_html=badges_html,
    )
    return r.render_design(
        slug="SOCIAL_01_Brand_Manifesto_4x5",
        html=html, width=W, height=H,
        out_png=KV_DIR / "SOCIAL_01_Brand_Manifesto_4x5.png",
        out_psd=PSD_OUT_DIR / "SOCIAL_01_Brand_Manifesto_4x5.psd",
        psd_groups=STANDARD_GROUPS,
    )


# ---------------------------------------------------------------------------
# 5. SOCIAL_02_CatCake_Menu_4x5 (1080 x 1350) — Zero 4-grey-box grid!
# ---------------------------------------------------------------------------
def build_social_02(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    W, H = 1080, 1350
    assert_display_english_only("Signature Cat Cakes", "Melon Cheesecake", "Signature Banoffee", "Banoffee Tux Cat", "Mewi Cheesecake")
    c_melon = extract_studio_subject_rgba(CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Melon Cheesecake _ ⌀18cm.jpg", "melon_cheesecake_v5clean", max_dim=1100, center_rect=(0.35, 0.40, 0.65, 0.62), clean_ribbon_holes=False)
    c_ban = extract_studio_subject_rgba(CATALOGUE_DIR / "BÁNH KEM - BÁNH SINH NHẬT" / "Signature Banoffee _ ⌀20cm.jpg", "signature_banoffee_v5clean", max_dim=1100, center_rect=(0.30, 0.42, 0.70, 0.62), clean_ribbon_holes=False)
    c_tux = extract_studio_subject_rgba(CATALOGUE_DIR / "BÁNH KEM NHỎ" / "Banoffee tux cat _ ⌀10cm.jpg", "banoffee_tux_cat", max_dim=1100, clean_ribbon_holes=True)
    c_mewi = extract_studio_subject_rgba(
        CATALOGUE_DIR / "BÁNH KEM NHỎ" / "Mewi Cheesecake _ ⌀12cm.jpg",
        "mewi_cheesecake",
        max_dim=1100,
        center_rect=(0.36, 0.41, 0.64, 0.61),
        clean_ribbon_holes=True,
    )
    logo_pink = wish_logo_uri("#FF2E9B", 220)
    lace_hdr = svg_scalloped_lace_band(W, 44, "#ECFDFF", dot_fill="#FF2E9B", band_h=12, direction="down")

    bg_html = """
    <div style="position:absolute;inset:0;background:#FFFFFF;"></div>
    <div style="position:absolute;top:0;left:0;right:0;height:284px;background:#ECFDFF;"></div>
    <div class="awning-top-pink" style="position:absolute;top:0;left:0;right:0;height:14px;"></div>
    <!-- Wide Organic Arch-Pill Pedestal Pads + Soft Warm Ground Contact Shadows -->
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1350" style="position:absolute;inset:0;width:100%;height:100%;">
      <rect x="44" y="344" width="478" height="364" rx="118" fill="#ECFDFF"/>
      <rect x="558" y="344" width="478" height="364" rx="118" fill="#FFF0FA"/>
      <rect x="44" y="766" width="478" height="366" rx="118" fill="#F6FFD1"/>
      <rect x="558" y="766" width="478" height="366" rx="118" fill="#FFFEE8"/>
      <ellipse cx="283" cy="692" rx="205" ry="15" fill="#C7D6DC" fill-opacity="0.34"/>
      <ellipse cx="797" cy="692" rx="212" ry="15" fill="#E6C2D7" fill-opacity="0.34"/>
      <ellipse cx="283" cy="1110" rx="194" ry="14" fill="#D2DC9C" fill-opacity="0.38"/>
      <ellipse cx="797" cy="1110" rx="194" ry="14" fill="#E2DAA0" fill-opacity="0.38"/>
    </svg>
    """

    photo_html = f"""
    <img src="{c_melon}" alt="Melon Cheesecake" style="position:absolute;left:74px;top:334px;width:420px;height:366px;object-fit:contain;object-position:50% 100%;filter:drop-shadow(0 14px 20px rgba(0,122,140,0.18));"/>
    <img src="{c_ban}" alt="Signature Banoffee" style="position:absolute;right:74px;top:334px;width:430px;height:366px;object-fit:contain;object-position:50% 100%;filter:drop-shadow(0 14px 20px rgba(200,20,115,0.18));"/>
    <img src="{c_tux}" alt="Banoffee Tux Cat" style="position:absolute;left:94px;top:770px;width:380px;height:348px;object-fit:contain;object-position:50% 100%;filter:drop-shadow(0 14px 20px rgba(30,27,24,0.18));"/>
    <img src="{c_mewi}" alt="Mewi Cheesecake" style="position:absolute;right:88px;top:762px;width:392px;height:356px;object-fit:contain;object-position:50% 100%;filter:drop-shadow(0 14px 20px rgba(200,20,115,0.18));"/>
    """

    ornament_html = f"""
    <div style="position:absolute;top:284px;left:0;">{lace_hdr}</div>
    <div style="position:absolute;left:56px;top:44px;">{svg_house_asym(74, "#CEFF05")}</div>
    <div style="position:absolute;right:56px;top:44px;">{svg_house_gable(64, "#00E5FF", door_cutout="#FFFFFF")}</div>
    <div style="position:absolute;left:0;right:0;bottom:0;height:12px;background:#FF2E9B;"></div>
    """

    logo_html = f"""
    <img src="{logo_pink}" alt="Wish" style="position:absolute;left:50%;transform:translateX(-50%);top:32px;height:88px;width:auto;"/>
    """

    def _cake_lbl(left: str, top: str, name_en: str, meta: str, price: str, col: str) -> str:
        return (
            f'<div style="position:absolute;{left};top:{top};width:420px;display:flex;justify-content:space-between;align-items:baseline;border-top:2px solid {col};padding-top:10px;">'
            f'<div><div class="font-display" style="font-size:32px;color:#1E1B18;line-height:1.1;">{name_en}</div>'
            f'<div style="font-size:13px;font-weight:700;color:#5E5650;">{meta}</div></div>'
            f'<div style="font-size:24px;font-weight:900;color:{col};">{price}</div></div>'
        )

    typo_html = (
        f"""
        <div style="position:absolute;left:0;right:0;top:128px;text-align:center;">
          <h1 class="font-display" style="font-size:74px;color:#1E1B18;line-height:1.06;">Signature Cat Cakes</h1>
          <div style="font-size:15px;font-weight:700;color:#4A3B32;margin-top:6px;">Bánh kem tạo hình thủ công mỗi sáng • Ít đường, không hương liệu nhân tạo</div>
        </div>
        """
        + _cake_lbl("left:74px", "716px", "Melon Cheesecake", "Celebration • ø18cm", "450.000đ", "#007A8C")
        + _cake_lbl("right:74px", "716px", "Signature Banoffee", "Celebration • ø20cm", "400.000đ", "#C81473")
        + _cake_lbl("left:74px", "1144px", "Banoffee Tux Cat", "Petite • ø10cm", "280.000đ", "#4E6300")
        + _cake_lbl("right:74px", "1144px", "Mewi Cheesecake", "Petite • ø12cm", "300.000đ", "#C81473")
        + f"""
        <footer style="position:absolute;left:56px;right:56px;bottom:28px;text-align:center;">
          <div style="font-size:13.5px;font-weight:700;color:#1E1B18;">{BRAND_COPY["delivery"]}</div>
          <div style="font-size:13px;font-weight:800;color:#007A8C;margin-top:4px;">{BRAND_COPY["website"]}  •  {BRAND_COPY["instagram"]}  •  Phan Huy Ích, Gò Vấp  •  08:00 – 21:00</div>
        </footer>
        """
    )

    badges_html = f"""
    <div style="position:absolute;left:512px;top:526px;">{svg_scalloped_heart(56, "#FF2E9B", inner_star="#FFF96D")}</div>
    <div style="position:absolute;left:514px;top:946px;">{svg_star5(54, "#CEFF05", offset_shadow="#00E5FF")}</div>
    """

    html = _kv_shell(
        width=W, height=H, bg_html=bg_html, photo_html=photo_html, ornament_html=ornament_html,
        logo_html=logo_html, typo_html=typo_html, badges_html=badges_html,
    )
    return r.render_design(
        slug="SOCIAL_02_CatCake_Menu_4x5",
        html=html, width=W, height=H,
        out_png=KV_DIR / "SOCIAL_02_CatCake_Menu_4x5.png",
        out_psd=PSD_OUT_DIR / "SOCIAL_02_CatCake_Menu_4x5.psd",
        psd_groups=STANDARD_GROUPS,
    )


# ---------------------------------------------------------------------------
# 6. SOCIAL_03_Couture_Packaging_Unboxing_4x5 (1080 x 1350)
# ---------------------------------------------------------------------------
def build_social_03(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    W, H = 1080, 1350
    assert_display_english_only("Unwrap Your Wish.", "Make a Wish. Take a Bite.")
    p_lineup_path = resolve_store_render("09_packaging_lineup_studio.png")
    p_l_path = resolve_pkg_render("hero_size_l.png")
    p_m_path = resolve_pkg_render("hero_size_m.png")
    p_s_path = resolve_pkg_render("hero_size_s_xs.png")
    p_lineup = file_uri(p_lineup_path)
    p_l = file_uri(p_l_path)
    p_m = file_uri(p_m_path)
    p_s = file_uri(p_s_path)
    bg_l = studio_edge_bg_css(p_l_path)
    bg_m = studio_edge_bg_css(p_m_path)
    bg_s = studio_edge_bg_css(p_s_path)
    bg_lineup = studio_edge_bg_css(p_lineup_path)
    logo_pink = wish_logo_uri("#FF2E9B", 220)
    seal = svg_curved_foil_seal(128, "COUTURE PACKAGING", "SIZE L • M • S • XS")
    lace = svg_scalloped_lace_band(W, 44, "#FFFFFF", dot_fill="#00E5FF", band_h=10, direction="up")

    bg_html = """
    <div style="position:absolute;inset:0;background:
      radial-gradient(circle at 18% 18%, rgba(254,130,222,0.18) 0%, transparent 45%),
      radial-gradient(circle at 84% 78%, rgba(0,229,255,0.15) 0%, transparent 45%),
      #FFFFFF;"></div>
    <div class="awning-top-cyan" style="position:absolute;top:0;left:540px;right:0;height:14px;"></div>
    <div class="awning-top-pink" style="position:absolute;top:0;left:0;width:540px;height:14px;"></div>
    """

    photo_html = f"""
    <!-- Wide Curved Arch 3D Lineup Banner -->
    <div style="position:absolute;left:42px;top:242px;right:42px;height:466px;border-radius:498px 498px 28px 28px;overflow:hidden;border:3.5px solid #FE82DE;background:{bg_lineup};box-shadow:0 24px 48px -18px rgba(200,20,115,0.24);">
      <img src="{p_lineup}" alt="3D Lineup" style="width:100%;height:100%;object-fit:contain;object-position:50% 54%;"/>
    </div>
    <!-- Asymmetrical Editorial Collage (1 Hero Tall Arch + 1 Tilted Capsule + 1 Overlapping Medallion) -->
    <div style="position:absolute;left:48px;top:734px;width:446px;height:406px;border-radius:223px 223px 24px 24px;overflow:hidden;border:3.5px solid #FF2E9B;background:{bg_l};box-shadow:0 22px 40px -16px rgba(200,20,115,0.26);">
      <img src="{p_l}" alt="Size L" style="width:100%;height:100%;object-fit:cover;object-position:50% 50%;"/>
    </div>
    <div style="position:absolute;left:526px;top:744px;width:506px;height:230px;border-radius:26px 96px 26px 26px;overflow:hidden;border:3.5px solid #00E5FF;background:{bg_m};transform:rotate(-1.5deg);box-shadow:0 20px 36px -14px rgba(0,122,140,0.24);">
      <img src="{p_m}" alt="Size M" style="width:100%;height:100%;object-fit:contain;object-position:50% 50%;-webkit-mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);mask-image:linear-gradient(90deg,transparent 0%,#000 10%,#000 90%,transparent 100%);"/>
    </div>
    <div style="position:absolute;right:48px;top:956px;width:296px;height:222px;border-radius:111px;overflow:hidden;border:4px solid #CEFF05;background:{bg_s};transform:rotate(2.4deg);box-shadow:0 18px 34px -12px rgba(78,99,0,0.28), 0 0 0 3px #FF2E9B;">
      <img src="{p_s}" alt="Size S XS" style="width:100%;height:100%;object-fit:cover;object-position:50% 50%;"/>
    </div>
    """

    ornament_html = f"""
    <div style="position:absolute;left:0;top:666px;">{lace}</div>
    <div style="position:absolute;left:50px;top:150px;">{svg_house_asym(68, "#CEFF05")}</div>
    <div style="position:absolute;left:0;right:0;bottom:0;height:12px;background:#FF2E9B;"></div>
    """

    logo_html = f"""
    <img src="{logo_pink}" alt="Wish" style="position:absolute;left:52px;top:36px;height:94px;width:auto;"/>
    """

    typo_html = f"""
    <div style="position:absolute;right:54px;top:50px;text-align:right;">
      <div style="font-size:13px;font-weight:900;letter-spacing:2.2px;color:#007A8C;">3D STUDIO &amp; PRINT ARCHITECTURE</div>
      <div style="font-size:16px;font-weight:900;color:#C81473;margin-top:4px;">Size L • Size M • Size S • Size XS</div>
    </div>
    <h1 class="font-display" style="position:absolute;left:134px;top:144px;font-size:74px;color:#1E1B18;">Unwrap Your Wish.</h1>

    <div style="position:absolute;left:52px;top:1154px;width:440px;">
      <div style="font-size:15px;font-weight:900;letter-spacing:0.6px;color:#C81473;">01 / HOUSE BOX (SIZE L)</div>
      <div style="font-size:13.5px;font-weight:600;color:#4A3B32;margin-top:3px;">24×24×18 cm • Pitched Dollhouse Cake Box &amp; Satin Ties</div>
    </div>
    <div style="position:absolute;left:522px;top:990px;width:206px;">
      <div style="font-size:14px;font-weight:900;letter-spacing:0.4px;color:#007A8C;">02 / MUSIC SLEEVE (M)</div>
      <div style="font-size:13px;font-weight:600;color:#4A3B32;margin-top:2px;">22×14×9 cm • Pull-Out Pastry Tray</div>
    </div>
    <div style="position:absolute;left:522px;top:1076px;width:206px;">
      <div style="font-size:14px;font-weight:900;letter-spacing:0.4px;color:#4E6300;">03 / CUBE &amp; BAG (S/XS)</div>
      <div style="font-size:13px;font-weight:600;color:#4A3B32;margin-top:2px;">12×12×10 • 15×10×20 Bag</div>
    </div>

    <footer style="position:absolute;left:52px;right:52px;bottom:26px;border-top:1.5px solid rgba(30,27,24,0.12);padding-top:14px;display:flex;justify-content:space-between;align-items:baseline;">
      <span class="font-display" style="font-size:38px;color:#FF2E9B;">Make a Wish. Take a Bite.</span>
      <span style="font-size:13px;font-weight:800;color:#007A8C;">{BRAND_COPY["website"]} • Phan Huy Ích, Gò Vấp • 48H Freshness</span>
    </footer>
    """

    badges_html = f"""
    <div style="position:absolute;right:46px;top:134px;filter:drop-shadow(0 10px 18px rgba(200,20,115,0.28));">{seal}</div>
    <div style="position:absolute;left:470px;top:724px;">{svg_star5(44, "#FFF96D", offset_shadow="#FF2E9B")}</div>
    <div style="position:absolute;left:718px;top:1168px;">{svg_scalloped_heart(46, "#FF2E9B", inner_star="#FFF96D")}</div>
    """

    html = _kv_shell(
        width=W, height=H, bg_html=bg_html, photo_html=photo_html, ornament_html=ornament_html,
        logo_html=logo_html, typo_html=typo_html, badges_html=badges_html,
    )
    return r.render_design(
        slug="SOCIAL_03_Couture_Packaging_Unboxing_4x5",
        html=html, width=W, height=H,
        out_png=KV_DIR / "SOCIAL_03_Couture_Packaging_Unboxing_4x5.png",
        out_psd=PSD_OUT_DIR / "SOCIAL_03_Couture_Packaging_Unboxing_4x5.psd",
        psd_groups=STANDARD_GROUPS,
    )


# ---------------------------------------------------------------------------
# 7. SOCIAL_04_WishClub_Loyalty_1x1 (1200 x 1200) — Asymmetrical Perforated Stamp-Tickets!
# ---------------------------------------------------------------------------
def build_social_04(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    W, H = 1200, 1200
    assert_display_english_only("Wish Club", "Ode to Wish", "Wish-Chu")
    logo_pink = wish_logo_uri("#FF2E9B", 220)
    chef_cut = extract_studio_subject_rgba(LOOKBOOK_DIR / "W0741.jpg", "lookbook_chef_w0741", max_dim=1100, center_rect=(0.38, 0.22, 0.62, 0.72))
    seal = svg_curved_foil_seal(154, "VIP LOYALTY", "10.000Đ = 1 PT", bg_a="#FF2E9B", bg_b="#C81473")
    lace = svg_scalloped_lace_band(W, 44, "#ECFDFF", dot_fill="#00E5FF", band_h=8, direction="down")

    bg_html = """
    <div style="position:absolute;inset:0;background:#FFFFFF;"></div>
    <div class="pinstripe-aqua" style="position:absolute;top:0;left:0;right:0;height:312px;"></div>
    <div class="awning-top-pink" style="position:absolute;top:0;left:0;right:0;height:14px;"></div>
    """

    photo_html = f"""
    <div style="position:absolute;right:48px;bottom:42px;width:236px;height:236px;border-radius:50%;overflow:hidden;border:4px solid #00E5FF;background:#ECFDFF;box-shadow:0 16px 32px -12px rgba(0,122,140,0.28);">
      <img src="{chef_cut}" alt="Wish Club Member" style="width:100%;height:100%;object-fit:cover;object-position:50% 6%;"/>
    </div>
    """

    ticket_ode_svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 490" width="500" height="490">
      <path d="M 24 0 H 476 A 24 24 0 0 0 500 24 V 214 A 18 18 0 0 0 500 250 V 466 A 24 24 0 0 0 476 490 H 24 A 24 24 0 0 0 0 466 V 250 A 18 18 0 0 0 0 214 V 24 A 24 24 0 0 0 24 0 Z" fill="#ECFDFF" stroke="#00E5FF" stroke-width="3"/>
      <line x1="78" y1="16" x2="78" y2="474" stroke="#007A8C" stroke-width="2" stroke-dasharray="7 7" stroke-opacity="0.45"/>
      <rect x="0" y="0" width="78" height="490" fill="#00E5FF" fill-opacity="0.22"/>
    </svg>
    """
    ticket_vip_svg = """
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 536 530" width="536" height="530">
      <path d="M 26 0 H 510 A 26 26 0 0 0 536 26 V 240 A 20 20 0 0 0 536 280 V 504 A 26 26 0 0 0 510 530 H 26 A 26 26 0 0 0 0 504 V 280 A 20 20 0 0 0 0 240 V 26 A 26 26 0 0 0 26 0 Z" fill="#FFF0FA" stroke="#FF2E9B" stroke-width="3.2"/>
      <line x1="20" y1="108" x2="516" y2="108" stroke="#FF2E9B" stroke-width="1.8" stroke-dasharray="6 6" stroke-opacity="0.5"/>
    </svg>
    """

    ornament_html = f"""
    <div style="position:absolute;top:312px;left:0;">{lace}</div>
    <div style="position:absolute;left:56px;top:244px;right:56px;height:56px;background:repeating-linear-gradient(90deg,#00E5FF 0,#00E5FF 24px,#FF2E9B 24px,#FF2E9B 48px);padding:5px;">
      <div style="width:100%;height:100%;background:#FFF96D;display:flex;align-items:center;justify-content:center;border:1.5px solid #1E1B18;">
        <span style="font-size:17px;font-weight:900;letter-spacing:2.2px;color:#1E1B18;">10.000đ = 1 POINT  •  TỰ ĐỘNG KÍCH HOẠT BẰNG SỐ ĐIỆN THOẠI</span>
      </div>
    </div>
    <div style="position:absolute;left:48px;top:384px;transform:rotate(-1.5deg);filter:drop-shadow(0 18px 28px rgba(0,122,140,0.16));">{ticket_ode_svg}</div>
    <div style="position:absolute;right:46px;top:336px;transform:rotate(1.2deg);filter:drop-shadow(0 22px 34px rgba(200,20,115,0.22));">{ticket_vip_svg}</div>
    <div style="position:absolute;left:0;right:0;bottom:0;height:12px;background:linear-gradient(90deg,#00E5FF 0%,#FF2E9B 50%,#CEFF05 100%);"></div>
    """

    logo_html = f"""
    <img src="{logo_pink}" alt="Wish" style="position:absolute;left:56px;top:38px;height:94px;width:auto;"/>
    """

    typo_html = f"""
    <div style="position:absolute;right:56px;top:52px;text-align:right;">
      <div style="font-size:13px;font-weight:900;letter-spacing:2.4px;color:#007A8C;">MEMBERSHIP &amp; COLLECTOR PASS</div>
      <div style="font-size:13px;font-weight:700;color:#C81473;margin-top:4px;">Chương Trình Khách Hàng Thân Thiết</div>
    </div>
    <h1 class="font-display" style="position:absolute;left:0;right:0;top:114px;text-align:center;font-size:88px;color:#1E1B18;">Wish Club</h1>

    <div style="position:absolute;left:48px;top:384px;width:500px;height:490px;transform:rotate(-1.5deg);">
      <div style="position:absolute;left:18px;top:140px;width:44px;text-align:center;writing-mode:vertical-rl;transform:rotate(180deg);font-size:13px;font-weight:900;letter-spacing:3px;color:#007A8C;">PASS NO. 01 • WELCOME</div>
      <div style="margin-left:96px;padding:30px 28px 24px 16px;">
        <div style="font-size:12px;font-weight:900;letter-spacing:2px;color:#007A8C;">0–399 ĐIỂM TÍCH LŨY</div>
        <div class="font-display" style="font-size:52px;color:#1E1B18;margin-top:4px;line-height:1.06;">Ode to Wish</div>
        <div style="font-size:16px;font-weight:700;color:#4A3B32;margin-top:4px;">Tích lũy &lt; 4.000.000đ (0–399 điểm)</div>
        <div style="font-size:56px;font-weight:900;color:#007A8C;margin-top:16px;line-height:1;">10% OFF</div>
        <div style="font-size:16px;font-weight:800;color:#1E1B18;margin-top:6px;padding-bottom:12px;border-bottom:1.5px solid rgba(0,122,140,0.22);">Tặng ngay cho hóa đơn đầu tiên</div>
        <ul style="list-style:none;margin-top:14px;display:flex;flex-direction:column;gap:10px;font-size:15px;font-weight:600;color:#1E1B18;">
          <li>✦ Voucher sinh nhật <strong>50.000đ</strong></li>
          <li>✦ Tích điểm mọi đơn bánh kem &amp; pastry</li>
          <li>✦ Kích hoạt tự động bằng số điện thoại</li>
          <li>✦ Đổi điểm nâng hạng &amp; quà WISH</li>
        </ul>
      </div>
    </div>

    <div style="position:absolute;right:46px;top:336px;width:536px;height:530px;transform:rotate(1.2deg);">
      <div style="padding:26px 34px 24px 34px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:12px;font-weight:900;letter-spacing:2px;color:#C81473;">VIP COLLECTOR PASS • TIER 02</span>
          <span style="font-size:14px;color:#FF2E9B;letter-spacing:4px;">★ ★ ★ ★</span>
        </div>
        <div class="font-display" style="font-size:56px;color:#FF2E9B;margin-top:4px;line-height:1.05;">Wish-Chu</div>
        <div style="font-size:16.5px;font-weight:800;color:#4A3B32;margin-top:18px;">Tích lũy ≥ 4.000.000đ (400+ điểm)</div>
        <div style="font-size:62px;font-weight:900;color:#C81473;margin-top:14px;line-height:1;">25% OFF</div>
        <div style="font-size:16px;font-weight:800;color:#1E1B18;margin-top:6px;padding-bottom:12px;border-bottom:1.5px solid rgba(200,20,115,0.2);">Quà lên hạng 1 hóa đơn (tối đa 100.000đ)</div>
        <ul style="list-style:none;margin-top:14px;display:flex;flex-direction:column;gap:10px;font-size:15.5px;font-weight:600;color:#1E1B18;">
          <li>✦ Nhận voucher sinh nhật <strong>100.000đ</strong></li>
          <li>✦ Tích điểm mọi hóa đơn bánh kem &amp; pastry</li>
          <li>✦ Ưu tiên đặt bánh mới &amp; ưu đãi độc quyền</li>
          <li>✦ Quy đổi điểm nhận merchandise từ WISH</li>
        </ul>
      </div>
    </div>

    <div style="position:absolute;left:56px;bottom:52px;width:780px;">
      <div style="font-size:13px;font-weight:900;letter-spacing:2px;color:#C81473;">JOIN AT WISHESVN.STORE</div>
      <div style="font-size:17px;font-weight:600;color:#1E1B18;margin-top:4px;">Tự động kích hoạt bằng SĐT ngay từ hóa đơn đầu tiên tại cửa hàng hoặc online.</div>
      <div style="font-size:16px;font-weight:800;color:#007A8C;margin-top:10px;">{BRAND_COPY["website"]}  •  {BRAND_COPY["instagram"]}  •  {BRAND_COPY["address"]}  •  08:00 – 21:00</div>
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;left:500px;top:814px;filter:drop-shadow(0 12px 22px rgba(200,20,115,0.32));">{seal}</div>
    <div style="position:absolute;left:162px;top:160px;">{svg_star5(48, "#CEFF05", offset_shadow="#00E5FF")}</div>
    <div style="position:absolute;right:162px;top:160px;">{svg_scalloped_heart(52, "#FF2E9B", inner_star="#FFF96D")}</div>
    """

    html = _kv_shell(
        width=W, height=H, bg_html=bg_html, photo_html=photo_html, ornament_html=ornament_html,
        logo_html=logo_html, typo_html=typo_html, badges_html=badges_html,
    )
    return r.render_design(
        slug="SOCIAL_04_WishClub_Loyalty_1x1",
        html=html, width=W, height=H,
        out_png=KV_DIR / "SOCIAL_04_WishClub_Loyalty_1x1.png",
        out_psd=PSD_OUT_DIR / "SOCIAL_04_WishClub_Loyalty_1x1.psd",
        psd_groups=STANDARD_GROUPS,
    )


# ---------------------------------------------------------------------------
# 8. SOCIAL_05_GoVap_Boutique_Invite_4x5 (1080 x 1350) — STRICTLY ENGLISH "Visit Our Saigon Flagship"!
# ---------------------------------------------------------------------------
def build_social_05(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    W, H = 1080, 1350
    assert_display_english_only("Visit Our Saigon Flagship")
    p_ext = file_uri(resolve_store_render("01_hero_3quarter_exterior.png"))
    p_int = file_uri(resolve_store_render("03_interior_counter_showcase.png"))
    logo_pink = wish_logo_uri("#FF2E9B", 220)
    qr = svg_qr_code(BRAND_COPY["url"], 112)
    seal = svg_curved_foil_seal(124, "FLAGSHIP BOUTIQUE", "OPEN 08:00 - 21:00", bg_a="#00E5FF", bg_b="#007A8C", rim="#B5F7FF")

    bg_html = """
    <div style="position:absolute;inset:0;background:
      radial-gradient(circle at 86% 24%, rgba(206,255,5,0.16) 0%, transparent 44%),
      radial-gradient(circle at 14% 78%, rgba(254,130,222,0.18) 0%, transparent 45%),
      #FFFFFF;"></div>
    <div class="awning-top-pink" style="position:absolute;top:0;left:0;right:0;height:14px;"></div>
    """

    photo_html = f"""
    <!-- Main Arch Architectural Storefront Frame -->
    <div style="position:absolute;left:48px;top:248px;right:48px;height:574px;border-radius:492px 492px 32px 32px;overflow:hidden;border:4px solid #FE82DE;box-shadow:0 24px 52px -18px rgba(30,27,24,0.26);">
      <img src="{p_ext}" alt="3D Storefront" style="width:100%;height:100%;object-fit:cover;"/>
    </div>
    <!-- Overlapping Cutout Interior Showcase Cameo -->
    <div style="position:absolute;left:64px;top:734px;width:544px;height:336px;transform:rotate(-2deg);border-radius:26px;overflow:hidden;border:5px solid #FFFFFF;outline:3px solid #00E5FF;box-shadow:0 22px 44px -16px rgba(0,122,140,0.3);">
      <img src="{p_int}" alt="Interior Vitrine" style="width:100%;height:100%;object-fit:cover;"/>
    </div>
    """

    ornament_html = f"""
    <div style="position:absolute;right:52px;top:730px;">{svg_house_asym(92, "#CEFF05")}</div>
    <div style="position:absolute;left:42px;top:706px;">{svg_house_gable(70, "#00E5FF", door_cutout="#FFFFFF")}</div>
    <div style="position:absolute;left:0;right:0;bottom:0;height:14px;background:#00E5FF;"></div>
    """

    logo_html = f"""
    <img src="{logo_pink}" alt="Wish" style="position:absolute;left:52px;top:36px;height:96px;width:auto;"/>
    """

    typo_html = f"""
    <div style="position:absolute;right:54px;top:50px;text-align:right;">
      <div style="font-size:12px;font-weight:900;letter-spacing:2.2px;color:#007A8C;">SAIGON FLAGSHIP • BLENDER 3D ARCHITECTURE</div>
      <div style="font-size:13px;font-weight:700;color:#C81473;margin-top:4px;">Góc tiệm bánh Parisian-Seoul Sweetcore giữa lòng Gò Vấp</div>
    </div>
    <h1 class="font-display" style="position:absolute;left:52px;top:144px;font-size:74px;color:#1E1B18;line-height:1.05;">Visit Our Saigon Flagship</h1>

    <div style="position:absolute;right:56px;top:848px;width:368px;">
      <div style="font-size:12px;font-weight:900;letter-spacing:2px;color:#C81473;">BOUTIQUE ADDRESS</div>
      <div style="font-size:24px;font-weight:900;color:#1E1B18;margin-top:4px;">Phan Huy Ích, Gò Vấp</div>
      <div style="font-size:14.5px;font-weight:600;color:#4A3B32;margin-top:4px;">TP. Hồ Chí Minh • Giao tươi bán kính 12km</div>

      <div style="margin-top:20px;border-top:2px solid #FE82DE;padding-top:14px;">
        <div style="font-size:12px;font-weight:900;letter-spacing:2px;color:#007A8C;">OPENING HOURS</div>
        <div style="font-size:24px;font-weight:900;color:#1E1B18;margin-top:4px;">08:00 – 21:00 Daily</div>
        <div style="font-size:14px;font-weight:800;color:#C81473;margin-top:4px;">Dine-in • Takeaway • Pre-order</div>
      </div>
    </div>

    <div style="position:absolute;left:56px;right:56px;bottom:34px;border-top:1.5px solid rgba(30,27,24,0.12);padding-top:16px;display:flex;align-items:center;justify-content:space-between;">
      <div style="font-size:16px;font-weight:800;color:#007A8C;">
        {BRAND_COPY["website"]}  •  {BRAND_COPY["instagram"]}  •  {BRAND_COPY["email"]}
      </div>
      <div style="display:flex;align-items:center;gap:14px;">
        <span style="font-size:12px;font-weight:900;color:#1E1B18;text-align:right;">SCAN TO<br/>VISIT &amp; ORDER</span>
        {qr}
      </div>
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;right:54px;top:248px;filter:drop-shadow(0 10px 18px rgba(0,122,140,0.28));">{seal}</div>
    <div style="position:absolute;left:572px;top:712px;">{svg_star5(48, "#FFF96D", offset_shadow="#FF2E9B")}</div>
    <div style="position:absolute;right:394px;top:1032px;">{svg_scalloped_heart(48, "#FF2E9B", inner_star="#FFF96D")}</div>
    """

    html = _kv_shell(
        width=W, height=H, bg_html=bg_html, photo_html=photo_html, ornament_html=ornament_html,
        logo_html=logo_html, typo_html=typo_html, badges_html=badges_html,
    )
    return r.render_design(
        slug="SOCIAL_05_GoVap_Boutique_Invite_4x5",
        html=html, width=W, height=H,
        out_png=KV_DIR / "SOCIAL_05_GoVap_Boutique_Invite_4x5.png",
        out_psd=PSD_OUT_DIR / "SOCIAL_05_GoVap_Boutique_Invite_4x5.psd",
        psd_groups=STANDARD_GROUPS,
    )


# ---------------------------------------------------------------------------
# 9. SOCIAL_06_Story_DailyBakes_9x16 (1080 x 1920) — Zero 3-rectangle bars!
# ---------------------------------------------------------------------------
def build_social_06(r: WishChromiumPsdRenderer) -> Dict[str, Any]:
    W, H = 1080, 1920
    assert_display_english_only("Fresh Morning Bakes", "Cinnamon Roll", "Signature Tart", "Wishes Cookie")
    c_roll = extract_studio_subject_rgba(CATALOGUE_DIR / "BÁNH NƯỚNG" / "Cinnamon Roll.jpg", "cinnamon_roll", max_dim=1100, center_rect=(0.38, 0.42, 0.62, 0.56), shadow_chroma_max=10.5, shadow_L_min=74.0)
    c_tart = extract_studio_subject_rgba(CATALOGUE_DIR / "BÁNH NƯỚNG" / "Tart.jpg", "signature_tart", max_dim=1100, shadow_chroma_max=10.5, shadow_L_min=74.0)
    c_cook = extract_studio_subject_rgba(CATALOGUE_DIR / "BÁNH NƯỚNG" / "Wishes Cookie.jpg", "wishes_cookie", max_dim=1100, shadow_chroma_max=7.5, shadow_L_min=112.0)
    logo_pink = wish_logo_uri("#FF2E9B", 240)
    lace_top = svg_scalloped_lace_band(W, 48, "#FFFFFF", dot_fill="#00E5FF", band_h=8, direction="down")

    bg_html = """
    <div style="position:absolute;inset:0;background:#FFFFFF;"></div>
    <div class="awning-top-cyan" style="position:absolute;top:0;left:0;right:0;height:18px;"></div>
    <!-- Playful Organic Pastel Clouds + Full-Bleed Scalloped Wave CTA Band -->
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920" style="position:absolute;inset:0;width:100%;height:100%;">
      <ellipse cx="290" cy="570" rx="250" ry="190" fill="#ECFDFF"/>
      <ellipse cx="780" cy="990" rx="260" ry="190" fill="#FFF0FA"/>
      <ellipse cx="295" cy="1400" rx="255" ry="190" fill="#F6FFD1"/>
      <path d="M 0 1690 Q 540 1630 1080 1690 L 1080 1920 L 0 1920 Z" fill="#FF2E9B"/>
    </svg>
    """

    photo_html = f"""
    <img src="{c_roll}" alt="Cinnamon Roll" style="position:absolute;left:64px;top:384px;width:454px;height:376px;object-fit:contain;filter:drop-shadow(0 20px 24px rgba(0,122,140,0.2));"/>
    <img src="{c_tart}" alt="Signature Tart" style="position:absolute;right:52px;top:810px;width:490px;height:372px;object-fit:contain;filter:drop-shadow(0 20px 24px rgba(200,20,115,0.2));"/>
    <img src="{c_cook}" alt="Wishes Cookie" style="position:absolute;left:54px;top:1196px;width:468px;height:396px;object-fit:contain;filter:drop-shadow(0 20px 24px rgba(78,99,0,0.2));"/>
    """

    ornament_html = f"""
    <div style="position:absolute;top:18px;left:0;">{lace_top}</div>
    <div style="position:absolute;left:56px;top:86px;">{svg_house_asym(84, "#CEFF05")}</div>
    <div style="position:absolute;right:56px;top:86px;">{svg_house_gable(74, "#00E5FF", door_cutout="#FFFFFF")}</div>
    """

    logo_html = f"""
    <img src="{logo_pink}" alt="Wish" style="position:absolute;left:50%;transform:translateX(-50%);top:58px;height:122px;width:auto;"/>
    """

    typo_html = f"""
    <div style="position:absolute;left:0;right:0;top:196px;text-align:center;">
      <h1 class="font-display" style="font-size:92px;color:#1E1B18;line-height:1.06;">Fresh Morning Bakes</h1>
      <div style="font-size:19px;font-weight:700;color:#4A3B32;margin-top:8px;">Nướng mới mỗi sáng 08:00 AM • Ít đường, không chất bảo quản</div>
    </div>

    <div style="position:absolute;right:64px;top:442px;width:450px;">
      <div style="font-size:13px;font-weight:900;letter-spacing:2px;color:#007A8C;">WARM BAKE • CACAO QUẾ</div>
      <div class="font-display" style="font-size:56px;color:#1E1B18;margin-top:4px;">Cinnamon Roll</div>
      <p style="font-size:18px;font-weight:600;color:#4A3B32;line-height:1.45;margin-top:6px;">Bánh cuộn quế mềm xốp, nhân kem cacao–quế thơm ấm, phủ glaze đường mịn.</p>
      <div style="font-size:42px;font-weight:900;color:#FF2E9B;margin-top:14px;">55.000đ</div>
    </div>

    <div style="position:absolute;left:64px;top:868px;width:440px;">
      <div style="font-size:13px;font-weight:900;letter-spacing:2px;color:#C81473;">COMBO 3: 120.000đ (SAVE 15K)</div>
      <div class="font-display" style="font-size:56px;color:#1E1B18;margin-top:4px;">Signature Tart</div>
      <p style="font-size:18px;font-weight:600;color:#4A3B32;line-height:1.45;margin-top:6px;">Vỏ puff pastry giòn xốp ít đường. 3 vị: Trứng sữa Ube, Kem trứng &amp; Socola.</p>
      <div style="font-size:42px;font-weight:900;color:#007A8C;margin-top:14px;">45.000đ</div>
    </div>

    <div style="position:absolute;right:64px;top:1278px;width:450px;">
      <div style="font-size:13px;font-weight:900;letter-spacing:2px;color:#4E6300;">BOX 6 MẪU (LẺ 25K)</div>
      <div class="font-display" style="font-size:56px;color:#1E1B18;margin-top:4px;">Wishes Cookie</div>
      <p style="font-size:18px;font-weight:600;color:#4A3B32;line-height:1.45;margin-top:6px;">Bánh quy bơ thủ công ngoài giòn trong dẻo mềm với 6 tạo hình độc quyền.</p>
      <div style="font-size:42px;font-weight:900;color:#C81473;margin-top:14px;">120.000đ</div>
    </div>

    <div style="position:absolute;left:48px;right:48px;top:1744px;text-align:center;">
      <div style="font-size:30px;font-weight:900;letter-spacing:2.4px;color:#FFFFFF;">ORDER FRESH NOW  •  WISHESVN.STORE</div>
      <div style="font-size:18px;font-weight:700;color:#FFF96D;margin-top:12px;">{BRAND_COPY["address"]}  •  08:00 – 21:00 Daily  •  {BRAND_COPY["instagram"]}</div>
    </div>
    """

    badges_html = f"""
    <div style="position:absolute;left:476px;top:372px;">{svg_star5(54, "#FFF96D", offset_shadow="#FF2E9B")}</div>
    <div style="position:absolute;right:498px;top:814px;">{svg_scalloped_heart(56, "#FF2E9B", inner_star="#FFF96D")}</div>
    <div style="position:absolute;left:476px;top:1244px;">{svg_star5(54, "#CEFF05", offset_shadow="#00E5FF")}</div>
    """

    html = _kv_shell(
        width=W, height=H, bg_html=bg_html, photo_html=photo_html, ornament_html=ornament_html,
        logo_html=logo_html, typo_html=typo_html, badges_html=badges_html,
    )
    return r.render_design(
        slug="SOCIAL_06_Story_DailyBakes_9x16",
        html=html, width=W, height=H,
        out_png=KV_DIR / "SOCIAL_06_Story_DailyBakes_9x16.png",
        out_psd=PSD_OUT_DIR / "SOCIAL_06_Story_DailyBakes_9x16.psd",
        psd_groups=STANDARD_GROUPS,
    )


BUILDERS = {
    "KV_01": ("KV_01 Hero Billboard 16:9", build_kv_01),
    "KV_02": ("KV_02 POSM Standee 4:5", build_kv_02),
    "KV_03": ("KV_03 Flagship Square 1:1", build_kv_03),
    "SOCIAL_01": ("SOCIAL_01 Brand Manifesto 4:5", build_social_01),
    "SOCIAL_02": ("SOCIAL_02 CatCake Menu 4:5", build_social_02),
    "SOCIAL_03": ("SOCIAL_03 Packaging Unboxing 4:5", build_social_03),
    "SOCIAL_04": ("SOCIAL_04 WishClub Loyalty 1:1", build_social_04),
    "SOCIAL_05": ("SOCIAL_05 Saigon Flagship Invite 4:5", build_social_05),
    "SOCIAL_06": ("SOCIAL_06 DailyBakes Story 9:16", build_social_06),
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build WISH V5 Master KVs, Social Posters & PSDs")
    parser.add_argument("--only", nargs="*", help="Build only specific target keys (e.g. KV_01 SOCIAL_02)")
    args = parser.parse_args()

    keys = list(BUILDERS.keys()) if not args.only else args.only
    with WishChromiumPsdRenderer() as renderer:
        for k in keys:
            if k not in BUILDERS:
                raise ValueError(f"Unknown target key {k!r}; valid: {list(BUILDERS.keys())}")
            label, fn = BUILDERS[k]
            print(f"[KV & SOCIAL V5] Building {label} ...")
            res = fn(renderer)
            psd = res["psd"]
            print(
                f"  -> PNG: {Path(res['png']).name} {res['size']} ({res['png_bytes']/1024:.1f} KB) | "
                f"PSD: {Path(psd['path']).name} ({psd['bytes']/1024:.1f} KB, {psd['layer_count']} layers, "
                f"{psd['dpi']} DPI, PIL={psd['size']})"
            )


if __name__ == "__main__":
    main()
