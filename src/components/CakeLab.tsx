"use client";
import React, { useState } from "react";
import { ChevronDown, Minus, Plus, ShoppingBag } from "lucide-react";
import { useCart } from "@/context/CartContext";
import { useLanguage } from "@/context/LanguageContext";

type PurposeOption = "self" | "gift";

interface CustomCakeModel {
  id: string;
  title: string;
  price: number;
  imageSrc: string;
  descVi: string;
  descEn: string;
}

interface GallerySlide {
  id: string;
  cakeId: string;
  imageSrc: string;
  labelVi: string;
  labelEn: string;
}

const CUSTOM_CAKES: CustomCakeModel[] = [
  {
    id: "banoffee-tux-cat-10cm",
    title: "Banoffee tux cat | ø10cm",
    price: 280000,
    imageSrc: "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
    descVi:
      "Bánh Banoffee với lớp đế bánh giòn thơm bơ, caramel chuối ngọt đậm, kết hợp cùng kem tươi béo mịn và chút cacao đắng nhẹ. Sự hòa quyện giữa vị ngọt sâu của caramel, hương chuối chín tự nhiên và độ béo mềm của kem tạo nên tổng thể hài hòa - vừa ngọt ngào, vừa đậm đà, mang đến cảm giác ấm áp và đầy cuốn hút.",
    descEn:
      "Banoffee cake with a crisp buttery biscuit crust, rich banana caramel, silky whipped fresh cream, and a hint of bittersweet cocoa. Deep caramel sweetness, natural ripe banana aroma, and creamy softness come together in a warm, irresistible harmony.",
  },
  {
    id: "mewi-cheesecake-12cm",
    title: "Mewi Cheesecake | ø12cm",
    price: 300000,
    imageSrc: "/assets/catalogue/mewi-cheesecake-12cm.jpg",
    descVi:
      "Cheesecake với lớp kem phô mai mềm mịn, béo ngậy trên nền đế bánh quy bơ giòn thơm. Vị chua thanh nhẹ đặc trưng của cream cheese kết hợp cùng độ ngọt dịu và hương bơ thơm béo, tạo nên sự cân bằng tinh tế - mang đến trải nghiệm vừa cổ điển, vừa hấp dẫn trong từng miếng bánh. Ít đường, không hương liệu nhân tạo.",
    descEn:
      "Cheesecake with a velvety, rich cream cheese layer set on a fragrant crisp butter-biscuit base. Cream cheese's subtle bright tang blends with gentle sweetness and buttery warmth for a refined, timeless bite. Low sugar, no artificial flavoring.",
  },
  {
    id: "melon-cheesecake-18cm",
    title: "Melon Cheesecake | ø18cm",
    price: 450000,
    imageSrc: "/assets/catalogue/melon-cheesecake-18cm.jpg",
    descVi:
      "Melon Cheesecake soda với lớp kem phô mai béo mịn, kết hợp cùng hương dưa lưới ngọt thanh và soda tươi mát. Sự hòa quyện giữa vị béo nhẹ, ngọt dịu và chút chua thanh tạo nên trải nghiệm hương vị độc đáo - gợi nhớ đến những ly melon soda cổ điển của Nhật Bản, nhưng được tái hiện trong một phiên bản bánh kem đầy sáng tạo. Ít đường, không hương liệu nhân tạo.",
    descEn:
      "Melon Cheesecake Soda marries smooth whipped cheese cream with crisp sweet cantaloupe melon and refreshing soda notes. Light creaminess, gentle sweetness, and bright acidity evoke classic Japanese melon soda inside an imaginative celebration cake. Low sugar, no artificial flavoring.",
  },
  {
    id: "signature-banoffee-20cm",
    title: "Signature Banoffee | ø20cm",
    price: 400000,
    imageSrc: "/assets/catalogue/signature-banoffee-20cm.jpg",
    descVi:
      "Bánh Banoffee với lớp đế bánh giòn thơm bơ, caramel chuối ngọt đậm, kết hợp cùng kem tươi béo mịn và chút cacao đắng nhẹ. Sự hòa quyện giữa vị ngọt sâu của caramel, hương chuối chín tự nhiên và độ béo mềm của kem tạo nên tổng thể hài hòa - vừa ngọt ngào, vừa đậm đà, mang đến cảm giác ấm áp và đầy cuốn hút.",
    descEn:
      "Signature Banoffee cake layered with a crisp butter-biscuit crust, deeply caramelized banana, whipped fresh cream, and delicate bitter cocoa—delivering balanced sweetness and warm celebratory richness in every slice.",
  },
];

