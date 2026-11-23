"use client";
import React, { useEffect, useRef } from "react";
import Link from "next/link";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { ArrowRight } from "lucide-react";
import Navbar from "@/components/Navbar";
import Colophon from "@/components/Colophon";
import CustomCursor from "@/components/CustomCursor";
import { BRAND_STORY_DOC } from "@/data/wishesData";
import {
  WishesStarIcon,
  WishesLaceHeartIcon,
} from "@/components/icons/WishesIcons";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}

export default function AboutPage() {
  const momentsContainerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (
      typeof window === "undefined" ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches
    ) {
      return;
    }

    const ctx = gsap.context(() => {
      gsap.utils.toArray<HTMLElement>(".story-moment-card").forEach((card) => {
        gsap.from(card, {
          y: 16,
          duration: 0.55,
          ease: "power3.out",
          clearProps: "transform",
          scrollTrigger: {
            trigger: card,
            start: "top 90%",
            once: true,
          },
        });
      });
    }, momentsContainerRef);

    return () => ctx.revert();
  }, []);

  return (
    <div className="min-h-screen bg-white text-[#1E1B18] flex flex-col">
      <CustomCursor />
      <Navbar />

      <main className="flex-1">
        {/* Hero Header */}
        <section className="wishes-pink-stripes pt-16 sm:pt-20 pb-14 px-4 sm:px-6 lg:px-10 border-b-2 border-[#FE82DE]">
          <div className="max-w-4xl mx-auto text-center space-y-4">
            <h1 className="font-display text-5xl sm:text-6xl text-[#FF2E9B]">
              Make a Wish. Take a Bite.
            </h1>

            <p className="text-sm sm:text-base text-[#1E1B18] leading-relaxed font-medium">
              {BRAND_STORY_DOC.intro}
            </p>
          </div>
        </section>

        {/* Unified Editorial Letter: Story + 01 & 02 Craft + Warm Sign-Off */}
        <section className="max-w-[1380px] mx-auto py-14 px-4 sm:px-6 lg:px-10">
          <div className="bg-white rounded-3xl border-2 border-[#FE82DE]/60 p-6 sm:p-10 lg:p-12 shadow-editorial space-y-8">
            {/* Letter Opening */}
            <div className="space-y-4">
              <span className="text-[11px] font-black uppercase tracking-widest text-[#FF2E9B] block">
                Câu Chuyện Thương Hiệu
              </span>
              <h2 className="font-display text-3xl sm:text-5xl text-[#1E1B18]">
                Sweet Wish Every Day
              </h2>
              <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
                {BRAND_STORY_DOC.story}
              </p>
              <p className="text-xs sm:text-sm text-[#1E1B18] leading-relaxed font-semibold">
                Đối với WISH, mỗi chiếc bánh không chỉ đơn thuần là một món ăn mà còn là cách mang đến sự ấm áp, niềm vui và những khoảnh khắc đáng nhớ.
              </p>

              <div className="pt-4 border-t border-dashed border-[#FE82DE]/50 space-y-2.5">
                <p className="text-xs font-black uppercase tracking-wider text-[#007A8C]">
                  3 Cam Kết Từ Gian Bếp WISH:
                </p>
                <ul className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs sm:text-sm text-[#1E1B18]">
                  {BRAND_STORY_DOC.directions.map((dir) => (
                    <li key={dir} className="flex items-start gap-2.5">
                      <WishesStarIcon size={14} className="text-[#FF2E9B] shrink-0 mt-1" />
                      <span>{dir}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            {/* 01 & 02 Side-by-Side Row Inside the Same Editorial Letter */}
            <div className="pt-8 border-t border-dashed border-[#FE82DE]/60 grid grid-cols-1 md:grid-cols-2 gap-8 md:divide-x md:divide-[#FE82DE]/40">
              {BRAND_STORY_DOC.craftHighlights.map((item, idx) => (
                <div
                  key={item.title}
                  className={`space-y-2 ${idx === 1 ? "md:pl-8" : ""}`}
                >
                  <span
                    className={`text-[10.5px] font-black uppercase tracking-widest block ${
                      idx === 0 ? "text-[#FF2E9B]" : "text-[#007A8C]"
                    }`}
                  >
                    {item.badge}
                  </span>
                  <h3 className="font-display text-2xl sm:text-3xl text-[#1E1B18]">
                    {item.title}
                  </h3>
                  <p className="text-xs font-black text-[#FF2E9B]">{item.viTitle}</p>
                  <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
                    {item.desc}
                  </p>
                </div>
              ))}
            </div>

            {/* Warm Letter Closing / Sign-Off */}
            <div className="pt-7 border-t border-dashed border-[#FE82DE]/60 space-y-2">
              <p className="text-xs font-black uppercase tracking-wider text-[#FF2E9B]">
                Dành Cho Mọi Khoảnh Khắc Tự Thưởng
              </p>
              <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
                Dù là một buổi chiều tan làm cần chút ngọt ngào, một buổi gặp gỡ bạn bè hay món quà sinh nhật tinh tế tại Sài Gòn, tủ bánh WISH luôn sẵn sàng cùng bạn lưu giữ niềm vui mỗi ngày.
              </p>
            </div>
          </div>
        </section>

        {/* 4 Core Values & 4 Personalities */}
        <section className="bg-[#FFF6FB] py-14 px-4 sm:px-6 lg:px-10 border-y border-[#FE82DE]/40">
          <div className="max-w-[1380px] mx-auto space-y-10">
            <div className="text-center max-w-xl mx-auto">
              <h2 className="font-display text-4xl text-[#FF2E9B]">
                Core Values &amp; Personality
              </h2>
              <p className="text-xs sm:text-sm text-[#4A3B32] mt-1">
                4 Giá trị cốt lõi và tinh thần ấm áp định hình từng chiếc bánh tại WISH.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
              {BRAND_STORY_DOC.coreValues.map((val) => (
                <div
                  key={val.en}
                  className="bg-white rounded-3xl border border-[#FE82DE]/60 p-5 shadow-sm space-y-2"
                >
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

        {/* 3 Sweet Moments */}
        <section
          id="story"
          ref={momentsContainerRef}
          className="max-w-[1380px] mx-auto scroll-mt-28 pt-12 sm:pt-14 pb-16 px-4 sm:px-6 lg:px-10 space-y-10"
        >
          <div className="text-center max-w-2xl mx-auto space-y-3">
            <span className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full bg-[#FFF96D] border border-[#1E1B18] text-[10.5px] font-black uppercase tracking-wider text-[#1E1B18]">
              <WishesLaceHeartIcon size={13} className="text-[#FF2E9B] shrink-0" />
              <span>Triết Lý Ngọt Ngào • Make a Wish</span>
            </span>
            <h2 className="font-display text-4xl sm:text-5xl text-[#FF2E9B]">
              {BRAND_STORY_DOC.bigIdea.subtitle}
            </h2>
            <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
              {BRAND_STORY_DOC.bigIdea.insight}
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-stretch">
            {BRAND_STORY_DOC.storyMoments.map((moment, idx) => (
              <article
                key={moment.tag}
                className={`story-moment-card rounded-3xl border-2 p-6 flex flex-col gap-4 ${
                  idx === 0
                    ? "bg-[#F6F6F7] border-[#1E1B18]/20"
                    : idx === 1
                    ? "bg-[#DFF7FF] border-transparent"
                    : "bg-[#ECFDFF] border-[#00E5FF]"
                }`}
              >
                <div className="flex flex-col items-start gap-1.5">
                  <span className="px-3 py-1 rounded-full bg-white border border-[#1E1B18]/20 text-[10px] font-black uppercase tracking-wider shrink-0">
                    {moment.tag}
                  </span>
                  <span className="text-[11px] font-bold text-[#4A3B32]">
                    {moment.setting}
                  </span>
                </div>

                <div className="flex-1 bg-white/85 rounded-2xl p-4 space-y-2 border border-white/70">
                  <h3 className="font-display text-3xl text-[#FF2E9B]">
                    {moment.title}
                  </h3>
                  <p className="text-xs font-black text-[#1E1B18]">{moment.viTitle}</p>
                  <p className="text-xs text-[#1E1B18] leading-relaxed">
                    {moment.summary}
                  </p>
                </div>

                <ul className="space-y-1.5 text-[11px] text-[#4A3B32] bg-white/80 rounded-xl p-3">
                  {moment.notes.map((note) => (
                    <li key={note} className="flex items-start gap-2">
                      <WishesStarIcon
                        size={11}
                        className="text-[#FF2E9B] shrink-0 mt-0.5"
                      />
                      <span>{note}</span>
                    </li>
                  ))}
                </ul>
              </article>
            ))}
          </div>

          <div className="text-center pt-2">
            <Link
              href="/menu"
              className="px-7 py-3.5 rounded-full wishes-btn-pink text-xs sm:text-sm inline-flex items-center gap-2 shadow-pink"
            >
              <span>Chọn Bánh Tự Thưởng Ngay</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </section>
      </main>

      <Colophon />
    </div>
  );
}
