"use client";

import React, { useState, useEffect } from "react";
import { X, Download, Copy, Check, RefreshCw } from "lucide-react";
import { BRAND_CONTACT } from "@/data/wishesData";
import {
  OrnamentalCardPattern,
  PatternId,
  getOrnamentalSvgDataUrl,
} from "@/components/OrnamentalPatterns";

interface StoryCardModalProps {
  isOpen: boolean;
  onClose: () => void;
  cakeDetails: {
    cakeLabel: string;
    imageSrc: string;
    sizeLabel: string;
    frameColor: string;
    frameName: string;
    patternId: PatternId;
    patternName: string;
    patternColor: string;
    recipientName: string;
    wishText: string;
    price: number;
  };
}

export default function StoryCardModal({
  isOpen,
  onClose,
  cakeDetails,
}: StoryCardModalProps) {
  const [isExporting, setIsExporting] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!isOpen) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const recipient = cakeDetails.recipientName.trim() || "Bạn Yêu";
  const wishMessage = cakeDetails.wishText.trim() || "Make a wish. Take a bite.";

  const generateHighResCanvas = async (): Promise<HTMLCanvasElement> => {
    const canvas = document.createElement("canvas");
    canvas.width = 1080;
    canvas.height = 1920;
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("Canvas context not available");

    await document.fonts.ready;
    const bodyFont = getComputedStyle(document.body).fontFamily || "Epilogue, sans-serif";

    // 1. Clean White Editorial Canvas + Soft Pink Stripes Header/Footer
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(0, 0, 1080, 1920);

    // Top Pink Striped Band
    ctx.fillStyle = "#FFE3F3";
    ctx.fillRect(0, 0, 1080, 270);
    ctx.fillStyle = "rgba(255,255,255,0.45)";
    for (let x = 0; x < 1080; x += 72) {
      ctx.fillRect(x, 0, 36, 270);
    }

    // Bottom Pink Band
    ctx.fillStyle = "#FF2E9B";
    ctx.fillRect(0, 1670, 1080, 250);

    // Scalloped Lace border top & bottom
    ctx.fillStyle = "#FFFFFF";
    for (let x = 0; x <= 1080; x += 60) {
      ctx.beginPath();
      ctx.arc(x + 30, 270, 32, Math.PI, 0);
      ctx.fill();

      ctx.beginPath();
      ctx.arc(x + 30, 1670, 32, 0, Math.PI);
      ctx.fill();
    }

    // 2. Official WISH Logo Image (preserve 1000:462 aspect ratio)
    await new Promise<void>((resolve) => {
      const logo = new Image();
      logo.crossOrigin = "anonymous";
      logo.onload = () => {
        ctx.drawImage(logo, 540 - 140, 46, 280, 129);
        resolve();
      };
      logo.onerror = () => resolve();
      logo.src = "/brand/wish-logo.png";
    });

    ctx.textAlign = "center";
    ctx.fillStyle = "#1E1B18";
    ctx.font = `700 24px ${bodyFont}`;
    ctx.fillText("MAKE A WISH • TAKE A BITE", 540, 212);

    // 3. Ornamental Wish Card (exact 400:520 ratio => 840x1092)
    const boxX = 120;
    const boxY = 320;
    const boxW = 840;
    const boxH = 1092;

    // Card base fill + subtle outer border
    ctx.save();
    ctx.fillStyle = cakeDetails.frameColor;
    ctx.beginPath();
    ctx.roundRect(boxX, boxY, boxW, boxH, 48);
    ctx.fill();
    ctx.strokeStyle = "#FE82DE";
    ctx.lineWidth = 4;
    ctx.stroke();
    ctx.restore();

    // Draw Bespoke SVG Ornamental Pattern onto the card
    const svgDataUrl = getOrnamentalSvgDataUrl(
      cakeDetails.patternId,
      cakeDetails.patternColor
    );
    const isWhiteOnWhite =
      cakeDetails.frameColor.toUpperCase() === "#FFFFFF" &&
      cakeDetails.patternColor.toUpperCase() === "#FFFFFF";
    if (svgDataUrl) {
      await new Promise<void>((resolve) => {
        const svgImg = new Image();
        svgImg.onload = () => {
          ctx.save();
          ctx.beginPath();
          ctx.roundRect(boxX, boxY, boxW, boxH, 48);
          ctx.clip();
          if (isWhiteOnWhite) {
            ctx.shadowColor = "rgba(197, 155, 39, 0.48)";
            ctx.shadowBlur = 4;
            ctx.shadowOffsetY = 2;
          }
          ctx.drawImage(svgImg, boxX, boxY, boxW, boxH);
          ctx.restore();
          resolve();
        };
        svgImg.onerror = () => resolve();
        svgImg.src = svgDataUrl;
      });
    }

    // Top-left Size Pill inside Card (clear of corner scrolls & top crest)
    ctx.save();
    ctx.font = `800 22px ${bodyFont}`;
    const sizePillText = cakeDetails.sizeLabel;
    const textW = ctx.measureText(sizePillText).width;
    const pillW = textW + 44;
    const pillH = 48;
    const pillX = boxX + 122;
    const pillY = boxY + 96;
    ctx.fillStyle = "rgba(255, 255, 255, 0.94)";
    ctx.beginPath();
    ctx.roundRect(pillX, pillY, pillW, pillH, 24);
    ctx.fill();
    ctx.strokeStyle = "#FE82DE";
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.fillStyle = "#1E1B18";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(sizePillText, pillX + 22, pillY + pillH / 2 + 1);
    ctx.restore();

    // Draw Real Cake Photo centered in upper-middle stage
    await new Promise<void>((resolve) => {
      const img = new Image();
      img.crossOrigin = "anonymous";
      img.onload = () => {
        const aspect = img.width / img.height;
        const maxW = 520;
        const maxH = 460;
        let dw = maxW;
        let dh = dw / aspect;
        if (dh > maxH) {
          dh = maxH;
          dw = dh * aspect;
        }
        const ix = 540 - dw / 2;
        const iy = boxY + 165 + (470 - dh) / 2;
        if (cakeDetails.imageSrc.endsWith(".jpg")) {
          ctx.save();
          ctx.beginPath();
          ctx.roundRect(ix, iy, dw, dh, 36);
          ctx.clip();
          ctx.drawImage(img, ix, iy, dw, dh);
          ctx.restore();
          ctx.strokeStyle = "#FFFFFF";
          ctx.lineWidth = 10;
          ctx.beginPath();
          ctx.roundRect(ix, iy, dw, dh, 36);
          ctx.stroke();
        } else {
          ctx.drawImage(img, ix, iy, dw, dh);
        }
        resolve();
      };
      img.onerror = () => resolve();
      img.src = cakeDetails.imageSrc;
    });

    // Wish Dedication Banner inside the Ornamental Card (clear of bottom bow/crest)
    const wishBoxX = boxX + 115;
    const wishBoxY = boxY + 748;
    const wishBoxW = boxW - 230;
    const wishBoxH = 186;

    ctx.save();
    ctx.fillStyle = "rgba(255, 255, 255, 0.94)";
    ctx.beginPath();
    ctx.roundRect(wishBoxX, wishBoxY, wishBoxW, wishBoxH, 32);
    ctx.fill();
    ctx.strokeStyle = "#FE82DE";
    ctx.lineWidth = 3;
    ctx.stroke();

    ctx.textAlign = "center";
    ctx.fillStyle = "#FF2E9B";
    ctx.font = `800 26px ${bodyFont}`;
    ctx.fillText(`Thân gửi ${recipient}`, 540, wishBoxY + 66);

    ctx.fillStyle = "#1E1B18";
    ctx.font = `italic 700 32px ${bodyFont}`;
    ctx.fillText(`“ ${wishMessage} ”`, 540, wishBoxY + 128, wishBoxW - 60);
    ctx.restore();

    // 4. Cake Info Below Card
    ctx.textAlign = "center";
    ctx.fillStyle = "#1E1B18";
    ctx.font = `800 36px ${bodyFont}`;
    ctx.fillText(`${cakeDetails.cakeLabel} • ${cakeDetails.sizeLabel}`, 540, 1492);

    ctx.fillStyle = "#007A8C";
    ctx.font = `700 25px ${bodyFont}`;
    ctx.fillText(
      `Mẫu thiệp: ${cakeDetails.patternName} • ${cakeDetails.price.toLocaleString("vi-VN")} VNĐ`,
      540,
      1546
    );

    ctx.fillStyle = "#4A3B32";
    ctx.font = `600 22px ${bodyFont}`;
    ctx.fillText("You don't need a reason to treat yourself.", 540, 1602);

    // 5. Footer Details
    ctx.fillStyle = "#FFFFFF";
    ctx.font = `800 30px ${bodyFont}`;
    ctx.fillText("WISH PASTRY • GÒ VẤP", 540, 1765);
    ctx.font = `600 24px ${bodyFont}`;
    ctx.fillText(
      `${BRAND_CONTACT.address} • ${BRAND_CONTACT.website}`,
      540,
      1820
    );

    return canvas;
  };

  const handleDownload = async () => {
    setIsExporting(true);
    try {
      const canvas = await generateHighResCanvas();
      const blob = await new Promise<Blob | null>((resolve) =>
        canvas.toBlob((b) => resolve(b), "image/png")
      );
      if (!blob) throw new Error("PNG export error");
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `wish-card-${Date.now().toString().slice(-4)}.png`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch {
      alert("Không thể xuất ảnh PNG, vui lòng thử lại!");
    } finally {
      setIsExporting(false);
    }
  };

  const handleCopy = async () => {
    setIsExporting(true);
    try {
      const canvas = await generateHighResCanvas();
      const blob = await new Promise<Blob | null>((resolve) =>
        canvas.toBlob((b) => resolve(b), "image/png")
      );
      if (!blob) throw new Error("PNG export error");
      if (navigator.clipboard && window.ClipboardItem) {
        await navigator.clipboard.write([
          new ClipboardItem({ "image/png": blob }),
        ]);
        setCopied(true);
        setTimeout(() => setCopied(false), 2400);
        return;
      }
      await handleDownload();
    } catch {
      await handleDownload();
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 bg-[#1E1B18]/60 backdrop-blur-xs flex items-center justify-center p-4 overflow-y-auto"
      role="dialog"
      aria-modal="true"
      aria-label="Thiệp điều ước WISH 9:16"
    >
      <div className="relative w-full max-w-md rounded-3xl bg-white p-5 sm:p-6 border-2 border-[#FE82DE] shadow-2xl flex flex-col items-center my-auto">
        <button
          type="button"
          onClick={onClose}
          aria-label="Đóng"
          className="absolute top-4 right-4 w-9 h-9 rounded-full bg-[#FFF6FB] hover:bg-[#FFEAF6] text-[#1E1B18] flex items-center justify-center border border-[#FE82DE]"
        >
          <X className="w-5 h-5" />
        </button>

        <span className="text-[10px] uppercase font-black tracking-widest text-[#FF2E9B] bg-[#FFEAF6] px-3 py-1 rounded-full border border-[#FE82DE]">
          Wish Story Card • 9:16
        </span>

        {/* 9:16 Live Preview */}
        <div className="mt-4 w-full aspect-[9/16] max-h-[520px] rounded-2xl bg-white border-2 border-[#FE82DE] shadow-lg overflow-hidden flex flex-col justify-between text-center">
          <div className="wishes-pink-stripes py-2.5 px-4 flex flex-col items-center border-b-2 border-dashed border-[#FF2E9B]/40">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/brand/wish-logo.png"
              alt="WISH Pastry"
              className="h-8 w-auto object-contain"
            />
            <span className="text-[8.5px] font-black tracking-widest uppercase text-[#1E1B18] mt-1">
              Make a Wish • Take a Bite
            </span>
          </div>

          <div className="p-3.5 flex-1 flex flex-col items-center justify-center gap-2.5">
            <div
              className="relative w-48 aspect-[400/520] rounded-2xl border border-[#FE82DE] flex flex-col items-center justify-between overflow-hidden px-5 pt-6 pb-7 shadow-xs"
              style={{ backgroundColor: cakeDetails.frameColor }}
            >
              <div
                className="absolute inset-0 pointer-events-none"
                style={
                  cakeDetails.frameColor.toUpperCase() === "#FFFFFF" &&
                  cakeDetails.patternColor.toUpperCase() === "#FFFFFF"
                    ? { filter: "drop-shadow(0 1px 1px rgba(197, 155, 39, 0.48))" }
                    : undefined
                }
              >
                <OrnamentalCardPattern
                  patternId={cakeDetails.patternId}
                  color={cakeDetails.patternColor}
                />
              </div>

              <div className="relative z-10 self-start ml-2 px-2 py-0.5 rounded-full bg-white/95 border border-[#FE82DE] text-[8px] font-black text-[#1E1B18]">
                {cakeDetails.sizeLabel}
              </div>

              <div className="relative z-10 w-24 h-24 flex items-center justify-center">
                {cakeDetails.imageSrc ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img
                    src={cakeDetails.imageSrc}
                    alt={cakeDetails.cakeLabel}
                    className={`w-full h-full ${
                      cakeDetails.imageSrc.endsWith(".png")
                        ? "object-contain"
                        : "object-cover rounded-xl border-2 border-white shadow-sm"
                    }`}
                  />
                ) : null}
              </div>

              <div className="relative z-10 w-full px-2.5 py-1.5 rounded-xl bg-white/95 border border-[#FE82DE]/80">
                <p className="text-[8.5px] font-black text-[#FF2E9B] truncate">
                  Thân gửi {recipient}
                </p>
                <p className="text-[9px] italic font-semibold text-[#1E1B18] line-clamp-2 leading-tight">
                  &ldquo;{wishMessage}&rdquo;
                </p>
              </div>
            </div>

            <div>
              <p className="text-xs font-black text-[#1E1B18]">
                {cakeDetails.cakeLabel} • {cakeDetails.sizeLabel}
              </p>
              <p className="text-[10px] font-bold text-[#007A8C]">
                {cakeDetails.patternName} • {cakeDetails.price.toLocaleString("vi-VN")} VNĐ
              </p>
            </div>
          </div>

          <div className="bg-[#FF2E9B] text-white py-2 px-3 text-[9px] font-bold">
            WISH PASTRY • {BRAND_CONTACT.address} • {BRAND_CONTACT.website}
          </div>
        </div>

        <div className="mt-4 w-full grid grid-cols-2 gap-2.5">
          <button
            type="button"
            onClick={handleCopy}
            disabled={isExporting}
            className="py-2.5 px-3 rounded-full wishes-btn-outline text-xs flex items-center justify-center gap-1.5"
          >
            {copied ? (
              <>
                <Check className="w-4 h-4 text-[#007A8C]" />
                <span>Đã sao chép!</span>
              </>
            ) : (
              <>
                <Copy className="w-4 h-4" />
                <span>Sao chép ảnh</span>
              </>
            )}
          </button>

          <button
            type="button"
            onClick={handleDownload}
            disabled={isExporting}
            className="py-2.5 px-3 rounded-full wishes-btn-pink text-xs flex items-center justify-center gap-1.5 disabled:opacity-50"
          >
            {isExporting ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Đang xuất...</span>
              </>
            ) : (
              <>
                <Download className="w-4 h-4" />
                <span>Tải Thiệp PNG</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
