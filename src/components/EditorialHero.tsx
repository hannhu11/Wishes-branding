"use client";
import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import gsap from "gsap";
import { ArrowRight } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";

interface CampaignSlide {
  id: string;
  backdropClass: string;
  headline: string;
  captionVi: string;
  captionEn: string;
  ctaVi: string;
  ctaEn: string;
  href: string;
  primaryImage: string;
  secondaryImage: string;
  imageAltVi: string;
}

const CAMPAIGN_SLIDES: CampaignSlide[] = [
  {
    id: "sweet-art-cakes",
    backdropClass: "wishes-pink-stripes",
    headline: "Sweet Art Cakes",
    captionVi: "BÁNH KEM TẠO HÌNH THỦ CÔNG • 10CM – 16CM",
    captionEn: "HANDCRAFTED SCULPTED CAT CAKES • 10CM – 16CM",
    ctaVi: "Khám phá thực đơn",
    ctaEn: "Explore menu",
    href: "/menu#cakes-big",
    primaryImage: "/assets/products/cake-cat-white.png",
    secondaryImage: "/assets/products/cake-cat-black.png",
    imageAltVi: "Bộ sưu tập Bánh Kem Mèo Nghệ Thuật WISH",
  },
  {
    id: "daily-baked-morning",
    backdropClass: "wishes-cyan-stripes",
    headline: "Make a Wish. Take a Bite.",
    captionVi: "CROISSANT • CINNAMON ROLL • EGG TART NƯỚNG MỚI MỖI SÁNG",
    captionEn: "FRESHLY LAMINATED CROISSANTS, ROLLS & 8-FLAVOR EGG TARTS",
    ctaVi: "Xem bánh nướng mỗi ngày",
    ctaEn: "Shop fresh baked",
    href: "/menu#baked-goods",
    primaryImage: "/assets/products/croissant-pink.png",
    secondaryImage: "/assets/products/cinnamon-roll-stars.png",
    imageAltVi: "Bánh Croissant sốt hồng và Cinnamon Roll nướng tươi tại WISH",
  },
  {
    id: "playful-bear-cookies",
    backdropClass: "wishes-pink-stripes",
    headline: "Playful Bear Cookies",
    captionVi: "BÁNH QUY BƠ PHÁP TẠO HÌNH GẤU & SET QUÀ TẶNG NGỌT NGÀO",
    captionEn: "FRENCH-BUTTER BEAR COOKIES & SIGNATURE GIFT BOXES",
    ctaVi: "Tùy chỉnh bánh ngay",
    ctaEn: "Order custom cake",
    href: "/cake-lab",
    primaryImage: "/assets/products/cookie-bear-blanket.png",
    secondaryImage: "/assets/products/cookie-star-swirl.png",
    imageAltVi: "Bánh quy tạo hình Gấu Ngủ Đắp Chăn thủ công WISH",
  },
];

