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
import { WishesStarIcon } from "@/components/icons/WishesIcons";
import { useLanguage, type WishLanguage } from "@/context/LanguageContext";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}

interface LocalizedAboutContent {
  intro: string;
  eyebrow: string;
  story: string;
  storyHighlight: string;
  promisesHeading: string;
  directions: string[];
  craftHighlights: {
    badge: string;
    title: string;
    subtitle: string;
    desc: string;
  }[];
  closingHeading: string;
  closingBody: string;
  valuesSubtitle: string;
  coreValues: {
    title: string;
    subLabel: string;
    desc: string;
  }[];
  personalities: {
    title: string;
    subLabel: string;
    desc: string;
  }[];
  bigIdeaSubtitle: string;
  bigIdeaInsight: string;
  storyMoments: {
    id: string;
    title: string;
    subtitle: string;
    summary: string;
    notes: string[];
  }[];
  ctaLabel: string;
}

const ABOUT_CONTENT: Record<WishLanguage, LocalizedAboutContent> = {
  vi: {
    intro: BRAND_STORY_DOC.intro,
    eyebrow: "Câu Chuyện Thương Hiệu",
    story: BRAND_STORY_DOC.story,
    storyHighlight:
      "Đối với WISH, mỗi chiếc bánh không chỉ đơn thuần là một món ăn mà còn là cách mang đến sự ấm áp, niềm vui và những khoảnh khắc đáng nhớ.",
    promisesHeading: "3 Cam Kết Từ Gian Bếp WISH:",
    directions: BRAND_STORY_DOC.directions,
    craftHighlights: BRAND_STORY_DOC.craftHighlights.map((item) => ({
      badge: item.badge,
      title: item.title,
      subtitle: item.viTitle,
      desc: item.desc,
    })),
    closingHeading: "Dành Cho Mọi Khoảnh Khắc Tự Thưởng",
    closingBody:
      "Dù là một buổi chiều tan làm cần chút ngọt ngào, một buổi gặp gỡ bạn bè hay món quà sinh nhật tinh tế tại Sài Gòn, tủ bánh WISH luôn sẵn sàng cùng bạn lưu giữ niềm vui mỗi ngày.",
    valuesSubtitle:
      "4 Giá trị cốt lõi và tinh thần ấm áp định hình từng chiếc bánh tại WISH.",
    coreValues: BRAND_STORY_DOC.coreValues.map((val) => ({
      title: val.en,
      subLabel: val.vi,
      desc: val.desc,
    })),
    personalities: BRAND_STORY_DOC.personalities.map((p) => ({
      title: p.en,
      subLabel: p.vi,
      desc: p.desc,
    })),
    bigIdeaSubtitle: BRAND_STORY_DOC.bigIdea.subtitle,
    bigIdeaInsight: BRAND_STORY_DOC.bigIdea.insight,
    storyMoments: BRAND_STORY_DOC.storyMoments.map((moment, index) => ({
      id: `moment-${index + 1}`,
      title: moment.title,
      subtitle: moment.viTitle,
      summary: moment.summary,
      notes: moment.notes,
    })),
    ctaLabel: "Chọn Bánh Tự Thưởng Ngay",
  },
  en: {
    intro:
      "WISH is an artisanal pastry house specializing in sculptural cakes, cookies, cinnamon rolls, and tarts. True to our name, WISH turns small everyday cravings into sweet, memorable moments.",
    eyebrow: "Brand Story",
    story:
      "WISH believes that wishes do not have to be grand dreams. Sometimes, a simple wish is just the pastry you are craving, a flavor that brings back warm memories, or a sweet gift for someone you cherish.",
    storyHighlight:
      "For WISH, each pastry is more than just food—it is how we share warmth, delight, and lasting memories.",
    promisesHeading: "3 Promises From WISH Kitchen:",
    directions: [
      "Handcrafted pastries baked fresh every day.",
      "Creative flavors balancing comforting nostalgia with playful surprises.",
      "Meticulous, aesthetic presentation crafted with care.",
    ],
    craftHighlights: [
      {
        badge: "01 • Visual Cake Artistry",
        title: "Visual Cake Artistry",
        subtitle: "Sculptural Cake Artistry",
        desc: "WISH turns cakes into edible works of art featuring signature sculpted cat silhouettes and vibrant pop-pastel palettes that leave an unforgettable first impression.",
      },
      {
        badge: "02 • Flavor Experiences",
        title: "Flavor Experiences",
        subtitle: "Multi-Layered Taste & Texture",
        desc: "Pairing inventive flavors, contrasting crisp-and-velvety textures, and thoughtfully selected ingredients baked fresh every morning.",
      },
    ],
    closingHeading: "For Every Self-Treating Moment",
    closingBody:
      "Whether it is an after-work afternoon calling for a sweet pause, a cozy catch-up with friends, or a thoughtful birthday gift in Saigon, the WISH counter is always ready to help you savor everyday joy.",
    valuesSubtitle:
      "4 core values and the warm spirit shaping every pastry crafted at WISH.",
    coreValues: [
      {
        title: "Creativity",
        subLabel: "Inventive Spirit",
        desc: "Continuously exploring new flavors, textures, and sculptural decorating ideas.",
      },
      {
        title: "Craftsmanship",
        subLabel: "Handcrafted Precision",
        desc: "Devoting meticulous care and thoughtful refinement to every single pastry.",
      },
      {
        title: "Freshness",
        subLabel: "Baked Daily",
        desc: "Serving freshly baked batches straight from the oven every day at peak flavor.",
      },
      {
        title: "Delight",
        subLabel: "Pure Joy",
        desc: "Sparking small, uplifting moments of happiness through every bite.",
      },
    ],
    personalities: [
      {
        title: "Warm",
        subLabel: "Friendly & Cozy",
        desc: "Welcoming, approachable, and effortlessly comforting.",
      },
      {
        title: "Thoughtful",
        subLabel: "Detail-Oriented",
        desc: "Attentive to every little detail from recipe to packaging.",
      },
      {
        title: "Playful",
        subLabel: "Whimsical & Bright",
        desc: "Awakening curiosity and joyful little surprises.",
      },
      {
        title: "Charming",
        subLabel: "Sweet & Refined",
        desc: "Delicate sweetness paired with joyful aesthetic craft.",
      },
    ],
    bigIdeaSubtitle: "The Sweet Revenge of an Adult",
    bigIdeaInsight:
      "As children, we often had to wait for an adult's permission, pocket money, or a special occasion just to enjoy the cake we wanted. As adults, we finally get to decide—yet we still keep the habit of postponing our own joy.",
    storyMoments: [
      {
        id: "moment-1",
        title: "After Work",
        subtitle: "Unwinding After a Long Day",
        summary:
          "Coming home after a busy day with a WISH pastry box in hand. Even one peek through the charming cutout window is enough to melt the fatigue away.",
        notes: [
          "Open the soothing pink and pastel-blue house gift box.",
          "Savor your very first bite the moment you arrive home.",
        ],
      },
      {
        id: "moment-2",
        title: "A Wish Come True",
        subtitle: "A Sweet Wish Realized",
        summary:
          "Silky flour, freshly whipped cream, and sparkling star sprinkles come together to craft the exact cake you have been wishing for.",
        notes: [
          "Hand-piped buttercream swirls finished with pastel star sprinkles.",
          "Tucked neatly inside a WISH gift box with our signature star spoon.",
        ],
      },
      {
        id: "moment-3",
        title: "Enjoy The Moment",
        subtitle: "Treat Yourself Freely",
        summary:
          "No holiday or anyone's permission required—today's pastry is a sweet little gift you choose to give yourself.",
        notes: [
          "You don't need a reason to treat yourself.",
          "Have cake when you're happy, tired, or simply craving something sweet.",
        ],
      },
    ],
    ctaLabel: "Treat Yourself Today",
  },
};

