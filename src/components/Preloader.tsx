"use client";
import React, { useState, useEffect, useRef } from "react";
import Image from "next/image";
import confetti from "canvas-confetti";
import { Star, ArrowRight, Heart, Wind } from "lucide-react";

interface PreloaderProps {
  onComplete: () => void;
}

export default function Preloader({ onComplete }: PreloaderProps) {
  const [progress, setProgress] = useState(0);
  const [isExtinguished, setIsExtinguished] = useState(false);
  const [fadeOut, setFadeOut] = useState(false);
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    // Check if user came from hash anchor
    if (typeof window !== "undefined" && window.location.hash) {
      onComplete();
      return;
    }

    // Smooth luxury progress animation (0 to 100% in 1.4s)
    const interval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          setTimeout(() => {
            setFadeOut(true);
            setTimeout(() => {
              onComplete();
            }, 600);
          }, 300);
          return 100;
        }
        // Ease out as it approaches 100
        const step = prev < 60 ? 4 : prev < 90 ? 3 : 2;
        return Math.min(100, prev + step);
      });
    }, 35);

    return () => clearInterval(interval);
  }, [onComplete]);

  // Optional manual extinguish interaction
  const triggerWishCelebration = () => {
    if (isExtinguished) return;
    setIsExtinguished(true);

    confetti({
      particleCount: 70,
      spread: 60,
      origin: { y: 0.5 },
      colors: ["#ED3995", "#5ECAE7", "#FAF076", "#CBDB2C", "#FFFFFF"],
    });

    setTimeout(() => {
      setFadeOut(true);
      setTimeout(() => {
        onComplete();
      }, 500);
    }, 400);
  };

  return (
    <div
      className={`fixed inset-0 z-50 flex flex-col items-center justify-center bg-wishes-cream transition-all duration-700 ease-out select-none ${
        fadeOut ? "opacity-0 pointer-events-none -translate-y-8" : "opacity-100"
      }`}
    >
      {/* Background ambient gradient glow */}
      <div className="absolute inset-0 bg-radial-gradient pointer-events-none opacity-40" />
      <div className="absolute top-1/4 left-1/4 w-80 h-80 rounded-full bg-wishes-magenta/10 blur-3xl pointer-events-none" />
      <div className="absolute bottom-1/4 right-1/4 w-80 h-80 rounded-full bg-wishes-sky/10 blur-3xl pointer-events-none" />

      {/* Instant Skip Button */}
      <button
        onClick={() => {
          setFadeOut(true);
          setTimeout(onComplete, 300);
        }}
        className="absolute top-6 right-6 z-20 px-4 py-2 rounded-full bg-white/80 hover:bg-white border border-wishes-brown/15 text-xs font-bold text-wishes-brown/80 hover:text-wishes-magenta transition-all flex items-center gap-1.5 shadow-sm"
      >
        <span>Vào tiệm ngay</span>
        <ArrowRight className="w-3.5 h-3.5" />
      </button>

      {/* Central Brand Emblem Stage */}
      <div className="relative z-10 max-w-sm w-full px-6 flex flex-col items-center text-center">
        {/* Brand Logo from LOGOGUILINE.ai */}
        <div className="relative w-48 sm:w-56 h-16 sm:h-20 mb-3 animate-fade-in">
          <Image
            src="/brand/logo-magenta.svg?v=2"
            alt="Wishes Boutique Pastry"
            fill
            priority
            className="object-contain"
          />
        </div>

        <p className="text-[10px] sm:text-[11px] text-wishes-magenta font-black tracking-widest uppercase mb-8">
          MAKE A WISH. TAKE A BITE.
        </p>

        {/* Interactive Candle / Wishing Star Centerpiece */}
        <div
          onClick={triggerWishCelebration}
          className="relative my-2 cursor-pointer group flex flex-col items-center transition-transform hover:scale-105"
          title="Chạm để thắp sáng điều ước!"
        >
          {/* Wishing Star Flame */}
          <div className="relative w-10 h-12 flex items-center justify-center">
            <div className="absolute w-6 h-8 rounded-full bg-gradient-to-t from-yellow-300 via-pink-400 to-wishes-magenta blur-[2px] animate-pulse" />
            <Star className="w-6 h-6 text-wishes-yellow-gold fill-wishes-yellow-gold relative z-10 animate-bounce" />
          </div>

          {/* Candle / Stem */}
          <div className="w-8 h-20 rounded-t-xl bg-gradient-to-b from-[#FFE4F2] via-white to-wishes-cream border border-wishes-magenta/25 shadow-md flex items-center justify-center relative overflow-hidden">
            <Heart className="w-3.5 h-3.5 text-wishes-magenta/40" />
          </div>

          <span className="mt-3 text-[11px] font-bold text-wishes-brown/60 group-hover:text-wishes-magenta transition-colors flex items-center gap-1">
            <span>Chạm để gửi điều ước</span>
            <Star className="w-3 h-3 text-wishes-yellow-gold fill-wishes-yellow-gold" />
          </span>
        </div>

        {/* Luxury Progress Bar & Percentage */}
        <div className="w-full mt-6 space-y-2">
          <div className="w-full h-1.5 rounded-full bg-wishes-brown/10 overflow-hidden relative">
            <div
              className="h-full bg-gradient-to-r from-wishes-magenta via-wishes-yellow to-wishes-sky transition-all duration-150 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
          <div className="flex items-center justify-between text-[11px] font-mono font-bold text-wishes-brown/60">
            <span>Đang chuẩn bị mẻ bánh mới...</span>
            <span className="text-wishes-magenta font-black">{progress}%</span>
          </div>
        </div>
      </div>
    </div>
  );
}
