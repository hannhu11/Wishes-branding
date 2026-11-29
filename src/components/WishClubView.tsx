"use client";
import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  ArrowRight,
  Check,
  Copy,
  Gift,
  ShieldCheck,
  Sparkles,
  Store,
  Smartphone,
} from "lucide-react";
import { useLanguage } from "@/context/LanguageContext";
import { BRAND_CONTACT } from "@/data/wishesData";
import { PinkLaceScallop } from "@/components/PinkLaceBorder";
import { WishesStarIcon } from "@/components/icons/WishesIcons";

type TierId = "ode-to-wish" | "wish-chu";

interface SavedMemberCard {
  name: string;
  phone: string;
  email: string;
  birthMonth: string;
  favoriteTreat: string;
  memberCode: string;
  joinedDate: string;
  points: number;
  tier: TierId;
}

const CLUB_STORAGE_KEY = "wish_club_member_v2";
const LEGACY_CLUB_STORAGE_KEY = "wish_club_member_v1";

const TIERS: {
  id: TierId;
  name: string;
  badgeText: string;
  thresholdVi: string;
  thresholdEn: string;
  imageSrc: string;
  imageAltVi: string;
  imageAltEn: string;
  secondaryImageSrc?: string;
  secondaryAltVi?: string;
  secondaryAltEn?: string;
  bgClass: string;
  borderClass: string;
  isTopTier?: boolean;
  perksVi: string[];
  perksEn: string[];
}[] = [
  {
    id: "ode-to-wish",
    name: "Ode to Wish",
    badgeText: "TIER 01",
    thresholdVi: "Tích lũy dưới 4.000.000đ hoặc dưới 400 điểm",
    thresholdEn: "Accumulated under 4,000,000 VND or under 400 Points",
    imageSrc: "/assets/wish-club/club-ode-to-wish.jpg",
    imageAltVi:
      "Thành viên Ode to Wish ước điều ngọt ngào bên bánh Melon Cheesecake và hộp ngôi nhà WISH",
    imageAltEn:
      "Ode to Wish member making a wish over Melon Cheesecake and the WISH House Box",
    bgClass: "bg-[#FFF7FA]",
    borderClass: "border-[#FE82DE]",
    perksVi: [
      "Tặng 10% OFF cho hóa đơn đầu tiên",
      "Tích điểm cho mọi hóa đơn khi mua bánh kem, bánh sinh nhật, bánh ngọt (10.000đ = 1 Point)",
      "Nhận voucher sinh nhật 50.000đ",
    ],
    perksEn: [
      "10% OFF your very first invoice",
      "Earn points on every celebration cake, birthday cake & pastry order (10,000 VND = 1 Point)",
      "Receive a 50,000 VND birthday voucher",
    ],
  },
  {
    id: "wish-chu",
    name: "Wish-Chu",
    badgeText: "TIER 02",
    thresholdVi: "Tích lũy từ 4.000.000đ hoặc 400 điểm trở lên",
    thresholdEn: "Accumulated from 4,000,000 VND or 400+ Points",
    imageSrc: "/assets/wish-club/canva-tier-badge.jpg",
    imageAltVi: "Huy hiệu hạng Wish-Chu với nơ hồng ruy-băng, cupcake và đũa phép ngôi sao",
    imageAltEn: "Wish-Chu tier badge artwork with pink ribbon bow, cupcake, and star wand",
    secondaryImageSrc: "/assets/wish-club/club-wish-chu.jpg",
    secondaryAltVi: "Khoảnh khắc Wish-Chu cùng muỗng nĩa khổng lồ hồng & xanh đặc trưng tại WISH",
    secondaryAltEn: "Wish-Chu showcase with signature pink fork and blue star spoon at WISH",
    bgClass: "bg-white",
    borderClass: "border-[#FF2E9B]",
    isTopTier: true,
    perksVi: [
      "Quà lên hạng: 25% OFF 1 hóa đơn (tối đa 100.000đ)",
      "Nhận voucher sinh nhật 100.000đ",
      "Tích điểm cho mọi hóa đơn khi mua bánh kem, bánh sinh nhật, bánh ngọt (10.000đ = 1 Point)",
      "Ưu tiên nhận thông tin về bánh mới, bánh sinh nhật và chương trình ưu đãi tại Wish",
    ],
    perksEn: [
      "Tier-up gift: 25% OFF 1 invoice (up to 100,000 VND)",
      "Receive a 100,000 VND birthday voucher",
      "Earn points on every celebration cake, birthday cake & pastry order (10,000 VND = 1 Point)",
      "Priority updates on new cakes, birthday creations & exclusive Wish offers",
    ],
  },
];

