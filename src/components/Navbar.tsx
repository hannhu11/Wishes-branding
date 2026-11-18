"use client";
import React, { useState, useEffect } from "react";
import Image from "next/image";
import Link from "next/link";
import { Menu, X, ShoppingBag, Pause, Play } from "lucide-react";
import { useCart } from "@/context/CartContext";
import { WishesStarIcon, WishesCakeIcon, WishesHouseBoxIcon } from "@/components/icons/WishesIcons";

export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const [tickerPaused, setTickerPaused] = useState(false);
  const { openCart, totalCount } = useCart();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const navLinks = [
    { label: "Ngôi Nhà Nhỏ", href: "/#story" },
    { label: "Vũ Điệu Vị Giác", href: "/#ballet" },
    { label: "42 Tuyệt Tác", href: "/#menu" },
    { label: "3D Cake Lab", href: "/cake-lab" },
    { label: "Bao Bì 3D", href: "/packaging" },
  ];

  return (
    <header className="fixed top-0 left-0 right-0 z-40">
      {/* Top Boutique Ribbon Ticker (Accessible: pauseable on click or hover + reduced-motion safe) */}
      <div className="w-full bg-[#ED3995] text-white text-[10.5px] font-bold py-1.5 px-4 overflow-hidden whitespace-nowrap flex items-center justify-between border-b border-black/5">
        <div
          className={`marquee-track flex items-center font-display hover:[animation-play-state:paused] motion-reduce:animate-none ${
            tickerPaused ? "[animation-play-state:paused]" : ""
          }`}
        >
          <span className="pr-12 inline-flex items-center gap-2 tracking-wider">
            <WishesStarIcon size={13} className="text-[#FAF076] shrink-0" />
            WISHES HAUTE PÂTISSERIE • THE LITTLE TOY HOUSE • 28 THẢO ĐIỀN, SÀI GÒN • MAKE A WISH, TAKE A BITE • HOTLINE: 1900 6868
          </span>
          <span className="pr-12 inline-flex items-center gap-2 tracking-wider" aria-hidden="true">
            <WishesStarIcon size={13} className="text-[#FAF076] shrink-0" />
            WISHES HAUTE PÂTISSERIE • THE LITTLE TOY HOUSE • 28 THẢO ĐIỀN, SÀI GÒN • MAKE A WISH, TAKE A BITE • HOTLINE: 1900 6868
          </span>
        </div>

        <div className="hidden md:flex items-center gap-2.5 text-[10px] uppercase font-black text-white/95 ml-4 shrink-0">
          <button
            type="button"
            onClick={() => setTickerPaused((p) => !p)}
            aria-label={tickerPaused ? "Tiếp tục chạy chữ" : "Tạm dừng dòng thông báo"}
            className="p-1 rounded-full hover:bg-white/15 transition-colors"
            title={tickerPaused ? "Tiếp tục chạy chữ" : "Tạm dừng chạy chữ"}
          >
            {tickerPaused ? <Play className="w-3 h-3" /> : <Pause className="w-3 h-3" />}
          </button>
          <WishesStarIcon size={12} className="text-[#FAF076]" />
          <span>THE LITTLE TOY HOUSE</span>
        </div>
      </div>

      {/* Main Architectural Navigation Pill with Top Cream Mask */}
      <div
        className={`w-full pt-2.5 pb-3 pointer-events-none transition-colors duration-300 ${
          scrolled
            ? "bg-gradient-to-b from-[#FFF9F5] from-65% via-[#FFF9F5]/90 via-85% to-transparent"
            : "bg-gradient-to-b from-[#FFF9F5] from-50% via-[#FFF9F5]/75 via-80% to-transparent"
        }`}
      >
        <nav className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 pointer-events-auto">
          <div
            className={`flex items-center justify-between h-14 px-5 rounded-full transition-all duration-300 ${
              scrolled
                ? "bg-white/95 backdrop-blur-md shadow-[0_8px_30px_rgba(84,64,19,0.08)] border border-[#544013]/10"
                : "bg-[#FFF9F5]/95 backdrop-blur-md border border-[#544013]/10"
            }`}
          >
          {/* Official Brand Logo */}
          <Link href="/" className="flex items-center gap-2 group py-1" aria-label="Wishes Boutique Pastry">
            <div className="relative h-7 w-28 sm:h-8 sm:w-32 transition-transform group-hover:scale-[1.03]">
              <Image
                src="/brand/logo-magenta.svg?v=3"
                alt="Wishes Boutique Pastry Logo"
                fill
                priority
                className="object-contain object-left"
              />
            </div>
          </Link>

          {/* Desktop Navigation Links */}
          <div className="hidden lg:flex items-center gap-7 text-xs font-bold text-[#544013]/85">
            {navLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                prefetch={false}
                className="hover:text-[#ED3995] transition-colors relative py-1 after:absolute after:bottom-0 after:left-0 after:w-0 after:h-[1.5px] after:bg-[#ED3995] hover:after:w-full after:transition-all after:duration-200"
              >
                {link.label}
              </Link>
            ))}
          </div>

          {/* Action Group */}
          <div className="flex items-center gap-2">
            <Link
              href="/packaging"
              prefetch={false}
              className="hidden sm:inline-flex items-center gap-1.5 px-3.5 py-2 rounded-full border border-[#5ECAE7]/50 bg-[#5ECAE7]/10 hover:bg-[#5ECAE7] text-[#544013] hover:text-white text-[11px] font-bold transition-all"
              title="Khám phá Hộp Ngôi Nhà 3D"
            >
              <WishesHouseBoxIcon size={15} />
              <span className="hidden xl:inline">Hộp Nhà 3D</span>
            </Link>

            <button
              type="button"
              onClick={openCart}
              className="relative p-2.5 rounded-full bg-[#ED3995]/10 hover:bg-[#ED3995] text-[#ED3995] hover:text-white transition-all flex items-center justify-center"
              aria-label="Mở giỏ hàng"
              title="Xem giỏ hàng & Đặt bánh"
            >
              <ShoppingBag className="w-4 h-4" />
              {totalCount > 0 && (
                <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-[#ED3995] text-white text-[10px] font-black flex items-center justify-center border-2 border-white">
                  {totalCount}
                </span>
              )}
            </button>

            <div className="hidden sm:flex items-center">
              <Link
                href="/cake-lab"
                prefetch={false}
                className="px-4 py-2 rounded-full bg-[#ED3995] hover:bg-[#d62880] text-white text-xs font-bold flex items-center gap-1.5 shadow-[0_6px_20px_rgba(237,57,149,0.3)] transition-all hover:-translate-y-0.5"
              >
                <WishesCakeIcon size={15} className="text-white" />
                <span>Tạo Bánh 3D</span>
              </Link>
            </div>

            <button
              type="button"
              onClick={() => setMobileOpen(!mobileOpen)}
              className="lg:hidden p-2 rounded-full hover:bg-[#ED3995]/10 text-[#544013] transition-colors"
              aria-label="Mở danh mục"
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Dropdown Menu */}
        {mobileOpen && (
          <div className="lg:hidden mt-2 p-4 rounded-3xl bg-white/95 backdrop-blur-md shadow-xl border border-[#544013]/10 flex flex-col gap-2 text-sm font-bold text-[#544013] animate-fade-in">
            {navLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setMobileOpen(false)}
                className="px-3.5 py-2.5 rounded-xl hover:bg-[#ED3995]/10 hover:text-[#ED3995] transition-colors"
              >
                {link.label}
              </Link>
            ))}
            <button
              type="button"
              onClick={() => {
                setMobileOpen(false);
                openCart();
              }}
              className="flex items-center justify-between px-3.5 py-2.5 rounded-xl bg-[#ED3995]/10 text-[#ED3995] font-black"
            >
              <span className="flex items-center gap-2">
                <ShoppingBag className="w-4 h-4" />
                Giỏ Hàng &amp; Đặt Bánh
              </span>
              {totalCount > 0 && (
                <span className="px-2 py-0.5 rounded-full bg-[#ED3995] text-white text-xs">
                  {totalCount} món
                </span>
              )}
            </button>
            <Link
              href="/cake-lab"
              onClick={() => setMobileOpen(false)}
              className="mt-1 py-3 rounded-full bg-[#ED3995] text-white text-center text-xs font-black flex items-center justify-center gap-2"
            >
              <WishesCakeIcon size={16} className="text-white" />
              <span>Mở Xưởng Tạo Bánh 3D</span>
            </Link>
          </div>
        )}
        </nav>
      </div>
    </header>
  );
}
