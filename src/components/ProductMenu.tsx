"use client";
import React, { useState } from "react";
import { ShoppingBag, Star, Sparkles, Check, Heart } from "lucide-react";
import Link from "next/link";

interface Product {
  id: string;
  name: string;
  nameEn: string;
  category: "cake" | "pastry" | "gift";
  price: number;
  badge?: string;
  badgeColor?: string;
  desc: string;
  story: string;
  flavorNotes: string[];
  color: string;
  bgGradient: string;
}

const PRODUCTS: Product[] = [
  {
    id: "celebration-star",
    name: "Bánh Kem Ngôi Sao Điều Ước",
    nameEn: "Wishes Star Celebration Cake",
    category: "cake",
    price: 520000,
    badge: "Bestseller",
    badgeColor: "#ED3995",
    desc: "Cốt bánh sponge mềm mịn xen kẽ lớp kem bơ tươi dâu tây và phủ men gương mượt mà, đính ngôi sao hoàng kim phát sáng.",
    story: "Biến khoảnh khắc sinh nhật thành điều ước thiêng liêng nhất.",
    flavorNotes: ["Dâu tây Đà Lạt", "Kem bơ Pháp", "Vani Madagascar"],
    color: "#ED3995",
    bgGradient: "linear-gradient(135deg, #FFE4F2 0%, #FFF0F8 100%)",
  },
  {
    id: "cinnamon-roll",
    name: "Cuộn Quế Men Phô Mai Chảy",
    nameEn: "Glazed Cinnamon Roll",
    category: "pastry",
    price: 68000,
    badge: "Mới Ra Lò",
    badgeColor: "#FFA530",
    desc: "Bột ngàn lớp cuộn quế thơm nồng ấm áp, phủ ngập sốt kem phô mai béo ngậy chảy tràn khi vừa ra khỏi lò.",
    story: "Ấm áp như cái ôm ngọt ngào ngày mưa.",
    flavorNotes: ["Quế Ceylon", "Kem phô mai Anchor", "Đường mía nâu"],
    color: "#FFA530",
    bgGradient: "linear-gradient(135deg, #FFF1E0 0%, #FFF8F0 100%)",
  },
  {
    id: "artisan-cookie",
    name: "Bánh Quy Bơ Hoàng Gia",
    nameEn: "Artisan House Butter Cookie",
    category: "pastry",
    price: 45000,
    badge: "Signature",
    badgeColor: "#CBDB2C",
    desc: "Bánh quy tạo hình ngôi nhà Wishes giòn tan rụm, thơm lừng bơ Pháp cao cấp và rắc muối biển flakes.",
    story: "Món quà tinh nghịch cho những buổi trà chiều.",
    flavorNotes: ["Bơ Elle & Vire", "Muối biển Maldon", "Bột hạnh nhân"],
    color: "#8FA312",
    bgGradient: "linear-gradient(135deg, #F4F8D5 0%, #FCFDF5 100%)",
  },
  {
    id: "brulee-tart",
    name: "Tart Trứng Nướng Brûlée",
    nameEn: "Caramelized Egg Tart",
    category: "pastry",
    price: 55000,
    badge: "Yêu Thích",
    badgeColor: "#FAF076",
    desc: "Vỏ tart ngàn lớp giòn rụm ôm trọn nhân trứng sữa béo ngậy, mặt trên khò caramel cháy xém thơm lừng.",
    story: "Vị ngọt thanh dịu tan ngay đầu lưỡi.",
    flavorNotes: ["Trứng gà thảo mộc", "Sữa tươi hữu cơ", "Caramel giòn"],
    color: "#B88E00",
    bgGradient: "linear-gradient(135deg, #FFFCE0 0%, #FFFEF5 100%)",
  },
  {
    id: "butter-croissant",
    name: "Croissant Ngàn Lớp Truyền Thống",
    nameEn: "Pure Butter Croissant",
    category: "pastry",
    price: 62000,
    desc: "Cấu trúc tổ ong hoàn mỹ với 1000 lớp bơ cán thủ công. Vỏ ngoài giòn tan, ruột trong xốp mềm thơm phức.",
    story: "Bữa sáng Parisian sang trọng ngay tại nhà bạn.",
    flavorNotes: ["100% Bơ lạt Pháp", "Men tự nhiên 48h"],
    color: "#5ECAE7",
    bgGradient: "linear-gradient(135deg, #E6F7FC 0%, #F5FBFE 100%)",
  },
  {
    id: "house-gift-box",
    name: "Hộp Quà Ngôi Nhà Kỷ Niệm (Set 4 Món)",
    nameEn: "Wishes House Box Signature Set",
    category: "gift",
    price: 260000,
    badge: "Quà Tặng VIP",
    badgeColor: "#ED3995",
    desc: "Hộp bánh tạo hình Ngôi Nhà độc quyền Wishes chứa 4 vị pastry đặc trưng, thắt nơ ruy-băng lụa thủ công.",
    story: "A Little House For Your Little Wish.",
    flavorNotes: ["Đủ 4 vị bánh", "Hộp quà 3D cao cấp", "Thiệp chúc viết tay"],
    color: "#ED3995",
    bgGradient: "linear-gradient(135deg, #FFEAF5 0%, #FFF5FA 100%)",
  },
];

