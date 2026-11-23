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
import {
  WishesStarIcon,
  WishesHouseBoxIcon,
  WishesRibbonBowIcon,
} from "@/components/icons/WishesIcons";

export default function Home() {
  const [preloaderDone, setPreloaderDone] = useState(false);

  return (
    <div className="min-h-screen bg-white text-[#1E1B18]">
      {!preloaderDone && <Preloader onComplete={() => setPreloaderDone(true)} />}

      <CustomCursor />
      <AudioPlayer />
      <Navbar />

      <main>
        {/* 1. Figma-Matched Pink Striped & Scalloped Lace Hero */}
        <EditorialHero />

        {/* 2. Pure White Editorial Shelf: 5 Official Product Lines */}
        <ProductMenu compactHomeMode />

        {/* 3. Big Idea Teaser Strip: The Sweet Revenge of an Adult */}
        <section
          aria-label="Câu chuyện thương hiệu WISHES"
          className="w-full py-12 px-4 sm:px-6 lg:px-8"
        >
          <div className="max-w-6xl mx-auto wishes-cyan-stripes rounded-3xl border-2 border-[#00E5FF] p-8 sm:p-10 lg:p-12 shadow-editorial grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
            <div className="lg:col-span-8 space-y-3 text-center lg:text-left">
              <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-[#FFF96D] border border-[#1E1B18] text-[10.5px] font-black uppercase tracking-wider text-[#1E1B18]">
                <WishesStarIcon size={13} className="text-[#FF2E9B]" />
                <span>70% Campaign Big Idea • WISH for our WISHES</span>
              </div>

              <h2 className="font-display text-3xl sm:text-5xl text-[#FF2E9B] leading-tight">
                The Sweet Revenge of an Adult
              </h2>

              <p className="text-sm sm:text-base font-bold text-[#1E1B18]">
                &ldquo;Bạn không cần một lý do để tự thưởng cho bản thân. Hãy ăn bánh khi vui, khi buồn, khi mệt, hay đơn giản chỉ là lúc thèm bánh.&rdquo;
              </p>

              <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
                Khám phá câu chuyện thương hiệu, 4 giá trị cốt lõi (Creativity, Craftsmanship, Freshness, Delight) và kịch bản TVC 3 cảnh từ WISHES.
              </p>
            </div>

            <div className="lg:col-span-4 flex justify-center lg:justify-end">
              <Link
                href="/about"
                className="px-7 py-3.5 rounded-full wishes-btn-pink text-xs sm:text-sm inline-flex items-center gap-2 shadow-pink"
              >
                <span>Khám Phá Câu Chuyện &amp; TVC</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </div>
        </section>

        {/* 4. Two Interactive Feature Gateways (Zero 3D) */}
        <section
          aria-label="Tính năng tương tác 2D và Bao bì WISHES"
          className="w-full py-6 px-4 sm:px-6 lg:px-8"
        >
          <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-6">
            <Link
              href="/cake-lab"
              className="group bg-[#FFF6FB] rounded-3xl border-2 border-[#FE82DE] hover:border-[#FF2E9B] p-6 sm:p-8 flex items-center gap-5 transition-all shadow-sm"
            >
              <div className="w-16 h-16 rounded-2xl bg-white border border-[#FE82DE] flex items-center justify-center shrink-0 text-[#FF2E9B] group-hover:scale-105 transition-transform">
                <WishesRibbonBowIcon size={32} />
              </div>
              <div className="flex-1 min-w-0">
                <span className="text-[10px] font-black uppercase tracking-widest text-[#FF2E9B]">
                  2D Custom Studio
                </span>
                <h3 className="font-display text-2xl sm:text-3xl text-[#1E1B18] mt-0.5">
                  Stickers &amp; Wish Card
                </h3>
                <p className="text-xs text-[#4A3B32] mt-1">
                  Tự dán sticker lên bánh kem thật, viết lời chúc và xuất thiệp điều ước 9:16.
                </p>
              </div>
              <ArrowRight className="w-5 h-5 text-[#FF2E9B] shrink-0 group-hover:translate-x-1 transition-transform" />
            </Link>

            <Link
              href="/packaging"
              className="group bg-white rounded-3xl border-2 border-[#00E5FF] hover:border-[#FF2E9B] p-6 sm:p-8 flex items-center gap-5 transition-all shadow-sm"
            >
              <div className="w-16 h-16 rounded-2xl bg-[#ECFDFF] border border-[#00E5FF] flex items-center justify-center shrink-0 text-[#007A8C] group-hover:scale-105 transition-transform">
                <WishesHouseBoxIcon size={32} />
              </div>
              <div className="flex-1 min-w-0">
                <span className="text-[10px] font-black uppercase tracking-widest text-[#007A8C]">
                  Dieline &amp; Gift System
                </span>
                <h3 className="font-display text-2xl sm:text-3xl text-[#1E1B18] mt-0.5">
                  Packaging &amp; Star Spoon
                </h3>
                <p className="text-xs text-[#4A3B32] mt-1">
                  Bản vẽ cấn bế Size L, M, S, XS, Thìa Ngôi Sao và trọn bộ CIP 70%.
                </p>
              </div>
              <ArrowRight className="w-5 h-5 text-[#007A8C] shrink-0 group-hover:translate-x-1 transition-transform" />
            </Link>
          </div>
        </section>
      </main>

      <Colophon />
    </div>
  );
}
