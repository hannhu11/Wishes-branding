"use client";
import React from "react";
import Navbar from "@/components/Navbar";
import Colophon from "@/components/Colophon";
import CustomCursor from "@/components/CustomCursor";
import WishClubView from "@/components/WishClubView";

export default function WishClubPage() {
  return (
    <div className="min-h-screen bg-white text-[#1E1B18] flex flex-col">
      <CustomCursor />
      <Navbar />
      <main className="flex-1">
        <WishClubView />
      </main>
      <Colophon />
    </div>
  );
}
