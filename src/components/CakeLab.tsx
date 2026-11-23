"use client";
import React, { useState } from "react";
import { Share2 } from "lucide-react";
import StoryCardModal from "@/components/StoryCardModal";
import { WishesStarIcon } from "@/components/icons/WishesIcons";
import {
  OrnamentalCardPattern,
  ORNAMENTAL_PATTERNS,
  PATTERN_COLORS,
  PatternId,
} from "@/components/OrnamentalPatterns";

const CAKE_TEMPLATES = [
  {
    id: "cat-white",
    label: "Mèo Trắng Sao Hồng",
    enLabel: "White Star Cat",
    colorLabel: "Kem Trắng Sao Hồng",
    swatchBg: "linear-gradient(135deg, #FFFFFF 45%, #FFD3EE 100%)",
    imageSrc: "/assets/products/cake-cat-white.png",
  },
  {
    id: "cat-black",
    label: "Mèo Đen Tai Xoắn",
    enLabel: "Black Swirl Cat",
    colorLabel: "Kem Đen Tai Xoắn",
    swatchBg: "linear-gradient(135deg, #2B2826 50%, #FF2E9B 100%)",
    imageSrc: "/assets/products/cake-cat-black.png",
  },
  {
    id: "cat-star-cherry",
    label: "Mèo Sao Cherry",
    enLabel: "Cherry Star Cat",
    colorLabel: "Kem Trắng Cherry",
    swatchBg: "linear-gradient(135deg, #FFFDF8 45%, #FF4D8D 100%)",
    imageSrc: "/assets/products/cake-cat-star-white.jpg",
  },
  {
    id: "cat-rainbow",
    label: "Mèo Tie-Dye Nơ Hồng",
    enLabel: "Rainbow Bow Cat",
    colorLabel: "Tie-Dye Pastel",
    swatchBg: "linear-gradient(135deg, #FE82DE 0%, #FFF96D 50%, #00E5FF 100%)",
    imageSrc: "/assets/products/cake-cat-rainbow.jpg",
  },
  {
    id: "cat-glasses",
    label: "Mèo Kính Ngôi Sao",
    enLabel: "Star Glasses Cat",
    colorLabel: "Kem Vàng Ngôi Sao",
    swatchBg: "linear-gradient(135deg, #FFF96D 45%, #FE82DE 100%)",
    imageSrc: "/assets/products/cake-cat-glasses.jpg",
  },
];

const SIZES = [
  { id: "10cm", label: "10cm (Small Daily)", price: 125000 },
  { id: "12cm", label: "12cm (Big Cake)", price: 280000 },
  { id: "16cm", label: "16cm (Big Cake)", price: 390000 },
];

const FRAME_COLORS = [
  { id: "white", name: "Trắng Sữa", hex: "#FFFFFF" },
  { id: "pink", name: "Hồng Pastel", hex: "#FFEAF5" },
  { id: "cyan", name: "Xanh Ngọc", hex: "#E3F8FF" },
  { id: "yellow", name: "Vàng Nắng", hex: "#FFFBE0" },
];

