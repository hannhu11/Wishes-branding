"use client";
import React, { useCallback, useState } from "react";
import Preloader from "@/components/Preloader";
import AudioPlayer from "@/components/AudioPlayer";
import CustomCursor from "@/components/CustomCursor";
import Navbar from "@/components/Navbar";
import ToyhouseScrollytelling from "@/components/ToyhouseScrollytelling";
import ProductMenu from "@/components/ProductMenu";
import Colophon from "@/components/Colophon";

export default function Home() {
  const [preloaderDone, setPreloaderDone] = useState(false);
  const handlePreloaderComplete = useCallback(() => setPreloaderDone(true), []);

  return (
    <main className="relative min-h-screen bg-[#FFF9F5] text-[#544013] selection:bg-[#ED3995]/20 selection:text-[#ED3995]">
      {/* 1. Minimalist Editorial Preloader (00 - 100%) */}
      {!preloaderDone && <Preloader onComplete={handlePreloaderComplete} />}

      {/* 2. Custom Brand Star Cursor */}
      <CustomCursor />

      {/* 3. Ambient Boutique Soundscape Toggle */}
      <AudioPlayer />

      {/* 4. Pauseable Accessible Boutique Navbar */}
      <Navbar />

      {/* 5. Chapters 01 - 04: The Toyhouse Pastry Ballet Scrollytelling */}
      <ToyhouseScrollytelling />

      {/* 6. Curated 42-Item Unique Pastry & Celebration Cake Lookbook */}
      <ProductMenu />

      {/* 7. Storefront & Graduation Colophon */}
      <Colophon />
    </main>
  );
}
