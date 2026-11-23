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
  WishesHouseArchIcon,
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
    }, momentsContainerRef);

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
              <span>Về Tiệm Bánh WISH</span>
            </span>

            <h1 className="font-display text-5xl sm:text-6xl text-[#FF2E9B]">
              Make a Wish. Take a Bite.
            </h1>

            <p className="text-sm sm:text-base text-[#1E1B18] leading-relaxed font-medium">
              {BRAND_STORY_DOC.intro}
            </p>
          </div>
        </section>

        {/* Brand Story & Craft Highlights */}
        <section className="max-w-6xl mx-auto py-14 px-4 sm:px-6 lg:px-8 grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div className="lg:col-span-7 bg-white rounded-3xl border-2 border-[#FE82DE]/60 p-6 sm:p-8 shadow-editorial space-y-4">
            <span className="text-[11px] font-black uppercase tracking-widest text-[#FF2E9B]">
              Câu Chuyện Thương Hiệu
            </span>
            <h2 className="font-display text-3xl sm:text-4xl text-[#1E1B18]">
              Sweet Wish Every Day
            </h2>
            <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
              {BRAND_STORY_DOC.story}
            </p>
            <p className="text-xs sm:text-sm text-[#1E1B18] leading-relaxed font-semibold">
              Đối với WISH, mỗi chiếc bánh không chỉ đơn thuần là một món ăn mà còn là cách mang đến sự ấm áp, niềm vui và những khoảnh khắc đáng nhớ.
            </p>

            <div className="pt-3 border-t border-[#FE82DE]/40 space-y-2">
              <p className="text-xs font-black uppercase tracking-wider text-[#007A8C]">
                3 Cam Kết Từ Gian Bếp WISH:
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

          {/* 2 Signature Craft Highlights + Everyday Treat */}
          <div className="lg:col-span-5 space-y-5">
            {BRAND_STORY_DOC.craftHighlights.map((item, idx) => (
              <div
                key={item.title}
                className={`rounded-3xl border-2 p-6 space-y-2 ${
                  idx === 0
                    ? "bg-[#FFF6FB] border-[#FF2E9B]"
                    : "bg-[#ECFDFF] border-[#00E5FF]"
                }`}
              >
                <span className="text-[10px] font-black uppercase tracking-widest text-[#1E1B18]/70 block">
                  {item.badge}
                </span>
                <h3 className="font-display text-2xl sm:text-3xl text-[#1E1B18]">
                  {item.title}
                </h3>
                <p className="text-xs font-black text-[#FF2E9B]">{item.viTitle}</p>
                <p className="text-xs text-[#4A3B32] leading-relaxed">{item.desc}</p>
              </div>
            ))}

            <div className="rounded-3xl border border-[#1E1B18]/15 bg-white p-5 space-y-1.5">
              <p className="text-xs font-black uppercase tracking-wider text-[#FF2E9B]">
                Dành Cho Mọi Khoảnh Khắc Tự Thưởng
              </p>
              <p className="text-xs text-[#4A3B32] leading-relaxed">
                Dù là một buổi chiều tan làm cần chút ngọt ngào, một buổi gặp gỡ bạn bè hay món quà sinh nhật tinh tế tại Sài Gòn, tủ bánh WISH luôn sẵn sàng cùng bạn lưu giữ niềm vui mỗi ngày.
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
                4 Giá trị cốt lõi và tinh thần ấm áp định hình từng chiếc bánh tại WISH.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
              {BRAND_STORY_DOC.coreValues.map((val) => (
                <div
                  key={val.en}
                  className="bg-white rounded-3xl border border-[#FE82DE]/60 p-5 shadow-sm space-y-2"
                >
                  <span
                    className={`inline-block w-8 h-8 rounded-full border border-[#1E1B18]/20 ${val.dotClass}`}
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

        {/* 3 Sweet Moments */}
        <section
          id="story"
          ref={momentsContainerRef}
          className="max-w-6xl mx-auto py-16 px-4 sm:px-6 lg:px-8 space-y-10"
        >
          <div className="text-center max-w-2xl mx-auto space-y-3">
            <span className="inline-flex items-center gap-1.5 px-3.5 py-1 rounded-full bg-[#FFF96D] border border-[#1E1B18] text-[10.5px] font-black uppercase tracking-wider text-[#1E1B18]">
              <WishesLaceHeartIcon size={13} className="text-[#FF2E9B]" />
              <span>Triết Lý Ngọt Ngào • Make a Wish</span>
            </span>
            <h2 className="font-display text-4xl sm:text-5xl text-[#FF2E9B]">
              {BRAND_STORY_DOC.bigIdea.subtitle}
            </h2>
            <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
              {BRAND_STORY_DOC.bigIdea.insight}
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {BRAND_STORY_DOC.storyMoments.map((moment, idx) => (
              <article
                key={moment.tag}
                className={`story-moment-card rounded-3xl border-2 p-6 flex flex-col justify-between space-y-5 ${
                  idx === 0
                    ? "bg-[#F6F6F7] border-[#1E1B18]/20"
                    : idx === 1
                    ? "wishes-pink-stripes border-[#FF2E9B]"
                    : "bg-[#ECFDFF] border-[#00E5FF]"
                }`}
              >
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="px-3 py-1 rounded-full bg-white border border-[#1E1B18]/20 text-[10px] font-black uppercase tracking-wider shrink-0">
                      {moment.tag}
                    </span>
                    <span className="text-[11px] font-bold text-[#4A3B32]">
                      {moment.setting}
                    </span>
                  </div>

                  <div className="bg-white/85 rounded-2xl p-4 space-y-2 border border-white/70">
                    <h3 className="font-display text-3xl text-[#FF2E9B]">
                      {moment.title}
                    </h3>
                    <p className="text-xs font-black text-[#1E1B18]">{moment.viTitle}</p>
                    <p className="text-xs text-[#1E1B18] leading-relaxed">
                      {moment.summary}
                    </p>
                  </div>
                </div>

                <ul className="pt-3 border-t border-[#1E1B18]/15 space-y-1.5 text-[11px] text-[#4A3B32] bg-white/75 rounded-xl p-3">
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