export default function EditorialHero() {
  const { lang } = useLanguage();
  const [activeSlide, setActiveSlide] = useState(0);
  const [hovered, setHovered] = useState(false);
  const stageRef = useRef<HTMLDivElement>(null);
  const primaryImgRef = useRef<HTMLDivElement>(null);
  const secondaryImgRef = useRef<HTMLDivElement>(null);

  // Automatic quiet campaign cycling (zero manual arrow/dot chrome)
  useEffect(() => {
    if (
      hovered ||
      (typeof window !== "undefined" &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches)
    ) {
      return;
    }
    const timer = setInterval(() => {
      setActiveSlide((prev) => (prev + 1) % CAMPAIGN_SLIDES.length);
    }, 5200);
    return () => clearInterval(timer);
  }, [hovered]);

  // Subtle hardware-accelerated mouse parallax on desktop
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
      if (primaryImgRef.current) {
        gsap.to(primaryImgRef.current, {
          x: nx * 14,
          y: ny * 10,
          duration: 0.55,
          ease: "power2.out",
        });
      }
      if (secondaryImgRef.current) {
        gsap.to(secondaryImgRef.current, {
          x: -nx * 10,
          y: -ny * 8,
          duration: 0.65,
          ease: "power2.out",
        });
      }
    };

    const onLeave = () => {
      if (primaryImgRef.current) {
        gsap.to(primaryImgRef.current, { x: 0, y: 0, duration: 0.6, ease: "power2.out" });
      }
      if (secondaryImgRef.current) {
        gsap.to(secondaryImgRef.current, { x: 0, y: 0, duration: 0.6, ease: "power2.out" });
      }
    };

    el.addEventListener("mousemove", onMove, { passive: true });
    el.addEventListener("mouseleave", onLeave);
    return () => {
      el.removeEventListener("mousemove", onMove);
      el.removeEventListener("mouseleave", onLeave);
    };
  }, []);

  const slide = CAMPAIGN_SLIDES[activeSlide];
  const caption = lang === "vi" ? slide.captionVi : slide.captionEn;
  const ctaLabel = lang === "vi" ? slide.ctaVi : slide.ctaEn;

  return (
    <section
      aria-label={lang === "vi" ? "Chiến dịch bánh thủ công WISH" : "WISH Campaign Showcase"}
      className="relative w-full"
    >
      <div
        ref={stageRef}
        onMouseEnter={() => setHovered(true)}
        onMouseLeave={() => setHovered(false)}
        className={`${slide.backdropClass} relative pt-12 sm:pt-16 pb-16 sm:pb-20 overflow-hidden transition-colors duration-700`}
      >
        <div className="max-w-[1380px] mx-auto px-6 sm:px-10 lg:px-14 relative">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-center min-h-[380px] sm:min-h-[450px]">
            {/* Minimal Campaign Poster Typography (Zero eyebrow pills, zero paragraph walls, Single-Line Headlines) */}
            <div className="lg:col-span-7 text-center lg:text-left space-y-4 z-20">
              <h1 className="font-display text-[clamp(1.78rem,6.6vw,2.65rem)] sm:text-[clamp(2.35rem,4.6vw,3.15rem)] lg:text-[clamp(2.45rem,3.6vw,3.3rem)] xl:text-[54px] text-[#FF2E9B] leading-[1.12] whitespace-nowrap drop-shadow-[0_2px_0_rgba(255,255,255,0.92)]">
                {slide.headline}
              </h1>

              <p className="text-[11px] sm:text-xs font-extrabold uppercase tracking-[0.18em] text-[#1E1B18]/85 max-w-md mx-auto lg:mx-0">
                {caption}
              </p>

              <div className="pt-2">
                <Link
                  href={slide.href}
                  className="inline-flex items-center gap-2 text-xs sm:text-sm font-black uppercase tracking-wider text-[#FF2E9B] border-b-2 border-[#FF2E9B] pb-1 hover:text-[#1E1B18] hover:border-[#1E1B18] transition-colors group"
                >
                  <span>{ctaLabel}</span>
                  <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
                </Link>
              </div>
            </div>

            {/* Clean Editorial Cutout Showcase (No cluttered circle border/yellow stickers) */}
            <Link
              href={slide.href}
              aria-label={slide.imageAltVi}
              className="lg:col-span-5 relative flex items-center justify-center min-h-[280px] sm:min-h-[360px] focus:outline-none group"
            >
              {/* Soft White Ambient Glow Backdrop */}
              <div
                aria-hidden="true"
                className="absolute w-72 h-72 sm:w-96 sm:h-96 rounded-full bg-white/70 blur-2xl pointer-events-none"
              />

              <div className="relative flex items-end justify-center w-full max-w-[440px] h-[270px] sm:h-[340px]">
                {/* Secondary Companion Pastry */}
                <div
                  ref={secondaryImgRef}
                  className="relative z-10 w-36 h-36 sm:w-48 sm:h-48 -mr-6 sm:-mr-8 mb-2 transition-transform duration-500 group-hover:-translate-x-1"
                >
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={slide.secondaryImage}
                    alt={`${slide.headline} companion`}
                    className="w-full h-full object-contain drop-shadow-[0_18px_22px_rgba(30,27,24,0.16)]"
                  />
                </div>

                {/* Primary Hero Centerpiece */}
                <div
                  ref={primaryImgRef}
                  className="relative z-20 w-56 h-56 sm:w-72 sm:h-72 transition-transform duration-500 group-hover:scale-[1.03]"
                >
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={slide.primaryImage}
                    alt={slide.imageAltVi}
                    fetchPriority="high"
                    className="w-full h-full object-contain drop-shadow-[0_24px_28px_rgba(255,46,155,0.20)]"
                  />
                </div>
              </div>
            </Link>
          </div>
        </div>

        {/* Bottom Scalloped White Lace Border transitioning seamlessly to white canvas */}
        <div className="absolute bottom-0 left-0 right-0 pointer-events-none">
          <PinkLaceScallop
            variant="white-bottom"
            fillColor="#FFFFFF"
            laceStrokeColor="#FF2E9B"
          />
        </div>
      </div>
    </section>
  );
}
