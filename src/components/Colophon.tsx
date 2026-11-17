"use client";
import React from "react";
import Image from "next/image";
import Link from "next/link";
import { MapPin, Phone, Instagram, Globe } from "lucide-react";
import { WishesStarIcon, WishesHouseStarIcon } from "@/components/icons/WishesIcons";

export default function Colophon() {
  return (
    <footer className="w-full bg-[#3A2A09] text-[#FFF9F5] py-16 px-4 sm:px-6 lg:px-8 relative overflow-hidden">
      {/* Brand Palette Hairline Accent */}
      <div className="absolute top-0 left-0 right-0 h-1.5 bg-gradient-to-r from-[#ED3995] via-[#5ECAE7] to-[#CBDB2C]" />

      <div className="max-w-7xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-[1fr_1.7fr_1.1fr] gap-8 lg:gap-12 pb-12 border-b border-white/10">
          {/* Brand Identity */}
          <div className="flex flex-col items-start">
            <div className="relative w-44 h-12 mb-3">
              <Image
                src="/brand/logo-white.svg?v=3"
                alt="Wishes Boutique Pastry"
                fill
                className="object-contain object-left"
              />
            </div>
            <p className="text-xs font-black tracking-[0.2em] text-[#FAF076] uppercase mb-2 flex items-center gap-1.5">
              <WishesHouseStarIcon size={15} className="text-[#FAF076]" />
              <span>Make A Wish • Take A Bite</span>
            </p>
            <p className="text-xs text-[#FFF9F5]/70 leading-relaxed font-sans max-w-sm">
              Ngôi nhà bánh ngọt thủ công kết hợp nghệ thuật không gian 3D tương tác. Nơi mỗi chiếc bánh là một điều ước nhỏ được gói trọn mang về nhà.
            </p>
          </div>

          {/* Boutique Storefront Details (Single-line Address Guarantee) */}
          <div className="flex flex-col gap-3 text-xs text-[#FFF9F5]/85">
            <h4 className="text-sm font-black text-white font-display uppercase tracking-wider mb-1 flex items-center gap-1.5">
              <MapPin className="w-4 h-4 text-[#ED3995]" />
              <span>Tiệm Bánh Trực Tiếp</span>
            </h4>
            <p className="flex items-baseline gap-1.5 md:whitespace-nowrap text-[12px] sm:text-[12.5px] leading-relaxed">
              <span className="text-[#ED3995] font-bold shrink-0">Địa chỉ:</span>
              <span className="text-[#FFF9F5]/95 font-medium">
                28 Đường Thảo Điền, Phường An Khánh, TP. Thủ Đức, TP. Hồ Chí Minh
              </span>
            </p>
            <p className="flex items-center gap-2">
              <Phone className="w-3.5 h-3.5 text-[#ED3995]" />
              <span>
                Hotline đặt bánh: <strong>1900 6868</strong>
              </span>
            </p>
            <div className="flex items-center gap-5 mt-2 text-white">
              <span className="inline-flex items-center gap-1.5 hover:text-[#ED3995] transition-colors">
                <Instagram className="w-3.5 h-3.5 text-[#ED3995]" />
                <span>@wishes.pastry</span>
              </span>
              <span className="inline-flex items-center gap-1.5 hover:text-[#5ECAE7] transition-colors">
                <Globe className="w-3.5 h-3.5 text-[#5ECAE7]" />
                <a
                  href="https://wishesvn.store"
                  target="_blank"
                  rel="noreferrer"
                  className="hover:text-[#FAF076] transition-colors font-semibold"
                >
                  wishesvn.store
                </a>
              </span>
            </div>
          </div>

          {/* Artisanal Craftsmanship Commitment */}
          <div className="flex flex-col gap-2 text-xs text-[#FFF9F5]/80">
            <h4 className="text-sm font-black text-white font-display uppercase tracking-wider mb-1 flex items-center gap-1.5">
              <WishesStarIcon size={15} className="text-[#FAF076]" />
              <span>Cam Kết Nghệ Nhân Pâtisserie</span>
            </h4>
            <p className="text-white font-bold">
              100% Bơ Pháp Échiré AOP &amp; Ủ Lạnh Tự Nhiên 48h
            </p>
            <p className="text-[#FFF9F5]/70 leading-relaxed">
              Nướng tươi mỗi sáng tại Thảo Điền, không chất bảo quản, trao tay trong hệ bao bì Ngôi Nhà Đồ Chơi độc bản (Size L, M, S, XS).
            </p>
            <div className="mt-2 p-3 rounded-2xl bg-white/5 border border-white/10">
              <p className="text-xs font-semibold text-[#FAF076]">
                Giờ mở cửa: <strong>07:30 - 21:30 (Thứ 2 - Chủ Nhật)</strong>
              </p>
              <p className="text-[11px] text-[#FFF9F5]/60">
                Giao hàng xe lạnh chuyên dụng toàn TP. Hồ Chí Minh trong 60 phút
              </p>
            </div>
          </div>
        </div>

        {/* Footer Bottom & Graduation Colophon */}
        <div className="pt-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-[11px] text-[#FFF9F5]/55">
          <p>
            © 2026 WISHES Boutique Pastry • Graduation Capstone GFA26GD60 (V2 Spatial Toyhouse Edition)
          </p>
          <div className="flex flex-wrap items-center gap-5">
            <Link href="/" prefetch={false} className="hover:text-[#FFF9F5] transition-colors">
              Trang Chủ
            </Link>
            <Link href="/#menu" prefetch={false} className="hover:text-[#FFF9F5] transition-colors">
              42 Lookbook
            </Link>
            <Link href="/cake-lab" prefetch={false} className="hover:text-[#FFF9F5] transition-colors">
              3D Cake Lab
            </Link>
            <Link href="/packaging" prefetch={false} className="hover:text-[#FFF9F5] transition-colors">
              Bao Bì 3D
            </Link>
            <a href="/v1/" className="text-[#FAF076]/75 hover:text-[#FAF076] transition-colors">
              Lưu Trữ V1
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
}
