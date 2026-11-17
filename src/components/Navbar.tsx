"use client";
import React, { useState, useEffect } from "react";
import Image from "next/image";
import Link from "next/link";
import { Menu, X, Cake, ShoppingBag, Star } from "lucide-react";
import { useCart } from "@/context/CartContext";

export default function Navbar() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  const { openCart, totalCount } = useCart();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const navLinks = [
    { label: "Về Wishes", href: "/#story" },
    { label: "Triết Lý", href: "/#philosophy" },
    { label: "Thực Đơn", href: "/#menu" },
    { label: "3D Cake Lab", href: "/cake-lab" },
    { label: "Bao Bì 3D", href: "/packaging" },
  ];

  return (
    <header className="fixed top-0 left-0 right-0 z-40">
      {/* Top Marquee Ticker */}
      <div className="w-full bg-wishes-magenta text-white text-[11px] font-bold py-1.5 px-4 overflow-hidden whitespace-nowrap flex items-center justify-between border-b border-black/5 shadow-sm">
        <div className="marquee-track flex items-center font-display">
          <span className="pr-12 inline-flex items-center gap-2">
            <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow inline" />
            WISHES HAUTE PÂTISSERIE • FRESHLY BAKED DAILY IN THAO DIEN • MAKE A WISH, TAKE A BITE • BOUTIQUE CAKE & PASTRY • HOTLINE: 1900 6868
          </span>
          <span className="pr-12 inline-flex items-center gap-2">
            <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow inline" />
            WISHES HAUTE PÂTISSERIE • FRESHLY BAKED DAILY IN THAO DIEN • MAKE A WISH, TAKE A BITE • BOUTIQUE CAKE & PASTRY • HOTLINE: 1900 6868
          </span>
        </div>
        <div className="hidden md:flex items-center gap-1.5 text-[10px] uppercase font-black text-white/95 ml-4 shrink-0">
          <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow" />
          <span>SURREAL SWEETCORE</span>
        </div>
      </div>

      {/* Main Navigation Bar */}
      <nav className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 mt-2">
        <div
          className={`flex items-center justify-between h-14 px-5 rounded-full transition-all duration-300 ${
            scrolled
              ? "glass-panel shadow-magenta border border-wishes-magenta/20 bg-white/90"
              : "bg-white/80 backdrop-blur-md border border-white/80 shadow-sm"
          }`}
        >
          {/* Brand Logo from LOGOGUILINE */}
          <Link href="/" className="flex items-center gap-2 group py-1" aria-label="Wishes Boutique Pastry">
            <div className="relative h-7 w-28 sm:h-8 sm:w-32 transition-transform group-hover:scale-105">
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
          <div className="hidden md:flex items-center gap-7 text-xs font-bold text-wishes-brown/85">
            {navLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className="hover:text-wishes-magenta transition-colors relative py-1 after:absolute after:bottom-0 after:left-0 after:w-0 after:h-0.5 after:bg-wishes-magenta hover:after:w-full after:transition-all after:duration-200"
              >
                {link.label}
              </Link>
            ))}
          </div>

          {/* Action Group: Cart & 3D Lab Button */}
          <div className="flex items-center gap-2.5">
            {/* Interactive Cart Button with Badge */}
            <button
              onClick={openCart}
              className="relative p-2.5 rounded-full bg-wishes-magenta/10 hover:bg-wishes-magenta text-wishes-magenta hover:text-white transition-all shadow-sm flex items-center justify-center hover:scale-105 active:scale-95 group"
              aria-label="Mở giỏ hàng"
              title="Xem giỏ hàng & Đặt bánh"
            >
              <ShoppingBag className="w-4 h-4" />
              {totalCount > 0 && (
                <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-wishes-magenta text-white text-[10px] font-black flex items-center justify-center border-2 border-white shadow-sm">
                  {totalCount}
                </span>
              )}
            </button>

            {/* 3D Cake Lab CTA Button */}
            <div className="hidden sm:flex items-center">
              <Link
                href="/cake-lab"
                className="px-4 py-2 rounded-full candy-btn text-xs font-black flex items-center gap-1.5 shadow-magenta hover:scale-105 active:scale-95 transition-transform"
              >
                <Cake className="w-3.5 h-3.5 text-white" />
                <span>Tạo Bánh 3D</span>
              </Link>
            </div>

            {/* Mobile Menu Button */}
            <button
              onClick={() => setMobileOpen(!mobileOpen)}
              className="md:hidden p-2 rounded-full hover:bg-wishes-magenta/10 text-wishes-brown transition-colors"
              aria-label="Mở danh mục"
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Dropdown Menu */}
        {mobileOpen && (
          <div className="md:hidden mt-2 p-4 rounded-3xl glass-panel shadow-dreamy border border-white/80 flex flex-col gap-2.5 text-sm font-bold text-wishes-brown animate-fade-in">
            {navLinks.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setMobileOpen(false)}
                className="px-3.5 py-2 rounded-xl hover:bg-wishes-magenta/10 hover:text-wishes-magenta transition-colors"
              >
                {link.label}
              </Link>
            ))}
            <button
              onClick={() => {
                setMobileOpen(false);
                openCart();
              }}
              className="flex items-center justify-between px-3.5 py-2 rounded-xl bg-wishes-magenta/10 text-wishes-magenta font-black"
            >
              <span className="flex items-center gap-2">
                <ShoppingBag className="w-4 h-4" />
                Giỏ Hàng &amp; Đặt Bánh
              </span>
              {totalCount > 0 && (
                <span className="px-2 py-0.5 rounded-full bg-wishes-magenta text-white text-xs">
                  {totalCount} món
                </span>
              )}
            </button>
            <Link
              href="/cake-lab"
              onClick={() => setMobileOpen(false)}
              className="mt-2 py-3 rounded-full candy-btn text-center text-xs font-black flex items-center justify-center gap-2"
            >
              <Cake className="w-4 h-4 text-white" />
              <span>Tạo Bánh 3D Ngay</span>
            </Link>
          </div>
        )}
      </nav>
    </header>
  );
}
