"use client";
import React, { useState } from "react";
import Image from "next/image";
import { Home, Star, Cake, Sparkles, Heart, Coffee, ShieldCheck, Smile, ArrowRight, Layers, Flame, Droplets } from "lucide-react";

export default function BrandStory() {
  const [activeTab, setActiveTab] = useState<number>(0);
  const [activeLayer, setActiveLayer] = useState<number>(1);

  const emotionTabs = [
    {
      id: "warmth",
      title: "Warmth",
      subtitle: "Hơi Ấm Gian Bếp",
      desc: "Cảm giác bình yên lan tỏa từ mẻ bánh mới ra lò mỗi 07:30 sáng tại Thảo Điền, xua tan mọi bộn bề thành thị bằng hương thơm bơ Pháp nướng ấm nồng.",
      icon: Coffee,
      color: "#ED3995",
      bgLight: "rgba(237, 57, 149, 0.08)",
      borderColor: "rgba(237, 57, 149, 0.3)",
      tag: "Baking: 175°C",
      metric: "100% Bơ Échiré",
    },
    {
      id: "sweetness",
      title: "Sweetness",
      subtitle: "Vị Ngọt Thanh Tao",
      desc: "Công thức kem bơ ít ngọt độc quyền, kết hợp men quả mọng tươi Đà Lạt và đường mía hữu cơ, nâng niu vị giác mà không hề ngấy.",
      icon: Heart,
      color: "#5ECAE7",
      bgLight: "rgba(94, 202, 231, 0.08)",
      borderColor: "rgba(94, 202, 231, 0.3)",
      tag: "Sugar: 12% Low",
      metric: "Vani Madagascar",
    },
    {
      id: "comfort",
      title: "Comfort",
      subtitle: "Chốn Vỗ Về Tâm Hồn",
      desc: "Một góc bàn gỗ sồi mộc mạc bên khung cửa sổ tiệm bánh, nơi bạn thưởng thức chiếc bánh quy bơ và cảm nhận sự thư thái trọn vẹn của hiện tại.",
      icon: ShieldCheck,
      color: "#CBDB2C",
      bgLight: "rgba(203, 219, 44, 0.08)",
      borderColor: "rgba(203, 219, 44, 0.4)",
      tag: "Rest: 100% Peace",
      metric: "Trà Thảo Mộc",
    },
    {
      id: "connection",
      title: "Connection",
      subtitle: "Gắn Kết Trái Tim",
      desc: "Chiếc bánh kem sinh nhật được thắt nơ lụa tỉ mỉ trong Hộp Ngôi Nhà, kèm tấm thiệp viết tay để bạn trao gửi những điều ước thiêng liêng nhất.",
      icon: Smile,
      color: "#75C7A1",
      bgLight: "rgba(117, 199, 161, 0.08)",
      borderColor: "rgba(117, 199, 161, 0.35)",
      tag: "Gift: Handwritten",
      metric: "Hộp Ngôi Nhà",
    },
  ];

  const cakeLayers = [
    {
      index: 0,
      name: "Tầng 1: Genoise Dâu Rừng Mọng Nước",
      crumb: "Cốt bánh bông lan màu hồng ngọc dệt từ bột mì T55 Pháp và nước cốt dâu tây tự nhiên. Cấu trúc alvéolage lỗ khí đều tăm tắp, xốp mềm tan chảy ngay khi chạm đầu lưỡi.",
      color: "#ED3995",
      badge: "Top Layer • 12mm",
    },
    {
      index: 1,
      name: "Tầng 2: Ganache Kem Bơ Nhung & Kẹo Sao",
      crumb: "Lớp ganache trắng mịn làm từ 100% bơ lạt Pháp đánh bông cùng vani nguyên quả, điểm xuyết hạt kẹo sao bí mật mang lại độ giòn bất ngờ.",
      color: "#FAF076",
      badge: "Core Heart • 14mm",
    },
    {
      index: 2,
      name: "Tầng 3: Bọt Biển Xanh Bầu Trời Kỷ Niệm",
      crumb: "Lớp đế bánh sponge màu Sky Blue chiết xuất hoa đậu biếc tự nhiên, tạo nền tảng vững chãi và giữ trọn độ ẩm lý tưởng 68% sau khi ra lò.",
      color: "#5ECAE7",
      badge: "Base Anchor • 16mm",
    },
  ];

  return (
    <section id="story" className="relative w-full py-24 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto overflow-hidden">
      {/* ── SECTION HEADER ── */}
      <div className="text-center max-w-3xl mx-auto mb-16">
        <div className="inline-flex items-center gap-2 mb-3 px-4 py-1.5 rounded-full bg-white/90 border border-wishes-magenta/25 text-wishes-magenta text-[11px] font-black uppercase tracking-widest shadow-sm">
          <Sparkles className="w-3.5 h-3.5 text-wishes-yellow-gold fill-wishes-yellow-gold" />
          <span>ARTISANAL CRUMB & PHILOSOPHY • TASTE MAGAZINE</span>
          <Sparkles className="w-3.5 h-3.5 text-wishes-yellow-gold fill-wishes-yellow-gold" />
        </div>
        <h2 className="text-3xl sm:text-5xl md:text-6xl font-black text-wishes-brown font-display tracking-tight leading-tight">
          Nghệ Thuật Bánh Ngọt & Câu Chuyện Vị Giác
        </h2>
        <p className="mt-4 text-sm sm:text-base text-wishes-brown/75 font-sans leading-relaxed">
          Chúng tôi không chỉ nướng bánh — chúng tôi kiến tạo những khoảnh khắc dịu dàng. Mỗi chiếc bánh ra lò là một sự giao thoa hoàn mỹ giữa kỹ thuật Pâtisserie chuẩn Pháp và nét duyên dáng tinh nghịch Wonky & Whimsical.
        </p>
      </div>

      {/* ── 1. EDITORIAL TASTE MASTERCLASS (MACRO CRUMB & 3-TIER SPONGE) ── */}
      <div className="mb-20 rounded-3xl bg-white/95 border border-wishes-magenta/20 p-6 sm:p-10 shadow-floating">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          {/* Cột trái: Macro Sponge Crumb Texture Viewer */}
          <div className="lg:col-span-5 flex flex-col items-center">
            <div className="relative w-full max-w-sm h-80 rounded-2xl overflow-hidden shadow-magenta border-2 border-white/80 group">
              <Image
                src="/assets/extracted_images/p36_01_cake_flavors_and_trends.png"
                alt="Wishes 3-Tier Sponge Crumb Structure"
                fill
                className="object-cover transition-transform duration-700 ease-out group-hover:scale-110"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent flex flex-col justify-end p-5 text-white">
                <span className="text-[10px] font-black uppercase tracking-widest text-wishes-yellow">
                  Macro Cross-Section • Alvéolage
                </span>
                <h4 className="text-base font-bold">
                  Mặt Cắt 3 Tầng Cốt Bánh Wishes
                </h4>
                <p className="text-xs text-white/80">
                  Hồng Dâu • Kem Nhung • Xanh Bầu Trời
                </p>
              </div>
            </div>

            {/* Quick Metrics Bar */}
            <div className="w-full max-w-sm mt-4 grid grid-cols-3 gap-2 text-center text-xs">
              <div className="p-2.5 rounded-xl bg-wishes-cream border border-wishes-brown/10">
                <Flame className="w-4 h-4 mx-auto text-wishes-magenta mb-1" />
                <span className="text-[10px] text-wishes-brown/60 block">Nướng</span>
                <strong className="text-wishes-brown font-black">175°C</strong>
              </div>
              <div className="p-2.5 rounded-xl bg-wishes-cream border border-wishes-brown/10">
                <Droplets className="w-4 h-4 mx-auto text-wishes-sky mb-1" />
                <span className="text-[10px] text-wishes-brown/60 block">Độ Ẩm</span>
                <strong className="text-wishes-brown font-black">68%</strong>
              </div>
              <div className="p-2.5 rounded-xl bg-wishes-cream border border-wishes-brown/10">
                <Layers className="w-4 h-4 mx-auto text-wishes-yellow-gold mb-1" />
                <span className="text-[10px] text-wishes-brown/60 block">Cốt Bánh</span>
                <strong className="text-wishes-brown font-black">3 Tầng</strong>
              </div>
            </div>
          </div>

          {/* Cột phải: Interactive Layer Explanation */}
          <div className="lg:col-span-7 flex flex-col justify-between">
            <span className="text-xs font-black uppercase tracking-widest text-wishes-magenta block mb-2">
              ✦ Haute Pâtisserie Anatomy
            </span>
            <h3 className="text-2xl sm:text-3xl font-black text-wishes-brown font-display mb-4">
              Cấu Trúc Tầng Vị Giác Độc Bản
            </h3>
            <p className="text-sm text-wishes-brown/75 leading-relaxed mb-6 font-sans">
              Mỗi lát bánh WISHES là kết quả của 48 giờ lên men tự nhiên và nghệ thuật phối trộn bơ lạt thượng hạng. Nhấp vào từng tầng bên dưới để khám phá bí mật bên trong:
            </p>

            {/* 3 Interactive Layer Buttons */}
            <div className="space-y-3">
              {cakeLayers.map((layer) => {
                const isSelected = activeLayer === layer.index;
                return (
                  <div
                    key={layer.index}
                    onClick={() => setActiveLayer(layer.index)}
                    className={`p-4 rounded-2xl cursor-pointer transition-all duration-300 border ${
                      isSelected
                        ? "bg-wishes-cream border-wishes-magenta/40 shadow-sm translate-x-1"
                        : "bg-white/60 border-wishes-brown/10 hover:bg-white hover:border-wishes-magenta/20"
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1.5">
                      <div className="flex items-center gap-2">
                        <span
                          className="w-3 h-3 rounded-full"
                          style={{ backgroundColor: layer.color }}
                        />
                        <h5 className="text-sm font-bold text-wishes-brown">
                          {layer.name}
                        </h5>
                      </div>
                      <span className="text-[10px] font-bold px-2 py-0.5 rounded-md bg-white border border-wishes-brown/10 text-wishes-brown/70">
                        {layer.badge}
                      </span>
                    </div>
                    <p className="text-xs text-wishes-brown/70 leading-relaxed font-sans pl-5">
                      {layer.crumb}
                    </p>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>

      {/* ── 2. THE BRAND TRIAD (THE HOUSE • THE STAR • THE CAKE) ── */}
      <div className="mb-20">
        <div className="text-center max-w-2xl mx-auto mb-10">
          <span className="text-xs font-black uppercase tracking-widest text-wishes-magenta block mb-1">
            ✦ Core Brand Identity
          </span>
          <h3 className="text-2xl sm:text-4xl font-black text-wishes-brown font-display">
            Tam Giác Biểu Tượng Của WISHES
          </h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 sm:gap-8">
          {/* Card 1: THE HOUSE */}
          <div className="group relative p-8 rounded-3xl bg-white border border-wishes-magenta/20 shadow-card hover:shadow-magenta transition-all duration-500 hover:-translate-y-2 flex flex-col justify-between overflow-hidden">
            <div className="relative z-10">
              <div className="w-14 h-14 rounded-2xl bg-wishes-magenta/10 border border-wishes-magenta/20 flex items-center justify-center text-wishes-magenta mb-6 group-hover:scale-110 group-hover:rotate-6 transition-all duration-300">
                <Home className="w-7 h-7" />
              </div>
              <span className="text-[10px] font-black uppercase tracking-widest text-wishes-magenta block mb-1">
                Biểu Tượng 01
              </span>
              <h4 className="text-2xl font-black text-wishes-brown font-display mb-3">
                THE HOUSE
              </h4>
              <p className="text-xs sm:text-sm text-wishes-brown/75 leading-relaxed font-sans">
                <strong>Nơi điều ước được nuôi dưỡng.</strong> Biểu trưng cho gian bếp ấm cúng, nền tảng bình yên, nơi giữ trọn những hương vị thân thương và mang lại cảm giác an yên mỗi khi trở về nhà.
              </p>
            </div>
            <div className="relative z-10 mt-6 pt-4 border-t border-wishes-brown/10 flex items-center justify-between text-[11px] font-bold text-wishes-brown/60">
              <span>Comfort & Stability</span>
              <span className="text-wishes-magenta font-black">Ref: House Box</span>
            </div>
          </div>

          {/* Card 2: THE STAR */}
          <div className="group relative p-8 rounded-3xl bg-white border border-wishes-yellow-gold/30 shadow-card hover:shadow-yellow transition-all duration-500 hover:-translate-y-2 flex flex-col justify-between overflow-hidden">
            <div className="relative z-10">
              <div className="w-14 h-14 rounded-2xl bg-wishes-yellow/40 border border-wishes-yellow-gold/30 flex items-center justify-center text-wishes-brown mb-6 group-hover:scale-110 group-hover:rotate-6 transition-all duration-300">
                <Star className="w-7 h-7 text-wishes-brown fill-wishes-yellow-gold" />
              </div>
              <span className="text-[10px] font-black uppercase tracking-widest text-[#B88E00] block mb-1">
                Biểu Tượng 02
              </span>
              <h4 className="text-2xl font-black text-wishes-brown font-display mb-3">
                THE STAR
              </h4>
              <p className="text-xs sm:text-sm text-wishes-brown/75 leading-relaxed font-sans">
                <strong>Biểu tượng của những điều ta mong cầu.</strong> Tia sáng hy vọng thắp lên niềm vui, những cánh sao mềm mại vươn ra mang hơi ấm vị ngọt lan tỏa và gắn kết mọi tâm hồn bên nhau.
              </p>
            </div>
            <div className="relative z-10 mt-6 pt-4 border-t border-wishes-brown/10 flex items-center justify-between text-[11px] font-bold text-wishes-brown/60">
              <span>Spark & Connection</span>
              <span className="text-[#B88E00] font-black">Ref: Star Sprinkles</span>
            </div>
          </div>

          {/* Card 3: THE CAKE */}
          <div className="group relative p-8 rounded-3xl bg-white border border-wishes-sky/40 shadow-card hover:shadow-sky transition-all duration-500 hover:-translate-y-2 flex flex-col justify-between overflow-hidden">
            <div className="relative z-10">
              <div className="w-14 h-14 rounded-2xl bg-wishes-sky/15 border border-wishes-sky/30 flex items-center justify-center text-wishes-sky mb-6 group-hover:scale-110 group-hover:rotate-6 transition-all duration-300">
                <Cake className="w-7 h-7 text-wishes-sky" />
              </div>
              <span className="text-[10px] font-black uppercase tracking-widest text-wishes-sky block mb-1">
                Biểu Tượng 03
              </span>
              <h4 className="text-2xl font-black text-wishes-brown font-display mb-3">
                THE CAKE
              </h4>
              <p className="text-xs sm:text-sm text-wishes-brown/75 leading-relaxed font-sans">
                <strong>Cách Wishes biến điều ước thành vị ngọt.</strong> Bánh nướng thủ công với 100% bơ lạt nguyên chất, công thức kem bơ ít ngọt tinh tế — nâng niu vị giác và tôn vinh tính thẩm mỹ.
              </p>
            </div>
            <div className="relative z-10 mt-6 pt-4 border-t border-wishes-brown/10 flex items-center justify-between text-[11px] font-bold text-wishes-brown/60">
              <span>Sweetness & Craft</span>
              <span className="text-wishes-sky font-black">Ref: Custom Cake</span>
            </div>
          </div>
        </div>
      </div>

      {/* ── 3. INTERACTIVE EMOTION & FLAVOR TABS ── */}
      <div className="rounded-3xl bg-white p-6 sm:p-10 border border-wishes-magenta/20 shadow-floating">
        <div className="text-center max-w-2xl mx-auto mb-8">
          <span className="text-xs font-black uppercase tracking-widest text-wishes-magenta block mb-1">
            ✦ Brand Emotional Values
          </span>
          <h3 className="text-2xl sm:text-4xl font-black text-wishes-brown font-display">
            Bốn Trụ Cột Cảm Xúc Của WISHES
          </h3>
          <p className="mt-2 text-xs sm:text-sm text-wishes-brown/70 font-sans">
            Wishes không đơn thuần nói với bạn rằng “Hãy vui lên”. Chúng tôi muốn nhắn nhủ: “Bạn luôn có quyền năng để tạo nên một điều ước ngọt ngào.”
          </p>
        </div>

        {/* 4 Interactive Buttons / Pills */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-8">
          {emotionTabs.map((tab, idx) => {
            const isCurrent = activeTab === idx;
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(idx)}
                className={`p-4 rounded-2xl text-left transition-all duration-300 flex flex-col justify-between border ${
                  isCurrent
                    ? "bg-wishes-cream border-2 shadow-sm scale-102"
                    : "bg-white/70 border-wishes-brown/10 hover:bg-white hover:border-wishes-magenta/30"
                }`}
                style={{
                  borderColor: isCurrent ? tab.color : undefined,
                }}
              >
                <div className="flex items-center justify-between w-full mb-3">
                  <div
                    className="w-10 h-10 rounded-xl flex items-center justify-center transition-transform"
                    style={{ backgroundColor: tab.bgLight }}
                  >
                    <Icon className="w-5 h-5" style={{ color: tab.color }} />
                  </div>
                  <span
                    className="text-[9px] font-black uppercase px-2 py-0.5 rounded-full"
                    style={{ backgroundColor: tab.bgLight, color: tab.color }}
                  >
                    0{idx + 1}
                  </span>
                </div>
                <div>
                  <h5 className="text-sm font-black text-wishes-brown font-display">
                    {tab.title}
                  </h5>
                  <span className="text-[11px] text-wishes-brown/60 block">
                    {tab.subtitle}
                  </span>
                </div>
              </button>
            );
          })}
        </div>

        {/* Active Tab Detailed View */}
        <div
          className="p-6 sm:p-8 rounded-2xl transition-all duration-500 border"
          style={{
            backgroundColor: emotionTabs[activeTab].bgLight,
            borderColor: emotionTabs[activeTab].borderColor,
          }}
        >
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div>
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white text-[11px] font-bold text-wishes-brown mb-2 shadow-sm">
                <Sparkles className="w-3.5 h-3.5" style={{ color: emotionTabs[activeTab].color }} />
                <span>{emotionTabs[activeTab].tag}</span>
                <span>•</span>
                <span>{emotionTabs[activeTab].metric}</span>
              </div>
              <h4 className="text-xl sm:text-2xl font-black text-wishes-brown font-display">
                {emotionTabs[activeTab].title} — {emotionTabs[activeTab].subtitle}
              </h4>
              <p className="mt-2 text-sm text-wishes-brown/85 font-sans leading-relaxed max-w-3xl">
                {emotionTabs[activeTab].desc}
              </p>
            </div>
            <a
              href="#menu"
              className="px-5 py-2.5 rounded-full bg-white text-xs font-black text-wishes-brown shadow-sm border border-wishes-brown/15 hover:border-wishes-brown hover:text-wishes-magenta transition-all shrink-0 flex items-center gap-1.5"
            >
              <span>Thưởng thức ngay</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}