const GALLERY_SLIDES: GallerySlide[] = [
  {
    id: "slide-tux-cat",
    cakeId: "banoffee-tux-cat-10cm",
    imageSrc: "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
    labelVi: "Banoffee tux cat | ø10cm",
    labelEn: "Banoffee tux cat | ø10cm",
  },
  {
    id: "slide-mewi",
    cakeId: "mewi-cheesecake-12cm",
    imageSrc: "/assets/catalogue/mewi-cheesecake-12cm.jpg",
    labelVi: "Mewi Cheesecake | ø12cm",
    labelEn: "Mewi Cheesecake | ø12cm",
  },
  {
    id: "slide-melon",
    cakeId: "melon-cheesecake-18cm",
    imageSrc: "/assets/catalogue/melon-cheesecake-18cm.jpg",
    labelVi: "Melon Cheesecake | ø18cm",
    labelEn: "Melon Cheesecake | ø18cm",
  },
  {
    id: "slide-banoffee-front",
    cakeId: "signature-banoffee-20cm",
    imageSrc: "/assets/catalogue/signature-banoffee-20cm.jpg",
    labelVi: "Signature Banoffee | ø20cm (Mặt trước)",
    labelEn: "Signature Banoffee | ø20cm (Front view)",
  },
  {
    id: "slide-banoffee-ribbon",
    cakeId: "signature-banoffee-20cm",
    imageSrc: "/assets/catalogue/signature-banoffee-20cm-ribbon.jpg",
    labelVi: "Signature Banoffee | ø20cm (Góc nơ ruy-băng)",
    labelEn: "Signature Banoffee | ø20cm (Ribbon angle)",
  },
];

