"use client";
import React, { Suspense } from "react";
import { useSearchParams } from "next/navigation";
import Navbar from "@/components/Navbar";
import ProductMenu from "@/components/ProductMenu";
import CakeLab from "@/components/CakeLab";
import Colophon from "@/components/Colophon";
import CustomCursor from "@/components/CustomCursor";

function MenuContent() {
  const params = useSearchParams();
  const line = params.get("line");
  return (
    <>
      <ProductMenu initialLineId={line} />
      <div className="border-t-2 border-dashed border-[#FE82DE]/50 pt-6">
        <CakeLab />
      </div>
    </>
  );
}

export default function MenuPage() {
  return (
    <div className="min-h-screen bg-white text-[#1E1B18] flex flex-col">
      <CustomCursor />
      <Navbar />
      <main className="flex-1 pt-6">
        <Suspense fallback={<ProductMenu />}>
          <MenuContent />
        </Suspense>
      </main>
      <Colophon />
    </div>
  );
}
