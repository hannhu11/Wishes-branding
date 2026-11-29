"use client";
import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { ShoppingBag, X, Plus, Minus, ChevronDown, Check } from "lucide-react";
import {
  STOREFRONT_MENU_ITEMS,
  MENU_SHELF_SECTIONS,
  WishesProduct,
  MenuShelfId,
} from "@/data/wishesData";
import { useCart } from "@/context/CartContext";
import { useLanguage } from "@/context/LanguageContext";
import { WishesStarIcon } from "@/components/icons/WishesIcons";
import { handleSafeImageError } from "@/lib/cartMigration";

interface ProductMenuProps {
  initialFilter?: "all" | MenuShelfId;
  initialLineId?: string | null;
  compactHomeMode?: boolean;
}

const LEGACY_LINE_ALIASES: Record<string, string> = {
  "big-cakes": "signature-banoffee-20cm",
  "big-cat-white": "signature-banoffee-20cm",
  "big-cat-black": "signature-banoffee-20cm",
  "signature-banoffee-20cm-ribbon": "signature-banoffee-20cm",
  "small-cakes": "banoffee-tux-cat-10cm",
  "small-cat-black": "banoffee-tux-cat-10cm",
  "small-cat-white": "mewi-cheesecake-12cm",
  cookie: "wishes-cookie",
  "egg-tart": "tart",
  croissant: "cinnamon-roll",
  "combo-tra-chieu": "combo-3-tart",
  "combo-gau-que": "wishes-cookie",
  "combo-tu-thuong": "combo-3-tart",
  "combo-tiec-ngot": "wishes-cookie",
};

