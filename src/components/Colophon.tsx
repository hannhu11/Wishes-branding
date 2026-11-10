"use client";
import React from "react";
import Image from "next/image";

export default function Colophon() {
  return (
    <footer className="w-full bg-wishes-chocolate text-wishes-cream py-14 px-6 relative overflow-hidden">
      {/* Decorative top border */}
      <div className="absolute top-0 left-0 right-0 h-2 bg-gradient-to-r from-wishes-pink via-wishes-blue to-wishes-mint" />

      <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-6">
        {/* Brand & Tagline with Official Logo */}
        <div className="flex flex-col gap-2 items-center sm:items-start text-center sm:text-left">
          <div className="relative w-48 h-14">
            <Image
              src="/brand/logo-white.svg?v=2"
              alt="Wishes Pastry"
              fill
              className="object-contain object-center sm:object-left"
            />
          </div>
          <p className="text-xs uppercase font-display-bubbly tracking-widest text-wishes-pink">
            MAKE A WISH. TAKE A BITE.
          </p>
          <p className="text-xs text-wishes-cream/70 leading-relaxed font-sans max-w-md mt-1">
            Hệ thống nhận diện thương hiệu và giải pháp trải nghiệm số hóa cho tiệm bánh ngọt nghệ thuật boutique.
          </p>
        </div>

        <div className="text-[11px] text-wishes-cream/50 text-center sm:text-right self-center sm:self-end">
          <span>© 2026 Wishes Pastry Showcase. All rights reserved.</span>
        </div>
      </div>
    </footer>
  );
}
