"use client";
import React, { useState, useRef } from "react";
import Image from "next/image";
import Link from "next/link";
import { Sparkles, ArrowRight, Heart, Coffee, ShieldCheck, Smile, Check, Info, Flame, Droplets, Layers, ChevronRight } from "lucide-react";

interface LayerData {
  id: string;
  number: string;
  name: string;
  titleEn: string;
  ingredient: string;
  crumb: string;
  color: string;
  accentBg: string;
  tag: string;
  textureNote: string;
  calloutPos: { top: string; left?: string; right?: string };
}

const CAKE_LAYERS: LayerData[] = [
  {
    id: "cherry-crown",
    number: "01",
    name: "Ruby Cherry & Nơ Lụa Xanh Bầu Trời",
    titleEn: "Crown Jewel & Sky Blue Ribbon",
    ingredient: "Quả anh đào ngâm rượu Maraschino & nơ satin fondant thủ công",
    crumb: "Điểm nhấn vương miện mang sắc đỏ ruby rực rỡ và chiếc nơ xanh pastel Wonky — biểu trưng cho món quà được gói ghém bằng cả trái tim.",
    color: "#ED3995",
    accentBg: "rgba(237, 57, 149, 0.12)",
    tag: "Crown Ornament",
    textureNote: "Giòn mọng • Tinh khiết",
    calloutPos: { top: "14%", right: "8%" },
  },
  {
    id: "strawberry-sponge",
    number: "02",
    name: "Genoise Dâu Rừng Mọng Nước",
    titleEn: "Wild Strawberry Sponge Alvéolage",
    ingredient: "Bột mì hữu cơ T55 Pháp & nước cốt dâu tây tươi Đà Lạt",
    crumb: "Cốt bông lan mềm như nhung với cấu trúc bọt khí micro-alvéolage đều tăm tắp, xốp mịn tan chảy ngay trên đầu lưỡi với hậu vị thanh mát.",
    color: "#ED3995",
    accentBg: "rgba(237, 57, 149, 0.08)",
    tag: "Top Tier • 12mm",
    textureNote: "Độ ẩm 68% • Cốt hồng nhung",
    calloutPos: { top: "36%", left: "6%" },
  },
  {
    id: "echire-ganache",
    number: "03",
    name: "Ganache Kem Bơ Pháp Whipped Nhung",
    titleEn: "Échiré Butter Ganache & Secret Stars",
    ingredient: "100% bơ lạt Échiré AOP & vani Bourbon Madagascar",
    crumb: "Được đánh bông chậm ở 18°C để đạt độ mượt mà tuyệt đối, điểm xuyết những tinh thể kẹo sao hoàng kim mang lại độ giòn ngọt bất ngờ.",
    color: "#FAF076",
    accentBg: "rgba(250, 240, 118, 0.25)",
    tag: "Core Heart • 14mm",
    textureNote: "Vị béo thanh • Ít ngọt 12%",
    calloutPos: { top: "54%", right: "6%" },
  },
  {
    id: "butterfly-sponge",
    number: "04",
    name: "Cốt Bọt Biển Hoa Đậu Biếc Kỷ Niệm",
    titleEn: "Sky Blue Sponge Base Anchor",
    ingredient: "Chiết xuất thảo mộc hoa đậu biếc tự nhiên & sữa tươi nguyên kem",
    crumb: "Tầng đế vững chãi mang sắc xanh Sky Blue độc bản của thương hiệu, lưu giữ hương thơm dịu nhẹ và tạo sự cân bằng hoàn hảo cho toàn bộ chiếc bánh.",
    color: "#5ECAE7",
    accentBg: "rgba(94, 202, 231, 0.12)",
    tag: "Base Anchor • 16mm",
    textureNote: "Đế vững chãi • Mịn màng",
    calloutPos: { top: "74%", left: "8%" },
  },
];

