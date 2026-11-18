"use client";
import React from "react";
import AudioPlayer from "@/components/AudioPlayer";
import CustomCursor from "@/components/CustomCursor";
import Navbar from "@/components/Navbar";
import ToyhouseScrollytelling from "@/components/ToyhouseScrollytelling";
import ProductMenu from "@/components/ProductMenu";
import Colophon from "@/components/Colophon";

export default function Home() {
  return (
    <main className="relative min-h-screen bg-[#FFF9F5] text-[#544013] selection:bg-[#ED3995]/20 selection:text-[#ED3995]">
      {/* 1. Custom Brand Star Cursor */}
      <CustomCursor />

      {/* 2. Ambient Boutique Soundscape Toggle */}
      <AudioPlayer />

      {/* 3. Pauseable Accessible Boutique Navbar */}
      <Navbar />

      {/* 4. Chapters 01 - 04: The Toyhouse Pastry Ballet Scrollytelling */}
      <ToyhouseScrollytelling />

      {/* 5. Curated 42-Item Unique Pastry & Celebration Cake Lookbook */}
      <ProductMenu />

      {/* 6. Storefront Colophon */}
      <Colophon />
    </main>
  );
}
