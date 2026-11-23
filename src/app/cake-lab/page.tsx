"use client";
import React from "react";
import CakeLab from "@/components/CakeLab";
import Navbar from "@/components/Navbar";
import Colophon from "@/components/Colophon";
import CustomCursor from "@/components/CustomCursor";

export default function CakeLabPage() {
  return (
    <div className="min-h-screen bg-white text-[#1E1B18] flex flex-col justify-between">
      <CustomCursor />
      <Navbar />
      <main className="pt-8 pb-12 flex-1">
        <CakeLab />
      </main>
      <Colophon />
    </div>
  );
}
