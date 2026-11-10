"use client";
import React, { useState } from "react";
import Preloader from "@/components/Preloader";
import AudioPlayer from "@/components/AudioPlayer";
import CustomCursor from "@/components/CustomCursor";
import Navbar from "@/components/Navbar";
import HeroScene from "@/components/HeroScene";
import BrandStory from "@/components/BrandStory";
import ProductMenu from "@/components/ProductMenu";
import LabPackagingCTA from "@/components/LabPackagingCTA";
import Colophon from "@/components/Colophon";

export default function Home() {
  const [preloaderDone, setPreloaderDone] = useState(false);

  return (
    <main className="relative min-h-screen bg-wishes-cream text-wishes-brown overflow-x-hidden selection:bg-wishes-magenta/20 selection:text-wishes-magenta">
      {/* 1. Dual-Input Candle Blowing Preloader Ritual */}
      {!preloaderDone && (
        <Preloader onComplete={() => setPreloaderDone(true)} />
      )}

      {/* 2. Custom Whimsical Cursor */}
      <CustomCursor />

      {/* 3. Floating Ambient Soundscape Toggle */}
      <AudioPlayer />

      {/* 4. Boutique Awning & Navigation Bar */}
      <Navbar />

      {/* 5. Chapter 01: Persistent 3D Floating Cake Hero Section */}
      <HeroScene />

      {/* 6. Chapter 02: Brand Story & Triad (House • Star • Cake) */}
      <BrandStory />

      {/* 7. Chapter 03: Artisan E-Commerce Menu (4 Signature Pastries & Celebration Cakes) */}
      <ProductMenu />

      {/* 8. Chapter 04: The 3D World Gateway (Direct routes to 3D Cake Lab & 3D Packaging) */}
      <LabPackagingCTA />

      {/* 9. Colophon & Academic Graduation Credits */}
      <Colophon />
    </main>
  );
}