const FAVORITE_TREAT_OPTIONS = [
  "Melon Cheesecake | ø18cm",
  "Signature Banoffee | ø20cm",
  "Banoffee tux cat | ø10cm",
  "Mewi Cheesecake | ø12cm",
  "Banoffee | Slice",
  "Cheesecake | Slice",
  "Combo 3 Tart",
  "Wishes Cookie",
  "Cinnamon Roll",
  "Tart",
];

const FAQS = [
  {
    qVi: "Làm sao để đăng ký Wish Club khi mua tại cửa hàng hoặc đặt bánh online?",
    aVi: "Khi hoàn thành hóa đơn đầu tiên tại cửa hàng Wish, nhân viên sẽ hỗ trợ đăng ký tài khoản thành viên bằng số điện thoại của bạn. Nếu đặt bánh online lần đầu trên hệ thống của Wish, tài khoản hội viên Ode to Wish sẽ được tạo tự động dựa trên số điện thoại đặt hàng.",
    qEn: "How do I join Wish Club in-store or when ordering online?",
    aEn: "At our store, staff register your account with your phone number upon completing your first invoice. For first-time online orders on Wish's system, your Ode to Wish membership is automatically created from your order phone number.",
  },
  {
    qVi: "Quy tắc tích điểm 10.000đ = 1 Point áp dụng như thế nào và dùng để làm gì?",
    aVi: "Khi mua sắm tại hệ thống cửa hàng hoặc đặt bánh online tại Wish, mọi hóa đơn mua bánh kem, bánh sinh nhật hay bánh ngọt đều được tích điểm theo tỷ lệ 10.000đ = 1 Point. Điểm tích lũy dùng để nâng hạng lên Wish-Chu hoặc đổi merchandise từ Wish.",
    qEn: "How does the 10,000 VND = 1 Point policy work and what can Points redeem?",
    aEn: "Every celebration cake, birthday cake, and pastry invoice placed in-store or online at Wish earns 1 Point per 10,000 VND spent. Accumulated Points count toward upgrading to Wish-Chu and can be redeemed for Wish merchandise.",
  },
  {
    qVi: "Hai hạng Ode to Wish và Wish-Chu khác nhau ở điểm nào?",
    aVi: "Ode to Wish (tích lũy dưới 4.000.000đ hoặc dưới 400 điểm) tặng 10% OFF cho hóa đơn đầu tiên, tích điểm mọi hóa đơn và nhận voucher sinh nhật 50.000đ. Khi đạt từ 4.000.000đ hoặc 400 điểm trở lên, bạn thăng hạng Wish-Chu với quà lên hạng 25% OFF 1 hóa đơn (tối đa 100.000đ), voucher sinh nhật 100.000đ và ưu tiên nhận tin bánh mới cùng ưu đãi tại Wish.",
    qEn: "What is the difference between Ode to Wish and Wish-Chu?",
    aEn: "Ode to Wish (under 4,000,000 VND or under 400 Points) includes 10% OFF your first invoice, point earning on all cakes and pastries, and a 50,000 VND birthday voucher. From 4,000,000 VND or 400+ Points, Wish-Chu unlocks a 25% OFF tier-up gift (up to 100,000 VND), a 100,000 VND birthday voucher, and priority access to new cakes and promotions.",
  },
  {
    qVi: "Quy định Định danh Hội viên bằng số điện thoại chính chủ ra sao?",
    aVi: "Để bảo mật thông tin và đảm bảo quyền lợi tích lũy, các ưu đãi Wish Club chỉ được áp dụng khi Quý khách sử dụng đúng số điện thoại chính chủ đã đăng ký. Trường hợp có dấu hiệu sử dụng số điện thoại của người khác, nhân viên cửa hàng có quyền yêu cầu xác minh với chủ sở hữu trước khi áp dụng ưu đãi.",
    qEn: "How does registered phone ownership verification work?",
    aEn: "To protect account security and accumulated rewards, Wish Club benefits only apply with your own registered phone number. Store staff reserve the right to verify ownership with the account holder whenever third-party phone usage is suspected.",
  },
];

