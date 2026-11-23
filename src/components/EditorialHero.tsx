"use client";
import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import gsap from "gsap";
import { ChevronLeft, ChevronRight, Pause, Play, ArrowRight } from "lucide-react";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";
import { WishesStarIcon, WishesHouseArchIcon } from "@/components/icons/WishesIcons";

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
    tag: "5 Dòng Bánh Thủ Công • Nền Trắng & Ren Hồng",
    headline: "Make a Wish. Take a Bite.",
    subHeadline: "Điều ước ngọt ngào bắt đầu từ một chiếc bánh nhỏ",
    description:
      "Thủ công mỗi ngày với Croissant sốt hồng, Cinnamon Roll cốm sao, Cookie Gấu đắp chăn, Egg Tart 8 vị và Bánh Kem Mèo nghệ thuật.",
    ctaLabel: "Xem Thực Đơn 5 Dòng Bánh",
    ctaHref: "/menu",
    mainImage: "/assets/products/croissant-pink.png",
    secondaryImage: "/assets/products/cake-cat-white.png",
    accentBadge: "55.000đ – 450.000đ",
  },
  {
    id: "visual-cakes",
    tag: "USP 01 • Visual Cake Artistry",
    headline: "Sweet Art Cakes",
    subHeadline: "Big Cakes (12cm & 16cm) • Small Cakes (10cm Daily)",
    description:
      "Bánh kem tạo hình chú mèo độc bản phủ kem tươi và sao pastel, sẵn sàng cùng cốt Cheesecake, Tiramisu, Red Velvet hoặc Custom theo yêu cầu.",
    ctaLabel: "Tự Dán Bánh & Viết Điều Ước",
    ctaHref: "/cake-lab",
    mainImage: "/assets/products/cake-cat-white.png",
    secondaryImage: "/assets/products/cake-cat-black.png",
    accentBadge: "75.000đ – 450.000đ",
  },
  {
    id: "bear-cookies",
    tag: "Baked Goods • Dễ Tùy Chỉnh & Bảo Quản Lâu",
    headline: "Playful Bear Cookies",
    subHeadline: "Đa dạng kết cấu: giòn tan, giòn rụm đến mềm dẻo",
    description:
      "Những chú gấu nhỏ đắp chăn xanh hồng và ngôi sao vàng bơ Pháp — món quà nhỏ nhắn làm bừng sáng một ngày bình thường.",
    ctaLabel: "Chọn Mẫu Cookie",
    ctaHref: "/menu?line=cookie",
    mainImage: "/assets/products/cookie-bear-blanket.png",
    secondaryImage: "/assets/products/cookie-star-swirl.png",
    accentBadge: "20.000đ – 50.000đ",
  },
  {
    id: "sweet-revenge",
    tag: "Big Idea • WISH for our WISHES",
    headline: "Treat Yourself Today",
    subHeadline: "Màn trả thù ngọt ngào của người lớn",
    description:
      "Bạn không cần lý do hay dịp đặc biệt để tự thưởng cho bản thân. Ăn bánh khi vui, khi buồn, khi mệt hay chỉ đơn giản là lúc lên cơn thèm.",
    ctaLabel: "Đọc Câu Chuyện & TVC",
    ctaHref: "/about",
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

  // Subtle 2D mouse parallax (GSAP hardware-accelerated transforms, Zero 3D)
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
    <section aria-label="Giới thiệu bộ sưu tập bánh WISHES" className="relative w-full">
      {/* Pink Vertical Striped Hero Banner (Matches Figma Template Node 1-4) */}
      <div
        ref={stageRef}
        className="wishes-pink-stripes relative pt-12 sm:pt-14 pb-16 sm:pb-20 overflow-hidden"
      >
        {/* Subtle Decorative Dashed Top & Bottom Trim */}
        <div className="max-w-6xl mx-auto px-10 sm:px-14 lg:px-16 relative">
          {/* Left Arrow Button (Figma Template Circle Arrow) */}
          <button
            type="button"
            onClick={() =>
              setActiveSlide((prev) => (prev - 1 + HERO_SLIDES.length) % HERO_SLIDES.length)
            }
            aria-label="Slide trước"
            className="absolute left-2 sm:left-4 top-1/2 -translate-y-1/2 z-20 w-9 h-9 sm:w-11 sm:h-11 rounded-full bg-white/85 hover:bg-white border-2 border-[#FF2E9B]/50 hover:border-[#FF2E9B] text-[#FF2E9B] flex items-center justify-center shadow-sm transition-transform hover:scale-105"
          >
            <ChevronLeft className="w-5 h-5" />
          </button>

          {/* Right Arrow Button */}
          <button
            type="button"
            onClick={() => setActiveSlide((prev) => (prev + 1) % HERO_SLIDES.length)}
            aria-label="Slide tiếp theo"
            className="absolute right-2 sm:right-4 top-1/2 -translate-y-1/2 z-20 w-9 h-9 sm:w-11 sm:h-11 rounded-full bg-white/85 hover:bg-white border-2 border-[#FF2E9B]/50 hover:border-[#FF2E9B] text-[#FF2E9B] flex items-center justify-center shadow-sm transition-transform hover:scale-105"
          >
            <ChevronRight className="w-5 h-5" />
          </button>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-center min-h-[420px] sm:min-h-[460px]">
            {/* Left Copy Column */}
            <div className="lg:col-span-6 space-y-5 text-center lg:text-left">
              <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white border border-[#FE82DE] shadow-xs">
                <WishesStarIcon size={14} className="text-[#FF2E9B]" />
                <span className="text-[11px] font-black uppercase tracking-wider text-[#1E1B18]">
                  {slide.tag}
                </span>
              </div>

              <h1 className="font-display text-4xl sm:text-5xl lg:text-6xl text-[#FF2E9B] leading-[1.15] drop-shadow-[0_2px_0_rgba(255,255,255,0.9)]">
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
                  href={slide.ctaHref}
                  className="px-6 py-3 rounded-full wishes-btn-pink text-xs sm:text-sm inline-flex items-center gap-2 shadow-pink"
                >
                  <span>{slide.ctaLabel}</span>
                  <ArrowRight className="w-4 h-4" />
                </Link>

                <Link
                  href="/cake-lab"
                  className="px-5 py-3 rounded-full bg-white hover:bg-[#00E5FF] text-[#1E1B18] border-2 border-[#00E5FF] text-xs sm:text-sm font-bold inline-flex items-center gap-2 transition-colors"
                >
                  <WishesHouseArchIcon size={16} className="text-[#FF2E9B]" />
                  <span>Tự Dán Bánh 2D</span>
                </Link>
              </div>
            </div>

            {/* Right Cutout Real Pastry Stage */}
            <div className="lg:col-span-6 relative flex items-center justify-center min-h-[300px] sm:min-h-[360px]">
              {/* Soft White Editorial Halo behind real cutouts */}
              <div className="absolute w-64 h-64 sm:w-80 sm:h-80 rounded-full bg-white/80 border-2 border-dashed border-[#00E5FF]/60 shadow-[0_18px_40px_-14px_rgba(255,46,155,0.22)]" />

              {/* Decorative 70% Wonky Stars */}
              <WishesStarIcon
                size={28}
                className="absolute top-6 right-10 sm:right-16 text-[#CEFF05] drop-shadow-sm"
                variant="duo"
                accentColor="#1E1B18"
              />
              <WishesStarIcon
                size={22}
                className="absolute bottom-10 left-8 sm:left-14 text-[#00E5FF]"
              />
              <WishesStarIcon
                size={18}
                className="absolute top-12 left-10 sm:left-16 text-[#FFF96D]"
                variant="duo"
                accentColor="#FF2E9B"
              />

              {/* Secondary Cutout */}
              <div
                ref={secImgRef}
                className="hidden sm:block absolute -left-2 lg:left-0 bottom-6 w-36 h-36 sm:w-44 sm:h-44 z-10 pointer-events-none"
              >
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={slide.secondaryImage}
                  alt="Bánh thủ công WISHES"
                  className="w-full h-full object-contain drop-shadow-[0_14px_18px_rgba(30,27,24,0.16)]"
                />
              </div>

              {/* Primary Cutout */}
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

              {/* Price / Info Pill */}
              <div className="absolute bottom-2 right-4 sm:right-10 z-30 px-3.5 py-1.5 rounded-full bg-[#FFF96D] border-2 border-[#1E1B18] text-[11px] font-black text-[#1E1B18] shadow-sm">
                {slide.accentBadge}
              </div>
            </div>
          </div>

          {/* Carousel Pagination Dots + WCAG Pause/Play Control */}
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

        {/* Bottom Scalloped White Lace Border rising into Pink Hero (Matches Figma Template) */}
        <div className="absolute bottom-0 left-0 right-0">
          <PinkLaceScallop
            variant="white-bottom"
            fillColor="#FFFFFF"
            laceStrokeColor="#FF2E9B"
          />
        </div>
      </div>

      {/* Crisp Brand Marquee Strip on White Canvas with Pause Mechanism */}
      <div className="w-full bg-white border-b border-[#FE82DE]/40 py-3 px-4 flex items-center justify-between gap-4 overflow-hidden">
        <div className="flex-1 overflow-hidden">
          <div
            className={`marquee-track items-center gap-8 text-xs font-extrabold uppercase tracking-widest text-[#1E1B18] ${
              marqueePaused ? "[animation-play-state:paused]" : ""
            }`}
          >
            {[0, 1].map((dup) => (
              <div
                key={dup}
                aria-hidden={dup === 1 ? "true" : undefined}
                className="flex items-center gap-6 pr-6"
              >
                <span className="inline-flex items-center gap-2 text-[#FF2E9B]">
                  <WishesStarIcon size={14} className="text-[#00E5FF]" />
                  MAKE A WISH. TAKE A BITE.
                </span>
                <span>CROISSANT • CINNAMON ROLL • COOKIE • EGG TART • CAKES</span>
                <span className="inline-flex items-center gap-2 text-[#007A8C]">
                  <WishesStarIcon size={14} className="text-[#CEFF05]" variant="duo" accentColor="#1E1B18" />
                  THE SWEET REVENGE OF AN ADULT
                </span>
                <span>PHAN HUY ÍCH, GÒ VẤP • WISHESBAKE.COM</span>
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
