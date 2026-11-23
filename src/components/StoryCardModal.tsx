"use client";

import React, { useState, useEffect } from "react";
import { X, Download, Copy, Check, RefreshCw } from "lucide-react";
import { BRAND_CONTACT } from "@/data/wishesData";
import {
  WishesStarIcon,
  WishesRibbonBowIcon,
  WishesCandleIcon,
  WishesCherryIcon,
  WishesHouseArchIcon,
  WishesLaceHeartIcon,
} from "@/components/icons/WishesIcons";

export type StickerType = "star-pink" | "star-cyan" | "star-lime" | "bow" | "candle" | "cherry" | "house" | "heart";

export interface PlacedSticker {
  id: string;
  type: StickerType;
  xPct: number;
  yPct: number;
  scale?: number;
  rotation?: number;
}

interface StoryCardModalProps {
  isOpen: boolean;
  onClose: () => void;
  cakeDetails: {
    cakeLabel: string;
    imageSrc: string;
    sizeLabel: string;
    flavorLabel: string;
    frameColor: string;
    frameName: string;
    recipientName: string;
    wishText: string;
    price: number;
    stickers: PlacedSticker[];
  };
}

export function renderStickerIcon(type: StickerType, size = 28) {
  switch (type) {
    case "star-pink":
      return <WishesStarIcon size={size} className="text-[#FF2E9B]" />;
    case "star-cyan":
      return <WishesStarIcon size={size} className="text-[#00E5FF]" />;
    case "star-lime":
      return <WishesStarIcon size={size} className="text-[#CEFF05]" variant="duo" accentColor="#1E1B18" />;
    case "bow":
      return <WishesRibbonBowIcon size={size} className="text-[#FF2E9B]" />;
    case "candle":
      return <WishesCandleIcon size={size} className="text-[#FF2E9B]" accentColor="#FFF96D" />;
    case "cherry":
      return <WishesCherryIcon size={size} className="text-[#FF2E9B]" />;
    case "house":
      return <WishesHouseArchIcon size={size} className="text-[#007A8C]" />;
    case "heart":
      return <WishesLaceHeartIcon size={size} className="text-[#FE82DE]" />;
  }
}