export default function ProductMenu({
  initialFilter = "all",
  initialLineId = null,
  compactHomeMode = false,
}: ProductMenuProps) {
  const { lang } = useLanguage();
  const { addItem, openCart } = useCart();

  const [activeTab, setActiveTab] = useState<"all" | MenuShelfId>(initialFilter);
  const [selectedProduct, setSelectedProduct] = useState<WishesProduct | null>(() => {
    if (!initialLineId) return null;
    const mappedId = LEGACY_LINE_ALIASES[initialLineId] || initialLineId;
    return STOREFRONT_MENU_ITEMS.find((p) => p.id === mappedId) || null;
  });
  const [selectedChoices, setSelectedChoices] = useState<Record<string, Record<string, string>>>({});
  const [modalImageSrc, setModalImageSrc] = useState<string | null>(null);
  const [modalQty, setModalQty] = useState(1);
  const [isAddedToCart, setIsAddedToCart] = useState(false);

  const modalDialogRef = useRef<HTMLDialogElement>(null);
  const pointerDownOutsideRef = useRef(false);
  const addedTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const clearAddedTimer = () => {
    if (addedTimerRef.current) {
      clearTimeout(addedTimerRef.current);
      addedTimerRef.current = null;
    }
  };

  // Clear confirmation timer & feedback on unmount / modal close / product change
  useEffect(() => {
    setIsAddedToCart(false);
    return () => {
      clearAddedTimer();
    };
  }, [selectedProduct?.id]);

  // Support deep link /menu?line=...
  useEffect(() => {
    if (!initialLineId) return;
    const mappedId = LEGACY_LINE_ALIASES[initialLineId] || initialLineId;
    const found = STOREFRONT_MENU_ITEMS.find((p) => p.id === mappedId);
    if (found) {
      setSelectedProduct(found);
      setModalImageSrc(found.imageSrc);
      setModalQty(1);
    }
  }, [initialLineId]);

  // Open / close native <dialog> declaratively + pre-warm gallery & variant images
  useEffect(() => {
    const dialog = modalDialogRef.current;
    if (!dialog) return;
    if (selectedProduct) {
      if (!dialog.open) {
        dialog.showModal();
      }
      if (typeof window !== "undefined") {
        const urls = new Set<string>();
        selectedProduct.images.forEach((im) => im.src && urls.add(im.src));
        selectedProduct.optionGroups.forEach((g) =>
          g.choices.forEach((c) => c.imageSrc && urls.add(c.imageSrc))
        );
        urls.forEach((url) => {
          const preload = new window.Image();
          preload.src = url;
        });
      }
    } else if (dialog.open) {
      dialog.close();
    }
  }, [selectedProduct]);

  const closeQuickView = () => {
    clearAddedTimer();
    setIsAddedToCart(false);
    setSelectedProduct(null);
  };

  // Resolve active choices, computed VND price, size label & image for a product
  const getProductState = (product: WishesProduct) => {
    const productChoices = selectedChoices[product.id] || {};
    let resolvedPrice = product.basePrice;
    let resolvedImage = product.imageSrc;
    let activeSizeToken: string | null = null;
    const summaryLabels: string[] = [];

    product.optionGroups.forEach((group) => {
      const chosenId = productChoices[group.label] || group.choices[0]?.id;
      const choice = group.choices.find((c) => c.id === chosenId) || group.choices[0];
      if (choice) {
        summaryLabels.push(
          lang === "en" && choice.labelEn ? choice.labelEn : choice.label
        );
        const sizeMatch = choice.label.match(/ø\d+cm/);
        if (sizeMatch) {
          activeSizeToken = sizeMatch[0];
        }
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

    const baseCardTitle =
      lang === "vi"
        ? product.cardTitle || product.viName
        : product.cardTitleEn || product.displayName;
    const resolvedTitle = activeSizeToken
      ? baseCardTitle.replace(/ø\d+cm/, activeSizeToken)
      : baseCardTitle;

    return {
      price: resolvedPrice,
      imageSrc: resolvedImage,
      resolvedTitle,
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
    choiceId: string
  ) => {
    const group = product.optionGroups.find((g) => g.label === groupLabel);
    const chosen = group?.choices.find((c) => c.id === choiceId);
    setSelectedChoices((prev) => ({
      ...prev,
      [product.id]: {
        ...(prev[product.id] || {}),
        [groupLabel]: choiceId,
      },
    }));
    if (selectedProduct?.id === product.id && chosen?.imageSrc) {
      setModalImageSrc(chosen.imageSrc);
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

  const addProductFromModal = (
    product: WishesProduct,
    qty: number,
    previewImg?: string
  ) => {
    const state = getProductState(product);
    const resolvedSizeMatch = state.summaryNote.match(/ø\d+cm/);
    const cartTitleVi =
      resolvedSizeMatch && product.cardTitle
        ? product.cardTitle.replace(/ø\d+cm/, resolvedSizeMatch[0])
        : product.cardTitle || `${product.displayName} (${product.viName})`;
    const cartTitleEn =
      resolvedSizeMatch && product.cardTitleEn
        ? product.cardTitleEn.replace(/ø\d+cm/, resolvedSizeMatch[0])
        : product.cardTitleEn || product.displayName;
    addItem(
      {
        id: state.summaryNote ? `${product.id}-${state.summaryNote}` : product.id,
        name: cartTitleVi,
        nameEn: cartTitleEn,
        category:
          product.category === "cakes"
            ? "cake"
            : product.category === "combo"
              ? "gift"
              : "pastry",
        price: state.price,
        imageSrc: previewImg || state.imageSrc,
      },
      qty,
      state.summaryNote || undefined
    );
  };

  const handleAddToCartFromModal = (
    product: WishesProduct,
    qty: number,
    previewImg?: string
  ) => {
    addProductFromModal(product, qty, previewImg);
    clearAddedTimer();
    setIsAddedToCart(true);
    addedTimerRef.current = setTimeout(() => {
      setIsAddedToCart(false);
      addedTimerRef.current = null;
    }, 1200);
  };

  const handleBuyFromModal = (
    product: WishesProduct,
    qty: number,
    previewImg?: string
  ) => {
    addProductFromModal(product, qty, previewImg);
    closeQuickView();
    openCart();
  };

  // Safari fallback for light dismiss via pointer position
  const isPointerOutsideDialog = (e: React.PointerEvent<HTMLDialogElement>) => {
    const dialog = modalDialogRef.current;
    if (!dialog) return false;
    const rect = dialog.getBoundingClientRect();
    return (
      e.clientX < rect.left ||
      e.clientX > rect.right ||
      e.clientY < rect.top ||
      e.clientY > rect.bottom
    );
  };

  const visibleShelves =
    activeTab === "all"
      ? MENU_SHELF_SECTIONS
      : MENU_SHELF_SECTIONS.filter((s) => s.id === activeTab);

  const filterTabs: { id: "all" | MenuShelfId; labelVi: string; labelEn: string }[] = [
    { id: "all", labelVi: "Tất Cả", labelEn: "All" },
    { id: "cakes-big", labelVi: "Bánh Kem - Bánh Sinh Nhật", labelEn: "Celebration Cakes" },
    { id: "cakes-small", labelVi: "Bánh Kem Nhỏ", labelEn: "Petite Cakes" },
    { id: "combo", labelVi: "Combo", labelEn: "Combos" },
    { id: "baked-goods", labelVi: "Bánh Nướng", labelEn: "Daily Bakes" },
  ];

  return (
    <section
      id="menu"
      aria-label={lang === "vi" ? "Thực đơn bánh thủ công WISH" : "WISH Artisan Pastry Menu"}
      className="w-full bg-white py-12 sm:py-16 px-4 sm:px-6 lg:px-10"
    >
      <div className="max-w-[1380px] mx-auto space-y-12 sm:space-y-14">
        {/* Minimalist Category Filter Bar */}
        <div className="flex justify-center">
          <div
            role="tablist"
            aria-label={lang === "vi" ? "Phân loại thực đơn WISH" : "WISH menu categories"}
            className="inline-flex flex-wrap items-center justify-center gap-1.5 sm:gap-2 p-1.5 rounded-2xl sm:rounded-full bg-[#FFF7FA] border border-[#FE82DE]/45 max-w-full"
          >
            {filterTabs.map((tab) => {
              const selected = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  role="tab"
                  aria-selected={selected}
                  onClick={() => setActiveTab(tab.id)}
                  className={`px-3.5 sm:px-5 py-2 rounded-full text-[11px] sm:text-xs font-extrabold whitespace-nowrap transition-colors ${
                    selected
                      ? "bg-[#FF2E9B] text-white shadow-xs"
                      : "text-[#4A3B32] hover:text-[#FF2E9B]"
                  }`}
                >
                  {lang === "vi" ? tab.labelVi : tab.labelEn}
                </button>
              );
            })}
          </div>
        </div>

        {/* Curated Adaptive Shelves (2-col balanced when 2 items, 3-col when 3, 4-col when 4) */}
        <div className="space-y-14 sm:space-y-16">
          {visibleShelves.map((shelf) => {
            const shelfItems = STOREFRONT_MENU_ITEMS.filter(
              (item) => item.shelfId === shelf.id
            );
            const gridColsClass =
              shelfItems.length === 2
                ? "grid grid-cols-1 sm:grid-cols-2 max-w-[820px] mx-auto gap-x-6 gap-y-8 sm:gap-x-8 sm:gap-y-10"
                : shelfItems.length === 3
                  ? "grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-3 gap-x-5 gap-y-8 sm:gap-x-7 sm:gap-y-10"
                  : "grid grid-cols-2 lg:grid-cols-4 gap-x-4 gap-y-8 sm:gap-x-6 sm:gap-y-10";

            return (
              <div key={shelf.id} id={shelf.id} className="scroll-mt-28">
                {/* Editorial Shelf Header: Script Display Title + Crisp Vietnamese/English Heading */}
                <div className="text-center mb-8 sm:mb-10">
                  <p className="font-display text-3xl sm:text-4xl lg:text-[42px] text-[#FF2E9B] leading-tight">
                    {shelf.displayTitle}
                  </p>
                  <h2 className="text-xs sm:text-[13px] font-black uppercase tracking-[0.18em] text-[#C81473] mt-1">
                    {lang === "vi" ? shelf.titleVi : shelf.titleEn}
                  </h2>
                  <div
                    aria-hidden="true"
                    className="w-8 h-[1.5px] bg-[#FE82DE] mx-auto mt-2.5"
                  />
                  {shelf.id === "cakes-big" ? (
                    <div className="mt-3 flex justify-center">
                      <p className="inline-flex flex-wrap items-center justify-center gap-x-2 gap-y-1 px-4 py-1.5 rounded-full bg-[#FFF7FA] border border-[#FE82DE]/60 text-[11px] sm:text-xs font-semibold text-[#C81473]">
                        {lang === "vi" ? shelf.subtitleVi : shelf.subtitleEn}
                      </p>
                    </div>
                  ) : (
                    !compactHomeMode && (
                      <p className="text-xs text-[#6E5D53] mt-2">
                        {lang === "vi" ? shelf.subtitleVi : shelf.subtitleEn}
                      </p>
                    )
                  )}
                </div>

                {/* Adaptive Clutter-Free Product Grid */}
                <div className={gridColsClass}>
                  {shelfItems.map((product) => {
                    const state = getProductState(product);
                    const primaryImg = state.imageSrc;
                    const secondaryImg =
                      product.images.find((im) => im.src !== primaryImg)?.src || null;
                    const isPrimaryCutout = primaryImg.endsWith(".png");
                    const isSecondaryCutout = secondaryImg
                      ? secondaryImg.endsWith(".png")
                      : false;
                    const displayTitle = state.resolvedTitle;

                    return (
                      <article key={product.id} className="group flex flex-col">
                        <button
                          type="button"
                          onClick={() => openQuickView(product)}
                          aria-label={`${displayTitle} — ${state.price.toLocaleString("vi-VN")}đ`}
                          className="w-full text-center focus:outline-none focus-visible:ring-2 focus-visible:ring-[#FF2E9B] rounded-xl cursor-pointer"
                        >
                          {/* Clean Square Image Stage */}
                          <div className="relative w-full aspect-square bg-[#E8EAED] rounded-xl border border-[#F3DCE7] group-hover:border-[#FF2E9B] transition-colors duration-300 overflow-hidden">
                            {/* Hover-Only Status Badge (Hidden cleanly at rest on homepage) */}
                            {product.statusTag && (
                              <span
                                className={`absolute top-2.5 right-2.5 z-20 px-2 py-0.5 rounded-sm text-[9.5px] font-black uppercase tracking-wider shadow-xs opacity-0 translate-y-1 group-hover:opacity-100 group-hover:translate-y-0 transition-all duration-200 pointer-events-none ${
                                  product.statusTag === "NEW IN"
                                    ? "bg-white text-[#C81473]"
                                    : "bg-white text-[#007A8C]"
                                }`}
                              >
                                {product.statusTag}
                              </span>
                            )}

                            {product.comboPairImages ? (
                              /* Clean Symmetric Twin Square Diptych for COMBO items (zero aspect squishing) */
                              <div className="w-full h-full bg-[#FFF8FB] flex items-center justify-center p-3 sm:p-4 transition-transform duration-500 group-hover:scale-[1.03]">
                                <div className="grid grid-cols-2 gap-2.5 w-full">
                                  <div className="aspect-square bg-[#E8EAED] rounded-xl border border-[#F2DCE6] overflow-hidden shadow-xs">
                                    {/* eslint-disable-next-line @next/next/no-img-element */}
                                    <img
                                      src={product.comboPairImages[0]}
                                      alt={`${displayTitle} — 1`}
                                      onError={(e) => handleSafeImageError(e)}
                                      className="w-full h-full object-cover object-center"
                                    />
                                  </div>
                                  <div className="aspect-square bg-[#E8EAED] rounded-xl border border-[#F2DCE6] overflow-hidden shadow-xs">
                                    {/* eslint-disable-next-line @next/next/no-img-element */}
                                    <img
                                      src={product.comboPairImages[1]}
                                      alt={`${displayTitle} — 2`}
                                      onError={(e) => handleSafeImageError(e)}
                                      className="w-full h-full object-cover object-center"
                                    />
                                  </div>
                                </div>
                              </div>
                            ) : (
                              <>
                                {/* Primary Image */}
                                {/* eslint-disable-next-line @next/next/no-img-element */}
                                <img
                                  src={primaryImg}
                                  alt={displayTitle}
                                  onError={(e) => handleSafeImageError(e)}
                                  className={`absolute inset-0 w-full h-full transition-all duration-500 ${
                                    secondaryImg
                                      ? "group-hover:opacity-0 group-hover:scale-[1.04]"
                                      : "group-hover:scale-[1.04]"
                                  } ${
                                    isPrimaryCutout
                                      ? "object-contain p-5 sm:p-7"
                                      : "object-cover"
                                  }`}
                                />

                                {/* Secondary Hover Crossfade Image */}
                                {secondaryImg && (
                                  // eslint-disable-next-line @next/next/no-img-element
                                  <img
                                    src={secondaryImg}
                                    alt={`${displayTitle} — hover view`}
                                    onError={(e) => handleSafeImageError(e)}
                                    className={`absolute inset-0 w-full h-full opacity-0 group-hover:opacity-100 group-hover:scale-[1.04] transition-all duration-500 ${
                                      isSecondaryCutout
                                        ? "object-contain p-5 sm:p-7 bg-[#FFF8FB]"
                                        : "object-cover"
                                    }`}
                                  />
                                )}
                              </>
                            )}
                          </div>

                          {/* Minimal Typography Beneath Photo: Strictly Name + Size & Price */}
                          <div className="pt-3.5 px-1 space-y-1">
                            <h3 className="text-xs sm:text-[13.5px] font-semibold text-[#1E1B18] group-hover:text-[#FF2E9B] transition-colors leading-snug line-clamp-2">
                              {displayTitle}
                            </h3>
                            <p className="text-xs sm:text-[13px] font-medium text-[#6E5D53] tabular-nums">
                              {state.price.toLocaleString("vi-VN")}đ
                            </p>
                          </div>
                        </button>
                      </article>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* 2-Column Boutique Native <dialog> Product Detail Modal (Single clean scrollbar) */}
      <dialog
        ref={modalDialogRef}
        {...({ closedby: "any" } as Record<string, string>)}
        aria-labelledby="wish-product-modal-title"
        onClose={() => {
          clearAddedTimer();
          setIsAddedToCart(false);
          setSelectedProduct(null);
        }}
        onPointerDown={(e) => {
          pointerDownOutsideRef.current = isPointerOutsideDialog(e);
        }}
        onPointerUp={(e) => {
          if (pointerDownOutsideRef.current && isPointerOutsideDialog(e)) {
            closeQuickView();
          }
          pointerDownOutsideRef.current = false;
        }}
        className="backdrop:bg-[#1E1B18]/50 backdrop:backdrop-blur-xs bg-white rounded-3xl border border-[#FE82DE]/70 shadow-[0_24px_60px_-14px_rgba(30,27,24,0.28)] p-0 m-auto max-w-4xl w-[calc(100%-24px)] sm:w-full max-h-[88vh] overflow-y-auto overscroll-contain focus:outline-none"
      >
        {selectedProduct &&
          (() => {
            const st = getProductState(selectedProduct);
            const activePreview = modalImageSrc || st.imageSrc;
            const activeImgMeta = selectedProduct.images.find(
              (im) => im.src === activePreview
            );
            const totalModalPrice = st.price * modalQty;
            const titleText = st.resolvedTitle;
            const descText =
              lang === "en" && selectedProduct.fullDescEn
                ? selectedProduct.fullDescEn
                : selectedProduct.fullDesc;

            return (
              <div className="relative w-full">
                {/* Close Icon Button */}
                <button
                  type="button"
                  onClick={closeQuickView}
                  aria-label={lang === "vi" ? "Đóng chi tiết bánh" : "Close details"}
                  className="sticky top-3 float-right mr-3 mt-3 z-30 p-2 rounded-full bg-white/95 border border-[#F0D9E6] text-[#1E1B18] hover:border-[#FF2E9B] hover:text-[#FF2E9B] transition-colors shadow-xs"
                >
                  <X className="w-5 h-5" />
                </button>

                <div className="p-5 sm:p-8 lg:p-10 grid grid-cols-1 md:grid-cols-12 gap-7 lg:gap-10 items-start clear-both">
                  {/* Left Column (~55% / 6 cols): Square Showcase + Horizontal Thumbnails */}
                  <div className="md:col-span-6 space-y-3">
                    <div className="relative w-full aspect-square bg-[#E8EAED] rounded-2xl border border-[#F3DCE7] overflow-hidden flex items-center justify-center">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img
                        key={activePreview}
                        src={activePreview}
                        alt={
                          (lang === "en" && activeImgMeta?.altEn) ||
                          activeImgMeta?.alt ||
                          titleText
                        }
                        fetchPriority="high"
                        onError={(e) => handleSafeImageError(e)}
                        className={`w-full h-full transition-all duration-300 ${
                          activePreview.endsWith(".png")
                            ? "object-contain p-6 sm:p-8"
                            : "object-cover"
                        }`}
                      />
                    </div>

                    {/* Crisp Horizontal Thumbnail Strip */}
                    {selectedProduct.images.filter((im) => Boolean(im.src)).length > 1 && (
                      <div className="flex items-center gap-2.5 overflow-x-auto pb-1 [scrollbar-width:none] [-ms-overflow-style:none] [&::-webkit-scrollbar]:hidden">
                        {selectedProduct.images
                          .filter((im) => Boolean(im.src))
                          .map((img) => {
                            const activeThumb = img.src === activePreview;
                            const thumbAlt =
                              lang === "en" && img.altEn ? img.altEn : img.alt;
                            const thumbTag =
                              lang === "en" && img.variantTagEn
                                ? img.variantTagEn
                                : img.variantTag;
                            return (
                              <button
                                key={img.src}
                                type="button"
                                onClick={() =>
                                  handleSelectThumbnail(selectedProduct, img.src)
                                }
                                aria-label={`Xem ảnh ${thumbTag || thumbAlt}`}
                                className={`relative w-16 h-16 rounded-xl overflow-hidden border-2 shrink-0 bg-[#E8EAED] transition-all ${
                                  activeThumb
                                    ? "border-[#FF2E9B] ring-2 ring-[#FF2E9B]/20"
                                    : "border-[#F0D9E6] hover:border-[#FF2E9B]"
                                }`}
                              >
                                {/* eslint-disable-next-line @next/next/no-img-element */}
                                <img
                                  src={img.src}
                                  alt={thumbAlt}
                                  onError={(e) => handleSafeImageError(e)}
                                  className={`w-full h-full ${
                                    img.src.endsWith(".png")
                                      ? "object-contain p-1.5"
                                      : "object-cover"
                                  }`}
                                />
                              </button>
                            );
                          })}
                      </div>
                    )}
                  </div>

                  {/* Right Column (~45% / 6 cols): Minimal Boutique Controls */}
                  <div className="md:col-span-6 space-y-5">
                    <div className="space-y-1.5">
                      {selectedProduct.statusTag && (
                        <span className="inline-block text-[10px] font-black uppercase tracking-[0.18em] text-[#FF2E9B]">
                          {selectedProduct.statusTag} • WISH PASTRY
                        </span>
                      )}
                      <h1
                        id="wish-product-modal-title"
                        className="text-xl sm:text-2xl font-bold text-[#1E1B18] leading-snug"
                      >
                        {titleText}
                      </h1>
                      <p className="text-lg font-extrabold text-[#FF2E9B] tabular-nums">
                        {st.price.toLocaleString("vi-VN")}đ
                      </p>
                    </div>

                    {/* Quantity Stepper (- 1 +) & Clean Full-Width Select Dropdowns */}
                    <div className="space-y-3.5">
                      <div className="flex items-center justify-between gap-3">
                        <span className="text-[11px] font-black uppercase tracking-wider text-[#6E5D53]">
                          {lang === "vi" ? "Số lượng" : "Quantity"}
                        </span>
                        <div className="inline-flex items-center border border-[#E8D5DF] rounded-xl bg-white">
                          <button
                            type="button"
                            onClick={() => setModalQty((q) => Math.max(1, q - 1))}
                            aria-label={lang === "vi" ? "Giảm số lượng" : "Decrease quantity"}
                            className="w-10 h-10 flex items-center justify-center text-[#1E1B18] hover:text-[#FF2E9B] transition-colors"
                          >
                            <Minus className="w-3.5 h-3.5" />
                          </button>
                          <span className="w-10 text-center text-xs font-black text-[#1E1B18] tabular-nums">
                            {modalQty}
                          </span>
                          <button
                            type="button"
                            onClick={() => setModalQty((q) => Math.min(20, q + 1))}
                            aria-label={lang === "vi" ? "Tăng số lượng" : "Increase quantity"}
                            className="w-10 h-10 flex items-center justify-center text-[#1E1B18] hover:text-[#FF2E9B] transition-colors"
                          >
                            <Plus className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </div>

                      {selectedProduct.optionGroups.map((group) => {
                        const selectId = `select-${selectedProduct.id}-${group.label.replace(/\s+/g, "-")}`;
                        const currentVal =
                          st.choicesMap[group.label] || group.choices[0]?.id || "";
                        return (
                          <div key={group.label} className="space-y-1.5">
                            <label
                              htmlFor={selectId}
                              className="block text-[11px] font-black uppercase tracking-wider text-[#6E5D53]"
                            >
                              {lang === "en" && group.labelEn
                                ? group.labelEn
                                : group.label}
                            </label>
                            <div className="relative">
                              <select
                                id={selectId}
                                value={currentVal}
                                onChange={(e) =>
                                  handleSelectChoice(
                                    selectedProduct,
                                    group.label,
                                    e.target.value
                                  )
                                }
                                className="w-full min-h-[44px] appearance-none pl-3.5 pr-10 py-2.5 rounded-xl border border-[#E8D5DF] bg-white text-xs sm:text-[13px] font-semibold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none transition-colors cursor-pointer"
                              >
                                {group.choices.map((choice) => (
                                  <option key={choice.id} value={choice.id}>
                                    {lang === "en" && choice.labelEn
                                      ? choice.labelEn
                                      : choice.label}
                                  </option>
                                ))}
                              </select>
                              <ChevronDown
                                aria-hidden="true"
                                className="w-4 h-4 text-[#FF2E9B] pointer-events-none absolute right-3.5 top-1/2 -translate-y-1/2"
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>

                    {/* Balanced 2-Button CTA Pair: Add to Cart + Buy Now */}
                    <div className="space-y-2.5">
                      <div className="grid grid-cols-1 lg:grid-cols-2 gap-2.5 pt-1">
                        <button
                          type="button"
                          onClick={() =>
                            handleAddToCartFromModal(selectedProduct, modalQty, activePreview)
                          }
                          className="w-full min-h-[46px] py-3 px-3 rounded-xl bg-white border-2 border-[#D4167A] text-[#D4167A] hover:bg-[#FFF5FA] transition-colors text-[11px] font-black uppercase tracking-normal whitespace-nowrap inline-flex items-center justify-center gap-1.5"
                        >
                          {isAddedToCart ? (
                            <>
                              <Check className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                              <span>
                                {lang === "vi" ? "ĐÃ THÊM VÀO GIỎ" : "ADDED TO CART"}
                              </span>
                            </>
                          ) : (
                            <>
                              <Plus className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                              <span>
                                {lang === "vi" ? "THÊM VÀO GIỎ HÀNG" : "ADD TO CART"}
                              </span>
                            </>
                          )}
                        </button>

                        <button
                          type="button"
                          onClick={() =>
                            handleBuyFromModal(selectedProduct, modalQty, activePreview)
                          }
                          className="w-full min-h-[46px] py-3 px-3 rounded-xl wishes-btn-pink text-[11px] font-black uppercase tracking-normal whitespace-nowrap inline-flex items-center justify-center gap-1.5 shadow-pink"
                        >
                          <ShoppingBag className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
                          <span className="tabular-nums">
                            {lang === "vi"
                              ? `MUA NGAY • ${totalModalPrice.toLocaleString("vi-VN")}đ`
                              : `BUY NOW • ${totalModalPrice.toLocaleString("vi-VN")} VND`}
                          </span>
                        </button>
                      </div>

                      <p className="sr-only" aria-live="polite" role="status">
                        {isAddedToCart
                          ? lang === "vi"
                            ? `Đã thêm ${modalQty} ${titleText} vào giỏ hàng.`
                            : `Added ${modalQty} ${titleText} to cart.`
                          : ""}
                      </p>

                      {selectedProduct.category === "cakes" && (
                        <div className="text-center">
                          <Link
                            href="/cake-lab"
                            onClick={closeQuickView}
                            className="inline-flex items-center gap-1.5 text-[11px] font-bold text-[#FF2E9B] hover:underline"
                          >
                            <span>
                              {lang === "vi"
                                ? "Muốn vẽ hoa văn & viết lời chúc riêng? → Đặt Bánh Theo Yêu Cầu"
                                : "Want custom piped motifs & cake message? → Order Custom Cake"}
                            </span>
                          </Link>
                        </div>
                      )}
                    </div>

                    {/* Clean Description Section */}
                    <div className="pt-4 border-t border-[#F3DCE7] space-y-1.5">
                      <p className="text-[11px] font-black uppercase tracking-widest text-[#1E1B18]">
                        {lang === "vi" ? "Mô Tả" : "Description"}
                      </p>
                      <p className="text-xs sm:text-[13px] text-[#4A3B32] leading-relaxed">
                        {descText}
                      </p>
                    </div>

                    {/* Accessible Native <details> Accordion (No headings inside <summary>) */}
                    <details className="group/acc pt-3 border-t border-[#F3DCE7]">
                      <summary className="flex items-center justify-between py-2 cursor-pointer text-[11px] font-black uppercase tracking-widest text-[#1E1B18] hover:text-[#FF2E9B] transition-colors">
                        <span>
                          {lang === "vi" ? "Hương Vị & Bảo Quản" : "Flavors & Care"}
                        </span>
                        <span
                          aria-hidden="true"
                          className="text-base font-bold text-[#FF2E9B] leading-none group-open/acc:rotate-45 transition-transform duration-200"
                        >
                          +
                        </span>
                      </summary>
                      <div className="pt-2 pb-1 space-y-2.5">
                        {((lang === "en" && selectedProduct.highlightsEn) ||
                          selectedProduct.highlights) && (
                          <ul className="space-y-1.5 text-xs text-[#4A3B32]">
                            {((lang === "en" && selectedProduct.highlightsEn) ||
                              selectedProduct.highlights ||
                              []
                            ).map((h) => (
                              <li key={h} className="flex items-start gap-2">
                                <span className="h-[1.45em] inline-flex items-center shrink-0">
                                  <WishesStarIcon
                                    size={12}
                                    className="text-[#FF2E9B]"
                                  />
                                </span>
                                <span>{h}</span>
                              </li>
                            ))}
                          </ul>
                        )}
                        {((lang === "en" && selectedProduct.notesEn) ||
                          selectedProduct.notes) && (
                          <p className="border-0 bg-transparent p-0 rounded-none text-[11px] text-[#6B5B63] leading-relaxed mt-2">
                            {
                              ((lang === "en" && selectedProduct.notesEn) ||
                                selectedProduct.notes ||
                                [])[0]
                            }
                          </p>
                        )}
                      </div>
                    </details>
                  </div>
                </div>
              </div>
            );
          })()}
      </dialog>
    </section>
  );
}
