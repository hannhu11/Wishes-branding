"use client";
import React from "react";
import Link from "next/link";
import { Cake, Package, ArrowRight, Star, Box } from "lucide-react";

export default function LabPackagingCTA() {
  return (
    <section className="relative py-24 px-4 sm:px-6 lg:px-8 bg-wishes-cream-warm overflow-hidden">
      {/* Background Ambience */}
      <div className="absolute inset-0 bg-polka opacity-20 pointer-events-none" />

      <div className="max-w-7xl mx-auto relative z-10">
        {/* Section Header */}
        <div className="text-center max-w-2xl mx-auto mb-14">
          <div className="inline-flex items-center gap-2 mb-3 px-4 py-1.5 rounded-full bg-wishes-yellow border border-wishes-brown/15 text-wishes-brown text-[11px] font-black uppercase tracking-wider">
            <Star className="w-3.5 h-3.5 text-wishes-magenta fill-wishes-magenta" />
            <span>Trải Nghiệm 3D Độc Quyền • Chapter 04</span>
            <Star className="w-3.5 h-3.5 text-wishes-magenta fill-wishes-magenta" />
          </div>
          <h2 className="text-3xl sm:text-4xl md:text-5xl font-black text-wishes-brown font-display tracking-tight">
            Chạm Vào Thế Giới WISHES 3D
          </h2>
          <p className="mt-3 text-sm sm:text-base text-wishes-brown/70 leading-relaxed font-sans">
            Không gian kỹ thuật số tương tác cao cấp — nơi bạn tự tay phối bánh theo trí tưởng tượng và chiêm ngưỡng cấu trúc mở nắp điện ảnh của Hộp Bánh Ngôi Nhà.
          </p>
        </div>

        {/* Dual Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {/* Card 1: 3D Cake Lab */}
          <div className="group relative rounded-3xl overflow-hidden bg-white p-8 sm:p-10 border border-wishes-magenta/20 shadow-card hover:shadow-magenta transition-all duration-300 flex flex-col justify-between">
            <div className="relative z-10">
              <div className="w-14 h-14 rounded-2xl bg-wishes-magenta/10 border border-wishes-magenta/25 flex items-center justify-center text-wishes-magenta mb-6 group-hover:scale-110 transition-transform">
                <Cake className="w-7 h-7" />
              </div>

              <div className="inline-block px-3 py-1 rounded-full bg-wishes-magenta text-white text-[10px] font-black uppercase tracking-wider mb-3">
                Digital Cake Customizer
              </div>
              <h3 className="text-2xl sm:text-3xl font-black text-wishes-brown font-display mb-3">
                Phòng Thí Nghiệm Bánh 3D
              </h3>
              <p className="text-sm text-wishes-brown/70 leading-relaxed font-sans">
                Tự tay sáng tạo chiếc bánh kem trong mơ: Tự do phối tầng bánh yêu thích, chọn sắc màu kem bơ ngọt ngào, điểm xuyết từng đường viền trang trí tinh xảo và thắp sáng ngọn nến ước nguyện của riêng bạn.
              </p>

              {/* Key Features Pill */}
              <div className="mt-6 flex flex-wrap gap-2 text-xs font-bold text-wishes-brown/80">
                <span className="px-3 py-1.5 rounded-lg bg-wishes-cream border border-wishes-brown/10 inline-flex items-center gap-1.5">
                  <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow" />
                  Đổi 3 Tầng Bánh
                </span>
                <span className="px-3 py-1.5 rounded-lg bg-wishes-cream border border-wishes-brown/10 inline-flex items-center gap-1.5">
                  <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow" />
                  Smart Piping Pad
                </span>
                <span className="px-3 py-1.5 rounded-lg bg-wishes-cream border border-wishes-brown/10 inline-flex items-center gap-1.5">
                  <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow" />
                  Thổi Nến Microphone
                </span>
              </div>
            </div>

            <div className="mt-10 pt-6 border-t border-wishes-brown/10 flex items-center justify-between">
              <span className="text-xs font-bold text-wishes-magenta uppercase tracking-wider">
                Khám phá studio ảo
              </span>
              <Link
                href="/cake-lab"
                className="px-6 py-3 rounded-full candy-btn text-xs font-black flex items-center gap-2 group-hover:gap-3 transition-all"
              >
                <span>Vào Cake Lab</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </div>

          {/* Card 2: 3D Packaging Unboxing */}
          <div className="group relative rounded-3xl overflow-hidden bg-white p-8 sm:p-10 border border-wishes-sky/30 shadow-card hover:shadow-sky transition-all duration-300 flex flex-col justify-between">
            <div className="relative z-10">
              <div className="w-14 h-14 rounded-2xl bg-wishes-sky/15 border border-wishes-sky/30 flex items-center justify-center text-wishes-sky mb-6 group-hover:scale-110 transition-transform">
                <Package className="w-7 h-7" />
              </div>

              <div className="inline-block px-3 py-1 rounded-full bg-wishes-sky text-white text-[10px] font-black uppercase tracking-wider mb-3">
                Cinematic 3D Unboxing
              </div>
              <h3 className="text-2xl sm:text-3xl font-black text-wishes-brown font-display mb-3">
                Bao Bì Hộp Bánh Ngôi Nhà 3D
              </h3>
              <p className="text-sm text-wishes-brown/70 leading-relaxed font-sans">
                Khám phá trải nghiệm mở hộp diệu kỳ với mẫu Hộp Bánh Ngôi Nhà độc quyền. Tự do xoay 360° chiêm ngưỡng từng đường nét thiết kế trang nhã, quai xách ruy-băng lụa mềm mại cùng 3 kích cỡ hoàn hảo cho món quà của bạn.
              </p>

              {/* Key Features Pill */}
              <div className="mt-6 flex flex-wrap gap-2 text-xs font-bold text-wishes-brown/80">
                <span className="px-3 py-1.5 rounded-lg bg-wishes-cream border border-wishes-brown/10 inline-flex items-center gap-1.5">
                  <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow" />
                  Mở Nắp 3 Giai Đoạn
                </span>
                <span className="px-3 py-1.5 rounded-lg bg-wishes-cream border border-wishes-brown/10 inline-flex items-center gap-1.5">
                  <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow" />
                  Xoay Đa Chiều 360°
                </span>
                <span className="px-3 py-1.5 rounded-lg bg-wishes-cream border border-wishes-brown/10 inline-flex items-center gap-1.5">
                  <Star className="w-3.5 h-3.5 text-wishes-yellow fill-wishes-yellow" />
                  Kích Thước L / S / XS
                </span>
              </div>
            </div>

            <div className="mt-10 pt-6 border-t border-wishes-brown/10 flex items-center justify-between">
              <span className="text-xs font-bold text-wishes-sky uppercase tracking-wider">
                Xem chi tiết thiết kế
              </span>
              <Link
                href="/packaging"
                className="px-6 py-3 rounded-full sky-btn text-xs font-black flex items-center gap-2 group-hover:gap-3 transition-all"
                style={{ borderColor: "#5ECAE7", color: "#5ECAE7" }}
              >
                <span>Xem Bao Bì 3D</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
