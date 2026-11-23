"use client";
import React, { useState } from "react";
import Link from "next/link";
import { ArrowUp, Mail, MapPin, Clock, Globe, Check } from "lucide-react";
import { BRAND_CONTACT } from "@/data/wishesData";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";
import {
  WishesInstagramIcon,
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
      {/* Top Pink Scalloped Lace Edge */}
      <PinkLaceScallop
        variant="pink-bottom"
        fillColor="#FF2E9B"
        laceStrokeColor="#FFFFFF"
      />

      {/* Pink Striped Footer Canvas */}
      <div className="wishes-pink-footer-stripes text-white pt-10 pb-8 px-4 sm:px-6 lg:px-8 relative">
        <div className="max-w-6xl mx-auto">
          {/* 3-Column Commercial Bakery Footer Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 pb-10">
            {/* Column 1: Official WISH Logo + Slogan + Wish Club */}
            <div className="space-y-3">
              <Link href="/" className="inline-block">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src="/brand/wish-logo-white.png"
                  alt="WISH Pastry"
                  width={130}
                  height={60}
                  className="h-10 w-auto object-contain"
                />
              </Link>
              <p className="text-sm font-black tracking-wide text-[#FFF96D]">
                {BRAND_CONTACT.slogan}
              </p>
              <p className="text-xs text-white/90 leading-relaxed">
                Nhận thông báo mẻ bánh mới ra lò mỗi sáng &amp; ưu đãi ngọt ngào dành riêng cho bạn tại Gò Vấp.
              </p>

              <form onSubmit={handleSubscribe} className="flex items-center gap-1.5 pt-1">
                <input
                  type="email"
                  required
                  value={emailInput}
                  onChange={(e) => setEmailInput(e.target.value)}
                  placeholder="Email của bạn..."
                  aria-label="Email nhận tin từ WISH"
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
                  Cảm ơn bạn đã đăng ký nhận tin từ WISH Pastry!
                </p>
              )}
            </div>

            {/* Column 2: Quick Discovery Links */}
            <div className="space-y-3">
              <h3 className="text-sm font-black uppercase tracking-wider text-white flex items-center gap-1.5">
                <WishesLaceHeartIcon size={14} className="text-[#00E5FF]" />
                <span>Khám Phá WISH</span>
              </h3>
              <div className="flex flex-wrap gap-2">
                {[
                  { label: "Thực Đơn Bánh", href: "/menu" },
                  { label: "Bánh Kem 12–16cm", href: "/menu?line=big-cakes" },
                  { label: "Bánh Kem Mini 10cm", href: "/menu?line=small-cakes" },
                  { label: "Croissant & Tart Trứng", href: "/menu?line=croissant" },
                  { label: "Cookie Gấu & Sao", href: "/menu?line=cookie" },
                  { label: "Tự Tạo Bánh", href: "/cake-lab" },
                  { label: "Về Wish", href: "/about" },
                  { label: "Hộp Quà & Bao Bì", href: "/packaging" },
                  { label: "Thìa Ngôi Sao", href: "/packaging#spoon" },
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

            {/* Column 3: Official Store Info & Contact */}
            <div className="space-y-3">
              <h3 className="text-sm font-black uppercase tracking-wider text-white">
                Cửa Hàng &amp; Liên Hệ
              </h3>
              <div className="space-y-2 text-xs text-white/95 leading-relaxed">
                <p className="flex items-start gap-2">
                  <MapPin className="w-4 h-4 text-[#FFF96D] shrink-0 mt-0.5" />
                  <span>{BRAND_CONTACT.address}</span>
                </p>
                <p className="flex items-center gap-2">
                  <Clock className="w-4 h-4 text-[#FFF96D] shrink-0" />
                  <span>{BRAND_CONTACT.hours}</span>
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

              <div className="flex items-center gap-2.5 pt-2">
                <a
                  href={BRAND_CONTACT.instagramUrl}
                  target="_blank"
                  rel="noreferrer"
                  aria-label={`Instagram ${BRAND_CONTACT.instagram}`}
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
              <Link href="/menu" className="hover:text-[#FFF96D]">Thực Đơn</Link>
              <span>•</span>
              <Link href="/about" className="hover:text-[#FFF96D]">Về Wish</Link>
              <span>•</span>
              <Link href="/cake-lab" className="hover:text-[#FFF96D]">Tự Tạo Bánh</Link>
              <span>•</span>
              <Link href="/packaging" className="hover:text-[#FFF96D]">Hộp Quà &amp; Bao Bì</Link>
            </div>
            <p className="text-center font-medium">
              © 2026 WISH Pastry. All rights reserved.
            </p>
          </div>
        </div>

        {/* Centered Upward Tab */}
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
