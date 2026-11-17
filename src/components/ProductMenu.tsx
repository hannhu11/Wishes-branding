"use client";
import React, { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { ShoppingBag, Star, Check, Heart, ArrowRight, Eye } from "lucide-react";
import { useCart } from "@/context/CartContext";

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
  imageSrc: string;
  color: string;
  bgGradient: string;
  hasCustomizer?: boolean;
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
    desc: "Cốt bánh sponge 3 tầng mềm mịn xen kẽ lớp kem bơ tươi dâu rừng Pháp, đính quả anh đào ruby và nơ xanh pastel.",
    story: "Biến khoảnh khắc sinh nhật thành điều ước thiêng liêng nhất.",
    flavorNotes: ["Dâu tây Đà Lạt", "Kem bơ Échiré", "Vani Bourbon"],
    imageSrc: "/assets/pastries/hero-signature-cake.png",
    color: "#ED3995",
    bgGradient: "linear-gradient(135deg, #FFE4F2 0%, #FFF0F8 100%)",
    hasCustomizer: true,
  },
  {
    id: "cinnamon-roll",
    name: "Cuộn Quế Men Phô Mai Chảy",
    nameEn: "Glazed Cinnamon Roll",
    category: "pastry",
    price: 68000,
    badge: "Mới Ra Lò",
    badgeColor: "#FFA530",
    desc: "Bột ngàn lớp cuộn quế Ceylon thơm nồng ấm áp, phủ ngập sốt kem phô mai béo ngậy chảy tràn khi vừa ra khỏi lò.",
    story: "Ấm áp như cái ôm ngọt ngào ngày mưa.",
    flavorNotes: ["Quế Ceylon", "Kem phô mai Anchor", "Đường mía nâu"],
    imageSrc: "/assets/pastries/cinnamon-roll-clean.png",
    color: "#FFA530",
    bgGradient: "linear-gradient(135deg, #FFF1E0 0%, #FFF8F0 100%)",
  },
  {
    id: "artisan-cookie",
    name: "Bánh Quy Bơ Gấu Wishes",
    nameEn: "Artisan Bear Butter Cookie",
    category: "pastry",
    price: 45000,
    badge: "Signature",
    badgeColor: "#CBDB2C",
    desc: "Bánh quy gấu nhỏ thủ công giòn tan rụm nướng từ bơ Pháp Échiré, điểm xuyết hạt kẹo sao đường ngọt ngào.",
    story: "Món quà tinh nghịch cho những buổi trà chiều.",
    flavorNotes: ["Bơ Pháp Échiré", "Bột hạnh nhân", "Vani tự nhiên"],
    imageSrc: "/assets/pastries/bear-cookie-clean.png",
    color: "#8FA312",
    bgGradient: "linear-gradient(135deg, #F4F8D5 0%, #FCFDF5 100%)",
  },
  {
    id: "brulee-tart",
    name: "Tart Trứng Nướng Phô Mai Vàng",
    nameEn: "Caramelized Custard Egg Tart",
    category: "pastry",
    price: 55000,
    badge: "Yêu Thích",
    badgeColor: "#FAF076",
    desc: "Vỏ tart ngàn lớp giòn xốp ôm trọn lớp nhân trứng sữa kem béo ngậy, mặt trên khò caramel cháy xém thơm lừng.",
    story: "Vị ngọt thanh dịu tan ngay đầu lưỡi.",
    flavorNotes: ["Trứng gà hữu cơ", "Sữa tươi béo", "Caramel giòn"],
    imageSrc: "/assets/pastries/egg-tart-clean.png",
    color: "#B88E00",
    bgGradient: "linear-gradient(135deg, #FFFCE0 0%, #FFFEF5 100%)",
  },
  {
    id: "butter-croissant",
    name: "Croissant Xoắn Pastel Đa Sắc",
    nameEn: "Pastel Swirl Butter Croissant",
    category: "pastry",
    price: 65000,
    badge: "Haute Craft",
    badgeColor: "#5ECAE7",
    desc: "Cấu trúc tổ ong alvéolage hoàn mỹ với hàng ngàn lớp bơ cán thủ công xen kẽ vân màu pastel ngọt ngào.",
    story: "Bữa sáng Parisian sang trọng đầy chất thơ.",
    flavorNotes: ["100% Bơ Pháp", "Men tự nhiên 48h", "Màu thực vật"],
    imageSrc: "/assets/pastries/pastel-croissant-clean.png",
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
    imageSrc: "/assets/pastries/house-gift-box.png",
    color: "#ED3995",
    bgGradient: "linear-gradient(135deg, #FFEAF5 0%, #FFF5FA 100%)",
    hasCustomizer: true,
  },
];

