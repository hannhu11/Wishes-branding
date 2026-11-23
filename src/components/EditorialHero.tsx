"use client";
import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import gsap from "gsap";
import { ChevronLeft, ChevronRight, Pause, Play, ArrowRight } from "lucide-react";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";
import { WishesStarIcon } from "@/components/icons/WishesIcons";

interface HeroSlide {
  id: string;
  tag: string;
  headline: string;
  subHeadline: string;
  description: string;
  ctaLabel: string;
  ctaHref: string;
  mainImage: string;
  secondaryImage: string;
  accentBadge: string;
}

const HERO_SLIDES: HeroSlide[] = [
  {
    id: "make-a-wish",
    tag: "Tiệm Bánh Thủ Công • Nướng Tươi Mỗi Ngày",
    headline: "Make a Wish. Take a Bite.",
    subHeadline: "Điều ước ngọt ngào bắt đầu từ một chiếc bánh nhỏ",
    description:
      "Thưởng thức Croissant ngàn lớp, Cinnamon Roll cốm sao, Cookie Gấu đắp chăn, Egg Tart 8 vị và Bánh Kem Mèo nghệ thuật tại Gò Vấp.",
    ctaLabel: "Khám Phá Thực Đơn",
    ctaHref: "/menu",
    mainImage: "/assets/products/croissant-pink.png",
    secondaryImage: "/assets/products/cake-cat-white.png",
    accentBadge: "55.000đ – 450.000đ",
  },
  {
    id: "visual-cakes",
    tag: "Bánh Kem Tạo Hình • Nghệ Thuật Thủ Công",
    headline: "Sweet Art Cakes",
    subHeadline: "Big Cakes (12cm & 16cm) • Small Cakes (10cm Daily)",
    description:
      "Bánh kem tạo hình chú mèo độc bản phủ kem tươi và sao pastel, sẵn sàng cùng cốt Cheesecake, Tiramisu, Red Velvet hoặc Custom theo yêu cầu.",
    ctaLabel: "Khám Phá Thực Đơn",
    ctaHref: "/menu",
    mainImage: "/assets/products/cake-cat-white.png",
    secondaryImage: "/assets/products/cake-cat-black.png",
    accentBadge: "75.000đ – 450.000đ",
  },
  {
    id: "bear-cookies",
    tag: "Bánh Quy Tạo Hình • Quà Tặng Ngọt Ngào",
    headline: "Playful Bear Cookies",
    subHeadline: "Đa dạng kết cấu: giòn tan, giòn rụm đến mềm dẻo",
    description:
      "Những chú gấu nhỏ đắp chăn xanh hồng, cookie sô-cô-la muối biển và ngôi sao vàng bơ Pháp — món quà nhỏ nhắn làm bừng sáng cả ngày dài.",
    ctaLabel: "Khám Phá Thực Đơn",
    ctaHref: "/menu",
    mainImage: "/assets/products/cookie-bear-blanket.png",
    secondaryImage: "/assets/products/cookie-star-swirl.png",
    accentBadge: "20.000đ – 50.000đ",
  },
  {
    id: "sweet-revenge",
    tag: "Niềm Vui Tự Thưởng • Every Day Pastry",
    headline: "Treat Yourself Today",
    subHeadline: "Màn trả thù ngọt ngào của người lớn",
    description:
      "Bạn không cần lý do hay dịp đặc biệt để tự thưởng cho bản thân. Ăn bánh khi vui, khi buồn, khi mệt hay chỉ đơn giản là lúc lên cơn thèm.",
    ctaLabel: "Khám Phá Thực Đơn",
    ctaHref: "/menu",
    mainImage: "/assets/products/cinnamon-roll-stars.png",
    secondaryImage: "/assets/products/cake-cat-black.png",
    accentBadge: "Phan Huy Ích, Gò Vấp",
  },
];

