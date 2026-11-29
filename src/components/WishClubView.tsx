"use client";
import React, { useState, useEffect } from "react";
import Link from "next/link";
import { ArrowRight, Check, Gift, Sparkles, Star, Ticket, Copy } from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { BRAND_CONTACT } from "@/data/wishesData";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";
import { WishesStarIcon } from "@/components/icons/WishesIcons";

interface SavedMemberCard {
  name: string;
  phone: string;
  email: string;
  birthMonth: string;
  favoriteBake: string;
  memberCode: string;
  joinedDate: string;
  stars: number;
}

const CLUB_STORAGE_KEY = "wish_club_member_v1";

const TIERS = [
  {
    id: "little-star",
    name: "Little Star",
    nameVi: "Hạng Khởi Đầu",
    pointsVi: "0 – 99 ★",
    pointsEn: "0 – 99 ★",
    bgClass: "bg-[#FFF7FA]",
    borderClass: "border-[#FE82DE]",
    headerBg: "bg-white",
    accentColor: "text-[#C81473]",
    badgeText: "NEW MEMBER",
    perksVi: [
      "Giảm ngay 5% cho đơn đặt bánh đầu tiên",
      "Tích lũy 1 ★ cho mỗi 10.000đ mua bánh tại web & cửa hàng",
      "Tặng kèm thiệp WISH & bộ nến ngôi sao mọi đơn bánh kem",
    ],
    perksEn: [
      "Instant 5% welcome discount on your very first WISH order",
      "Earn 1 ★ for every 10,000 VND spent online or in-store",
      "Complimentary wish card & pastel star candles on all celebration cakes",
    ],
  },
  {
    id: "sweet-dreamer",
    name: "Sweet Dreamer",
    nameVi: "Hạng Mộng Mơ",
    pointsVi: "100 – 299 ★",
    pointsEn: "100 – 299 ★",
    bgClass: "bg-[#ECFDFF]",
    borderClass: "border-[#5ECAE7]",
    headerBg: "bg-white",
    accentColor: "text-[#007A8C]",
    badgeText: "POPULAR",
    perksVi: [
      "Giảm 8% mọi đơn bánh nướng & bánh kem quanh năm",
      "Ưu đãi 15% cho bánh sinh nhật ø18cm – ø20cm trong tháng sinh nhật",
      "Freeship nội thành TP.HCM cho đơn từ 150.000đ",
      "Ưu tiên đặt trước bộ sưu tập bánh mùa lễ hội",
    ],
    perksEn: [
      "8% off daily bakes & signature cakes all year round",
      "15% birthday treat discount on ø18cm – ø20cm celebration cakes",
      "Free inner-city Ho Chi Minh shipping from 150,000 VND",
      "Early access reservations for seasonal limited editions",
    ],
  },
  {
    id: "wish-keeper",
    name: "Wish Keeper",
    nameVi: "Hạng Tri Kỷ VIP",
    pointsVi: "300+ ★",
    pointsEn: "300+ ★",
    bgClass: "bg-white",
    borderClass: "border-[#FF2E9B]",
    headerBg: "bg-[#D4167A]",
    accentColor: "text-[#FF2E9B]",
    badgeText: "VIP TIER",
    isVip: true,
    perksVi: [
      "Giảm 12% trọn năm cho tất cả sản phẩm & đơn đặt bánh Custom",
      "Tặng miễn phí 01 bánh Banoffee Tux Cat / ø10cm dịp sinh nhật",
      "Miễn phí giao hàng nội thành cho mọi đơn không giới hạn giá trị",
      "Ưu tiên giữ bánh trong ngày & làm bánh theo lịch hẹn gấp",
    ],
    perksEn: [
      "Flat 12% year-round VIP savings on all menu & custom orders",
      "Free signature ø10cm Banoffee Tux Cat cake on your birthday month",
      "Complimentary inner-city delivery with zero minimum spend",
      "Priority kitchen slot allocation & same-day hold service",
    ],
  },
];

const FAVORITE_BAKE_OPTIONS = [
  "Melon Cheesecake | ø18cm",
  "Signature Banoffee | ø20cm",
  "Banoffee Tux Cat | ø10cm",
  "Mewi Cheesecake | ø12cm",
  "Cinnamon Roll",
  "Tart",
  "Wishes Cookie",
];