export default function ProductMenu() {
  const [activeTab, setActiveTab] = useState<"all" | "cake" | "pastry" | "gift">("all");
  const { addItem, openCart, totalCount } = useCart();
  const [lastAdded, setLastAdded] = useState<string | null>(null);
  const [cardTilt, setCardTilt] = useState<{ [id: string]: { x: number; y: number } }>({});

  const filtered = activeTab === "all" ? PRODUCTS : PRODUCTS.filter((p) => p.category === activeTab);

  const handleAddToCart = (product: Product) => {
    addItem({
      id: product.id,
      name: product.name,
      nameEn: product.nameEn,
      category: product.category,
      price: product.price,
      imageSrc: product.imageSrc,
      flavorNotes: product.flavorNotes,
    });
    setLastAdded(product.name);
    setTimeout(() => setLastAdded(null), 2500);
  };

  const handleCardMouseMove = (id: string, e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width - 0.5) * 14;
    const y = ((e.clientY - rect.top) / rect.height - 0.5) * -14;
    setCardTilt((prev) => ({ ...prev, [id]: { x, y } }));
  };

  const handleCardMouseLeave = (id: string) => {
    setCardTilt((prev) => ({ ...prev, [id]: { x: 0, y: 0 } }));
  };

  return (
    <section id="menu" className="relative py-24 px-4 sm:px-6 lg:px-12 bg-wishes-cream overflow-hidden">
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
            <Star className="w-3.5 h-3.5 text-wishes-magenta fill-wishes-magenta" />
            <span>Thực Đơn Nghệ Thuật • Chapter 03</span>
            <Star className="w-3.5 h-3.5 text-wishes-magenta fill-wishes-magenta" />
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

          {/* Interactive Cart Indicator Button (Opens Cart & Order Form) */}
          <button
            onClick={openCart}
            type="button"
            className="flex items-center gap-3 px-4 py-2 rounded-full bg-white border border-wishes-magenta/25 shadow-sm hover:shadow-magenta hover:border-wishes-magenta transition-all group cursor-pointer hover:scale-105 active:scale-95"
            aria-label="Mở giỏ hàng và đặt bánh"
          >
            <span className="text-xs font-bold text-wishes-brown group-hover:text-wishes-magenta transition-colors">
              {totalCount > 0 ? `Đang chọn ${totalCount} món` : "Giỏ hàng rỗng"}
            </span>
            <div className="relative p-2 rounded-full bg-wishes-magenta/10 group-hover:bg-wishes-magenta text-wishes-magenta group-hover:text-white transition-colors">
              <ShoppingBag className="w-4 h-4" />
              {totalCount > 0 && (
                <span className="absolute -top-1 -right-1 w-4 h-4 rounded-full bg-wishes-magenta text-white text-[10px] font-black flex items-center justify-center shadow-sm">
                  {totalCount}
                </span>
              )}
            </div>
          </button>
        </div>

        {/* Products Grid with 3D Perspective Hover Tilt */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
          {filtered.map((product) => {
            const tilt = cardTilt[product.id] || { x: 0, y: 0 };
            return (
              <div
                key={product.id}
                onMouseMove={(e) => handleCardMouseMove(product.id, e)}
                onMouseLeave={() => handleCardMouseLeave(product.id)}
                style={{ perspective: "1000px" }}
                className="group"
              >
                <div
                  className="rounded-3xl bg-white border border-wishes-magenta/15 shadow-card hover:shadow-floating transition-all duration-300 flex flex-col justify-between overflow-hidden h-full"
                  style={{
                    transform: `rotateX(${tilt.y}deg) rotateY(${tilt.x}deg) scale3d(${
                      tilt.x !== 0 ? 1.02 : 1
                    }, ${tilt.x !== 0 ? 1.02 : 1}, 1)`,
                    transformStyle: "preserve-3d",
                  }}
                >
                  {/* Product Visual Stage with Authentic Pastry PNG */}
                  <div
                    className="relative h-64 p-6 flex flex-col justify-between overflow-hidden"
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

                    {/* Authentic Pastry Graphic with 3D Float */}
                    <div className="my-auto relative w-full h-40 flex items-center justify-center z-10 transition-transform duration-500 group-hover:scale-110">
                      <Image
                        src={product.imageSrc}
                        alt={product.name}
                        fill
                        className="object-contain drop-shadow-xl"
                      />
                    </div>

                    {/* Subtitle en */}
                    <div className="z-10 text-center">
                      <span className="text-[11px] font-bold uppercase tracking-wider opacity-60 text-wishes-brown">
                        {product.nameEn}
                      </span>
                    </div>

                    {/* Awning stripes accent */}
                    <div className="absolute bottom-0 left-0 right-0 h-1.5 awning-stripes opacity-40" />
                  </div>

                  {/* Product Info & Actions */}
                  <div className="p-6 bg-white flex-1 flex flex-col justify-between">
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

                    {/* Price & Add to Cart / 3D Customizer Actions */}
                    <div className="mt-6 pt-4 border-t border-wishes-brown/10 space-y-3">
                      <div className="flex items-center justify-between">
                        <div>
                          <span className="text-[10px] text-wishes-brown/50 block font-bold uppercase">
                            Giá niêm yết
                          </span>
                          <span className="text-base font-black text-wishes-brown font-display">
                            {product.price.toLocaleString("vi-VN")} ₫
                          </span>
                        </div>
                        <button
                          onClick={() => handleAddToCart(product)}
                          className="px-4 py-2 rounded-full bg-wishes-magenta text-white text-xs font-bold shadow-magenta hover:bg-[#d62880] transition-all hover:scale-105 active:scale-95 flex items-center gap-1.5"
                        >
                          <ShoppingBag className="w-3.5 h-3.5" />
                          <span>Thêm Vào Giỏ</span>
                        </button>
                      </div>

                      {/* Quick 3D Experience Link if applicable */}
                      {product.hasCustomizer && (
                        <div className="pt-2 border-t border-dashed border-wishes-brown/10 flex items-center justify-between text-[11px] font-bold">
                          <span className="text-wishes-magenta flex items-center gap-1">
                            <Eye className="w-3 h-3" />
                            Hỗ trợ phối cảnh 3D
                          </span>
                          <Link
                            href={product.category === "cake" ? "/cake-lab" : "/packaging"}
                            className="text-wishes-brown hover:text-wishes-magenta transition-colors flex items-center gap-0.5 font-bold"
                          >
                            <span>Mở phòng 3D</span>
                            <ArrowRight className="w-3 h-3" />
                          </Link>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
