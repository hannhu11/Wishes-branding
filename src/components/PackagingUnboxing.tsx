"use client";
import React, { useState, useEffect, useRef } from "react";
import { ZoomIn, X, Layers, RotateCw } from "lucide-react";
import { PACKAGING_ITEMS } from "@/data/wishesData";
import { WishesStarIcon } from "@/components/icons/WishesIcons";
import { useLanguage } from "@/context/LanguageContext";

const STORYBOARD_SRC = "/assets/packaging/packaging-storyboard-showcase.png?v=50";
const VIEW_TABS = [
  { id: "collection", vi: "Bộ Sưu Tập Hộp", en: "Box Collection" },
  { id: "storyboard", vi: "Storyboard & 3D Showcase", en: "Storyboard & 3D Showcase" },
] as const;

export default function PackagingUnboxing() {
  const { lang } = useLanguage();
  const L = (vi: string, en: string) => (lang === "vi" ? vi : en);
  const STORYBOARD_TITLE = L("Storyboard & Boutique Lookbook WISH", "WISH Storyboard & Boutique Lookbook");
  const STORYBOARD_ALT = L(
    "Bảng tổng hợp 3 hồi TVC Sweetcore WISH và phối cảnh 3D tiệm bánh Gò Vấp, quầy vitrine cùng bộ sưu tập bao bì.",
    "WISH Pastry 3-act storyboard with 3D renders of the storefront, pastry counter and couture packaging line-up",
  );
  const [selectedBoxId, setSelectedBoxId] = useState(PACKAGING_ITEMS[0].id);
  const [showInterior, setShowInterior] = useState(false);
  const [view, setView] = useState<"collection" | "storyboard">("collection");
  const [zoomedImg, setZoomedImg] = useState<{ src: string; title: string } | null>(null);

  const closeBtnRef = useRef<HTMLButtonElement>(null);
  const lastFocusedRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (!zoomedImg) return;
    // A11y: move focus into the dialog, trap Tab inside, restore focus on close.
    lastFocusedRef.current = document.activeElement as HTMLElement | null;
    closeBtnRef.current?.focus();
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setZoomedImg(null);
      if (e.key === "Tab") {
        e.preventDefault();
        closeBtnRef.current?.focus();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => {
      window.removeEventListener("keydown", onKeyDown);
      lastFocusedRef.current?.focus?.();
    };
  }, [zoomedImg]);

  const focusRing =
    "focus:outline-none focus-visible:ring-2 focus-visible:ring-[#FF2E9B] focus-visible:ring-offset-2";

  const onTabKeyDown = (e: React.KeyboardEvent<HTMLButtonElement>, index: number) => {
    const last = PACKAGING_ITEMS.length - 1;
    let next = -1;
    if (e.key === "ArrowRight" || e.key === "ArrowDown") next = index === last ? 0 : index + 1;
    else if (e.key === "ArrowLeft" || e.key === "ArrowUp") next = index === 0 ? last : index - 1;
    else if (e.key === "Home") next = 0;
    else if (e.key === "End") next = last;
    if (next < 0) return;
    e.preventDefault();
    setSelectedBoxId(PACKAGING_ITEMS[next].id);
    document.getElementById(`pkg-tab-${PACKAGING_ITEMS[next].id}`)?.focus();
  };

  const activeBox =
    PACKAGING_ITEMS.find((b) => b.id === selectedBoxId) || PACKAGING_ITEMS[0];
  const HL = lang === "vi" ? activeBox.highlights : activeBox.highlightsEn;

  return (
    <section
      aria-label={L("Hệ thống Hộp Bánh & Quà Tặng WISH", "WISH Cake Box & Gift Packaging System")}
      className="w-full max-w-[1380px] mx-auto px-4 sm:px-6 lg:px-10 py-8 space-y-16"
    >
      {/* Header */}
      <div className="text-center max-w-2xl mx-auto space-y-3">
        <h1 className="font-display text-4xl sm:text-5xl text-[#FF2E9B]">
          Packaging &amp; Gift System
        </h1>

        <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
          {L(
            "Từng chiếc bánh đều được WISH nâng niu và chăm chút cẩn thận, để mỗi lần trao đi đều là một món quà ngọt ngào và đầy yêu thương.",
            "Every cake is handled with care at WISH, so each time you give one it arrives as a sweet, heartfelt gift.",
          )}
        </p>
      </div>

      {/* View switch: box collection <-> storyboard & 3D boutique lookbook */}
      <div
        role="tablist"
        aria-label={L("Chọn chế độ xem bao bì", "Choose packaging view")}
        className="flex flex-wrap justify-center gap-2"
      >
        {VIEW_TABS.map((t) => {
          const active = view === t.id;
          return (
            <button
              key={t.id}
              id={`pkg-view-${t.id}`}
              type="button"
              role="tab"
              aria-selected={active}
              aria-controls={`pkg-view-panel-${t.id}`}
              tabIndex={active ? 0 : -1}
              onClick={() => setView(t.id)}
              onKeyDown={(e) => {
                if (e.key === "ArrowRight" || e.key === "ArrowLeft" || e.key === "Home" || e.key === "End") {
                  e.preventDefault();
                  const next = VIEW_TABS.find((x) => x.id !== t.id) || t;
                  setView(next.id);
                  document.getElementById(`pkg-view-${next.id}`)?.focus();
                }
              }}
              className={`min-h-[48px] px-6 rounded-full text-xs sm:text-sm font-black transition-colors ${focusRing} ${
                active
                  ? "bg-[#1E1B18] text-white"
                  : "bg-white text-[#1E1B18] border-2 border-[#FE82DE] hover:border-[#FF2E9B]"
              }`}
            >
              {lang === "vi" ? t.vi : t.en}
            </button>
          );
        })}
      </div>

      {view === "storyboard" ? (
        <div
          id="pkg-view-panel-storyboard"
          role="tabpanel"
          aria-labelledby="pkg-view-storyboard"
          className="space-y-4"
        >
          <button
            type="button"
            onClick={() =>
              setZoomedImg({ src: STORYBOARD_SRC, title: STORYBOARD_TITLE })
            }
            aria-label={`${L("Phóng to", "Zoom in")} ${STORYBOARD_TITLE}`}
            className={`group relative w-full rounded-3xl border-2 border-[#00E5FF]/50 bg-white p-3 overflow-hidden hover:border-[#FF2E9B] transition-colors block text-left ${focusRing}`}
          >
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={STORYBOARD_SRC}
              alt={STORYBOARD_ALT}
              className="w-full h-auto rounded-2xl object-contain"
            />
            <span className="absolute bottom-6 right-6 px-3 py-1.5 rounded-full bg-[#1E1B18] text-white text-[11px] font-bold inline-flex items-center gap-1.5 group-hover:bg-[#C81473] transition-colors">
              <ZoomIn className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{L("Phóng To Chi Tiết", "Zoom In")}</span>
            </span>
          </button>
          <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed text-center max-w-2xl mx-auto">
            {L(
              "Hành trình 3 chặng — Tired to Sweet, Whimsical Craft, Sweet Revenge — và không gian tiệm bánh 3D Gò Vấp cùng hệ bao bì couture.",
              "A 3-act journey — Tired to Sweet, Whimsical Craft, Sweet Revenge — plus the 3D Gò Vấp boutique and the couture packaging system.",
            )}
          </p>
        </div>
      ) : (
      <div id="pkg-view-panel-collection" role="tabpanel" aria-labelledby="pkg-view-collection" className="space-y-16">
      {/* Interactive Packaging Box Showcase */}
      <div className="bg-white rounded-3xl border-2 border-[#FE82DE]/60 p-6 sm:p-8 shadow-editorial">
        <div className="flex flex-wrap items-center justify-between gap-4 pb-6 border-b border-[#FE82DE]/35">
          <div>
            <span className="text-[11px] font-black uppercase tracking-widest text-[#FF2E9B]">
              {L("Bộ Sưu Tập Hộp Bánh Ngôi Nhà", "The Dollhouse Cake Box Collection")}
            </span>
            <h2 className="text-xl sm:text-2xl font-black text-[#1E1B18] mt-1">
              {L(activeBox.title, activeBox.titleEn)}
            </h2>
            <p className="text-xs text-[#4A3B32]">{L(activeBox.subtitle, activeBox.subtitleEn)}</p>
          </div>

          <div role="tablist" aria-label={L("Chọn kích thước hộp", "Choose box size")} className="flex flex-wrap gap-2">
            {PACKAGING_ITEMS.map((item, index) => {
              const active = item.id === activeBox.id;
              return (
                <button
                  key={item.id}
                  id={`pkg-tab-${item.id}`}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  aria-controls="pkg-tabpanel"
                  tabIndex={active ? 0 : -1}
                  onClick={() => setSelectedBoxId(item.id)}
                  onKeyDown={(e) => onTabKeyDown(e, index)}
                  className={`min-h-[48px] min-w-[48px] px-5 py-2 rounded-full text-xs font-black transition-all ${focusRing} ${
                    active
                      ? "bg-[#FF2E9B] text-white shadow-pink"
                      : "bg-[#FFF6FB] text-[#1E1B18] border border-[#FE82DE] hover:border-[#FF2E9B]"
                  }`}
                >
                  {item.code}
                </button>
              );
            })}
          </div>
        </div>

        <div
          id="pkg-tabpanel"
          role="tabpanel"
          aria-labelledby={`pkg-tab-${activeBox.id}`}
          className="mt-6 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center"
        >
          <div className="lg:col-span-8">
            <button
              type="button"
              onClick={() =>
                setZoomedImg({ src: activeBox.imageSrc, title: L(activeBox.title, activeBox.titleEn) })
              }
              className={`group relative w-full rounded-2xl border-2 border-[#00E5FF]/50 bg-white p-3 overflow-hidden hover:border-[#FF2E9B] transition-colors block text-left ${focusRing}`}
              aria-label={`${L("Phóng to mẫu hộp", "Zoom in on box")} ${activeBox.code}`}
            >
              {activeBox.imageSrc ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={activeBox.imageSrc}
                  alt={L(activeBox.imageAlt, activeBox.imageAltEn)}
                  className="w-full h-auto rounded-xl object-contain"
                />
              ) : null}
              <span className="absolute bottom-5 right-5 px-3 py-1.5 rounded-full bg-[#1E1B18] text-white text-[11px] font-bold inline-flex items-center gap-1.5 opacity-90 group-hover:bg-[#FF2E9B] transition-colors">
                <ZoomIn className="w-3.5 h-3.5" />
                <span>{L("Phóng To Chi Tiết", "Zoom In")}</span>
              </span>
            </button>
          </div>

          <div className="lg:col-span-4 space-y-4">
            {/* Interactive Flip Card: Exterior <-> Interior */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-black uppercase tracking-wider text-[#FF2E9B] flex items-center gap-1.5">
                  <Layers className="w-3.5 h-3.5" />
                  <span>{showInterior ? L("Mặt Trong Hộp", "Inside the Box") : L("Mặt Ngoài Hộp", "Outside the Box")}</span>
                </span>
                <button
                  type="button"
                  onClick={() => setShowInterior((v) => !v)}
                  aria-pressed={showInterior}
                  className={`min-h-[48px] px-4 py-1 rounded-full bg-[#FFEAF6] hover:bg-[#FF2E9B] text-[#C81473] hover:text-white border border-[#FE82DE] text-[11px] font-black inline-flex items-center gap-1 transition-colors ${focusRing}`}
                >
                  <RotateCw className="w-3 h-3" />
                  <span>{showInterior ? L("Xem Mặt Ngoài", "View Outside") : L("Lật Mặt Trong", "Flip Inside")}</span>
                </button>
              </div>

              <div style={{ perspective: "1000px" }} className="w-full">
                <div
                  onClick={() => setShowInterior((v) => !v)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      setShowInterior((v) => !v);
                    }
                  }}
                  aria-label={L("Lật thẻ xem mặt ngoài và mặt trong bao bì", "Flip card to see the outside and inside of the box")}
                  aria-pressed={showInterior}
                  className={`grid w-full cursor-pointer rounded-2xl transition-transform duration-500 motion-reduce:transition-none ${focusRing}`}
                  style={{
                    transformStyle: "preserve-3d",
                    transform: showInterior ? "rotateY(180deg)" : "rotateY(0deg)",
                  }}
                >
                  {/* Front: Exterior */}
                  <div
                    className="col-start-1 row-start-1 rounded-2xl bg-[#FFF6FB] border-2 border-[#FE82DE]/70 p-4 flex flex-col justify-between gap-3"
                    style={{ backfaceVisibility: "hidden" }}
                    aria-hidden={showInterior}
                  >
                    <div>
                      <p className="text-[10px] font-black uppercase tracking-widest text-[#FF2E9B]">
                        {L("Mặt Ngoài", "Outside")} • {activeBox.code}
                      </p>
                      <p className="text-xs font-bold text-[#1E1B18] mt-1.5 leading-relaxed">
                        {HL[0]}
                      </p>
                    </div>
                    <p className="text-[10.5px] font-semibold text-[#4A3B32] border-t border-[#FE82DE]/40 pt-2">
                      {L("Nhấn để lật xem chi tiết bên trong hộp ↻", "Tap to flip and see inside the box ↻")}
                    </p>
                  </div>

                  {/* Back: Interior */}
                  <div
                    className="col-start-1 row-start-1 rounded-2xl bg-[#ECFDFF] border-2 border-[#00E5FF] p-4 flex flex-col justify-between gap-3"
                    style={{
                      backfaceVisibility: "hidden",
                      transform: "rotateY(180deg)",
                    }}
                    aria-hidden={!showInterior}
                  >
                    <div>
                      <p className="text-[10px] font-black uppercase tracking-widest text-[#007A8C]">
                        {L("Mặt Trong", "Inside")} • {activeBox.code}
                      </p>
                      <p className="text-xs font-bold text-[#1E1B18] mt-1.5 leading-relaxed">
                        {HL[1] || HL[0]}
                      </p>
                    </div>
                    <p className="text-[10.5px] font-semibold text-[#007A8C] border-t border-[#00E5FF]/40 pt-2">
                      {L("Nhấn để lật lại mặt ngoài ↺", "Tap to flip back to the outside ↺")}
                    </p>
                  </div>
                </div>
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-[#FFF6FB] border border-[#FE82DE]/60 space-y-2">
              <div className="text-xs font-black uppercase tracking-wider text-[#FF2E9B]">
                <span>{L("Đặc Điểm Hộp", "Box Details")} {activeBox.code}</span>
              </div>
              <ul className="space-y-1.5 text-[11.5px] text-[#1E1B18] leading-relaxed">
                {HL.map((h) => (
                  <li key={h} className="flex items-start gap-2">
                    <span className="h-[1.45em] inline-flex items-center shrink-0">
                      <WishesStarIcon size={11} className="text-[#FF2E9B]" />
                    </span>
                    <span>{h}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </div>

      {/* Exclusive Gift: Star Spoon */}
      <div
        id="spoon"
        className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center bg-[#FFF6FB] rounded-3xl border-2 border-[#FE82DE] p-6 sm:p-8"
      >
        <div className="lg:col-span-5 space-y-3">
          <span className="text-[11px] font-black uppercase tracking-widest text-[#FF2E9B] block">
            {L("Quà Tặng Độc Quyền Từ WISH", "An Exclusive Gift From WISH")}
          </span>
          <h2 className="font-display text-3xl sm:text-4xl text-[#FF2E9B]">
            Star-Handle Spoon
          </h2>
          <p className="text-sm font-extrabold text-[#1E1B18]">
            {L("Thìa Ngôi Sao Dập Nổi Logo WISH", "Embossed WISH Star Spoon")}
          </p>
          <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
            {L(
              "Phụ kiện quà tặng đi kèm mỗi đơn hàng Big Cakes & Combo bánh ngọt. Thiết kế tay cầm ngôi sao 5 cánh đục rỗng xinh xắn kết hợp thân thìa dập nổi tinh xảo để bạn lưu giữ làm kỷ niệm.",
              "A gift accessory included with every Big Cakes & combo order. A hollow 5-point star handle meets a finely embossed spoon neck, made to keep as a memento.",
            )}
          </p>
        </div>

        <div className="lg:col-span-7">
          <button
            type="button"
            onClick={() =>
              setZoomedImg({
                src: "/assets/packaging/gift-star-spoon.png?v=50",
                title: L("Thìa Ngôi Sao Độc Quyền WISH", "WISH Exclusive Star Spoon"),
              })
            }
            aria-label={L("Phóng to Thìa Ngôi Sao WISH", "Zoom in on the WISH Star Spoon")}
            className={`w-full bg-white rounded-2xl border border-[#FE82DE] p-3 hover:border-[#FF2E9B] transition-colors overflow-hidden ${focusRing}`}
          >
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/assets/packaging/gift-star-spoon.png?v=50"
              alt={L("Bản vẽ trực giao 2 góc nhìn thìa inox 304 mạ gương đầu ngôi sao (138 mm) cùng túi nhung hồng rút dây và huy hiệu sáp vàng.", "Two-view orthographic drawing of the 304 mirror-chrome star-handle spoon (138 mm) with a pink velvet drawstring pouch and gold wax seal.")}
              className="w-full h-auto rounded-xl object-contain"
            />
          </button>
        </div>
      </div>

      {/* Gift Cards & Bakery Packaging Care */}
      <div id="gift-cards" className="space-y-6">
        <div className="text-center max-w-xl mx-auto">
          <span className="text-[11px] font-black uppercase tracking-widest text-[#007A8C] inline-flex items-center gap-1.5">
            <WishesStarIcon size={14} className="text-[#FF2E9B]" />
            <span>{L("Thiệp Chúc & Chuẩn Đóng Gói Tận Tâm", "Greeting Cards & Careful Packing")}</span>
          </span>
          <h2 className="font-display text-3xl sm:text-4xl text-[#1E1B18] mt-1">
            Gift Stationery &amp; Care
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <button
            type="button"
            onClick={() =>
              setZoomedImg({
                src: "/assets/packaging/cip-folder.png?v=50",
                title: L("Folder Đựng Thiệp & Hướng Dẫn Thưởng Thức WISH", "WISH Card & Serving-Guide Folder"),
              })
            }
            className={`group bg-white rounded-3xl border border-[#FE82DE]/60 hover:border-[#FF2E9B] p-4 shadow-editorial text-left transition-all ${focusRing}`}
          >
            <div className="rounded-2xl overflow-hidden border border-[#1E1B18]/10 bg-white mb-3">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/assets/packaging/cip-folder.png?v=50"
                alt={L("Bìa hồ sơ A4 sọc xanh cyan kết hợp danh thiếp ngôi nhà sao đồng bộ logo uốn lượn WISH Slide 21–22.", "A4 cyan-striped folder with a matching star-house business card and the curly WISH logo (Slides 21–22).")}
                loading="lazy"
                className="w-full h-48 object-contain group-hover:scale-[1.03] transition-transform"
              />
            </div>
            <h3 className="text-sm font-black text-[#1E1B18]">Folder</h3>
            <p className="text-xs text-[#4A3B32] mt-1">
              {L(
                "Folder sọc cyan với túi thiệp ngôi nhà viền ren sò & khóa ngôi sao, giữ thiệp chúc và hóa đơn gọn gàng.",
                "A cyan striped folder with a scalloped house pocket and star closure that keeps greeting cards and receipts tidy.",
              )}
            </p>
          </button>

          <button
            type="button"
            onClick={() =>
              setZoomedImg({
                src: "/assets/packaging/cip-envelope.png?v=50",
                title: L("Bao Thư Quà Tặng WISH", "WISH Gift Envelope"),
              })
            }
            className={`group bg-white rounded-3xl border border-[#FE82DE]/60 hover:border-[#FF2E9B] p-4 shadow-editorial text-left transition-all ${focusRing}`}
          >
            <div className="rounded-2xl overflow-hidden border border-[#1E1B18]/10 bg-white mb-3">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/assets/packaging/cip-envelope.png?v=50"
                alt={L("Khuôn trải 4 cánh bao thư quà tặng DL (22x11 cm) nắp ren sò xanh cyan kèm lót nhà sọc hồng và seal W-Star.", "Unfolded 4-flap DL gift envelope (22x11 cm) with a cyan scalloped flap, pink striped house liner and W-Star seal.")}
                loading="lazy"
                className="w-full h-48 object-contain group-hover:scale-[1.03] transition-transform"
              />
            </div>
            <h3 className="text-sm font-black text-[#1E1B18]">{L("Bao Thư", "Envelope")}</h3>
            <p className="text-xs text-[#4A3B32] mt-1">
              {L(
                "Tặng kèm miễn phí trong mọi đơn quà tặng để bạn gửi gắm lời nhắn yêu thương.",
                "Included free with every gift order so you can send a heartfelt message.",
              )}
            </p>
          </button>
        </div>
      </div>

      </div>
      )}

      {/* Lightbox Zoom Modal */}
      {zoomedImg && (
        <div
          className="fixed inset-0 z-50 bg-[#1E1B18]/75 backdrop-blur-xs flex items-center justify-center p-4"
          role="dialog"
          aria-modal="true"
          aria-label={zoomedImg.title}
          onClick={() => setZoomedImg(null)}
        >
          <div
            className="relative max-w-5xl w-full bg-white rounded-3xl p-4 sm:p-6 border-2 border-[#FE82DE] shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between pb-3 mb-3 border-b border-[#FE82DE]/40">
              <h3 className="text-sm sm:text-base font-black text-[#1E1B18]">
                {zoomedImg.title}
              </h3>
              <button
                ref={closeBtnRef}
                type="button"
                onClick={() => setZoomedImg(null)}
                aria-label={L("Đóng phóng to", "Close zoom")}
                className={`min-h-[48px] min-w-[48px] inline-flex items-center justify-center rounded-full bg-[#FFF6FB] text-[#1E1B18] hover:text-[#C81473] ${focusRing}`}
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            {zoomedImg.src ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img
                src={zoomedImg.src}
                alt={zoomedImg.title}
                className="w-full max-h-[75vh] object-contain rounded-xl"
              />
            ) : null}
          </div>
        </div>
      )}
    </section>
  );
}