const FAQS = [
  {
    qVi: "Làm sao để tích Ngôi Sao khi đặt bánh trực tuyến tại wishesvn.store?",
    aVi: "Bạn chỉ cần sử dụng cùng Số điện thoại đã đăng ký Wish Club khi gửi đơn trong Giỏ Bánh. Cửa hàng sẽ cộng 1 ★ cho mỗi 10.000đ giá trị đơn hàng ngay khi giao bánh thành công.",
    qEn: "How do I collect Stars when ordering online at wishesvn.store?",
    aEn: "Simply enter the same phone number registered to your Wish Club card during checkout. Our kitchen credits 1 ★ per 10,000 VND once your order is delivered.",
  },
  {
    qVi: "Ngôi Sao tích lũy có thời hạn sử dụng không?",
    aVi: "Ngôi Sao được bảo lưu trọn vẹn trong 12 tháng kể từ đơn hàng gần nhất và sẽ tự động gia hạn thêm 1 năm mỗi khi bạn ghé WISH thưởng thức bánh mới.",
    qEn: "Do my Wish Club Stars expire?",
    aEn: "Stars remain active for 12 full months from your latest purchase and automatically extend another year whenever you treat yourself again at WISH.",
  },
  {
    qVi: "Tôi đổi 50 ★ và 100 ★ lấy quà bằng cách nào?",
    aVi: "50 ★ quy đổi thành phiếu giảm 25.000đ cho đơn bất kỳ; 100 ★ đổi trực tiếp 01 bánh nướng tùy chọn (Cinnamon Roll, Tart hoặc Wishes Cookie) hoặc trừ 60.000đ trên hóa đơn bánh kem.",
    qEn: "How can I redeem 50 ★ or 100 ★ rewards?",
    aEn: "Redeem 50 ★ for a 25,000 VND voucher on any order, or 100 ★ for one complimentary Fresh Bake (Cinnamon Roll, Tart, or Wishes Cookie) or 60,000 VND off celebration cakes.",
  },
  {
    qVi: "Đặc quyền bánh sinh nhật & freeship được kích hoạt ra sao?",
    aVi: "Trước tháng sinh nhật của bạn 7 ngày, đội ngũ WISH Gò Vấp sẽ nhắn tin gửi mã ưu đãi riêng để bạn đặt bánh kem hoặc nhận miễn phí bánh sinh nhật (hạng Wish Keeper).",
    qEn: "How are birthday cake rewards unlocked?",
    aEn: "Seven days before your registered birthday month begins, WISH Go Vap sends your personalized birthday code so you can claim your celebration cake discount or VIP gift.",
  },
];

