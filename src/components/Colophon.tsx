"use client";
import React, { useState } from "react";
import Link from "next/link";
import { ArrowUp, Mail, MapPin, Globe, Check } from "lucide-react";
import { BRAND_CONTACT } from "@/data/wishesData";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";
import {
  WishesInstagramIcon,
  WishesStarIcon,
  WishesLaceHeartIcon,
} from "@/components/icons/WishesIcons";

export default function Colophon() {
  const [emailInput, setEmailInput] = useState("");
  const [subscribed, setSubscribed] = useState(false);

  const handleSubscribe = (e: React.FormEvent) => {
    e.preventDefault();
    if (!emailInput.trim()) return;
    setSubscribed(true);
    setEmailInput("");
  };

  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <footer className="w-full relative mt-12">
      {/* Top Pink Scalloped Lace Edge (Matches Figma Template Node 1-4) */}
      <PinkLaceScallop
        variant="pink-bottom"
        fillColor="#FF2E9B"
        laceStrokeColor="#FFFFFF"
      />

      {/* Pink Striped Footer Canvas */}
      <div className="wishes-pink-footer-stripes text-white pt-10 pb-8 px-4 sm:px-6 lg:px-8 relative">
        <div className="max-w-6xl mx-auto">
          {/* 4-Column Figma Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8 pb-10">
            {/* Column 1: Newsletter / Wish Club */}
            <div className="space-y-3">
              <div className="flex items-center gap-2">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src="/brand/wishes-full-logo-white.svg"
                  alt="Wishes Logo"
                  width={118}
                  height={40}
                  className="h-9 w-auto"
                />
              </div>
              <h3 className="text-sm font-black uppercase tracking-wider text-[#FFF96D]">
                Wish Club
              </h3>
              <p className="text-xs text-white/90 leading-relaxed">
                Nhận thông báo mẻ bánh mới mỗi ngày &amp; ưu đãi tự thưởng dành riêng cho bạn tại Gò Vấp.
              </p>

              <form onSubmit={handleSubscribe} className="flex items-center gap-1.5 pt-1">
                <input
                  type="email"
                  required
                  value={emailInput}
                  onChange={(e) => setEmailInput(e.target.value)}
                  placeholder="Email của bạn..."
                  aria-label="Email nhận tin từ WISHES"
                  className="flex-1 min-w-0 px-3 py-2 rounded-lg bg-white text-[#1E1B18] text-xs font-medium placeholder:text-[#6E5D53] focus:outline-none focus:ring-2 focus:ring-[#00E5FF]"
                />
                <button
                  type="submit"
                  className="px-3.5 py-2 rounded-lg bg-[#FFF96D] hover:bg-[#CEFF05] text-[#1E1B18] text-xs font-black transition-colors shrink-0"
                >
                  {subscribed ? <Check className="w-4 h-4" /> : "GỬI"}
                </button>
              </form>
              {subscribed && (
                <p className="text-[11px] font-bold text-[#CEFF05]">
                  Cảm ơn bạn đã gia nhập WISHES Wish Club!
                </p>
              )}
            </div>

            {/* Column 2: 5 Product Lines */}
            <div className="space-y-3">
              <h3 className="text-sm font-black uppercase tracking-wider text-white flex items-center gap-1.5">
                <WishesStarIcon size={14} className="text-[#FFF96D]" />
                <span>5 Dòng Bánh Cốt Lõi</span>
              </h3>
              <ul className="space-y-2 text-xs text-white/95 font-medium">
                <li>
                  <Link href="/menu?line=croissant" className="hover:text-[#FFF96D] transition-colors flex items-center justify-between border-b border-white/15 pb-1.5">
                    <span>01. Croissant</span>
                    <span className="font-bold text-[#FFF96D]">55k – 65k</span>
                  </Link>
                </li>
                <li>
                  <Link href="/menu?line=cinnamon-roll" className="hover:text-[#FFF96D] transition-colors flex items-center justify-between border-b border-white/15 pb-1.5">
                    <span>02. Cinnamon Roll</span>
                    <span className="font-bold text-[#FFF96D]">45k</span>
                  </Link>
                </li>
                <li>
                  <Link href="/menu?line=cookie" className="hover:text-[#FFF96D] transition-colors flex items-center justify-between border-b border-white/15 pb-1.5">
                    <span>03. Cookie Gấu &amp; Sao</span>
                    <span className="font-bold text-[#FFF96D]">20k – 50k</span>
                  </Link>
                </li>
                <li>
                  <Link href="/menu?line=egg-tart" className="hover:text-[#FFF96D] transition-colors flex items-center justify-between border-b border-white/15 pb-1.5">
                    <span>04. Egg Tart (8 Vị)</span>
                    <span className="font-bold text-[#FFF96D]">25k</span>
                  </Link>
                </li>
                <li>
                  <Link href="/menu?line=big-cakes" className="hover:text-[#FFF96D] transition-colors flex items-center justify-between">
                    <span>05. Big &amp; Small Cakes</span>
                    <span className="font-bold text-[#FFF96D]">75k – 450k</span>
                  </Link>
                </li>
              </ul>
            </div>

            {/* Column 3: Tags (Matches Figma Template Boxed Tags) */}
            <div className="space-y-3">
              <h3 className="text-sm font-black uppercase tracking-wider text-white flex items-center gap-1.5">
                <WishesLaceHeartIcon size={14} className="text-[#00E5FF]" />
                <span>Khám Phá Nhanh</span>
              </h3>
              <div className="flex flex-wrap gap-2">
                {[
                  { label: "Big Cakes 12-16cm", href: "/menu?line=big-cakes" },
                  { label: "Small Cakes 10cm", href: "/menu?line=small-cakes" },
                  { label: "Tự Dán Bánh 2D", href: "/cake-lab" },
                  { label: "TVC Storyboard", href: "/about#tvc" },
                  { label: "Sweet Revenge", href: "/about" },
                  { label: "Bao Bì Size L-XS", href: "/packaging" },
                  { label: "Thìa Ngôi Sao", href: "/packaging#spoon" },
                  { label: "CIP System", href: "/packaging#cip" },
                ].map((tag) => (
                  <Link
                    key={tag.label}
                    href={tag.href}
                    className="px-2.5 py-1 rounded border border-white/55 bg-white/10 hover:bg-white hover:text-[#FF2E9B] text-[11px] font-bold transition-colors"
                  >
                    {tag.label}
                  </Link>
                ))}
              </div>
            </div>

            {/* Column 4: Official 70% Address & Contact */}
            <div className="space-y-3">
              <h3 className="text-sm font-black uppercase tracking-wider text-white">
                Liên Hệ Cửa Hàng
              </h3>
              <div className="space-y-2 text-xs text-white/95 leading-relaxed">
                <p className="flex items-start gap-2">
                  <MapPin className="w-4 h-4 text-[#FFF96D] shrink-0 mt-0.5" />
                  <span>{BRAND_CONTACT.address}</span>
                </p>
                <p className="flex items-center gap-2">
                  <Mail className="w-4 h-4 text-[#FFF96D] shrink-0" />
                  <a href={`mailto:${BRAND_CONTACT.email}`} className="hover:underline">
                    {BRAND_CONTACT.email}
                  </a>
                </p>
                <p className="flex items-center gap-2">
                  <Globe className="w-4 h-4 text-[#00E5FF] shrink-0" />
                  <a
                    href={`https://${BRAND_CONTACT.website}`}
                    target="_blank"
                    rel="noreferrer"
                    className="hover:underline font-bold"
                  >
                    {BRAND_CONTACT.website}
                  </a>
                </p>
              </div>

              {/* Clean Custom Social Links (Zero Trash Icons) */}
              <div className="flex items-center gap-2.5 pt-2">
                <a
                  href={BRAND_CONTACT.instagramUrl}
                  target="_blank"
                  rel="noreferrer"
                  aria-label="Instagram @wishes.bake"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-white text-[#FF2E9B] text-xs font-black hover:bg-[#FFF96D] hover:text-[#1E1B18] transition-colors"
                >
                  <WishesInstagramIcon size={15} />
                  <span>{BRAND_CONTACT.instagram}</span>
                </a>
              </div>
            </div>
          </div>

          {/* Dashed Divider & Bottom Copyright Strip */}
          <div className="wishes-stitch-divider pt-6 flex flex-col sm:flex-row items-center justify-between gap-3 text-[11px] text-white/90">
            <div className="flex flex-wrap items-center justify-center gap-4 font-bold">
              <Link href="/" className="hover:text-[#FFF96D]">Trang Chủ</Link>
              <span>•</span>
              <Link href="/about" className="hover:text-[#FFF96D]">Về Wishes</Link>
              <span>•</span>
              <Link href="/menu" className="hover:text-[#FFF96D]">Thực Đơn</Link>
              <span>•</span>
              <Link href="/cake-lab" className="hover:text-[#FFF96D]">Tự Dán Bánh</Link>
              <span>•</span>
              <Link href="/packaging" className="hover:text-[#FFF96D]">Bao Bì &amp; Quà</Link>
            </div>
            <p className="text-center font-medium">
              © 2026 WISHES Pastry • GFA26GD60 Capstone Project
            </p>
          </div>
        </div>

        {/* Centered Upward Tab (Matches Figma Template Footer Triangle) */}
        <button
          type="button"
          onClick={scrollToTop}
          aria-label="Cuộn lên đầu trang"
          className="absolute bottom-0 left-1/2 -translate-x-1/2 w-10 h-6 bg-white text-[#FF2E9B] flex items-center justify-center hover:bg-[#FFF96D] hover:text-[#1E1B18] transition-colors"
          style={{ clipPath: "polygon(50% 0%, 100% 100%, 0% 100%)" }}
        >
          <ArrowUp className="w-3.5 h-3.5 mt-1.5" />
        </button>
      </div>
    </footer>
  );
}
