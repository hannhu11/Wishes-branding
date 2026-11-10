"use client";
import React from "react";
import PackagingUnboxing from "@/components/PackagingUnboxing";
import Navbar from "@/components/Navbar";
import Colophon from "@/components/Colophon";

export default function PackagingPage() {
  return (
    <main className="min-h-screen bg-wishes-cream text-wishes-brown flex flex-col justify-between">
      <Navbar />
      <div className="pt-24 pb-12 flex-1">
        <PackagingUnboxing />
      </div>
      <Colophon />
    </main>
  );
}
