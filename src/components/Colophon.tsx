"use client";
import React from "react";
import Image from "next/image";
import Link from "next/link";
import { MapPin, Phone, Instagram, Globe, Sparkles } from "lucide-react";

export default function Colophon() {
  return (
    <footer className="w-full bg-[#3A2A09] text-wishes-cream py-16 px-4 sm:px-6 lg:px-8 relative overflow-hidden">
      {/* Brand Color Rainbow Top Stripe */}
      <div className="absolute top-0 left-0 right-0 h-2 bg-gradient-to-r from-wishes-magenta via-wishes-sky to-wishes-yellow" />

      <div className="max-w-7xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-10 pb-12 border-b border-white/10">
          {/* Brand Info */}
          <div className="flex flex-col items-start">
            <div className="relative w-44 h-12 mb-3">
              <Image
                src="/brand/logo-white.svg?v=3"
                alt="Wishes Boutique Pastry"
                fill
                className="object-contain object-left"
              />
            </div>
            <p className="text-xs font-black tracking-widest text-wishes-yellow uppercase mb-2">
              Make A Wish • Take A Bite
            </p>
            <p className="text-xs text-wishes-cream/70 leading-relaxed font-sans max-w-sm">
              Không gian trải nghiệm bánh ngọt thủ công kết hợp công nghệ 3D số hóa. Nơi mỗi chiếc bánh là một điều ước được gửi gắm yêu thương.
            </p>
          </div>

          {/* Boutique Storefront Details (From Brand Guideline) */}
          <div className="flex flex-col gap-3 text-xs text-wishes-cream/80">
            <h4 className="text-sm font-black text-white font-display uppercase tracking-wider mb-1 flex items-center gap-1.5">
              <MapPin className="w-4 h-4 text-wishes-magenta" />
              <span>Tiệm Bánh Trực Tiếp</span>
            </h4>
            <p className="flex items-start gap-2">
              <span className="text-wishes-magenta font-bold">Địa chỉ:</span>
              <span>28 Đường Thảo Điền, Phường An Khánh, TP. Thủ Đức, TP. Hồ Chí Minh</span>
            </p>
            <p className="flex items-center gap-2">
              <Phone className="w-3.5 h-3.5 text-wishes-magenta" />
              <span>Hotline đặt bánh: <strong>1900 6868</strong></span>
            </p>
            <div className="flex flex-wrap items-center gap-4 mt-2 text-white">
              <a
                href="https://facebook.com/wishes.pastry"
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 hover:text-wishes-magenta transition-colors cursor-pointer group"
              >
                <img
                  src="/assets/icons/facebook_wishes_brand.png"
                  alt="Wishes Facebook"
                  className="w-4 h-4 rounded-full shadow-sm group-hover:scale-110 transition-transform"
                />
                <span className="text-xs">Facebook / wishes.pastry</span>
              </a>
              <a
                href="https://instagram.com/wishes.pastry"
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 hover:text-wishes-magenta transition-colors cursor-pointer group"
              >
                <img
                  src="/assets/icons/instagram_wishes_brand.png"
                  alt="Wishes Instagram"
                  className="w-4 h-4 rounded-full shadow-sm group-hover:scale-110 transition-transform"
                />
                <span className="text-xs">@wishes.pastry</span>
              </a>
              <a
                href="https://wishesvn.store"
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 hover:text-wishes-sky transition-colors cursor-pointer group"
              >
                <Globe className="w-3.5 h-3.5 text-wishes-sky group-hover:scale-110 transition-transform" />
                <span className="text-xs font-semibold text-wishes-yellow">wishesvn.store</span>
              </a>
            </div>
          </div>

          {/* Boutique Service & Quality Commitments */}
          <div className="flex flex-col gap-2 text-xs text-wishes-cream/80">
            <h4 className="text-sm font-black text-white font-display uppercase tracking-wider mb-1 flex items-center gap-1.5">
              <Sparkles className="w-4 h-4 text-wishes-yellow" />
              <span>Cam Kết Chất Lượng Thượng Hạng</span>
            </h4>
            <p className="text-white font-bold">
              100% Bơ Lạt Pháp & Men Tự Nhiên 48h
            </p>
            <p className="text-wishes-cream/70">
              Mỗi mẻ bánh được làm thủ công tươi mới mỗi sáng, không chất bảo quản, đóng gói trong hộp quà ngôi nhà độc quyền.
            </p>
            <div className="mt-2 p-3 rounded-2xl bg-white/5 border border-white/10">
              <p className="text-xs font-semibold text-wishes-yellow">
                Giờ mở cửa: <strong>07:30 - 21:30 (Thứ 2 - Chủ Nhật)</strong>
              </p>
              <p className="text-[11px] text-wishes-cream/60">
                Giao hàng lạnh toàn TP. Hồ Chí Minh trong 60 phút
              </p>
            </div>
          </div>
        </div>

        {/* Footer Bottom */}
        <div className="pt-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-[11px] text-wishes-cream/50">
          <p>© 2026 WISHES Boutique Pastry. All rights reserved.</p>
          <div className="flex items-center gap-6">
            <Link href="/" className="hover:text-wishes-cream transition-colors">Trang Chủ</Link>
            <Link href="/cake-lab" className="hover:text-wishes-cream transition-colors">3D Cake Lab</Link>
            <Link href="/packaging" className="hover:text-wishes-cream transition-colors">Bao Bì 3D</Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