function drawCanvasSticker(
  ctx: CanvasRenderingContext2D,
  type: StickerType,
  cx: number,
  cy: number,
  radius: number
) {
  ctx.save();
  ctx.translate(cx, cy);

  // Subtle white sticker badge backing matching UI
  ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
  ctx.beginPath();
  ctx.arc(0, 0, radius + 8, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "rgba(254, 130, 222, 0.85)";
  ctx.lineWidth = 3;
  ctx.stroke();

  const s = (radius * 2) / 32;
  ctx.scale(s, s);
  ctx.translate(-16, -16);

  switch (type) {
    case "star-pink":
    case "star-cyan":
    case "star-lime": {
      const p = new Path2D(
        "M15.1 3.2C15.5 2.1 17.1 2.1 17.6 3.2L20.3 9.3C20.5 9.8 21.0 10.1 21.5 10.2L28.1 11.0C29.3 11.2 29.8 12.7 28.9 13.5L24.0 18.0C23.6 18.4 23.4 18.9 23.5 19.4L24.8 26.0C25.0 27.2 23.8 28.1 22.7 27.5L16.9 24.2C16.4 23.9 15.9 23.9 15.4 24.2L9.5 27.4C8.4 28.0 7.2 27.1 7.4 25.9L8.7 19.3C8.8 18.8 8.6 18.3 8.2 17.9L3.4 13.3C2.5 12.5 3.0 11.0 4.2 10.8L10.8 10.1C11.3 10.0 11.8 9.7 12.0 9.2L15.1 3.2Z"
      );
      ctx.fillStyle =
        type === "star-cyan" ? "#00E5FF" : type === "star-lime" ? "#CEFF05" : "#FF2E9B";
      ctx.fill(p);
      if (type === "star-lime") {
        ctx.strokeStyle = "#1E1B18";
        ctx.lineWidth = 1.8;
        ctx.stroke(p);
      }
      break;
    }
    case "bow": {
      const p = new Path2D(
        "M16 14.5C12.5 9.2 5.2 7.5 4.2 12.5C3.3 17.1 9.8 18.8 14.8 16.5M16 14.5C19.5 9.2 26.8 7.5 27.8 12.5C28.7 17.1 22.2 18.8 17.2 16.5M14.8 16.8L9.5 26.5L13.2 25.4L15.6 18.5M17.2 16.8L22.5 26.5L18.8 25.4L16.4 18.5"
      );
      ctx.fillStyle = "rgba(255, 46, 155, 0.25)";
      ctx.fill(p);
      ctx.strokeStyle = "#FF2E9B";
      ctx.lineWidth = 2.4;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.stroke(p);
      ctx.fillStyle = "#FF2E9B";
      ctx.beginPath();
      ctx.roundRect(13.6, 12.6, 4.8, 4.8, 2.2);
      ctx.fill();
      break;
    }
    case "candle": {
      const flame = new Path2D(
        "M16 3.2C16 3.2 19.8 7.2 19.8 9.8C19.8 11.9 18.1 13.5 16 13.5C13.9 13.5 12.2 11.9 12.2 9.8C12.2 7.2 16 3.2 16 3.2Z"
      );
      ctx.fillStyle = "#FFF96D";
      ctx.fill(flame);
      ctx.strokeStyle = "#FF2E9B";
      ctx.lineWidth = 1.9;
      ctx.stroke(flame);
      ctx.beginPath();
      ctx.roundRect(12.5, 15, 7, 13.5, 2.5);
      ctx.stroke();
      const stripes = new Path2D("M12.8 19.5L19.2 17.2M12.8 24.2L19.2 21.9");
      ctx.lineCap = "round";
      ctx.stroke(stripes);
      break;
    }
    case "cherry": {
      const stems = new Path2D(
        "M10.5 18.5C11.2 12.2 15.5 7.5 21.5 5.2M21.5 5.2C19.8 11.2 20.6 15.2 22.2 19.2M21.5 5.2C24.2 4.8 26.5 6.2 27.2 8.2"
      );
      ctx.strokeStyle = "#FF2E9B";
      ctx.lineWidth = 2.2;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.stroke(stems);
      ctx.fillStyle = "#FF2E9B";
      ctx.beginPath();
      ctx.arc(9.8, 22.2, 5.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.arc(22.2, 23.2, 4.8, 0, Math.PI * 2);
      ctx.fill();
      break;
    }
    case "house": {
      const house = new Path2D(
        "M5 16L14.5 5.2C15.1 4.5 16.1 4.4 16.9 4.9L31.4 13.4C32.2 13.9 32.1 15.1 31.2 15.4L29 16.1V29.5C29 30.6 28.1 31.5 27 31.5H9C7.9 31.5 7 30.6 7 29.5V16.8L5.5 17.2C4.7 17.4 4.4 16.6 5 16Z"
      );
      ctx.fillStyle = "#007A8C";
      ctx.fill(house);
      const door = new Path2D(
        "M14.5 31.5V22.5C14.5 20.6 16.1 19 18 19C19.9 19 21.5 20.6 21.5 22.5V31.5"
      );
      ctx.fillStyle = "#FFFFFF";
      ctx.fill(door);
      break;
    }
    case "heart": {
      const heart = new Path2D(
        "M16 27.2C15.5 27.2 5 20.4 5 12.2C5 8.5 7.9 5.8 11.2 5.8C13.3 5.8 15.1 6.9 16 8.5C16.9 6.9 18.7 5.8 20.8 5.8C24.1 5.8 27 8.5 27 12.2C27 20.4 16.5 27.2 16 27.2Z"
      );
      ctx.fillStyle = "#FE82DE";
      ctx.fill(heart);
      ctx.strokeStyle = "#FF2E9B";
      ctx.lineWidth = 2;
      ctx.stroke(heart);
      break;
    }
  }
  ctx.restore();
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
    ctx.fillRect(0, 0, 1080, 290);
    ctx.fillStyle = "rgba(255,255,255,0.45)";
    for (let x = 0; x < 1080; x += 72) {
      ctx.fillRect(x, 0, 36, 290);
    }

    // Bottom Pink Striped Band
    ctx.fillStyle = "#FF2E9B";
    ctx.fillRect(0, 1650, 1080, 270);

    // Scalloped Lace border top & bottom
    ctx.fillStyle = "#FFFFFF";
    for (let x = 0; x <= 1080; x += 60) {
      ctx.beginPath();
      ctx.arc(x + 30, 290, 32, Math.PI, 0);
      ctx.fill();

      ctx.beginPath();
      ctx.arc(x + 30, 1650, 32, 0, Math.PI);
      ctx.fill();
    }

    // 2. Official WISH Logo Image (preserve 1000:462 aspect ratio)
    await new Promise<void>((resolve) => {
      const logo = new Image();
      logo.crossOrigin = "anonymous";
      logo.onload = () => {
        ctx.drawImage(logo, 540 - 150, 56, 300, 139);
        resolve();
      };
      logo.onerror = () => resolve();
      logo.src = "/brand/wish-logo.png";
    });

    ctx.textAlign = "center";
    ctx.fillStyle = "#1E1B18";
    ctx.font = `700 26px ${bodyFont}`;
    ctx.fillText("MAKE A WISH • TAKE A BITE", 540, 228);

    // 3. Framed 2D Cake Stage
    const boxX = 130;
    const boxY = 360;
    const boxW = 820;
    const boxH = 740;
    ctx.fillStyle = cakeDetails.frameColor;
    ctx.beginPath();
    ctx.roundRect(boxX, boxY, boxW, boxH, 48);
    ctx.fill();
    ctx.strokeStyle = "#FF2E9B";
    ctx.lineWidth = 5;
    ctx.stroke();

    // Draw Real Cake Photo (rounded card clip for .jpg photos)
    await new Promise<void>((resolve) => {
      const img = new Image();
      img.crossOrigin = "anonymous";
      img.onload = () => {
        const aspect = img.width / img.height;
        const maxW = 620;
        const maxH = 580;
        let dw = maxW;
        let dh = dw / aspect;
        if (dh > maxH) {
          dh = maxH;
          dw = dh * aspect;
        }
        const ix = 540 - dw / 2;
        const iy = boxY + (boxH - dh) / 2;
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

    // Draw All Custom 2D Vector Stickers
    cakeDetails.stickers.forEach((st) => {
      const sx = boxX + (st.xPct / 100) * boxW;
      const sy = boxY + (st.yPct / 100) * boxH;
      drawCanvasSticker(ctx, st.type, sx, sy, 28);
    });

    // 4. Cake Info
    ctx.fillStyle = "#1E1B18";
    ctx.font = `800 38px ${bodyFont}`;
    ctx.fillText(`${cakeDetails.cakeLabel} • ${cakeDetails.sizeLabel}`, 540, 1185);

    ctx.fillStyle = "#007A8C";
    ctx.font = `700 26px ${bodyFont}`;
    ctx.fillText(
      `Hương vị: ${cakeDetails.flavorLabel} • ${cakeDetails.price.toLocaleString("vi-VN")} VNĐ`,
      540,
      1235
    );

    // 5. Wish Dedication Box
    ctx.fillStyle = "#FFF6FB";
    ctx.beginPath();
    ctx.roundRect(130, 1290, 820, 280, 32);
    ctx.fill();
    ctx.strokeStyle = "#FE82DE";
    ctx.lineWidth = 3;
    ctx.stroke();

    ctx.fillStyle = "#FF2E9B";
    ctx.font = `800 30px ${bodyFont}`;
    ctx.fillText(`Thân gửi ${recipient}`, 540, 1360);

    ctx.fillStyle = "#1E1B18";
    ctx.font = `italic 600 34px ${bodyFont}`;
    ctx.fillText(`“ ${wishMessage} ”`, 540, 1445, 740);

    ctx.fillStyle = "#4A3B32";
    ctx.font = `600 22px ${bodyFont}`;
    ctx.fillText("You don't need a reason to treat yourself.", 540, 1525);

    // 6. Footer Details
    ctx.fillStyle = "#FFFFFF";
    ctx.font = `800 30px ${bodyFont}`;
    ctx.fillText("WISH PASTRY • GÒ VẤP", 540, 1755);
    ctx.font = `600 24px ${bodyFont}`;
    ctx.fillText(
      `${BRAND_CONTACT.address} • ${BRAND_CONTACT.website}`,
      540,
      1810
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
        <div className="mt-4 w-full aspect-[9/16] max-h-[500px] rounded-2xl bg-white border-2 border-[#FE82DE] shadow-lg overflow-hidden flex flex-col justify-between text-center">
          <div className="wishes-pink-stripes py-3 px-4 flex flex-col items-center border-b-2 border-dashed border-[#FF2E9B]/40">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/brand/wish-logo.png"
              alt="WISH Pastry"
              className="h-9 w-auto object-contain"
            />
            <span className="text-[9px] font-black tracking-widest uppercase text-[#1E1B18] mt-1">
              Make a Wish • Take a Bite
            </span>
          </div>

          <div className="p-4 flex-1 flex flex-col items-center justify-center gap-3">
            <div
              className="relative w-44 h-44 rounded-3xl border-2 border-[#FF2E9B] flex items-center justify-center overflow-hidden p-3"
              style={{ backgroundColor: cakeDetails.frameColor }}
            >
              {cakeDetails.imageSrc ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={cakeDetails.imageSrc}
                  alt={cakeDetails.cakeLabel}
                  className={`w-full h-full ${
                    cakeDetails.imageSrc.endsWith(".png")
                      ? "object-contain"
                      : "object-cover rounded-2xl border-2 border-white shadow-sm"
                  }`}
                />
              ) : null}
              {cakeDetails.stickers.map((st) => (
                <div
                  key={st.id}
                  className="absolute pointer-events-none"
                  style={{
                    left: `${st.xPct}%`,
                    top: `${st.yPct}%`,
                    transform: "translate(-50%, -50%)",
                  }}
                >
                  {renderStickerIcon(st.type, 22)}
                </div>
              ))}
            </div>

            <div>
              <p className="text-xs font-black text-[#1E1B18]">
                {cakeDetails.cakeLabel} • {cakeDetails.sizeLabel}
              </p>
              <p className="text-[10px] font-bold text-[#007A8C]">
                {cakeDetails.flavorLabel} • {cakeDetails.price.toLocaleString("vi-VN")} VNĐ
              </p>
            </div>

            <div className="w-full p-2.5 rounded-2xl bg-[#FFF6FB] border border-[#FE82DE]">
              <p className="text-[10px] font-black text-[#FF2E9B]">
                Thân gửi {recipient}
              </p>
              <p className="text-[11px] italic font-semibold text-[#1E1B18] mt-0.5 line-clamp-2">
                &ldquo;{wishMessage}&rdquo;
              </p>
            </div>
          </div>

          <div className="bg-[#FF2E9B] text-white py-2.5 px-3 text-[9px] font-bold">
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
