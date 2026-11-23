"use client";
import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Menu, X, ShoppingBag } from "lucide-react";
import { useCart } from "@/context/CartContext";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";
import { WishesStarIcon } from "@/components/icons/WishesIcons";

const LEFT_LINKS = [
  { label: "Trang Chủ", href: "/" },
  { label: "Về Wish", href: "/about" },
  { label: "Thực Đơn", href: "/menu" },
];

const RIGHT_LINKS = [
  { label: "Đặt Bánh", href: "/cake-lab" },
  { label: "Hộp Quà & Bao Bì", href: "/packaging" },
];

export default function Navbar() {
  const pathname = usePathname() || "/";
  const [scrolled, setScrolled] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const dialogRef = useRef<HTMLDialogElement>(null);
  const { openCart, totalCount } = useCart();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 18);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const openMobileDrawer = () => {
    setDrawerOpen(true);
    dialogRef.current?.showModal();
  };

  const closeMobileDrawer = () => {
    setDrawerOpen(false);
    dialogRef.current?.close();
  };

  const isActive = (href: string) => {
    if (href === "/") return pathname === "/" || pathname === "";
    return pathname.startsWith(href);
  };

  return (
    <>
      <header
        className={`sticky top-0 left-0 right-0 z-40 w-full transition-shadow duration-200 ${
          scrolled ? "shadow-[0_6px_24px_-8px_rgba(255,46,155,0.22)]" : ""
        }`}
      >
        {/* Main Pure White Editorial Bar */}
        <div className="bg-white border-b border-[#FE82DE]/25">
          <nav
            aria-label="Điều hướng chính"
            className="mx-auto max-w-[1380px] px-4 sm:px-6 lg:px-10 h-16 sm:h-[74px] flex items-center justify-between relative"
          >
            {/* Left Slot: Mobile Menu Trigger + Desktop Left Links */}
            <div className="flex items-center gap-2 flex-1 min-w-0 justify-start">
              {/* Mobile Menu Trigger */}
              <button
                type="button"
                onClick={openMobileDrawer}
                aria-label="Mở menu điều hướng"
                aria-expanded={drawerOpen}
                aria-controls="wish-mobile-drawer"
                className="lg:hidden p-2 rounded-full border border-[#FE82DE]/50 text-[#1E1B18] hover:text-[#FF2E9B] hover:border-[#FF2E9B] transition-colors shrink-0"
              >
                <Menu className="w-5 h-5" />
              </button>

              {/* Left Navigation Links (Desktop) */}
              <div className="hidden lg:flex items-center gap-2">
                {LEFT_LINKS.map((link) => {
                  const active = isActive(link.href);
                  return (
                    <Link
                      key={link.href}
                      href={link.href}
                      className={`relative px-4 py-2 text-xs font-bold tracking-wide transition-colors ${
                        active
                          ? "text-white"
                          : "text-[#1E1B18] hover:text-[#FF2E9B]"
                      }`}
                    >
                      {active && (
                        <span
                          aria-hidden="true"
                          className="absolute inset-x-0 -top-5 -bottom-3.5 bg-[#FF2E9B] shadow-pink z-0"
                          style={{
                            clipPath:
                              "polygon(0 0, 100% 0, 100% 100%, 50% 84%, 0 100%)",
                          }}
                        />
                      )}
                      <span className="relative z-10">{link.label}</span>
                    </Link>
                  );
                })}
              </div>
            </div>

            {/* Centered Overlapping Logo Medallion */}
            <Link
              href="/"
              aria-label="WISH — Trang chủ"
              className="relative z-20 flex items-center justify-center shrink-0 group"
            >
              <div className="relative translate-y-2 sm:translate-y-3 bg-white rounded-full px-5 py-2.5 sm:px-7 sm:py-3 border-2 border-[#FE82DE]/70 shadow-[0_8px_24px_-6px_rgba(255,46,155,0.28)] group-hover:scale-[1.03] transition-transform">
                <div className="absolute inset-1 rounded-full border border-dashed border-[#00E5FF]/60 pointer-events-none" />
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src="/brand/wish-logo.png"
                  alt="WISH Pastry"
                  width={126}
                  height={58}
                  className="h-8 sm:h-10 w-auto object-contain"
                />
              </div>
            </Link>

            {/* Right Navigation Links & Cart Bag */}
            <div className="flex items-center gap-2 sm:gap-3 flex-1 min-w-0 justify-end">
              <div className="hidden lg:flex items-center gap-2 mr-1">
                {RIGHT_LINKS.map((link) => {
                  const active = isActive(link.href);
                  return (
                    <Link
                      key={link.href}
                      href={link.href}
                      className={`relative px-4 py-2 text-xs font-bold tracking-wide transition-colors ${
                        active
                          ? "text-white"
                          : "text-[#1E1B18] hover:text-[#FF2E9B]"
                      }`}
                    >
                      {active && (
                        <span
                          aria-hidden="true"
                          className="absolute inset-x-0 -top-5 -bottom-3.5 bg-[#FF2E9B] shadow-pink z-0"
                          style={{
                            clipPath:
                              "polygon(0 0, 100% 0, 100% 100%, 50% 84%, 0 100%)",
                          }}
                        />
                      )}
                      <span className="relative z-10">{link.label}</span>
                    </Link>
                  );
                })}
              </div>

              <button
                type="button"
                onClick={openCart}
                aria-label={`Mở giỏ bánh (${totalCount} món)`}
                className="relative inline-flex items-center gap-2 px-3.5 py-2 rounded-full bg-[#FF2E9B] hover:bg-[#e41b83] text-white text-xs font-bold shadow-pink transition-transform hover:-translate-y-0.5"
              >
                <ShoppingBag className="w-4 h-4" />
                <span className="hidden sm:inline">Giỏ Bánh</span>
                {totalCount > 0 && (
                  <span className="min-w-[20px] h-5 px-1 rounded-full bg-[#CEFF05] text-[#1E1B18] text-[10px] font-black flex items-center justify-center">
                    {totalCount}
                  </span>
                )}
              </button>
            </div>
          </nav>
        </div>

        {/* Hanging Pink Lace Scallop Edge */}
        <PinkLaceScallop
          variant="white-top"
          laceStrokeColor="#FF2E9B"
          className="-mb-6 relative z-10"
        />
      </header>

      {/* Accessible Native <dialog> Mobile Navigation Drawer */}
      <dialog
        ref={dialogRef}
        id="wish-mobile-drawer"
        aria-label="Menu điều hướng WISH"
        onCancel={(e) => {
          e.preventDefault();
          closeMobileDrawer();
        }}
        onClick={(e) => {
          if (e.target === dialogRef.current) closeMobileDrawer();
        }}
        className="backdrop:bg-[#1E1B18]/45 backdrop:backdrop-blur-xs bg-transparent p-0 m-0 max-w-none max-h-none w-full h-full open:flex items-stretch justify-start"
      >
        <div className="w-[82vw] max-w-xs h-full bg-white border-r-2 border-[#FE82DE] p-6 flex flex-col justify-between shadow-2xl">
          <div>
            <div className="flex items-center justify-between pb-4 border-b border-[#FE82DE]/40">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/brand/wish-logo.png"
                alt="WISH Pastry"
                width={110}
                height={51}
                className="h-8 w-auto object-contain"
              />
              <button
                type="button"
                onClick={closeMobileDrawer}
                autoFocus
                aria-label="Đóng menu"
                className="p-2 rounded-full text-[#1E1B18] hover:bg-[#FFEAF6] hover:text-[#FF2E9B]"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <ul className="mt-5 space-y-2">
              {[...LEFT_LINKS, ...RIGHT_LINKS].map((link) => {
                const active = isActive(link.href);
                return (
                  <li key={link.href}>
                    <Link
                      href={link.href}
                      onClick={closeMobileDrawer}
                      className={`flex items-center justify-between px-4 py-3 rounded-2xl text-sm font-bold transition-colors ${
                        active
                          ? "bg-[#FF2E9B] text-white shadow-pink"
                          : "text-[#1E1B18] hover:bg-[#FFEAF6] hover:text-[#FF2E9B]"
                      }`}
                    >
                      <span>{link.label}</span>
                      <WishesStarIcon
                        size={14}
                        className={active ? "text-[#FFF96D]" : "text-[#FE82DE]"}
                      />
                    </Link>
                  </li>
                );
              })}
            </ul>
          </div>

          <div className="pt-4 border-t border-[#FE82DE]/30 space-y-3">
            <button
              type="button"
              onClick={() => {
                closeMobileDrawer();
                openCart();
              }}
              className="w-full py-3 rounded-full wishes-btn-pink text-xs flex items-center justify-center gap-2"
            >
              <ShoppingBag className="w-4 h-4" />
              <span>Mở Giỏ Bánh ({totalCount})</span>
            </button>
            <p className="text-[11px] text-[#4A3B32] text-center">
              Phan Huy Ích, Gò Vấp, TP.HCM
            </p>
          </div>
        </div>
      </dialog>
    </>
  );
}