export default function WishClubView() {
  const { lang } = useLanguage();
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [email, setEmail] = useState("");
  const [birthMonth, setBirthMonth] = useState("10");
  const [favoriteTreat, setFavoriteTreat] = useState(FAVORITE_TREAT_OPTIONS[0]);
  const [memberCard, setMemberCard] = useState<SavedMemberCard | null>(null);
  const [previewTier, setPreviewTier] = useState<TierId>("ode-to-wish");
  const [wishChuVisual, setWishChuVisual] = useState<"badge" | "lookbook">("badge");
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    try {
      window.localStorage.removeItem(LEGACY_CLUB_STORAGE_KEY);
      const saved = window.localStorage.getItem(CLUB_STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved) as SavedMemberCard;
        if (parsed?.memberCode && parsed?.name) {
          setMemberCard(parsed);
          setPreviewTier(parsed.tier || "ode-to-wish");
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
      favoriteTreat,
      memberCode: `WISH-${suffix}-${new Date().getFullYear()}`,
      joinedDate: new Date().toISOString().slice(0, 10),
      points: 0,
      tier: "ode-to-wish",
    };
    setMemberCard(newCard);
    setPreviewTier("ode-to-wish");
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
    setPreviewTier("ode-to-wish");
    try {
      window.localStorage.removeItem(CLUB_STORAGE_KEY);
    } catch {
      // Ignore storage restriction
    }
  };

  const isWishChuPreview = previewTier === "wish-chu";

  return (
    <div className="w-full bg-white text-[#1E1B18]">
      {/* 1. Editorial Striped Campaign Hero */}
      <section className="wishes-pink-stripes relative pt-12 sm:pt-16 pb-16 sm:pb-20 overflow-hidden">
        <div className="max-w-[1380px] mx-auto px-6 sm:px-10 lg:px-14">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center">
            <div className="lg:col-span-6 space-y-5 text-center lg:text-left">
              <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white border border-[#FE82DE] text-[#C81473] text-[11px] font-black uppercase tracking-[0.16em] shadow-xs">
                <WishesStarIcon size={13} className="text-[#FF2E9B] shrink-0" />
                <span>
                  {lang === "vi"
                    ? "CHƯƠNG TRÌNH KHÁCH HÀNG THÂN THIẾT"
                    : "WISH LOYALTY CLUB"}
                </span>
              </div>

              <h1 className="font-display text-[clamp(2.35rem,5.5vw,3.8rem)] text-[#FF2E9B] leading-[1.06] whitespace-nowrap drop-shadow-[0_2px_0_rgba(255,255,255,0.94)]">
                Join Wish Club
              </h1>

              <p className="text-sm sm:text-base font-bold text-[#1E1B18] max-w-xl mx-auto lg:mx-0 leading-relaxed">
                {lang === "vi"
                  ? "Cảm ơn bạn đã lựa chọn Wish cho ngày thường và những dịp đặc biệt. Wish Club là chương trình dành cho khách hàng thân thiết, giúp bạn tích điểm khi mua bánh, đổi quà, nhận ưu đãi sinh nhật và nhận nhiều ưu đãi khi đặt bánh tại Wish."
                  : "Thank you for choosing Wish for everyday cravings and special celebrations. Wish Club is our loyalty program helping you collect points on every cake order, redeem Wish merchandise, and enjoy birthday vouchers."}
              </p>

              <div className="flex flex-wrap items-center justify-center lg:justify-start gap-3.5 pt-1">
                <a
                  href="#register-club"
                  className="px-7 py-3.5 rounded-full wishes-btn-pink text-xs sm:text-sm inline-flex items-center gap-2 shadow-pink"
                >
                  <span>
                    {lang === "vi" ? "Đăng Ký Thẻ Thành Viên" : "Claim Member Card"}
                  </span>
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
                    alt={
                      lang === "vi"
                        ? "Bàn tiệc bánh kem nghệ thuật và bánh ngọt tại WISH"
                        : "WISH Pastry celebration cakes and sweet table"
                    }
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

      {/* 2. KHÁCH HÀNG THÀNH VIÊN & CHÍNH SÁCH THÀNH VIÊN */}
      <section className="max-w-[1380px] mx-auto px-4 sm:px-6 lg:px-10 py-14 sm:py-16 space-y-10">
        <div className="text-center max-w-2xl mx-auto space-y-2">
          <p className="font-display text-3xl sm:text-4xl text-[#FF2E9B] leading-tight">
            Membership Guide
          </p>
          <h2 className="text-xs sm:text-[13px] font-black uppercase tracking-[0.18em] text-[#C81473]">
            {lang === "vi"
              ? "KHÁCH HÀNG THÀNH VIÊN & ĐỊNH DANH"
              : "HOW TO JOIN & VERIFY"}
          </h2>
          <p className="text-xs sm:text-sm text-[#4A3B32] pt-1">
            {lang === "vi"
              ? "Đăng ký nhanh gọn bằng số điện thoại chính chủ khi mua trực tiếp hoặc đặt online."
              : "Seamless registration with your own phone number in-store or online."}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="rounded-3xl bg-[#FFF7FA] border border-[#FE82DE]/60 p-6 space-y-3">
            <div className="w-11 h-11 rounded-2xl bg-white border border-[#FE82DE] flex items-center justify-center text-[#FF2E9B]">
              <Store className="w-5 h-5" />
            </div>
            <p className="text-[11px] font-black uppercase tracking-wider text-[#C81473]">
              01 • {lang === "vi" ? "TẠI CỬA HÀNG" : "IN-STORE"}
            </p>
            <h3 className="text-base font-black text-[#1E1B18]">
              {lang === "vi"
                ? "Mua bánh tại cửa hàng"
                : "Purchases at Wish Store"}
            </h3>
            <p className="text-xs text-[#4A3B32] leading-relaxed">
              {lang === "vi"
                ? "Khi hoàn thành hóa đơn đầu tiên tại Wish, nhân viên sẽ hỗ trợ đăng ký tài khoản thành viên bằng số điện thoại của bạn."
                : "Upon completing your first invoice at Wish, our staff will register your membership account using your phone number."}
            </p>
          </div>

          <div className="rounded-3xl bg-[#ECFDFF] border border-[#5ECAE7]/65 p-6 space-y-3">
            <div className="w-11 h-11 rounded-2xl bg-white border border-[#5ECAE7] flex items-center justify-center text-[#007A8C]">
              <Smartphone className="w-5 h-5" />
            </div>
            <p className="text-[11px] font-black uppercase tracking-wider text-[#007A8C]">
              02 • {lang === "vi" ? "ĐẶT BÁNH ONLINE" : "ONLINE ORDERS"}
            </p>
            <h3 className="text-base font-black text-[#1E1B18]">
              {lang === "vi"
                ? "Trên hệ thống của Wish"
                : "Automatic Ode to Wish Signup"}
            </h3>
            <p className="text-xs text-[#4A3B32] leading-relaxed">
              {lang === "vi"
                ? "Khi đặt đơn bánh lần đầu trên hệ thống của Wish, tài khoản thành viên sẽ được tự động tạo dựa trên số điện thoại đặt hàng. Sau khi đăng ký, bạn sẽ trở thành thành viên Ode to Wish trong Wish Club."
                : "When placing your first order on Wish's system, your account is automatically created from your phone number—welcoming you as an Ode to Wish member."}
            </p>
          </div>

          <div className="rounded-3xl bg-[#FFFDF0] border border-[#FAF076] p-6 space-y-3">
            <div className="w-11 h-11 rounded-2xl bg-white border border-[#F0D948] flex items-center justify-center text-[#C81473]">
              <ShieldCheck className="w-5 h-5" />
            </div>
            <p className="text-[11px] font-black uppercase tracking-wider text-[#7A6A00]">
              03 • {lang === "vi" ? "ĐỊNH DANH HỘI VIÊN" : "MEMBER VERIFICATION"}
            </p>
            <h3 className="text-base font-black text-[#1E1B18]">
              {lang === "vi"
                ? "Số điện thoại chính chủ"
                : "Registered Phone Ownership"}
            </h3>
            <p className="text-xs text-[#4A3B32] leading-relaxed">
              {lang === "vi"
                ? "Để bảo mật thông tin và đảm bảo quyền lợi tích lũy, các ưu đãi Wish Club chỉ được áp dụng khi Quý khách sử dụng đúng số điện thoại chính chủ đã đăng ký. Trong trường hợp có dấu hiệu sử dụng số điện thoại của người khác, nhân viên cửa hàng có quyền yêu cầu xác minh với chủ sở hữu trước khi áp dụng ưu đãi."
                : "To protect account security and accumulated points, Wish Club benefits only apply when using your own registered phone number. Store staff may request verification with the account owner if unauthorized phone usage is suspected."}
            </p>
          </div>
        </div>

        {/* Highlight Strip: CHÍNH SÁCH THÀNH VIÊN — 10.000đ = 1 Point */}
        <div className="rounded-3xl bg-[#ECFDFF] border-2 border-[#5ECAE7] p-6 sm:p-8 grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div className="lg:col-span-8 space-y-3">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white border border-[#5ECAE7] text-[11px] font-black uppercase tracking-widest text-[#007A8C]">
              <Gift className="w-3.5 h-3.5" />
              <span>
                {lang === "vi" ? "CHÍNH SÁCH THÀNH VIÊN" : "POINTS POLICY"}
              </span>
            </div>

            <div className="flex flex-wrap items-baseline gap-3">
              <span className="font-display text-3xl sm:text-4xl text-[#FF2E9B]">
                10.000đ = 1 Point
              </span>
              <span className="text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded-full bg-[#FFF96D] text-[#1E1B18] border border-[#F0D948]">
                {lang === "vi"
                  ? "Nâng hạng & Đổi Merchandise"
                  : "Tier Upgrades & Wish Merchandise"}
              </span>
            </div>

            <p className="text-xs sm:text-sm text-[#1E1B18] font-medium leading-relaxed max-w-2xl">
              {lang === "vi"
                ? "Khi mua sắm tại hệ thống cửa hàng hoặc đặt bánh online tại Wish, khách hàng thành viên sẽ được tích điểm theo giá trị hóa đơn. Điểm tích lũy có thể dùng để nâng hạng thành viên hoặc đổi merchandise từ Wish."
                : "When shopping in-store or ordering online at Wish, members earn 1 Point per 10,000 VND spent on each invoice. Accumulated points can be used to advance tiers or redeem Wish merchandise."}
            </p>
          </div>

          <div className="lg:col-span-4 flex justify-center lg:justify-end">
            <div className="w-full max-w-[230px] aspect-[4/5] rounded-2xl overflow-hidden border-2 border-white shadow-editorial bg-white">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/assets/wish-club/club-wish-chu.jpg"
                alt={
                  lang === "vi"
                    ? "Trải nghiệm ngọt ngào dành cho thành viên Wish Club"
                    : "Wish Club celebratory moments with signature props"
                }
                className="w-full h-full object-cover"
              />
            </div>
          </div>
        </div>
      </section>

      {/* 3. Two Membership Tiers: Ode to Wish & Wish-Chu */}
      <section className="w-full bg-[#FFF7FA] border-y border-[#F5D6E6] py-14 sm:py-16 px-4 sm:px-6 lg:px-10">
        <div className="max-w-[1380px] mx-auto space-y-10">
          <div className="text-center max-w-2xl mx-auto space-y-2">
            <p className="font-display text-3xl sm:text-4xl text-[#FF2E9B] leading-tight">
              2 Membership Tiers
            </p>
            <h2 className="text-xs sm:text-[13px] font-black uppercase tracking-[0.18em] text-[#C81473]">
              {lang === "vi"
                ? "ODE TO WISH & WISH-CHU"
                : "TWO SWEET LEVELS OF PERKS"}
            </h2>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 max-w-5xl mx-auto gap-8 items-stretch">
            {TIERS.map((tier) => {
              const perks = lang === "vi" ? tier.perksVi : tier.perksEn;
              const showingSecondary =
                tier.id === "wish-chu" &&
                wishChuVisual === "lookbook" &&
                Boolean(tier.secondaryImageSrc);
              const activeImageSrc = showingSecondary
                ? tier.secondaryImageSrc!
                : tier.imageSrc;
              const activeImageAlt = showingSecondary
                ? lang === "vi"
                  ? tier.secondaryAltVi || tier.imageAltVi
                  : tier.secondaryAltEn || tier.imageAltEn
                : lang === "vi"
                  ? tier.imageAltVi
                  : tier.imageAltEn;

              return (
                <article
                  key={tier.id}
                  className={`rounded-3xl border-2 ${tier.borderClass} ${tier.bgClass} overflow-hidden flex flex-col shadow-xs`}
                >
                  {/* Top Header Band */}
                  <div
                    className={`p-6 border-b border-[#F2DCE6] ${
                      tier.isTopTier ? "bg-[#D4167A] text-white" : "bg-white"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span
                        className={`text-[10px] font-black uppercase tracking-widest px-2.5 py-1 rounded-full ${
                          tier.isTopTier
                            ? "bg-[#FFF96D] text-[#1E1B18]"
                            : "bg-[#FFF0F7] text-[#C81473]"
                        }`}
                      >
                        {tier.badgeText}
                      </span>
                      <span
                        className={`text-xs font-black tabular-nums ${
                          tier.isTopTier ? "text-[#FFF96D]" : "text-[#C81473]"
                        }`}
                      >
                        {tier.id === "ode-to-wish" ? "0 – 399 Points" : "400+ Points"}
                      </span>
                    </div>

                    <h3
                      className={`font-display text-3xl sm:text-4xl mt-3 ${
                        tier.isTopTier ? "text-white" : "text-[#FF2E9B]"
                      }`}
                    >
                      {tier.name}
                    </h3>
                    <p
                      className={`text-xs font-bold mt-1 ${
                        tier.isTopTier ? "text-white/95" : "text-[#4A3B32]"
                      }`}
                    >
                      {lang === "vi" ? tier.thresholdVi : tier.thresholdEn}
                    </p>
                  </div>

                  {/* Artwork Stage (4:5 aspect ratio matched across both cards) */}
                  <div className="px-6 pt-6">
                    <div className="w-full max-w-[300px] mx-auto aspect-[4/5] rounded-2xl overflow-hidden border border-[#F2DCE6] bg-white shadow-xs">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img
                        src={activeImageSrc}
                        alt={activeImageAlt}
                        className="w-full h-full object-cover object-center"
                      />
                    </div>

                    {tier.secondaryImageSrc && (
                      <div className="flex justify-center gap-2 mt-3">
                        <button
                          type="button"
                          onClick={() => setWishChuVisual("badge")}
                          aria-pressed={wishChuVisual === "badge"}
                          className={`px-3 py-1 rounded-full text-[11px] font-extrabold transition-colors ${
                            wishChuVisual === "badge"
                              ? "bg-[#FF2E9B] text-white"
                              : "bg-[#FFF7FA] border border-[#FE82DE] text-[#C81473] hover:border-[#FF2E9B]"
                          }`}
                        >
                          {lang === "vi" ? "Huy Hiệu Wish-Chu" : "Badge Artwork"}
                        </button>
                        <button
                          type="button"
                          onClick={() => setWishChuVisual("lookbook")}
                          aria-pressed={wishChuVisual === "lookbook"}
                          className={`px-3 py-1 rounded-full text-[11px] font-extrabold transition-colors ${
                            wishChuVisual === "lookbook"
                              ? "bg-[#FF2E9B] text-white"
                              : "bg-[#FFF7FA] border border-[#FE82DE] text-[#C81473] hover:border-[#FF2E9B]"
                          }`}
                        >
                          {lang === "vi" ? "Lookbook Wish-Chu" : "Wish-Chu Moment"}
                        </button>
                      </div>
                    )}
                  </div>

                  {/* Perks & CTA */}
                  <div className="p-6 flex-1 flex flex-col justify-between gap-6">
                    <div className="space-y-3">
                      <p className="text-[11px] font-black uppercase tracking-wider text-[#C81473]">
                        {lang === "vi" ? "Quyền lợi hội viên" : "Member Benefits"}
                      </p>
                      <ul className="space-y-3 text-xs sm:text-[13px] text-[#1E1B18]">
                        {perks.map((perk) => (
                          <li key={perk} className="flex items-start gap-2.5">
                            <span className="h-[1.45em] inline-flex items-center shrink-0">
                              <WishesStarIcon
                                size={12}
                                className={
                                  tier.isTopTier ? "text-[#FF2E9B]" : "text-[#007A8C]"
                                }
                              />
                            </span>
                            <span className="leading-[1.45] font-medium">{perk}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    <a
                      href="#register-club"
                      onClick={() => setPreviewTier(tier.id)}
                      className={`w-full py-3 rounded-full text-xs font-black uppercase tracking-wider text-center transition-colors ${
                        tier.isTopTier
                          ? "wishes-btn-pink shadow-pink"
                          : "bg-white border border-[#FE82DE] text-[#C81473] hover:bg-[#FF2E9B] hover:text-white"
                      }`}
                    >
                      {lang === "vi"
                        ? tier.id === "ode-to-wish"
                          ? "Đăng Ký Ode to Wish →"
                          : "Xem Thẻ Wish-Chu →"
                        : tier.id === "ode-to-wish"
                          ? "Join Ode to Wish →"
                          : "Preview Wish-Chu →"}
                    </a>
                  </div>
                </article>
              );
            })}
          </div>
        </div>
      </section>

      {/* 4. Interactive Registration & Digital WISH Club Member Card Studio */}
      <section
        id="register-club"
        className="max-w-[1380px] mx-auto px-4 sm:px-6 lg:px-10 py-14 sm:py-16 scroll-mt-24"
      >
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-center bg-white rounded-3xl border-2 border-[#FE82DE]/70 p-6 sm:p-10 shadow-editorial">
          {/* Left Column: Canva Pro Backdrop + Generated HTML/CSS Digital Member Card */}
          <div className="lg:col-span-5 space-y-4">
            {/* Interactive Card Tier Preview Switcher */}
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] font-black uppercase tracking-wider text-[#6E5D53]">
                {lang === "vi" ? "Xem trước hạng thẻ:" : "Preview Card Tier:"}
              </span>
              <div
                role="group"
                aria-label={
                  lang === "vi"
                    ? "Chọn hạng thẻ xem trước"
                    : "Select membership tier preview"
                }
                className="inline-flex items-center rounded-full border border-[#FE82DE] bg-[#FFF7FA] p-0.5 text-[11px] font-black"
              >
                <button
                  type="button"
                  onClick={() => setPreviewTier("ode-to-wish")}
                  aria-pressed={previewTier === "ode-to-wish"}
                  className={`px-3 py-1 rounded-full transition-colors ${
                    previewTier === "ode-to-wish"
                      ? "bg-[#FF2E9B] text-white"
                      : "text-[#6E5D53] hover:text-[#FF2E9B]"
                  }`}
                >
                  Ode to Wish
                </button>
                <button
                  type="button"
                  onClick={() => setPreviewTier("wish-chu")}
                  aria-pressed={previewTier === "wish-chu"}
                  className={`px-3 py-1 rounded-full transition-colors ${
                    previewTier === "wish-chu"
                      ? "bg-[#D4167A] text-white"
                      : "text-[#6E5D53] hover:text-[#FF2E9B]"
                  }`}
                >
                  Wish-Chu
                </button>
              </div>
            </div>

            {/* Canva Pro Backdrop Frame */}
            <div className="relative rounded-3xl overflow-hidden border-2 border-[#FE82DE] p-5 sm:p-7 min-h-[330px] flex items-center justify-center shadow-pink">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src="/assets/wish-club/canva-club-frame.jpg"
                alt=""
                aria-hidden="true"
                className="absolute inset-0 w-full h-full object-cover"
              />

              {/* Digital WISH Club Member Card */}
              <div
                className={`relative z-10 w-full max-w-[350px] rounded-2xl p-5 border space-y-4 shadow-editorial backdrop-blur-xs ${
                  isWishChuPreview
                    ? "bg-[#FFF9FC]/95 border-[#FF2E9B]"
                    : "bg-white/95 border-[#FE82DE]"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src="/brand/wish-logo.png"
                    alt="WISH Club Card"
                    className="h-7 w-auto object-contain"
                  />
                  <span
                    className={`px-2.5 py-1 rounded-full text-[10px] font-black uppercase tracking-wider inline-flex items-center gap-1 ${
                      isWishChuPreview
                        ? "bg-[#D4167A] text-[#FFF96D]"
                        : "bg-[#FFF0F7] text-[#C81473] border border-[#FE82DE]"
                    }`}
                  >
                    <Sparkles className="w-3 h-3 shrink-0" />
                    <span>{isWishChuPreview ? "Wish-Chu" : "Ode to Wish"}</span>
                  </span>
                </div>

                <div>
                  <p className="text-[10px] font-black uppercase tracking-widest text-[#6E5D53]">
                    {memberCard
                      ? lang === "vi"
                        ? "THÀNH VIÊN CHÍNH THỨC"
                        : "OFFICIAL MEMBER"
                      : lang === "vi"
                        ? "BẢN XEM TRƯỚC THẺ ĐIỆN TỬ"
                        : "DIGITAL CARD PREVIEW"}
                  </p>
                  <p className="text-lg sm:text-xl font-black text-[#1E1B18] mt-0.5 truncate">
                    {memberCard
                      ? memberCard.name
                      : name.trim() ||
                        (lang === "vi" ? "Tên Hội Viên WISH" : "Your WISH Name")}
                  </p>
                  <p className="text-xs font-mono font-bold text-[#FF2E9B] mt-1">
                    {memberCard
                      ? memberCard.memberCode
                      : isWishChuPreview
                        ? "WISH-CHU-PREVIEW"
                        : "WISH-ODE-PREVIEW"}
                  </p>
                </div>

                <div className="grid grid-cols-2 gap-3 pt-3 border-t border-dashed border-[#FE82DE] text-[11px]">
                  <div>
                    <span className="text-[#6E5D53] block">
                      {lang === "vi" ? "Điểm tích lũy" : "Points Balance"}
                    </span>
                    <span className="text-sm font-black text-[#007A8C] tabular-nums">
                      {isWishChuPreview
                        ? "400+ Points"
                        : `${memberCard ? memberCard.points : 0} Points`}
                    </span>
                  </div>
                  <div>
                    <span className="text-[#6E5D53] block">
                      {lang === "vi" ? "Voucher Sinh Nhật" : "Birthday Gift"}
                    </span>
                    <span className="text-sm font-black text-[#1E1B18]">
                      {isWishChuPreview ? "100.000đ" : "50.000đ"}
                    </span>
                  </div>
                </div>

                <div className="text-[11px] bg-[#FFF7FA] rounded-xl p-2.5 border border-[#FE82DE]/40 text-[#4A3B32] truncate">
                  <span className="font-bold text-[#1E1B18]">
                    {lang === "vi" ? "Món yêu thích: " : "Favorite Treat: "}
                  </span>
                  {memberCard ? memberCard.favoriteTreat : favoriteTreat}
                </div>
              </div>
            </div>

            {memberCard ? (
              <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                <button
                  type="button"
                  onClick={handleCopyCode}
                  className="px-4 py-2 rounded-full bg-white border border-[#FE82DE] text-xs font-black text-[#FF2E9B] hover:bg-[#FF2E9B] hover:text-white transition-colors inline-flex items-center gap-1.5"
                >
                  {copied ? (
                    <Check className="w-3.5 h-3.5" />
                  ) : (
                    <Copy className="w-3.5 h-3.5" />
                  )}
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
                  {lang === "vi"
                    ? "Cập nhật thông tin khác"
                    : "Register another member"}
                </button>
              </div>
            ) : (
              <p className="text-xs text-[#4A3B32] leading-relaxed text-center lg:text-left">
                {lang === "vi"
                  ? `Tặng ngay 10% OFF cho hóa đơn đầu tiên ở hạng Ode to Wish • Áp dụng tại ${BRAND_CONTACT.address} và trên hệ thống của Wish.`
                  : `Enjoy 10% OFF your first invoice as an Ode to Wish member—valid at ${BRAND_CONTACT.addressFullEn} and online at ${BRAND_CONTACT.website}.`}
              </p>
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
                  ? "Đăng Ký Thẻ Ode to Wish — Tích Điểm 10.000đ = 1 Point"
                  : "Register Ode to Wish & Earn 1 Point per 10,000 VND"}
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
                    placeholder={
                      lang === "vi" ? "VD: Nguyễn Minh Anh" : "e.g., Minh Anh"
                    }
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#E8D5DF] bg-white text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                  />
                </div>

                <div>
                  <label
                    htmlFor="club-phone"
                    className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1.5"
                  >
                    {lang === "vi"
                      ? "Số điện thoại chính chủ *"
                      : "Registered Phone Number *"}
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
                    {lang === "vi"
                      ? "Tháng sinh nhật (Nhận voucher)"
                      : "Birthday Month"}
                  </label>
                  <select
                    id="club-birth-month"
                    value={birthMonth}
                    onChange={(e) => setBirthMonth(e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#E8D5DF] bg-white text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                  >
                    {Array.from({ length: 12 }, (_, idx) => String(idx + 1)).map(
                      (m) => (
                        <option key={m} value={m}>
                          {lang === "vi" ? `Tháng ${m}` : `Month ${m}`}
                        </option>
                      )
                    )}
                  </select>
                </div>
              </div>

              <div>
                <label
                  htmlFor="club-fav-treat"
                  className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1.5"
                >
                  {lang === "vi"
                    ? "Món bánh WISH bạn yêu thích nhất"
                    : "Your Favorite WISH Treat"}
                </label>
                <select
                  id="club-fav-treat"
                  value={favoriteTreat}
                  onChange={(e) => setFavoriteTreat(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-[#E8D5DF] bg-white text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                >
                  {FAVORITE_TREAT_OPTIONS.map((item) => (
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