export default function EditorialHero() {
  const [activeSlide, setActiveSlide] = useState(0);
  const [autoPaused, setAutoPaused] = useState(false);
  const [marqueePaused, setMarqueePaused] = useState(false);
  const stageRef = useRef<HTMLDivElement>(null);
  const mainImgRef = useRef<HTMLDivElement>(null);
  const secImgRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (
      autoPaused ||
      (typeof window !== "undefined" &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches)
    ) {
      return;
    }
    const timer = setInterval(() => {
      setActiveSlide((prev) => (prev + 1) % HERO_SLIDES.length);
    }, 6000);
    return () => clearInterval(timer);
  }, [autoPaused]);

  // Subtle 2D mouse parallax (GSAP hardware-accelerated transforms)
  useEffect(() => {
    const el = stageRef.current;
    if (
      !el ||
      typeof window === "undefined" ||
      window.matchMedia("(pointer: coarse)").matches ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches
    ) {
      return;
    }

    const onMove = (e: MouseEvent) => {
      const rect = el.getBoundingClientRect();
      const nx = (e.clientX - rect.left) / rect.width - 0.5;
      const ny = (e.clientY - rect.top) / rect.height - 0.5;
      if (mainImgRef.current) {
        gsap.to(mainImgRef.current, {
          x: nx * 18,
          y: ny * 14,
          duration: 0.5,
          ease: "power2.out",
        });
      }
      if (secImgRef.current) {
        gsap.to(secImgRef.current, {
          x: -nx * 14,
          y: -ny * 10,
          duration: 0.6,
          ease: "power2.out",
        });
      }
    };

    const onLeave = () => {
      if (mainImgRef.current) {
        gsap.to(mainImgRef.current, { x: 0, y: 0, duration: 0.6, ease: "power2.out" });
      }
      if (secImgRef.current) {
        gsap.to(secImgRef.current, { x: 0, y: 0, duration: 0.6, ease: "power2.out" });
      }
    };

    el.addEventListener("mousemove", onMove, { passive: true });
    el.addEventListener("mouseleave", onLeave);
    return () => {
      el.removeEventListener("mousemove", onMove);
      el.removeEventListener("mouseleave", onLeave);
    };
  }, []);

  const slide = HERO_SLIDES[activeSlide];

  return (
    <section aria-label="Giới thiệu bộ sưu tập bánh WISH" className="relative w-full">
      {/* Pink Vertical Striped Hero Banner */}
      <div
        ref={stageRef}
        className="wishes-pink-stripes relative pt-12 sm:pt-14 pb-16 sm:pb-20 overflow-hidden"
      >
        {/* Left Arrow Button */}
        <button
          type="button"
          onClick={() =>
            setActiveSlide((prev) => (prev - 1 + HERO_SLIDES.length) % HERO_SLIDES.length)
          }
          aria-label="Slide trước"
          className="absolute left-2 sm:left-3 lg:left-5 top-1/2 -translate-y-1/2 z-20 w-9 h-9 sm:w-11 sm:h-11 rounded-full bg-white/85 hover:bg-white border-2 border-[#FF2E9B]/50 hover:border-[#FF2E9B] text-[#FF2E9B] flex items-center justify-center shadow-sm transition-transform hover:scale-105"
        >
          <ChevronLeft className="w-5 h-5" />
        </button>

        {/* Right Arrow Button */}
        <button
          type="button"
          onClick={() => setActiveSlide((prev) => (prev + 1) % HERO_SLIDES.length)}
          aria-label="Slide tiếp theo"
          className="absolute right-2 sm:right-3 lg:right-5 top-1/2 -translate-y-1/2 z-20 w-9 h-9 sm:w-11 sm:h-11 rounded-full bg-white/85 hover:bg-white border-2 border-[#FF2E9B]/50 hover:border-[#FF2E9B] text-[#FF2E9B] flex items-center justify-center shadow-sm transition-transform hover:scale-105"
        >
          <ChevronRight className="w-5 h-5" />
        </button>

        <div className="max-w-[1380px] mx-auto px-14 sm:px-20 lg:px-24 relative">

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-center min-h-[420px] sm:min-h-[460px]">
            {/* Left Copy Column */}
            <div className="lg:col-span-7 space-y-5 text-center lg:text-left">
              <div className="inline-flex items-center justify-center gap-2 px-3.5 sm:px-4 py-2 min-h-[34px] max-w-full rounded-full bg-white border border-[#FE82DE] shadow-xs">
                <span className="shrink-0 flex items-center justify-center">
                  <WishesStarIcon size={14} className="text-[#FF2E9B]" />
                </span>
                <span className="text-[10.5px] sm:text-[11px] font-black uppercase tracking-[0.04em] sm:tracking-wider text-[#1E1B18] text-center leading-[1.25] sm:leading-none sm:pt-[1px]">
                  {slide.tag}
                </span>
              </div>

              <h1 className="font-display text-4xl sm:text-5xl xl:text-[54px] text-[#FF2E9B] leading-[1.15] drop-shadow-[0_2px_0_rgba(255,255,255,0.9)]">
                {slide.headline}
              </h1>

              <p className="text-base sm:text-lg font-extrabold text-[#1E1B18]">
                {slide.subHeadline}
              </p>

              <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed max-w-xl mx-auto lg:mx-0 font-medium">
                {slide.description}
              </p>

              <div className="flex flex-wrap items-center justify-center lg:justify-start gap-3 pt-2">
                <Link
                  href="/menu"
                  className="px-7 py-3.5 rounded-full wishes-btn-pink text-xs sm:text-sm inline-flex items-center gap-2 shadow-pink"
                >
                  <span>Khám Phá Thực Đơn</span>
                  <ArrowRight className="w-4 h-4" />
                </Link>
              </div>
            </div>

            {/* Right Cutout Real Pastry Stage */}
            <div className="lg:col-span-5 relative flex items-center justify-center min-h-[300px] sm:min-h-[360px]">
              {/* Symmetric Circle Frame + Anchored Decorative Stars */}
              <div className="relative w-64 h-64 sm:w-80 sm:h-80 flex items-center justify-center">
                {/* Soft White Editorial Halo */}
                <div className="absolute inset-0 rounded-full bg-white/80 border-2 border-dashed border-[#00E5FF]/60 shadow-[0_18px_40px_-14px_rgba(255,46,155,0.22)]" />

                {/* Decorative Stars — Symmetrically Aligned Around Circle Frame */}
                <WishesStarIcon
                  size={22}
                  className="absolute top-2 left-2 z-20 text-[#FFF96D] drop-shadow-xs"
                  variant="duo"
                  accentColor="#FF2E9B"
                />
                <WishesStarIcon
                  size={22}
                  className="absolute top-2 right-2 z-20 text-[#CEFF05] drop-shadow-xs"
                  variant="duo"
                  accentColor="#1E1B18"
                />
                <WishesStarIcon
                  size={20}
                  className="absolute top-1/2 -left-4 -translate-y-1/2 z-20 text-[#00E5FF]"
                />

                {/* Secondary Cutout */}
                {slide.secondaryImage ? (
                  <div
                    ref={secImgRef}
                    className="hidden sm:block absolute -left-10 -bottom-2 w-32 h-32 sm:w-40 sm:h-40 z-10 pointer-events-none"
                  >
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={slide.secondaryImage}
                      alt="Bánh thủ công WISH"
                      className="w-full h-full object-contain drop-shadow-[0_14px_18px_rgba(30,27,24,0.16)]"
                    />
                  </div>
                ) : null}

                {/* Primary Cutout */}
                {slide.mainImage ? (
                  <div
                    ref={mainImgRef}
                    className="relative z-20 w-56 h-56 sm:w-72 sm:h-72 flex items-center justify-center"
                  >
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={slide.mainImage}
                      alt={slide.headline}
                      fetchPriority="high"
                      className="w-full h-full object-contain drop-shadow-[0_20px_24px_rgba(30,27,24,0.18)] transition-all duration-300"
                    />
                  </div>
                ) : null}

                {/* Price / Info Pill */}
                <div className="absolute bottom-0 right-0 z-30 px-3.5 py-1.5 rounded-full bg-[#FFF96D] border-0 text-[11px] font-black text-[#1E1B18] shadow-sm">
                  {slide.accentBadge}
                </div>
              </div>
            </div>
          </div>

          {/* Carousel Pagination Dots + Pause/Play Control */}
          <div className="mt-6 flex items-center justify-center gap-3">
            <div className="flex items-center gap-2">
              {HERO_SLIDES.map((s, idx) => (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => setActiveSlide(idx)}
                  aria-label={`Chuyển đến slide ${idx + 1}: ${s.headline}`}
                  className={`h-3 rounded-full transition-all border border-[#FF2E9B] ${
                    idx === activeSlide
                      ? "w-7 bg-[#FF2E9B]"
                      : "w-3 bg-white/90 hover:bg-[#FE82DE]"
                  }`}
                />
              ))}
            </div>

            <button
              type="button"
              onClick={() => setAutoPaused((p) => !p)}
              aria-label={autoPaused ? "Tiếp tục chuyển slide" : "Tạm dừng chuyển slide"}
              className="ml-2 p-1.5 rounded-full bg-white/85 border border-[#FF2E9B]/40 text-[#FF2E9B] hover:bg-white transition-colors"
              title={autoPaused ? "Tiếp tục" : "Tạm dừng"}
            >
              {autoPaused ? <Play className="w-3.5 h-3.5" /> : <Pause className="w-3.5 h-3.5" />}
            </button>
          </div>
        </div>

        {/* Bottom Scalloped White Lace Border */}
        <div className="absolute bottom-0 left-0 right-0">
          <PinkLaceScallop
            variant="white-bottom"
            fillColor="#FFFFFF"
            laceStrokeColor="#FF2E9B"
          />
        </div>
      </div>

      {/* Crisp Brand Marquee Strip on White Canvas */}
      <div className="w-full bg-white border-b border-[#FE82DE]/40 py-3 px-4 flex items-center justify-between gap-4 overflow-hidden">
        <div className="flex-1 overflow-hidden w-full">
          <div
            className={`marquee-track items-center text-xs font-extrabold uppercase tracking-widest text-[#1E1B18] ${
              marqueePaused ? "is-paused" : ""
            }`}
          >
            {[0, 1].map((dup) => (
              <div
                key={dup}
                aria-hidden={dup === 1 ? "true" : undefined}
                className="shrink-0 flex items-center gap-8 pr-8 whitespace-nowrap"
              >
                <span className="inline-flex items-center gap-2 text-[#FF2E9B]">
                  <WishesStarIcon size={14} className="text-[#00E5FF] shrink-0" />
                  MAKE A WISH. TAKE A BITE.
                </span>
                <span>CROISSANT • CINNAMON ROLL • COOKIE • EGG TART • CAKES</span>
                <span className="inline-flex items-center gap-2 text-[#007A8C]">
                  <WishesStarIcon size={14} className="text-[#CEFF05] shrink-0" variant="duo" accentColor="#1E1B18" />
                  THE SWEET REVENGE OF AN ADULT
                </span>
                <span>PHAN HUY ÍCH, GÒ VẤP • WISHESVN.STORE</span>
              </div>
            ))}
          </div>
        </div>

        <button
          type="button"
          onClick={() => setMarqueePaused((p) => !p)}
          aria-label={marqueePaused ? "Chạy dải chữ" : "Tạm dừng dải chữ"}
          className="shrink-0 p-1.5 rounded-full border border-[#FE82DE] text-[#FF2E9B] hover:bg-[#FFEAF6] transition-colors"
        >
          {marqueePaused ? <Play className="w-3.5 h-3.5" /> : <Pause className="w-3.5 h-3.5" />}
        </button>
      </div>
    </section>
  );
}
