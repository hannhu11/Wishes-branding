"use client";
import React, { useState } from "react";
import { ShoppingBag } from "lucide-react";
import { useCart } from "@/context/CartContext";
import {
  WishesStarIcon,
  WishesRibbonBowIcon,
  WishesCandleIcon,
  WishesCherryIcon,
  WishesLaceHeartIcon,
  WishesFlowerIcon,
  WishesScallopIcon,
  WishesCakeIcon,
} from "@/components/icons/WishesIcons";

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

type PatternId =
  | "sao-pastel"
  | "no-lua"
  | "nen-dieu-uoc"
  | "cherry-do"
  | "trai-tim-ren"
  | "hoa-nhi"
  | "vien-so"
  | "tron-toi-gian";

const CAKE_PATTERNS: { id: PatternId; label: string }[] = [
  { id: "sao-pastel", label: "Sao Pastel" },
  { id: "no-lua", label: "Nơ Lụa" },
  { id: "nen-dieu-uoc", label: "Nến Điều Ước" },
  { id: "cherry-do", label: "Cherry Đỏ" },
  { id: "trai-tim-ren", label: "Trái Tim Ren" },
  { id: "hoa-nhi", label: "Hoa Nhí" },
  { id: "vien-so", label: "Viền Sò Cổ Điển" },
  { id: "tron-toi-gian", label: "Trơn Tối Giản" },
];

const PATTERN_COLORS = [
  { id: "hong-wish", name: "Hồng WISH", hex: "#FF2E9B" },
  { id: "xanh-ngoc", name: "Xanh Ngọc", hex: "#5ECAE7" },
  { id: "vang-sao", name: "Vàng Sao", hex: "#FAF076" },
  { id: "trang-kem", name: "Trắng Kem", hex: "#FFFFFF" },
  { id: "nau-cacao", name: "Nâu Cacao", hex: "#544013" },
  { id: "den-muc", name: "Đen Mực", hex: "#1E1B18" },
];

function renderPatternChipIcon(id: PatternId, active: boolean) {
  const colorClass = active ? "text-[#FF2E9B]" : "text-[#4A3B32]";
  switch (id) {
    case "sao-pastel":
      return <WishesStarIcon size={16} className={colorClass} />;
    case "no-lua":
      return <WishesRibbonBowIcon size={16} className={colorClass} />;
    case "nen-dieu-uoc":
      return (
        <WishesCandleIcon
          size={16}
          className={colorClass}
          accentColor="#FAF076"
        />
      );
    case "cherry-do":
      return <WishesCherryIcon size={16} className={colorClass} />;
    case "trai-tim-ren":
      return <WishesLaceHeartIcon size={16} className={colorClass} />;
    case "hoa-nhi":
      return <WishesFlowerIcon size={16} className={colorClass} />;
    case "vien-so":
      return <WishesScallopIcon size={16} className={colorClass} />;
    case "tron-toi-gian":
      return <WishesCakeIcon size={16} className={colorClass} />;
  }
}