export default function ProductMenu() {
  const [activeTab, setActiveTab] = useState<"all" | "cake" | "pastry" | "gift">("all");
  const [cartItems, setCartItems] = useState<{ [id: string]: number }>({});
  const [lastAdded, setLastAdded] = useState<string | null>(null);

  const filtered = activeTab === "all" ? PRODUCTS : PRODUCTS.filter((p) => p.category === activeTab);

  const handleAddToCart = (id: string, name: string) => {
    setCartItems((prev) => ({ ...prev, [id]: (prev[id] || 0) + 1 }));
    setLastAdded(name);
    setTimeout(() => setLastAdded(null), 2400);
  };

  const totalCount = Object.values(cartItems).reduce((a, b) => a + b, 0);

  return (
    <section id="menu" className="relative py-24 px-4 sm:px-6 lg:px-8 bg-wishes-cream overflow-hidden">
      {/* Toast Notification */}
      {lastAdded && (
        <div className="fixed bottom-6 right-6 z-50 px-5 py-3 rounded-full bg-wishes-magenta text-white text-xs font-bold shadow-magenta flex items-center gap-2 animate-bounceSoft">
          <Check className="w-4 h-4 text-wishes-yellow" />
          <span>Đã thêm &ldquo;{lastAdded}&rdquo; vào giỏ hàng!</span>
        </div>
      )}

      {/* Background Decor Shapes */}
      <div className="absolute top-12 left-8 w-64 h-64 rounded-full bg-wishes-magenta/5 blur-3xl pointer-events-none" />
      <div className="absolute bottom-12 right-8 w-72 h-72 rounded-full bg-wishes-sky/10 blur-3xl pointer-events-none" />

      <div className="max-w-7xl mx-auto relative z-10">
        {/* Section Header */}
        <div className="text-center max-w-2xl mx-auto mb-12">
          <div className="inline-flex items-center gap-2 mb-3 px-4 py-1.5 rounded-full bg-wishes-magenta/10 border border-wishes-magenta/20 text-wishes-magenta text-[11px] font-black uppercase tracking-wider">
            <Sparkles className="w-3.5 h-3.5 text-wishes-magenta" />
            <span>Thực Đơn Nghệ Thuật • Chapter 03</span>
            <Sparkles className="w-3.5 h-3.5 text-wishes-magenta" />
          </div>
          <h2 className="text-3xl sm:text-4xl md:text-5xl font-black text-wishes-brown font-display tracking-tight">
            Take A Bite, Taste The Magic
          </h2>
          <p className="mt-3 text-sm sm:text-base text-wishes-brown/70 leading-relaxed font-sans">
            Mỗi chiếc bánh tại WISHES được nướng tươi mỗi ngày từ bơ Pháp thượng hạng và nguyên liệu thuần khiết — nơi điều ước của bạn hóa thành vị ngọt tinh tế.
          </p>
        </div>

        {/* Category Filter Tabs & Cart Summary Bar */}
        <div className="flex flex-wrap items-center justify-between gap-4 mb-10 pb-4 border-b border-wishes-brown/10">
          <div className="flex items-center gap-2">
            {[
              { key: "all", label: "Tất Cả Bánh" },
              { key: "cake", label: "Bánh Sinh Nhật" },
              { key: "pastry", label: "Pastry Nướng" },
              { key: "gift", label: "Hộp Quà Ngôi Nhà" },
            ].map((tab) => (
              <button
                key={tab.key}
                onClick={() => setActiveTab(tab.key as any)}
                className={`px-4 py-2 rounded-full text-xs font-bold transition-all duration-200 ${
                  activeTab === tab.key
                    ? "bg-wishes-magenta text-white shadow-magenta scale-105"
                    : "bg-white/80 text-wishes-brown/70 hover:bg-white hover:text-wishes-magenta"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Cart Indicator */}
          <div className="flex items-center gap-3">
            <span className="text-xs font-bold text-wishes-brown/80 hidden sm:inline">
              {totalCount > 0 ? `Đang chọn ${totalCount} món` : "Giỏ hàng rỗng"}
            </span>
            <div className="relative p-2.5 rounded-full bg-white border border-wishes-magenta/20 shadow-sm text-wishes-magenta">
              <ShoppingBag className="w-4 h-4" />
              {totalCount > 0 && (
                <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-wishes-magenta text-white text-[10px] font-black flex items-center justify-center">
                  {totalCount}
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Products Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-7">
          {filtered.map((product) => (
            <div
              key={product.id}
              className="product-card flex flex-col justify-between border border-white/90 hover:border-wishes-magenta/30 group"
            >
              {/* Product Visual Area */}
              <div
                className="relative h-56 p-6 flex flex-col justify-between rounded-t-3xl overflow-hidden transition-all duration-300"
                style={{ background: product.bgGradient }}
              >
                {/* Badge & Favorite */}
                <div className="flex items-center justify-between z-10">
                  {product.badge ? (
                    <span
                      className="px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-wider text-white shadow-sm"
                      style={{ background: product.badgeColor || product.color }}
                    >
                      {product.badge}
                    </span>
                  ) : <div />}
                  <button
                    className="p-2 rounded-full bg-white/80 hover:bg-white text-wishes-brown/50 hover:text-wishes-magenta transition-colors"
                    aria-label="Yêu thích"
                  >
                    <Heart className="w-3.5 h-3.5" />
                  </button>
                </div>

                {/* Whimsical Graphic Centerpiece */}
                <div className="my-auto text-center z-10 transition-transform duration-300 group-hover:scale-105">
                  <div className="w-20 h-20 mx-auto rounded-2xl bg-white/90 shadow-md flex items-center justify-center border border-white">
                    <Star className="w-10 h-10" style={{ color: product.color }} />
                  </div>
                  <span className="mt-3 block text-xs font-semibold uppercase tracking-wider opacity-60 text-wishes-brown">
                    {product.nameEn}
                  </span>
                </div>

                {/* Gingham Tablecloth Bottom Accent */}
                <div className="absolute bottom-0 left-0 right-0 h-2 awning-stripes opacity-40" />
              </div>

              {/* Product Info & Purchase Action */}
              <div className="p-6 bg-white rounded-b-3xl flex-1 flex flex-col justify-between">
                <div>
                  <h3 className="text-lg font-black text-wishes-brown group-hover:text-wishes-magenta transition-colors font-display">
                    {product.name}
                  </h3>
                  <p className="mt-1.5 text-xs text-wishes-brown/70 leading-relaxed font-sans line-clamp-2">
                    {product.desc}
                  </p>

                  {/* Flavor Tags */}
                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {product.flavorNotes.map((note, i) => (
                      <span
                        key={i}
                        className="px-2 py-0.5 rounded-md bg-wishes-cream text-[10px] font-bold text-wishes-brown/65"
                      >
                        {note}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Price & Add to Cart Button */}
                <div className="mt-6 pt-4 border-t border-wishes-brown/10 flex items-center justify-between">
                  <div>
                    <span className="text-[10px] text-wishes-brown/50 block font-bold uppercase">Giá niêm yết</span>
                    <span className="text-lg font-black text-wishes-brown font-display">
                      {product.price.toLocaleString("vi-VN")}₫
                    </span>
                  </div>

                  <button
                    onClick={() => handleAddToCart(product.id, product.name)}
                    className="px-4 py-2.5 rounded-full candy-btn text-xs font-bold flex items-center gap-1.5 shadow-magenta active:scale-95"
                  >
                    <ShoppingBag className="w-3.5 h-3.5" />
                    <span>Chọn Mua</span>
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Custom Order Callout */}
        <div className="mt-16 p-8 rounded-3xl bg-gradient-to-r from-wishes-magenta/10 via-wishes-sky/15 to-wishes-yellow/20 border border-wishes-magenta/20 flex flex-col sm:flex-row items-center justify-between gap-6">
          <div className="text-center sm:text-left">
            <h4 className="text-xl font-black text-wishes-brown font-display">
              Bạn Cần Chiếc Bánh Riêng Cho Điều Ước Của Mình?
            </h4>
            <p className="mt-1 text-xs sm:text-sm text-wishes-brown/70 max-w-xl">
              Tự tay thiết kế từng tầng bánh, chọn vị kem bơ và trang trí nến hoàng kim trong Phòng Thí Nghiệm Bánh 3D tương tác.
            </p>
          </div>
          <Link
            href="/cake-lab"
            className="px-6 py-3.5 rounded-full candy-btn text-xs font-black shrink-0 shadow-magenta"
          >
            Vào Phòng Thí Nghiệm 3D Ngay →
          </Link>
        </div>
      </div>
    </section>
  );
}
