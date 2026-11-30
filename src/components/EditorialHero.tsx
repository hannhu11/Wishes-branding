"use client";
import React, { useState, useEffect } from "react";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";

interface HeroCampaignSlide {
  id: string;
  src: string;
  objectPositionClass: string;
  altVi: string;
  altEn: string;
}

const CAMPAIGN_SLIDES: HeroCampaignSlide[] = [
  {
    id: "campaign-dollhouse-table",
    src: "/assets/hero/hero-campaign-1.jpg",
    objectPositionClass: "object-[50%_46%]",
    altVi:
      "Bàn tiệc bánh ngọt thủ công WISH với bánh kem Melon Cheesecake, Banoffee và cookies sắc màu",
    altEn:
      "WISH handcrafted pastry dollhouse table with signature Melon Cheesecake, Banoffee, and cookies",
  },
  {
    id: "campaign-melon-house-box",
    src: "/assets/hero/hero-campaign-2.jpg",
    objectPositionClass: "object-[50%_34%]",
    altVi:
      "Nàng thơ WISH đội mũ bếp bên bánh Melon Cheesecake đặt trên hộp bánh ngôi nhà",
    altEn:
      "WISH muse in chef hat with Melon Cheesecake atop the signature house cake box",
  },
  {
    id: "campaign-ribbon-house-box",
    src: "/assets/hero/hero-campaign-3.jpg",
    objectPositionClass: "object-[50%_38%]",
    altVi:
      "Nàng thơ WISH ôm hộp bánh ngôi nhà thắt ruy băng hồng trước bàn tiệc bánh kem",
    altEn:
      "WISH muse hugging the pink ribbon house cake box in front of the celebration pastry table",
  },
  {
    id: "campaign-pastel-peeking",
    src: "/assets/hero/hero-campaign-4.jpg",
    objectPositionClass: "object-[50%_42%]",
    altVi:
      "Khoảnh khắc nàng thơ WISH lấp ló tinh nghịch bên bàn phụ kiện làm bánh pastel",
    altEn:
      "Editorial shot of WISH muse peeking over the pastel pastry props table",
  },
];

export default function EditorialHero() {
  const { lang } = useLanguage();
  const [activeSlide, setActiveSlide] = useState(0);
  const [paused, setPaused] = useState(false);

  // Automatic quiet 5s crossfade; pauses cleanly on hover or reduced-motion preference
  useEffect(() => {
    if (paused || typeof window === "undefined") return;
    const motionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (motionQuery.matches) return;

    const timer = window.setInterval(() => {
      setActiveSlide((prev) => (prev + 1) % CAMPAIGN_SLIDES.length);
    }, 5000);

    const handleMotionChange = (event: MediaQueryListEvent) => {
      if (event.matches) {
        window.clearInterval(timer);
      }
    };
    motionQuery.addEventListener("change", handleMotionChange);

    return () => {
      window.clearInterval(timer);
      motionQuery.removeEventListener("change", handleMotionChange);
    };
  }, [paused]);

  const handleExploreClick = (e: React.MouseEvent<HTMLAnchorElement>) => {
    const menuSection = document.getElementById("menu");
    if (!menuSection) return;
    e.preventDefault();
    const prefersReduced =
      typeof window !== "undefined" &&
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    menuSection.scrollIntoView({
      behavior: prefersReduced ? "auto" : "smooth",
      block: "start",
    });
  };

  return (
    <section
      aria-label={
        lang === "vi"
          ? "Chiến dịch bánh thủ công WISH"
          : "WISH Campaign Showcase"
      }
      className="relative w-full"
    >
      <div
        onMouseEnter={() => setPaused(true)}
        onMouseLeave={() => setPaused(false)}
        className="relative w-full h-[460px] sm:h-[540px] lg:h-[620px] xl:h-[660px] overflow-hidden bg-[#FFE4F5]"
      >
        {CAMPAIGN_SLIDES.map((slide, index) => {
          const isActive = index === activeSlide;
          return (
            <img
              key={slide.id}
              src={slide.src}
              alt={lang === "vi" ? slide.altVi : slide.altEn}
              aria-hidden={!isActive}
              fetchPriority={index === 0 ? "high" : "low"}
              decoding="async"
              className={`absolute inset-0 w-full h-full object-cover ${slide.objectPositionClass} transition-opacity duration-1000 ease-in-out motion-reduce:transition-none ${
                isActive
                  ? "opacity-100 z-10"
                  : "opacity-0 z-0 pointer-events-none"
              }`}
            />
          );
        })}

        {/* Subtle protective bottom scrim keeping 90% of photography unobstructed */}
        <div
          aria-hidden="true"
          className="absolute inset-x-0 bottom-0 h-56 sm:h-64 bg-gradient-to-t from-[#1E1B18]/60 via-[#1E1B18]/22 to-transparent pointer-events-none z-20"
        />

        {/* Bottom editorial headline + Menu CTA */}
        <div className="absolute inset-x-0 bottom-0 z-30 mx-auto max-w-[1380px] px-6 sm:px-10 lg:px-14 pb-8 sm:pb-10 flex flex-col sm:flex-row sm:items-end justify-between gap-4">
          <div className="space-y-1.5 min-w-0">
            <h1 className="font-display text-[clamp(1.62rem,5.3vw,3.45rem)] leading-[1.12] whitespace-nowrap text-white drop-shadow-[0_2px_14px_rgba(30,27,24,0.5)]">
              Make a Wish. Take a Bite.
            </h1>
            <p className="text-xs sm:text-sm font-bold tracking-wide text-white/95 drop-shadow-[0_1px_6px_rgba(30,27,24,0.45)]">
              {lang === "vi"
                ? "Tiệm Bánh Pastry Thủ Công • Phan Huy Ích, Gò Vấp"
                : "Artisanal Pastry Studio • Saigon"}
            </p>
          </div>

          <Link
            href="#menu"
            onClick={handleExploreClick}
            className="group self-start sm:self-auto px-6 py-3 rounded-full wishes-btn-pink text-xs sm:text-sm font-black uppercase tracking-wider shadow-pink inline-flex items-center gap-2 shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white focus-visible:ring-offset-2 focus-visible:ring-offset-[#FF2E9B]"
          >
            <span>
              {lang === "vi" ? "Khám Phá Thực Đơn" : "Explore Menu"}
            </span>
            <ArrowRight
              className="w-4 h-4 transition-transform group-hover:translate-x-0.5"
              aria-hidden="true"
            />
          </Link>
        </div>
      </div>
    </section>
  );
}
