"use client";
import React, { useRef, useState, useEffect } from "react";
import Image from "next/image";
import Link from "next/link";
import { Cake, ArrowDown, ShoppingBag, Star, Package } from "lucide-react";
import { useInView } from "./common/useInView";

// ── FLOATING AUTHENTIC BOUTIQUE PASTRIES (NOT RAW VEGETABLES / SMOOTHIE JUICE) ──
interface FloatingPastry {
  id: string;
  src: string;
  alt: string;
  initialX: number; // percentage from left (0 to 100)
  initialY: number; // percentage from top (0 to 100)
  size: number;     // px width/height
  depth: number;    // parallax speed multiplier
  rotation: number; // initial tilt in degrees
  floatDelay: string;
  floatDuration: string;
}

const PASTRIES: FloatingPastry[] = [
  {
    id: "house-gift-box",
    src: "/assets/pastries/house-gift-box.png",
    alt: "Hộp Bánh Ngôi Nhà Wishes Thắt Nơ Lụa",
    initialX: 9,
    initialY: 28,
    size: 115,
    depth: -0.045,
    rotation: -14,
    floatDelay: "0s",
    floatDuration: "5.5s",
  },
  {
    id: "bear-cookie",
    src: "/assets/pastries/bear-cookie-clean.png",
    alt: "Bánh Quy Bơ Gấu Đắp Chăn Sao",
    initialX: 84,
    initialY: 22,
    size: 105,
    depth: 0.05,
    rotation: 18,
    floatDelay: "0.8s",
    floatDuration: "6.2s",
  },
  {
    id: "cinnamon-roll",
    src: "/assets/pastries/cinnamon-roll-clean.png",
    alt: "Bánh Cuộn Quế Men Phô Mai Rắc Sao",
    initialX: 12,
    initialY: 70,
    size: 98,
    depth: -0.055,
    rotation: -12,
    floatDelay: "1.4s",
    floatDuration: "5.8s",
  },
  {
    id: "pastel-croissant",
    src: "/assets/pastries/pastel-croissant-clean.png",
    alt: "Bánh Sừng Bò Vân Đá Pastel Xanh Hồng",
    initialX: 85,
    initialY: 68,
    size: 92,
    depth: 0.045,
    rotation: 20,
    floatDelay: "0.5s",
    floatDuration: "6.5s",
  },
  {
    id: "egg-tart",
    src: "/assets/pastries/egg-tart-clean.png",
    alt: "Bánh Tart Trứng Nướng Caramen Cháy",
    initialX: 7,
    initialY: 50,
    size: 90,
    depth: -0.035,
    rotation: -15,
    floatDelay: "2.1s",
    floatDuration: "6.0s",
  },
  {
    id: "strawberry",
    src: "/assets/ingredients/strawberry.webp",
    alt: "Quả dâu tây tươi trang trí bánh",
    initialX: 6,
    initialY: 14,
    size: 72,
    depth: -0.03,
    rotation: 15,
    floatDelay: "1.8s",
    floatDuration: "7.0s",
  },
  {
    id: "blueberries",
    src: "/assets/ingredients/blueberries.webp",
    alt: "Quả việt quất đính bánh kem",
    initialX: 86,
    initialY: 14,
    size: 76,
    depth: 0.035,
    rotation: -10,
    floatDelay: "1.1s",
    floatDuration: "6.8s",
  },
];

