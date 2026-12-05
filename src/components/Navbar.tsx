"use client";
import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Menu, X, ShoppingBag, ChevronDown } from "lucide-react";
import { useCart } from "@/context/CartContext";
import { useLanguage } from "@/context/LanguageContext";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";
import { WishesStarIcon } from "@/components/icons/WishesIcons";

export default function Navbar() {
  const pathname = usePathname() || "/";
  const { lang, setLang } = useLanguage();
  const [scrolled, setScrolled] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [occasionsOpen, setOccasionsOpen] = useState(false);
  const dialogRef = useRef<HTMLDialogElement>(null);
  const dropdownWrapRef = useRef<HTMLDivElement>(null);
  const hoveredAtRef = useRef<number>(0);
  const suppressHoverRef = useRef<boolean>(false);
  const { openCart, totalCount } = useCart();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 18);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    setOccasionsOpen(false);
  }, [pathname]);

  useEffect(() => {
    if (!occasionsOpen) return;
    const onDocClick = (e: MouseEvent) => {
      if (
        dropdownWrapRef.current &&
        !dropdownWrapRef.current.contains(e.target as Node)
      ) {
        setOccasionsOpen(false);
      }
    };
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOccasionsOpen(false);
    };
    document.addEventListener("mousedown", onDocClick);
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("mousedown", onDocClick);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, [occasionsOpen]);

  const openMobileDrawer = () => {
    setDrawerOpen(true);
    dialogRef.current?.showModal();
  };

  const closeMobileDrawer = () => {
    setDrawerOpen(false);
    dialogRef.current?.close();
  };

  const isMenuActive =
    pathname.startsWith("/menu") ||
    pathname.startsWith("/cake-lab") ||
    pathname.startsWith("/packaging");
  const isWishClubActive = pathname.startsWith("/wish-club");
  const isAboutActive = pathname.startsWith("/about");

  const copy = {
    occasions: lang === "vi" ? "Bánh Cho Mọi Dịp" : "Cakes & Treats",
    wishClub: lang === "vi" ? "Tham Gia Wish Club" : "Join Wish Club",
    about: lang === "vi" ? "Về Wish" : "About Wish",
    cartAria:
      lang === "vi"
        ? `Mở giỏ bánh (${totalCount} món)`
        : `Open shopping bag (${totalCount} items)`,
    dropdownItems: [
      {
        label:
          lang === "vi"
            ? "Bánh Kem - Bánh Sinh Nhật"
            : "Celebration & Birthday Cakes",
        href: "/menu#cakes-big",
      },
      {
        label: lang === "vi" ? "Bánh Kem Nhỏ" : "Petite Cakes & Slices",
        href: "/menu#cakes-small",
      },
      {
        label: lang === "vi" ? "Combo" : "Curated Gift Combos",
        href: "/menu#combo",
      },
      {
        label: lang === "vi" ? "Bánh Nướng" : "Daily Fresh Bakes",
        href: "/menu#baked-goods",
      },
    ],
    specialLinks: [
      {
        label: lang === "vi" ? "Đặt Bánh" : "Order Cake",
        href: "/cake-lab",
      },
    ],
  };

  return (
    <>
      {/* Non-Sticky Top Announcement Marquee Strip (Scrolls away naturally at top of page) */}
      <div
        className="w-full h-8 sm:h-9 bg-[#D4167A] text-white flex items-center overflow-hidden border-b border-[#FE82DE]/40"
        aria-label="WISH Announcement"
      >
        <div className="marquee-track items-center text-[11px] font-extrabold uppercase tracking-[0.18em]">
          {[0, 1].map((dup) => (
            <div
              key={dup}
              aria-hidden={dup === 1 ? "true" : undefined}
              className="shrink-0 flex items-center gap-10 pr-10 whitespace-nowrap"
            >
              {[0, 1, 2, 3].map((idx) => (
                <span key={idx} className="inline-flex items-center gap-2.5">
                  <WishesStarIcon size={12} className="text-[#FFF96D] shrink-0" />
                  <span>Make A Wish. Take A Bite.</span>
                </span>
              ))}
            </div>
          ))}
        </div>
      </div>

      <header
        className={`sticky top-0 left-0 right-0 z-40 w-full transition-shadow duration-200 ${
          scrolled ? "shadow-[0_6px_24px_-8px_rgba(255,46,155,0.18)]" : ""
        }`}
      >
        {/* Clean White Boutique Navigation Bar (Logo Left + Clean Center Links + Utilities Right) */}
        <div className="bg-white border-b border-[#FE82DE]/25">
          <nav
            aria-label={lang === "vi" ? "Điều hướng chính" : "Primary navigation"}
            className="mx-auto max-w-[1380px] px-4 sm:px-6 lg:px-10 h-16 sm:h-[72px] flex items-center justify-between gap-4 relative"
          >
            {/* Left Slot: Mobile Menu Button + Left Brand Logo */}
            <div className="flex items-center gap-3 shrink-0">
              <button
                type="button"
                onClick={openMobileDrawer}
                aria-label={lang === "vi" ? "Mở menu điều hướng" : "Open menu"}
                aria-expanded={drawerOpen}
                aria-controls="wish-mobile-drawer"
                className="lg:hidden p-2 rounded-full border border-[#FE82DE]/50 text-[#1E1B18] hover:text-[#FF2E9B] hover:border-[#FF2E9B] transition-colors shrink-0"
              >
                <Menu className="w-5 h-5" />
              </button>

              <Link
                href="/"
                aria-label="WISH Pastry — Trang chủ"
                className="inline-flex items-center shrink-0 group focus:outline-none focus-visible:ring-2 focus-visible:ring-[#FF2E9B] rounded-lg"
              >
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src="/brand/wish-logo.png"
                  alt="WISH Pastry"
                  width={126}
                  height={58}
                  className="h-8 sm:h-9 w-auto object-contain transition-transform duration-200 group-hover:scale-[1.03]"
                />
              </Link>
            </div>

            {/* Center Navigation Links (Desktop) — Pink Highlight ONLY when active */}
            <div className="hidden lg:flex items-center justify-center gap-7 flex-1 min-w-0">
              {/* Bánh Cho Mọi Dịp Dropdown */}
              <div
                ref={dropdownWrapRef}
                className="relative"
                onMouseEnter={() => {
                  if (!suppressHoverRef.current) {
                    hoveredAtRef.current = Date.now();
                    setOccasionsOpen(true);
                  }
                }}
                onMouseLeave={() => {
                  suppressHoverRef.current = false;
                  setOccasionsOpen(false);
                }}
              >
                <button
                  type="button"
                  onClick={() => {
                    const justHovered = Date.now() - hoveredAtRef.current < 300;
                    if (!occasionsOpen) {
                      suppressHoverRef.current = false;
                      setOccasionsOpen(true);
                    } else if (!justHovered) {
                      suppressHoverRef.current = true;
                      setOccasionsOpen(false);
                    }
                  }}
                  aria-expanded={occasionsOpen}
                  className={`relative inline-flex items-center gap-1.5 px-3.5 py-2 text-[13px] font-bold tracking-wide transition-colors ${
                    isMenuActive
                      ? "text-white"
                      : occasionsOpen
                        ? "text-[#FF2E9B]"
                        : "text-[#1E1B18] hover:text-[#FF2E9B]"
                  }`}
                >
                  {isMenuActive && (
                    <span
                      aria-hidden="true"
                      className="absolute inset-x-0 -top-4 -bottom-3 bg-[#FF2E9B] shadow-pink z-0"
                      style={{
                        clipPath:
                          "polygon(0 0, 100% 0, 100% 100%, 50% 82%, 0 100%)",
                      }}
                    />
                  )}
                  <span className="relative z-10">{copy.occasions}</span>
                  <ChevronDown
                    className={`relative z-10 w-3.5 h-3.5 transition-transform duration-200 ${
                      occasionsOpen ? "rotate-180" : ""
                    }`}
                  />
                </button>

                {/* Floating Clean White Dropdown Panel */}
                {occasionsOpen && (
                  <div className="absolute left-1/2 -translate-x-1/2 top-full pt-2.5 z-50 w-64">
                    <div className="bg-white rounded-2xl border border-[#FE82DE]/60 shadow-[0_16px_40px_-12px_rgba(255,46,155,0.24)] p-2.5 space-y-1">
                      {copy.dropdownItems.map((item) => (
                        <Link
                          key={item.href}
                          href={item.href}
                          onClick={() => setOccasionsOpen(false)}
                          className="block px-3.5 py-2.5 rounded-xl text-xs font-bold text-[#1E1B18] hover:bg-[#FFF3F9] hover:text-[#FF2E9B] transition-colors"
                        >
                          {item.label}
                        </Link>
                      ))}
                      <div className="my-1.5 border-t border-[#FFE4F2]" />
                      {copy.specialLinks.map((item) => (
                        <Link
                          key={item.href}
                          href={item.href}
                          onClick={() => setOccasionsOpen(false)}
                          className={`flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-extrabold transition-colors ${
                            pathname.startsWith(item.href)
                              ? "bg-[#FF2E9B] text-white"
                              : "text-[#FF2E9B] hover:bg-[#FFF3F9]"
                          }`}
                        >
                          <span>{item.label}</span>
                          <WishesStarIcon
                            size={12}
                            className={
                              pathname.startsWith(item.href)
                                ? "text-[#FFF96D]"
                                : "text-[#00E5FF]"
                            }
                          />
                        </Link>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Join Wish Club Dedicated Route */}
              <Link
                href="/wish-club"
                className={`relative px-3.5 py-2 text-[13px] font-bold tracking-wide transition-colors ${
                  isWishClubActive
                    ? "text-white"
                    : "text-[#1E1B18] hover:text-[#FF2E9B]"
                }`}
              >
                {isWishClubActive && (
                  <span
                    aria-hidden="true"
                    className="absolute inset-x-0 -top-4 -bottom-3 bg-[#FF2E9B] shadow-pink z-0"
                    style={{
                      clipPath:
                        "polygon(0 0, 100% 0, 100% 100%, 50% 82%, 0 100%)",
                    }}
                  />
                )}
                <span className="relative z-10">{copy.wishClub}</span>
              </Link>

              {/* Về Wish */}
              <Link
                href="/about"
                className={`relative px-3.5 py-2 text-[13px] font-bold tracking-wide transition-colors ${
                  isAboutActive
                    ? "text-white"
                    : "text-[#1E1B18] hover:text-[#FF2E9B]"
                }`}
              >
                {isAboutActive && (
                  <span
                    aria-hidden="true"
                    className="absolute inset-x-0 -top-4 -bottom-3 bg-[#FF2E9B] shadow-pink z-0"
                    style={{
                      clipPath:
                        "polygon(0 0, 100% 0, 100% 100%, 50% 82%, 0 100%)",
                    }}
                  />
                )}
                <span className="relative z-10">{copy.about}</span>
              </Link>
            </div>

            {/* Right Utility Cluster: VN | EN Toggle + Clean Cart Bag Icon */}
            <div className="flex items-center gap-2.5 sm:gap-3 shrink-0">
              {/* Interactive VN | EN Language Switcher */}
              <div
                role="group"
                aria-label="Chọn ngôn ngữ / Select language"
                className="inline-flex items-center rounded-full border border-[#FE82DE]/60 bg-[#FFF9FC] p-0.5 text-[11px] font-black"
              >
                <button
                  type="button"
                  onClick={() => setLang("vi")}
                  aria-pressed={lang === "vi"}
                  className={`relative px-2.5 py-1 rounded-full transition-colors before:absolute before:inset-x-0 before:-inset-y-3 before:content-[''] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#FF2E9B] ${
                    lang === "vi"
                      ? "bg-[#FF2E9B] text-white"
                      : "text-[#6E5D53] hover:text-[#FF2E9B]"
                  }`}
                >
                  VN
                </button>
                <button
                  type="button"
                  onClick={() => setLang("en")}
                  aria-pressed={lang === "en"}
                  className={`relative px-2.5 py-1 rounded-full transition-colors before:absolute before:inset-x-0 before:-inset-y-3 before:content-[''] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#FF2E9B] ${
                    lang === "en"
                      ? "bg-[#FF2E9B] text-white"
                      : "text-[#6E5D53] hover:text-[#FF2E9B]"
                  }`}
                >
                  EN
                </button>
              </div>

              {/* Clean Minimal Cart Icon Button */}
              <button
                type="button"
                onClick={openCart}
                aria-label={copy.cartAria}
                className="relative inline-flex items-center justify-center w-10 h-10 rounded-full border border-[#FE82DE]/60 bg-white text-[#1E1B18] hover:border-[#FF2E9B] hover:text-[#FF2E9B] transition-colors"
              >
                <ShoppingBag className="w-[18px] h-[18px]" />
                {totalCount > 0 && (
                  <span className="absolute -top-1 -right-1 min-w-[19px] h-[19px] px-1 rounded-full bg-[#FF2E9B] text-white text-[10px] font-black flex items-center justify-center shadow-xs tabular-nums">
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
        <div className="w-[82vw] max-w-xs h-full bg-white border-r-2 border-[#FE82DE] p-6 flex flex-col justify-between shadow-2xl overflow-y-auto">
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

            <div className="mt-5 space-y-4">
              <div>
                <p className="px-2 text-[10px] font-black uppercase tracking-widest text-[#FF2E9B] mb-2">
                  {copy.occasions}
                </p>
                <ul className="space-y-1.5">
                  {copy.dropdownItems.map((link) => (
                    <li key={link.href}>
                      <Link
                        href={link.href}
                        onClick={closeMobileDrawer}
                        className="flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-bold text-[#1E1B18] hover:bg-[#FFEAF6] hover:text-[#FF2E9B] transition-colors"
                      >
                        <span>{link.label}</span>
                        <WishesStarIcon size={12} className="text-[#FE82DE]" />
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>

              <div className="pt-3 border-t border-[#FE82DE]/30 space-y-1.5">
                {copy.specialLinks.map((link) => {
                  const active = pathname.startsWith(link.href);
                  return (
                    <Link
                      key={link.href}
                      href={link.href}
                      onClick={closeMobileDrawer}
                      className={`flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-extrabold transition-colors ${
                        active
                          ? "bg-[#FF2E9B] text-white shadow-pink"
                          : "text-[#FF2E9B] hover:bg-[#FFEAF6]"
                      }`}
                    >
                      <span>{link.label}</span>
                      <WishesStarIcon
                        size={12}
                        className={active ? "text-[#FFF96D]" : "text-[#00E5FF]"}
                      />
                    </Link>
                  );
                })}
                <Link
                  href="/wish-club"
                  onClick={closeMobileDrawer}
                  className={`flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-bold transition-colors ${
                    isWishClubActive
                      ? "bg-[#FF2E9B] text-white"
                      : "text-[#1E1B18] hover:bg-[#FFEAF6] hover:text-[#FF2E9B]"
                  }`}
                >
                  <span>{copy.wishClub}</span>
                  <WishesStarIcon
                    size={12}
                    className={isWishClubActive ? "text-[#FFF96D]" : "text-[#FE82DE]"}
                  />
                </Link>
                <Link
                  href="/about"
                  onClick={closeMobileDrawer}
                  className={`flex items-center justify-between px-3.5 py-2.5 rounded-xl text-xs font-bold transition-colors ${
                    isAboutActive
                      ? "bg-[#FF2E9B] text-white"
                      : "text-[#1E1B18] hover:bg-[#FFEAF6] hover:text-[#FF2E9B]"
                  }`}
                >
                  <span>{copy.about}</span>
                  <WishesStarIcon
                    size={12}
                    className={isAboutActive ? "text-[#FFF96D]" : "text-[#FE82DE]"}
                  />
                </Link>
              </div>
            </div>
          </div>

          <div className="pt-4 border-t border-[#FE82DE]/30 space-y-3 mt-6">
            <button
              type="button"
              onClick={() => {
                closeMobileDrawer();
                openCart();
              }}
              className="w-full py-3 rounded-full wishes-btn-pink text-xs flex items-center justify-center gap-2"
            >
              <ShoppingBag className="w-4 h-4" />
              <span>
                {lang === "vi"
                  ? `Mở Giỏ Bánh (${totalCount})`
                  : `Open Bag (${totalCount})`}
              </span>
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