export default function CakeLab() {
  const [selectedCakeId, setSelectedCakeId] = useState(CAKE_TEMPLATES[0].id);
  const [selectedSizeId, setSelectedSizeId] = useState(SIZES[1].id);
  const [frameColorId, setFrameColorId] = useState(FRAME_COLORS[1].id);
  const [selectedPatternId, setSelectedPatternId] = useState<PatternId>("filigree");
  const [patternColor, setPatternColor] = useState(PATTERN_COLORS[0].hex);
  const [recipientName, setRecipientName] = useState("");
  const [wishText, setWishText] = useState("Make a wish. Take a bite.");
  const [storyOpen, setStoryOpen] = useState(false);

  const activeCake =
    CAKE_TEMPLATES.find((c) => c.id === selectedCakeId) || CAKE_TEMPLATES[0];
  const activeSize = SIZES.find((s) => s.id === selectedSizeId) || SIZES[1];
  const activeFrame =
    FRAME_COLORS.find((f) => f.id === frameColorId) || FRAME_COLORS[1];
  const activePattern =
    ORNAMENTAL_PATTERNS.find((p) => p.id === selectedPatternId) ||
    ORNAMENTAL_PATTERNS[0];

  return (
    <section
      id="custom-studio"
      aria-label="Đặt Bánh & Thiệp Điều Ước WISH"
      className="w-full max-w-[1380px] mx-auto px-4 sm:px-6 lg:px-10 py-8"
    >
      {/* Editorial Studio Header */}
      <div className="text-center max-w-2xl mx-auto mb-10 space-y-2.5">
        <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-[#FFEAF6] border border-[#FE82DE] text-[11px] font-black uppercase tracking-wider text-[#FF2E9B]">
          <WishesStarIcon size={13} className="text-[#FF2E9B] shrink-0" />
          <span>Tiệm Bánh Thủ Công WISH</span>
        </div>

        <h1 className="font-sans font-black text-4xl sm:text-5xl text-[#FF2E9B] tracking-tight">
          Đặt Bánh
        </h1>

        <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
          Chọn màu bánh, kích thước, thêm hoa văn nghệ thuật &amp; viết lời chúc lên thiệp điều ước riêng của bạn.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* LEFT COLUMN: Artistic Ornamental Wish Card Preview */}
        <div className="lg:col-span-6 space-y-3">
          <div
            className="relative w-full max-w-[440px] mx-auto aspect-[400/520] rounded-3xl border border-[#FE82DE]/80 shadow-editorial overflow-hidden flex flex-col items-center justify-between px-8 pt-10 pb-12 select-none transition-colors duration-300"
            style={{ backgroundColor: activeFrame.hex }}
          >
            {/* Full-Card Symmetrical Ornamental Vector Overlay */}
            <div
              className="absolute inset-0 pointer-events-none"
              style={
                patternColor === "#FFFFFF" && activeFrame.hex === "#FFFFFF"
                  ? { filter: "drop-shadow(0 1px 1.5px rgba(197, 155, 39, 0.48))" }
                  : undefined
              }
            >
              <OrnamentalCardPattern
                patternId={selectedPatternId}
                color={patternColor}
              />
            </div>

            {/* Top Size Pill */}
            <div className="relative z-10 self-start mt-1 ml-6 sm:ml-7 px-3 py-1 rounded-full bg-white/95 border border-[#FE82DE]/80 text-[10px] font-black text-[#1E1B18] shadow-xs">
              {activeSize.label}
            </div>

            {/* Real Cake Photo */}
            <div className="relative z-10 w-48 h-48 sm:w-60 sm:h-60 flex items-center justify-center pointer-events-none my-auto">
              {activeCake.imageSrc ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={activeCake.imageSrc}
                  alt={activeCake.label}
                  className={`w-full h-full ${
                    activeCake.imageSrc.endsWith(".png")
                      ? "object-contain drop-shadow-[0_18px_22px_rgba(30,27,24,0.2)]"
                      : "object-cover rounded-3xl border-4 border-white shadow-lg"
                  }`}
                />
              ) : null}
            </div>

            {/* Live Wish Ribbon Caption */}
            <div className="relative z-10 mb-3 px-5 py-2 rounded-2xl bg-white/95 border border-[#FE82DE]/80 text-center w-full max-w-[280px] shadow-sm pointer-events-none">
              {recipientName.trim() && (
                <p className="text-[10px] font-black uppercase tracking-wider text-[#FF2E9B]">
                  Thân gửi {recipientName}
                </p>
              )}
              <p className="text-xs sm:text-sm font-bold italic text-[#1E1B18] line-clamp-2 leading-snug">
                &ldquo;{wishText || "Make a wish. Take a bite."}&rdquo;
              </p>
            </div>
          </div>

          <p className="text-center text-[11.5px] text-[#4A3B32] font-medium">
            Hoa văn nghệ thuật tự động căn đối xứng theo khung thiệp • Đổi màu thiệp hoặc màu hoa văn bất kỳ lúc nào.
          </p>
        </div>

        {/* RIGHT COLUMN: Controls & Customizer Panel */}
        <div className="lg:col-span-6 bg-white rounded-3xl border-2 border-[#FE82DE]/60 p-5 sm:p-6 shadow-editorial space-y-6">
          {/* Step 1: Choose Cake Color Swatch */}
          <div>
            <p className="text-xs font-black uppercase tracking-wider text-[#1E1B18] mb-3">
              1. Chọn Màu Bánh
            </p>
            <div className="flex flex-wrap items-center gap-3.5">
              {CAKE_TEMPLATES.map((cake) => {
                const active = cake.id === selectedCakeId;
                return (
                  <button
                    key={cake.id}
                    type="button"
                    onClick={() => setSelectedCakeId(cake.id)}
                    title={cake.colorLabel}
                    aria-label={cake.colorLabel}
                    aria-pressed={active}
                    className={`relative w-14 h-14 rounded-full p-1 transition-all flex items-center justify-center ${
                      active
                        ? "ring-2 ring-[#FF2E9B] ring-offset-2 scale-105 bg-[#FFEAF6]"
                        : "border border-[#FE82DE]/50 hover:border-[#FF2E9B] bg-white hover:scale-105"
                    }`}
                  >
                    <span
                      className="w-full h-full rounded-full overflow-hidden border border-[#FE82DE]/30 block"
                      style={{ background: cake.swatchBg }}
                    >
                      {cake.imageSrc ? (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img
                          src={cake.imageSrc}
                          alt={cake.colorLabel}
                          className={`w-full h-full ${
                            cake.imageSrc.endsWith(".png")
                              ? "object-contain p-1"
                              : "object-cover"
                          }`}
                        />
                      ) : null}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Step 2: Size */}
          <div>
            <p className="text-xs font-black uppercase tracking-wider text-[#1E1B18] mb-2.5">
              2. Kích Thước (Size)
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
              {SIZES.map((s) => (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => setSelectedSizeId(s.id)}
                  aria-pressed={s.id === selectedSizeId}
                  className={`w-full px-3 py-2.5 rounded-xl border text-xs font-bold flex flex-col items-start justify-between gap-0.5 transition-colors ${
                    s.id === selectedSizeId
                      ? "bg-[#FF2E9B] border-[#FF2E9B] text-white shadow-sm"
                      : "bg-white border-[#FE82DE]/50 text-[#1E1B18] hover:border-[#FF2E9B]"
                  }`}
                >
                  <span>{s.label}</span>
                  <span className={s.id === selectedSizeId ? "text-white/95" : "text-[#FF2E9B]"}>
                    {s.price.toLocaleString("vi-VN")}đ
                  </span>
                </button>
              ))}
            </div>
          </div>

          {/* Step 3: Artistic Ornamental Patterns & Card Styling */}
          <div className="space-y-4">
            <p className="text-xs font-black uppercase tracking-wider text-[#1E1B18]">
              3. Thêm Hoa Văn &amp; Mẫu Thiệp Bạn Muốn
            </p>

            {/* A. Card Base Color */}
            <div>
              <p className="text-[11px] font-bold text-[#4A3B32] mb-2">
                Màu Nền Thiệp:
              </p>
              <div className="flex flex-wrap items-center gap-2">
                {FRAME_COLORS.map((fc) => {
                  const active = fc.id === frameColorId;
                  return (
                    <button
                      key={fc.id}
                      type="button"
                      onClick={() => setFrameColorId(fc.id)}
                      aria-label={`Chọn màu nền thiệp ${fc.name}`}
                      aria-pressed={active}
                      className={`px-3 py-1.5 rounded-full border text-[11px] font-bold flex items-center gap-1.5 transition-all ${
                        active
                          ? "border-[#FF2E9B] bg-[#FFF6FB] ring-2 ring-[#FF2E9B]/25 text-[#FF2E9B]"
                          : "border-[#FE82DE]/50 bg-white text-[#1E1B18] hover:border-[#FF2E9B]"
                      }`}
                    >
                      <span
                        className="w-3.5 h-3.5 rounded-full border border-[#FE82DE]/60"
                        style={{ backgroundColor: fc.hex }}
                      />
                      <span>{fc.name}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* B. Bespoke Ornamental Patterns */}
            <div>
              <p className="text-[11px] font-bold text-[#4A3B32] mb-2">
                Mẫu Hoa Văn Nghệ Thuật:
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                {ORNAMENTAL_PATTERNS.map((pat) => {
                  const active = pat.id === selectedPatternId;
                  const thumbColor =
                    patternColor === "#FFFFFF" && activeFrame.hex === "#FFFFFF"
                      ? "#FF2E9B"
                      : patternColor;
                  return (
                    <button
                      key={pat.id}
                      type="button"
                      onClick={() => setSelectedPatternId(pat.id)}
                      aria-pressed={active}
                      className={`p-2 rounded-2xl border text-center flex flex-col items-center gap-1.5 transition-all ${
                        active
                          ? "bg-[#FFF6FB] border-[#FF2E9B] ring-2 ring-[#FF2E9B]/25"
                          : "bg-white border-[#FE82DE]/45 hover:border-[#FF2E9B]"
                      }`}
                    >
                      <div
                        className="w-12 aspect-[400/520] rounded-lg border border-[#FE82DE]/40 overflow-hidden relative flex items-center justify-center"
                        style={{ backgroundColor: activeFrame.hex }}
                      >
                        {pat.id === "none" ? (
                          <span className="text-[9px] font-bold text-[#4A3B32]/60">
                            Trơn
                          </span>
                        ) : (
                          <OrnamentalCardPattern
                            patternId={pat.id}
                            color={thumbColor}
                          />
                        )}
                      </div>
                      <span
                        className={`text-[10px] font-extrabold leading-tight ${
                          active ? "text-[#FF2E9B]" : "text-[#1E1B18]"
                        }`}
                      >
                        {pat.name}
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* C. Pattern Color Picker */}
            <div>
              <p className="text-[11px] font-bold text-[#4A3B32] mb-2">
                Màu Hoa Văn:
              </p>
              <div className="flex flex-wrap items-center gap-2">
                {PATTERN_COLORS.map((pc) => {
                  const active = pc.hex === patternColor;
                  return (
                    <button
                      key={pc.id}
                      type="button"
                      onClick={() => setPatternColor(pc.hex)}
                      aria-label={`Chọn màu hoa văn ${pc.name}`}
                      aria-pressed={active}
                      className={`px-3 py-1.5 rounded-full border text-[11px] font-bold flex items-center gap-1.5 transition-all ${
                        active
                          ? "border-[#FF2E9B] bg-[#FFF6FB] ring-2 ring-[#FF2E9B]/25 text-[#FF2E9B]"
                          : "border-[#FE82DE]/50 bg-white text-[#1E1B18] hover:border-[#FF2E9B]"
                      }`}
                    >
                      <span
                        className="w-3.5 h-3.5 rounded-full border border-[#FE82DE]/70"
                        style={{ backgroundColor: pc.hex }}
                      />
                      <span>{pc.name}</span>
                    </button>
                  );
                })}
              </div>
              {patternColor === "#FFFFFF" && activeFrame.hex === "#FFFFFF" && selectedPatternId !== "none" && (
                <p className="mt-1.5 text-[10.5px] font-semibold text-[#C59B27]">
                  Mẹo: Hoa văn Trắng Kem nổi bật nhất khi kết hợp nền Hồng Pastel, Xanh Ngọc hoặc Vàng Nắng.
                </p>
              )}
            </div>
          </div>

          {/* Wish Message Inputs */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
            <div>
              <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                Người nhận thiệp
              </label>
              <input
                type="text"
                maxLength={24}
                value={recipientName}
                onChange={(e) => setRecipientName(e.target.value)}
                placeholder="VD: Minh Anh / Chính Mình"
                className="w-full px-3 py-2 rounded-xl border border-[#FE82DE]/60 text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                Lời chúc điều ước
              </label>
              <input
                type="text"
                maxLength={45}
                value={wishText}
                onChange={(e) => setWishText(e.target.value)}
                placeholder="Make a wish. Take a bite."
                className="w-full px-3 py-2 rounded-xl border border-[#FE82DE]/60 text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
              />
            </div>
          </div>

          {/* Final Price & Export Card CTA */}
          <div className="pt-4 border-t border-[#FE82DE]/40 flex flex-col sm:flex-row items-center justify-between gap-3">
            <div>
              <span className="text-[11px] text-[#4A3B32] block">
                Giá bánh tham khảo ({activeSize.label}):
              </span>
              <span className="text-2xl font-black text-[#FF2E9B]">
                {activeSize.price.toLocaleString("vi-VN")} VNĐ
              </span>
            </div>

            <button
              type="button"
              onClick={() => setStoryOpen(true)}
              className="w-full sm:w-auto px-6 py-3 rounded-full wishes-btn-pink text-xs font-black inline-flex items-center justify-center gap-2 shadow-pink"
            >
              <Share2 className="w-4 h-4" />
              <span>Xuất Thiệp 9:16</span>
            </button>
          </div>
        </div>
      </div>

      <StoryCardModal
        isOpen={storyOpen}
        onClose={() => setStoryOpen(false)}
        cakeDetails={{
          cakeLabel: activeCake.label,
          imageSrc: activeCake.imageSrc,
          sizeLabel: activeSize.label,
          frameColor: activeFrame.hex,
          frameName: activeFrame.name,
          patternId: selectedPatternId,
          patternName: activePattern.name,
          patternColor,
          recipientName,
          wishText,
          price: activeSize.price,
        }}
      />
    </section>
  );
}
