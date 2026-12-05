"""
WISH Pastry V5 — Crisp Vector SVG Technical Dieline Primitives & Authentic Slide 21–29 Sheets.

Generates razor-sharp 300 DPI SVG dielines aligned 100% with:
  - Slide 15–17 Palette & Graphic Motifs (#FFFFFF, #00E5FF, #FF2E9B, #CEFF05, #FE82DE, #FFF96D)
  - Slide 26 Size L Dollhouse Box (cyan/white stripes, lime scalloped awning, pink dollhouse shelves + clock + yellow stitched star)
  - Slide 27 Size M Music-Box Pastry Sleeve & Tray (treble clef, star notes, cloud arch window, cyan tray)
  - Slide 28 Size S Cube (acid-lime + piano keys + musical staff + winged heart) & Size XS Carry Bag (cyan gable house + yellow stripes)
  - Slide 21–23 CIP Folder & Envelope (dotted star-house motifs, scalloped hearts, striped house liner)
  - Slide 29 Star Spoon Orthographic Spec (chunky hollow 5-point star ring + 138mm bowl + 165x48mm pouch)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import List, Sequence, Tuple

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from wish_html_psd_engine import BRAND_COPY, S15, wish_logo_uri  # noqa: E402
from brand_vectors import BRAND_VECTORS  # noqa: E402


# ---------------------------------------------------------------------------
# Shared SVG Vector Helpers
# ---------------------------------------------------------------------------
def star_points_str(cx: float, cy: float, r_out: float, r_in: float, rot_deg: float = -90.0) -> str:
    pts: List[str] = []
    for i in range(10):
        ang = math.radians(rot_deg + i * 36.0)
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{cx + r * math.cos(ang):.2f},{cy + r * math.sin(ang):.2f}")
    return " ".join(pts)


def brand_path_in_box(key: str, cx: float, cy: float, width: float, fill: str) -> str:
    """Place a BRAND_VECTORS mark cleanly centered at (cx, cy) inside SVG coordinates."""
    spec = BRAND_VECTORS[key]
    shapes = spec["shapes"]
    xs = [p[0] for sh in shapes for p in sh["outer"]]
    ys = [p[1] for sh in shapes for p in sh["outer"]]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    vw, vh = max_x - min_x, max_y - min_y
    sc = width / vw
    mid_x = (min_x + max_x) * 0.5
    mid_y = (min_y + max_y) * 0.5
    out: List[str] = []
    for sh in shapes:
        d = [
            "M "
            + " L ".join(
                f"{cx + (x - mid_x) * sc:.2f} {cy - (y - mid_y) * sc:.2f}"
                for x, y in sh["outer"]
            )
            + " Z"
        ]
        for h in sh.get("holes", []):
            d.append(
                "M "
                + " L ".join(
                    f"{cx + (x - mid_x) * sc:.2f} {cy - (y - mid_y) * sc:.2f}"
                    for x, y in h
                )
                + " Z"
            )
        out.append(f'<path d="{" ".join(d)}" fill="{fill}" fill-rule="evenodd"/>')
    return "".join(out)


def svg_scalloped_heart_path(cx: float, cy: float, radius: float) -> str:
    pts: List[str] = []
    n = 140
    scale = radius / 40.0
    for i in range(n):
        t = (i / n) * 2.0 * math.pi
        hx = 16.0 * (math.sin(t) ** 3)
        hy = -(
            13.0 * math.cos(t)
            - 5.0 * math.cos(2 * t)
            - 2.0 * math.cos(3 * t)
            - math.cos(4 * t)
        )
        sc = 0.65 * abs(math.sin(t * 16.0))
        mag = math.hypot(hx, hy) or 1.0
        pts.append(
            f"{cx + (hx + hx / mag * sc) * 2.35 * scale:.2f},"
            f"{cy + (hy + hy / mag * sc) * 2.35 * scale:.2f}"
        )
    return " ".join(pts)


def svg_scallop_strip(
    x0: float,
    x1: float,
    y: float,
    count: int,
    fill: str,
    *,
    dot_fill: str = "#FFFFFF",
    stroke: str = "none",
    stroke_w: float = 0.0,
    band_h: float = 0.0,
    direction: str = "down",
) -> str:
    sw = (x1 - x0) / max(1, count)
    r = sw * 0.5
    parts: List[str] = []
    if direction == "down":
        top_y = y - band_h
        d = [f"M {x0:.2f} {top_y:.2f} L {x1:.2f} {top_y:.2f} L {x1:.2f} {y:.2f}"]
        for i in range(count - 1, -1, -1):
            d.append(f"A {r:.2f} {r:.2f} 0 0 1 {x0 + i * sw:.2f} {y:.2f}")
        d.append("Z")
        parts.append(f'<path d="{" ".join(d)}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>')
        if dot_fill and dot_fill != "none":
            for i in range(count):
                parts.append(
                    f'<circle cx="{x0 + (i + 0.5) * sw:.2f}" cy="{y + r * 0.34:.2f}" '
                    f'r="{max(1.8, r * 0.16):.2f}" fill="{dot_fill}"/>'
                )
    else:
        bot_y = y + band_h
        d = [f"M {x0:.2f} {bot_y:.2f} L {x0:.2f} {y:.2f}"]
        for i in range(count):
            d.append(f"A {r:.2f} {r:.2f} 0 0 1 {x0 + (i + 1) * sw:.2f} {y:.2f}")
        d.append(f"L {x1:.2f} {bot_y:.2f} Z")
        parts.append(f'<path d="{" ".join(d)}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w}"/>')
        if dot_fill and dot_fill != "none":
            for i in range(count):
                parts.append(
                    f'<circle cx="{x0 + (i + 0.5) * sw:.2f}" cy="{y - r * 0.34:.2f}" '
                    f'r="{max(1.8, r * 0.16):.2f}" fill="{dot_fill}"/>'
                )
    return "".join(parts)


def svg_dim_arrow(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str,
    *,
    label_dx: float = 0.0,
    label_dy: float = 0.0,
    color: str = "#1E1B18",
    font_size: float = 12.0,
) -> str:
    """Clean CAD dimension arrow with crisp ticks and unclipped centered label."""
    ang = math.atan2(y2 - y1, x2 - x1)
    nx, ny = -math.sin(ang), math.cos(ang)
    mx, my = (x1 + x2) * 0.5 + label_dx, (y1 + y2) * 0.5 + label_dy
    ah = 7.0
    aw = 3.5
    ux, uy = math.cos(ang), math.sin(ang)
    p1a = f"{x1 + ux * ah + nx * aw:.1f},{y1 + uy * ah + ny * aw:.1f}"
    p1b = f"{x1 + ux * ah - nx * aw:.1f},{y1 + uy * ah - ny * aw:.1f}"
    p2a = f"{x2 - ux * ah + nx * aw:.1f},{y2 - uy * ah + ny * aw:.1f}"
    p2b = f"{x2 - ux * ah - nx * aw:.1f},{y2 - uy * ah - ny * aw:.1f}"
    pad_w = max(44.0, len(label) * font_size * 0.58 + 14.0)
    pad_h = font_size + 6.0
    return (
        f'<g class="dim-arrow">'
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="1.5"/>'
        f'<line x1="{x1 - nx * 7:.1f}" y1="{y1 - ny * 7:.1f}" x2="{x1 + nx * 7:.1f}" y2="{y1 + ny * 7:.1f}" stroke="{color}" stroke-width="1.4"/>'
        f'<line x1="{x2 - nx * 7:.1f}" y1="{y2 - ny * 7:.1f}" x2="{x2 + nx * 7:.1f}" y2="{y2 + ny * 7:.1f}" stroke="{color}" stroke-width="1.4"/>'
        f'<polygon points="{x1:.1f},{y1:.1f} {p1a} {p1b}" fill="{color}"/>'
        f'<polygon points="{x2:.1f},{y2:.1f} {p2a} {p2b}" fill="{color}"/>'
        f'<rect x="{mx - pad_w * 0.5:.1f}" y="{my - pad_h * 0.5:.1f}" width="{pad_w:.1f}" height="{pad_h:.1f}" rx="4" fill="#FFFFFF" fill-opacity="0.92"/>'
        f'<text x="{mx:.1f}" y="{my + font_size * 0.35:.1f}" text-anchor="middle" '
        f'font-family="Epilogue,sans-serif" font-size="{font_size:.1f}" font-weight="800" fill="{color}">{label}</text>'
        f"</g>"
    )


def svg_glue_tab(pts: Sequence[Tuple[float, float]], label: str = "GLUE", rot: float = 0.0) -> str:
    p_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    cx = sum(x for x, _ in pts) / len(pts)
    cy = sum(y for _, y in pts) / len(pts)
    tf = f' transform="rotate({rot} {cx:.1f} {cy:.1f})"' if rot else ""
    lbl = (
        f'<text x="{cx:.1f}" y="{cy + 3.5:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" '
        f'font-size="9.5" font-weight="800" letter-spacing="1.0" fill="#5E5650"{tf}>{label}</text>'
        if label
        else ""
    )
    return (
        f'<polygon points="{p_str}" fill="url(#hatchGlue)" stroke="#FF2E9B" stroke-width="1.6"/>'
        f"{lbl}"
    )


def svg_winged_heart(cx: float, cy: float, w: float, body_fill: str = "#FFFFFF", stroke: str = "#FF2E9B") -> str:
    """Slide 28 winged-heart freshness badge."""
    h_pts = svg_scalloped_heart_path(cx, cy, w * 0.34)
    wing_l = (
        f"M {cx - w * 0.25:.1f} {cy - 4:.1f} "
        f"C {cx - w * 0.52:.1f} {cy - 22:.1f}, {cx - w * 0.55:.1f} {cy + 4:.1f}, {cx - w * 0.34:.1f} {cy + 8:.1f} "
        f"C {cx - w * 0.45:.1f} {cy + 14:.1f}, {cx - w * 0.38:.1f} {cy + 20:.1f}, {cx - w * 0.22:.1f} {cy + 12:.1f} Z"
    )
    wing_r = (
        f"M {cx + w * 0.25:.1f} {cy - 4:.1f} "
        f"C {cx + w * 0.52:.1f} {cy - 22:.1f}, {cx + w * 0.55:.1f} {cy + 4:.1f}, {cx + w * 0.34:.1f} {cy + 8:.1f} "
        f"C {cx + w * 0.45:.1f} {cy + 14:.1f}, {cx + w * 0.38:.1f} {cy + 20:.1f}, {cx + w * 0.22:.1f} {cy + 12:.1f} Z"
    )
    return (
        f'<g><path d="{wing_l}" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.6"/>'
        f'<path d="{wing_r}" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.6"/>'
        f'<polygon points="{h_pts}" fill="{body_fill}" stroke="{stroke}" stroke-width="1.8"/></g>'
    )


def svg_shared_defs() -> str:
    """Common SVG patterns for stripes, polka dots, frosted PET glass, and glue hatch."""
    return """
    <defs>
      <pattern id="stripeCyanV" width="22" height="22" patternUnits="userSpaceOnUse">
        <rect width="11" height="22" fill="#FFFFFF"/>
        <rect x="11" width="11" height="22" fill="#9AF4FF"/>
      </pattern>
      <pattern id="stripeCyanBoldV" width="24" height="24" patternUnits="userSpaceOnUse">
        <rect width="12" height="24" fill="#FFFFFF"/>
        <rect x="12" width="12" height="24" fill="#00E5FF" fill-opacity="0.62"/>
      </pattern>
      <pattern id="stripeCyanH" width="22" height="22" patternUnits="userSpaceOnUse">
        <rect width="22" height="11" fill="#FFFFFF"/>
        <rect y="11" width="22" height="11" fill="#9AF4FF"/>
      </pattern>
      <pattern id="stripePinkV" width="22" height="22" patternUnits="userSpaceOnUse">
        <rect width="11" height="22" fill="#FFFFFF"/>
        <rect x="11" width="11" height="22" fill="#FFB8EC"/>
      </pattern>
      <pattern id="stripeYellowV" width="20" height="20" patternUnits="userSpaceOnUse">
        <rect width="10" height="20" fill="#FFFFFF"/>
        <rect x="10" width="10" height="20" fill="#FFF96D"/>
      </pattern>
      <pattern id="polkaCyanBase" width="18" height="18" patternUnits="userSpaceOnUse">
        <rect width="18" height="18" fill="#FFD6EE"/>
        <circle cx="9" cy="9" r="3.6" fill="#00E5FF"/>
      </pattern>
      <pattern id="polkaCyanSleeve" width="28" height="28" patternUnits="userSpaceOnUse">
        <rect width="28" height="28" fill="#00E5FF"/>
        <circle cx="7" cy="7" r="2.6" fill="#FFFFFF" fill-opacity="0.72"/>
        <circle cx="21" cy="21" r="2.6" fill="#FFFFFF" fill-opacity="0.72"/>
      </pattern>
      <pattern id="hatchGlue" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
        <rect width="10" height="10" fill="#FFF7FB"/>
        <line x1="0" y1="0" x2="0" y2="10" stroke="#FE82DE" stroke-width="2.2" stroke-opacity="0.55"/>
      </pattern>
      <linearGradient id="frostedPet" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.96"/>
        <stop offset="55%" stop-color="#E7FDFF" stop-opacity="0.92"/>
        <stop offset="100%" stop-color="#FFF0FA" stop-opacity="0.95"/>
      </linearGradient>
    </defs>
    """


# ---------------------------------------------------------------------------
# 01. SIZE L — COUTURE HOUSE CAKE BOX (Slide 26 + W0561.jpg)
# ---------------------------------------------------------------------------
def dieline_size_l_svg() -> str:
    """ViewBox 1540 x 870 — Left: 4-Panel House Box Exterior; Right: Dollhouse Interior."""
    logo_w_uri = wish_logo_uri("#FFFFFF", 240)
    logo_p_uri = wish_logo_uri("#FF2E9B", 240)

    pw = 216.0   # 240mm panel scaled
    ph = 186.0   # 180mm wall height
    roof_h = 96.0
    bot_h = 124.0
    x0 = 132.0
    yw0 = 166.0
    yw1 = yw0 + ph
    yr0 = yw0 - roof_h
    yb1 = yw1 + bot_h

    # --- EXTERIOR 4 PANELS ---
    ext = [
        f'<text x="{x0:.1f}" y="38" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" '
        f'letter-spacing="1.8" fill="#007A8C">EXTERIOR FLAT DIELINE  •  240×240×180 MM  •  SLIDE 26 DOLLHOUSE SPEC</text>',
        svg_glue_tab([(x0 - 38, yw0 + 16), (x0, yw0), (x0, yw1), (x0 - 38, yw1 - 16)], "GLUE", -90),
    ]

    for idx in range(4):
        px0 = x0 + idx * pw
        px1 = px0 + pw
        pcx = (px0 + px1) * 0.5
        # Wall panel cyan/white vertical stripes
        ext.append(f'<rect x="{px0:.1f}" y="{yw0:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="url(#stripeCyanV)"/>')
        # True 3D-foldable roof geometry: 0 & 2 = triangular pitched gable peaks; 1 & 3 = hinged rectangular roof slope flaps
        if idx in (0, 2):
            # Pitched triangular gable + roof glue tuck tabs on slopes
            ext.append(
                f'<polygon points="{px0:.1f},{yw0:.1f} {px0 + 18:.1f},{yr0 + 46:.1f} {pcx - 16:.1f},{yr0 + 12:.1f} {pcx:.1f},{yr0:.1f}" '
                f'fill="url(#hatchGlue)" stroke="#FF2E9B" stroke-width="1.3"/>'
            )
            ext.append(
                f'<polygon points="{px1:.1f},{yw0:.1f} {px1 - 18:.1f},{yr0 + 46:.1f} {pcx + 16:.1f},{yr0 + 12:.1f} {pcx:.1f},{yr0:.1f}" '
                f'fill="url(#hatchGlue)" stroke="#FF2E9B" stroke-width="1.3"/>'
            )
            ext.append(
                f'<polygon points="{px0:.1f},{yw0:.1f} {pcx:.1f},{yr0:.1f} {px1:.1f},{yw0:.1f}" '
                f'fill="#FF2E9B" stroke="#C81473" stroke-width="1.9"/>'
            )
            ext.append(svg_scallop_strip(px0, px1, yw0, 9, "#FF2E9B", dot_fill="#FFFFFF", direction="down"))
            ext.append(f'<image href="{logo_w_uri}" x="{pcx - 42:.1f}" y="{yr0 + 42:.1f}" width="84" height="42" preserveAspectRatio="xMidYMid meet"/>')
            ext.append(f'<polygon points="{star_points_str(pcx, yr0 + 22, 7.5, 3.3)}" fill="#CEFF05"/>')
        else:
            # Rectangular hinged roof slope panels + twin ribbon ridge tie slots
            ext.append(
                f'<rect x="{px0 + 2:.1f}" y="{yr0 + 14:.1f}" width="{pw - 4:.1f}" height="{yw0 - (yr0 + 14):.1f}" '
                f'fill="#FFE4F5" stroke="#FF2E9B" stroke-width="1.7"/>'
            )
            ext.append(f'<rect x="{pcx - 22:.1f}" y="{yr0 + 24:.1f}" width="16" height="5" rx="2" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.2"/>')
            ext.append(f'<rect x="{pcx + 6:.1f}" y="{yr0 + 24:.1f}" width="16" height="5" rx="2" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.2"/>')
            ext.append(svg_scallop_strip(px0, px1, yw0, 9, "#FFE4F5", dot_fill="#FF2E9B", stroke="#FE82DE", stroke_w=1.2, direction="down"))
            ext.append(
                f'<text x="{pcx:.1f}" y="{yr0 + 62:.1f}" text-anchor="middle" font-family="WISHDisplay,cursive" '
                f'font-size="18" fill="#FF2E9B">A Little Wish Inside</text>'
            )

        # True Crash-Lock Auto-Base CAD geometry: 45 deg pre-broken glue panels (0,2) + Hook-Catch interlocking flaps (1,3)
        if idx % 2 == 0:
            # Male Crash-Lock Hook + 45-degree fold score diagonal
            hook_pts = (
                f"{px0 + 4:.1f},{yw1:.1f} {px1 - 4:.1f},{yw1:.1f} {px1 - 12:.1f},{yw1 + bot_h * 0.65:.1f} "
                f"{px1 - 38:.1f},{yw1 + bot_h * 0.65:.1f} {px1 - 44:.1f},{yb1:.1f} "
                f"{px0 + 28:.1f},{yb1:.1f} {px0 + 14:.1f},{yw1 + bot_h * 0.55:.1f}"
            )
            ext.append(f'<polygon points="{hook_pts}" fill="#CEFF05" stroke="#FF2E9B" stroke-width="1.8"/>')
            ext.append(
                f'<line x1="{px0 + 4:.1f}" y1="{yw1:.1f}" x2="{px0 + 110:.1f}" y2="{yw1 + 106:.1f}" '
                f'stroke="#007A8C" stroke-width="1.5" stroke-dasharray="5 4"/>'
            )
            ext.append(f'<text x="{pcx + 14:.1f}" y="{yw1 + 26:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="7.5" font-weight="900" fill="#4E6300">45° GLUE</text>')
        else:
            # Interlocking Female Crash-Lock Catch Flap
            catch_pts = (
                f"{px0 + 4:.1f},{yw1:.1f} {px1 - 4:.1f},{yw1:.1f} {px1 - 22:.1f},{yb1 - 12:.1f} "
                f"{pcx + 28:.1f},{yb1 - 12:.1f} {pcx + 18:.1f},{yb1 - 34:.1f} "
                f"{pcx - 18:.1f},{yb1 - 34:.1f} {pcx - 28:.1f},{yb1 - 12:.1f} {px0 + 22:.1f},{yb1 - 12:.1f}"
            )
            ext.append(f'<polygon points="{catch_pts}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.8"/>')
            ext.append(f'<text x="{pcx:.1f}" y="{yw1 + 36:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="7.5" font-weight="900" fill="#007A8C">LOCK CATCH SLOT</text>')

    # Panel 0 (Left Wall): Frosted Star Cutout Window + Slide 17 scattered stars
    p0_cx = x0 + pw * 0.5
    ext.append(
        f'<polygon points="{star_points_str(p0_cx, yw0 + 96, 56, 24)}" '
        f'fill="url(#frostedPet)" stroke="#FF2E9B" stroke-width="2.4"/>'
    )
    ext.append(f'<polygon points="{star_points_str(p0_cx + 68, yw0 + 36, 12, 5)}" fill="#FFF96D" stroke="#FF2E9B" stroke-width="1"/>')
    ext.append(f'<polygon points="{star_points_str(p0_cx - 66, yw1 - 36, 13, 5.5)}" fill="#FF2E9B"/>')
    ext.append(f'<circle cx="{p0_cx + 64:.1f}" cy="{yw1 - 32:.1f}" r="7" fill="#CEFF05"/>')
    ext.append(
        f'<text x="{p0_cx:.1f}" y="{yw1 - 14:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" '
        f'font-size="8.5" font-weight="800" letter-spacing="1.2" fill="#007A8C">STAR PET WINDOW</text>'
    )

    # Panel 1 (Drop-down front opening panel): Make a Wish + Slide 26 pink wave + Wish mark
    p1_cx = x0 + pw * 1.5
    ext.append(
        f'<path d="M {x0 + pw:.1f} {yw1 - 54:.1f} Q {p1_cx:.1f} {yw1 - 36:.1f} {x0 + 2 * pw:.1f} {yw1 - 54:.1f} '
        f'L {x0 + 2 * pw:.1f} {yw1:.1f} L {x0 + pw:.1f} {yw1:.1f} Z" fill="#FF2E9B"/>'
    )
    ext.append(f'<image href="{logo_w_uri}" x="{p1_cx - 32:.1f}" y="{yw1 - 40:.1f}" width="64" height="32" preserveAspectRatio="xMidYMid meet"/>')
    ext.append(
        f'<rect x="{x0 + pw + 18:.1f}" y="{yw0 + 36:.1f}" width="{pw - 36:.1f}" height="82" rx="12" '
        f'fill="#FFFFFF" fill-opacity="0.95" stroke="#FF2E9B" stroke-width="1.6"/>'
    )
    ext.append(f'<text x="{p1_cx:.1f}" y="{yw0 + 62:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="9" font-weight="900" letter-spacing="1.4" fill="#007A8C">ATELIER CARE NOTE</text>')
    ext.append(f'<text x="{p1_cx:.1f}" y="{yw0 + 82:.1f}" text-anchor="middle" font-family="WISHDisplay,cursive" font-size="15.5" fill="#FF2E9B">Make a Wish. Take a Bite.</text>')
    ext.append(f'<text x="{p1_cx:.1f}" y="{yw0 + 104:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="700" fill="#1E1B18">Enjoy Within 48H • 2°C – 6°C</text>')

    # Panel 2 (Front Showcase Window with Slide 26 #CEFF05 Acid-Lime Scalloped Awning!)
    p2_cx = x0 + pw * 2.5
    wx0, wy0, ww, wh = p2_cx - 66, yw0 + 36, 132, 92
    ext.append(
        f'<path d="M {wx0:.1f} {wy0 + wh:.1f} L {wx0:.1f} {wy0 + 32:.1f} A 66 32 0 0 1 {wx0 + ww:.1f} {wy0 + 32:.1f} '
        f'L {wx0 + ww:.1f} {wy0 + wh:.1f} Z" fill="url(#frostedPet)" stroke="#FF2E9B" stroke-width="2.2"/>'
    )
    # Acid-lime scalloped awning across window sill (Slide 26!)
    ext.append(svg_scallop_strip(wx0 - 4, wx0 + ww + 4, wy0 + wh, 8, "#CEFF05", dot_fill="#FFFFFF", stroke="#4E6300", stroke_w=1.0, band_h=8, direction="down"))
    ext.append(f'<text x="{p2_cx:.1f}" y="{yw0 + 24:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="800" fill="#007A8C">EST. 2026 • PHAN HUY ÍCH, GÒ VẤP</text>')
    ext.append(
        f'<rect x="{x0 + 2 * pw + 20:.1f}" y="{yw1 - 36:.1f}" width="{pw - 40:.1f}" height="24" rx="6" '
        f'fill="#FFFFFF" fill-opacity="0.95" stroke="#007A8C" stroke-width="1.2"/>'
    )
    ext.append(f'<text x="{p2_cx:.1f}" y="{yw1 - 21:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8" font-weight="800" fill="#1E1B18">BAKED: ___/___  •  wishesvn.store</text>')

    # Panel 3 (Right Wall): Provenance & Celebration Cake Badge
    p3_cx = x0 + pw * 3.5
    ext.append(f'<circle cx="{p3_cx:.1f}" cy="{yw0 + 92:.1f}" r="58" fill="#FFFFFF" fill-opacity="0.96" stroke="#FF2E9B" stroke-width="2"/>')
    ext.append(f'<circle cx="{p3_cx:.1f}" cy="{yw0 + 92:.1f}" r="49" fill="#FFF0FA" stroke="#FE82DE" stroke-width="1.2"/>')
    ext.append(f'<image href="{logo_p_uri}" x="{p3_cx - 38:.1f}" y="{yw0 + 54:.1f}" width="76" height="38" preserveAspectRatio="xMidYMid meet"/>')
    ext.append(f'<text x="{p3_cx:.1f}" y="{yw0 + 106:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8" font-weight="900" fill="#007A8C">CELEBRATION</text>')
    ext.append(f'<text x="{p3_cx:.1f}" y="{yw0 + 120:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8" font-weight="900" fill="#C81473">CAKE EDITION</text>')

    # Base floor labels + Dimension Arrows
    ext.append(f'<text x="{p0_cx + 30:.1f}" y="{yw1 + 92:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.0" font-weight="900" fill="#4E6300">CRASH-LOCK 240×240</text>')
    ext.append(f'<text x="{p2_cx + 30:.1f}" y="{yw1 + 92:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.0" font-weight="900" fill="#4E6300">350GSM BOARD</text>')

    # Fold crease lines
    for idx in range(5):
        fx = x0 + idx * pw
        col_ln = "#FF2E9B" if idx == 4 else "#007A8C"
        dash_attr = "" if idx == 4 else 'stroke-dasharray="6 5"'
        ext.append(f'<line x1="{fx:.1f}" y1="{yw0:.1f}" x2="{fx:.1f}" y2="{yw1:.1f}" stroke="{col_ln}" stroke-width="1.8" {dash_attr}/>')
    ext.append(f'<line x1="{x0:.1f}" y1="{yw0:.1f}" x2="{x0 + 4 * pw:.1f}" y2="{yw0:.1f}" stroke="#007A8C" stroke-width="1.8" stroke-dasharray="6 5"/>')
    ext.append(f'<line x1="{x0:.1f}" y1="{yw1:.1f}" x2="{x0 + 4 * pw:.1f}" y2="{yw1:.1f}" stroke="#007A8C" stroke-width="1.8" stroke-dasharray="6 5"/>')

    # Dimension Arrows (ample margin so ZERO clipping!)
    ext.append(svg_dim_arrow(x0, yr0 - 20, x0 + pw, yr0 - 20, "240 mm", font_size=11.5))
    ext.append(svg_dim_arrow(x0 + 2 * pw, yr0 - 20, x0 + 3 * pw, yr0 - 20, "240 mm", font_size=11.5))
    ext.append(svg_dim_arrow(x0 - 62, yw0, x0 - 62, yw1, "180 mm", label_dx=-32, font_size=11.5))
    ext.append(svg_dim_arrow(x0, yb1 + 28, x0 + 4 * pw, yb1 + 28, "960 mm FLAT BODY SPAN (4 × 240 mm)", label_dy=20, font_size=12.0))

    # --- INTERIOR DOLLHOUSE PANORAMA (Right side: x=1040..1508, y=72..472) ---
    ix0, iy0, iw, ih = 1044.0, 96.0, 464.0, 178.0
    ipw = iw / 3.0
    ext.append(
        f'<text x="{ix0:.1f}" y="38" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" '
        f'letter-spacing="1.8" fill="#C81473">INTERIOR DOLLHOUSE • SLIDE 26 BAKERY SHELVES</text>'
    )
    # Pink dollhouse interior backdrop
    ext.append(f'<rect x="{ix0:.1f}" y="{iy0:.1f}" width="{iw:.1f}" height="{ih:.1f}" fill="#FFD8F0" stroke="#FF2E9B" stroke-width="2"/>')
    # Top pink roof flaps above left & right interior walls
    ext.append(f'<polygon points="{ix0:.1f},{iy0:.1f} {ix0 + 24:.1f},{iy0 - 38:.1f} {ix0 + ipw - 24:.1f},{iy0 - 38:.1f} {ix0 + ipw:.1f},{iy0:.1f}" fill="#FF2E9B"/>')
    ext.append(f'<polygon points="{ix0 + 2 * ipw:.1f},{iy0:.1f} {ix0 + 2 * ipw + 24:.1f},{iy0 - 38:.1f} {ix0 + iw - 24:.1f},{iy0 - 38:.1f} {ix0 + iw:.1f},{iy0:.1f}" fill="#FF2E9B"/>')
    # Cyan polka-dot baseboard along bottom
    ext.append(f'<rect x="{ix0:.1f}" y="{iy0 + ih - 24:.1f}" width="{iw:.1f}" height="24" fill="url(#polkaCyanBase)"/>')
    # Left wall: arched interior window
    ext.append(f'<path d="M {ix0 + 34:.1f} {iy0 + 132:.1f} V {iy0 + 66:.1f} A 42 26 0 0 1 {ix0 + 118:.1f} {iy0 + 66:.1f} V {iy0 + 132:.1f} Z" fill="#FFFFFF" stroke="#FE82DE" stroke-width="1.8"/>')
    # Center wall: Cyan Star Wall Clock + 2 Striped-Awning Bakery Shelves (Slide 26!)
    icx = ix0 + ipw * 1.5
    # Star clock
    ext.append(f'<polygon points="{star_points_str(ix0 + ipw + 26, iy0 + 38, 17, 7.5)}" fill="#00E5FF" stroke="#FFFFFF" stroke-width="1.2"/>')
    ext.append(f'<circle cx="{ix0 + ipw + 26:.1f}" cy="{iy0 + 38:.1f}" r="7.5" fill="#FFFFFF"/>')
    ext.append(f'<polyline points="{ix0 + ipw + 26:.1f},{iy0 + 33:.1f} {ix0 + ipw + 26:.1f},{iy0 + 38:.1f} {ix0 + ipw + 30:.1f},{iy0 + 38:.1f}" fill="none" stroke="#FF2E9B" stroke-width="1.4"/>')
    # Two bakery display shelves with cyan/pink striped awnings
    for sy_sh in (iy0 + 68, iy0 + 114):
        sx_sh = icx - 38
        ext.append(f'<rect x="{sx_sh:.1f}" y="{sy_sh:.1f}" width="76" height="12" fill="url(#stripeCyanBoldV)" stroke="#FF2E9B" stroke-width="1.2"/>')
        ext.append(svg_scallop_strip(sx_sh, sx_sh + 76, sy_sh + 12, 6, "#FFFFFF", dot_fill="#FF2E9B", stroke="#FE82DE", stroke_w=0.9, direction="down"))
        ext.append(f'<rect x="{sx_sh + 8:.1f}" y="{sy_sh + 18:.1f}" width="60" height="5" rx="2" fill="#FFFFFF" stroke="#FE82DE" stroke-width="1"/>')
    # Right wall: Star window cutout
    ext.append(f'<polygon points="{star_points_str(ix0 + ipw * 2.5, iy0 + 82, 42, 18)}" fill="#FFFFFF" stroke="#FE82DE" stroke-width="1.6"/>')
    # Fold dashed lines inside interior panorama
    for k in (1, 2):
        ext.append(f'<line x1="{ix0 + k * ipw:.1f}" y1="{iy0:.1f}" x2="{ix0 + k * ipw:.1f}" y2="{iy0 + ih:.1f}" stroke="#007A8C" stroke-width="1.5" stroke-dasharray="5 5"/>')

    # Yellow Stitched Star Mat in Interior Floor Base (Slide 26!)
    mat_y0 = iy0 + ih + 2
    ext.append(f'<rect x="{ix0 + ipw:.1f}" y="{mat_y0:.1f}" width="{ipw:.1f}" height="122" fill="#FFF9FC" stroke="#FE82DE" stroke-width="1.5"/>')
    ext.append(f'<polygon points="{star_points_str(icx, mat_y0 + 60, 44, 19)}" fill="#FFF96D" stroke="#FF2E9B" stroke-width="1.8" stroke-dasharray="4 3"/>')
    ext.append(f'<polygon points="{star_points_str(icx, mat_y0 + 60, 15, 6.5)}" fill="#FFFFFF" stroke="#00E5FF" stroke-width="1.5"/>')
    ext.append(f'<text x="{icx:.1f}" y="{mat_y0 + 114:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="800" fill="#C81473">STITCHED STAR FLOOR MAT</text>')

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1540 560" width="100%" height="100%">'
        f"{svg_shared_defs()}{''.join(ext)}</svg>"
    )


# ---------------------------------------------------------------------------
# 02. SIZE M — MUSIC-BOX PASTRY SLEEVE & TRAY (Slide 27)
# ---------------------------------------------------------------------------
def dieline_size_m_svg() -> str:
    """ViewBox 1540 x 700 — Left: Cyan & Pink Pull-Out Tray; Right: Music-Box Sleeve."""
    logo_w_uri = wish_logo_uri("#FFFFFF", 220)
    logo_p_uri = wish_logo_uri("#FF2E9B", 220)

    # --- LEFT: INNER PULL-OUT TRAY (220 × 140 × 90 mm) ---
    tcx, tcy = 385.0, 358.0
    tw, th, wall = 264.0, 168.0, 98.0
    tx0, ty0 = tcx - tw * 0.5, tcy - th * 0.5
    tx1, ty1 = tx0 + tw, ty0 + th

    els = [
        f'<text x="48" y="34" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" letter-spacing="1.8" fill="#007A8C">INNER PASTRY TRAY  •  220 × 140 × 90 MM (SLIDE 27)</text>',
        f'<text x="880" y="34" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" letter-spacing="1.8" fill="#C81473">OUTER MUSIC-BOX SLEEVE  •  TREBLE CLEF &amp; LACE</text>',
        # Outer Cyan Base + Inner Hot-Rose Showcase Bed (Slide 27)
        f'<rect x="{tx0:.1f}" y="{ty0:.1f}" width="{tw:.1f}" height="{th:.1f}" fill="#FF2E9B" stroke="#007A8C" stroke-width="1.8" stroke-dasharray="6 5"/>',
        f'<rect x="{tx0 + 12:.1f}" y="{ty0 + 12:.1f}" width="{tw - 24:.1f}" height="{th - 24:.1f}" fill="#FF2E9B" stroke="#FFF96D" stroke-width="1.4"/>',
        brand_path_in_box("W_STAR_MARK", tcx, tcy - 10, 62, "#FFFFFF"),
        f'<text x="{tcx:.1f}" y="{tcy + 44:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="9.5" font-weight="800" fill="#FFF96D">FOOD-SAFE GREASEPROOF LINER • 220×140</text>',
    ]

    # Top & Bottom Star-Confetti Tray Wings
    for wy0, is_top in ((ty0 - wall, True), (ty1, False)):
        els.append(f'<rect x="{tx0:.1f}" y="{wy0:.1f}" width="{tw:.1f}" height="{wall:.1f}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.8"/>')
        confetti = [("#00E5FF", 34), ("#CEFF05", 78), ("#FF2E9B", 128), ("#FFF96D", 178), ("#FE82DE", 226)]
        sy_c = wy0 + (wall - 24 if is_top else 24)
        for col, dx in confetti:
            els.append(f'<polygon points="{star_points_str(tx0 + dx, sy_c, 9.5, 4.2)}" fill="{col}"/>')
        if is_top:
            els.append(f'<text x="{tcx:.1f}" y="{wy0 + 38:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="9.2" font-weight="800" fill="#1E1B18">Handcrafted Fresh Daily • Cinnamon Rolls &amp; Tarts</text>')
        else:
            els.append(f'<text x="{tcx:.1f}" y="{wy0 + 66:.1f}" text-anchor="middle" font-family="WISHDisplay,cursive" font-size="22" fill="#FF2E9B">Make a Wish. Take a Bite.</text>')

    # Left & Right Cyan Striped Side Walls + Corner Lock Tabs + Thumb Notch
    for lx0, is_left in ((tx0 - wall, True), (tx1, False)):
        els.append(f'<rect x="{lx0:.1f}" y="{ty0:.1f}" width="{wall:.1f}" height="{th:.1f}" fill="url(#stripeCyanV)" stroke="#FF2E9B" stroke-width="1.8"/>')
        if is_left:
            els.append(svg_glue_tab([(lx0 + 12, ty0), (tx0, ty0), (tx0, ty0 - 40), (lx0 + 32, ty0 - 40)], "LOCK"))
            els.append(svg_glue_tab([(lx0 + 12, ty1), (tx0, ty1), (tx0, ty1 + 40), (lx0 + 32, ty1 + 40)], "LOCK"))
            els.append(f'<path d="M {lx0:.1f} {tcy - 22:.1f} A 20 22 0 0 1 {lx0:.1f} {tcy + 22:.1f} Z" fill="#00E5FF" stroke="#007A8C" stroke-width="1.5"/>')
            els.append(f'<polygon points="{star_points_str(lx0 + 8, tcy, 6, 2.5)}" fill="#FFF96D"/>')
        else:
            els.append(svg_glue_tab([(tx1, ty0), (lx0 + wall - 12, ty0), (lx0 + wall - 32, ty0 - 40), (tx1, ty0 - 40)], "LOCK"))
            els.append(svg_glue_tab([(tx1, ty1), (lx0 + wall - 12, ty1), (lx0 + wall - 32, ty1 + 40), (tx1, ty1 + 40)], "LOCK"))

    els.append(svg_dim_arrow(tx0, ty1 + wall + 26, tx1, ty1 + wall + 26, "220 mm", font_size=11.5))
    els.append(svg_dim_arrow(tx0 - wall - 28, ty0, tx0 - wall - 28, ty1, "140 mm", label_dx=-22, font_size=11.5))
    els.append(svg_dim_arrow(tx0 - wall, ty0 - 58, tx0, ty0 - 58, "90 mm", label_dy=-14, font_size=11.5))

    # --- RIGHT: OUTER MUSIC-BOX WRAP SLEEVE ---
    sx0, sx1 = 882.0, 1388.0
    sw = sx1 - sx0
    scx = (sx0 + sx1) * 0.5
    yg0, yg1 = 62.0, 92.0
    ys0, ys1 = 92.0, 212.0   # Top hot-pink band (140mm base back / top)
    ym0, ym1 = 212.0, 356.0  # Striped musical note + cloud window face
    yc0, yc1 = 356.0, 444.0  # Cyan lace ribbon spine
    yb0, yb1 = 444.0, 588.0  # Striped lower face
    yf0, yf1 = 588.0, 628.0  # Hot pink footer colophon

    els.append(svg_glue_tab([(sx0 + 18, yg0), (sx1 - 18, yg0), (sx1, yg1), (sx0, yg1)], "ADHESIVE SEAM TAB (25 MM)"))
    # Top Pink + Acid Lime Accent Stripe (Slide 27!)
    els.append(f'<rect x="{sx0:.1f}" y="{ys0:.1f}" width="{sw:.1f}" height="{ys1 - ys0:.1f}" fill="#FF2E9B" stroke="#FF2E9B" stroke-width="1.8"/>')
    els.append(f'<image href="{logo_w_uri}" x="{scx - 62:.1f}" y="{ys0 + 26:.1f}" width="124" height="62" preserveAspectRatio="xMidYMid meet"/>')
    els.append(f'<rect x="{sx0:.1f}" y="{ys1 - 12:.1f}" width="{sw:.1f}" height="12" fill="#CEFF05"/>')

    # Upper Horizontal Cyan-White Striped Panel (Music Notes + Cloud Arch Window!)
    els.append(f'<rect x="{sx0:.1f}" y="{ym0:.1f}" width="{sw:.1f}" height="{ym1 - ym0:.1f}" fill="url(#stripeCyanH)" stroke="#FF2E9B" stroke-width="1.8"/>')
    # Cloud-bottom frosted arch window on left
    wx_m, wy_m = sx0 + 62, ym0 + 28
    els.append(
        f'<path d="M {wx_m:.1f} {wy_m + 78:.1f} V {wy_m + 28:.1f} A 40 28 0 0 1 {wx_m + 80:.1f} {wy_m + 28:.1f} V {wy_m + 78:.1f} Z" '
        f'fill="url(#frostedPet)" stroke="#00E5FF" stroke-width="3"/>'
    )
    els.append(f'<line x1="{wx_m + 40:.1f}" y1="{wy_m + 4:.1f}" x2="{wx_m + 40:.1f}" y2="{wy_m + 78:.1f}" stroke="#CEFF05" stroke-width="2.5"/>')
    els.append(f'<line x1="{wx_m:.1f}" y1="{wy_m + 44:.1f}" x2="{wx_m + 80:.1f}" y2="{wy_m + 44:.1f}" stroke="#CEFF05" stroke-width="2.5"/>')
    # Puffy cloud sticker on lower-left corner of window
    els.append(f'<path d="M {wx_m - 6:.1f} {wy_m + 80:.1f} Q {wx_m - 12:.1f} {wy_m + 66:.1f} {wx_m + 4:.1f} {wy_m + 64:.1f} Q {wx_m + 14:.1f} {wy_m + 54:.1f} {wx_m + 26:.1f} {wy_m + 64:.1f} Q {wx_m + 38:.1f} {wy_m + 66:.1f} {wx_m + 34:.1f} {wy_m + 80:.1f} Z" fill="#FFFFFF" stroke="#00E5FF" stroke-width="2"/>')
    # Music notes & pink Treble Clef (Slide 27!)
    els.append(f'<text x="{sx0 + 236:.1f}" y="{ym0 + 96:.1f}" font-family="Georgia,serif" font-size="94" font-weight="bold" fill="#FF2E9B">𝄞</text>')
    els.append(f'<path d="M {sx0 + 340:.1f} {ym0 + 82:.1f} V {ym0 + 32:.1f} L {sx0 + 394:.1f} {ym0 + 22:.1f} V {ym0 + 72:.1f}" fill="none" stroke="#FE82DE" stroke-width="4"/>')
    els.append(f'<polygon points="{star_points_str(sx0 + 332, ym0 + 86, 13, 5.5)}" fill="#FF2E9B"/>')
    els.append(f'<polygon points="{star_points_str(sx0 + 386, ym0 + 76, 13, 5.5)}" fill="#FF2E9B"/>')
    els.append(f'<polygon points="{star_points_str(sx0 + 440, ym0 + 54, 15, 6.5)}" fill="#CEFF05"/>')

    # Center Cyan Ribbon Spine + Scalloped White Lace Borders
    els.append(f'<rect x="{sx0:.1f}" y="{yc0:.1f}" width="{sw:.1f}" height="{yc1 - yc0:.1f}" fill="#00E5FF" stroke="#FF2E9B" stroke-width="1.6"/>')
    els.append(svg_scallop_strip(sx0, sx1, yc0, 20, "#FFFFFF", dot_fill="#00E5FF", direction="down"))
    els.append(svg_scallop_strip(sx0, sx1, yc1, 20, "#FFFFFF", dot_fill="#00E5FF", direction="up"))
    els.append(f'<image href="{logo_w_uri}" x="{sx0 + 26:.1f}" y="{yc0 + 22:.1f}" width="88" height="44" preserveAspectRatio="xMidYMid meet"/>')
    els.append(f'<text x="{scx + 50:.1f}" y="{yc0 + 48:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="11.5" font-weight="800" fill="#1E1B18">Handcrafted Fresh Daily • Enjoy Within 48H</text>')

    # Lower Horizontal Cyan-White Striped Panel
    els.append(f'<rect x="{sx0:.1f}" y="{yb0:.1f}" width="{sw:.1f}" height="{yb1 - yb0:.1f}" fill="url(#stripeCyanH)" stroke="#FF2E9B" stroke-width="1.8"/>')
    els.append(f'<path d="M {sx0 + 98:.1f} {yb0 + 96:.1f} V {yb0 + 46:.1f} L {sx0 + 150:.1f} {yb0 + 36:.1f} V {yb0 + 86:.1f}" fill="none" stroke="#FE82DE" stroke-width="3.6"/>')
    els.append(f'<polygon points="{star_points_str(sx0 + 90, yb0 + 100, 12, 5)}" fill="#FF2E9B"/>')
    els.append(f'<polygon points="{star_points_str(sx0 + 142, yb0 + 90, 12, 5)}" fill="#FF2E9B"/>')
    els.append(f'<rect x="{sx0 + 204:.1f}" y="{yb0 + 36:.1f}" width="268" height="72" rx="14" fill="#FFFFFF" fill-opacity="0.95" stroke="#007A8C" stroke-width="1.4"/>')
    els.append(f'<text x="{sx0 + 338:.1f}" y="{yb0 + 62:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="10.5" font-weight="800" fill="#007A8C">KEEP REFRIGERATED 2°C – 6°C</text>')
    els.append(f'<text x="{sx0 + 338:.1f}" y="{yb0 + 82:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="10" font-weight="700" fill="#1E1B18">Phan Huy Ích, Gò Vấp, Saigon</text>')
    els.append(f'<text x="{sx0 + 338:.1f}" y="{yb0 + 98:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="9.5" font-weight="800" fill="#C81473">wishesvn.store • @wish.bake</text>')

    # Hot Pink Footer Strip (Slide 27!)
    els.append(f'<rect x="{sx0:.1f}" y="{yf0:.1f}" width="{sw:.1f}" height="{yf1 - yf0:.1f}" fill="#FF2E9B" stroke="#FF2E9B" stroke-width="1.8"/>')
    els.append(f'<rect x="{sx0 + 86:.1f}" y="{yf0 + 7:.1f}" width="{sw - 172:.1f}" height="26" rx="6" fill="#FFFFFF"/>')
    els.append(f'<text x="{scx:.1f}" y="{yf0 + 25:.1f}" text-anchor="middle" font-family="WISHDisplay,cursive" font-size="20" fill="#FF2E9B">Make a Wish. Take a Bite.</text>')

    for fy in (ys1, ym1, yc1, yb1):
        els.append(f'<line x1="{sx0:.1f}" y1="{fy:.1f}" x2="{sx1:.1f}" y2="{fy:.1f}" stroke="#007A8C" stroke-width="1.6" stroke-dasharray="6 5"/>')

    els.append(svg_dim_arrow(sx0, yf1 + 20, sx1, yf1 + 20, "220 mm SLEEVE WIDTH", label_dy=16, font_size=11.5))
    els.append(svg_dim_arrow(sx1 + 26, yg0, sx1 + 26, yg1, "25 mm", label_dx=30, font_size=10.5))
    els.append(svg_dim_arrow(sx1 + 26, ys0, sx1 + 26, ys1, "140 mm", label_dx=34, font_size=11.0))
    els.append(svg_dim_arrow(sx1 + 26, ym0, sx1 + 26, ym1, "140 mm", label_dx=34, font_size=11.0))
    els.append(svg_dim_arrow(sx1 + 26, yc0, sx1 + 26, yc1, "90 mm", label_dx=30, font_size=11.0))
    els.append(svg_dim_arrow(sx1 + 26, yb0, sx1 + 26, yb1, "140 mm", label_dx=34, font_size=11.0))
    els.append(svg_dim_arrow(sx1 + 26, yf0, sx1 + 26, yf1, "40 mm", label_dx=30, font_size=10.5))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1510 680" width="100%" height="100%">'
        f"{svg_shared_defs()}{''.join(els)}</svg>"
    )


# ---------------------------------------------------------------------------
# 03. SIZE S (PETITE CUBE) & SIZE XS (BOUTIQUE HOUSE BAG) — Slide 28 + đồ án/
# ---------------------------------------------------------------------------
def dieline_size_s_xs_svg() -> str:
    """ViewBox 1540 x 720 — Left: Size S Piano & Lime Cube; Right: Size XS House Carry Bag."""
    logo_w_uri = wish_logo_uri("#FFFFFF", 200)

    # --- LEFT: SIZE S OPEN CROSS + SLEEVE (12 × 12 × 10 cm) — exact 120:100 mm aspect (132:110 px) ---
    scx, scy = 336.0, 232.0
    bw, bh = 132.0, 110.0
    bx0, by0 = scx - bw * 0.5, scy - bw * 0.5
    bx1, by1 = bx0 + bw, by0 + bw

    els = [
        f'<text x="36" y="30" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" letter-spacing="1.8" fill="#C81473">SIZE S • PETITE CUBE (12×12×10 CM) • SLIDE 28</text>',
        f'<text x="794" y="30" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" letter-spacing="1.8" fill="#007A8C">SIZE XS • GABLE HOUSE CARRY BAG (15×10×20 CM)</text>',
        '<line x1="756" y1="36" x2="756" y2="690" stroke="#E2E7EC" stroke-width="2"/>',
        # Size S Center Floor: #CEFF05 Acid Lime (Slide 28!)
        f'<rect x="{bx0:.1f}" y="{by0:.1f}" width="{bw:.1f}" height="{bw:.1f}" fill="#CEFF05" stroke="#007A8C" stroke-width="1.6" stroke-dasharray="5 5"/>',
        f'<text x="{scx:.1f}" y="{scy + 4:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="10" font-weight="900" fill="#4E6300">120×120 MM</text>',
    ]

    # Top & Bottom Musical Staff Walls (100 mm height, piano keys safely inset inside each wall!)
    for wy0, top_flap in ((by0 - bh, True), (by1, False)):
        els.append(f'<rect x="{bx0:.1f}" y="{wy0:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.6"/>')
        crease_y = wy0 + bh if top_flap else wy0
        els.append(f'<line x1="{bx0:.1f}" y1="{crease_y:.1f}" x2="{bx1:.1f}" y2="{crease_y:.1f}" stroke="#007A8C" stroke-width="1.6" stroke-dasharray="5 5"/>')
        staff_y0 = wy0 + 28 if top_flap else wy0 + 44
        for k in range(5):
            ly = staff_y0 + k * 8.0
            els.append(f'<line x1="{bx0 + 6:.1f}" y1="{ly:.1f}" x2="{bx1 - 6:.1f}" y2="{ly:.1f}" stroke="#00E5FF" stroke-width="1.5"/>')
        els.append(f'<circle cx="{bx0 + 34:.1f}" cy="{staff_y0 + 18:.1f}" r="4.2" fill="#FF2E9B"/>')
        els.append(f'<circle cx="{bx0 + 74:.1f}" cy="{staff_y0 + 10:.1f}" r="4.2" fill="#00E5FF"/>')
        els.append(f'<circle cx="{bx0 + 106:.1f}" cy="{staff_y0 + 24:.1f}" r="4.2" fill="#CEFF05"/>')
        # Piano key strip inset 10 px inside wall panel — zero crease straddling!
        pk_y = wy0 + bh - 30 if top_flap else wy0 + 10
        pk_x = bx0 + 8
        pk_w = bw - 16
        els.append(f'<rect x="{pk_x:.1f}" y="{pk_y:.1f}" width="{pk_w:.1f}" height="20" rx="2" fill="#FFFFFF" stroke="#007A8C" stroke-width="1.2"/>')
        key_w = pk_w / 7.0
        for pk in range(7):
            kx = pk_x + pk * key_w
            if pk > 0:
                els.append(f'<line x1="{kx:.1f}" y1="{pk_y:.1f}" x2="{kx:.1f}" y2="{pk_y + 20:.1f}" stroke="#FE82DE" stroke-width="0.9"/>')
            if pk not in (2, 6):
                els.append(f'<rect x="{kx + key_w * 0.56:.1f}" y="{pk_y + (7 if top_flap else 0):.1f}" width="{key_w * 0.52:.1f}" height="13" fill="#FF2E9B"/>')
        txt_y = wy0 + 16 if top_flap else wy0 + bh - 8
        els.append(f'<text x="{scx:.1f}" y="{txt_y:.1f}" text-anchor="middle" font-family="WISHDisplay,cursive" font-size="13" fill="#FF2E9B">Make a Wish. Take a Bite.</text>')

    # Left & Right Piano Key Walls (100 mm wall depth) + End Flaps (Winged Heart + Arch Window)
    for lx0, is_left in ((bx0 - bh, True), (bx1, False)):
        els.append(f'<rect x="{lx0:.1f}" y="{by0:.1f}" width="{bh:.1f}" height="{bw:.1f}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.6"/>')
        crease_x = lx0 + bh if is_left else lx0
        els.append(f'<line x1="{crease_x:.1f}" y1="{by0:.1f}" x2="{crease_x:.1f}" y2="{by1:.1f}" stroke="#007A8C" stroke-width="1.6" stroke-dasharray="5 5"/>')
        pk_x = lx0 + bh - 30 if is_left else lx0 + 10
        pk_y = by0 + 8
        pk_h = bw - 16
        els.append(f'<rect x="{pk_x:.1f}" y="{pk_y:.1f}" width="20" height="{pk_h:.1f}" rx="2" fill="#FFFFFF" stroke="#007A8C" stroke-width="1.2"/>')
        key_h = pk_h / 7.0
        for pk in range(7):
            ky = pk_y + pk * key_h
            if pk > 0:
                els.append(f'<line x1="{pk_x:.1f}" y1="{ky:.1f}" x2="{pk_x + 20:.1f}" y2="{ky:.1f}" stroke="#FE82DE" stroke-width="0.9"/>')
            if pk not in (2, 6):
                els.append(f'<rect x="{pk_x + (7 if is_left else 0):.1f}" y="{ky + key_h * 0.56:.1f}" width="13" height="{key_h * 0.52:.1f}" fill="#FF2E9B"/>')
        # End trapezoid gable flap (#00E5FF Cyan)
        if is_left:
            els.append(f'<polygon points="{lx0:.1f},{by0:.1f} {lx0 - 52:.1f},{by0 + 26:.1f} {lx0 - 52:.1f},{by1 - 26:.1f} {lx0:.1f},{by1:.1f}" fill="#00E5FF" stroke="#FF2E9B" stroke-width="1.6"/>')
            els.append(f'<line x1="{lx0:.1f}" y1="{by0:.1f}" x2="{lx0:.1f}" y2="{by1:.1f}" stroke="#007A8C" stroke-width="1.4" stroke-dasharray="5 5"/>')
            els.append(svg_winged_heart(lx0 - 26, scy, 42))
            els.append(f'<text x="{lx0 - 26:.1f}" y="{scy + 4:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="6.5" font-weight="900" fill="#FF2E9B">48H</text>')
        else:
            els.append(f'<polygon points="{lx0 + bh:.1f},{by0:.1f} {lx0 + bh + 52:.1f},{by0 + 26:.1f} {lx0 + bh + 52:.1f},{by1 - 26:.1f} {lx0 + bh:.1f},{by1:.1f}" fill="#00E5FF" stroke="#FF2E9B" stroke-width="1.6"/>')
            els.append(f'<line x1="{lx0 + bh:.1f}" y1="{by0:.1f}" x2="{lx0 + bh:.1f}" y2="{by1:.1f}" stroke="#007A8C" stroke-width="1.4" stroke-dasharray="5 5"/>')
            wx_s = lx0 + bh + 6
            els.append(f'<path d="M {wx_s:.1f} {scy + 20:.1f} V {scy - 8:.1f} A 20 14 0 0 1 {wx_s + 40:.1f} {scy - 8:.1f} V {scy + 20:.1f} Z" fill="url(#frostedPet)" stroke="#FFF96D" stroke-width="2"/>')
            els.append(f'<line x1="{wx_s + 20:.1f}" y1="{scy - 20:.1f}" x2="{wx_s + 20:.1f}" y2="{scy + 20:.1f}" stroke="#CEFF05" stroke-width="2"/>')

    # Size S Cube dimensions (120 x 120 x 100 mm true proportion)
    els.append(svg_dim_arrow(bx0, by1 + bh + 16, bx1, by1 + bh + 16, "120 mm", font_size=10.5))
    els.append(svg_dim_arrow(bx1 + 14, by1, bx1 + 14, by1 + bh, "100 mm", label_dx=24, font_size=10.5))
    els.append(svg_dim_arrow(bx1 + bh + 66, by0, bx1 + bh + 66, by1, "120 mm", label_dx=26, font_size=10.5))

    # Outer Polka-Dot Sleeve Strip (4 x 120 mm = 480 mm wrap span x 100 mm height)
    sl_x0, sl_y0, sl_h = 64.0, 492.0, 110.0
    p_w = 132.0
    for i, (w_p, fill_p) in enumerate([(p_w, "#CEFF05"), (p_w, "url(#polkaCyanSleeve)"), (p_w, "#FF2E9B"), (p_w, "url(#polkaCyanSleeve)")]):
        px = sl_x0 + i * p_w
        els.append(f'<rect x="{px:.1f}" y="{sl_y0:.1f}" width="{w_p:.1f}" height="{sl_h:.1f}" fill="{fill_p}" stroke="#FF2E9B" stroke-width="1.6"/>')
        if i > 0:
            els.append(f'<line x1="{px:.1f}" y1="{sl_y0:.1f}" x2="{px:.1f}" y2="{sl_y0 + sl_h:.1f}" stroke="#007A8C" stroke-width="1.4" stroke-dasharray="5 5"/>')
        if i in (1, 3):
            els.append(f'<rect x="{px + 20:.1f}" y="{sl_y0 + 16:.1f}" width="{w_p - 40:.1f}" height="{sl_h - 32:.1f}" rx="8" fill="#FE82DE" stroke="#FFFFFF" stroke-width="2"/>')
            els.append(f'<image href="{logo_w_uri}" x="{px + 28:.1f}" y="{sl_y0 + 40:.1f}" width="{w_p - 56:.1f}" height="32" preserveAspectRatio="xMidYMid meet"/>')
            els.append(f'<polygon points="{star_points_str(px + 14, sl_y0 + 16, 7, 3.0)}" fill="#FFF96D"/>')
            els.append(f'<polygon points="{star_points_str(px + w_p - 14, sl_y0 + sl_h - 16, 7, 3.0)}" fill="#CEFF05"/>')
    els.append(f'<text x="{sl_x0:.1f}" y="{sl_y0 - 12:.1f}" font-family="Epilogue,sans-serif" font-size="10.5" font-weight="800" fill="#007A8C">SIZE S OUTER SLEEVE (480 × 100 MM • POLKA-DOT CYAN &amp; HOT ROSE)</text>')
    els.append(svg_dim_arrow(sl_x0 + p_w, sl_y0 + sl_h + 16, sl_x0 + 2 * p_w, sl_y0 + sl_h + 16, "120 mm PANEL", font_size=9.5))
    els.append(svg_dim_arrow(sl_x0, sl_y0 + sl_h + 42, sl_x0 + 4 * p_w, sl_y0 + sl_h + 42, "480 mm SLEEVE SPAN (4 × 120 MM)", font_size=10.5))
    els.append(svg_dim_arrow(sl_x0 + 4 * p_w + 18, sl_y0, sl_x0 + 4 * p_w + 18, sl_y0 + sl_h, "100 mm", label_dx=24, font_size=10.5))

    # --- RIGHT: SIZE XS FULL 4-PANEL + GLUE FLAP GABLE CARRY BAG (15×10×20 cm, Slide 28; evolved from đồ án/ 10×20 cm) ---
    gx0, gy0 = 842.0, 206.0
    gw_f, gw_g, gw_glue, gh_b, g_bot = 166.0, 110.0, 26.0, 224.0, 80.0
    g_roof = 54.0
    panels = [
        ("front", gx0, gx0 + gw_f),
        ("g1", gx0 + gw_f, gx0 + gw_f + gw_g),
        ("back", gx0 + gw_f + gw_g, gx0 + 2 * gw_f + gw_g),
        ("g2", gx0 + 2 * gw_f + gw_g, gx0 + 2 * gw_f + 2 * gw_g),
    ]
    for kind, px0, px1 in panels:
        pw_c = px1 - px0
        pcx = (px0 + px1) * 0.5
        if kind in ("front", "back"):
            els.append(f'<rect x="{pcx - 14:.1f}" y="{gy0 - g_roof - 72:.1f}" width="28" height="78" rx="9" fill="#FF2E9B" stroke="#C81473" stroke-width="1.6"/>')
            els.append(f'<rect x="{pcx - 6:.1f}" y="{gy0 - g_roof - 62:.1f}" width="12" height="48" rx="5" fill="#FFFFFF"/>')
            els.append(f'<polygon points="{px0:.1f},{gy0:.1f} {pcx:.1f},{gy0 - g_roof:.1f} {px1:.1f},{gy0:.1f}" fill="#FF2E9B" stroke="#C81473" stroke-width="1.8"/>')
            els.append(f'<rect x="{px0:.1f}" y="{gy0:.1f}" width="{pw_c:.1f}" height="{gh_b:.1f}" fill="#00E5FF" stroke="#FF2E9B" stroke-width="1.8"/>')
            els.append(svg_scallop_strip(px0, px1, gy0, 7, "#007A8C", dot_fill="#00E5FF", direction="down"))
            els.append(f'<rect x="{px0:.1f}" y="{gy0 + gh_b - 32:.1f}" width="{pw_c:.1f}" height="32" fill="url(#stripeYellowV)" stroke="#FF2E9B" stroke-width="1.2"/>')
            if kind == "front":
                els.append(f'<image href="{logo_w_uri}" x="{pcx - 36:.1f}" y="{gy0 + 20:.1f}" width="72" height="36" preserveAspectRatio="xMidYMid meet"/>')
                els.append(f'<polygon points="{star_points_str(px0 + 36, gy0 + 86, 18, 8)}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.6"/>')
                els.append(f'<path d="M {pcx + 6:.1f} {gy0 + gh_b - 32:.1f} V {gy0 + 116:.1f} A 32 26 0 0 1 {pcx + 70:.1f} {gy0 + 116:.1f} V {gy0 + gh_b - 32:.1f} Z" fill="url(#frostedPet)" stroke="#FF2E9B" stroke-width="2"/>')
                els.append(f'<rect x="{px0:.1f}" y="{gy0 + gh_b:.1f}" width="{pw_c:.1f}" height="{g_bot:.1f}" fill="#CEFF05" stroke="#FF2E9B" stroke-width="1.8"/>')
                els.append(f'<text x="{pcx:.1f}" y="{gy0 + gh_b + 44:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="900" fill="#4E6300">BASE 150×100 MM</text>')
            else:
                els.append(svg_winged_heart(pcx, gy0 + 92, 128))
                els.append(f'<text x="{pcx:.1f}" y="{gy0 + 86:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="7.5" font-weight="900" fill="#FF2E9B">Best Enjoyed</text>')
                els.append(f'<text x="{pcx:.1f}" y="{gy0 + 98:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="7.5" font-weight="900" fill="#1E1B18">Within 48H • 2–6°C</text>')
                els.append(f'<rect x="{pcx - 56:.1f}" y="{gy0 + 148:.1f}" width="112" height="20" rx="4" fill="#FFF96D" stroke="#FF2E9B" stroke-width="1"/>')
                els.append(f'<text x="{pcx:.1f}" y="{gy0 + 162:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="7.5" font-weight="800" fill="#1E1B18">wishesvn.store • Gò Vấp</text>')
                els.append(f'<polygon points="{px0:.1f},{gy0 + gh_b:.1f} {px1:.1f},{gy0 + gh_b:.1f} {px1 - 16:.1f},{gy0 + gh_b + g_bot * 0.72:.1f} {px0 + 16:.1f},{gy0 + gh_b + g_bot * 0.72:.1f}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.6"/>')
        else:
            els.append(f'<rect x="{px0:.1f}" y="{gy0:.1f}" width="{pw_c:.1f}" height="{gh_b:.1f}" fill="#00E5FF" stroke="#FF2E9B" stroke-width="1.8"/>')
            for si, sy_s, col_s in ((30, 38, "#FFF96D"), (78, 84, "#FE82DE"), (34, 134, "#CEFF05"), (74, 174, "#FFFFFF")):
                els.append(f'<polygon points="{star_points_str(px0 + si, gy0 + sy_s, 9.5, 4.2)}" fill="{col_s}"/>')
            els.append(f'<rect x="{px0:.1f}" y="{gy0 + gh_b - 32:.1f}" width="{pw_c:.1f}" height="32" fill="url(#stripeYellowV)" stroke="#FF2E9B" stroke-width="1.2"/>')
            els.append(f'<line x1="{pcx:.1f}" y1="{gy0:.1f}" x2="{pcx:.1f}" y2="{gy0 + gh_b:.1f}" stroke="#007A8C" stroke-width="1.4" stroke-dasharray="5 5"/>')
            # 45 deg V-gusset fold lines & gusset bottom tuck triangle
            els.append(f'<polygon points="{px0:.1f},{gy0 + gh_b:.1f} {px1:.1f},{gy0 + gh_b:.1f} {pcx:.1f},{gy0 + gh_b + 52:.1f}" fill="#E7FDFF" stroke="#FF2E9B" stroke-width="1.4"/>')
            els.append(f'<line x1="{px0:.1f}" y1="{gy0 + gh_b:.1f}" x2="{pcx:.1f}" y2="{gy0 + gh_b - 54:.1f}" stroke="#007A8C" stroke-width="1.2" stroke-dasharray="4 4"/>')
            els.append(f'<line x1="{px1:.1f}" y1="{gy0 + gh_b:.1f}" x2="{pcx:.1f}" y2="{gy0 + gh_b - 54:.1f}" stroke="#007A8C" stroke-width="1.2" stroke-dasharray="4 4"/>')

    # Right Glue Seam Flap (18 mm)
    gl_x = gx0 + 2 * gw_f + 2 * gw_g
    els.append(svg_glue_tab([(gl_x, gy0), (gl_x + gw_glue, gy0 + 16), (gl_x + gw_glue, gy0 + gh_b - 16), (gl_x, gy0 + gh_b)], "GLUE", -90))
    els.append(f'<text x="{gx0:.1f}" y="{gy0 + gh_b + g_bot + 62:.1f}" font-family="Epilogue,sans-serif" font-size="9.5" font-weight="800" fill="#007A8C">NOTE: SLIDE 28 CARRY BAG 15×10×20 CM (EVOLVED FROM ĐỒ ÁN/ 10×20 CM XS FLAT POUCH)</text>')

    els.append(svg_dim_arrow(gx0, gy0 + gh_b + g_bot + 22, gx0 + gw_f, gy0 + gh_b + g_bot + 22, "150 mm FRONT", font_size=10.5))
    els.append(svg_dim_arrow(gx0 + gw_f, gy0 + gh_b + g_bot + 22, gx0 + gw_f + gw_g, gy0 + gh_b + g_bot + 22, "100 mm", font_size=10.0))
    els.append(svg_dim_arrow(gx0 + gw_f + gw_g, gy0 + gh_b + g_bot + 22, gx0 + 2 * gw_f + gw_g, gy0 + gh_b + g_bot + 22, "150 mm BACK", font_size=10.5))
    els.append(svg_dim_arrow(gx0 + 2 * gw_f + gw_g, gy0 + gh_b + g_bot + 22, gl_x, gy0 + gh_b + g_bot + 22, "100 mm", font_size=10.0))
    els.append(svg_dim_arrow(gx0 - 30, gy0, gx0 - 30, gy0 + gh_b, "200 mm", label_dx=-22, font_size=11.0))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1540 695" width="100%" height="100%">'
        f"{svg_shared_defs()}{''.join(els)}</svg>"
    )


# ---------------------------------------------------------------------------
# 04. CIP — A4 COUTURE PRESENTATION FOLDER (Slide 22 + Slide 21 Card)
# ---------------------------------------------------------------------------
def dieline_cip_folder_svg() -> str:
    """ViewBox 1500 x 680 — Authentic Slide 22 Cyan Striped Folder + Dotted Star-House & Heart Pocket."""
    logo_w_uri = wish_logo_uri("#FFFFFF", 200)
    logo_p_uri = wish_logo_uri("#FF2E9B", 200)

    pw, fh = 324.0, 456.0
    lx0, ly0 = 108.0, 124.0
    rx0 = 860.0

    els = [
        f'<text x="108" y="36" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" letter-spacing="1.8" fill="#007A8C">FRONT COVER &amp; DIE-CUT STAR CLOSURE TAB (22 × 31 CM)</text>',
        f'<text x="860" y="36" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" letter-spacing="1.8" fill="#C81473">BACK COVER &amp; STAR-HOUSE BUSINESS CARD (SLIDE 21–22)</text>',
    ]

    # Left: Folder Front Cover with Top Pink Tab + Star-House Closure Flap (Slide 22!)
    # Top Pink Scalloped Tab
    els.append(f'<path d="M {lx0 + 8:.1f} {ly0:.1f} L {lx0 + 24:.1f} {ly0 - 44:.1f} L {lx0 + 132:.1f} {ly0 - 44:.1f} L {lx0 + 148:.1f} {ly0:.1f} Z" fill="#00E5FF" stroke="#FF2E9B" stroke-width="1.6"/>')
    els.append(f'<polygon points="{star_points_str(lx0 + 78, ly0 - 22, 10, 4.5)}" fill="#FF2E9B"/>')
    els.append(f'<polygon points="{star_points_str(lx0 + 48, ly0 - 18, 7, 3)}" fill="#FFF96D"/>')
    els.append(f'<polygon points="{star_points_str(lx0 + 108, ly0 - 24, 6, 2.6)}" fill="#CEFF05"/>')

    # Right Star-Silhouette Interlocking Closure Flap (#FF2E9B)
    fl_pts = f"{lx0 + pw:.1f},{ly0 + 108:.1f} {lx0 + pw + 94:.1f},{ly0 + 96:.1f} {lx0 + pw + 114:.1f},{ly0 + 58:.1f} {lx0 + pw + 158:.1f},{ly0 + 156:.1f} {lx0 + pw + 158:.1f},{ly0 + 258:.1f} {lx0 + pw:.1f},{ly0 + 258:.1f}"
    els.append(f'<polygon points="{fl_pts}" fill="#FF2E9B" stroke="#C81473" stroke-width="1.8"/>')
    els.append(f'<polygon points="{star_points_str(lx0 + pw + 74, ly0 + 166, 32, 14)}" fill="#00E5FF"/>')
    els.append(f'<polygon points="{star_points_str(lx0 + pw + 132, ly0 + 196, 11, 4.5)}" fill="#FFFFFF"/>')
    els.append(f'<circle cx="{lx0 + pw + 112:.1f}" cy="{ly0 + 104:.1f}" r="6" fill="#CEFF05"/>')
    els.append(f'<text x="{lx0 + pw + 79:.1f}" y="{ly0 + 229:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="7.0" font-weight="800" fill="#FFFFFF">Phan Huy Ích, Gò Vấp</text>')
    els.append(f'<text x="{lx0 + pw + 79:.1f}" y="{ly0 + 242:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="7.0" font-weight="800" fill="#FFF96D">wishesvn.store</text>')

    # Main Cyan Vertical Striped Front Body
    els.append(f'<rect x="{lx0:.1f}" y="{ly0:.1f}" width="{pw:.1f}" height="{fh:.1f}" rx="12" fill="url(#stripeCyanBoldV)" stroke="#FF2E9B" stroke-width="1.8"/>')
    # Dotted white star-house outline on upper half (Slide 22!)
    hx_c, hy_t = lx0 + pw * 0.5, ly0 + 48
    house_dots = [
        (hx_c, hy_t), (hx_c - 42, hy_t + 32), (hx_c - 84, hy_t + 64), (hx_c + 42, hy_t + 32), (hx_c + 84, hy_t + 64),
        (hx_c - 74, hy_t + 96), (hx_c - 74, hy_t + 128), (hx_c - 74, hy_t + 160),
        (hx_c + 74, hy_t + 96), (hx_c + 74, hy_t + 128), (hx_c + 74, hy_t + 160),
    ]
    for dx, dy in house_dots:
        els.append(f'<polygon points="{star_points_str(dx, dy, 6.2, 2.7)}" fill="#FFFFFF"/>')
    # White scalloped heart inside dotted house with W_STAR_MARK
    els.append(f'<polygon points="{svg_scalloped_heart_path(hx_c, hy_t + 108, 42)}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="2"/>')
    els.append(brand_path_in_box("W_STAR_MARK", hx_c, hy_t + 106, 46, "#FF2E9B"))

    # Scalloped White Swiss Lace Divider across Pocket (y = ly0 + 236)
    py_div = ly0 + 236
    els.append(svg_scallop_strip(lx0, lx0 + pw, py_div, 14, "#FFFFFF", dot_fill="#00E5FF", direction="down"))
    # Giant Hot-Pink Scalloped Heart on Pocket (Slide 22!)
    els.append(f'<polygon points="{svg_scalloped_heart_path(hx_c, py_div + 112, 72)}" fill="#FF2E9B"/>')
    els.append(brand_path_in_box("W_STAR_MARK", hx_c, py_div + 106, 72, "#FFFFFF"))
    els.append(f'<rect x="{hx_c - 84:.1f}" y="{py_div + 148:.1f}" width="168" height="22" rx="11" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.6"/>')
    els.append(f'<text x="{hx_c:.1f}" y="{py_div + 163:.1f}" text-anchor="middle" font-family="WISHDisplay,cursive" font-size="11.5" fill="#FF2E9B">Make a Wish. Take a Bite.</text>')
    els.append(f'<polygon points="{star_points_str(lx0 + 44, py_div + 178, 18, 7.5)}" fill="none" stroke="#FFFFFF" stroke-width="1.6"/>')
    els.append(f'<polygon points="{star_points_str(lx0 + pw - 56, py_div + 76, 18, 7.5)}" fill="none" stroke="#FFFFFF" stroke-width="1.5"/>')

    # Right: Back Cover + Pink Top Tab + Unified Slide 21 Star-House Business Card!
    els.append(f'<path d="M {rx0 + pw - 148:.1f} {ly0:.1f} L {rx0 + pw - 132:.1f} {ly0 - 44:.1f} L {rx0 + pw - 24:.1f} {ly0 - 44:.1f} L {rx0 + pw - 8:.1f} {ly0:.1f} Z" fill="#FF2E9B" stroke="#C81473" stroke-width="1.6"/>')
    els.append(f'<image href="{logo_w_uri}" x="{rx0 + pw - 114:.1f}" y="{ly0 - 38:.1f}" width="72" height="32" preserveAspectRatio="xMidYMid meet"/>')
    els.append(f'<rect x="{rx0:.1f}" y="{ly0:.1f}" width="{pw:.1f}" height="{fh:.1f}" rx="12" fill="url(#stripeCyanBoldV)" stroke="#FF2E9B" stroke-width="1.8"/>')
    # Mirror closure tab
    fl_pts_r = f"{rx0:.1f},{ly0 + 108:.1f} {rx0 - 94:.1f},{ly0 + 96:.1f} {rx0 - 114:.1f},{ly0 + 58:.1f} {rx0 - 158:.1f},{ly0 + 156:.1f} {rx0 - 158:.1f},{ly0 + 258:.1f} {rx0:.1f},{ly0 + 258:.1f}"
    els.append(f'<polygon points="{fl_pts_r}" fill="#00E5FF" stroke="#007A8C" stroke-width="1.6"/>')

    # Floating Star-House Business Card Pair (Slide 21, unified curly Wish logo!)
    bc_x, bc_y = rx0 + 48, ly0 + 112
    els.append(f'<polygon points="{bc_x + 112:.1f},{bc_y:.1f} {bc_x + 224:.1f},{bc_y + 112:.1f} {bc_x + 224:.1f},{bc_y + 148:.1f} {bc_x:.1f},{bc_y + 148:.1f} {bc_x:.1f},{bc_y + 92:.1f}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="2.2"/>')
    els.append(f'<image href="{logo_p_uri}" x="{bc_x + 64:.1f}" y="{bc_y + 52:.1f}" width="96" height="46" preserveAspectRatio="xMidYMid meet"/>')
    els.append(f'<text x="{bc_x + 112:.1f}" y="{bc_y + 118:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="9.5" font-weight="900" fill="#007A8C">Phan Huy Ích, Gò Vấp • wishesvn.store</text>')
    els.append(f'<text x="{bc_x + 112:.1f}" y="{bc_y + 134:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="700" fill="#1E1B18">@wish.bake • wishbake@gmail.com</text>')

    els.append(svg_dim_arrow(lx0, ly0 + fh + 26, lx0 + pw, ly0 + fh + 26, "220 mm FRONT", font_size=11.5))
    els.append(svg_dim_arrow(lx0 - 38, ly0, lx0 - 38, ly0 + fh, "310 mm", label_dx=-22, font_size=11.5))
    els.append(svg_dim_arrow(rx0, ly0 + fh + 26, rx0 + pw, ly0 + fh + 26, "220 mm BACK (445 mm OPEN)", font_size=11.5))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 660" width="100%" height="100%">'
        f"{svg_shared_defs()}{''.join(els)}</svg>"
    )


# ---------------------------------------------------------------------------
# 05. CIP — DL & DIAMOND COUTURE GIFT ENVELOPE (Slide 23 + đồ án/)
# ---------------------------------------------------------------------------
def dieline_cip_envelope_svg() -> str:
    """ViewBox 1480 x 680 — Real Unfolded 4-Flap Square-Fold Couture Envelope + Striped Liner & DL."""
    logo_w_uri = wish_logo_uri("#FFFFFF", 200)
    logo_p_uri = wish_logo_uri("#FF2E9B", 200)

    # --- LEFT: UNFOLDED 4-FLAP SQUARE-FOLD COUTURE ENVELOPE DIELINE (156×156 mm center / 312 mm flat span) ---
    cx, cy = 416.0, 344.0
    r = 148.0  # inner center pocket half-diagonal
    els = [
        f'<text x="48" y="34" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" letter-spacing="1.8" fill="#C81473">UNFOLDED 4-FLAP ENVELOPE DIELINE  •  SLIDE 23 (156×156 MM POCKET)</text>',
        f'<text x="836" y="34" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" letter-spacing="1.8" fill="#007A8C">OPEN HOUSE LINER &amp; STANDARD DL (220 × 110 MM)</text>',
    ]
    # Center 156x156 mm rotated pocket core corners (Top, Right, Bottom, Left)
    t_pt = (cx, cy - r)
    r_pt = (cx + r, cy)
    b_pt = (cx, cy + r)
    l_pt = (cx - r, cy)

    # Top Hinged Scalloped Cyan Flap (folds down over center!)
    els.append(f'<polygon points="{l_pt[0]:.1f},{l_pt[1]:.1f} {t_pt[0]:.1f},{t_pt[1] - 118:.1f} {r_pt[0]:.1f},{r_pt[1]:.1f}" fill="#00E5FF" stroke="#FF2E9B" stroke-width="2.0"/>')
    # Scalloped lace curve contained cleanly inside top cyan flap
    els.append(svg_scallop_strip(cx - 86, cx + 86, cy - r - 28, 9, "#FFFFFF", dot_fill="#00E5FF", direction="down"))
    els.append(f'<polygon points="{svg_scalloped_heart_path(cx, cy - r - 66, 24)}" fill="#FF2E9B"/>')
    els.append(brand_path_in_box("W_STAR_MARK", cx, cy - r - 67, 24, "#FFFFFF"))

    # Left Fold Wing Flap + Die-Cut Miter Notch + Glue Seam Strip
    lw_pts = f"{t_pt[0]:.1f},{t_pt[1]:.1f} {cx - r - 92:.1f},{cy - 86:.1f} {cx - r - 92:.1f},{cy + 86:.1f} {b_pt[0]:.1f},{b_pt[1]:.1f}"
    els.append(f'<polygon points="{lw_pts}" fill="#FF2E9B" stroke="#C81473" stroke-width="1.8"/>')
    els.append(f'<polygon points="{cx - r - 92:.1f},{cy - 76:.1f} {cx - r - 114:.1f},{cy - 64:.1f} {cx - r - 114:.1f},{cy + 64:.1f} {cx - r - 92:.1f},{cy + 76:.1f}" fill="url(#hatchGlue)" stroke="#FF2E9B" stroke-width="1.5"/>')
    els.append(f'<text x="{cx - r - 102:.1f}" y="{cy + 4:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8" font-weight="800" fill="#5E5650" transform="rotate(-90 {cx - r - 102:.1f} {cy:.1f})">GLUE 8MM</text>')
    els.append(f'<polygon points="{star_points_str(cx - r - 48, cy, 18, 8)}" fill="#00E5FF"/>')

    # Right Fold Wing Flap + Die-Cut Miter Notch + Glue Seam Strip
    rw_pts = f"{t_pt[0]:.1f},{t_pt[1]:.1f} {cx + r + 92:.1f},{cy - 86:.1f} {cx + r + 92:.1f},{cy + 86:.1f} {b_pt[0]:.1f},{b_pt[1]:.1f}"
    els.append(f'<polygon points="{rw_pts}" fill="#FF2E9B" stroke="#C81473" stroke-width="1.8"/>')
    els.append(f'<polygon points="{cx + r + 92:.1f},{cy - 76:.1f} {cx + r + 114:.1f},{cy - 64:.1f} {cx + r + 114:.1f},{cy + 64:.1f} {cx + r + 92:.1f},{cy + 76:.1f}" fill="url(#hatchGlue)" stroke="#FF2E9B" stroke-width="1.5"/>')
    els.append(f'<text x="{cx + r + 102:.1f}" y="{cy + 4:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8" font-weight="800" fill="#5E5650" transform="rotate(90 {cx + r + 102:.1f} {cy:.1f})">GLUE 8MM</text>')
    els.append(f'<polygon points="{star_points_str(cx + r + 48, cy, 18, 8)}" fill="#FFF96D"/>')

    # Bottom Up-Fold Wing Flap + Peel-and-Seal Adhesive Strip + Pocket Badge
    bw_pts = f"{l_pt[0]:.1f},{l_pt[1]:.1f} {cx - 56:.1f},{cy + r + 106:.1f} {cx + 56:.1f},{cy + r + 106:.1f} {r_pt[0]:.1f},{r_pt[1]:.1f}"
    els.append(f'<polygon points="{bw_pts}" fill="#FF2E9B" stroke="#C81473" stroke-width="1.8"/>')
    els.append(f'<rect x="{cx - 46:.1f}" y="{cy + r + 84:.1f}" width="92" height="14" rx="4" fill="#FFF96D" stroke="#C81473" stroke-width="1.2" stroke-dasharray="4 3"/>')
    els.append(f'<text x="{cx:.1f}" y="{cy + r + 94:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="7.5" font-weight="900" fill="#1E1B18">PEEL &amp; SEAL ADHESIVE</text>')

    # Center Pocket Panel (Front/Back face + fold crease perimeter!)
    els.append(f'<polygon points="{t_pt[0]:.1f},{t_pt[1]:.1f} {r_pt[0]:.1f},{r_pt[1]:.1f} {b_pt[0]:.1f},{b_pt[1]:.1f} {l_pt[0]:.1f},{l_pt[1]:.1f}" fill="#FF2E9B" stroke="#007A8C" stroke-width="2.0" stroke-dasharray="6 5"/>')
    els.append(f'<image href="{logo_w_uri}" x="{cx - 102:.1f}" y="{cy - 44:.1f}" width="96" height="48" preserveAspectRatio="xMidYMid meet"/>')
    # Dotted star house recipient frame
    els.append('<g fill="#FFFFFF">')
    hx0, hy0 = cx + 6, cy - 38
    for px, py in [
        (hx0 + 44, hy0), (hx0 + 22, hy0 + 18), (hx0, hy0 + 36), (hx0 + 66, hy0 + 18), (hx0 + 88, hy0 + 36),
        (hx0, hy0 + 56), (hx0, hy0 + 76), (hx0, hy0 + 96),
        (hx0 + 88, hy0 + 56), (hx0 + 88, hy0 + 76), (hx0 + 88, hy0 + 96),
        (hx0 + 22, hy0 + 96), (hx0 + 44, hy0 + 96), (hx0 + 66, hy0 + 96),
    ]:
        els.append(f'<polygon points="{star_points_str(px, py, 4.6, 2.0)}"/>')
    els.append("</g>")
    els.append(f'<text x="{hx0 + 44:.1f}" y="{hy0 + 60:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="7.5" font-weight="800" fill="#FFFFFF">wishesvn.store</text>')
    els.append(f'<text x="{hx0 + 44:.1f}" y="{hy0 + 74:.1f}" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="6.8" font-weight="700" fill="#FFF96D">Gò Vấp • Saigon</text>')
    els.append(f'<path d="M {cx - 26:.1f} {cy + 62:.1f} H {cx + 26:.1f} V {cy + 96:.1f} A 26 18 0 0 1 {cx - 26:.1f} {cy + 96:.1f} Z" fill="#00E5FF" stroke="#FFFFFF" stroke-width="1.6"/>')
    els.append(f'<polygon points="{star_points_str(cx + 14, cy + 78, 7.2, 3.2)}" fill="#CEFF05"/>')

    # Right Top: Slide 23 Open Interior Diamond (#00E5FF + Pink Striped House Liner!)
    rx, ry, rr = 1130.0, 224.0, 146.0
    els.append(f'<polygon points="{rx:.1f},{ry - rr:.1f} {rx + rr:.1f},{ry:.1f} {rx:.1f},{ry + rr:.1f} {rx - rr:.1f},{ry:.1f}" fill="#00E5FF" stroke="#007A8C" stroke-width="1.8"/>')
    els.append(f'<path d="M {rx - 86:.1f} {ry + 82:.1f} V {ry - 34:.1f} L {rx:.1f} {ry - 102:.1f} L {rx + 86:.1f} {ry - 34:.1f} V {ry + 82:.1f} Z" fill="url(#stripePinkV)" stroke="#FF2E9B" stroke-width="1.8"/>')
    els.append(f'<rect x="{rx - 78:.1f}" y="{ry - 4:.1f}" width="156" height="32" rx="16" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.8"/>')
    els.append(f'<text x="{rx:.1f}" y="{ry + 17:.1f}" text-anchor="middle" font-family="WISHDisplay,cursive" font-size="16" fill="#C81473">For You, With a Wish</text>')

    # Right Bottom: Standard DL (220 × 110 mm) Print Spec Card
    dx0, dy0, dw, dh = 900.0, 404.0, 460.0, 224.0
    els.append(f'<rect x="{dx0:.1f}" y="{dy0:.1f}" width="{dw:.1f}" height="{dh:.1f}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="2"/>')
    els.append(f'<rect x="{dx0:.1f}" y="{dy0:.1f}" width="{dw:.1f}" height="14" fill="url(#stripeCyanBoldV)"/>')
    els.append(f'<image href="{logo_p_uri}" x="{dx0 + 26:.1f}" y="{dy0 + 30:.1f}" width="96" height="48" preserveAspectRatio="xMidYMid meet"/>')
    els.append(f'<text x="{dx0 + 28:.1f}" y="{dy0 + 96:.1f}" font-family="Epilogue,sans-serif" font-size="9.5" font-weight="800" letter-spacing="1.4" fill="#007A8C">STANDARD DL • 220 × 110 MM</text>')
    els.append(f'<text x="{dx0 + 28:.1f}" y="{dy0 + 188:.1f}" font-family="Epilogue,sans-serif" font-size="10.5" font-weight="800" fill="#1E1B18">Phan Huy Ích, Gò Vấp • wishesvn.store</text>')
    els.append(f'<rect x="{dx0 + dw - 76:.1f}" y="{dy0 + 30:.1f}" width="52" height="58" fill="#FFF0FA" stroke="#FF2E9B" stroke-width="1.5" stroke-dasharray="4 3"/>')
    els.append(brand_path_in_box("W_STAR_MARK", dx0 + dw - 50, dy0 + 56, 26, "#FF2E9B"))
    for k in range(3):
        ly = dy0 + 122 + k * 24
        els.append(f'<line x1="{dx0 + 230:.1f}" y1="{ly:.1f}" x2="{dx0 + dw - 26:.1f}" y2="{ly:.1f}" stroke="#FE82DE" stroke-width="1.6" stroke-dasharray="4 4"/>')

    els.append(svg_dim_arrow(cx - r - 114, cy + r + 132, cx + r + 114, cy + r + 132, "312 MM FLAT DIELINE WING SPAN (156×156 MM POCKET)", font_size=11.0))
    els.append(svg_dim_arrow(dx0, dy0 + dh + 26, dx0 + dw, dy0 + dh + 26, "220 mm DL WIDTH", font_size=11.5))
    els.append(svg_dim_arrow(dx0 - 28, dy0, dx0 - 28, dy0 + dh, "110 mm", label_dx=-22, font_size=11.5))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1480 680" width="100%" height="100%">'
        f"{svg_shared_defs()}{''.join(els)}</svg>"
    )


# ---------------------------------------------------------------------------
# 06. GIFT — SLIDE 29 MIRROR 304 CHROME STAR SPOON 2-VIEW ORTHOGRAPHIC SPEC
# ---------------------------------------------------------------------------
def blueprint_star_spoon_svg() -> str:
    """2-View Orthographic CAD (Top Plan + Side Elevation Profile) + 165x48mm Velvet Sleeve."""
    star_outer = star_points_str(110, 82, 42, 19, -18)
    star_inner = star_points_str(110, 82, 21, 9.5, -18)
    seal_mini = star_points_str(172, 266, 9.5, 4.2, -18)
    return f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="-32 -15 824 388" width="100%" height="100%">
      {svg_shared_defs()}
      <text x="16" y="18" font-family="Epilogue,sans-serif" font-size="11.5" font-weight="900" letter-spacing="1.6" fill="#007A8C">
        ORTHOGRAPHIC CAD (TOP PLAN + SIDE ELEVATION) • 304 CHROME
      </text>
      {svg_dim_arrow(68, 40, 694, 40, "138 mm TOTAL SPOON LENGTH  •  Ø 34 mm BOWL  •  28g 304 STEEL", label_dy=-12, font_size=10.5)}
      <!-- VIEW 1: TOP PLAN VIEW -->
      <text x="16" y="86" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="900" fill="#5E5650">TOP</text>
      <g>
        <rect x="146" y="69" width="390" height="26" rx="11" fill="#F8FAFC" stroke="#1E1B18" stroke-width="2.2"/>
        <ellipse cx="606" cy="82" rx="88" ry="34" fill="#FFFFFF" stroke="#1E1B18" stroke-width="2.4"/>
        <ellipse cx="606" cy="82" rx="70" ry="22" fill="#F1F5F9" stroke="#94A3B8" stroke-width="1.3"/>
        <polygon points="{star_outer}" fill="#F8FAFC" stroke="#1E1B18" stroke-width="2.4" stroke-linejoin="round"/>
        <polygon points="{star_inner}" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="2.0" stroke-linejoin="round"/>
        <text x="342" y="87" text-anchor="middle" font-family="WISHDisplay,cursive" font-size="15.5" fill="#FF2E9B">Wish Embossed</text>
      </g>
      <!-- VIEW 2: SIDE ELEVATION PROFILE (Bowl depth 8.5mm + Bevel star ring 3.2mm) -->
      <text x="16" y="162" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="900" fill="#5E5650">SIDE</text>
      <g>
        <path d="M 68 152 H 150 Q 340 152 518 158 Q 608 182 694 156 L 690 151 Q 608 172 522 152 L 150 144 H 68 Z" fill="#F1F5F9" stroke="#1E1B18" stroke-width="2.1"/>
        <rect x="68" y="141" width="82" height="12" rx="5" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.8"/>
      </g>
      <text x="110" y="176" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="800" fill="#C81473">3.2 mm / R1.2 mm BEVEL</text>
      <text x="342" y="176" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="800" fill="#007A8C">TAPERED OVAL STEM 3.8→2.4 mm</text>
      <text x="610" y="182" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="8.5" font-weight="800" fill="#1E1B18">8.5 mm BOWL SCOOP</text>
      <!-- Callout: Ø 22 mm Gold WISH Wax-Seal Emblem & Satin Drawstring -->
      <line x1="172" y1="242" x2="188" y2="218" stroke="#B45309" stroke-width="1.4"/>
      <circle cx="172" cy="242" r="2.2" fill="#B45309"/>
      <text x="196" y="220" font-family="Epilogue,sans-serif" font-size="9.5" font-weight="900" fill="#92400E">Ø 22 mm GOLD WISH WAX-SEAL EMBLEM</text>
      <line x1="636" y1="250" x2="612" y2="218" stroke="#C81473" stroke-width="1.4"/>
      <circle cx="636" cy="250" r="2.2" fill="#C81473"/>
      <text x="606" y="220" text-anchor="end" font-family="Epilogue,sans-serif" font-size="9.5" font-weight="900" fill="#C81473">SATIN DRAWSTRING CORD</text>
      <!-- Blush Velvet Keepsake Pouch Orthographic Spec (165 x 48 mm) -->
      <rect x="70" y="238" width="616" height="56" rx="14" fill="#FFE4F5" stroke="#FF2E9B" stroke-width="2.2"/>
      <rect x="80" y="246" width="596" height="40" rx="10" fill="none" stroke="#007A8C" stroke-width="1.3" stroke-dasharray="6 5"/>
      <line x1="88" y1="266" x2="672" y2="266" stroke="#FF2E9B" stroke-width="2.2"/>
      <path d="M 658 266 C 686 252, 706 256, 704 266 C 702 276, 682 280, 658 266" fill="none" stroke="#FF2E9B" stroke-width="2.2"/>
      <circle cx="636" cy="266" r="4.5" fill="#FFF96D" stroke="#FF2E9B" stroke-width="1.5"/>
      <circle cx="172" cy="266" r="19" fill="#FDE68A" stroke="#B45309" stroke-width="2"/>
      <circle cx="172" cy="266" r="14" fill="#FEF3C7" stroke="#D97706" stroke-width="1.2"/>
      <polygon points="{seal_mini}" fill="#B45309"/>
      <rect x="218" y="253" width="388" height="26" rx="13" fill="#FFFFFF" fill-opacity="0.92" stroke="#FE82DE" stroke-width="1.2"/>
      <text x="412" y="270" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="10.5" font-weight="800" letter-spacing="1.0" fill="#1E1B18">
        BLUSH VELVET KEEPSAKE SLEEVE  •  165 × 48 mm  •  PLUSH SUEDE
      </text>
      {svg_dim_arrow(70, 318, 686, 318, "165 mm SLEEVE LENGTH × 48 mm WIDTH  •  FOOD-SAFE COLLECTOR PACKAGING", label_dy=17, font_size=10.5)}
    </svg>
    """