export default function CakeLab() {
  const { addItem, openCart } = useCart();
  const { lang } = useLanguage();

  const [activeSlideIndex, setActiveSlideIndex] = useState(0);
  const [qty, setQty] = useState(1);
  const [purpose, setPurpose] = useState<PurposeOption>("self");
  const [giftMessage, setGiftMessage] = useState("");

  const activeSlide = GALLERY_SLIDES[activeSlideIndex] || GALLERY_SLIDES[0];
  const selected =
    CUSTOM_CAKES.find((c) => c.id === activeSlide.cakeId) || CUSTOM_CAKES[0];

  const totalPrice = selected.price * qty;
  const formattedTotal = totalPrice.toLocaleString("vi-VN");
  const formattedUnit = selected.price.toLocaleString("vi-VN");

  const handleOrderNow = () => {
    const cleanGiftMessage = giftMessage.trim();
    const noteParts: string[] =
      purpose === "gift"
        ? [lang === "vi" ? "Để tặng" : "As a gift"]
        : [lang === "vi" ? "Mua cho bản thân" : "For myself"];

    if (purpose === "gift" && cleanGiftMessage) {
      noteParts.push(
        lang === "vi"
          ? `Lời chúc: "${cleanGiftMessage}"`
          : `Gift message: "${cleanGiftMessage}"`
      );
    }

    noteParts.push(
      lang === "vi" ? "Đặt bánh trước 2 ngày" : "Order 2 days in advance"
    );

    addItem(
      {
        id: selected.id,
        name: selected.title,
        nameEn: selected.title,
        category: "cake",
        price: selected.price,
        imageSrc: activeSlide.imageSrc,
      },
      qty,
      noteParts.join(" • ")
    );

    openCart();
  };

  return (
    <section
      id="custom-studio"
      aria-label={
        lang === "vi" ? "Đặt Bánh Theo Yêu Cầu WISH" : "Order Your Cake at WISH"
      }
      className="w-full max-w-[1260px] mx-auto px-4 sm:px-6 lg:px-10 py-6 sm:py-10"
    >
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-start">
        {/* LEFT COLUMN (~55%): Clean Uncluttered Cake Stage + 5 Square Gallery Thumbnails */}
        <div className="lg:col-span-7 space-y-3.5">
          <div className="w-full aspect-square bg-[#E8EAED] rounded-2xl border border-[#F3DCE7] overflow-hidden">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={activeSlide.imageSrc}
              alt={lang === "vi" ? activeSlide.labelVi : activeSlide.labelEn}
              className="w-full h-full object-cover object-center"
            />
          </div>

          <div
            role="group"
            aria-label={
              lang === "vi"
                ? "Chọn mẫu bánh và góc ảnh"
                : "Select cake model and angle"
            }
            className="grid grid-cols-5 gap-2.5 sm:gap-3"
          >
            {GALLERY_SLIDES.map((slide, index) => {
              const isActive = index === activeSlideIndex;
              const label = lang === "vi" ? slide.labelVi : slide.labelEn;
              return (
                <button
                  key={slide.id}
                  type="button"
                  onClick={() => setActiveSlideIndex(index)}
                  title={label}
                  aria-label={label}
                  aria-pressed={isActive}
                  className={`aspect-square rounded-xl bg-[#E8EAED] overflow-hidden border transition-all ${
                    isActive
                      ? "border-2 border-[#FF2E9B] ring-2 ring-[#FF2E9B]/20 opacity-100"
                      : "border-[#E8D5DF] hover:border-[#FE82DE] opacity-80 hover:opacity-100"
                  }`}
                >
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={slide.imageSrc}
                    alt={label}
                    className="w-full h-full object-cover object-center"
                  />
                </button>
              );
            })}
          </div>

          <p className="text-xs font-semibold text-[#6E5D53] text-center sm:text-left">
            {lang === "vi"
              ? `Đang chọn: ${activeSlide.labelVi}`
              : `Viewing: ${activeSlide.labelEn}`}
          </p>
        </div>

        {/* RIGHT COLUMN (~45%): Clean Boutique Product Detail Flow */}
        <div className="lg:col-span-5 space-y-5">
          {/* 1. Eyebrow + Cake Heading */}
          <div>
            <p className="font-display text-2xl sm:text-3xl text-[#FF2E9B] leading-tight">
              Order Your Cake
            </p>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-[#1E1B18] leading-tight mt-1">
              {selected.title}
            </h1>
            <p className="text-base sm:text-lg font-extrabold text-[#C81473] tabular-nums mt-1.5">
              {lang === "vi" ? `${formattedUnit} ₫` : `${formattedUnit} VND`}
            </p>
          </div>

          {/* 2. Quantity Stepper (- 1 +) */}
          <div className="flex items-center gap-3">
            <span className="text-xs font-extrabold uppercase tracking-wider text-[#4A3B32]">
              {lang === "vi" ? "Số lượng" : "Quantity"}
            </span>
            <div className="inline-flex items-center border border-[#E8D5DF] rounded-xl bg-white overflow-hidden">
              <button
                type="button"
                onClick={() => setQty((prev) => Math.max(1, prev - 1))}
                disabled={qty <= 1}
                aria-label={lang === "vi" ? "Giảm số lượng" : "Decrease quantity"}
                className="w-10 h-10 flex items-center justify-center text-[#1E1B18] hover:bg-[#FFF7FA] hover:text-[#FF2E9B] disabled:opacity-35 transition-colors"
              >
                <Minus className="w-4 h-4" />
              </button>
              <span
                aria-live="polite"
                className="w-11 text-center text-sm font-black text-[#1E1B18] tabular-nums select-none"
              >
                {qty}
              </span>
              <button
                type="button"
                onClick={() => setQty((prev) => Math.min(20, prev + 1))}
                aria-label={lang === "vi" ? "Tăng số lượng" : "Increase quantity"}
                className="w-10 h-10 flex items-center justify-center text-[#1E1B18] hover:bg-[#FFF7FA] hover:text-[#FF2E9B] transition-colors"
              >
                <Plus className="w-4 h-4" />
              </button>
            </div>
          </div>

          {/* 3. Purpose Dropdown & Optional Gift Message + Advance Notice Frame */}
          <div className="space-y-3.5">
            <div>
              <label
                htmlFor="cake-purpose-select"
                className="block text-xs font-extrabold uppercase tracking-wider text-[#1E1B18] mb-1.5"
              >
                {lang === "vi" ? "Bạn mua bánh này cho ai?" : "Who is this cake for?"}
                <span className="text-[#FF2E9B]">*</span>
              </label>
              <div className="relative">
                <select
                  id="cake-purpose-select"
                  value={purpose}
                  onChange={(e) => setPurpose(e.target.value as PurposeOption)}
                  className="w-full appearance-none px-4 py-3 pr-10 rounded-xl border border-[#E8D5DF] bg-white text-sm font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none cursor-pointer"
                >
                  <option value="self">
                    {lang === "vi" ? "Cho bản thân" : "For myself"}
                  </option>
                  <option value="gift">
                    {lang === "vi" ? "Để tặng" : "As a gift"}
                  </option>
                </select>
                <ChevronDown
                  aria-hidden="true"
                  className="w-4 h-4 text-[#6E5D53] absolute right-3.5 top-1/2 -translate-y-1/2 pointer-events-none"
                />
              </div>
            </div>

            {purpose === "gift" && (
              <div className="space-y-1.5 animate-fadeUp">
                <label
                  htmlFor="cake-gift-message"
                  className="block text-xs font-extrabold uppercase tracking-wider text-[#1E1B18]"
                >
                  {lang === "vi" ? "Ghi lời chúc" : "Gift Message"}
                </label>
                <textarea
                  id="cake-gift-message"
                  rows={2}
                  maxLength={120}
                  value={giftMessage}
                  onChange={(e) => setGiftMessage(e.target.value)}
                  placeholder={
                    lang === "vi"
                      ? "Viết lời chúc ngọt ngào gửi người nhận..."
                      : "Write a sweet wish for your recipient..."
                  }
                  className="w-full px-4 py-3 rounded-xl border border-[#E8D5DF] bg-white text-sm font-medium text-[#1E1B18] placeholder:text-[#6E5D53]/70 focus:border-[#FF2E9B] focus:outline-none resize-none"
                />
              </div>
            )}

            <div className="w-full px-4 py-3 rounded-xl bg-[#FFF7FA] border border-[#FE82DE] text-center">
              <p className="text-xs sm:text-[13px] font-black uppercase tracking-wider text-[#C81473] tabular-nums">
                {lang === "vi"
                  ? `ĐẶT BÁNH TRƯỚC 2 NGÀY • ${formattedTotal} ₫`
                  : `ORDER 2 DAYS IN ADVANCE • ${formattedTotal} VND`}
              </p>
            </div>
          </div>

          {/* 4. Full-Width Primary CTA Button */}
          <button
            type="button"
            onClick={handleOrderNow}
            className="w-full py-3.5 rounded-xl bg-[#D4167A] hover:bg-[#FF2E9B] text-white font-black uppercase tracking-wider shadow-pink transition-colors inline-flex items-center justify-center gap-2"
          >
            <ShoppingBag className="w-4 h-4 shrink-0" />
            <span>{lang === "vi" ? "ĐẶT NGAY" : "ORDER NOW"}</span>
          </button>

          {/* 5. Two Clean Native <details> Accordions (Zero heading tags inside <summary>) */}
          <div className="border-y border-[#F3DCE7] divide-y divide-[#F3DCE7]">
            <details open className="group py-3.5">
              <summary className="list-none flex items-center justify-between gap-3 cursor-pointer text-xs font-black uppercase tracking-[0.14em] text-[#1E1B18] hover:text-[#FF2E9B] [&::-webkit-details-marker]:hidden">
                <span>{lang === "vi" ? "MÔ TẢ" : "DESCRIPTION"}</span>
                <span
                  aria-hidden="true"
                  className="text-base font-black text-[#FF2E9B] leading-none transition-transform duration-200 group-open:rotate-45"
                >
                  +
                </span>
              </summary>
              <p className="pt-3 text-xs sm:text-[13px] text-[#4A3B32] leading-relaxed">
                {lang === "vi" ? selected.descVi : selected.descEn}
              </p>
            </details>

            <details className="group py-3.5">
              <summary className="list-none flex items-center justify-between gap-3 cursor-pointer text-xs font-black uppercase tracking-[0.14em] text-[#1E1B18] hover:text-[#FF2E9B] [&::-webkit-details-marker]:hidden">
                <span>{lang === "vi" ? "ĐIỂM ĐẶC BIỆT" : "SPECIAL HIGHLIGHTS"}</span>
                <span
                  aria-hidden="true"
                  className="text-base font-black text-[#FF2E9B] leading-none transition-transform duration-200 group-open:rotate-45"
                >
                  +
                </span>
              </summary>
              <p className="pt-3 text-xs sm:text-[13px] text-[#4A3B32] leading-relaxed">
                {lang === "vi"
                  ? "Bánh kem thủ công nướng mới mỗi ngày tại gian bếp WISH, ít đường, không phẩm màu hóa học và không hương liệu nhân tạo. Vui lòng đặt trước ít nhất 2 ngày để WISH chuẩn bị chỉn chu nhất. Giao nội thành bán kính 12km từ WISH Gò Vấp (dưới 10km: 30.000đ | 10–12km: 50.000đ)."
                  : "Handcrafted fresh daily in the WISH kitchen—low sugar, zero artificial colors, and zero artificial flavorings. Please order at least 2 days in advance so WISH can prepare every detail cleanly. Local delivery within a 12km radius from WISH Go Vap (under 10km: 30,000 VND | 10–12km: 50,000 VND)."}
              </p>
            </details>
          </div>
        </div>
      </div>
    </section>
  );
}
