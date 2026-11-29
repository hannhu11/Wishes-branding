"use client";
import React, { useState, useEffect, useRef } from "react";
import { ArrowRight } from "lucide-react";
import { WishesStarIcon } from "@/components/icons/WishesIcons";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";

interface PreloaderProps {
  onComplete: () => void;
}

export default function Preloader({ onComplete }: PreloaderProps) {
  const [progress, setProgress] = useState(0);
  const [fadeOut, setFadeOut] = useState(false);
  const onCompleteRef = useRef(onComplete);
  onCompleteRef.current = onComplete;

  useEffect(() => {
    if (typeof window !== "undefined") {
      if (
        window.location.hash ||
        window.matchMedia("(prefers-reduced-motion: reduce)").matches
      ) {
        onCompleteRef.current();
        return;
      }
    }

    let t1: ReturnType<typeof setTimeout> | null = null;
    let t2: ReturnType<typeof setTimeout> | null = null;

    const interval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          t1 = setTimeout(() => {
            setFadeOut(true);
            t2 = setTimeout(() => onCompleteRef.current(), 350);
          }, 120);
          return 100;
        }
        return Math.min(100, prev + 8);
      });
    }, 24);

    return () => {
      clearInterval(interval);
      if (t1) clearTimeout(t1);
      if (t2) clearTimeout(t2);
    };
  }, []);

  return (
    <div
      className={`fixed inset-0 h-[100dvh] w-full z-50 flex flex-col justify-between bg-white overflow-hidden transition-opacity duration-500 ease-out select-none ${
        fadeOut ? "opacity-0 pointer-events-none" : "opacity-100"
      }`}
    >
      {/* Top Soft Pastel Curtain & Scalloped Pink Lace Trim (Zero Rectangles) */}
      <div className="w-full relative -mt-1">
        <div className="pt-1 bg-[#FFE3F3]">
          <div className="h-5 sm:h-7 bg-[#FFE3F3]" />
        </div>
        <PinkLaceScallop
          variant="white-top"
          fillColor="#FFE3F3"
          laceStrokeColor="#FF2E9B"
          className="relative -mt-[2px]"
        />
      </div>

      {/* Skip Action Positioned Clearly Below Top Scallop Curtain */}
      <button
        type="button"
        onClick={() => {
          setFadeOut(true);
          setTimeout(() => onCompleteRef.current(), 200);
        }}
        className="absolute top-14 sm:top-16 right-6 sm:right-10 z-20 px-4 py-2 rounded-full bg-white border border-[#FE82DE] text-xs font-bold text-[#1E1B18] hover:text-[#FF2E9B] hover:border-[#FF2E9B] transition-colors inline-flex items-center gap-1.5 shadow-sm"
      >
        <span>Vào tiệm ngay</span>
        <ArrowRight className="w-3.5 h-3.5" />
      </button>

      {/* Center Official Logo & Brand Slogan */}
      <div className="max-w-sm w-full mx-auto px-6 flex flex-col items-center text-center">
        <div className="flex items-center gap-3 mb-4">
          <WishesStarIcon size={20} className="text-[#00E5FF]" />
          <WishesStarIcon size={24} className="text-[#CEFF05]" variant="duo" accentColor="#1E1B18" />
          <WishesStarIcon size={20} className="text-[#FF2E9B]" />
        </div>

        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src="/brand/wish-logo.png"
          alt="WISH Pastry"
          width={220}
          height={102}
          className="w-48 sm:w-56 h-auto mb-3 object-contain"
        />

        <p className="font-display text-2xl sm:text-3xl text-[#1E1B18] mb-6">
          Make a Wish. Take a Bite.
        </p>

        <div className="w-full space-y-2">
          <div className="flex items-center justify-between text-xs font-bold text-[#4A3B32]">
            <span className="uppercase tracking-widest text-[10px]">
              Tiệm Bánh Thủ Công WISH
            </span>
            <span className="text-[#FF2E9B] tabular-nums">{progress}%</span>
          </div>
          <div className="w-full h-2 rounded-full bg-[#FFEAF6] overflow-hidden border border-[#FE82DE]/40">
            <div
              className="h-full bg-[#FF2E9B] transition-all duration-100 rounded-full"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      </div>

      {/* Bottom Scalloped Pink Lace Curtain Trim (Zero Rectangles) */}
      <div className="w-full relative -mb-1">
        <div className="w-full bg-white leading-none">
          <PinkLaceScallop
            variant="pink-bottom"
            fillColor="#FFE3F3"
            laceStrokeColor="#FF2E9B"
          />
        </div>
        <div className="relative z-10 -mt-[2px] h-6 sm:h-8 bg-[#FFE3F3]" />
      </div>
    </div>
  );
}
