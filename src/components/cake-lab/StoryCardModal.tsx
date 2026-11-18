"use client";

import React, { useState, useRef, useEffect } from "react";
import NextImage from "next/image";
import {
  X,
  Download,
  Copy,
  Check,
  Camera,
  Layers,
  Award,
  RefreshCw,
} from "lucide-react";
import { CapturedAngles } from "./Cake3DScene";
import { CakeShape } from "./types";

interface StoryCardModalProps {
  isOpen: boolean;
  onClose: () => void;
  capturedPhotos: CapturedAngles | null;
  onRefreshCapture: () => Promise<CapturedAngles | null>;
  cakeDetails: {
    shape: CakeShape;
    size: number;
    dailyPortion?: 1 | 3 | 6;
    isDaily?: boolean;
    spongeName: string;
    geleeName: string;
    mousseName: string;
    frostingColor: string;
    currentPantone: string;
    pipingName: string;
    customerName: string;
    wishText: string;
    price: string;
    activePresetTitle?: string;
  };
}

const SHAPE_NAMES: Record<CakeShape, string> = {
  round: "Tròn Cổ Điển (Classic Round)",
  heart: "Trái Tim Wonky (Sweetcore Heart)",
  rectangle: "Chữ Nhật Baroque (Baroque Rectangle)",
  "two-tier": "2 Tầng Cung Đình (Royal 2-Tier)",
  "cat-y2k": "Mèo Ngầu Y2K (Cool Cat)",
  "puppy-bow": "Cún Tai Cụp Nơ (Puppy Bow)",
  "bunny-bow": "Thỏ Harajuku (Bunny Bow)",
  "bear-face": "Gấu Bento Hàn (Bear Face)",
  "cookie-bear": "Bánh Quy Gấu (Artisanal Bear)",
  "croissant-bow": "Croissant Thắt Nơ (Bow Croissant)",
  "cinnamon-roll": "Quế Cuộn Cốm Sao (Cinnamon Roll)",
  "egg-tart": "Tart Trứng Custard (Egg Tart)",
  cookie: "Bánh Quy Bơ (Butter Cookie)",
  croissant: "Bánh Sừng Bò (French Croissant)",
};

