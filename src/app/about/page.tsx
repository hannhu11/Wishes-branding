"use client";
import React, { useEffect, useRef } from "react";
import Link from "next/link";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { ArrowRight } from "lucide-react";
import Navbar from "@/components/Navbar";
import Colophon from "@/components/Colophon";
import CustomCursor from "@/components/CustomCursor";
import { BRAND_STORY_DOC, BRAND_COLORS, BRAND_CONTACT } from "@/data/wishesData";
import {
  WishesStarIcon,
  WishesHouseArchIcon,
  WishesLaceHeartIcon,
} from "@/components/icons/WishesIcons";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}

export default function AboutPage() {
  const tvcContainerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (
      typeof window === "undefined" ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches
    ) {
      return;
    }

    const ctx = gsap.context(() => {
      gsap.utils.toArray<HTMLElement>(".tvc-scene-card").forEach((card) => {
        gsap.from(card, {
          y: 28,
          opacity: 0,
          duration: 0.65,
          ease: "power3.out",
          scrollTrigger: {
            trigger: card,
            start: "top 85%",
            once: true,
          },
        });
      });
    }, tvcContainerRef);

    return () => ctx.revert();
  }, []);

  return (
    <div className="min-h-screen bg-white text-[#1E1B18] flex flex-col">
      <CustomCursor />
      <Navbar />

      <main className="flex-1">
        {/* Hero Header */}
        <section className="wishes-pink-stripes py-16 px-4 sm:px-6 lg:px-8 border-b-2 border-[#FE82DE]">
          <div className="max-w-4xl mx-auto text-center space-y-4">
            <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white border border-[#FF2E9B] text-xs font-black text-[#FF2E9B] uppercase tracking-wider">
              <WishesHouseArchIcon size={15} />
              <span>Về Thương Hiệu WISHES</span>
            </span>

            <h1 className="font-display text-5xl sm:text-6xl text-[#FF2E9B]">
              Make a Wish. Take a Bite.
            </h1>

            <p className="text-sm sm:text-base text-[#1E1B18] leading-relaxed font-medium">
              {BRAND_STORY_DOC.intro}
            </p>
          </div>
        </section>

        {/* Brand Story & 3 Directions */}
        <section className="max-w-6xl mx-auto py-14 px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div className="lg:col-span-7 bg-white rounded-3xl border-2 border-[#FE82DE]/60 p-6 sm:p-8 shadow-editorial space-y-4">
            <span className="text-[11px] font-black uppercase tracking-widest text-[#FF2E9B]">
              01 • Câu Chuyện Thương Hiệu (Brand Story)
            </span>
            <h2 className="font-display text-3xl sm:text-4xl text-[#1E1B18]">
              Little Wishes Every Day
            </h2>
            <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
              {BRAND_STORY_DOC.story}
            </p>
            <p className="text-xs sm:text-sm text-[#1E1B18] leading-relaxed font-semibold">
              Đối với WISHES, mỗi chiếc bánh không chỉ đơn thuần là một món ăn mà còn là cách mang đến sự ấm áp, niềm vui và những khoảnh khắc đáng nhớ.
            </p>

            <div className="pt-3 border-t border-[#FE82DE]/40 space-y-2">
              <p className="text-xs font-black uppercase tracking-wider text-[#007A8C]">
                3 Định Hướng Thương Hiệu:
              </p>
              <ul className="space-y-2 text-xs sm:text-sm text-[#1E1B18]">
                {BRAND_STORY_DOC.directions.map((dir) => (
                  <li key={dir} className="flex items-start gap-2.5">
                    <WishesStarIcon size={14} className="text-[#FF2E9B] shrink-0 mt-1" />
                    <span>{dir}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* 2 USPs + Target Audience */}
          <div className="lg:col-span-5 space-y-5">
            {BRAND_STORY_DOC.usps.map((usp, idx) => (
              <div
                key={usp.title}
                className={`rounded-3xl border-2 p-6 space-y-2 ${
                  idx === 0
                    ? "bg-[#FFF6FB] border-[#FF2E9B]"
                    : "bg-[#ECFDFF] border-[#00E5FF]"
                }`}
              >
                <span className="text-[10px] font-black uppercase tracking-widest text-[#1E1B18]/70">
                  USP 0{idx + 1}
                </span>
                <h3 className="font-display text-2xl sm:text-3xl text-[#1E1B18]">
                  {usp.title}
                </h3>
                <p className="text-xs font-black text-[#FF2E9B]">{usp.viTitle}</p>
                <p className="text-xs text-[#4A3B32] leading-relaxed">{usp.desc}</p>
              </div>
            ))}

            <div className="rounded-3xl border border-[#1E1B18]/15 bg-white p-5 space-y-1.5">
              <p className="text-xs font-black uppercase tracking-wider text-[#FF2E9B]">
                Khách Hàng Mục Tiêu (15–25 tuổi • TP.HCM)
              </p>
              <p className="text-xs text-[#4A3B32] leading-relaxed">
                Học sinh, sinh viên, người đi làm trẻ và cộng đồng yêu thẩm mỹ pastry — yêu thích mua bánh tự thưởng, chia sẻ cùng bạn bè hoặc làm quà tặng tinh tế.
              </p>
            </div>
          </div>
        </section>

        {/* 4 Core Values & 4 Personalities */}
        <section className="bg-[#FFF6FB] py-14 px-4 sm:px-6 lg:px-8 border-y border-[#FE82DE]/40">
          <div className="max-w-6xl mx-auto space-y-10">
            <div className="text-center max-w-xl mx-auto">
              <h2 className="font-display text-4xl text-[#FF2E9B]">
                Core Values &amp; Personality
              </h2>
              <p className="text-xs sm:text-sm text-[#4A3B32] mt-1">
                4 Giá trị cốt lõi và 4 Nét tính cách định hình mọi điểm chạm tại WISHES.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
              {BRAND_STORY_DOC.coreValues.map((val) => (
                <div
                  key={val.en}
                  className="bg-white rounded-3xl border border-[#FE82DE]/60 p-5 shadow-sm space-y-2"
                >
                  <span
                    className="inline-block w-8 h-8 rounded-full border border-[#1E1B18]/20"
                    style={{ backgroundColor: val.color }}
                  />
                  <h3 className="font-display text-2xl text-[#1E1B18]">{val.en}</h3>
                  <p className="text-xs font-black text-[#FF2E9B]">{val.vi}</p>
                  <p className="text-xs text-[#4A3B32] leading-relaxed">{val.desc}</p>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              {BRAND_STORY_DOC.personalities.map((p) => (
                <div
                  key={p.en}
                  className="bg-white rounded-2xl border border-[#00E5FF] p-4 text-center space-y-1"
                >
                  <p className="font-display text-2xl text-[#007A8C]">{p.en}</p>
                  <p className="text-xs font-black text-[#1E1B18]">{p.vi}</p>
                  <p className="text-[11px] text-[#4A3B32]">{p.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Interactive TVC 3-Scene Storyboard (70% PDF Slides 47-53) */}
        <section
          id="tvc"
          ref={tvcContainerRef}
          className="max-w-6xl mx-auto py-16 px-4 sm:px-6 lg:px-8 space-y-10"
        >
          <div className="text-center max-w-2xl mx-auto space-y-3">
            <span className="inline-flex items-center gap-1.5 px-3.5 py-1 rounded-full bg-[#FFF96D] border border-[#1E1B18] text-[10.5px] font-black uppercase tracking-wider text-[#1E1B18]">
              <WishesLaceHeartIcon size={13} className="text-[#FF2E9B]" />
              <span>70% TVC Storyboard • 3 Scenes</span>
            </span>
            <h2 className="font-display text-4xl sm:text-5xl text-[#FF2E9B]">
              {BRAND_STORY_DOC.bigIdea.subtitle}
            </h2>
            <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
              {BRAND_STORY_DOC.bigIdea.insight}
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {BRAND_STORY_DOC.tvcScenes.map((sc, idx) => (
              <article
                key={sc.scene}
                className={`tvc-scene-card rounded-3xl border-2 p-6 flex flex-col justify-between space-y-4 ${
                  idx === 0
                    ? "bg-[#F6F6F7] border-[#1E1B18]/20"
                    : idx === 1
                    ? "wishes-pink-stripes border-[#FF2E9B]"
                    : "bg-[#ECFDFF] border-[#00E5FF]"
                }`}
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="px-3 py-1 rounded-full bg-white border border-[#1E1B18]/20 text-[10px] font-black uppercase tracking-wider">
                      {sc.scene}
                    </span>
                    <span className="text-[11px] font-bold text-[#4A3B32]">
                      {sc.setting}
                    </span>
                  </div>

                  <h3 className="font-display text-3xl text-[#FF2E9B]">
                    {sc.title}
                  </h3>
                  <p className="text-xs font-black text-[#1E1B18]">{sc.viTitle}</p>
                  <p className="text-xs text-[#1E1B18] leading-relaxed">
                    {sc.summary}
                  </p>
                </div>

                <ul className="pt-3 border-t border-[#1E1B18]/15 space-y-1.5 text-[11px] text-[#4A3B32]">
                  {sc.shots.map((shot) => (
                    <li key={shot} className="flex items-start gap-2">
                      <WishesStarIcon
                        size={11}
                        className="text-[#FF2E9B] shrink-0 mt-0.5"
                      />
                      <span>{shot}</span>
                    </li>
                  ))}
                </ul>
              </article>
            ))}
          </div>

          {/* Official 70% Color Palette Reference Bar */}
          <div className="rounded-3xl border-2 border-[#FE82DE] bg-white p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-sm font-black uppercase tracking-wider text-[#1E1B18]">
                Bảng Màu Nhận Diện Chính Thức 70% • {BRAND_CONTACT.website}
              </h3>
              <Link
                href="/menu"
                className="px-5 py-2 rounded-full wishes-btn-pink text-xs inline-flex items-center gap-1.5"
              >
                <span>Chọn Bánh Tự Thưởng Ngay</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
              {BRAND_COLORS.map((c) => (
                <div
                  key={c.hex}
                  className="rounded-2xl border border-[#1E1B18]/15 overflow-hidden bg-white"
                >
                  <div
                    className="h-12 w-full border-b border-[#1E1B18]/10"
                    style={{ backgroundColor: c.hex }}
                  />
                  <div className="p-2.5">
                    <p className="text-xs font-black text-[#1E1B18]">{c.hex}</p>
                    <p className="text-[10px] font-bold text-[#4A3B32]">{c.name}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>

      <Colophon />
    </div>
  );
}
