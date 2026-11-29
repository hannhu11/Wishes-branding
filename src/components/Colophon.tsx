"use client";
import React, { useState } from "react";
import Link from "next/link";
import { Mail, MapPin, Clock, Globe, Check, ArrowRight } from "lucide-react";
import { BRAND_CONTACT } from "@/data/wishesData";
import { useLanguage } from "@/context/LanguageContext";
import { WishesInstagramIcon, WishesStarIcon } from "@/components/icons/WishesIcons";

const SCALLOP_MASK_SVG = encodeURIComponent(
  `<svg xmlns="http://www.w3.org/2000/svg" width="36" height="24" viewBox="0 0 36 24"><path d="M 0 15 Q 18 1 36 15 L 36 24 L 0 24 Z" fill="black"/></svg>`
);

export default function Colophon() {
  const { lang } = useLanguage();
  const [clubContact, setClubContact] = useState("");
  const [joined, setJoined] = useState(false);

  const handleJoinClub = (e: React.FormEvent) => {
    e.preventDefault();
    if (!clubContact.trim()) return;
    setJoined(true);
    setClubContact("");
  };

  return (
    <footer className="w-full relative mt-10">
      {/* Unbroken Continuous Scalloped Lace Seam Spanning Both Footer Zones */}
      <div className="relative w-full h-6 overflow-hidden" aria-hidden="true">
        <div
          className="w-full h-full bg-[#FFF7FA] lg:bg-[linear-gradient(90deg,#FFF7FA_0%,#FFF7FA_58.333333%,#D8167D_58.333333%,#D8167D_100%)]"
          style={{
            WebkitMaskImage: `url("data:image/svg+xml,${SCALLOP_MASK_SVG}")`,
            maskImage: `url("data:image/svg+xml,${SCALLOP_MASK_SVG}")`,
            WebkitMaskRepeat: "repeat-x",
            maskRepeat: "repeat-x",
            WebkitMaskSize: "36px 24px",
            maskSize: "36px 24px",
            WebkitMaskPosition: "0 0",
            maskPosition: "0 0",
          }}
        />
        <svg
          className="pointer-events-none absolute inset-0 w-full h-full"
          preserveAspectRatio="none"
        >
          <defs>
            <pattern
              id="wish-footer-seam-left"
              width="36"
              height="24"
              patternUnits="userSpaceOnUse"
            >
              <path
                d="M 0 15 Q 18 1 36 15"
                fill="none"
                stroke="#FF2E9B"
                strokeWidth="1.6"
              />
              <circle cx="18" cy="12" r="1.4" fill="#FE82DE" />
            </pattern>
            <pattern
              id="wish-footer-seam-right"
              width="36"
              height="24"
              patternUnits="userSpaceOnUse"
            >
              <path
                d="M 0 15 Q 18 1 36 15"
                fill="none"
                stroke="#FFFFFF"
                strokeOpacity="0.4"
                strokeWidth="1.35"
              />
              <circle cx="18" cy="12" r="1.3" fill="#FFFFFF" fillOpacity="0.45" />
            </pattern>
            <clipPath id="wish-clip-left" clipPathUnits="objectBoundingBox">
              <rect x="0" y="0" width="0.583333" height="1" />
            </clipPath>
            <clipPath id="wish-clip-right" clipPathUnits="objectBoundingBox">
              <rect x="0.583333" y="0" width="0.416667" height="1" />
            </clipPath>
          </defs>
          {/* Mobile / Tablet: continuous #FF2E9B lace edge across full width */}
          <rect
            width="100%"
            height="24"
            fill="url(#wish-footer-seam-left)"
            className="lg:hidden"
          />
          {/* Desktop: synchronized dual-split phase-locked stitch at x=0 */}
          <rect
            width="100%"
            height="24"
            fill="url(#wish-footer-seam-left)"
            clipPath="url(#wish-clip-left)"
            className="hidden lg:block"
          />
          <rect
            width="100%"
            height="24"
            fill="url(#wish-footer-seam-right)"
            clipPath="url(#wish-clip-right)"
            className="hidden lg:block"
          />
        </svg>
      </div>

      {/* Asymmetric 2-Zone WISH Footer (~58.3% Soft Blush White / ~41.7% Deep WISH Pink) */}
      <div className="w-full grid grid-cols-1 lg:grid-cols-12">
        {/* LEFT ZONE (7 cols): Soft Blush-White Canvas with High-Contrast Ink */}
        <div className="lg:col-span-7 bg-[#FFF7FA] text-[#1E1B18] py-10 sm:py-12 px-6 sm:px-10 lg:px-14 flex flex-col justify-between gap-10">
          <div className="space-y-8">
            {/* Official WISH Logo */}
            <div>
              <Link href="/" className="inline-block">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src="/brand/wish-logo.png"
                  alt="WISH Pastry"
                  width={130}
                  height={60}
                  className="h-9 w-auto object-contain"
                />
              </Link>
            </div>

            {/* 3 Balanced Directory Columns */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-7 text-xs">
              {/* Column 1: VỀ WISH */}
              <div className="space-y-3">
                <h3 className="text-[11px] font-black uppercase tracking-[0.14em] text-[#C81473]">
                  {lang === "vi" ? "Về WISH" : "About WISH"}
                </h3>
                <p className="text-[#4A3B32] leading-relaxed">
                  {lang === "vi"
                    ? "Tiệm bánh pastry thủ công mang đến niềm vui ngọt ngào mỗi ngày qua từng chiếc bánh nướng tươi tại Sài Gòn."
                    : "Handcrafted Saigon pastry boutique bringing everyday joy through sculptural cakes and fresh French-butter bakes."}
                </p>
                <ul className="space-y-1.5 font-bold text-[#1E1B18]">
                  <li>
                    <Link href="/about" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Câu Chuyện Thương Hiệu" : "Brand Story"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/packaging" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Hộp Quà & Bao Bì" : "Packaging & Gift Box"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/wish-club" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Thẻ Thành Viên Wish Club" : "Wish Club Membership"}
                    </Link>
                  </li>
                </ul>
              </div>

              {/* Column 2: KHÁM PHÁ */}
              <div className="space-y-3">
                <h3 className="text-[11px] font-black uppercase tracking-[0.14em] text-[#C81473]">
                  {lang === "vi" ? "Khám Phá" : "Explore Menu"}
                </h3>
                <ul className="space-y-2 font-bold text-[#1E1B18]">
                  <li>
                    <Link href="/menu#cakes-big" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Bánh Kem - Bánh Sinh Nhật" : "Celebration Cakes"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/menu#cakes-small" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Bánh Kem Nhỏ" : "Petite Cakes & Slices"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/menu#combo" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Combo" : "Curated Gift Combos"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/menu#baked-goods" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Bánh Nướng" : "Daily Fresh Bakes"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/cake-lab" className="text-[#FF2E9B] hover:underline">
                      {lang === "vi" ? "Đặt Bánh Theo Yêu Cầu" : "Custom Cake Order"}
                    </Link>
                  </li>
                </ul>
              </div>

              {/* Column 3: LIÊN HỆ (Strict vertical optical alignment, unboxed @wish.bake) */}
              <div className="space-y-3">
                <h3 className="text-[11px] font-black uppercase tracking-[0.14em] text-[#C81473]">
                  {lang === "vi" ? "Liên Hệ" : "Contact"}
                </h3>
                <div className="space-y-2.5 text-[#4A3B32]">
                  <p className="flex items-start gap-2">
                    <span className="h-[1.45em] inline-flex items-center shrink-0">
                      <MapPin className="w-3.5 h-3.5 text-[#FF2E9B]" />
                    </span>
                    <span className="leading-[1.45]">{BRAND_CONTACT.address}</span>
                  </p>
                  <p className="flex items-center gap-2">
                    <Clock className="w-3.5 h-3.5 text-[#FF2E9B] shrink-0" />
                    <span>{BRAND_CONTACT.hoursShort}</span>
                  </p>
                  <p className="flex items-center gap-2">
                    <Mail className="w-3.5 h-3.5 text-[#FF2E9B] shrink-0" />
                    <a
                      href={`mailto:${BRAND_CONTACT.email}`}
                      className="hover:text-[#FF2E9B] font-semibold transition-colors"
                    >
                      {BRAND_CONTACT.email}
                    </a>
                  </p>
                  <p className="flex items-center gap-2">
                    <Globe className="w-3.5 h-3.5 text-[#FF2E9B] shrink-0" />
                    <a
                      href={`https://${BRAND_CONTACT.website}`}
                      target="_blank"
                      rel="noreferrer"
                      className="hover:text-[#FF2E9B] font-bold transition-colors"
                    >
                      {BRAND_CONTACT.website}
                    </a>
                  </p>
                  <p className="flex items-center gap-2">
                    <WishesInstagramIcon size={14} className="text-[#FF2E9B] shrink-0" />
                    <a
                      href={BRAND_CONTACT.instagramUrl}
                      target="_blank"
                      rel="noreferrer"
                      aria-label={`Instagram ${BRAND_CONTACT.instagram}`}
                      className="hover:text-[#FF2E9B] font-bold transition-colors"
                    >
                      {BRAND_CONTACT.instagram}
                    </a>
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Left Footer Bottom Copyright */}
          <div className="pt-5 border-t border-[#F3D8E6] text-[11px] text-[#6E5D53]">
            <p className="font-semibold">
              © 2026 WISH Pastry. Make a Wish. Take a Bite.
            </p>
          </div>
        </div>

        {/* RIGHT ZONE (5 cols): Tham gia Wish Club */}
        <div
          id="wish-club"
          className="lg:col-span-5 bg-gradient-to-br from-[#D8167D] to-[#C81473] text-white py-10 sm:py-12 px-6 sm:px-10 lg:px-12 flex flex-col justify-between gap-6 scroll-mt-24"
        >
          <div className="space-y-4">
            <div className="inline-flex items-center gap-2 text-[#FFF96D] text-[11px] font-black uppercase tracking-[0.16em]">
              <WishesStarIcon size={14} className="text-[#FFF96D] shrink-0" />
              <span>{lang === "vi" ? "THẺ THÀNH VIÊN WISH" : "WISH MEMBERSHIP"}</span>
            </div>

            <h2 className="font-display text-4xl sm:text-5xl text-white leading-[1.08]">
              {lang === "vi" ? "Tham gia Wish Club" : "Join Wish Club"}
            </h2>

            <p className="text-xs sm:text-sm text-white/95 leading-relaxed max-w-md font-medium">
              {lang === "vi"
                ? "Nhận ưu đãi ngọt ngào, tích điểm thành viên & thông báo bộ sưu tập bánh mới sớm nhất từ WISH."
                : "Unlock birthday perks, member points, and first access to fresh seasonal cake drops from WISH."}
            </p>

            <form onSubmit={handleJoinClub} className="pt-2 space-y-2.5">
              <div className="flex flex-col sm:flex-row gap-2">
                <input
                  type="text"
                  required
                  value={clubContact}
                  onChange={(e) => {
                    setClubContact(e.target.value);
                    if (joined) setJoined(false);
                  }}
                  placeholder={
                    lang === "vi"
                      ? "Email hoặc số điện thoại của bạn..."
                      : "Your email or phone number..."
                  }
                  aria-label={
                    lang === "vi"
                      ? "Email hoặc số điện thoại tham gia Wish Club"
                      : "Email or phone for Wish Club"
                  }
                  className="flex-1 min-w-0 px-4 py-3 rounded-xl bg-white text-[#1E1B18] text-xs font-semibold placeholder:text-[#6E5D53] focus:outline-none focus:ring-2 focus:ring-[#FFF96D]"
                />
                <button
                  type="submit"
                  className="px-6 py-3 rounded-xl bg-[#FFF96D] hover:bg-[#CEFF05] text-[#1E1B18] text-xs font-black uppercase tracking-wider transition-colors shrink-0 inline-flex items-center justify-center gap-1.5"
                >
                  {joined ? (
                    <>
                      <Check className="w-4 h-4" />
                      <span>{lang === "vi" ? "ĐÃ GỬI" : "JOINED"}</span>
                    </>
                  ) : (
                    <span>{lang === "vi" ? "ĐĂNG KÝ" : "JOIN NOW"}</span>
                  )}
                </button>
              </div>

              {joined && (
                <p className="text-xs font-bold text-[#FFF96D]">
                  {lang === "vi"
                    ? "★ Chào mừng bạn gia nhập Wish Club! Hẹn gặp bạn tại Phan Huy Ích, Gò Vấp."
                    : "★ Welcome to Wish Club! See you at WISH Go Vap."}
                </p>
              )}

              <div>
                <Link
                  href="/wish-club"
                  className="inline-flex items-center gap-1.5 text-xs font-bold text-white/95 hover:text-[#FFF96D] transition-colors group pt-1"
                >
                  <span>
                    {lang === "vi"
                      ? "Xem đặc quyền thành viên & Tạo thẻ Wish Club"
                      : "Explore tiers & create your Wish Club card"}
                  </span>
                  <ArrowRight className="w-3.5 h-3.5 transition-transform group-hover:translate-x-0.5" />
                </Link>
              </div>
            </form>
          </div>

          <div className="pt-4 border-t border-white/25 flex items-center justify-between gap-4 pr-14 sm:pr-28 lg:pr-32 text-[11px] text-white/95 font-semibold">
            <span>WISH GÒ VẤP • {BRAND_CONTACT.hoursShort}</span>
            <span>@wish.bake</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