const EMOTIONAL_PILLARS = [
  {
    id: "warmth",
    code: "01",
    title: "Warmth",
    subTitle: "Hơi Ấm Gian Bếp",
    tagline: "Baking: 175°C • 100% Bơ Échiré",
    desc: "Cảm giác bình yên lan tỏa từ mẻ bánh mới ra lò mỗi 07:30 sáng, xua tan mọi bộn bề thành thị bằng hương thơm bơ Pháp nướng ấm nồng.",
    icon: Coffee,
    color: "#ED3995",
    bgGradient: "linear-gradient(135deg, rgba(237, 57, 149, 0.08) 0%, rgba(255, 255, 255, 0.9) 100%)",
  },
  {
    id: "sweetness",
    code: "02",
    title: "Sweetness",
    subTitle: "Vị Ngọt Thanh Tao",
    tagline: "Low Sugar 12% • Vani Bourbon",
    desc: "Công thức kem bơ ít ngọt độc quyền, kết hợp men quả mọng tự nhiên và đường mía hữu cơ, nâng niu vị giác mà không hề ngấy.",
    icon: Heart,
    color: "#5ECAE7",
    bgGradient: "linear-gradient(135deg, rgba(94, 202, 231, 0.08) 0%, rgba(255, 255, 255, 0.9) 100%)",
  },
  {
    id: "comfort",
    code: "03",
    title: "Comfort",
    subTitle: "Chốn Vỗ Về Tâm Hồn",
    tagline: "Slow Living • Trà Thảo Mộc",
    desc: "Một góc bàn gỗ sồi mộc mạc bên khung cửa tiệm, nơi bạn thưởng thức chiếc bánh ngọt thơm và cảm nhận sự thư thái trọn vẹn của hiện tại.",
    icon: ShieldCheck,
    color: "#CBDB2C",
    bgGradient: "linear-gradient(135deg, rgba(203, 219, 44, 0.08) 0%, rgba(255, 255, 255, 0.9) 100%)",
  },
  {
    id: "connection",
    code: "04",
    title: "Connection",
    subTitle: "Gắn Kết Trái Tim",
    tagline: "Hộp Ngôi Nhà • Thiệp Tay",
    desc: "Chiếc bánh kem sinh nhật được gói ghém tỉ mỉ trong Hộp Ngôi Nhà, kèm tấm thiệp viết tay để bạn trao gửi những điều ước thiêng liêng nhất.",
    icon: Smile,
    color: "#75C7A1",
    bgGradient: "linear-gradient(135deg, rgba(117, 199, 161, 0.08) 0%, rgba(255, 255, 255, 0.9) 100%)",
  },
];

