import React from "react";

export type PatternId =
  | "filigree"
  | "ribbon"
  | "botanical"
  | "lace"
  | "celestial"
  | "editorial"
  | "none";

export interface PatternOption {
  id: PatternId;
  name: string;
  subtitle: string;
}

export const ORNAMENTAL_PATTERNS: PatternOption[] = [
  { id: "filigree", name: "Uốn Lượn Cổ Điển", subtitle: "Khung viền Art Nouveau" },
  { id: "ribbon", name: "Ruy-Băng Lụa", subtitle: "Nơ lụa uốn lượn mềm mại" },
  { id: "botanical", name: "Vườn Hoa Nét Mảnh", subtitle: "Nhành hoa & dây leo đối xứng" },
  { id: "lace", name: "Ren Sò Hoàng Gia", subtitle: "Viền ren sò cổ điển WISH" },
  { id: "celestial", name: "Chòm Sao Mộng Mơ", subtitle: "Quỹ đạo sao & tia sáng" },
  { id: "editorial", name: "Khung Thiệp Boutique", subtitle: "Viền đôi vát góc tinh tế" },
  { id: "none", name: "Thiệp Trơn Tối Giản", subtitle: "Không hoa văn" },
];

export const PATTERN_COLORS = [
  { id: "ink", name: "Đen Mực", hex: "#1E1B18" },
  { id: "cocoa", name: "Nâu Cacao", hex: "#544013" },
  { id: "pink", name: "Hồng Đậm", hex: "#FF2E9B" },
  { id: "ocean", name: "Xanh Biển", hex: "#0099C6" },
  { id: "gold", name: "Vàng Đồng", hex: "#C59B27" },
  { id: "cream", name: "Trắng Kem", hex: "#FFFFFF" },
];

/**
 * Generates 4-way mirrored corner flourishes around a 400x520 card.
 */
function mirrorFourCorners(cornerMarkup: string): string {
  return `
    <g>${cornerMarkup}</g>
    <g transform="translate(400, 0) scale(-1, 1)">${cornerMarkup}</g>
    <g transform="translate(0, 520) scale(1, -1)">${cornerMarkup}</g>
    <g transform="translate(400, 520) scale(-1, -1)">${cornerMarkup}</g>
  `;
}

/**
 * Generates top & bottom horizontally-symmetric ornaments around x=200 on a 400x520 card.
 */
function mirrorTopBottom(topHalfMarkup: string): string {
  return `
    <g>${topHalfMarkup}</g>
    <g transform="translate(0, 520) scale(1, -1)">${topHalfMarkup}</g>
  `;
}

/**
 * Generates left & right mirrored ornaments along the vertical sides.
 */
function mirrorLeftRight(leftMarkup: string): string {
  return `
    <g>${leftMarkup}</g>
    <g transform="translate(400, 0) scale(-1, 1)">${leftMarkup}</g>
  `;
}