export default function HeroScene() {
  const [sectionRef, isInView] = useInView<HTMLElement>({ rootMargin: "0px 0px" }, true);
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });
  const [targetPos, setTargetPos] = useState({ x: 0, y: 0 });
  const reqIdRef = useRef<number | null>(null);

  // Smooth lerp damping for organic 60 FPS motion (Spatial Sites technique)
  useEffect(() => {
    if (!isInView) return;
    const updateLerp = () => {
      let isSettled = false;
      setMousePos((prev) => {
        const dx = targetPos.x - prev.x;
        const dy = targetPos.y - prev.y;
        if (Math.abs(dx) < 0.0003 && Math.abs(dy) < 0.0003) {
          isSettled = true;
          return prev;
        }
        return {
          x: prev.x + dx * 0.06,
          y: prev.y + dy * 0.06,
        };
      });
      if (!isSettled) {
        reqIdRef.current = requestAnimationFrame(updateLerp);
      }
    };
    reqIdRef.current = requestAnimationFrame(updateLerp);
    return () => {
      if (reqIdRef.current) cancelAnimationFrame(reqIdRef.current);
    };
  }, [targetPos, isInView]);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = (e.clientX - rect.left) / rect.width - 0.5; // -0.5 to 0.5
    const y = (e.clientY - rect.top) / rect.height - 0.5; // -0.5 to 0.5
    setTargetPos({ x, y });
  };

  return (
    <section
      ref={sectionRef}
      onMouseMove={handleMouseMove}
      className="relative w-full min-h-screen flex items-center justify-center pt-32 sm:pt-36 lg:pt-40 pb-16 overflow-hidden bg-wishes-cream"
    >
      {/* ── 1. BACKGROUND TEXTURE & AMBIENT GINGHAM ── */}
      <div className="absolute inset-0 bg-polka opacity-15 pointer-events-none" />
      <div
        className="absolute top-0 left-0 right-0 h-44 opacity-25 pointer-events-none awning-stripes"
        style={{ maskImage: "linear-gradient(to bottom, black, transparent)" }}
      />

      {/* Radial warmth glow in center */}
      <div
        className="absolute w-[600px] h-[600px] sm:w-[850px] sm:h-[850px] rounded-full blur-3xl pointer-events-none"
        style={{
          background: "radial-gradient(circle, rgba(254,130,222,0.18) 0%, rgba(94,202,231,0.14) 45%, transparent 70%)",
          transform: `translate3d(${mousePos.x * -25}px, ${mousePos.y * -25}px, 0)`,
          transition: "transform 0.2s ease-out",
        }}
      />

      {/* ── 2. KINETIC TYPOGRAPHY WATERMARK ("W I S H E S") ── */}
      {/* Inspired by Spatial Sites (Kit 140) & POUR/PLAY (EnkyWebStudio) */}
      <div
        className="absolute inset-0 flex items-center justify-center pointer-events-none select-none overflow-hidden z-0"
        aria-hidden="true"
      >
        <span
          className="text-[15vw] sm:text-[18vw] font-black uppercase tracking-tighter leading-none whitespace-nowrap text-transparent transition-transform duration-100 ease-out font-display"
          style={{
            WebkitTextStroke: "1.5px rgba(94, 202, 231, 0.25)",
            textShadow: "0 10px 40px rgba(94, 202, 231, 0.12)",
            transform: `translate3d(${mousePos.x * 45}px, ${mousePos.y * 20}px, 0)`,
          }}
        >
          W I S H E S
        </span>
      </div>

      {/* ── 3. FLOATING REAL BOUTIQUE PASTRIES (SPATIAL PARALLAX) ── */}
      {/* Authentic gourmet bakery cut-outs: Bear cookie, Cinnamon roll, Croissant, Tart, House Box */}
      <div className="absolute inset-0 pointer-events-none z-10 overflow-hidden">
        {PASTRIES.map((item) => {
          const offsetX = mousePos.x * item.depth * 500;
          const offsetY = mousePos.y * item.depth * 500;
          return (
            <div
              key={item.id}
              className="absolute pointer-events-auto cursor-pointer group"
              style={{
                left: `${item.initialX}%`,
                top: `${item.initialY}%`,
                width: `${item.size}px`,
                height: `${item.size}px`,
                transform: `translate3d(${offsetX}px, ${offsetY}px, 0) rotate(${item.rotation}deg)`,
                transition: "transform 0.15s ease-out",
              }}
            >
              <div
                className="w-full h-full relative transition-transform duration-500 ease-out group-hover:scale-115 group-hover:rotate-12"
                style={{
                  animation: `float ${item.floatDuration} ease-in-out infinite`,
                  animationDelay: item.floatDelay,
                  filter: "drop-shadow(0 14px 24px rgba(84, 64, 19, 0.18))",
                }}
              >
                <Image
                  src={item.src}
                  alt={item.alt}
                  fill
                  sizes="(max-width: 768px) 90px, 140px"
                  className="object-contain"
                  priority
                />
              </div>
            </div>
          );
        })}
      </div>

      {/* ── 4. EDITORIAL HERO CENTERPIECE & STAGE ── */}
      <div className="relative z-20 max-w-5xl mx-auto px-4 sm:px-6 text-center flex flex-col items-center">
        {/* Luxury Commercial Boutique Badge */}
        <div className="inline-flex items-center gap-2 mt-4 sm:mt-6 mb-3 px-4 py-1.5 rounded-full bg-white/95 border border-wishes-magenta/25 text-wishes-magenta shadow-sm backdrop-blur-md animate-bounceSoft">
          <Star className="w-3.5 h-3.5 text-wishes-yellow-gold fill-wishes-yellow-gold" />
          <span className="text-[11px] font-black uppercase tracking-widest text-wishes-brown font-sans">
            HAUTE PÂTISSERIE • BOUTIQUE CAKE STUDIO
          </span>
          <span className="text-[10px] px-2.5 py-0.5 rounded-full bg-wishes-magenta text-white font-bold tracking-wide">
            EST. 2026 • SÀI GÒN
          </span>
        </div>

        {/* Master Headline (Staggered Entrance Reveal) */}
        <div className="max-w-4xl mx-auto mt-1">
          <h1 className="text-4xl sm:text-6xl md:text-7xl lg:text-8xl font-black font-display tracking-tight text-wishes-brown mb-2 leading-none">
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-wishes-magenta via-wishes-magenta-light to-wishes-magenta drop-shadow-sm">
              MAKE A WISH.
            </span>{" "}
            <span className="italic font-serif font-normal text-wishes-brown block sm:inline">
              Take A Bite.
            </span>
          </h1>

          <p className="mt-1.5 text-xs sm:text-sm font-black uppercase tracking-widest text-[#B88E00] flex items-center justify-center gap-2">
            <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow" />
            <span>Tiệm Bánh Ngọt Nghệ Thuật Pháp • 28 Thảo Điền, TP. Thủ Đức</span>
            <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow" />
          </p>
        </div>

        {/* Centerpiece Pâtisserie Presentation Stage (THE SIGNATURE WISH CAKE) */}
        {/* Real handcrafted boutique celebration cake, NOT a lone strawberry! */}
        <div
          className="relative my-2 sm:my-3 w-64 h-56 sm:w-80 sm:h-64 transition-transform duration-200 ease-out flex items-center justify-center"
          style={{
            transform: `translate3d(${mousePos.x * -16}px, ${mousePos.y * -12}px, 0)`,
          }}
        >
          {/* Ceramic Pedestal Shadow & Ambient Halo */}
          <div className="absolute inset-x-4 bottom-2 h-16 rounded-full bg-gradient-to-t from-wishes-brown/20 to-transparent blur-xl pointer-events-none" />
          <div className="absolute inset-0 rounded-full bg-gradient-to-b from-wishes-sky/20 via-wishes-magenta/15 to-transparent blur-2xl transform scale-90 pointer-events-none" />

          {/* Signature Cake Graphic Container */}
          <div className="relative w-full h-full flex items-center justify-center group cursor-pointer">
            <div className="relative w-full h-full flex items-center justify-center filter drop-shadow-2xl transition-transform duration-700 ease-out group-hover:scale-108 group-hover:-translate-y-1">
              <Image
                src="/assets/pastries/hero-signature-cake.png"
                alt="Wishes Signature Wonky Celebration Cake"
                width={320}
                height={290}
                priority
                className="object-contain"
              />
            </div>

            {/* Signature Cake Label Badge */}
            <div className="absolute -bottom-2 px-4 py-1 rounded-full bg-white/95 text-wishes-magenta border border-wishes-magenta/30 text-[11px] font-black uppercase tracking-wider shadow-md backdrop-blur-md flex items-center gap-1.5 transition-transform group-hover:scale-105">
              <Star className="w-3 h-3 fill-wishes-yellow-gold text-wishes-yellow-gold" />
              <span>Wishes Signature Celebration Cake</span>
            </div>
          </div>
        </div>

        {/* Brand Narrative Card (High Contrast WCAG AAA Dark Brown #544013 on Velvet Cream) */}
        <div className="max-w-2xl mx-auto px-6 sm:px-8 py-4 sm:py-4.5 rounded-3xl bg-white/95 backdrop-blur-md border border-wishes-magenta/25 shadow-magenta text-center transition-all">
          <p className="text-sm sm:text-base text-wishes-brown font-medium leading-relaxed font-sans">
            <strong className="font-black text-wishes-magenta text-base">WISHES</strong> đại diện cho hành trình tạo nên những khoảnh khắc ngọt ngào và bình yên. Nơi mỗi chiếc bánh mới ra lò đều mang đến sự ấm áp, khơi gợi niềm vui và biến những khoảnh khắc giản dị thường ngày trở thành những kỷ niệm đáng nhớ.
          </p>
        </div>

        {/* Real Commercial Feature Navigation Bridges (ZERO Slide numbers!) */}
        <div className="mt-4 flex flex-wrap items-center justify-center gap-2.5 text-[11px] font-bold text-wishes-brown/80">
          <span className="px-3 py-1 rounded-full bg-white/90 border border-wishes-brown/10 shadow-sm flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-wishes-magenta" />
            <span>01. The House Box</span>
          </span>
          <span className="px-3 py-1 rounded-full bg-white/90 border border-wishes-brown/10 shadow-sm flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-[#B88E00]" />
            <span>02. The Star Sprinkles</span>
          </span>
          <span className="px-3 py-1 rounded-full bg-white/90 border border-wishes-brown/10 shadow-sm flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-wishes-sky" />
            <span>03. Signature Cakes</span>
          </span>
          <span className="px-3 py-1 rounded-full bg-white/90 border border-wishes-brown/10 shadow-sm flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-wishes-mint" />
            <span>04. 3D Cake Lab Studio</span>
          </span>
        </div>

        {/* ── 5. THREE CORE ACTION GATEWAYS ── */}
        <div className="mt-5 sm:mt-6 flex flex-wrap items-center justify-center gap-3.5 sm:gap-4">
          {/* Action 1: Dedicated 3D Cake Lab Studio */}
          <Link
            href="/cake-lab"
            className="px-6 sm:px-7 py-3 rounded-full candy-btn text-sm font-black flex items-center gap-2 shadow-magenta hover:scale-105 active:scale-95 transition-transform"
          >
            <Cake className="w-4 h-4 text-white" />
            <span>Phòng Thí Nghiệm Bánh 3D</span>
          </Link>

          {/* Action 2: Dedicated 3D Packaging Universe */}
          <Link
            href="/packaging"
            className="px-6 sm:px-7 py-3 rounded-full bg-white text-wishes-magenta border-2 border-wishes-magenta/40 text-sm font-black flex items-center gap-2 hover:bg-wishes-magenta hover:text-white transition-all hover:scale-105 active:scale-95 shadow-sm"
          >
            <Package className="w-4 h-4" />
            <span>Vũ Trụ Bao Bì 3D</span>
          </Link>

          {/* Action 3: E-Commerce Product Menu */}
          <a
            href="#menu"
            className="px-6 sm:px-7 py-3 rounded-full bg-white text-wishes-brown border-2 border-wishes-brown/20 text-sm font-black flex items-center gap-2 hover:border-wishes-brown hover:text-wishes-magenta transition-all hover:scale-105 active:scale-95 shadow-sm"
          >
            <ShoppingBag className="w-4 h-4 text-wishes-magenta" />
            <span>Khám Phá Menu Bánh</span>
          </a>
        </div>

        {/* ── 6. SCROLL DOWN DISCOVERY INDICATOR ── */}
        <a
          href="#story"
          className="mt-6 inline-flex flex-col items-center gap-1.5 text-xs text-wishes-brown/60 hover:text-wishes-magenta transition-colors animate-bounceSoft group"
        >
          <span className="font-bold tracking-wide">Khám phá hành trình thương hiệu</span>
          <ArrowDown className="w-4 h-4 text-wishes-magenta group-hover:translate-y-1 transition-transform" />
        </a>
      </div>
    </section>
  );
}
