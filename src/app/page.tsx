"use client";
import React, { useState } from "react";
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

        {/* 3. Visit Our Store Block: Ghé Thăm Cửa Hàng Của Wish */}
        <section
          aria-label={
            lang === "vi" ? "Ghé thăm cửa hàng của WISH" : "Visit Our WISH Store"
          }
          className="w-full py-12 sm:py-16 border-t border-[#F7E5EE] space-y-6"
        >
          <div className="max-w-[920px] mx-auto px-4 sm:px-6 lg:px-10 text-center">
            <h2
              className={
                lang === "en"
                  ? "font-display text-3xl sm:text-4xl font-normal text-[#D4167A] leading-[1.22]"
                  : "font-display-vn text-3xl sm:text-4xl font-semibold text-[#D4167A] leading-[1.22]"
              }
            >
              {lang === "vi"
                ? "Ghé Thăm Cửa Hàng Của Wish"
                : "Visit Wish Store"}
            </h2>
            <div
              aria-hidden="true"
              className="w-8 h-[1.5px] bg-[#FF2E9B]/25 mx-auto mt-2.5"
            />
          </div>

          {/* Full-Bleed WISH Campaign Pastry Table Photo */}
          <div className="relative w-full h-[320px] sm:h-[440px] lg:h-[540px] overflow-hidden bg-[#FFF8FB]">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/assets/wish-club/club-hero-table.jpg"
              alt={
                lang === "vi"
                  ? "Bàn tiệc bánh kem và bánh ngọt thủ công WISH"
                  : "WISH Pastry celebration cakes and sweet table"
              }
              loading="lazy"
              className="w-full h-full object-cover object-center"
            />
          </div>

          {/* Crisp Store Info Typography */}
          <div className="max-w-[920px] mx-auto px-4 sm:px-6 lg:px-10 text-center space-y-1.5 pt-1">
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
        </section>
      </main>

      <Colophon />
    </div>
  );
}