export default function BrandStory() {
  const [selectedLayerIndex, setSelectedLayerIndex] = useState<number>(1);
  const [activePillar, setActivePillar] = useState<number>(0);
  const [tilt, setTilt] = useState<{ x: number; y: number }>({ x: 0, y: 0 });
  const [boxTilt, setBoxTilt] = useState<{ x: number; y: number }>({ x: 0, y: 0 });

  const activeLayer = CAKE_LAYERS[selectedLayerIndex];

  // Mouse tilt tracking for Cake Stage
  const handleCakeMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width - 0.5) * 16;
    const y = ((e.clientY - rect.top) / rect.height - 0.5) * -16;
    setTilt({ x, y });
  };

  const handleCakeMouseLeave = () => {
    setTilt({ x: 0, y: 0 });
  };

  // Mouse tilt tracking for Packaging Box
  const handleBoxMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width - 0.5) * 18;
    const y = ((e.clientY - rect.top) / rect.height - 0.5) * -18;
    setBoxTilt({ x, y });
  };

  const handleBoxMouseLeave = () => {
    setBoxTilt({ x: 0, y: 0 });
  };

  return (
    <div id="story" className="relative w-full bg-wishes-cream overflow-hidden">
      {/* ─────────────────────────────────────────────────────────────
          KINETIC BACKGROUND WATERMARK TYPOGRAPHY (Spatial Sites style)
      ───────────────────────────────────────────────────────────── */}
      <div className="absolute top-10 left-0 right-0 overflow-hidden pointer-events-none select-none z-0 opacity-[0.035] leading-none">
        <span className="text-[14vw] font-black uppercase tracking-tighter text-wishes-brown block whitespace-nowrap animate-marquee">
          HAUTE PÂTISSERIE • ARTISANAL CRUMB • MAKE A WISH • TAKE A BITE •
        </span>
      </div>

      {/* ─────────────────────────────────────────────────────────────
          CHAPTER 01 // L'ATELIER DU GOÛT — THE INGREDIENT BALLET
          (Inspired by ROSSO "The Ingredient Ballet" & POUR/PLAY)
      ───────────────────────────────────────────────────────────── */}
      <section className="relative w-full py-20 lg:py-32 px-4 sm:px-6 lg:px-12 max-w-7xl mx-auto z-10">
        {/* Editorial Subheader */}
        <div className="flex flex-col md:flex-row md:items-end justify-between mb-16 gap-6 border-b border-wishes-brown/10 pb-8">
          <div>
            <div className="inline-flex items-center gap-2 mb-3 px-3.5 py-1 rounded-full bg-wishes-magenta/10 border border-wishes-magenta/25 text-wishes-magenta text-[11px] font-black tracking-widest uppercase">
              <Sparkles className="w-3.5 h-3.5" />
              <span>ACT 01 // L&apos;ATELIER DU GOÛT</span>
            </div>
            <h2 className="text-3xl sm:text-5xl lg:text-6xl font-black text-wishes-brown font-display tracking-tight leading-tight">
              Vũ Điệu Tầng Bánh &amp; <br />
              <span className="text-wishes-magenta italic font-serif">Nguyên Liệu Thượng Hạng</span>
            </h2>
          </div>
          <p className="max-w-md text-xs sm:text-sm text-wishes-brown/75 font-sans leading-relaxed">
            Mỗi lát bánh WISHES là một bản hòa tấu cấu trúc 3 tầng: từ cốt dâu rừng alvéolage thoáng khí đến lớp ganache bơ Pháp Échiré nguyên chất đánh bông chậm. Di chuột vào các tầng để giải mã vị giác.
          </p>
        </div>

        {/* The Spatial Stage: Exploded Cake & Interactive Callouts */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          {/* CỘT TRÁI (7 cols): SPATIAL 3D STAGE */}
          <div
            className="lg:col-span-7 relative h-[480px] sm:h-[580px] rounded-3xl bg-gradient-to-b from-white/90 via-wishes-cream/70 to-white/95 border border-wishes-magenta/15 shadow-floating flex items-center justify-center p-6 overflow-hidden cursor-crosshair group select-none"
            onMouseMove={handleCakeMouseMove}
            onMouseLeave={handleCakeMouseLeave}
            style={{ perspective: "1000px" }}
          >
            {/* Subtle background ambient glow */}
            <div className="absolute inset-0 bg-radial-gradient pointer-events-none opacity-40" />
            <div
              className="absolute w-80 h-80 rounded-full blur-3xl pointer-events-none transition-all duration-700"
              style={{
                backgroundColor: activeLayer.color,
                opacity: 0.18,
                transform: `translate(${tilt.x * 2}px, ${tilt.y * 2}px)`,
              }}
            />

            {/* Central Floating Signature Cake (Slide 59) */}
            <div
              className="relative w-72 sm:w-96 h-72 sm:h-96 transition-transform duration-300 ease-out z-10"
              style={{
                transform: `rotateX(${tilt.y}deg) rotateY(${tilt.x}deg) scale3d(1.02, 1.02, 1.02)`,
                transformStyle: "preserve-3d",
              }}
            >
              <Image
                src="/assets/pastries/hero-signature-cake.png"
                alt="Wishes Signature Wonky Cake Exploded Anatomy"
                fill
                priority
                className="object-contain drop-shadow-2xl transition-all duration-500 group-hover:scale-105"
              />
            </div>

            {/* Interactive Callout Pins Floating on Stage */}
            {CAKE_LAYERS.map((layer, idx) => {
              const isSelected = selectedLayerIndex === idx;
              return (
                <div
                  key={layer.id}
                  onClick={() => setSelectedLayerIndex(idx)}
                  className={`absolute z-20 cursor-pointer transition-all duration-300 flex items-center gap-2 group/pin ${
                    isSelected ? "scale-105" : "hover:scale-105 opacity-80 hover:opacity-100"
                  }`}
                  style={{
                    top: layer.calloutPos.top,
                    left: layer.calloutPos.left,
                    right: layer.calloutPos.right,
                  }}
                >
                  {/* Glowing Node Button */}
                  <div
                    className={`relative w-8 h-8 rounded-full flex items-center justify-center font-black text-xs transition-all duration-300 shadow-md ${
                      isSelected
                        ? "text-white ring-4 ring-white"
                        : "bg-white text-wishes-brown hover:bg-white"
                    }`}
                    style={{
                      backgroundColor: isSelected ? layer.color : "#FFFFFF",
                      boxShadow: isSelected ? `0 0 20px ${layer.color}` : "0 4px 12px rgba(0,0,0,0.08)",
                    }}
                  >
                    <span>{layer.number}</span>
                    {/* Pulsing radar animation for selected */}
                    {isSelected && (
                      <span
                        className="absolute inset-0 rounded-full animate-ping opacity-50"
                        style={{ backgroundColor: layer.color }}
                      />
                    )}
                  </div>

                  {/* Desktop Floating Tag Pill */}
                  <div
                    className={`hidden sm:flex items-center gap-1.5 px-3 py-1.5 rounded-full backdrop-blur-md border text-xs font-bold transition-all duration-300 ${
                      isSelected
                        ? "bg-white/95 text-wishes-brown shadow-lg border-wishes-magenta/40"
                        : "bg-white/70 text-wishes-brown/70 hover:bg-white/90 border-black/5"
                    }`}
                  >
                    <span
                      className="w-2 h-2 rounded-full"
                      style={{ backgroundColor: layer.color }}
                    />
                    <span className="font-serif italic">{layer.name.split(":")[0]}</span>
                  </div>
                </div>
              );
            })}

            {/* Bottom Floating Stage Legend */}
            <div className="absolute bottom-4 left-6 right-6 flex items-center justify-between text-[11px] font-bold text-wishes-brown/60 pointer-events-none">
              <span className="flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-wishes-magenta animate-pulse" />
                3D Spatial View • 3 Tầng Khám Phá
              </span>
              <span>Chạm / Nhấp vào nút để đổi tầng</span>
            </div>
          </div>

          {/* CỘT PHẢI (5 cols): EDITORIAL LAYER DETAIL PANEL */}
          <div className="lg:col-span-5 flex flex-col justify-between space-y-6">
            {/* Active Layer Dossier */}
            <div className="p-7 sm:p-9 rounded-3xl bg-white/90 border border-wishes-magenta/20 shadow-card relative overflow-hidden transition-all duration-500">
              <div
                className="absolute top-0 right-0 w-36 h-36 rounded-full blur-2xl pointer-events-none transition-all duration-500"
                style={{ backgroundColor: activeLayer.color, opacity: 0.15 }}
              />

              <div className="flex items-center justify-between mb-4">
                <span
                  className="px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-wider text-white shadow-sm"
                  style={{ backgroundColor: activeLayer.color }}
                >
                  {activeLayer.tag}
                </span>
                <span className="text-xs font-mono font-bold text-wishes-brown/50">
                  LAYER {activeLayer.number} / 04
                </span>
              </div>

              <h3 className="text-2xl sm:text-3xl font-black text-wishes-brown font-display mb-2">
                {activeLayer.name}
              </h3>
              <p className="text-xs font-serif italic text-wishes-magenta mb-4">
                {activeLayer.titleEn}
              </p>

              <div className="p-3.5 rounded-xl bg-wishes-cream/80 border border-wishes-brown/10 mb-4 text-xs">
                <strong className="text-wishes-brown block mb-1 font-bold">Thành phần tinh tuyển:</strong>
                <span className="text-wishes-brown/80">{activeLayer.ingredient}</span>
              </div>

              <p className="text-xs sm:text-sm text-wishes-brown/75 leading-relaxed font-sans mb-6">
                {activeLayer.crumb}
              </p>

              {/* Culinary Metric Tags */}
              <div className="grid grid-cols-2 gap-2 text-xs pt-4 border-t border-wishes-brown/10">
                <div className="flex items-center gap-2 text-wishes-brown/80">
                  <Flame className="w-4 h-4 text-wishes-magenta shrink-0" />
                  <span>Nướng chuẩn 175°C</span>
                </div>
                <div className="flex items-center gap-2 text-wishes-brown/80">
                  <Droplets className="w-4 h-4 text-wishes-sky shrink-0" />
                  <span>{activeLayer.textureNote}</span>
                </div>
              </div>
            </div>

            {/* 4 Interactive Layer Selector Pills */}
            <div className="grid grid-cols-2 gap-2">
              {CAKE_LAYERS.map((layer, idx) => {
                const isSelected = selectedLayerIndex === idx;
                return (
                  <button
                    key={layer.id}
                    onClick={() => setSelectedLayerIndex(idx)}
                    className={`p-3.5 rounded-2xl text-left transition-all duration-300 border flex items-center justify-between ${
                      isSelected
                        ? "bg-white border-wishes-magenta shadow-sm -translate-y-0.5"
                        : "bg-white/50 border-wishes-brown/10 hover:bg-white/80 hover:border-wishes-magenta/30"
                    }`}
                  >
                    <div className="flex items-center gap-2.5">
                      <span
                        className="w-2.5 h-2.5 rounded-full shrink-0"
                        style={{ backgroundColor: layer.color }}
                      />
                      <span className="text-xs font-bold text-wishes-brown truncate max-w-[120px]">
                        {layer.name.split(":")[0]}
                      </span>
                    </div>
                    <ChevronRight
                      className={`w-3.5 h-3.5 transition-transform ${
                        isSelected ? "text-wishes-magenta translate-x-1" : "text-wishes-brown/30"
                      }`}
                    />
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      </section>

      {/* ─────────────────────────────────────────────────────────────
          CHAPTER 02 // THE HOUSE SANCTUARY — PACKAGING ARCHITECTURE
          (Slide 31 House Gift Box • Inspired by Video 1 Green Oven)
      ───────────────────────────────────────────────────────────── */}
      <section className="relative w-full py-20 lg:py-28 px-4 sm:px-6 lg:px-12 bg-gradient-to-b from-wishes-cream via-[#FFF3F8] to-wishes-cream border-y border-wishes-magenta/15">
        <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          {/* CỘT TRÁI (6 cols): BRAND PHILOSOPHY & EMOTIONAL VALUES */}
          <div className="lg:col-span-6 space-y-6">
            <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-wishes-magenta/10 border border-wishes-magenta/25 text-wishes-magenta text-[11px] font-black tracking-widest uppercase">
              <Sparkles className="w-3.5 h-3.5" />
              <span>ACT 02 // THE HOUSE SANCTUARY</span>
            </div>

            <h2 className="text-3xl sm:text-5xl font-black text-wishes-brown font-display tracking-tight leading-tight">
              Chiếc Hộp Ngôi Nhà — <br />
              <span className="text-wishes-magenta italic font-serif">Nơi Cất Giữ Trọn Điều Ước</span>
            </h2>

            <p className="text-sm sm:text-base text-wishes-brown/75 leading-relaxed font-sans">
              Không đơn thuần là bao bì bảo quản, <strong>Hộp Ngôi Nhà của WISHES</strong> là một cấu trúc nghệ thuật độc bản được cấp bằng sáng chế. Mỗi chiếc bánh đặt bên trong tựa như một ước nguyện được ấp ủ trong gian bếp ấm cúng, sẵn sàng mở ra để lan tỏa niềm hạnh phúc giản dị mà thiêng liêng.
            </p>

            {/* 4 Interactive Emotional Pillars Pills (Responsive Slider) */}
            <div className="grid grid-cols-2 gap-3 pt-2">
              {EMOTIONAL_PILLARS.map((pillar, idx) => {
                const isActive = activePillar === idx;
                const IconComponent = pillar.icon;
                return (
                  <div
                    key={pillar.id}
                    onClick={() => setActivePillar(idx)}
                    className={`p-4 rounded-2xl cursor-pointer transition-all duration-300 border ${
                      isActive
                        ? "bg-white border-wishes-magenta/50 shadow-md translate-y-[-2px]"
                        : "bg-white/60 border-wishes-brown/10 hover:bg-white hover:border-wishes-magenta/20"
                    }`}
                  >
                    <div className="flex items-center gap-2.5 mb-1.5">
                      <div
                        className="w-7 h-7 rounded-lg flex items-center justify-center shrink-0"
                        style={{ backgroundColor: `${pillar.color}20`, color: pillar.color }}
                      >
                        <IconComponent className="w-4 h-4" />
                      </div>
                      <span className="text-xs font-black text-wishes-brown uppercase tracking-wider">
                        {pillar.title}
                      </span>
                    </div>
                    <p className="text-[11px] font-bold text-wishes-brown/70">
                      {pillar.subTitle}
                    </p>
                  </div>
                );
              })}
            </div>

            {/* Active Pillar Story Excerpt */}
            <div className="p-5 rounded-2xl bg-white border border-wishes-magenta/20 shadow-sm flex items-start gap-3">
              <div
                className="w-8 h-8 rounded-full flex items-center justify-center shrink-0 mt-0.5"
                style={{
                  backgroundColor: `${EMOTIONAL_PILLARS[activePillar].color}25`,
                  color: EMOTIONAL_PILLARS[activePillar].color,
                }}
              >
                <Sparkles className="w-4 h-4" />
              </div>
              <div>
                <span className="text-[10px] font-black uppercase tracking-widest text-wishes-magenta block">
                  {EMOTIONAL_PILLARS[activePillar].tagline}
                </span>
                <p className="text-xs sm:text-sm text-wishes-brown/80 font-sans leading-relaxed mt-1">
                  {EMOTIONAL_PILLARS[activePillar].desc}
                </p>
              </div>
            </div>

            {/* Authentic Brand Philosophy (Slide 59) */}
            <div className="p-5 rounded-2xl bg-gradient-to-r from-wishes-magenta/5 via-wishes-yellow/10 to-wishes-sky/5 border border-wishes-magenta/20">
              <p className="text-xs font-serif italic text-wishes-magenta font-bold mb-1">
                &ldquo;Wishes don&apos;t simply express: &lsquo;Be happy.&rsquo; Instead, they convey: &lsquo;You still have the power to make a wish.&rsquo;&rdquo;
              </p>
              <p className="text-[11px] text-wishes-brown/75 font-sans leading-relaxed">
                Dù đã lớn, mỗi người vẫn luôn giữ những mong ước giản dị: một buổi sinh nhật ấm áp, một cuộc hạnh ngộ bất ngờ, hay một lát bánh ngọt lành khiến ngày bình thường bỗng hóa nhiệm màu.
              </p>
            </div>

            {/* Navigation CTA to /packaging */}
            <div className="pt-2 flex items-center gap-4">
              <Link
                href="/packaging"
                className="inline-flex items-center gap-2 px-6 py-3.5 rounded-full bg-wishes-magenta text-white text-xs font-bold shadow-magenta hover:bg-[#d62880] transition-all hover:scale-105"
              >
                <span>Khám Phá Bao Bì 3D Tương Tác</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link
                href="/cake-lab"
                className="inline-flex items-center gap-2 px-6 py-3.5 rounded-full bg-white border border-wishes-magenta/30 text-wishes-brown text-xs font-bold hover:bg-wishes-cream transition-all"
              >
                <span>Tùy Biến Bánh 3D</span>
              </Link>
            </div>
          </div>

          {/* CỘT PHẢI (6 cols): 3D PERSPECTIVE HOUSE GIFT BOX */}
          <div
            className="lg:col-span-6 relative h-[440px] sm:h-[520px] rounded-3xl bg-gradient-to-br from-white via-white/80 to-[#FFEBF5] border border-wishes-magenta/20 shadow-floating flex items-center justify-center p-8 overflow-hidden cursor-pointer group"
            onMouseMove={handleBoxMouseMove}
            onMouseLeave={handleBoxMouseLeave}
            style={{ perspective: "1000px" }}
          >
            {/* Background glowing halo */}
            <div className="absolute w-72 h-72 rounded-full bg-wishes-magenta/15 blur-3xl pointer-events-none group-hover:scale-125 transition-transform duration-700" />

            {/* The 3D House Box Image (Slide 31) */}
            <div
              className="relative w-72 sm:w-88 h-72 sm:h-88 transition-transform duration-300 ease-out z-10"
              style={{
                transform: `rotateX(${boxTilt.y}deg) rotateY(${boxTilt.x}deg) scale3d(1.03, 1.03, 1.03)`,
                transformStyle: "preserve-3d",
              }}
            >
              <Image
                src="/assets/pastries/house-gift-box.png"
                alt="Wishes House Gift Box - Slide 31 Genuine Design"
                fill
                priority
                className="object-contain drop-shadow-2xl transition-all duration-500 group-hover:scale-105"
              />
            </div>

            {/* Floating Ribbon Accent Badge */}
            <div className="absolute top-6 left-6 px-3.5 py-1.5 rounded-full bg-white/90 backdrop-blur-md border border-wishes-magenta/30 shadow-sm text-[11px] font-black text-wishes-magenta flex items-center gap-1.5 pointer-events-none">
              <Sparkles className="w-3.5 h-3.5 text-wishes-yellow-gold fill-wishes-yellow-gold" />
              <span>Hộp Ngôi Nhà • Cấu Trúc Khóa Cài Không Keo</span>
            </div>

            {/* Bottom 3D CTA prompt */}
            <div className="absolute bottom-6 left-6 right-6 flex items-center justify-between text-xs font-bold text-wishes-brown/70 pointer-events-none">
              <span className="flex items-center gap-1 text-[11px]">
                <span className="w-2 h-2 rounded-full bg-wishes-sky animate-ping" />
                Di chuyển chuột để xoay phối cảnh 3D
              </span>
              <span className="text-wishes-magenta font-black flex items-center gap-1">
                Xem phòng mở nắp 3D <ChevronRight className="w-3.5 h-3.5" />
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* ─────────────────────────────────────────────────────────────
          CHAPTER 03 // THE BRAND TRIAD EMBLEMS — BẢN SẮC BIỂU TƯỢNG
          (The House • The Star • The Cake in Editorial Floating Panels)
      ───────────────────────────────────────────────────────────── */}
      <section className="relative w-full py-20 lg:py-28 px-4 sm:px-6 lg:px-12 max-w-7xl mx-auto">
        <div className="text-center max-w-2xl mx-auto mb-16">
          <div className="inline-flex items-center gap-2 mb-3 px-3.5 py-1 rounded-full bg-wishes-magenta/10 border border-wishes-magenta/25 text-wishes-magenta text-[11px] font-black tracking-widest uppercase">
            <Sparkles className="w-3.5 h-3.5" />
            <span>BRAND TRIAD EMBLEMS</span>
          </div>
          <h2 className="text-3xl sm:text-5xl font-black text-wishes-brown font-display tracking-tight">
            Tam Giác Biểu Tượng Của WISHES
          </h2>
          <p className="mt-3 text-xs sm:text-sm text-wishes-brown/70 font-sans leading-relaxed">
            Ba yếu tố cấu thành nên linh hồn thương hiệu: nơi nuôi dưỡng ước mơ, tia sáng hy vọng và chiếc bánh biến điều ước thành hiện thực.
          </p>
        </div>

        {/* 3 Full-Bleed Editorial Emblem Columns */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Emblem 01: THE HOUSE */}
          <div className="group relative p-8 sm:p-10 rounded-3xl bg-white border border-wishes-magenta/20 shadow-card hover:shadow-magenta transition-all duration-500 hover:-translate-y-2 flex flex-col justify-between overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-wishes-magenta/10 rounded-bl-full pointer-events-none transition-all duration-500 group-hover:scale-125" />
            <div className="relative z-10">
              <span className="text-[11px] font-mono font-black text-wishes-magenta tracking-widest uppercase block mb-3">
                EMBLEM 01 // FOUNDATION
              </span>
              <h3 className="text-3xl font-black text-wishes-brown font-display mb-4">
                THE HOUSE
              </h3>
              <p className="text-xs sm:text-sm text-wishes-brown/75 leading-relaxed font-sans mb-6">
                <strong>Nơi điều ước được nuôi dưỡng.</strong> Biểu trưng cho gian bếp ấm cúng, nền tảng bình yên, nơi giữ trọn những hương vị thân thương và mang lại cảm giác an yên mỗi khi trở về nhà.
              </p>
            </div>
            <div className="relative z-10 pt-4 border-t border-wishes-brown/10 flex items-center justify-between text-xs font-bold text-wishes-brown/60">
              <span>Comfort &amp; Stability</span>
              <span className="text-wishes-magenta font-black">Ref: House Box</span>
            </div>
          </div>

          {/* Emblem 02: THE STAR */}
          <div className="group relative p-8 sm:p-10 rounded-3xl bg-white border border-wishes-yellow-gold/30 shadow-card hover:shadow-yellow transition-all duration-500 hover:-translate-y-2 flex flex-col justify-between overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-wishes-yellow/30 rounded-bl-full pointer-events-none transition-all duration-500 group-hover:scale-125" />
            <div className="relative z-10">
              <span className="text-[11px] font-mono font-black text-[#B88E00] tracking-widest uppercase block mb-3">
                EMBLEM 02 // HOPE & SPARK
              </span>
              <h3 className="text-3xl font-black text-wishes-brown font-display mb-4">
                THE STAR
              </h3>
              <p className="text-xs sm:text-sm text-wishes-brown/75 leading-relaxed font-sans mb-6">
                <strong>Biểu tượng của những điều ta mong cầu.</strong> Tia sáng hy vọng thắp lên niềm vui, những cánh sao mềm mại vươn ra mang hơi ấm vị ngọt lan tỏa và gắn kết mọi tâm hồn bên nhau.
              </p>
            </div>
            <div className="relative z-10 pt-4 border-t border-wishes-brown/10 flex items-center justify-between text-xs font-bold text-wishes-brown/60">
              <span>Spark &amp; Connection</span>
              <span className="text-[#B88E00] font-black">Ref: Star Sprinkles</span>
            </div>
          </div>

          {/* Emblem 03: THE CAKE */}
          <div className="group relative p-8 sm:p-10 rounded-3xl bg-white border border-wishes-sky/40 shadow-card hover:shadow-sky transition-all duration-500 hover:-translate-y-2 flex flex-col justify-between overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-wishes-sky/15 rounded-bl-full pointer-events-none transition-all duration-500 group-hover:scale-125" />
            <div className="relative z-10">
              <span className="text-[11px] font-mono font-black text-wishes-sky tracking-widest uppercase block mb-3">
                EMBLEM 03 // CRAFT & TASTE
              </span>
              <h3 className="text-3xl font-black text-wishes-brown font-display mb-4">
                THE CAKE
              </h3>
              <p className="text-xs sm:text-sm text-wishes-brown/75 leading-relaxed font-sans mb-6">
                <strong>Cách Wishes biến điều ước thành vị ngọt.</strong> Bánh nướng thủ công với 100% bơ lạt nguyên chất, công thức kem bơ ít ngọt tinh tế — nâng niu vị giác và tôn vinh tính thẩm mỹ.
              </p>
            </div>
            <div className="relative z-10 pt-4 border-t border-wishes-brown/10 flex items-center justify-between text-xs font-bold text-wishes-brown/60">
              <span>Sweetness &amp; Craft</span>
              <span className="text-wishes-sky font-black">Ref: Custom Cake</span>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
