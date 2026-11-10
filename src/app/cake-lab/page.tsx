"use client";
import React from "react";
import CakeLab from "@/components/CakeLab";
import Navbar from "@/components/Navbar";
import Colophon from "@/components/Colophon";

export default function CakeLabPage() {
  return (
    <main className="min-h-screen bg-wishes-cream text-wishes-brown flex flex-col justify-between">
      <Navbar />
      <div className="pt-24 pb-12 flex-1">
        <CakeLab />
      </div>
      <Colophon />
    </main>
  );
}
