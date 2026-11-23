"use client";
import React, { useState, useEffect } from "react";
import { ZoomIn, X, Layers, RotateCw, ShieldCheck } from "lucide-react";
import { PACKAGING_ITEMS } from "@/data/wishesData";
import {
  WishesHouseBoxIcon,
  WishesStarSpoonIcon,
  WishesStarIcon,
} from "@/components/icons/WishesIcons";

export default function PackagingUnboxing() {
  const [selectedBoxId, setSelectedBoxId] = useState(PACKAGING_ITEMS[0].id);
  const [showInterior, setShowInterior] = useState(false);
  const [zoomedImg, setZoomedImg] = useState<{ src: string; title: string } | null>(null);

  useEffect(() => {
    if (!zoomedImg) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setZoomedImg(null);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [zoomedImg]);

  const activeBox =
    PACKAGING_ITEMS.find((b) => b.id === selectedBoxId) || PACKAGING_ITEMS[0];

  return (
    <section
      aria-label="Hệ thống Hộp Bánh & Quà Tặng WISH"
      className="w-full max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-16"
    >
      {/* Header */}
      <div className="text-center max-w-2xl mx-auto space-y-3">
        <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-[#ECFDFF] border border-[#00E5FF] text-[11px] font-black uppercase tracking-wider text-[#007A8C]">
          <WishesHouseBoxIcon size={14} className="text-[#FF2E9B]" />
          <span>Hộp Quà Ngôi Nhà &amp; Phụ Kiện WISH</span>
        </div>

        <h1 className="font-display text-4xl sm:text-5xl text-[#FF2E9B]">
          Packaging &amp; Gift System
        </h1>

        <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
          Mỗi chiếc bánh từ WISH được nâng niu trong bộ hộp ngôi nhà độc quyền <strong>Size L, Size M, Size S, Túi Quà Size XS</strong> cùng <strong>Thìa Ngôi Sao</strong> xinh xắn sẵn sàng làm quà tặng.
        </p>
      </div>

      {/* Interactive Packaging Box Showcase */}
      <div className="bg-white rounded-3xl border-2 border-[#FE82DE]/60 p-6 sm:p-8 shadow-editorial">
        <div className="flex flex-wrap items-center justify-between gap-4 pb-6 border-b border-[#FE82DE]/35">
          <div>
            <span className="text-[11px] font-black uppercase tracking-widest text-[#FF2E9B]">
              01 • Bộ Sưu Tập Hộp Bánh Ngôi Nhà
            </span>
            <h2 className="text-xl sm:text-2xl font-black text-[#1E1B18] mt-1">
              {activeBox.title}
            </h2>
            <p className="text-xs text-[#4A3B32]">{activeBox.subtitle}</p>
          </div>

          <div role="tablist" aria-label="Chọn kích thước hộp" className="flex flex-wrap gap-2">
            {PACKAGING_ITEMS.map((item) => {
              const active = item.id === activeBox.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() => setSelectedBoxId(item.id)}
                  className={`px-4 py-2 rounded-full text-xs font-black transition-all ${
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

        <div className="mt-6 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <div className="lg:col-span-8">
            <button
              type="button"
              onClick={() =>
                setZoomedImg({ src: activeBox.imageSrc, title: activeBox.title })
              }
              className="group relative w-full rounded-2xl border-2 border-[#00E5FF]/50 bg-white p-3 overflow-hidden hover:border-[#FF2E9B] transition-colors block text-left"
              aria-label={`Phóng to mẫu hộp ${activeBox.code}`}
            >
              {activeBox.imageSrc ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={activeBox.imageSrc}
                  alt={activeBox.title}
                  className="w-full h-auto rounded-xl object-contain"
                />
              ) : null}
              <span className="absolute bottom-5 right-5 px-3 py-1.5 rounded-full bg-[#1E1B18] text-white text-[11px] font-bold inline-flex items-center gap-1.5 opacity-90 group-hover:bg-[#FF2E9B] transition-colors">
                <ZoomIn className="w-3.5 h-3.5" />
                <span>Phóng To Chi Tiết</span>
              </span>
            </button>
          </div>

          <div className="lg:col-span-4 space-y-4">
            {/* Interactive Flip Card: Exterior <-> Interior */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-black uppercase tracking-wider text-[#FF2E9B] flex items-center gap-1.5">
                  <Layers className="w-3.5 h-3.5" />
                  <span>{showInterior ? "Mặt Trong Hộp" : "Mặt Ngoài Hộp"}</span>
                </span>
                <button
                  type="button"
                  onClick={() => setShowInterior((v) => !v)}
                  className="px-3 py-1 rounded-full bg-[#FFEAF6] hover:bg-[#FF2E9B] text-[#FF2E9B] hover:text-white border border-[#FE82DE] text-[11px] font-black inline-flex items-center gap-1 transition-colors"
                >
                  <RotateCw className="w-3 h-3" />
                  <span>{showInterior ? "Xem Mặt Ngoài" : "Lật Mặt Trong"}</span>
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
                  aria-label="Lật thẻ xem mặt ngoài và mặt trong bao bì"
                  className="relative w-full min-h-[195px] cursor-pointer transition-transform duration-500 motion-reduce:transition-none"
                  style={{
                    transformStyle: "preserve-3d",
                    transform: showInterior ? "rotateY(180deg)" : "rotateY(0deg)",
                  }}
                >
                  {/* Front: Exterior */}
                  <div
                    className="absolute inset-0 rounded-2xl bg-[#FFF6FB] border-2 border-[#FE82DE]/70 p-4 flex flex-col justify-between"
                    style={{ backfaceVisibility: "hidden" }}
                  >
                    <div>
                      <p className="text-[10px] font-black uppercase tracking-widest text-[#FF2E9B]">
                        Mặt Ngoài • {activeBox.code}
                      </p>
                      <p className="text-xs font-bold text-[#1E1B18] mt-1.5 leading-relaxed">
                        {activeBox.highlights[0]}
                      </p>
                    </div>
                    <p className="text-[10.5px] font-semibold text-[#4A3B32] border-t border-[#FE82DE]/40 pt-2">
                      Nhấn để lật xem chi tiết bên trong hộp ↻
                    </p>
                  </div>

                  {/* Back: Interior */}
                  <div
                    className="absolute inset-0 rounded-2xl bg-[#ECFDFF] border-2 border-[#00E5FF] p-4 flex flex-col justify-between"
                    style={{
                      backfaceVisibility: "hidden",
                      transform: "rotateY(180deg)",
                    }}
                  >
                    <div>
                      <p className="text-[10px] font-black uppercase tracking-widest text-[#007A8C]">
                        Mặt Trong • {activeBox.code}
                      </p>
                      <p className="text-xs font-bold text-[#1E1B18] mt-1.5 leading-relaxed">
                        {activeBox.highlights[1] || activeBox.highlights[0]}
                      </p>
                      {activeBox.highlights[2] && (
                        <p className="text-[11px] text-[#4A3B32] mt-1.5 leading-relaxed">
                          {activeBox.highlights[2]}
                        </p>
                      )}
                    </div>
                    <p className="text-[10.5px] font-semibold text-[#007A8C] border-t border-[#00E5FF]/40 pt-2">
                      Nhấn để lật lại mặt ngoài ↺
                    </p>
                  </div>
                </div>
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-[#FFF6FB] border border-[#FE82DE]/60 space-y-2">
              <div className="flex items-center gap-2 text-xs font-black uppercase tracking-wider text-[#FF2E9B]">
                <WishesStarIcon size={13} className="text-[#FF2E9B]" />
                <span>Đặc Điểm Hộp {activeBox.code}</span>
              </div>
              <ul className="space-y-1.5 text-[11.5px] text-[#1E1B18] leading-relaxed">
                {activeBox.highlights.map((h) => (
                  <li key={h} className="flex items-start gap-2">
                    <WishesStarIcon
                      size={11}
                      className="text-[#FF2E9B] shrink-0 mt-1"
                    />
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
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#FFF96D] border border-[#1E1B18] text-[10px] font-black uppercase tracking-wider text-[#1E1B18]">
            <WishesStarSpoonIcon size={13} />
            <span>Quà Tặng Độc Quyền Từ WISH</span>
          </span>
          <h2 className="font-display text-3xl sm:text-4xl text-[#FF2E9B]">
            Star-Handle Spoon
          </h2>
          <p className="text-sm font-extrabold text-[#1E1B18]">
            Thìa Ngôi Sao Dập Nổi Logo WISH
          </p>
          <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
            Phụ kiện quà tặng đi kèm mỗi đơn hàng Big Cakes &amp; Combo bánh ngọt. Thiết kế tay cầm ngôi sao 5 cánh đục rỗng xinh xắn kết hợp thân thìa dập nổi tinh xảo để bạn lưu giữ làm kỷ niệm.
          </p>
        </div>

        <div className="lg:col-span-7">
          <button
            type="button"
            onClick={() =>
              setZoomedImg({
                src: "/assets/packaging/gift-star-spoon.png?v=31",
                title: "Thìa Ngôi Sao Độc Quyền WISH",
              })
            }
            className="w-full bg-white rounded-2xl border border-[#FE82DE] p-3 hover:border-[#FF2E9B] transition-colors overflow-hidden"
          >
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/assets/packaging/gift-star-spoon.png?v=31"
              alt="Thìa Ngôi Sao WISH"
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
            <span>03 • Thiệp Chúc &amp; Chuẩn Đóng Gói Tận Tâm</span>
          </span>
          <h2 className="font-display text-3xl sm:text-4xl text-[#1E1B18] mt-1">
            Gift Stationery &amp; Care
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <button
            type="button"
            onClick={() =>
              setZoomedImg({
                src: "/assets/packaging/cip-folder.png?v=31",
                title: "Bộ Kẹp Thiệp & Hướng Dẫn Thưởng Thức WISH",
              })
            }
            className="group bg-white rounded-3xl border border-[#FE82DE]/60 hover:border-[#FF2E9B] p-4 shadow-editorial text-left transition-all"
          >
            <div className="rounded-2xl overflow-hidden border border-[#1E1B18]/10 bg-[#FFF6FB] mb-3">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/assets/packaging/cip-folder.png?v=31"
                alt="Bộ kẹp thiệp WISH"
                loading="lazy"
                className="w-full h-44 object-contain group-hover:scale-[1.03] transition-transform"
              />
            </div>
            <h3 className="text-sm font-black text-[#1E1B18]">Kẹp Thiệp Mái Ngôi Nhà</h3>
            <p className="text-xs text-[#4A3B32] mt-1">
              Thiết kế họa tiết cửa tiệm mái hồng &amp; viền sao giữ thiệp chúc và hóa đơn gọn gàng.
            </p>
          </button>

          <button
            type="button"
            onClick={() =>
              setZoomedImg({
                src: "/assets/packaging/cip-envelope.png?v=31",
                title: "Phong Bì Thư Quà Tặng WISH",
              })
            }
            className="group bg-white rounded-3xl border border-[#FE82DE]/60 hover:border-[#FF2E9B] p-4 shadow-editorial text-left transition-all"
          >
            <div className="rounded-2xl overflow-hidden border border-[#1E1B18]/10 bg-[#FFF6FB] mb-3">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/assets/packaging/cip-envelope.png?v=31"
                alt="Phong bì thư WISH"
                loading="lazy"
                className="w-full h-44 object-contain group-hover:scale-[1.03] transition-transform"
              />
            </div>
            <h3 className="text-sm font-black text-[#1E1B18]">Phong Bì Lời Chúc Pastel</h3>
            <p className="text-xs text-[#4A3B32] mt-1">
              Tặng kèm miễn phí trong mọi đơn quà tặng để bạn gửi gắm lời nhắn yêu thương.
            </p>
          </button>

          <div className="bg-[#ECFDFF] rounded-3xl border-2 border-[#00E5FF] p-5 flex flex-col justify-between space-y-3">
            <div className="space-y-2">
              <div className="w-10 h-10 rounded-xl bg-white border border-[#00E5FF] flex items-center justify-center text-[#007A8C]">
                <ShieldCheck className="w-5 h-5" />
              </div>
              <h3 className="text-sm font-black text-[#1E1B18]">
                Chuẩn Giao Bánh An Toàn
              </h3>
              <p className="text-xs text-[#4A3B32] leading-relaxed">
                Bánh kem được cố định đế chống trượt và kèm đá gel giữ lạnh suốt quá trình giao nội thành TP.HCM; bánh quy &amp; tart trứng đóng khay riêng giữ trọn độ giòn.
              </p>
            </div>
            <p className="text-[11px] font-bold text-[#007A8C]">
              Miễn phí giao hàng cho đơn từ 200.000đ • Phan Huy Ích, Gò Vấp
            </p>
          </div>
        </div>
      </div>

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
                type="button"
                onClick={() => setZoomedImg(null)}
                aria-label="Đóng phóng to"
                className="p-2 rounded-full bg-[#FFF6FB] text-[#1E1B18] hover:text-[#FF2E9B]"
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
