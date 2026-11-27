"use client";
import React, { useState } from "react";
import Link from "next/link";
import { ArrowUp, Mail, MapPin, Clock, Globe, Check } from "lucide-react";
import { BRAND_CONTACT } from "@/data/wishesData";
import { useLanguage } from "@/context/LanguageContext";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";
import { WishesInstagramIcon, WishesStarIcon } from "@/components/icons/WishesIcons";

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

  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <footer className="w-full relative mt-10">
      {/* Split Two-Tone Pink Lace Border seamlessly matching Left Blush & Right Pink columns */}
      <div className="w-full grid grid-cols-1 lg:grid-cols-12 overflow-hidden">
        <div className="lg:col-span-7">
          <PinkLaceScallop
            variant="pink-bottom"
            fillColor="#FFF7FA"
            laceStrokeColor="#FF2E9B"
          />
        </div>
        <div className="hidden lg:block lg:col-span-5">
          <PinkLaceScallop
            variant="pink-bottom"
            fillColor="#D8167D"
            laceStrokeColor="#FFFFFF"
          />
        </div>
      </div>

      {/* Asymmetric 2-Zone WISH Footer (~62% Clean Soft Blush White / ~38% Bold Hot Pink Wish Club) */}
      <div className="w-full grid grid-cols-1 lg:grid-cols-12">
        {/* LEFT ZONE (~62% / 7 cols): Soft Blush-White Canvas with High-Contrast Charcoal Ink */}
        <div className="lg:col-span-7 bg-[#FFF7FA] text-[#1E1B18] py-10 sm:py-12 px-6 sm:px-10 lg:px-14 flex flex-col justify-between gap-10">
          <div className="space-y-8">
            {/* Official WISH Logo */}
            <div className="flex flex-wrap items-center justify-between gap-4">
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
              <span className="text-xs font-extrabold italic text-[#FF2E9B]">
                {BRAND_CONTACT.slogan}
              </span>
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
                </ul>
              </div>

              {/* Column 2: KHÁM PHÁ & CHÍNH SÁCH */}
              <div className="space-y-3">
                <h3 className="text-[11px] font-black uppercase tracking-[0.14em] text-[#C81473]">
                  {lang === "vi" ? "Khám Phá" : "Explore Menu"}
                </h3>
                <ul className="space-y-2 font-bold text-[#1E1B18]">
                  <li>
                    <Link href="/menu#cakes-big" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Bánh Kem - Sinh Nhật" : "Big Cakes (12–16cm)"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/menu#cakes-small" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Bánh Kem Nhỏ (10cm)" : "Small Cakes (10cm)"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/menu#baked-goods" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Bánh Nướng Mỗi Ngày" : "Fresh Baked Goods"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/menu#combo" className="hover:text-[#FF2E9B] transition-colors">
                      {lang === "vi" ? "Combo Tiết Kiệm" : "Curated Combos"}
                    </Link>
                  </li>
                  <li>
                    <Link href="/cake-lab" className="text-[#FF2E9B] hover:underline">
                      {lang === "vi" ? "Đặt Bánh Theo Yêu Cầu" : "Custom Cake Order"}
                    </Link>
                  </li>
                </ul>
              </div>

              {/* Column 3: LIÊN HỆ */}
              <div className="space-y-3">
                <h3 className="text-[11px] font-black uppercase tracking-[0.14em] text-[#C81473]">
                  {lang === "vi" ? "Liên Hệ" : "Contact"}
                </h3>
                <div className="space-y-2 text-[#4A3B32]">
                  <p className="flex items-start gap-2">
                    <MapPin className="w-3.5 h-3.5 text-[#FF2E9B] shrink-0 mt-0.5" />
                    <span>{BRAND_CONTACT.address}</span>
                  </p>
                  <p className="flex items-center gap-2">
                    <Clock className="w-3.5 h-3.5 text-[#FF2E9B] shrink-0" />
                    <span>{BRAND_CONTACT.hoursShort}</span>
                  </p>
                  <p className="flex items-center gap-2">
                    <Mail className="w-3.5 h-3.5 text-[#FF2E9B] shrink-0" />
                    <a
                      href={`mailto:${BRAND_CONTACT.email}`}
                      className="hover:text-[#FF2E9B] font-semibold"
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
                      className="hover:text-[#FF2E9B] font-bold"
                    >
                      {BRAND_CONTACT.website}
                    </a>
                  </p>
                </div>

                <div className="pt-1">
                  <a
                    href={BRAND_CONTACT.instagramUrl}
                    target="_blank"
                    rel="noreferrer"
                    aria-label={`Instagram ${BRAND_CONTACT.instagram}`}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-white border border-[#FE82DE] text-[#FF2E9B] text-[11px] font-black hover:bg-[#FF2E9B] hover:text-white transition-colors"
                  >
                    <WishesInstagramIcon size={14} />
                    <span>{BRAND_CONTACT.instagram}</span>
                  </a>
                </div>
              </div>
            </div>
          </div>

          {/* Left Footer Bottom Copyright */}
          <div className="pt-5 border-t border-[#F3D8E6] flex flex-wrap items-center justify-between gap-3 text-[11px] text-[#6E5D53]">
            <p className="font-semibold">
              © 2026 WISH Pastry. Make a Wish. Take a Bite.
            </p>
            <button
              type="button"
              onClick={scrollToTop}
              aria-label={lang === "vi" ? "Cuộn lên đầu trang" : "Back to top"}
              className="inline-flex items-center gap-1.5 text-[11px] font-bold text-[#FF2E9B] hover:text-[#1E1B18] transition-colors"
            >
              <span>{lang === "vi" ? "Lên đầu trang" : "Top"}</span>
              <ArrowUp className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>

        {/* RIGHT ZONE (~38% / 5 cols, Deep Luminous WISH Pink #C81473/#D4167A WCAG AA): Tham gia Wish Club */}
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
