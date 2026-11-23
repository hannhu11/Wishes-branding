"use client";
import React, { useId } from "react";

interface PinkLaceScallopProps {
  /**
   * "white-top": Top is solid white (#FFFFFF), bottom scallops hang down over transparent/pink stripe area.
   * "white-bottom": Bottom is solid white (#FFFFFF), scallops rise up into transparent/pink stripe area.
   * "pink-bottom": Bottom is filled with Wishes Pink (#FF2E9B), top is transparent (sits at bottom of white canvas leading into footer).
   */
  variant?: "white-top" | "white-bottom" | "pink-bottom";
  fillColor?: string;
  laceStrokeColor?: string;
  className?: string;
}

/**
 * Signature Pink Scalloped Lace Border (Ren Màu Hồng)
 * Replicates the Figma reference template (node-id=1-4) cleanly in crisp vector SVG.
 */
export function PinkLaceScallop({
  variant = "white-top",
  fillColor,
  laceStrokeColor = "#FE82DE",
  className = "",
}: PinkLaceScallopProps) {
  const uid = useId().replace(/:/g, "");
  const patternId = `lace-scallop-${uid}`;

  const resolvedFill =
    fillColor ||
    (variant === "pink-bottom" ? "#FF2E9B" : "#FFFFFF");

  if (variant === "white-top") {
    return (
      <div
        className={`w-full h-6 overflow-hidden pointer-events-none select-none ${className}`}
        aria-hidden="true"
      >
        <svg className="w-full h-full" preserveAspectRatio="none">
          <defs>
            <pattern
              id={patternId}
              width="36"
              height="24"
              patternUnits="userSpaceOnUse"
            >
              <path
                d="M0 0 H36 V10 C31 10 27 21 18 21 C9 21 5 10 0 10 Z"
                fill={resolvedFill}
              />
              <path
                d="M0 10 C5 10 9 21 18 21 C27 21 31 10 36 10"
                fill="none"
                stroke={laceStrokeColor}
                strokeWidth="1.6"
                strokeDasharray="2.5 2.5"
              />
              <circle cx="18" cy="14.5" r="1.4" fill={laceStrokeColor} opacity="0.65" />
            </pattern>
          </defs>
          <rect width="100%" height="24" fill={`url(#${patternId})`} />
        </svg>
      </div>
    );
  }

  return (
    <div
      className={`w-full h-6 overflow-hidden pointer-events-none select-none ${className}`}
      aria-hidden="true"
    >
      <svg className="w-full h-full" preserveAspectRatio="none">
        <defs>
          <pattern
            id={patternId}
            width="36"
            height="24"
            patternUnits="userSpaceOnUse"
          >
            <path
              d="M0 24 H36 V14 C31 14 27 3 18 3 C9 3 5 14 0 14 Z"
              fill={resolvedFill}
            />
            <path
              d="M0 14 C5 14 9 3 18 3 C27 3 31 14 36 14"
              fill="none"
              stroke={laceStrokeColor}
              strokeWidth="1.6"
              strokeDasharray="2.5 2.5"
            />
            <circle cx="18" cy="11" r="1.4" fill={variant === "pink-bottom" ? "#FFFFFF" : laceStrokeColor} opacity="0.7" />
          </pattern>
        </defs>
        <rect width="100%" height="24" fill={`url(#${patternId})`} />
      </svg>
    </div>
  );
}

/**
 * Scalloped Circular Sticker Price Tag (Figma template node-id=1-4)
 */
export function ScallopedPriceBadge({
  priceText,
  subText = "VNĐ",
  tone = "pink",
  className = "",
}: {
  priceText: string;
  subText?: string;
  tone?: "pink" | "cyan";
  className?: string;
}) {
  const bg = tone === "cyan" ? "#00E5FF" : "#FF2E9B";
  const textInk = tone === "cyan" ? "#1E1B18" : "#FFFFFF";
  const ringStroke = tone === "cyan" ? "#1E1B18" : "#FFFFFF";

  // Generate 14-lobe scalloped circular badge path around center (40,40), R_outer=37, R_inner=32
  const lobes = 14;
  let d = "";
  for (let i = 0; i < lobes; i++) {
    const a1 = (i / lobes) * Math.PI * 2;
    const am = ((i + 0.5) / lobes) * Math.PI * 2;
    const a2 = ((i + 1) / lobes) * Math.PI * 2;
    const x1 = 40 + Math.cos(a1) * 32.5;
    const y1 = 40 + Math.sin(a1) * 32.5;
    const cx = 40 + Math.cos(am) * 39;
    const cy = 40 + Math.sin(am) * 39;
    const x2 = 40 + Math.cos(a2) * 32.5;
    const y2 = 40 + Math.sin(a2) * 32.5;
    if (i === 0) d += `M ${x1.toFixed(1)} ${y1.toFixed(1)} `;
    d += `Q ${cx.toFixed(1)} ${cy.toFixed(1)} ${x2.toFixed(1)} ${y2.toFixed(1)} `;
  }
  d += "Z";

  return (
    <div
      className={`relative inline-flex items-center justify-center w-[74px] h-[74px] select-none drop-shadow-[0_6px_12px_rgba(255,46,155,0.25)] ${className}`}
    >
      <svg viewBox="0 0 80 80" className="w-full h-full">
        <path d={d} fill={bg} />
        <circle
          cx="40"
          cy="40"
          r="29"
          fill="none"
          stroke={ringStroke}
          strokeWidth="1.2"
          strokeDasharray="2.5 2.5"
          opacity="0.85"
        />
      </svg>
      <div
        className="absolute inset-0 flex flex-col items-center justify-center leading-none text-center px-1"
        style={{ color: textInk }}
      >
        <span className="text-[11px] font-black tracking-tight">{priceText}</span>
        <span className="text-[8.5px] font-bold opacity-90 mt-0.5">{subText}</span>
      </div>
    </div>
  );
}
