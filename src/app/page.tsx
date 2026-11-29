"use client";
import React, { useState } from "react";
import Link from "next/link";
import { ArrowRight } from "lucide-react";
import Preloader from "@/components/Preloader";
import CustomCursor from "@/components/CustomCursor";
import AudioPlayer from "@/components/AudioPlayer";
import Navbar from "@/components/Navbar";
import EditorialHero from "@/components/EditorialHero";
import ProductMenu from "@/components/ProductMenu";
import Colophon from "@/components/Colophon";
import { BRAND_CONTACT } from "@/data/wishesData";
import { useLanguage } from "@/context/LanguageContext";

export default function Home() {
  const [preloaderDone, setPreloaderDone] = useState(false);
  const { lang } = useLanguage();

  return (
    <div className="min-h-screen bg-white text-[#1E1B18]">
      {!preloaderDone && <Preloader onComplete={() => setPreloaderDone(true)} />}

      <CustomCursor />
      <AudioPlayer />
      <Navbar />

      <main>
        {/* 1. Editorial Campaign Poster Hero (Auto-advancing, zero arrows/dots clutter) */}
        <EditorialHero />

        {/* 2. Pure White Minimalist 4-Column Menu Showcase */}
        <ProductMenu compactHomeMode />

        {/* 3. Visit Our Store Block: GHÉ THĂM CỬA HÀNG CỦA WISH */}
        <section
          aria-label={
            lang === "vi" ? "Ghé thăm cửa hàng của WISH" : "Visit Our WISH Store"
          }
          className="w-full py-12 sm:py-16 px-4 sm:px-6 lg:px-10 border-t border-[#F7E5EE]"
        >
          <div className="max-w-[920px] mx-auto text-center space-y-6">
            <div>
              <p className="font-display text-3xl sm:text-4xl lg:text-[42px] text-[#FF2E9B] leading-tight">
                Visit Wish Store
              </p>
              <h2 className="text-xs sm:text-[13px] font-black uppercase tracking-[0.18em] text-[#C81473] mt-1">
                {lang === "vi"
                  ? "GHÉ THĂM CỬA HÀNG CỦA WISH"
                  : "WISH GO VAP BOUTIQUE"}
              </h2>
              <div
                aria-hidden="true"
                className="w-8 h-[1.5px] bg-[#FE82DE] mx-auto mt-2.5"
              />
            </div>

            {/* Clean Architectural Boutique Storefront Photo */}
            <div className="relative w-full max-w-[680px] mx-auto aspect-[16/10] rounded-2xl overflow-hidden border border-[#F3DCE7] shadow-[0_18px_40px_-16px_rgba(255,46,155,0.16)] bg-[#FFF8FB]">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/assets/store/wish-govap-store.jpg"
                alt="Không gian tiệm bánh thủ công WISH Gò Vấp"
                loading="lazy"
                className="w-full h-full object-cover"
              />
            </div>

            {/* Crisp Store Info Typography */}
            <div className="space-y-1.5 pt-1">
              <p className="text-sm sm:text-base font-black uppercase tracking-wider text-[#1E1B18]">
                {lang === "vi" ? "WISH GÒ VẤP" : "WISH GO VAP"}
              </p>
              <p className="text-xs sm:text-sm text-[#4A3B32]">
                {lang === "vi"
                  ? BRAND_CONTACT.addressFullVi
                  : BRAND_CONTACT.addressFullEn}
              </p>
              <p className="text-xs sm:text-sm font-bold text-[#1E1B18] pt-1">
                {lang === "vi" ? "Mở cửa mỗi ngày" : "Open daily"}
              </p>
              <p className="text-xs sm:text-sm font-black text-[#FF2E9B] tabular-nums">
                {BRAND_CONTACT.hoursShort}
              </p>
            </div>

            {/* Minimal Understated Quick Links to Custom Studio & Packaging */}
            <div className="pt-3 flex flex-wrap items-center justify-center gap-6 text-xs font-extrabold">
              <Link
                href="/cake-lab"
                className="inline-flex items-center gap-1.5 text-[#FF2E9B] hover:text-[#1E1B18] transition-colors group"
              >
                <span>
                  {lang === "vi"
                    ? "Đặt Bánh Theo Yêu Cầu"
                    : "Order Custom Cake"}
                </span>
                <ArrowRight className="w-3.5 h-3.5 transition-transform group-hover:translate-x-0.5" />
              </Link>
              <span aria-hidden="true" className="text-[#FE82DE]">
                •
              </span>
              <Link
                href="/packaging"
                className="inline-flex items-center gap-1.5 text-[#007A8C] hover:text-[#1E1B18] transition-colors group"
              >
                <span>
                  {lang === "vi"
                    ? "Hộp Quà Ngôi Nhà & Thìa Ngôi Sao"
                    : "House Gift Boxes & Star Spoon"}
                </span>
                <ArrowRight className="w-3.5 h-3.5 transition-transform group-hover:translate-x-0.5" />
              </Link>
            </div>
          </div>
        </section>
      </main>

      <Colophon />
    </div>
  );
}