export function getOrnamentalSvgInner(patternId: PatternId, color: string): string {
  if (patternId === "none") return "";

  switch (patternId) {
    case "filigree": {
      const corner = `
        <!-- Ornate Art Nouveau Corner Scroll -->
        <path d="M 22 98 C 22 52, 26 26, 98 22" fill="none" stroke="${color}" stroke-width="1.6" stroke-linecap="round"/>
        <path d="M 28 78 C 30 42, 42 30, 78 28" fill="none" stroke="${color}" stroke-width="1.15" stroke-linecap="round" opacity="0.85"/>
        <!-- Primary inward spiral curl -->
        <path d="M 22 64 C 38 64, 52 54, 52 42 C 52 33, 44 28, 37 31 C 32 33, 31 39, 36 42 C 40 44, 43 40, 41 37" fill="none" stroke="${color}" stroke-width="1.35" stroke-linecap="round"/>
        <!-- Secondary upper scroll -->
        <path d="M 64 22 C 64 38, 54 50, 44 50" fill="none" stroke="${color}" stroke-width="1.15" stroke-linecap="round"/>
        <!-- Delicate leaf-bud flourishes along border -->
        <path d="M 86 22 C 94 14, 108 16, 114 22 C 106 26, 95 25, 86 22 Z" fill="${color}" opacity="0.85"/>
        <path d="M 22 86 C 14 94, 16 108, 22 114 C 26 106, 25 95, 22 86 Z" fill="${color}" opacity="0.85"/>
        <!-- Outer corner teardrop accent -->
        <circle cx="29" cy="29" r="2.2" fill="${color}"/>
        <circle cx="62" cy="36" r="1.4" fill="${color}" opacity="0.8"/>
        <circle cx="36" cy="62" r="1.4" fill="${color}" opacity="0.8"/>
      `;

      const topCrest = `
        <path d="M 134 22 C 154 22, 168 11, 184 13 C 193 14, 198 20, 200 26 C 202 20, 207 14, 216 13 C 232 11, 246 22, 266 22" fill="none" stroke="${color}" stroke-width="1.4" stroke-linecap="round"/>
        <path d="M 158 22 C 170 28, 184 30, 193 22" fill="none" stroke="${color}" stroke-width="1.05" stroke-linecap="round" opacity="0.85"/>
        <path d="M 242 22 C 230 28, 216 30, 207 22" fill="none" stroke="${color}" stroke-width="1.05" stroke-linecap="round" opacity="0.85"/>
        <path d="M 200 10 L 203.5 18 L 211 21 L 203.5 24 L 200 32 L 196.5 24 L 189 21 L 196.5 18 Z" fill="${color}"/>
        <circle cx="146" cy="22" r="1.6" fill="${color}"/>
        <circle cx="254" cy="22" r="1.6" fill="${color}"/>
      `;

      const sideAccent = `
        <path d="M 16 232 C 10 245, 10 255, 18 260 C 10 265, 10 275, 16 288" fill="none" stroke="${color}" stroke-width="1.25" stroke-linecap="round"/>
        <path d="M 18 254 L 23 260 L 18 266 L 13 260 Z" fill="${color}"/>
        <circle cx="16" cy="224" r="1.5" fill="${color}"/>
        <circle cx="16" cy="296" r="1.5" fill="${color}"/>
      `;

      return `
        <rect x="14" y="14" width="372" height="492" rx="22" fill="none" stroke="${color}" stroke-width="1.4" opacity="0.88"/>
        <rect x="22" y="22" width="356" height="476" rx="16" fill="none" stroke="${color}" stroke-width="0.85" opacity="0.5"/>
        ${mirrorFourCorners(corner)}
        ${mirrorTopBottom(topCrest)}
        ${mirrorLeftRight(sideAccent)}
      `;
    }

    case "ribbon": {
      const topGarland = `
        <!-- Sweeping continuous calligraphic silk ribbon arch -->
        <path d="M 32 118 C 20 68, 36 26, 92 24 C 138 22, 166 40, 195 32" fill="none" stroke="${color}" stroke-width="1.7" stroke-linecap="round"/>
        <path d="M 368 118 C 380 68, 364 26, 308 24 C 262 22, 234 40, 205 32" fill="none" stroke="${color}" stroke-width="1.7" stroke-linecap="round"/>
        <!-- Inner parallel silk strand -->
        <path d="M 24 142 C 18 82, 34 32, 96 31 C 142 30, 168 46, 194 35" fill="none" stroke="${color}" stroke-width="0.9" stroke-linecap="round" opacity="0.72"/>
        <path d="M 376 142 C 382 82, 366 32, 304 31 C 258 30, 232 46, 206 35" fill="none" stroke="${color}" stroke-width="0.9" stroke-linecap="round" opacity="0.72"/>
        <!-- Center Calligraphic Satin Bow -->
        <path d="M 196 30 C 178 14, 158 14, 156 26 C 154 38, 176 42, 195 33" fill="none" stroke="${color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M 204 30 C 222 14, 242 14, 244 26 C 246 38, 224 42, 205 33" fill="none" stroke="${color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M 197 34 C 188 46, 178 52, 172 56" fill="none" stroke="${color}" stroke-width="1.35" stroke-linecap="round"/>
        <path d="M 203 34 C 212 46, 222 52, 228 56" fill="none" stroke="${color}" stroke-width="1.35" stroke-linecap="round"/>
        <circle cx="200" cy="31.5" r="3.4" fill="none" stroke="${color}" stroke-width="1.5"/>
        <!-- Corner ribbon loop curls -->
        <path d="M 48 44 C 58 34, 72 38, 68 48 C 65 56, 52 54, 52 46" fill="none" stroke="${color}" stroke-width="1.2" stroke-linecap="round"/>
        <path d="M 352 44 C 342 34, 328 38, 332 48 C 335 56, 348 54, 348 46" fill="none" stroke="${color}" stroke-width="1.2" stroke-linecap="round"/>
      `;

      const sideWave = `
        <path d="M 22 152 C 12 186, 30 222, 20 260 C 10 298, 30 334, 22 368" fill="none" stroke="${color}" stroke-width="1.25" stroke-linecap="round" opacity="0.85"/>
        <circle cx="20" cy="260" r="2.2" fill="${color}"/>
        <circle cx="20" cy="204" r="1.4" fill="${color}" opacity="0.7"/>
        <circle cx="20" cy="316" r="1.4" fill="${color}" opacity="0.7"/>
      `;

      return `
        <rect x="16" y="16" width="368" height="488" rx="24" fill="none" stroke="${color}" stroke-width="1" opacity="0.35"/>
        ${mirrorTopBottom(topGarland)}
        ${mirrorLeftRight(sideWave)}
      `;
    }

    case "botanical": {
      const cornerBlossom = `
        <!-- Corner curling vine -->
        <path d="M 20 128 C 20 68, 28 28, 128 20" fill="none" stroke="${color}" stroke-width="1.35" stroke-linecap="round"/>
        <!-- 5-petal fine-line corner blossom at (34, 34) -->
        <g transform="translate(35, 35)">
          <path d="M 0 -4 C 4 -12, -4 -12, 0 -4 Z" fill="none" stroke="${color}" stroke-width="1.2"/>
          <path d="M 0 -4 C 4 -12, -4 -12, 0 -4 Z" transform="rotate(72)" fill="none" stroke="${color}" stroke-width="1.2"/>
          <path d="M 0 -4 C 4 -12, -4 -12, 0 -4 Z" transform="rotate(144)" fill="none" stroke="${color}" stroke-width="1.2"/>
          <path d="M 0 -4 C 4 -12, -4 -12, 0 -4 Z" transform="rotate(216)" fill="none" stroke="${color}" stroke-width="1.2"/>
          <path d="M 0 -4 C 4 -12, -4 -12, 0 -4 Z" transform="rotate(288)" fill="none" stroke="${color}" stroke-width="1.2"/>
          <circle cx="0" cy="0" r="2.2" fill="${color}"/>
        </g>
        <!-- Leaves along top & side vine -->
        <path d="M 56 26 C 62 15, 75 15, 78 22 C 70 27, 62 28, 56 26 Z" fill="none" stroke="${color}" stroke-width="1.15"/>
        <path d="M 88 22 C 95 29, 108 29, 112 22 C 103 18, 95 19, 88 22 Z" fill="${color}" opacity="0.75"/>
        <path d="M 26 56 C 15 62, 15 75, 22 78 C 27 70, 28 62, 26 56 Z" fill="none" stroke="${color}" stroke-width="1.15"/>
        <path d="M 22 88 C 29 95, 29 108, 22 112 C 18 103, 19 95, 22 88 Z" fill="${color}" opacity="0.75"/>
        <!-- Delicate spiral tendril -->
        <path d="M 48 44 C 58 46, 62 56, 54 60 C 48 63, 45 56, 50 53" fill="none" stroke="${color}" stroke-width="1" stroke-linecap="round"/>
      `;

      const sideVine = `
        <path d="M 20 134 C 14 176, 26 218, 20 260 C 14 302, 26 344, 20 386" fill="none" stroke="${color}" stroke-width="1.15" stroke-linecap="round"/>
        <path d="M 20 182 C 30 176, 36 184, 30 191 C 25 194, 21 188, 20 182 Z" fill="none" stroke="${color}" stroke-width="1.1"/>
        <path d="M 20 216 C 10 210, 8 220, 14 226 C 18 228, 20 222, 20 216 Z" fill="${color}" opacity="0.7"/>
        <path d="M 20 304 C 10 298, 8 308, 14 314 C 18 316, 20 310, 20 304 Z" fill="${color}" opacity="0.7"/>
        <path d="M 20 338 C 30 332, 36 340, 30 347 C 25 350, 21 344, 20 338 Z" fill="none" stroke="${color}" stroke-width="1.1"/>
        <!-- Mid-side mini blossom -->
        <g transform="translate(20, 260)">
          <circle cx="0" cy="-4.5" r="2.2" fill="none" stroke="${color}" stroke-width="1"/>
          <circle cx="4.3" cy="-1.4" r="2.2" fill="none" stroke="${color}" stroke-width="1"/>
          <circle cx="2.7" cy="3.6" r="2.2" fill="none" stroke="${color}" stroke-width="1"/>
          <circle cx="-2.7" cy="3.6" r="2.2" fill="none" stroke="${color}" stroke-width="1"/>
          <circle cx="-4.3" cy="-1.4" r="2.2" fill="none" stroke="${color}" stroke-width="1"/>
          <circle cx="0" cy="0" r="1.6" fill="${color}"/>
        </g>
      `;

      const topSprig = `
        <path d="M 142 20 C 166 20, 180 14, 196 20" fill="none" stroke="${color}" stroke-width="1.2" stroke-linecap="round"/>
        <path d="M 258 20 C 234 20, 220 14, 204 20" fill="none" stroke="${color}" stroke-width="1.2" stroke-linecap="round"/>
        <path d="M 164 18 C 168 10, 178 10, 180 17 Z" fill="none" stroke="${color}" stroke-width="1"/>
        <path d="M 236 18 C 232 10, 222 10, 220 17 Z" fill="none" stroke="${color}" stroke-width="1"/>
        <circle cx="200" cy="20" r="3" fill="${color}"/>
        <circle cx="192" cy="14" r="1.3" fill="${color}" opacity="0.8"/>
        <circle cx="208" cy="14" r="1.3" fill="${color}" opacity="0.8"/>
      `;

      return `
        <rect x="16" y="16" width="368" height="488" rx="20" fill="none" stroke="${color}" stroke-width="0.9" opacity="0.4"/>
        ${mirrorFourCorners(cornerBlossom)}
        ${mirrorLeftRight(sideVine)}
        ${mirrorTopBottom(topSprig)}
      `;
    }

    case "lace": {
      // Exact symmetric scalloped lace border on 400x520:
      // Horizontal scallops span x = 44..356 (312px = 13 * 24px -> symmetric 44px margins)
      // Vertical scallops span y = 44..476 (432px = 18 * 24px -> symmetric 44px margins)
      let topScallops = "M 44 22 ";
      let bottomScallops = "M 44 498 ";
      let eyeletDots = "";
      for (let i = 0; i < 13; i++) {
        const x = 44 + i * 24;
        topScallops += `Q ${x + 12} 36 ${x + 24} 22 `;
        bottomScallops += `Q ${x + 12} 484 ${x + 24} 498 `;
        eyeletDots += `<circle cx="${x + 12}" cy="26.5" r="1.4" fill="${color}" opacity="0.85"/>`;
        eyeletDots += `<circle cx="${x + 12}" cy="493.5" r="1.4" fill="${color}" opacity="0.85"/>`;
      }

      let leftScallops = "M 22 44 ";
      let rightScallops = "M 378 44 ";
      for (let i = 0; i < 18; i++) {
        const y = 44 + i * 24;
        leftScallops += `Q 36 ${y + 12} 22 ${y + 24} `;
        rightScallops += `Q 364 ${y + 12} 378 ${y + 24} `;
        eyeletDots += `<circle cx="26.5" cy="${y + 12}" r="1.4" fill="${color}" opacity="0.85"/>`;
        eyeletDots += `<circle cx="373.5" cy="${y + 12}" r="1.4" fill="${color}" opacity="0.85"/>`;
      }

      const cornerLace = `
        <!-- Smooth baroque corner arc connecting (22,44) to (44,22) -->
        <path d="M 22 44 C 22 28, 28 22, 44 22" fill="none" stroke="${color}" stroke-width="1.5" stroke-linecap="round"/>
        <path d="M 28 52 C 30 34, 34 30, 52 28" fill="none" stroke="${color}" stroke-width="1" stroke-linecap="round" opacity="0.65"/>
        <circle cx="31" cy="31" r="2.2" fill="${color}"/>
        <circle cx="44" cy="44" r="1.4" fill="${color}" opacity="0.75"/>
      `;

      return `
        <rect x="14" y="14" width="372" height="492" rx="22" fill="none" stroke="${color}" stroke-width="1.3" opacity="0.85"/>
        <rect x="34" y="34" width="332" height="452" rx="14" fill="none" stroke="${color}" stroke-width="0.95" stroke-dasharray="2.5 4" opacity="0.55"/>
        <path d="${topScallops}" fill="none" stroke="${color}" stroke-width="1.45" stroke-linecap="round"/>
        <path d="${bottomScallops}" fill="none" stroke="${color}" stroke-width="1.45" stroke-linecap="round"/>
        <path d="${leftScallops}" fill="none" stroke="${color}" stroke-width="1.45" stroke-linecap="round"/>
        <path d="${rightScallops}" fill="none" stroke="${color}" stroke-width="1.45" stroke-linecap="round"/>
        ${eyeletDots}
        ${mirrorFourCorners(cornerLace)}
      `;
    }

    case "celestial": {
      const cornerStars = `
        <!-- Double orbital corner arcs -->
        <path d="M 18 76 A 58 58 0 0 0 76 18" fill="none" stroke="${color}" stroke-width="1.25" opacity="0.85"/>
        <path d="M 18 94 A 76 76 0 0 0 94 18" fill="none" stroke="${color}" stroke-width="0.95" stroke-dasharray="2 4" opacity="0.75"/>
        <!-- Corner 4-point starburst -->
        <path d="M 36 22 L 38.6 33.4 L 50 36 L 38.6 38.6 L 36 50 L 33.4 38.6 L 22 36 L 33.4 33.4 Z" fill="${color}"/>
        <circle cx="62" cy="26" r="1.6" fill="${color}"/>
        <circle cx="26" cy="62" r="1.6" fill="${color}"/>
        <path d="M 60 54 L 61.2 58.8 L 66 60 L 61.2 61.2 L 60 66 L 58.8 61.2 L 54 60 L 58.8 58.8 Z" fill="${color}" opacity="0.85"/>
      `;

      const topConstellation = `
        <path d="M 118 26 Q 200 10 282 26" fill="none" stroke="${color}" stroke-width="1" stroke-dasharray="2 3.5" opacity="0.75"/>
        <!-- Center 8-point starburst -->
        <path d="M 200 10 L 202.4 20.6 L 213 23 L 202.4 25.4 L 200 36 L 197.6 25.4 L 187 23 L 197.6 20.6 Z" fill="${color}"/>
        <path d="M 193 16 L 207 30 M 207 16 L 193 30" stroke="${color}" stroke-width="1.05" stroke-linecap="round"/>
        <!-- Flanking crescent & mini stars -->
        <path d="M 164 18 A 6 6 0 1 0 164 28 A 4.5 4.5 0 1 1 164 18 Z" fill="${color}" opacity="0.85"/>
        <path d="M 236 18 A 6 6 0 1 1 236 28 A 4.5 4.5 0 1 0 236 18 Z" fill="${color}" opacity="0.85"/>
        <circle cx="136" cy="24" r="1.6" fill="${color}"/>
        <circle cx="264" cy="24" r="1.6" fill="${color}"/>
      `;

      const sideOrbit = `
        <path d="M 22 170 Q 10 260 22 350" fill="none" stroke="${color}" stroke-width="1" stroke-dasharray="2.5 4" opacity="0.7"/>
        <path d="M 17 252 L 19 258 L 25 260 L 19 262 L 17 268 L 15 262 L 9 260 L 15 258 Z" fill="${color}"/>
        <circle cx="17" cy="216" r="1.5" fill="${color}" opacity="0.8"/>
        <circle cx="17" cy="304" r="1.5" fill="${color}" opacity="0.8"/>
      `;

      return `
        <rect x="16" y="16" width="368" height="488" rx="22" fill="none" stroke="${color}" stroke-width="1.25" opacity="0.7"/>
        ${mirrorFourCorners(cornerStars)}
        ${mirrorTopBottom(topConstellation)}
        ${mirrorLeftRight(sideOrbit)}
      `;
    }

    case "editorial": {
      // Notched concave corners boutique invitation frame
      const cornerDetail = `
        <circle cx="28" cy="28" r="2.2" fill="${color}"/>
        <path d="M 38 24 L 44 30 L 38 36 L 32 30 Z" fill="none" stroke="${color}" stroke-width="1.15"/>
        <path d="M 48 22 C 58 22, 64 30, 56 36 C 50 40, 44 36, 48 31" fill="none" stroke="${color}" stroke-width="1.1" stroke-linecap="round"/>
      `;

      const topFlourish = `
        <path d="M 138 30 C 160 30, 174 16, 194 24" fill="none" stroke="${color}" stroke-width="1.35" stroke-linecap="round"/>
        <path d="M 262 30 C 240 30, 226 16, 206 24" fill="none" stroke="${color}" stroke-width="1.35" stroke-linecap="round"/>
        <path d="M 172 30 C 182 36, 192 34, 196 28" fill="none" stroke="${color}" stroke-width="1" stroke-linecap="round" opacity="0.85"/>
        <path d="M 228 30 C 218 36, 208 34, 204 28" fill="none" stroke="${color}" stroke-width="1" stroke-linecap="round" opacity="0.85"/>
        <path d="M 200 16 L 203.2 22.8 L 210 26 L 203.2 29.2 L 200 36 L 196.8 29.2 L 190 26 L 196.8 22.8 Z" fill="${color}"/>
      `;

      return `
        <!-- Outer concave notched boutique border -->
        <path d="M 40 14 L 360 14 A 26 26 0 0 0 386 40 L 386 480 A 26 26 0 0 0 360 506 L 40 506 A 26 26 0 0 0 14 480 L 14 40 A 26 26 0 0 0 40 14 Z" fill="none" stroke="${color}" stroke-width="1.6"/>
        <!-- Inner parallel notched hairline -->
        <path d="M 46 22 L 354 22 A 24 24 0 0 0 378 46 L 378 474 A 24 24 0 0 0 354 498 L 46 498 A 24 24 0 0 0 22 474 L 22 46 A 24 24 0 0 0 46 22 Z" fill="none" stroke="${color}" stroke-width="0.9" opacity="0.72"/>
        ${mirrorFourCorners(cornerDetail)}
        ${mirrorTopBottom(topFlourish)}
      `;
    }
  }
}

export function getOrnamentalSvgDataUrl(patternId: PatternId, color: string): string | null {
  if (patternId === "none") return null;
  const inner = getOrnamentalSvgInner(patternId, color);
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 520" width="840" height="1092">${inner}</svg>`;
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}

interface OrnamentalCardPatternProps {
  patternId: PatternId;
  color: string;
  className?: string;
}

export function OrnamentalCardPattern({
  patternId,
  color,
  className = "",
}: OrnamentalCardPatternProps) {
  if (patternId === "none") return null;
  const markup = getOrnamentalSvgInner(patternId, color);
  return (
    <svg
      viewBox="0 0 400 520"
      className={`w-full h-full pointer-events-none select-none ${className}`}
      aria-hidden="true"
      dangerouslySetInnerHTML={{ __html: markup }}
    />
  );
}
