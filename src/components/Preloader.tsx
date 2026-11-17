"use client";
import React, { useState, useEffect, useRef } from "react";
import Image from "next/image";
import confetti from "canvas-confetti";
import { ArrowRight } from "lucide-react";
import { WishesHouseStarIcon, WishesCandleIcon, WishesStarIcon } from "@/components/icons/WishesIcons";

interface PreloaderProps {
  onComplete: () => void;
}

export default function Preloader({ onComplete }: PreloaderProps) {
  const [progress, setProgress] = useState(0);
  const [isExtinguished, setIsExtinguished] = useState(false);
  const [fadeOut, setFadeOut] = useState(false);
  const onCompleteRef = useRef(onComplete);
  onCompleteRef.current = onComplete;

  useEffect(() => {
    if (typeof window !== "undefined") {
      if (window.location.hash || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
        onCompleteRef.current();
        return;
      }
    }

    const onHashChange = () => {
      if (window.location.hash) {
        onCompleteRef.current();
      }
    };
    window.addEventListener("hashchange", onHashChange);

    let doneTimeout1: ReturnType<typeof setTimeout> | null = null;
    let doneTimeout2: ReturnType<typeof setTimeout> | null = null;

    const interval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          doneTimeout1 = setTimeout(() => {
            setFadeOut(true);
            doneTimeout2 = setTimeout(() => onCompleteRef.current(), 380);
          }, 180);
          return 100;
        }
        const step = prev < 65 ? 6 : prev < 90 ? 4 : 3;
        return Math.min(100, prev + step);
      });
    }, 28);

    return () => {
      clearInterval(interval);
      if (doneTimeout1) clearTimeout(doneTimeout1);
      if (doneTimeout2) clearTimeout(doneTimeout2);
      window.removeEventListener("hashchange", onHashChange);
    };
  }, []);

  const triggerWishCelebration = () => {
    if (isExtinguished) return;
    setIsExtinguished(true);

    confetti({
      particleCount: 55,
      spread: 58,
      origin: { y: 0.52 },
      colors: ["#ED3995", "#5ECAE7", "#FAF076", "#CBDB2C", "#FFFFFF"],
    });

    setTimeout(() => {
      setFadeOut(true);
      setTimeout(onComplete, 420);
    }, 320);
  };

  return (
    <div
      className={`fixed inset-0 z-50 flex flex-col items-center justify-center bg-[#FFF9F5] transition-all duration-700 ease-out select-none ${
        fadeOut ? "opacity-0 pointer-events-none -translate-y-4" : "opacity-100"
      }`}
    >
      {/* Subtle architectural hairline frame */}
      <div className="absolute inset-5 sm:inset-8 border border-[#544013]/10 rounded-[28px] pointer-events-none" />

      {/* Instant Skip Button */}
      <button
        type="button"
        onClick={() => {
          setFadeOut(true);
          setTimeout(onComplete, 260);
        }}
        className="absolute top-8 right-8 sm:top-12 sm:right-12 z-20 px-4 py-2 rounded-full bg-white border border-[#544013]/15 text-[11px] font-bold text-[#544013]/80 hover:text-[#ED3995] hover:border-[#ED3995]/40 transition-colors flex items-center gap-1.5"
      >
        <span>Vào tiệm ngay</span>
        <ArrowRight className="w-3.5 h-3.5" />
      </button>

      {/* Minimalist Editorial Stage */}
      <div className="relative z-10 max-w-md w-full px-8 flex flex-col items-center text-center">
        <div className="mb-5 text-[#ED3995] transition-transform duration-500">
          <WishesHouseStarIcon size={56} variant="duo" accentColor="#FAF076" />
        </div>

        <div className="relative w-44 sm:w-52 h-14 mb-2">
          <Image
            src="/brand/logo-magenta.svg?v=3"
            alt="Wishes Boutique Pastry"
            fill
            priority
            className="object-contain"
          />
        </div>

        <p className="text-[10px] tracking-[0.28em] uppercase font-bold text-[#544013]/65 mb-8">
          THE LITTLE TOY HOUSE • SÀI GÒN
        </p>

        {/* Interactive Wish Candle Trigger */}
        <button
          type="button"
          onClick={triggerWishCelebration}
          className="group inline-flex items-center gap-2.5 px-5 py-2.5 rounded-full bg-white border border-[#ED3995]/25 hover:border-[#ED3995] transition-all shadow-sm mb-8"
        >
          <WishesCandleIcon size={18} className="text-[#ED3995]" accentColor="#FAF076" />
          <span className="text-xs font-bold text-[#544013] group-hover:text-[#ED3995] transition-colors">
            Chạm thắp điều ước mở cửa tiệm
          </span>
          <WishesStarIcon size={13} className="text-[#ED3995]" />
        </button>

        {/* Kinetic Counter & Hairline Progress */}
        <div className="w-full max-w-xs space-y-2.5">
          <div className="flex items-baseline justify-between font-display">
            <span className="text-[10px] uppercase tracking-[0.2em] font-bold text-[#544013]/55">
              Make a wish, take a bite
            </span>
            <span className="text-2xl font-black text-[#ED3995] tabular-nums">
              {String(progress).padStart(2, "0")}
              <span className="text-xs text-[#544013]/45 font-bold ml-0.5">%</span>
            </span>
          </div>
          <div className="w-full h-[2px] bg-[#544013]/10 overflow-hidden rounded-full">
            <div
              className="h-full bg-[#ED3995] transition-all duration-150 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