export default function WishClubView() {
  const { lang } = useLanguage();
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [birthMonth, setBirthMonth] = useState("10");
  const [favoriteBake, setFavoriteBake] = useState(FAVORITE_BAKE_OPTIONS[1]);
  const [memberCard, setMemberCard] = useState<SavedMemberCard | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    try {
      const saved = window.localStorage.getItem(CLUB_STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved) as SavedMemberCard;
        if (parsed?.memberCode && parsed?.name) {
          setMemberCard(parsed);
        }
      }
    } catch {
      // Ignore storage access errors
    }
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim() || !phone.trim()) return;
    const digits = phone.replace(/\D/g, "");
    const suffix = digits.slice(-4).padStart(4, "8");
    const newCard: SavedMemberCard = {
      name: name.trim(),
      phone: phone.trim(),
      email: email.trim() || `${digits.slice(-4)}@wishclub.vn`,
      birthMonth,
      favoriteBake,
      memberCode: `WISH-${suffix}-${new Date().getFullYear()}`,
      joinedDate: new Date().toISOString().slice(0, 10),
      stars: 20, // Welcome gift 20 ★ upon signup
    };
    setMemberCard(newCard);
    try {
      window.localStorage.setItem(CLUB_STORAGE_KEY, JSON.stringify(newCard));
    } catch {
      // Ignore storage restriction
    }
  };

  const handleCopyCode = async () => {
    if (!memberCard) return;
    try {
      await navigator.clipboard.writeText(memberCard.memberCode);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      // Ignore clipboard restriction
    }
  };

  const handleResetCard = () => {
    setMemberCard(null);
    try {
      window.localStorage.removeItem(CLUB_STORAGE_KEY);
    } catch {
      // Ignore storage restriction
    }
  };

  return (
    <div className="w-full bg-white text-[#1E1B18]">
      {/* 1. Editorial Striped Campaign Hero */}
      <section className="wishes-pink-stripes relative pt-12 sm:pt-16 pb-16 sm:pb-20 overflow-hidden">
        <div className="max-w-[1380px] mx-auto px-6 sm:px-10 lg:px-14">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center">
            <div className="lg:col-span-6 space-y-5 text-center lg:text-left">
              <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white border border-[#FE82DE] text-[#C81473] text-[11px] font-black uppercase tracking-[0.16em] shadow-xs">
                <WishesStarIcon size={13} className="text-[#FF2E9B] shrink-0" />
                <span>{lang === "vi" ? "CHƯƠNG TRÌNH THÀNH VIÊN WISH" : "WISH LOYALTY CLUB"}</span>
              </div>

              <h1 className="font-display text-[clamp(2.35rem,5.5vw,3.8rem)] text-[#FF2E9B] leading-[1.06] whitespace-nowrap drop-shadow-[0_2px_0_rgba(255,255,255,0.94)]">
                Join Wish Club
              </h1>

              <p className="text-sm sm:text-base font-bold text-[#1E1B18] max-w-xl mx-auto lg:mx-0">
                {lang === "vi"
                  ? "Tích Ngôi Sao Điều Ước trên từng chiếc bánh nướng & bánh kem thủ công — mở khóa ưu đãi đến 12%, freeship Gò Vấp & bánh sinh nhật tặng riêng."
                  : "Collect Wish Stars with every handcrafted cake and pastry order—unlock up to 12% savings, priority bakes, and complimentary birthday treats."}
              </p>

              <div className="flex flex-wrap items-center justify-center lg:justify-start gap-3.5 pt-1">
                <a
                  href="#register-club"
                  className="px-7 py-3.5 rounded-full wishes-btn-pink text-xs sm:text-sm inline-flex items-center gap-2 shadow-pink"
                >
                  <span>{lang === "vi" ? "Đăng Ký Thẻ Ngay" : "Claim Member Card"}</span>
                  <ArrowRight className="w-4 h-4" />
                </a>
                <Link
                  href="/menu"
                  className="px-6 py-3.5 rounded-full bg-white border-2 border-[#FE82DE] hover:border-[#FF2E9B] text-xs sm:text-sm font-extrabold text-[#1E1B18] hover:text-[#FF2E9B] transition-colors inline-flex items-center gap-2"
                >
                  <span>{lang === "vi" ? "Xem Thực Đơn Bánh" : "Explore Menu"}</span>
                </Link>
              </div>
            </div>

            <div className="lg:col-span-6">
              <div className="relative rounded-3xl overflow-hidden border-2 border-[#FE82DE] bg-white p-2.5 shadow-[0_22px_50px_-16px_rgba(255,46,155,0.28)]">
                <div className="aspect-[5/4] rounded-2xl overflow-hidden bg-[#FFF6FB]">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src="/assets/wish-club/club-hero-table.jpg"
                    alt="Bàn tiệc bánh kem nghệ thuật & pastry WISH Bakery"
                    className="w-full h-full object-cover"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="absolute bottom-0 left-0 right-0 pointer-events-none">
          <PinkLaceScallop
            variant="white-bottom"
            fillColor="#FFFFFF"
            laceStrokeColor="#FF2E9B"
          />
        </div>
      </section>

      {/* 2. How Stars Work */}
      <section className="max-w-[1380px] mx-auto px-4 sm:px-6 lg:px-10 py-14 sm:py-16 space-y-10">
        <div className="text-center max-w-2xl mx-auto space-y-2">
          <p className="font-display text-3xl sm:text-4xl text-[#FF2E9B] leading-tight">
            Earn Wish Stars
          </p>
          <h2 className="text-xs sm:text-[13px] font-black uppercase tracking-[0.18em] text-[#C81473]">
            {lang === "vi" ? "CÁCH TÍCH NGÔI SAO & ĐỔI QUÀ" : "HOW STARS & REWARDS WORK"}
          </h2>
          <p className="text-xs sm:text-sm text-[#4A3B32] pt-1">
            {lang === "vi"
              ? "Đơn giản, minh bạch chỉ bằng số điện thoại — không cần cài ứng dụng."
              : "Effortless point tracking via your phone number—zero extra apps required."}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="rounded-3xl bg-[#FFF7FA] border border-[#FE82DE]/60 p-6 space-y-3">
            <div className="w-11 h-11 rounded-2xl bg-white border border-[#FE82DE] flex items-center justify-center text-[#FF2E9B]">
              <Star className="w-5 h-5" />
            </div>
            <p className="text-[11px] font-black uppercase tracking-wider text-[#C81473]">
              01 • 10.000đ = 1 ★
            </p>
            <h3 className="text-base font-black text-[#1E1B18]">
              {lang === "vi" ? "Tích Điểm Tự Động Mọi Đơn" : "Collect Stars Every Bite"}
            </h3>
            <p className="text-xs text-[#4A3B32] leading-relaxed">
              {lang === "vi"
                ? "Mỗi 10.000đ trên hóa đơn bánh kem, bánh nướng hay Combo đều quy đổi thành 1 ★ cộng thẳng vào tài khoản."
                : "Every 10,000 VND spent across cakes, bakes, and custom orders adds 1 ★ automatically."}
            </p>
          </div>

          <div className="rounded-3xl bg-[#ECFDFF] border border-[#5ECAE7]/65 p-6 space-y-3">
            <div className="w-11 h-11 rounded-2xl bg-white border border-[#5ECAE7] flex items-center justify-center text-[#007A8C]">
              <Ticket className="w-5 h-5" />
            </div>
            <p className="text-[11px] font-black uppercase tracking-wider text-[#007A8C]">
              02 • 50 ★ &amp; 100 ★
            </p>
            <h3 className="text-base font-black text-[#1E1B18]">
              {lang === "vi" ? "Đổi Bánh Nướng Hoặc Voucher" : "Redeem Vouchers & Bakes"}
            </h3>
            <p className="text-xs text-[#4A3B32] leading-relaxed">
              {lang === "vi"
                ? "Đổi 50 ★ lấy phiếu 25.000đ, hoặc 100 ★ nhận 01 bánh nướng (Roll / Tart / Cookie) hay trừ 60.000đ bánh kem."
                : "Swap 50 ★ for 25,000 VND off, or 100 ★ for any Fresh Bake or 60,000 VND off cakes."}
            </p>
          </div>

          <div className="rounded-3xl bg-[#FFFDF0] border border-[#FAF076] p-6 space-y-3">
            <div className="w-11 h-11 rounded-2xl bg-white border border-[#F0D948] flex items-center justify-center text-[#C81473]">
              <Gift className="w-5 h-5" />
            </div>
            <p className="text-[11px] font-black uppercase tracking-wider text-[#7A6A00]">
              03 • {lang === "vi" ? "Sinh Nhật Hân Hoan" : "Birthday Perks"}
            </p>
            <h3 className="text-base font-black text-[#1E1B18]">
              {lang === "vi" ? "Ưu Đãi Đặc Biệt Theo Hạng" : "Annual Tier & Birthday Gifts"}
            </h3>
            <p className="text-xs text-[#4A3B32] leading-relaxed">
              {lang === "vi"
                ? "Thăng hạng liên tục trong năm với đặc quyền giảm 15% hoặc tặng miễn phí 01 bánh Banoffee Tux Cat ø10cm."
                : "Unlock automatic tier upgrades including 15% off birthday cakes or a free ø10cm cake for VIPs."}
            </p>
          </div>
        </div>
      </section>

      {/* 3. Three Membership Tiers */}
      <section className="w-full bg-[#FFF7FA] border-y border-[#F5D6E6] py-14 sm:py-16 px-4 sm:px-6 lg:px-10">
        <div className="max-w-[1380px] mx-auto space-y-10">
          <div className="text-center max-w-2xl mx-auto space-y-2">
            <p className="font-display text-3xl sm:text-4xl text-[#FF2E9B] leading-tight">
              Club Membership Tiers
            </p>
            <h2 className="text-xs sm:text-[13px] font-black uppercase tracking-[0.18em] text-[#C81473]">
              {lang === "vi" ? "3 CẤP BẬC THÀNH VIÊN WISH" : "THREE SWEET LEVELS OF PERKS"}
            </h2>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-stretch">
            {TIERS.map((tier) => {
              const perks = lang === "vi" ? tier.perksVi : tier.perksEn;
              return (
                <article
                  key={tier.id}
                  className={`rounded-3xl border-2 ${tier.borderClass} ${tier.bgClass} overflow-hidden flex flex-col shadow-xs`}
                >
                  <div
                    className={`p-6 border-b border-[#F2DCE6] ${
                      tier.isVip ? "bg-[#D4167A] text-white" : tier.headerBg
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span
                        className={`text-[10px] font-black uppercase tracking-widest px-2.5 py-1 rounded-full ${
                          tier.isVip
                            ? "bg-[#FFF96D] text-[#1E1B18]"
                            : "bg-[#FFF0F7] text-[#C81473]"
                        }`}
                      >
                        {tier.badgeText}
                      </span>
                      <span
                        className={`text-xs font-black tabular-nums ${
                          tier.isVip ? "text-[#FFF96D]" : tier.accentColor
                        }`}
                      >
                        {lang === "vi" ? tier.pointsVi : tier.pointsEn}
                      </span>
                    </div>

                    <h3
                      className={`font-display text-3xl mt-3 ${
                        tier.isVip ? "text-white" : "text-[#FF2E9B]"
                      }`}
                    >
                      {tier.name}
                    </h3>
                    <p
                      className={`text-xs font-bold mt-0.5 ${
                        tier.isVip ? "text-white/90" : "text-[#4A3B32]"
                      }`}
                    >
                      {lang === "vi" ? tier.nameVi : `${tier.name} Rewards`}
                    </p>
                  </div>

                  <div className="p-6 flex-1 flex flex-col justify-between gap-6">
                    <ul className="space-y-3 text-xs text-[#1E1B18]">
                      {perks.map((perk) => (
                        <li key={perk} className="flex items-start gap-2.5">
                          <span className="h-[1.45em] inline-flex items-center shrink-0">
                            <WishesStarIcon
                              size={12}
                              className={tier.isVip ? "text-[#FF2E9B]" : "text-[#007A8C]"}
                            />
                          </span>
                          <span className="leading-[1.45] font-medium">{perk}</span>
                        </li>
                      ))}
                    </ul>

                    <a
                      href="#register-club"
                      className={`w-full py-3 rounded-full text-xs font-black uppercase tracking-wider text-center transition-colors ${
                        tier.isVip
                          ? "wishes-btn-pink shadow-pink"
                          : "bg-white border border-[#FE82DE] text-[#C81473] hover:bg-[#FF2E9B] hover:text-white"
                      }`}
                    >
                      {lang === "vi" ? "Chọn Hạng Khởi Đầu →" : "Join Wish Club →"}
                    </a>
                  </div>
                </article>
              );
            })}
          </div>
        </div>
      </section>

      {/* 4. Interactive Registration & Digital WISH Club Member Card */}
      <section
        id="register-club"
        className="max-w-[1380px] mx-auto px-4 sm:px-6 lg:px-10 py-14 sm:py-16 scroll-mt-24"
      >
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-center bg-white rounded-3xl border-2 border-[#FE82DE]/70 p-6 sm:p-10 shadow-editorial">
          {/* Left Column: Campaign Showcase OR Generated Digital Member Card */}
          <div className="lg:col-span-5 space-y-5">
            {memberCard ? (
              <div className="rounded-3xl wishes-pink-stripes p-6 border-2 border-[#FF2E9B] shadow-pink space-y-5">
                <div className="bg-white/95 rounded-2xl p-5 border border-[#FE82DE] space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src="/brand/wish-logo.png"
                      alt="WISH Club Card"
                      className="h-8 w-auto object-contain"
                    />
                    <span className="px-2.5 py-1 rounded-full bg-[#FFF96D] text-[#1E1B18] text-[10px] font-black uppercase tracking-wider inline-flex items-center gap-1">
                      <Sparkles className="w-3 h-3 text-[#FF2E9B]" />
                      <span>Little Star</span>
                    </span>
                  </div>

                  <div>
                    <p className="text-[10px] font-black uppercase tracking-widest text-[#6E5D53]">
                      {lang === "vi" ? "THÀNH VIÊN CHÍNH THỨC" : "OFFICIAL MEMBER"}
                    </p>
                    <p className="text-xl font-black text-[#1E1B18] mt-0.5">
                      {memberCard.name}
                    </p>
                    <p className="text-xs font-mono font-bold text-[#FF2E9B] mt-1">
                      {memberCard.memberCode}
                    </p>
                  </div>

                  <div className="grid grid-cols-2 gap-3 pt-3 border-t border-dashed border-[#FE82DE] text-[11px]">
                    <div>
                      <span className="text-[#6E5D53] block">
                        {lang === "vi" ? "Ngôi Sao Quà Tặng" : "Welcome Balance"}
                      </span>
                      <span className="text-base font-black text-[#007A8C] tabular-nums">
                        {memberCard.stars} ★
                      </span>
                    </div>
                    <div>
                      <span className="text-[#6E5D53] block">
                        {lang === "vi" ? "Tháng Sinh Nhật" : "Birthday Month"}
                      </span>
                      <span className="text-sm font-black text-[#1E1B18]">
                        {lang === "vi" ? `Tháng ${memberCard.birthMonth}` : `Month ${memberCard.birthMonth}`}
                      </span>
                    </div>
                  </div>

                  <div className="text-[11px] bg-[#FFF7FA] rounded-xl p-2.5 border border-[#FE82DE]/40 text-[#4A3B32]">
                    <span className="font-bold text-[#1E1B18]">
                      {lang === "vi" ? "Món yêu thích: " : "Favorite Bake: "}
                    </span>
                    {memberCard.favoriteBake}
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2">
                  <button
                    type="button"
                    onClick={handleCopyCode}
                    className="px-4 py-2 rounded-full bg-white border border-[#FE82DE] text-xs font-black text-[#FF2E9B] hover:bg-[#FF2E9B] hover:text-white transition-colors inline-flex items-center gap-1.5"
                  >
                    {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                    <span>
                      {copied
                        ? lang === "vi"
                          ? "Đã chép mã"
                          : "Copied"
                        : lang === "vi"
                          ? "Sao Chép Mã Thẻ"
                          : "Copy Card ID"}
                    </span>
                  </button>
                  <button
                    type="button"
                    onClick={handleResetCard}
                    className="text-[11px] font-bold text-[#4A3B32] hover:text-[#FF2E9B] underline"
                  >
                    {lang === "vi" ? "Cập nhật thông tin khác" : "Register another member"}
                  </button>
                </div>
              </div>
            ) : (
              <div className="space-y-4">
                <div className="rounded-3xl overflow-hidden border border-[#F2DCE6] bg-[#FFF8FB] aspect-[5/4]">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src="/assets/wish-club/club-house-box.jpg"
                    alt="Hộp bánh ngôi nhà hồng & xanh WISH Bakery"
                    className="w-full h-full object-cover"
                  />
                </div>
                <p className="text-xs text-[#4A3B32] leading-relaxed text-center lg:text-left">
                  {lang === "vi"
                    ? `Tặng ngay 20 ★ làm quen vào thẻ thành viên ngay khi đăng ký • Áp dụng trực tiếp tại ${BRAND_CONTACT.address} và wishesvn.store.`
                    : `Receive 20 ★ instant welcome points on signup—usable online at wishesvn.store and at ${BRAND_CONTACT.addressFullEn}.`}
                </p>
              </div>
            )}
          </div>

          {/* Right Column: Registration Form */}
          <div className="lg:col-span-7 space-y-5">
            <div>
              <p className="font-display text-3xl sm:text-4xl text-[#FF2E9B]">
                Create Your Member Card
              </p>
              <h2 className="text-lg sm:text-xl font-black text-[#1E1B18] mt-0.5">
                {lang === "vi"
                  ? "Đăng Ký Thẻ Wish Club & Nhận Ngay 20 ★ Quà Tặng"
                  : "Register Free & Unlock 20 Welcome Wish Stars"}
              </h2>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label
                    htmlFor="club-name"
                    className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1.5"
                  >
                    {lang === "vi" ? "Họ và tên *" : "Full Name *"}
                  </label>
                  <input
                    id="club-name"
                    type="text"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder={lang === "vi" ? "VD: Nguyễn Minh Anh" : "e.g., Minh Anh"}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#E8D5DF] bg-white text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                  />
                </div>

                <div>
                  <label
                    htmlFor="club-phone"
                    className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1.5"
                  >
                    {lang === "vi" ? "Số điện thoại *" : "Phone Number *"}
                  </label>
                  <input
                    id="club-phone"
                    type="tel"
                    required
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="0901 234 567"
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#E8D5DF] bg-white text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                  />
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label
                    htmlFor="club-email"
                    className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1.5"
                  >
                    Email
                  </label>
                  <input
                    id="club-email"
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="you@example.com"
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#E8D5DF] bg-white text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                  />
                </div>

                <div>
                  <label
                    htmlFor="club-birth-month"
                    className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1.5"
                  >
                    {lang === "vi" ? "Tháng sinh nhật (Nhận quà)" : "Birthday Month"}
                  </label>
                  <select
                    id="club-birth-month"
                    value={birthMonth}
                    onChange={(e) => setBirthMonth(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#E8D5DF] bg-white text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                  >
                    {Array.from({ length: 12 }, (_, idx) => String(idx + 1)).map((m) => (
                      <option key={m} value={m}>
                        {lang === "vi" ? `Tháng ${m}` : `Month ${m}`}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div>
                <label
                  htmlFor="club-fav-bake"
                  className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1.5"
                >
                  {lang === "vi" ? "Dòng bánh WISH bạn mê nhất" : "Your Favorite WISH Treat"}
                </label>
                <select
                  id="club-fav-bake"
                  value={favoriteBake}
                  onChange={(e) => setFavoriteBake(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-[#E8D5DF] bg-white text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                >
                  {FAVORITE_BAKE_OPTIONS.map((item) => (
                    <option key={item} value={item}>
                      {item}
                    </option>
                  ))}
                </select>
              </div>

              <button
                type="submit"
                className="w-full sm:w-auto px-8 py-3.5 rounded-full wishes-btn-pink text-xs sm:text-sm font-black uppercase tracking-wider inline-flex items-center justify-center gap-2 shadow-pink"
              >
                <WishesStarIcon size={15} className="text-[#FFF96D] shrink-0" />
                <span>
                  {lang === "vi"
                    ? "Kích Hoạt Thẻ Wish Club Ngay"
                    : "Activate Digital Member Card"}
                </span>
              </button>
            </form>
          </div>
        </div>
      </section>

      {/* 5. Accessible Native <details> FAQ Accordion (Zero headings inside <summary>) */}
      <section
        aria-labelledby="wish-club-faq-heading"
        className="max-w-[960px] mx-auto px-4 sm:px-6 lg:px-10 pb-16 space-y-6"
      >
        <div className="text-center space-y-1">
          <p className="font-display text-3xl sm:text-4xl text-[#FF2E9B]">
            Questions &amp; Answers
          </p>
          <h2
            id="wish-club-faq-heading"
            className="text-xs sm:text-[13px] font-black uppercase tracking-[0.18em] text-[#C81473]"
          >
            {lang === "vi" ? "CÂU HỎI THƯỜNG GẶP VỀ WISH CLUB" : "WISH CLUB FAQ"}
          </h2>
        </div>

        <div className="space-y-3">
          {FAQS.map((faq) => (
            <details
              key={faq.qEn}
              className="group rounded-2xl border border-[#F2DCE6] bg-[#FFF8FB] px-5 py-4 transition-colors open:border-[#FF2E9B]"
            >
              <summary className="list-none flex items-center gap-3 cursor-pointer text-xs sm:text-sm font-extrabold text-[#1E1B18] hover:text-[#FF2E9B] [&::-webkit-details-marker]:hidden">
                <span
                  aria-hidden="true"
                  className="text-base font-black text-[#FF2E9B] leading-none shrink-0 transition-transform duration-200 group-open:rotate-45"
                >
                  +
                </span>
                <span>{lang === "vi" ? faq.qVi : faq.qEn}</span>
              </summary>
              <p className="pt-3 pl-6 text-xs text-[#4A3B32] leading-relaxed">
                {lang === "vi" ? faq.aVi : faq.aEn}
              </p>
            </details>
          ))}
        </div>
      </section>
    </div>
  );
}