def build_size_l_assembly_svg() -> str:
    """3-Step Structural Folding & Ø20cm Cake Fit Diagram filling Size L mid section organically."""
    return f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1520 170" width="100%" height="100%">
      {svg_shared_defs()}
      <!-- Step 1: Crash-Lock Auto Base Unfold -->
      <g>
        <text x="20" y="24" font-family="Epilogue,sans-serif" font-size="12" font-weight="900" letter-spacing="1.6" fill="#007A8C">FOLD SEQUENCE 01 • AUTO-LOCK BASE</text>
        <polygon points="34,74 114,52 194,74 114,96" fill="#CEFF05" stroke="#FF2E9B" stroke-width="1.8"/>
        <polygon points="34,74 114,96 114,148 34,126" fill="url(#stripeCyanV)" stroke="#FF2E9B" stroke-width="1.6"/>
        <polygon points="114,96 194,74 194,126 114,148" fill="#E7FDFF" stroke="#FF2E9B" stroke-width="1.6"/>
        <line x1="74" y1="63" x2="154" y2="85" stroke="#007A8C" stroke-width="1.5" stroke-dasharray="4 4"/>
        <text x="224" y="72" font-family="Epilogue,sans-serif" font-size="15" font-weight="800" fill="#1E1B18">Press opposing walls open;</text>
        <text x="224" y="96" font-family="Epilogue,sans-serif" font-size="14" font-weight="600" fill="#4A3B32">45° pre-glued crash hooks lock</text>
        <text x="224" y="118" font-family="Epilogue,sans-serif" font-size="14" font-weight="600" fill="#4A3B32">240×240 mm base automatically.</text>
      </g>
      <line x1="490" y1="26" x2="490" y2="150" stroke="#E2E7EC" stroke-width="2"/>
      <!-- Step 2: Dollhouse Fit Ø18–20cm Cake -->
      <g>
        <text x="524" y="24" font-family="Epilogue,sans-serif" font-size="12" font-weight="900" letter-spacing="1.6" fill="#C81473">FOLD SEQUENCE 02 • CAKE FIT &amp; DROP FRONT</text>
        <rect x="536" y="48" width="144" height="88" fill="#FFD8F0" stroke="#FF2E9B" stroke-width="1.8"/>
        <polygon points="536,136 680,136 694,154 522,154" fill="#FFF0FA" stroke="#FF2E9B" stroke-width="1.6"/>
        <circle cx="608" cy="96" r="28" fill="#00E5FF" fill-opacity="0.35" stroke="#007A8C" stroke-width="1.8" stroke-dasharray="4 3"/>
        <text x="608" y="101" text-anchor="middle" font-family="Epilogue,sans-serif" font-size="11" font-weight="900" fill="#1E1B18">Ø20cm</text>
        <text x="720" y="72" font-family="Epilogue,sans-serif" font-size="15" font-weight="800" fill="#1E1B18">Slide Ø18–20 cm cake board</text>
        <text x="720" y="96" font-family="Epilogue,sans-serif" font-size="14" font-weight="600" fill="#4A3B32">via drop-front gate with 20 mm</text>
        <text x="720" y="118" font-family="Epilogue,sans-serif" font-size="14" font-weight="600" fill="#4A3B32">icing clearance all around.</text>
      </g>
      <line x1="1000" y1="26" x2="1000" y2="150" stroke="#E2E7EC" stroke-width="2"/>
      <!-- Step 3: Pitched Gable Roof + Organza Ribbon Tie -->
      <g>
        <text x="1034" y="24" font-family="Epilogue,sans-serif" font-size="12" font-weight="900" letter-spacing="1.6" fill="#4E6300">FOLD SEQUENCE 03 • GABLE SEAL</text>
        <polygon points="1044,76 1110,40 1176,76 1176,144 1044,144" fill="url(#stripeCyanV)" stroke="#FF2E9B" stroke-width="1.8"/>
        <polygon points="1044,76 1110,40 1176,76" fill="#FF2E9B" stroke="#C81473" stroke-width="1.6"/>
        <path d="M 1072 132 V 104 A 38 22 0 0 1 1148 104 V 132 Z" fill="#FFFFFF" stroke="#FF2E9B" stroke-width="1.6"/>
        <circle cx="1110" cy="40" r="9" fill="#FFF96D" stroke="#FF2E9B" stroke-width="1.5"/>
        <text x="1206" y="72" font-family="Epilogue,sans-serif" font-size="15" font-weight="800" fill="#1E1B18">Lock pitched roof slopes;</text>
        <text x="1206" y="96" font-family="Epilogue,sans-serif" font-size="14" font-weight="600" fill="#4A3B32">thread satin organza bow &amp;</text>
        <text x="1206" y="118" font-family="Epilogue,sans-serif" font-size="14" font-weight="600" fill="#4A3B32">apply Ø 28 mm tamper foil seal.</text>
      </g>
    </svg>
    """


def wrap_prepress_sheet_svg(
    inner_svg: str,
    *,
    sheet_code: str,
    title: str,
    proof_scale: str,
    out_w_px: int = 2360,
    out_h_px: int = 1220,
) -> str:
    """Wrap any clean dieline SVG inside a calibrated 300 DPI prepress frame (+ bleed, crop & reg marks)."""
    w_mm = round(out_w_px / 11.811, 1)
    h_mm = round(out_h_px / 11.811, 1)
    bleed = 35.4   # exact 3.0 mm @ 300 DPI
    safe = 59.1    # exact 5.0 mm @ 300 DPI inside bleed
    inner_m = 48.0

    # Registration target crosshairs at 4 corners
    regs = []
    for rx, ry in ((20, 20), (out_w_px - 20, 20), (20, out_h_px - 20), (out_w_px - 20, out_h_px - 20)):
        regs.append(
            f'<g stroke="#1E1B18" stroke-width="1.2" fill="none">'
            f'<circle cx="{rx}" cy="{ry}" r="9"/>'
            f'<line x1="{rx - 14}" y1="{ry}" x2="{rx + 14}" y2="{ry}"/>'
            f'<line x1="{rx}" y1="{ry - 14}" x2="{rx}" y2="{ry + 14}"/>'
            f'</g>'
        )
    # Trim crop corner L-ticks at trim line (bleed=35.4 inward)
    crops = []
    tx0, ty0, tx1, ty1 = bleed, bleed, out_w_px - bleed, out_h_px - bleed
    tk = 18.0
    for cx_t, cy_t, dx, dy in ((tx0, ty0, 1, 1), (tx1, ty0, -1, 1), (tx0, ty1, 1, -1), (tx1, ty1, -1, -1)):
        crops.append(
            f'<path d="M {cx_t - dx * 22:.1f} {cy_t:.1f} H {cx_t:.1f} M {cx_t:.1f} {cy_t - dy * 22:.1f} V {cy_t:.1f}" '
            f'stroke="#1E1B18" stroke-width="1.5" fill="none"/>'
        )
        crops.append(f'<line x1="{cx_t:.1f}" y1="{cy_t:.1f}" x2="{cx_t + dx * tk:.1f}" y2="{cy_t:.1f}" stroke="#007A8C" stroke-width="1.0"/>')

    # Strip xml header if any, wrap inner <svg> seamlessly
    swatches = [
        ("#FFFFFF", "White"), ("#00E5FF", "Cyan"), ("#FF2E9B", "Pink"),
        ("#CEFF05", "Lime"), ("#FE82DE", "Blush"), ("#FFF96D", "Yellow"),
    ]
    sw_svg = []
    sx_s = 1650
    for hx, nm in swatches:
        sw_svg.append(f'<rect x="{sx_s}" y="{out_h_px - 88}" width="18" height="18" rx="4" fill="{hx}" stroke="#1E1B18" stroke-width="1"/>')
        sw_svg.append(f'<text x="{sx_s + 24}" y="{out_h_px - 75}" font-family="Epilogue,sans-serif" font-size="11" font-weight="800" fill="#1E1B18">{nm}</text>')
        sx_s += 102

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {out_w_px} {out_h_px}" width="{out_w_px}" height="{out_h_px}">
  {svg_shared_defs()}
  <rect width="{out_w_px}" height="{out_h_px}" fill="#FFFFFF"/>
  <!-- Outer 3mm Bleed & Trim Boundary + 5mm Inner Safe Zone -->
  <rect x="{tx0:.1f}" y="{ty0:.1f}" width="{tx1 - tx0:.1f}" height="{ty1 - ty0:.1f}" fill="none" stroke="#FF2E9B" stroke-width="1.3" stroke-dasharray="8 6"/>
  <rect x="{tx0 + safe:.1f}" y="{ty0 + safe:.1f}" width="{tx1 - tx0 - 2 * safe:.1f}" height="{ty1 - ty0 - 2 * safe:.1f}" fill="none" stroke="#007A8C" stroke-width="0.9" stroke-dasharray="5 6"/>
  {''.join(crops)}
  {''.join(regs)}
  <!-- Prepress Top Strip -->
  <text x="108" y="72" font-family="Epilogue,sans-serif" font-size="14" font-weight="900" letter-spacing="1.8" fill="#007A8C">{sheet_code}  •  {title}</text>
  <text x="{out_w_px - 108}" y="72" text-anchor="end" font-family="Epilogue,sans-serif" font-size="13" font-weight="900" letter-spacing="1.2" fill="#C81473">{proof_scale} @ 300 DPI ({w_mm:.0f}×{h_mm:.0f} MM) • VECTOR .SVG MASTER • 3MM BLEED / 5MM SAFE</text>
  <line x1="108" y1="86" x2="{out_w_px - 108}" y2="86" stroke="#CBD5E1" stroke-width="1.4"/>
  <!-- Embedded Calibrated Dieline Artwork -->
  <svg x="108" y="96" width="{out_w_px - 216}" height="{out_h_px - 210}" preserveAspectRatio="xMidYMid meet">
    {inner_svg}
  </svg>
  <!-- Prepress Bottom Legend & Spot Calibration Strip -->
  <line x1="108" y1="{out_h_px - 104}" x2="{out_w_px - 108}" y2="{out_h_px - 104}" stroke="#CBD5E1" stroke-width="1.4"/>
  <line x1="112" y1="{out_h_px - 79}" x2="146" y2="{out_h_px - 79}" stroke="#FF2E9B" stroke-width="2.5"/>
  <text x="154" y="{out_h_px - 75}" font-family="Epilogue,sans-serif" font-size="12" font-weight="800" fill="#1E1B18">DIE-CUT TRIM</text>
  <line x1="274" y1="{out_h_px - 79}" x2="308" y2="{out_h_px - 79}" stroke="#007A8C" stroke-width="2.2" stroke-dasharray="6 4"/>
  <text x="316" y="{out_h_px - 75}" font-family="Epilogue,sans-serif" font-size="12" font-weight="800" fill="#1E1B18">FOLD CREASE</text>
  <line x1="432" y1="{out_h_px - 79}" x2="466" y2="{out_h_px - 79}" stroke="#FF2E9B" stroke-width="1.6" stroke-dasharray="6 5"/>
  <text x="474" y="{out_h_px - 75}" font-family="Epilogue,sans-serif" font-size="12" font-weight="800" fill="#1E1B18">3MM BLEED</text>
  <line x1="576" y1="{out_h_px - 79}" x2="610" y2="{out_h_px - 79}" stroke="#007A8C" stroke-width="1.2" stroke-dasharray="4 5"/>
  <text x="618" y="{out_h_px - 75}" font-family="Epilogue,sans-serif" font-size="12" font-weight="800" fill="#1E1B18">5MM SAFE</text>
  <rect x="708" y="{out_h_px - 88}" width="20" height="16" fill="#E7FDFF" stroke="#007A8C" stroke-width="1.3"/>
  <text x="736" y="{out_h_px - 75}" font-family="Epilogue,sans-serif" font-size="12" font-weight="800" fill="#1E1B18">FROSTED PET</text>
  <rect x="844" y="{out_h_px - 88}" width="20" height="16" fill="url(#hatchGlue)" stroke="#FF2E9B" stroke-width="1.3"/>
  <text x="872" y="{out_h_px - 75}" font-family="Epilogue,sans-serif" font-size="12" font-weight="800" fill="#1E1B18">GLUE / LOCK SEAM</text>
  <text x="1030" y="{out_h_px - 75}" font-family="Epilogue,sans-serif" font-size="12" font-weight="800" fill="#007A8C">WISH PASTRY • EST. 2026 • GÒ VẤP • wishesvn.store</text>
  {''.join(sw_svg)}
</svg>"""