export default function AboutPage() {
  const { lang } = useLanguage();
  const copy = ABOUT_CONTENT[lang];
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
        <section className="wishes-pink-stripes pt-16 sm:pt-20 pb-14 px-4 sm:px-6 lg:px-10 border-b border-[#FF2E9B]/10">
          <div className="max-w-4xl mx-auto text-center space-y-4">
            <h1 className="font-display text-5xl sm:text-6xl text-[#FF2E9B]">
              Make a Wish. Take a Bite.
            </h1>

            <p className="text-sm sm:text-base text-[#1E1B18] leading-relaxed font-medium">
              {copy.intro}
            </p>
          </div>
        </section>

        {/* Unified Editorial Letter: Story + 01 & 02 Craft + Warm Sign-Off */}
        <section className="max-w-[1380px] mx-auto py-14 px-4 sm:px-6 lg:px-10">
          <div className="bg-white rounded-3xl border border-[#FF2E9B]/[0.12] p-6 sm:p-10 lg:p-12 shadow-[0_12px_36px_rgba(255,46,155,0.06)] space-y-8">
            {/* Letter Opening */}
            <div className="space-y-4">
              <span className="text-[11px] font-black uppercase tracking-widest text-[#FF2E9B] block">
                {copy.eyebrow}
              </span>
              <h2 className="font-display text-3xl sm:text-5xl text-[#1E1B18]">
                Sweet Wish Every Day
              </h2>
              <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
                {copy.story}
              </p>
              <p className="text-xs sm:text-sm text-[#1E1B18] leading-relaxed font-semibold">
                {copy.storyHighlight}
              </p>

              <div className="pt-4 border-t border-dashed border-[#FF2E9B]/15 space-y-2.5">
                <p className="text-xs font-black uppercase tracking-wider text-[#D4167A]">
                  {copy.promisesHeading}
                </p>
                <ul className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs sm:text-sm text-[#1E1B18]">
                  {copy.directions.map((dir, index) => (
                    <li key={index} className="flex items-start gap-2.5">
                      <span className="h-[1.45em] inline-flex items-center shrink-0">
                        <WishesStarIcon size={14} className="text-[#FF2E9B]" />
                      </span>
                      <span>{dir}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            {/* 01 & 02 Side-by-Side Row Inside the Same Editorial Letter */}
            <div className="pt-8 border-t border-dashed border-[#FF2E9B]/15 grid grid-cols-1 md:grid-cols-2 gap-8 md:divide-x md:divide-[#FF2E9B]/[0.12]">
              {copy.craftHighlights.map((item, idx) => (
                <div
                  key={item.title}
                  className={`space-y-2 ${idx === 1 ? "md:pl-8" : ""}`}
                >
                  <span className="text-[10.5px] font-black uppercase tracking-widest block text-[#FF2E9B]">
                    {item.badge}
                  </span>
                  <h3 className="font-display text-2xl sm:text-3xl text-[#1E1B18]">
                    {item.title}
                  </h3>
                  <p className="text-xs font-black text-[#FF2E9B]">{item.subtitle}</p>
                  <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
                    {item.desc}
                  </p>
                </div>
              ))}
            </div>

            {/* Warm Letter Closing / Sign-Off */}
            <div className="pt-7 border-t border-dashed border-[#FF2E9B]/15 space-y-2">
              <p className="text-xs font-black uppercase tracking-wider text-[#FF2E9B]">
                {copy.closingHeading}
              </p>
              <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
                {copy.closingBody}
              </p>
            </div>
          </div>
        </section>

        {/* 4 Core Values & 4 Personalities */}
        <section className="bg-[#FFF6FB] py-14 px-4 sm:px-6 lg:px-10 border-y border-[#FF2E9B]/10">
          <div className="max-w-[1380px] mx-auto space-y-10">
            <div className="text-center max-w-xl mx-auto">
              <h2 className="font-display text-4xl text-[#FF2E9B]">
                Core Values &amp; Personality
              </h2>
              <p className="text-xs sm:text-sm text-[#4A3B32] mt-1">
                {copy.valuesSubtitle}
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
              {copy.coreValues.map((val) => (
                <div
                  key={val.title}
                  className="bg-white rounded-3xl border border-[#FF2E9B]/[0.12] p-5 shadow-[0_10px_28px_rgba(255,46,155,0.05)] space-y-2"
                >
                  <h3 className="font-display text-2xl text-[#1E1B18]">{val.title}</h3>
                  <p className="text-xs font-black text-[#FF2E9B]">{val.subLabel}</p>
                  <p className="text-xs text-[#4A3B32] leading-relaxed">{val.desc}</p>
                </div>
              ))}
            </div>

            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              {copy.personalities.map((p) => (
                <div
                  key={p.title}
                  className="bg-white rounded-2xl border border-[#00E5FF]/25 p-4 text-center shadow-[0_8px_24px_rgba(0,229,255,0.05)] space-y-1"
                >
                  <p className="font-display text-2xl text-[#007A8C]">{p.title}</p>
                  <p className="text-xs font-black text-[#1E1B18]">{p.subLabel}</p>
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
            <h2 className="font-display text-4xl sm:text-5xl text-[#FF2E9B]">
              {copy.bigIdeaSubtitle}
            </h2>
            <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
              {copy.bigIdeaInsight}
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-stretch">
            {copy.storyMoments.map((moment) => (
              <article
                key={moment.id}
                className="story-moment-card rounded-3xl border-0 bg-[#DFF7FF] p-6 flex flex-col gap-4"
              >
                <div className="flex-1 bg-white/85 rounded-2xl p-4 space-y-2 border border-white/70">
                  <h3 className="font-display text-3xl text-[#FF2E9B]">
                    {moment.title}
                  </h3>
                  <p className="text-xs font-black text-[#1E1B18]">{moment.subtitle}</p>
                  <p className="text-xs text-[#1E1B18] leading-relaxed">
                    {moment.summary}
                  </p>
                </div>

                <ul className="space-y-1.5 text-[11px] text-[#4A3B32] bg-white/80 rounded-xl p-3">
                  {moment.notes.map((note, idx) => (
                    <li key={idx} className="flex items-start gap-2">
                      <span className="h-[1.45em] inline-flex items-center shrink-0">
                        <WishesStarIcon size={11} className="text-[#FF2E9B]" />
                      </span>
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
              <span>{copy.ctaLabel}</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </section>
      </main>

      <Colophon />
    </div>
  );
}
