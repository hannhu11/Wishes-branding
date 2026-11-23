"use client";
import React, { useState, useMemo, useEffect } from "react";
import Link from "next/link";
import {
  ShoppingBag,
  Check,
  SlidersHorizontal,
  X,
  ArrowRight,
  Plus,
  Minus,
  Images,
} from "lucide-react";
import { WISHES_PRODUCTS, WishesProduct, ProductCategory } from "@/data/wishesData";
import { useCart } from "@/context/CartContext";
import { ScallopedPriceBadge } from "@/components/PinkLaceBorder";
import { WishesStarIcon } from "@/components/icons/WishesIcons";

interface ProductMenuProps {
  initialFilter?: "all" | ProductCategory;
  initialLineId?: string | null;
  compactHomeMode?: boolean;
}

export default function ProductMenu({
  initialFilter = "all",
  initialLineId = null,
  compactHomeMode = false,
}: ProductMenuProps) {
  const [activeTab, setActiveTab] = useState<"all" | ProductCategory>(initialFilter);
  const [selectedProduct, setSelectedProduct] = useState<WishesProduct | null>(() => {
    if (!initialLineId) return null;
    return WISHES_PRODUCTS.find((p) => p.id === initialLineId) || null;
  });
  const [selectedChoices, setSelectedChoices] = useState<Record<string, Record<string, string>>>({});
  const [modalImageSrc, setModalImageSrc] = useState<string | null>(null);
  const [modalQty, setModalQty] = useState(1);
  const [justAddedId, setJustAddedId] = useState<string | null>(null);
  const { addItem, openCart } = useCart();

  useEffect(() => {
    if (!initialLineId) return;
    const found = WISHES_PRODUCTS.find((p) => p.id === initialLineId);
    if (found) {
      setSelectedProduct(found);
      setModalImageSrc(null);
      setModalQty(1);
    }
  }, [initialLineId]);

  useEffect(() => {
    if (!selectedProduct) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setSelectedProduct(null);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [selectedProduct]);

  const filteredProducts = useMemo(() => {
    if (activeTab === "all") return WISHES_PRODUCTS;
    return WISHES_PRODUCTS.filter((p) => p.category === activeTab);
  }, [activeTab]);

  // Resolve current selected choices & dynamic price/image for a product
  const getProductState = (product: WishesProduct) => {
    const productChoices = selectedChoices[product.id] || {};
    let resolvedPrice = product.basePrice;
    let resolvedImage = product.imageSrc;
    const summaryLabels: string[] = [];

    product.optionGroups.forEach((group) => {
      const chosenId = productChoices[group.label] || group.choices[0]?.id;
      const choice = group.choices.find((c) => c.id === chosenId) || group.choices[0];
      if (choice) {
        summaryLabels.push(choice.label);
        if (typeof choice.overridePrice === "number") {
          resolvedPrice = choice.overridePrice;
        }
        if (typeof choice.priceDelta === "number") {
          resolvedPrice += choice.priceDelta;
        }
        if (choice.imageSrc) {
          resolvedImage = choice.imageSrc;
        }
      }
    });

    return {
      price: resolvedPrice,
      imageSrc: resolvedImage,
      summaryNote: summaryLabels.join(" • "),
      choicesMap: productChoices,
    };
  };

  const openQuickView = (product: WishesProduct) => {
    const st = getProductState(product);
    setSelectedProduct(product);
    setModalImageSrc(st.imageSrc);
    setModalQty(1);
  };

  const handleSelectChoice = (
    product: WishesProduct,
    groupLabel: string,
    choiceId: string,
    choiceImageSrc?: string
  ) => {
    setSelectedChoices((prev) => ({
      ...prev,
      [product.id]: {
        ...(prev[product.id] || {}),
        [groupLabel]: choiceId,
      },
    }));
    if (selectedProduct?.id === product.id && choiceImageSrc) {
      setModalImageSrc(choiceImageSrc);
    }
  };

  const handleSelectThumbnail = (product: WishesProduct, imgSrc: string) => {
    setModalImageSrc(imgSrc);
    const updates: Record<string, string> = {};
    product.optionGroups.forEach((group) => {
      const match = group.choices.find((c) => c.imageSrc === imgSrc);
      if (match) {
        updates[group.label] = match.id;
      }
    });
    if (Object.keys(updates).length > 0) {
      setSelectedChoices((prev) => ({
        ...prev,
        [product.id]: {
          ...(prev[product.id] || {}),
          ...updates,
        },
      }));
    }
  };

  const handleAddToCart = (product: WishesProduct, qty = 1, customImage?: string) => {
    const state = getProductState(product);
    addItem(
      {
        id: `${product.id}-${state.summaryNote}`,
        name: `${product.displayName} (${product.viName})`,
        nameEn: product.displayName,
        category: product.category === "cakes" ? "cake" : "pastry",
        price: state.price,
        imageSrc: customImage || state.imageSrc,
      },
      qty,
      state.summaryNote
    );
    setJustAddedId(product.id);
    setTimeout(() => setJustAddedId(null), 1600);
  };

  return (
    <section
      id="menu"
      aria-label="Thực đơn bánh thủ công WISH"
      className="w-full bg-white py-14 sm:py-16 px-4 sm:px-6 lg:px-8"
    >
      <div className="max-w-6xl mx-auto">
        {/* Section Header */}
        <div className="text-center max-w-2xl mx-auto space-y-3">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#FFEAF6] border border-[#FE82DE]/60 text-[11px] font-black uppercase tracking-wider text-[#FF2E9B]">
            <WishesStarIcon size={13} className="text-[#FF2E9B]" />
            <span>Thực Đơn Tiệm Bánh • Nướng Mới Mỗi Ngày</span>
          </div>

          <h2 className="font-display text-[32px] sm:text-5xl text-[#FF2E9B] leading-tight">
            &#123; Signature Pastry Menu &#125;
          </h2>

          <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
            Bánh nướng tươi mỗi ngày gồm <strong>Baked Goods</strong> (Croissant, Cinnamon Roll, Cookie, Egg Tart) và <strong>Cakes</strong> (Big Cakes 12–16cm &amp; Small Cakes 10cm).
          </p>
        </div>

        {/* Accessible Tab Filter */}
        <div className="mt-8 flex justify-center">
          <div
            role="tablist"
            aria-label="Phân loại bánh WISH"
            className="inline-flex flex-wrap items-center justify-center gap-1 sm:gap-2 p-1.5 rounded-3xl sm:rounded-full bg-[#FFF6FB] border border-[#FE82DE]/50 max-w-full [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden"
          >
            {[
              { id: "all" as const, label: "Tất Cả" },
              { id: "baked-goods" as const, label: "Baked Goods" },
              { id: "cakes" as const, label: "Cakes (10–16cm)" },
            ].map((tab) => {
              const selected = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  role="tab"
                  aria-selected={selected}
                  onClick={() => setActiveTab(tab.id)}
                  className={`px-3 sm:px-5 py-2 rounded-full text-[11px] sm:text-xs font-extrabold whitespace-nowrap transition-colors ${
                    selected
                      ? "bg-[#FF2E9B] text-white shadow-pink"
                      : "text-[#1E1B18] hover:text-[#FF2E9B]"
                  }`}
                >
                  {tab.label}
                </button>
              );
            })}
          </div>
        </div>

        {/* 3-Column Editorial Gallery Grid on Pure White #FFFFFF */}
        <div className="mt-12 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-10">
          {filteredProducts.map((product, index) => {
            const state = getProductState(product);
            const isAdded = justAddedId === product.id;
            const badgeTone = index % 2 === 1 ? "cyan" : "pink";

            const primaryImg = state.imageSrc;
            const secondaryImg =
              product.images.find((img) => img.src !== primaryImg)?.src || null;
            const isPrimaryCutout = primaryImg.endsWith(".png");
            const isSecondaryCutout = secondaryImg ? secondaryImg.endsWith(".png") : false;

            return (
              <article
                key={product.id}
                className="group flex flex-col items-center text-center bg-white rounded-3xl p-5 border border-[#FE82DE]/40 hover:border-[#FF2E9B] shadow-editorial transition-all"
              >
                {/* Unified 4:3 Product Visual Stage + Dual-Image Hover Crossfade */}
                <div className="relative w-full aspect-[4/3] rounded-2xl border border-[#FE82DE]/40 bg-white overflow-hidden mb-4">
                  <div className="absolute top-2 left-2 z-20 pointer-events-none">
                    <ScallopedPriceBadge
                      priceText={state.price.toLocaleString("vi-VN")}
                      subText="VNĐ"
                      tone={badgeTone}
                    />
                  </div>

                  {product.images.length > 1 && (
                    <span className="absolute bottom-2.5 right-2.5 z-20 px-2.5 py-1 rounded-full bg-white/95 border border-[#FE82DE] text-[10px] font-black text-[#1E1B18] inline-flex items-center gap-1 shadow-xs pointer-events-none">
                      <Images className="w-3 h-3 text-[#FF2E9B]" />
                      <span>{product.images.length} ảnh</span>
                    </span>
                  )}

                  <button
                    type="button"
                    onClick={() => openQuickView(product)}
                    aria-label={`Xem chi tiết ${product.displayName}`}
                    className="relative w-full h-full block focus:outline-none cursor-pointer"
                  >
                    {/* Primary Image */}
                    {primaryImg ? (
                      // eslint-disable-next-line @next/next/no-img-element
                      <img
                        src={primaryImg}
                        alt={product.viName}
                        loading="lazy"
                        className={`absolute inset-0 w-full h-full transition-all duration-500 ${
                          secondaryImg
                            ? "group-hover:opacity-0 group-hover:scale-[1.04]"
                            : "group-hover:scale-[1.04]"
                        } ${
                          isPrimaryCutout
                            ? "object-contain p-4"
                            : "object-cover"
                        }`}
                      />
                    ) : null}

                    {/* Secondary Hover Crossfade Image */}
                    {secondaryImg ? (
                      // eslint-disable-next-line @next/next/no-img-element
                      <img
                        src={secondaryImg}
                        alt={`${product.viName} — góc chụp khác`}
                        loading="lazy"
                        className={`absolute inset-0 w-full h-full opacity-0 group-hover:opacity-100 group-hover:scale-[1.04] transition-all duration-500 ${
                          isSecondaryCutout
                            ? "object-contain p-4 bg-white"
                            : "object-cover"
                        }`}
                      />
                    ) : null}
                  </button>
                </div>

                {/* Title in Official Display Font + Vietnamese Name */}
                <h3 className="font-display text-3xl text-[#FF2E9B] leading-tight">
                  {product.displayName}
                </h3>
                <p className="text-xs font-extrabold text-[#1E1B18] mt-0.5">
                  {product.viName}
                </p>
                <p className="mt-2 text-xs text-[#4A3B32] leading-relaxed line-clamp-2 max-w-xs">
                  {product.shortDesc}
                </p>

                {/* Inline Quick Variant Pills (First Option Group) */}
                {product.optionGroups[0] && (
                  <div className="mt-4 w-full">
                    <p className="text-[10px] font-bold uppercase tracking-wider text-[#6E5D53] mb-1.5">
                      {product.optionGroups[0].label}:
                    </p>
                    <div className="flex flex-wrap items-center justify-center gap-1.5">
                      {product.optionGroups[0].choices.slice(0, 4).map((choice) => {
                        const activeChoice =
                          (state.choicesMap[product.optionGroups[0].label] ||
                            product.optionGroups[0].choices[0].id) === choice.id;
                        return (
                          <button
                            key={choice.id}
                            type="button"
                            onClick={() =>
                              handleSelectChoice(
                                product,
                                product.optionGroups[0].label,
                                choice.id,
                                choice.imageSrc
                              )
                            }
                            className={`px-2.5 py-1 rounded-full text-[10.5px] font-bold border transition-colors ${
                              activeChoice
                                ? "bg-[#00E5FF] border-[#1E1B18] text-[#1E1B18]"
                                : "bg-white border-[#1E1B18]/15 text-[#4A3B32] hover:border-[#FF2E9B]"
                            }`}
                          >
                            {choice.label.split(" (")[0]}
                          </button>
                        );
                      })}
                      {product.optionGroups[0].choices.length > 4 && (
                        <button
                          type="button"
                          onClick={() => openQuickView(product)}
                          className="px-2.5 py-1 rounded-full text-[10.5px] font-bold bg-[#FFF96D] border border-[#1E1B18]/40 text-[#1E1B18]"
                        >
                          +{product.optionGroups[0].choices.length - 4} lựa chọn
                        </button>
                      )}
                    </div>
                  </div>
                )}

                {/* Action Row */}
                <div className="mt-auto pt-5 w-full">
                  <div className="pt-4 border-t border-[#FE82DE]/30 w-full flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => openQuickView(product)}
                      className="px-3.5 py-2.5 rounded-full wishes-btn-outline text-[11px] inline-flex items-center justify-center gap-1.5"
                      title="Xem ảnh & Tùy chọn chi tiết"
                    >
                      <SlidersHorizontal className="w-3.5 h-3.5" />
                      <span>Chi Tiết</span>
                    </button>

                    <button
                      type="button"
                      onClick={() => handleAddToCart(product, 1)}
                      className={`flex-1 py-2.5 px-4 rounded-full text-xs font-extrabold inline-flex items-center justify-center gap-1.5 transition-all ${
                        isAdded
                          ? "bg-[#CEFF05] text-[#1E1B18] border border-[#1E1B18]"
                          : "wishes-btn-pink"
                      }`}
                    >
                      {isAdded ? (
                        <>
                          <Check className="w-4 h-4" />
                          <span>Đã Thêm Vào Túi!</span>
                        </>
                      ) : (
                        <>
                          <ShoppingBag className="w-3.5 h-3.5" />
                          <span>Thêm ({state.price.toLocaleString("vi-VN")}đ)</span>
                        </>
                      )}
                    </button>
                  </div>
                </div>
              </article>
            );
          })}
        </div>

        {/* Home CTA link to full catalog + Cart */}
        {compactHomeMode && (
          <div className="mt-12 flex flex-wrap items-center justify-center gap-4">
            <Link
              href="/menu"
              className="px-7 py-3.5 rounded-full wishes-btn-pink text-xs sm:text-sm inline-flex items-center gap-2 shadow-pink"
            >
              <span>Xem Đầy Đủ Thực Đơn &amp; Biến Thể</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
            <button
              type="button"
              onClick={openCart}
              className="px-6 py-3.5 rounded-full wishes-btn-cyan text-xs sm:text-sm inline-flex items-center gap-2 border border-[#1E1B18]/15"
            >
              <ShoppingBag className="w-4 h-4" />
              <span>Mở Giỏ Bánh Ngay</span>
            </button>
          </div>
        )}
      </div>

      {/* Product Quick-View & Multi-Image Gallery Modal */}
      {selectedProduct && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#1E1B18]/55 backdrop-blur-xs"
          role="dialog"
          aria-modal="true"
          aria-label={`Chi tiết ${selectedProduct.displayName}`}
          onClick={(e) => {
            if (e.target === e.currentTarget) setSelectedProduct(null);
          }}
        >
          <div className="relative w-full max-w-3xl bg-white rounded-3xl border-2 border-[#FE82DE] shadow-2xl overflow-hidden max-h-[92vh] flex flex-col">
            <div className="p-5 sm:p-6 border-b border-[#FE82DE]/40 flex items-center justify-between bg-[#FFF6FB]">
              <div>
                <span className="text-[10px] font-black uppercase tracking-widest text-[#FF2E9B]">
                  {selectedProduct.priceRangeLabel}
                </span>
                <h3 className="font-display text-3xl text-[#1E1B18] leading-tight">
                  {selectedProduct.displayName}
                </h3>
                <p className="text-xs font-bold text-[#4A3B32]">{selectedProduct.viName}</p>
              </div>
              <button
                type="button"
                onClick={() => setSelectedProduct(null)}
                aria-label="Đóng chi tiết bánh"
                className="p-2 rounded-full bg-white border border-[#FE82DE] text-[#1E1B18] hover:text-[#FF2E9B]"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div className="p-5 sm:p-6 overflow-y-auto space-y-5">
              {(() => {
                const st = getProductState(selectedProduct);
                const activePreview = modalImageSrc || st.imageSrc;
                const activeImgMeta = selectedProduct.images.find(
                  (im) => im.src === activePreview
                );
                const totalModalPrice = st.price * modalQty;

                return (
                  <>
                    <div className="grid grid-cols-1 sm:grid-cols-12 gap-5 items-start">
                      {/* Left Gallery Column: 4:3 Stage + Thumbnail Switcher */}
                      <div className="sm:col-span-6 space-y-2.5">
                        <div className="relative w-full aspect-[4/3] bg-white rounded-2xl border border-[#FE82DE]/50 overflow-hidden flex items-center justify-center">
                          {activePreview ? (
                            // eslint-disable-next-line @next/next/no-img-element
                            <img
                              src={activePreview}
                              alt={activeImgMeta?.alt || selectedProduct.viName}
                              className={`w-full h-full transition-all duration-300 ${
                                activePreview.endsWith(".png")
                                  ? "object-contain p-4"
                                  : "object-cover"
                              }`}
                            />
                          ) : null}
                          {activeImgMeta?.variantTag && (
                            <span className="absolute bottom-2.5 left-2.5 px-2.5 py-1 rounded-full bg-white/95 border border-[#FE82DE] text-[10px] font-black text-[#1E1B18] shadow-xs">
                              {activeImgMeta.variantTag}
                            </span>
                          )}
                        </div>

                        {selectedProduct.images.filter((im) => Boolean(im.src)).length > 1 && (
                          <div className="flex items-center gap-2 overflow-x-auto pb-1 [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden">
                            {selectedProduct.images
                              .filter((im) => Boolean(im.src))
                              .map((img) => {
                                const activeThumb = img.src === activePreview;
                                return (
                                  <button
                                    key={img.src}
                                    type="button"
                                    onClick={() => handleSelectThumbnail(selectedProduct, img.src)}
                                    aria-label={`Xem ảnh ${img.variantTag || img.alt}`}
                                    className={`relative w-16 h-12 rounded-xl overflow-hidden border-2 shrink-0 bg-white transition-all ${
                                      activeThumb
                                        ? "border-[#FF2E9B] ring-2 ring-[#FF2E9B]/25"
                                        : "border-[#FE82DE]/40 hover:border-[#FF2E9B]"
                                    }`}
                                  >
                                    {img.src ? (
                                      // eslint-disable-next-line @next/next/no-img-element
                                      <img
                                        src={img.src}
                                        alt={img.alt}
                                        className={`w-full h-full ${
                                          img.src.endsWith(".png")
                                            ? "object-contain p-1"
                                            : "object-cover"
                                        }`}
                                      />
                                    ) : null}
                                  </button>
                                );
                              })}
                          </div>
                        )}
                      </div>

                      {/* Right Info Column */}
                      <div className="sm:col-span-6 space-y-3">
                        <p className="text-xs sm:text-sm text-[#1E1B18] leading-relaxed">
                          {selectedProduct.fullDesc}
                        </p>
                        {selectedProduct.highlights && (
                          <ul className="space-y-1.5 text-xs text-[#4A3B32]">
                            {selectedProduct.highlights.map((h) => (
                              <li key={h} className="flex items-start gap-2">
                                <WishesStarIcon
                                  size={12}
                                  className="text-[#FF2E9B] shrink-0 mt-1"
                                />
                                <span>{h}</span>
                              </li>
                            ))}
                          </ul>
                        )}
                        {selectedProduct.notes && (
                          <div className="p-3 rounded-xl bg-[#FFF96D]/45 border border-[#1E1B18]/15 text-[11px] text-[#1E1B18] leading-relaxed">
                            {selectedProduct.notes[0]}
                          </div>
                        )}
                      </div>
                    </div>

                    {/* All Option Groups */}
                    <div className="space-y-4 pt-2 border-t border-[#1E1B18]/10">
                      {selectedProduct.optionGroups.map((group) => (
                        <div key={group.label}>
                          <p className="text-xs font-black uppercase tracking-wider text-[#1E1B18] mb-2">
                            {group.label}
                          </p>
                          <div className="flex flex-wrap gap-2">
                            {group.choices.map((choice) => {
                              const active =
                                (st.choicesMap[group.label] || group.choices[0].id) ===
                                choice.id;
                              return (
                                <button
                                  key={choice.id}
                                  type="button"
                                  onClick={() =>
                                    handleSelectChoice(
                                      selectedProduct,
                                      group.label,
                                      choice.id,
                                      choice.imageSrc
                                    )
                                  }
                                  className={`px-3.5 py-2 rounded-full text-xs font-bold border transition-all ${
                                    active
                                      ? "bg-[#FF2E9B] border-[#FF2E9B] text-white shadow-sm"
                                      : "bg-white border-[#1E1B18]/15 text-[#1E1B18] hover:border-[#FF2E9B]"
                                  }`}
                                >
                                  {choice.label}
                                </button>
                              );
                            })}
                          </div>
                        </div>
                      ))}
                    </div>

                    {/* Quantity Stepper + Live VND Total + Add to Box CTA */}
                    <div className="pt-4 border-t border-[#FE82DE]/40 flex flex-col sm:flex-row items-center justify-between gap-4">
                      <div className="flex items-center gap-4 w-full sm:w-auto justify-between sm:justify-start">
                        <div>
                          <span className="text-[11px] text-[#4A3B32] block max-w-xs truncate">
                            {st.summaryNote}
                          </span>
                          <span className="text-xl font-black text-[#FF2E9B]">
                            {totalModalPrice.toLocaleString("vi-VN")} VNĐ
                          </span>
                        </div>

                        <div className="flex items-center border border-[#FE82DE] rounded-full bg-[#FFF6FB] p-1">
                          <button
                            type="button"
                            onClick={() => setModalQty((q) => Math.max(1, q - 1))}
                            aria-label="Giảm số lượng"
                            className="w-7 h-7 rounded-full flex items-center justify-center hover:bg-white text-[#1E1B18] transition-colors"
                          >
                            <Minus className="w-3.5 h-3.5" />
                          </button>
                          <span className="w-8 text-center text-xs font-black text-[#1E1B18] tabular-nums">
                            {modalQty}
                          </span>
                          <button
                            type="button"
                            onClick={() => setModalQty((q) => Math.min(20, q + 1))}
                            aria-label="Tăng số lượng"
                            className="w-7 h-7 rounded-full flex items-center justify-center hover:bg-white text-[#1E1B18] transition-colors"
                          >
                            <Plus className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </div>

                      <button
                        type="button"
                        onClick={() => {
                          handleAddToCart(selectedProduct, modalQty, activePreview);
                          setSelectedProduct(null);
                          openCart();
                        }}
                        className="w-full sm:w-auto px-7 py-3 rounded-full wishes-btn-pink text-xs sm:text-sm inline-flex items-center justify-center gap-2 shadow-pink"
                      >
                        <ShoppingBag className="w-4 h-4" />
                        <span>Thêm vào hộp bánh</span>
                      </button>
                    </div>
                  </>
                );
              })()}
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