export default function CakeLab() {
  const { addItem, openCart } = useCart();

  const [selectedCakeId, setSelectedCakeId] = useState(CAKE_TEMPLATES[0].id);
  const [selectedSizeId, setSelectedSizeId] = useState(SIZES[1].id);
  const [selectedPatterns, setSelectedPatterns] = useState<PatternId[]>([
    "sao-pastel",
  ]);
  const [patternColorId, setPatternColorId] = useState(PATTERN_COLORS[0].id);
  const [recipientName, setRecipientName] = useState("");
  const [wishText, setWishText] = useState("Make a wish. Take a bite.");

  const activeCake =
    CAKE_TEMPLATES.find((c) => c.id === selectedCakeId) || CAKE_TEMPLATES[0];
  const activeSize = SIZES.find((s) => s.id === selectedSizeId) || SIZES[1];
  const activePatternColor =
    PATTERN_COLORS.find((c) => c.id === patternColorId) || PATTERN_COLORS[0];

  const isPlain = selectedPatterns.includes("tron-toi-gian");
  const selectedPatternLabels = CAKE_PATTERNS.filter((p) =>
    selectedPatterns.includes(p.id)
  ).map((p) => p.label);

  const togglePattern = (id: PatternId) => {
    if (id === "tron-toi-gian") {
      setSelectedPatterns(["tron-toi-gian"]);
      return;
    }
    setSelectedPatterns((prev) => {
      const withoutPlain = prev.filter((item) => item !== "tron-toi-gian");
      const exists = withoutPlain.includes(id);
      const next = exists
        ? withoutPlain.filter((item) => item !== id)
        : [...withoutPlain, id];
      return next.length > 0 ? next : ["tron-toi-gian"];
    });
  };

  const handleOrderCustomCake = () => {
    const cleanWish = wishText.trim() || "Make a wish. Take a bite.";
    const cleanRecipient = recipientName.trim();
    const patternNote = isPlain
      ? `Hoa văn: Trơn Tối Giản • Màu: ${activePatternColor.name}`
      : `Hoa văn: ${selectedPatternLabels.join(", ")} • Màu: ${activePatternColor.name}`;

    const noteParts = [activeSize.label, patternNote];
    if (cleanRecipient) {
      noteParts.push(`Người nhận: ${cleanRecipient}`);
    }
    noteParts.push(`Lời chúc: "${cleanWish}"`);

    const canonicalPatternIds = CAKE_PATTERNS.filter((p) =>
      selectedPatterns.includes(p.id)
    ).map((p) => p.id);
    const uniqueId = `custom-${activeCake.id}-${activeSize.id}-${canonicalPatternIds.join("+")}-${activePatternColor.id}`;

    addItem(
      {
        id: uniqueId,
        name: `Bánh Kem Custom: ${activeCake.label}`,
        nameEn: activeCake.enLabel,
        category: "custom",
        price: activeSize.price,
        imageSrc: activeCake.imageSrc,
      },
      1,
      noteParts.join(" • ")
    );

    openCart();
  };

  return (
    <section
      id="custom-studio"
      aria-label="Đặt Bánh Theo Yêu Cầu WISH"
      className="w-full max-w-[1380px] mx-auto px-4 sm:px-6 lg:px-10 py-8"
    >
      {/* Editorial Studio Header */}
      <div className="text-center max-w-3xl mx-auto mb-10 space-y-2.5">
        <div className="inline-flex items-center justify-center gap-2 px-4 py-2 min-h-[34px] rounded-full bg-[#FFEAF6] border border-[#FE82DE] text-[11px] font-black uppercase tracking-wider text-[#FF2E9B]">
          <span className="shrink-0 flex items-center justify-center">
            <WishesStarIcon size={14} className="text-[#FF2E9B]" />
          </span>
          <span className="leading-[1.15] pt-[1px]">Tiệm Bánh Thủ Công WISH</span>
        </div>

        <h1 className="font-sans font-black text-4xl sm:text-5xl text-[#FF2E9B] tracking-tight">
          Đặt Bánh
        </h1>

        <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
          Chọn màu bánh kem, kích thước, hoa văn bắt kem &amp; viết lời chúc trực tiếp lên bánh thủ công của bạn.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* LEFT COLUMN: Clean Unobstructed Cake Preview Card */}
        <div className="lg:col-span-6">
          <div className="w-full max-w-[460px] mx-auto rounded-3xl bg-[#FFEAF5] border border-[#FE82DE]/60 p-5 sm:p-6 shadow-editorial flex flex-col gap-4">
            {/* Top-left compact size pill */}
            <div className="flex items-center justify-between gap-2">
              <span className="inline-flex items-center px-3.5 py-1.5 rounded-full bg-white/95 border border-[#FE82DE]/70 text-[11px] font-black text-[#1E1B18] shadow-xs">
                {activeSize.label}
              </span>
            </div>

            {/* Clean Rounded Square White Stage — Zero Floating Icons */}
            <div className="w-full aspect-square max-w-[340px] mx-auto rounded-3xl bg-white p-5 sm:p-7 flex items-center justify-center shadow-xs">
              {activeCake.imageSrc ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={activeCake.imageSrc}
                  alt={activeCake.label}
                  className={`w-full h-full ${
                    activeCake.imageSrc.endsWith(".png")
                      ? "object-contain drop-shadow-[0_14px_18px_rgba(30,27,24,0.16)]"
                      : "object-cover rounded-2xl"
                  }`}
                />
              ) : null}
            </div>

            {/* Wish Inscription Pill */}
            <div className="w-full max-w-[340px] mx-auto px-5 py-2.5 rounded-2xl bg-white/95 border border-[#FE82DE]/70 text-center shadow-xs">
              {recipientName.trim() && (
                <p className="text-[10px] font-black uppercase tracking-wider text-[#FF2E9B] mb-0.5">
                  Thân gửi {recipientName.trim()}
                </p>
              )}
              <p className="text-xs sm:text-sm font-bold italic text-[#1E1B18] line-clamp-2 leading-snug">
                &ldquo;{wishText.trim() || "Make a wish. Take a bite."}&rdquo;
              </p>
            </div>

            {/* Baker Hand-Piped Pattern Summary Strip */}
            <div className="w-full rounded-2xl bg-white/90 border border-[#FE82DE]/50 px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-[11px]">
              <span className="font-extrabold text-[#4A3B32]">
                Ghi chú hoa văn gửi thợ bánh:
              </span>
              <span className="inline-flex items-center gap-1.5 font-black text-[#1E1B18]">
                <span
                  className="w-3 h-3 rounded-full border border-[#FE82DE]/70 shrink-0"
                  style={{ backgroundColor: activePatternColor.hex }}
                  aria-hidden="true"
                />
                <span>
                  {selectedPatternLabels.join(", ")} ({activePatternColor.name})
                </span>
              </span>
            </div>
          </div>
        </div>

        {/* RIGHT COLUMN: Exact 3-Step Custom Cake Controls */}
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
            <div className="space-y-2">
              {SIZES.map((s) => {
                const active = s.id === selectedSizeId;
                return (
                  <button
                    key={s.id}
                    type="button"
                    onClick={() => setSelectedSizeId(s.id)}
                    aria-pressed={active}
                    className={`w-full px-4 py-3 rounded-xl border text-xs font-bold flex items-center justify-between transition-colors ${
                      active
                        ? "bg-[#FF2E9B] border-[#FF2E9B] text-white shadow-sm"
                        : "bg-white border-[#FE82DE]/50 text-[#1E1B18] hover:border-[#FF2E9B]"
                    }`}
                  >
                    <span>{s.label}</span>
                    <span className={active ? "text-white" : "text-[#FF2E9B] font-black"}>
                      {s.price.toLocaleString("vi-VN")}đ
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Step 3: Choose Piping Patterns & Pattern Color */}
          <div className="space-y-4">
            <div>
              <p className="text-xs font-black uppercase tracking-wider text-[#1E1B18] mb-2.5">
                3. Chọn Hoa Văn &amp; Màu Hoa Văn
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                {CAKE_PATTERNS.map((pat) => {
                  const active = selectedPatterns.includes(pat.id);
                  return (
                    <button
                      key={pat.id}
                      type="button"
                      onClick={() => togglePattern(pat.id)}
                      aria-pressed={active}
                      className={`px-2.5 py-2.5 rounded-2xl border text-[11px] font-bold flex flex-col items-center justify-center gap-1.5 text-center transition-all ${
                        active
                          ? "bg-[#FFF0F8] border-[#FF2E9B] text-[#FF2E9B] ring-1 ring-[#FF2E9B]/25"
                          : "bg-white border-[#FE82DE]/50 text-[#1E1B18] hover:border-[#FF2E9B]"
                      }`}
                    >
                      <span className="shrink-0 flex items-center justify-center">
                        {renderPatternChipIcon(pat.id, active)}
                      </span>
                      <span className="leading-tight">{pat.label}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Pattern Color Swatches */}
            <div>
              <p className="text-[11px] font-bold text-[#4A3B32] mb-2.5">
                Màu Hoa Văn:{" "}
                <span className="font-black text-[#FF2E9B]">
                  {activePatternColor.name}
                </span>
              </p>
              <div className="flex flex-wrap items-center gap-3">
                {PATTERN_COLORS.map((pc) => {
                  const active = pc.id === patternColorId;
                  return (
                    <button
                      key={pc.id}
                      type="button"
                      onClick={() => setPatternColorId(pc.id)}
                      title={pc.name}
                      aria-label={`Chọn màu hoa văn ${pc.name}`}
                      aria-pressed={active}
                      className={`w-9 h-9 rounded-full p-0.5 transition-all flex items-center justify-center ${
                        active
                          ? "ring-2 ring-[#FF2E9B] ring-offset-2 scale-105"
                          : "border border-[#FE82DE]/60 hover:border-[#FF2E9B] hover:scale-105"
                      }`}
                    >
                      <span
                        className="w-full h-full rounded-full border border-[#FE82DE]/50 block"
                        style={{ backgroundColor: pc.hex }}
                      />
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          {/* Recipient & Wish Inputs */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
            <div>
              <label
                htmlFor="cake-recipient-input"
                className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1"
              >
                Tên người nhận
              </label>
              <input
                id="cake-recipient-input"
                type="text"
                maxLength={24}
                value={recipientName}
                onChange={(e) => setRecipientName(e.target.value)}
                placeholder="VD: Minh Anh / Chính Mình"
                className="w-full px-3 py-2 rounded-xl border border-[#FE82DE]/60 text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
              />
            </div>
            <div>
              <label
                htmlFor="cake-wish-input"
                className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1"
              >
                Lời chúc viết trên bánh
              </label>
              <input
                id="cake-wish-input"
                type="text"
                maxLength={45}
                value={wishText}
                onChange={(e) => setWishText(e.target.value)}
                placeholder="Make a wish. Take a bite."
                className="w-full px-3 py-2 rounded-xl border border-[#FE82DE]/60 text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
              />
            </div>
          </div>

          {/* Final Price & Single Primary CTA Button */}
          <div className="pt-4 border-t border-[#FE82DE]/40 flex flex-col sm:flex-row items-center justify-between gap-3">
            <div>
              <span className="text-[11px] text-[#4A3B32] block">
                Giá bánh ({activeSize.label}):
              </span>
              <span className="text-2xl font-black text-[#FF2E9B]">
                {activeSize.price.toLocaleString("vi-VN")} VNĐ
              </span>
            </div>

            <button
              type="button"
              onClick={handleOrderCustomCake}
              className="w-full sm:w-auto px-7 py-3.5 rounded-full wishes-btn-pink text-xs sm:text-sm font-black inline-flex items-center justify-center gap-2 shadow-pink"
            >
              <ShoppingBag className="w-4 h-4" />
              <span>Đặt Bánh</span>
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
