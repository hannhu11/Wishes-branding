"use client";

import React, { useMemo, useState } from "react";
import Link from "next/link";
import { ArrowRight, Check, Search, ShoppingBag, SlidersHorizontal } from "lucide-react";
import { useCart } from "@/context/CartContext";
import { PROPOSAL_PRESETS, ProposalPreset } from "@/components/cake-lab/types";
import {
  WishesCakeIcon,
  WishesCroissantIcon,
  WishesRibbonBowIcon,
  WishesStarIcon,
} from "@/components/icons/WishesIcons";

type LookbookFilter = "all" | "celebration" | "daily" | "mascot" | "coquette" | "royal";

function parseVndPrice(priceStr: string): number {
  const digits = priceStr.replace(/[^0-9]/g, "");
  const parsed = parseInt(digits, 10);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : 450000;
}

export default function ProductMenu() {
  const [activeFilter, setActiveFilter] = useState<LookbookFilter>("all");
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [showAll, setShowAll] = useState<boolean>(false);
  const [lastAdded, setLastAdded] = useState<string | null>(null);
  const { addItem, openCart, totalCount } = useCart();

  const filteredPresets = useMemo(() => {
    return PROPOSAL_PRESETS.filter((preset) => {
      if (activeFilter === "celebration" && preset.category !== "celebration") return false;
      if (activeFilter === "daily" && preset.category !== "daily") return false;
      if (
        activeFilter === "mascot" &&
        !["cat-y2k", "puppy-bow", "bunny-bow", "bear-face", "cookie-bear"].includes(preset.shape)
      ) {
        return false;
      }
      if (
        activeFilter === "coquette" &&
        preset.shape !== "heart" &&
        !preset.title.toLowerCase().includes("coquette")
      ) {
        return false;
      }
      if (
        activeFilter === "royal" &&
        !["two-tier", "rectangle"].includes(preset.shape) &&
        !preset.title.toLowerCase().includes("valrhona") &&
        !preset.title.toLowerCase().includes("crown")
      ) {
        return false;
      }

      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        return (
          preset.title.toLowerCase().includes(q) ||
          preset.subtitle.toLowerCase().includes(q) ||
          preset.description.toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [activeFilter, searchQuery]);

  const visiblePresets =
    showAll || activeFilter !== "all" || searchQuery.trim() !== ""
      ? filteredPresets
      : filteredPresets.slice(0, 12);

  const handleAddPresetToCart = (preset: ProposalPreset) => {
    addItem({
      id: preset.id,
      name: preset.title.replace(/^\d+\.\s*/, ""),
      nameEn: preset.subtitle,
      category: preset.category === "celebration" ? "cake" : "pastry",
      price: parseVndPrice(preset.price),
      imageSrc: preset.image,
      flavorNotes: [
        `Size ${preset.size}cm`,
        preset.sponge.replace("-", " "),
        preset.mousse.replace("-", " "),
      ],
    });
    setLastAdded(preset.title);
    setTimeout(() => setLastAdded(null), 2600);
  };

  const filterTabs: { key: LookbookFilter; label: string; count: number }[] = [
    { key: "all", label: "Trọn Bộ sưu tập", count: PROPOSAL_PRESETS.length },
    {
      key: "celebration",
      label: "Bánh Kem Kỷ Niệm",
      count: PROPOSAL_PRESETS.filter((p) => p.category === "celebration").length,
    },
    {
      key: "daily",
      label: "Bánh Nướng Mỗi Sáng",
      count: PROPOSAL_PRESETS.filter((p) => p.category === "daily").length,
    },
    {
      key: "mascot",
      label: "Animal Party 3D",
      count: PROPOSAL_PRESETS.filter((p) =>
        ["cat-y2k", "puppy-bow", "bunny-bow", "bear-face", "cookie-bear"].includes(p.shape)
      ).length,
    },
    {
      key: "coquette",
      label: "Trái Tim Coquette",
      count: PROPOSAL_PRESETS.filter(
        (p) => p.shape === "heart" || p.title.toLowerCase().includes("coquette")
      ).length,
    },
    {
      key: "royal",
      label: "Hoàng Gia & Valrhona",
      count: PROPOSAL_PRESETS.filter(
        (p) =>
          ["two-tier", "rectangle"].includes(p.shape) ||
          p.title.toLowerCase().includes("valrhona") ||
          p.title.toLowerCase().includes("crown")
      ).length,
    },
  ];

  return (
    <section
      id="menu"
      className="relative py-28 px-4 sm:px-6 lg:px-10 bg-[#FFF9F5] border-t border-[#544013]/10"
    >
      {/* Toast Notification */}
      {lastAdded && (
        <div className="fixed bottom-6 right-6 z-50 px-5 py-3 rounded-full bg-[#544013] text-[#FFF9F5] text-xs font-bold shadow-xl flex items-center gap-2">
          <Check className="w-4 h-4 text-[#CBDB2C]" />
          <span>Đã thêm “{lastAdded}” vào giỏ bánh!</span>
        </div>
      )}

      <div className="max-w-7xl mx-auto">
        {/* Clean Editorial Header (High Breathing Space — Zero Clutter) */}
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6 mb-12">
          <div className="max-w-2xl">
            <div className="inline-flex items-center gap-2 text-[11px] font-black uppercase tracking-[0.22em] text-[#ED3995] mb-3">
              <WishesStarIcon size={14} className="text-[#ED3995]" />
              <span>CURATED LOOKBOOK • 42 TUYỆT TÁC ĐỘC BẢN</span>
            </div>
            <h2 className="text-3xl sm:text-4xl lg:text-5xl font-black text-[#544013] font-display tracking-tight leading-[1.08]">
              Thực Đơn Nghệ Thuật Wishes.
            </h2>
            <p className="mt-3 text-sm sm:text-base text-[#544013]/70 leading-relaxed font-sans">
              42 tạo tác bánh sinh nhật điêu khắc &amp; bánh nướng bơ Pháp mỗi sáng — mỗi mẫu sở hữu hồ sơ hương vị, hình ảnh studio riêng biệt và liên thông trực tiếp với Xưởng Tùy Biến 3D.
            </p>
          </div>

          {/* Search & Cart Trigger */}
          <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
            <div className="relative">
              <Search className="w-4 h-4 text-[#544013]/40 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Tìm mèo Y2K, dâu tây, matcha..."
                className="w-full sm:w-64 pl-9 pr-4 py-2.5 rounded-full bg-white border border-[#544013]/15 text-xs font-bold text-[#544013] placeholder:text-[#544013]/35 focus:border-[#ED3995] focus:outline-none"
              />
            </div>

            <button
              type="button"
              onClick={openCart}
              className="inline-flex items-center justify-center gap-2.5 px-4 py-2.5 rounded-full bg-white border border-[#ED3995]/30 hover:border-[#ED3995] text-xs font-bold text-[#544013] hover:text-[#ED3995] transition-all shrink-0"
            >
              <span>{totalCount > 0 ? `Giỏ bánh (${totalCount})` : "Giỏ hàng rỗng"}</span>
              <span className="p-1.5 rounded-full bg-[#ED3995]/10 text-[#ED3995]">
                <ShoppingBag className="w-3.5 h-3.5" />
              </span>
            </button>
          </div>
        </div>

        {/* Filter Pills Bar */}
        <div className="flex flex-wrap items-center gap-2 pb-8 mb-10 border-b border-[#544013]/10">
          {filterTabs.map((tab) => {
            const active = activeFilter === tab.key;
            return (
              <button
                key={tab.key}
                type="button"
                onClick={() => setActiveFilter(tab.key)}
                className={`px-4 py-2 rounded-full text-xs font-bold transition-all inline-flex items-center gap-1.5 ${
                  active
                    ? "bg-[#ED3995] text-white shadow-[0_6px_18px_rgba(237,57,149,0.28)]"
                    : "bg-white text-[#544013]/75 border border-[#544013]/10 hover:border-[#ED3995]/40 hover:text-[#ED3995]"
                }`}
              >
                <span>{tab.label}</span>
                <span
                  className={`text-[10px] font-mono px-1.5 py-0.5 rounded-full ${
                    active ? "bg-white/20 text-white" : "bg-[#FFF9F5] text-[#544013]/60"
                  }`}
                >
                  {tab.count}
                </span>
              </button>
            );
          })}
        </div>

        {/* 42-Item Breathable Editorial Grid (content-visibility: auto for offscreen cards) */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
          {visiblePresets.map((preset) => {
            const isCelebration = preset.category === "celebration";
            return (
              <article
                key={preset.id}
                style={{ contentVisibility: "auto", containIntrinsicSize: "auto 420px" }}
                className="group rounded-[26px] bg-white border border-[#544013]/10 hover:border-[#ED3995]/45 transition-all duration-300 overflow-hidden flex flex-col justify-between shadow-[0_4px_20px_rgba(84,64,19,0.04)] hover:shadow-[0_14px_34px_rgba(237,57,149,0.12)]"
              >
                {/* Clean Square Studio Image Stage */}
                <div className="relative aspect-square w-full overflow-hidden bg-[#FFF3E8]">
                  <img
                    src={preset.image}
                    alt={preset.title}
                    loading="lazy"
                    decoding="async"
                    width={800}
                    height={800}
                    className="w-full h-full object-cover transition-transform duration-500 ease-out group-hover:scale-[1.04]"
                  />

                  {/* Subtle Top Category Pill */}
                  <div className="absolute top-3 left-3 right-3 flex items-center justify-between pointer-events-none">
                    <span
                      className={`px-2.5 py-1 rounded-full text-[10px] font-black uppercase tracking-wider backdrop-blur-md ${
                        isCelebration
                          ? "bg-white/90 text-[#ED3995]"
                          : "bg-[#544013]/88 text-[#FAF076]"
                      }`}
                    >
                      {isCelebration ? `Ø ${preset.size}cm` : "Daily Baked"}
                    </span>

                    <span
                      className="w-5 h-5 rounded-full border-2 border-white shadow-xs"
                      style={{ backgroundColor: preset.frostingColor }}
                      title={`Sắc kem chủ đạo: ${preset.frostingColor}`}
                    />
                  </div>
                </div>

                {/* Minimalist Editorial Card Copy & Dual Action */}
                <div className="p-5 flex-1 flex flex-col justify-between">
                  <div>
                    <div className="flex items-center gap-1.5 text-[10px] font-bold uppercase tracking-wider text-[#544013]/50">
                      {isCelebration ? (
                        <WishesCakeIcon size={12} className="text-[#ED3995]" />
                      ) : (
                        <WishesCroissantIcon size={12} className="text-[#5ECAE7]" />
                      )}
                      <span className="truncate">{preset.subtitle}</span>
                    </div>

                    <h3 className="mt-1 text-sm sm:text-[15px] font-black text-[#544013] font-display group-hover:text-[#ED3995] transition-colors line-clamp-1">
                      {preset.title}
                    </h3>

                    <p className="mt-1.5 text-xs text-[#544013]/65 leading-relaxed line-clamp-2">
                      {preset.description}
                    </p>
                  </div>

                  <div className="mt-4 pt-3.5 border-t border-[#544013]/10 flex items-center justify-between gap-2">
                    <span className="text-sm font-black text-[#544013] font-display">
                      {preset.price}
                    </span>

                    <div className="flex items-center gap-1.5">
                      <Link
                        href={`/cake-lab/?preset=${encodeURIComponent(preset.id)}`}
                        prefetch={false}
                        className="p-2 rounded-full bg-[#FFF9F5] hover:bg-[#5ECAE7] text-[#544013] hover:text-white border border-[#544013]/12 hover:border-[#5ECAE7] transition-colors"
                        title="Tùy biến mẫu này trong Phòng 3D Cake Lab"
                        aria-label={`Tùy biến 3D ${preset.title}`}
                      >
                        <SlidersHorizontal className="w-3.5 h-3.5" />
                      </Link>

                      <button
                        type="button"
                        onClick={() => handleAddPresetToCart(preset)}
                        className="px-3.5 py-2 rounded-full bg-[#ED3995] hover:bg-[#d62880] text-white text-[11px] font-black inline-flex items-center gap-1.5 transition-all"
                      >
                        <ShoppingBag className="w-3 h-3" />
                        <span>Đặt Bánh</span>
                      </button>
                    </div>
                  </div>
                </div>
              </article>
            );
          })}
        </div>

        {/* Progressive Toggle to Expand All 42 Unique Cakes */}
        {activeFilter === "all" && searchQuery.trim() === "" && filteredPresets.length > 12 && (
          <div className="mt-12 text-center">
            <button
              type="button"
              onClick={() => setShowAll((prev) => !prev)}
              className="px-7 py-3.5 rounded-full bg-white hover:bg-[#544013] text-[#544013] hover:text-[#FFF9F5] border border-[#544013]/20 text-xs sm:text-sm font-black inline-flex items-center gap-2 transition-all shadow-xs"
            >
              <WishesRibbonBowIcon size={16} className="text-[#ED3995]" />
              <span>
                {showAll
                  ? "Thu gọn danh mục (Hiển thị 12 mẫu tiêu biểu)"
                  : `Xem Trọn Bộ ${PROPOSAL_PRESETS.length} Mẫu Bánh Nghệ Thuật`}
              </span>
              <ArrowRight className={`w-4 h-4 transition-transform ${showAll ? "-rotate-90" : ""}`} />
            </button>
          </div>
        )}
      </div>
    </section>
  );
}