export default function StoryCardModal({
  isOpen,
  onClose,
  capturedPhotos,
  onRefreshCapture,
  cakeDetails,
}: StoryCardModalProps) {
  const [selectedAngle, setSelectedAngle] = useState<"iso" | "topDown" | "front">("iso");
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);
  const [copied, setCopied] = useState<boolean>(false);
  const cardPreviewRef = useRef<HTMLDivElement>(null);

  if (!isOpen) return null;

  const currentImage =
    capturedPhotos?.[selectedAngle] ||
    capturedPhotos?.iso ||
    capturedPhotos?.front ||
    null;

  const shapeTitle = SHAPE_NAMES[cakeDetails.shape] || cakeDetails.shape;
  const isDailyPastry =
    cakeDetails.isDaily ??
    (cakeDetails.shape === "cookie" ||
      cakeDetails.shape === "cookie-bear" ||
      cakeDetails.shape === "croissant" ||
      cakeDetails.shape === "croissant-bow" ||
      cakeDetails.shape === "cinnamon-roll" ||
      cakeDetails.shape === "egg-tart");
  const specBadgeText = isDailyPastry
    ? cakeDetails.dailyPortion && cakeDetails.dailyPortion > 1
      ? `Set ${cakeDetails.dailyPortion} Cái`
      : "Daily Baked"
    : `${cakeDetails.size}cm`;
  const dedicatee = cakeDetails.customerName.trim() || "Bồ Công Anh";
  const wishMessage = cakeDetails.wishText.trim() || "Make a wish, take a bite.";

  const handleRefresh = async () => {
    setIsRefreshing(true);
    try {
      await onRefreshCapture();
    } finally {
      setIsRefreshing(false);
    }
  };

  /**
   * Generates a 1080x1920 high-res Instagram Story PNG using an offscreen canvas.
   */
  const generateHighResCanvas = async (): Promise<HTMLCanvasElement> => {
    const canvas = document.createElement("canvas");
    canvas.width = 1080;
    canvas.height = 1920;
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("Canvas context not available");

    // Ensure Next.js Google Fonts (with full Vietnamese diacritics) are loaded before Canvas draw
    let serifFont = "'Playfair Display', Georgia, serif";
    let sansFont = "'Plus Jakarta Sans', 'Montserrat', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif";
    let displayFont = "'Montserrat', 'Plus Jakarta Sans', -apple-system, sans-serif";

    if (typeof document !== "undefined") {
      try {
        await document.fonts.ready;
        const rootStyle = getComputedStyle(document.documentElement);
        const bodyFont = getComputedStyle(document.body).fontFamily;
        const cssSerif = rootStyle.getPropertyValue("--font-serif").trim();
        const cssSans = rootStyle.getPropertyValue("--font-sans").trim();
        const cssDisplay = rootStyle.getPropertyValue("--font-display").trim();

        if (cssSerif) serifFont = `${cssSerif}, Georgia, serif`;
        if (cssSans) sansFont = `${cssSans}, ${bodyFont || "sans-serif"}`;
        else if (bodyFont) sansFont = bodyFont;
        if (cssDisplay) displayFont = `${cssDisplay}, ${sansFont}`;

        await Promise.allSettled([
          document.fonts.load(`700 36px ${serifFont}`, "Tròn Cổ Điển"),
          document.fonts.load(`italic 700 28px ${serifFont}`, `Thân tặng ${dedicatee}`),
          document.fonts.load(`italic 500 32px ${serifFont}`, wishMessage),
          document.fonts.load(`700 24px ${displayFont}`, "28 Thảo Điền, TP. Thủ Đức"),
          document.fonts.load(`500 20px ${sansFont}`, "Cốt Mứt Kem"),
        ]);
      } catch {
        // Fallback to defaults if FontFaceSet loading fails
      }
    }

    // 1. Background Gradient (Luxury Sweetcore: Cream -> Soft Rose -> Sky Mist)
    const bgGrad = ctx.createLinearGradient(0, 0, 1080, 1920);
    bgGrad.addColorStop(0, "#FFFDF9");
    bgGrad.addColorStop(0.35, "#FFEBF0");
    bgGrad.addColorStop(0.7, "#F4F0FF");
    bgGrad.addColorStop(1, "#E8F4F8");
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, 1080, 1920);

    // Decorative Gingham Pattern Subtle Accents at Top and Bottom
    ctx.fillStyle = "rgba(255, 174, 201, 0.12)";
    for (let x = 0; x < 1080; x += 36) {
      for (let y = 0; y < 1920; y += 36) {
        if ((Math.floor(x / 36) + Math.floor(y / 36)) % 2 === 0) {
          ctx.fillRect(x, y, 36, 36);
        }
      }
    }

    // 2. Decorative Double Outer Border
    ctx.strokeStyle = "#544013";
    ctx.lineWidth = 3;
    ctx.strokeRect(40, 40, 1000, 1840);

    ctx.strokeStyle = "#FAF076";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(52, 52, 976, 1816);

    // Corner Ornaments
    const drawCorner = (cx: number, cy: number, _rot: number) => {
      ctx.save();
      const spikes = 5;
      const outerRadius = 11;
      const innerRadius = 4.8;
      let rot = (Math.PI / 2) * 3;
      let x = cx;
      let y = cy;
      const step = Math.PI / spikes;
      ctx.beginPath();
      ctx.moveTo(cx, cy - outerRadius);
      for (let i = 0; i < spikes; i++) {
        x = cx + Math.cos(rot) * outerRadius;
        y = cy + Math.sin(rot) * outerRadius;
        ctx.lineTo(x, y);
        rot += step;
        x = cx + Math.cos(rot) * innerRadius;
        y = cy + Math.sin(rot) * innerRadius;
        ctx.lineTo(x, y);
        rot += step;
      }
      ctx.lineTo(cx, cy - outerRadius);
      ctx.closePath();
      ctx.fillStyle = "#FAF076";
      ctx.fill();
      ctx.strokeStyle = "#B88E00";
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.restore();
    };
    drawCorner(52, 52, 0);
    drawCorner(1028, 52, 0);
    drawCorner(52, 1868, 0);
    drawCorner(1028, 1868, 0);

    // 3. Header: Brand Typography & Official Logo from LOGOGUILINE.ai
    try {
      await new Promise<void>((resolve) => {
        const logoImg = new Image();
        logoImg.crossOrigin = "anonymous";
        logoImg.onload = () => {
          // Logo width 360, height ~130, centered at 540
          ctx.drawImage(logoImg, 540 - 180, 85, 360, 130);
          resolve();
        };
        logoImg.onerror = () => resolve();
        logoImg.src = "/brand/logo-magenta.png?v=2";
      });
    } catch {
      ctx.textAlign = "center";
      ctx.fillStyle = "#544013";
      ctx.font = `italic 700 68px ${serifFont}`;
      ctx.fillText("Wishes Boutique", 540, 160);
    }

    ctx.textAlign = "center";
    ctx.fillStyle = "#ED3995";
    ctx.font = `700 20px ${displayFont}`;
    ctx.letterSpacing = "6px";
    ctx.fillText("HAUTE PÂTISSERIE • 3D DIGITAL TWIN", 540, 240);
    ctx.letterSpacing = "0px";

    // Subtle divider
    ctx.strokeStyle = "rgba(84, 64, 19, 0.2)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(340, 270);
    ctx.lineTo(740, 270);
    ctx.stroke();

    // 4. Center 3D Cake Image Frame
    const frameX = 140;
    const frameY = 320;
    const frameW = 800;
    const frameH = 720;

    // Soft glow shadow behind cake pedestal
    const pedestalGlow = ctx.createRadialGradient(540, 800, 50, 540, 800, 420);
    pedestalGlow.addColorStop(0, "rgba(237, 57, 149, 0.35)");
    pedestalGlow.addColorStop(0.6, "rgba(94, 202, 231, 0.2)");
    pedestalGlow.addColorStop(1, "rgba(255, 255, 255, 0)");
    ctx.fillStyle = pedestalGlow;
    ctx.fillRect(40, 300, 1000, 760);

    // Circular/Pill Frosted Glass Pedestal
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(540, 940, 360, 80, 0, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(84, 64, 19, 0.12)";
    ctx.fill();
    ctx.restore();

    // Draw the 3D snapshot
    if (currentImage) {
      await new Promise<void>((resolve) => {
        const img = new Image();
        img.crossOrigin = "anonymous";
        img.onload = () => {
          ctx.drawImage(img, frameX, frameY, frameW, frameH);
          resolve();
        };
        img.onerror = () => resolve();
        img.src = currentImage;
      });
    }

    // 5. Cake Specification Badge
    ctx.fillStyle = "#544013";
    ctx.font = `700 36px ${displayFont}`;
    ctx.fillText(`${shapeTitle} • ${specBadgeText}`, 540, 1100);

    // Pantone Swatch Pill (or Daily Baked Artisan Pill)
    const swatchW = isDailyPastry ? 440 : 340;
    const swatchH = 48;
    const swatchX = 540 - swatchW / 2;
    const swatchY = 1130;

    ctx.fillStyle = "rgba(255, 255, 255, 0.85)";
    ctx.beginPath();
    ctx.roundRect(swatchX, swatchY, swatchW, swatchH, 24);
    ctx.fill();
    ctx.strokeStyle = "rgba(84, 64, 19, 0.15)";
    ctx.lineWidth = 1;
    ctx.stroke();

    // Color dot
    ctx.fillStyle = isDailyPastry ? "#F3C677" : cakeDetails.frostingColor;
    ctx.beginPath();
    ctx.arc(swatchX + 28, swatchY + 24, 12, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#FFFFFF";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = "#544013";
    ctx.font = `700 18px ${sansFont}`;
    ctx.textAlign = "left";
    ctx.fillText(
      isDailyPastry
        ? "Bơ Pháp Échiré AOP • Nướng Tươi Mỗi Sáng"
        : `${cakeDetails.currentPantone} (${cakeDetails.frostingColor.toUpperCase()})`,
      swatchX + 52,
      swatchY + 30
    );

    // 6. Recipe Composition Pills
    ctx.textAlign = "center";
    ctx.font = `500 20px ${sansFont}`;
    ctx.fillStyle = "rgba(84, 64, 19, 0.85)";
    if (isDailyPastry) {
      ctx.fillText(
        "Công thức nướng thủ công tại Thảo Điền • Không chất bảo quản",
        540,
        1225
      );
      ctx.fillText(
        "Thưởng thức trọn vị giòn thơm trong ngày",
        540,
        1260
      );
    } else {
      ctx.fillText(
        `Cốt: ${cakeDetails.spongeName}  •  Nhân: ${cakeDetails.geleeName}`,
        540,
        1225
      );
      ctx.fillText(
        `Mousse: ${cakeDetails.mousseName}  •  Kem: ${cakeDetails.pipingName}`,
        540,
        1260
      );
    }

    // 7. Dedication & Wish Calligraphy
    const dedBoxY = 1310;
    ctx.fillStyle = "rgba(255, 255, 255, 0.75)";
    ctx.beginPath();
    ctx.roundRect(140, dedBoxY, 800, 220, 24);
    ctx.fill();
    ctx.strokeStyle = "rgba(237, 57, 149, 0.4)";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = "#ED3995";
    ctx.font = `italic 700 28px ${serifFont}`;
    ctx.fillText(`Thân tặng ${dedicatee}`, 540, dedBoxY + 55);

    ctx.fillStyle = "#544013";
    ctx.font = `italic 500 32px ${serifFont}`;
    // Word wrap wish message if long
    const words = `“ ${wishMessage} ”`.split(" ");
    let line = "";
    let lineY = dedBoxY + 115;
    for (let n = 0; n < words.length; n++) {
      const testLine = line + words[n] + " ";
      const metrics = ctx.measureText(testLine);
      if (metrics.width > 720 && n > 0) {
        ctx.fillText(line.trim(), 540, lineY);
        line = words[n] + " ";
        lineY += 42;
      } else {
        line = testLine;
      }
    }
    ctx.fillText(line.trim(), 540, lineY);

    // 8. Seal & Bottom Graduation Credits
    ctx.fillStyle = "#544013";
    ctx.font = `700 16px ${displayFont}`;
    ctx.letterSpacing = "2px";
    ctx.fillText("CERTIFIED ARTISANAL DIGITAL CONFECTIONERY • 100% HANDCRAFTED", 540, 1610);
    ctx.letterSpacing = "0px";

    // Bottom Gold/Rose Bar
    const gradBar = ctx.createLinearGradient(140, 0, 940, 0);
    gradBar.addColorStop(0, "rgba(237, 57, 149, 0)");
    gradBar.addColorStop(0.5, "rgba(250, 240, 118, 0.9)");
    gradBar.addColorStop(1, "rgba(237, 57, 149, 0)");
    ctx.fillStyle = gradBar;
    ctx.fillRect(140, 1635, 800, 2);

    // Author Credits (WISHES BOUTIQUE PASTRY)
    ctx.fillStyle = "#ED3995";
    ctx.font = `700 24px ${displayFont}`;
    ctx.fillText("WISHES HAUTE PÂTISSERIE • SÀI GÒN", 540, 1680);

    ctx.fillStyle = "#544013";
    ctx.font = `700 24px ${displayFont}`;
    ctx.fillText("28 Thảo Điền, TP. Thủ Đức • Hotline 1900 6868", 540, 1720);

    ctx.fillStyle = "rgba(84, 64, 19, 0.65)";
    ctx.font = `500 18px ${sansFont}`;
    ctx.fillText("WSH-2026 • WISHES 3D • wishesvn.store", 540, 1760);

    return canvas;
  };

  const canvasToPngBlob = (canvas: HTMLCanvasElement): Promise<Blob | null> =>
    new Promise((resolve) => canvas.toBlob((blob) => resolve(blob), "image/png"));

  const triggerPngDownload = (blob: Blob) => {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `wishes-story-${cakeDetails.shape}-${Date.now().toString().slice(-4)}.png`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const handleDownload = async () => {
    setIsExporting(true);
    try {
      const canvas = await generateHighResCanvas();
      const blob = await canvasToPngBlob(canvas);
      if (!blob) throw new Error("Failed to encode PNG");
      triggerPngDownload(blob);
    } catch (err) {
      console.error("Export failed:", err);
      alert("Không thể xuất ảnh, vui lòng thử lại!");
    } finally {
      setIsExporting(false);
    }
  };

  const handleCopy = async () => {
    setIsExporting(true);
    try {
      const canvas = await generateHighResCanvas();
      const blob = await canvasToPngBlob(canvas);
      if (!blob) throw new Error("Failed to encode PNG");
      if (navigator.clipboard && window.ClipboardItem) {
        try {
          await navigator.clipboard.write([
            new ClipboardItem({ "image/png": blob }),
          ]);
          setCopied(true);
          setTimeout(() => setCopied(false), 2500);
          return;
        } catch (clipErr) {
          console.warn("Clipboard write rejected, falling back to download:", clipErr);
        }
      }
      triggerPngDownload(blob);
    } catch (err) {
      console.warn("Clipboard copy failed, falling back to download:", err);
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-md flex items-center justify-center p-3 sm:p-4 overflow-y-auto animate-fade-in">
      <div className="relative w-full max-w-md rounded-[32px] bg-gradient-to-b from-[#FFFDF9] via-white to-wishes-pink/20 p-5 sm:p-6 border-4 border-white shadow-2xl flex flex-col items-center my-auto">
        {/* Close Button */}
        <button
          onClick={onClose}
          className="absolute top-4 right-4 w-9 h-9 rounded-full bg-white/80 hover:bg-white text-wishes-chocolate/70 hover:text-wishes-chocolate flex items-center justify-center border border-wishes-chocolate/10 shadow-sm transition"
          aria-label="Đóng"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Modal Header Tag */}
        <div className="flex items-center gap-2 mb-3">
          <span className="text-[10px] uppercase font-bold tracking-widest text-wishes-cherry bg-wishes-pink/30 px-3 py-1 rounded-full flex items-center gap-1.5 border border-wishes-pink/40">
            <Camera className="w-3 h-3 text-wishes-cherry" />
            Instagram Story Card • 9:16
          </span>
          <button
            onClick={handleRefresh}
            disabled={isRefreshing}
            className="text-[10px] text-wishes-chocolate/70 hover:text-wishes-cherry flex items-center gap-1 bg-white px-2.5 py-1 rounded-full border border-wishes-chocolate/10 shadow-2xs transition"
            title="Chụp lại góc 3D mới nhất"
          >
            <RefreshCw className={`w-3 h-3 ${isRefreshing ? "animate-spin" : ""}`} />
            <span>Chụp lại</span>
          </button>
        </div>

        {/* Angle View Switcher */}
        <div className="flex items-center gap-1 bg-wishes-cream/80 p-1 rounded-xl border border-wishes-chocolate/10 mb-3 text-[11px] font-bold">
          <button
            onClick={() => setSelectedAngle("iso")}
            className={`px-3 py-1 rounded-lg transition-all flex items-center gap-1 ${
              selectedAngle === "iso"
                ? "bg-wishes-cherry text-white shadow-xs"
                : "text-wishes-chocolate/70 hover:text-wishes-chocolate"
            }`}
          >
            <Camera className="w-3 h-3" />
            3D Phối Cảnh
          </button>
          <button
            onClick={() => setSelectedAngle("topDown")}
            className={`px-3 py-1 rounded-lg transition-all flex items-center gap-1 ${
              selectedAngle === "topDown"
                ? "bg-wishes-cherry text-white shadow-xs"
                : "text-wishes-chocolate/70 hover:text-wishes-chocolate"
            }`}
          >
            <Layers className="w-3 h-3" />
            Mặt Trên
          </button>
          <button
            onClick={() => setSelectedAngle("front")}
            className={`px-3 py-1 rounded-lg transition-all flex items-center gap-1 ${
              selectedAngle === "front"
                ? "bg-wishes-cherry text-white shadow-xs"
                : "text-wishes-chocolate/70 hover:text-wishes-chocolate"
            }`}
          >
            <Camera className="w-3 h-3" />
            Trực Diện
          </button>
        </div>

        {/* 9:16 Preview Card Container */}
        <div
          ref={cardPreviewRef}
          className="relative w-full aspect-[9/16] max-h-[520px] rounded-2xl bg-gradient-to-b from-[#FFFDF9] via-[#FFEBF0]/70 to-[#E8F4F8]/80 p-4 sm:p-5 flex flex-col justify-between items-center text-center shadow-lg border-2 border-wishes-chocolate/20 overflow-hidden"
        >
          {/* Subtle Gingham / Decorative Overlay */}
          <div className="absolute inset-0 opacity-[0.03] pointer-events-none bg-[radial-gradient(#4A2E1B_1px,transparent_1px)] [background-size:12px_12px]" />

          {/* Inner Golden Line */}
          <div className="absolute inset-2 border border-wishes-chocolate/15 rounded-xl pointer-events-none" />

          {/* Top Branding with Official Logo */}
          <div className="relative z-10 w-full pt-1 flex flex-col items-center">
            <div className="relative w-36 h-11 mb-1">
              <NextImage
                src="/brand/logo-magenta.svg?v=2"
                alt="Wishes Boutique"
                fill
                className="object-contain"
              />
            </div>
            <p className="text-[8px] sm:text-[9px] tracking-widest uppercase text-wishes-cherry font-bold">
              Haute Pâtisserie • 3D Digital Twin
            </p>
          </div>

          {/* Center 3D Cake Showcase */}
          <div className="relative z-10 my-auto w-full flex flex-col items-center">
            <div className="relative w-44 h-44 sm:w-48 sm:h-48 flex items-center justify-center">
              {/* Soft Pedestal Shadow */}
              <div className="absolute bottom-2 w-36 h-8 rounded-full bg-wishes-chocolate/15 blur-md" />
              <div className="absolute inset-0 rounded-full bg-gradient-to-tr from-wishes-pink/30 via-white/60 to-wishes-blue/20 blur-sm -z-10" />

              {currentImage ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={currentImage}
                  alt="3D Cake Model"
                  className="w-full h-full object-contain drop-shadow-xl animate-scale-up"
                />
              ) : (
                <div className="flex flex-col items-center justify-center gap-2 p-4 text-center">
                  <div className="w-10 h-10 rounded-full border-2 border-wishes-cherry border-t-transparent animate-spin" />
                  <span className="text-[10px] text-wishes-chocolate/70 font-medium">
                    Đang dựng hình 3D...
                  </span>
                </div>
              )}
            </div>

            {/* Cake Name & Size */}
            <div className="mt-1 text-xs sm:text-sm font-bold text-wishes-chocolate line-clamp-1">
              {shapeTitle} • {specBadgeText}
            </div>

            {/* Pantone Pill / Daily Baked Badge */}
            <div className="mt-1 inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-white/90 border border-wishes-chocolate/10 shadow-2xs">
              <span
                className="w-2.5 h-2.5 rounded-full border border-black/10 shrink-0"
                style={{ backgroundColor: isDailyPastry ? "#F3C677" : cakeDetails.frostingColor }}
              />
              <span className="text-[9px] font-bold text-wishes-chocolate">
                {isDailyPastry ? "Bơ Pháp Échiré AOP" : cakeDetails.currentPantone}
              </span>
            </div>

            {/* Flavor Specs */}
            <p className="mt-1 text-[9px] text-wishes-chocolate/75 line-clamp-1">
              {isDailyPastry
                ? "Nướng tươi mỗi sáng tại Thảo Điền • Không chất bảo quản"
                : `${cakeDetails.spongeName} • ${cakeDetails.mousseName}`}
            </p>
          </div>

          {/* Bottom Dedication & Author Credit */}
          <div className="relative z-10 w-full pb-1">
            <div className="p-2 rounded-xl bg-white/80 border border-wishes-pink/40 shadow-2xs mb-2">
              <p className="text-[10px] font-serif-swash italic text-wishes-cherry">
                Thân tặng {dedicatee}
              </p>
              <p className="text-[10px] font-sans text-wishes-chocolate/90 font-medium line-clamp-2 mt-0.5">
                &ldquo;{wishMessage}&rdquo;
              </p>
            </div>

            {/* Author Credit */}
            <div className="pt-1.5 border-t border-wishes-chocolate/15 flex items-center justify-between text-[8px] text-wishes-chocolate/70">
              <div className="text-left leading-tight">
                <span className="font-bold text-wishes-chocolate">WISHES BOUTIQUE PASTRY</span>
                <span className="block text-[7px] text-wishes-cherry">SIGNATURE COLLECTION • THẢO ĐIỀN</span>
              </div>
              <div className="text-right leading-tight">
                <span className="font-bold">WISHES 3D</span>
                <span className="block text-[7px] text-wishes-chocolate/60">wishesvn.store</span>
              </div>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="mt-4 w-full grid grid-cols-2 gap-2">
          <button
            onClick={handleCopy}
            disabled={isExporting}
            className="py-2.5 px-3 rounded-full border border-wishes-chocolate/20 bg-white hover:bg-wishes-cream text-wishes-chocolate font-bold text-xs shadow-sm transition flex items-center justify-center gap-1.5"
          >
            {copied ? (
              <>
                <Check className="w-3.5 h-3.5 text-emerald-600" />
                <span className="text-emerald-700">Đã chép!</span>
              </>
            ) : (
              <>
                <Copy className="w-3.5 h-3.5 text-wishes-chocolate/70" />
                <span>Sao chép ảnh</span>
              </>
            )}
          </button>

          <button
            onClick={handleDownload}
            disabled={isExporting}
            className="py-2.5 px-3 rounded-full candy-btn text-white font-bold text-xs shadow-md transition flex items-center justify-center gap-1.5 disabled:opacity-50"
          >
            {isExporting ? (
              <>
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                <span>Đang kết xuất...</span>
              </>
            ) : (
              <>
                <Download className="w-3.5 h-3.5" />
                <span>Tải High-Res PNG</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
