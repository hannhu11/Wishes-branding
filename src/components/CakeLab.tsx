"use client";
import React, { useState, useRef } from "react";
import { ShoppingBag, Trash2, Share2, RotateCcw, Check } from "lucide-react";
import { useCart } from "@/context/CartContext";
import StoryCardModal, {
  PlacedSticker,
  StickerType,
  renderStickerIcon,
} from "@/components/StoryCardModal";
import { WishesStarIcon } from "@/components/icons/WishesIcons";

const CAKE_TEMPLATES = [
  {
    id: "cat-white",
    label: "Mèo Trắng Sao Hồng",
    enLabel: "White Star Cat",
    colorLabel: "Kem Trắng Sao Hồng",
    swatchBg: "linear-gradient(135deg, #FFFFFF 45%, #FFD3EE 100%)",
    imageSrc: "/assets/products/cake-cat-white.png",
  },
  {
    id: "cat-black",
    label: "Mèo Đen Tai Xoắn",
    enLabel: "Black Swirl Cat",
    colorLabel: "Kem Đen Tai Xoắn",
    swatchBg: "linear-gradient(135deg, #2B2826 50%, #FF2E9B 100%)",
    imageSrc: "/assets/products/cake-cat-black.png",
  },
  {
    id: "cat-star-cherry",
    label: "Mèo Sao Cherry",
    enLabel: "Cherry Star Cat",
    colorLabel: "Kem Trắng Cherry",
    swatchBg: "linear-gradient(135deg, #FFFDF8 45%, #FF4D8D 100%)",
    imageSrc: "/assets/products/cake-cat-star-white.jpg",
  },
  {
    id: "cat-rainbow",
    label: "Mèo Tie-Dye Nơ Hồng",
    enLabel: "Rainbow Bow Cat",
    colorLabel: "Tie-Dye Pastel",
    swatchBg: "linear-gradient(135deg, #FE82DE 0%, #FFF96D 50%, #00E5FF 100%)",
    imageSrc: "/assets/products/cake-cat-rainbow.jpg",
  },
  {
    id: "cat-glasses",
    label: "Mèo Kính Ngôi Sao",
    enLabel: "Star Glasses Cat",
    colorLabel: "Kem Vàng Ngôi Sao",
    swatchBg: "linear-gradient(135deg, #FFF96D 45%, #FE82DE 100%)",
    imageSrc: "/assets/products/cake-cat-glasses.jpg",
  },
];

const SIZES = [
  { id: "10cm", label: "10cm (Small Daily)", price: 125000 },
  { id: "12cm", label: "12cm (Big Cake)", price: 280000 },
  { id: "16cm", label: "16cm (Big Cake)", price: 390000 },
];

const FLAVORS = [
  { id: "cheesecake", label: "Cheesecake (Signature)" },
  { id: "tiramisu", label: "Tiramisu (Signature)" },
  { id: "red-velvet", label: "Red Velvet (Signature)" },
];

const FRAME_COLORS = [
  { id: "white", name: "Trắng Sữa", hex: "#FFFFFF" },
  { id: "pink", name: "Hồng Pastel", hex: "#FFD3EE" },
  { id: "cyan", name: "Xanh Ngọc", hex: "#ECFDFF" },
  { id: "yellow", name: "Vàng Nắng", hex: "#FFF96D" },
];

const STICKER_PALETTE: { type: StickerType; label: string }[] = [
  { type: "star-pink", label: "Sao Hồng" },
  { type: "star-cyan", label: "Sao Xanh" },
  { type: "star-lime", label: "Sao Lime" },
  { type: "bow", label: "Nơ Lụa" },
  { type: "candle", label: "Nến Điều Ước" },
  { type: "cherry", label: "Cherry" },
  { type: "house", label: "Ngôi Nhà" },
  { type: "heart", label: "Trái Tim Ren" },
];

export default function CakeLab() {
  const { addItem, openCart } = useCart();

  const [selectedCakeId, setSelectedCakeId] = useState(CAKE_TEMPLATES[0].id);
  const [selectedSizeId, setSelectedSizeId] = useState(SIZES[1].id);
  const [selectedFlavorId, setSelectedFlavorId] = useState(FLAVORS[0].id);
  const [frameColorId, setFrameColorId] = useState(FRAME_COLORS[1].id);
  const [recipientName, setRecipientName] = useState("");
  const [wishText, setWishText] = useState("Make a wish. Take a bite.");
  const [stickers, setStickers] = useState<PlacedSticker[]>([
    { id: "init-1", type: "star-pink", xPct: 18, yPct: 22 },
    { id: "init-2", type: "star-cyan", xPct: 82, yPct: 24 },
  ]);
  const [draggingId, setDraggingId] = useState<string | null>(null);
  const [storyOpen, setStoryOpen] = useState(false);
  const [addedFeedback, setAddedFeedback] = useState(false);
  const stageRef = useRef<HTMLDivElement>(null);

  const activeCake =
    CAKE_TEMPLATES.find((c) => c.id === selectedCakeId) || CAKE_TEMPLATES[0];
  const activeSize = SIZES.find((s) => s.id === selectedSizeId) || SIZES[1];
  const activeFlavor = FLAVORS.find((f) => f.id === selectedFlavorId) || FLAVORS[0];
  const activeFrame =
    FRAME_COLORS.find((f) => f.id === frameColorId) || FRAME_COLORS[1];

  const addSticker = (type: StickerType) => {
    const newSticker: PlacedSticker = {
      id: `stk-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      type,
      xPct: 24 + Math.random() * 52,
      yPct: 18 + Math.random() * 58,
    };
    setStickers((prev) => [...prev, newSticker]);
  };

  const handlePointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    if (!draggingId || !stageRef.current) return;
    const rect = stageRef.current.getBoundingClientRect();
    const xPct = Math.min(92, Math.max(8, ((e.clientX - rect.left) / rect.width) * 100));
    const yPct = Math.min(90, Math.max(10, ((e.clientY - rect.top) / rect.height) * 100));
    setStickers((prev) =>
      prev.map((s) => (s.id === draggingId ? { ...s, xPct, yPct } : s))
    );
  };

  const handleAddCustomOrder = () => {
    const note = `${activeSize.label} • Cốt ${activeFlavor.label} • ${stickers.length} sticker • Lời chúc: "${wishText || "Make a wish"}"`;
    addItem(
      {
        id: `custom-${activeCake.id}-${activeSize.id}-${activeFlavor.id}`,
        name: `Custom Cake: ${activeCake.label}`,
        nameEn: activeCake.enLabel,
        category: "custom",
        price: activeSize.price,
        imageSrc: activeCake.imageSrc,
      },
      1,
      note
    );
    setAddedFeedback(true);
    setTimeout(() => setAddedFeedback(false), 1800);
    openCart();
  };

  return (
    <section
      id="custom-studio"
      aria-label="Đặt Bánh & Thiệp Điều Ước WISH"
      className="w-full max-w-[1380px] mx-auto px-4 sm:px-6 lg:px-10 py-8"
    >
      {/* Editorial Studio Header */}
      <div className="text-center max-w-2xl mx-auto mb-10 space-y-2.5">
        <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-[#FFEAF6] border border-[#FE82DE] text-[11px] font-black uppercase tracking-wider text-[#FF2E9B]">
          <WishesStarIcon size={13} className="text-[#FF2E9B] shrink-0" />
          <span>Tiệm Bánh Thủ Công WISH</span>
        </div>

        <h1 className="font-sans font-black text-4xl sm:text-5xl text-[#FF2E9B] tracking-tight">
          Đặt Bánh
        </h1>

        <p className="text-xs sm:text-sm text-[#4A3B32] leading-relaxed">
          Chọn màu bánh, kích thước, cốt bánh yêu thích, thêm hoa văn &amp; viết lời chúc lên thiệp điều ước riêng của bạn.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* LEFT COLUMN: 2D Interactive Sticker & Wish Card Canvas */}
        <div className="lg:col-span-6 space-y-4">
          <div
            ref={stageRef}
            onPointerMove={handlePointerMove}
            onPointerUp={() => setDraggingId(null)}
            onPointerLeave={() => setDraggingId(null)}
            className="relative w-full aspect-square max-h-[500px] rounded-3xl border-2 border-[#FE82DE] shadow-editorial overflow-hidden flex flex-col items-center justify-center p-6 select-none touch-none"
            style={{ backgroundColor: activeFrame.hex }}
          >
            {/* Dashed inner frame */}
            <div className="absolute inset-4 rounded-2xl border-2 border-dashed border-[#FF2E9B]/35 pointer-events-none" />

            {/* Top Badge */}
            <div className="absolute top-6 left-6 z-10 px-3 py-1 rounded-full bg-white/95 border border-[#FE82DE] text-[10px] font-black text-[#1E1B18] shadow-xs">
              {activeSize.label} • {activeFlavor.label.split(" (")[0]}
            </div>

            {/* Real Cake Photo */}
            <div className="relative w-64 h-64 sm:w-72 sm:h-72 flex items-center justify-center pointer-events-none">
              {activeCake.imageSrc ? (
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={activeCake.imageSrc}
                  alt={activeCake.label}
                  className={`w-full h-full ${
                    activeCake.imageSrc.endsWith(".png")
                      ? "object-contain drop-shadow-[0_18px_22px_rgba(30,27,24,0.2)]"
                      : "object-cover rounded-3xl border-4 border-white shadow-lg"
                  }`}
                />
              ) : null}
            </div>

            {/* Live Wish Ribbon Caption */}
            <div className="relative z-10 mt-3 px-5 py-2 rounded-2xl bg-white/95 border border-[#FE82DE] text-center max-w-xs shadow-sm pointer-events-none">
              {recipientName.trim() && (
                <p className="text-[10px] font-black uppercase tracking-wider text-[#FF2E9B]">
                  Thân gửi {recipientName}
                </p>
              )}
              <p className="text-xs sm:text-sm font-bold italic text-[#1E1B18] line-clamp-2">
                &ldquo;{wishText || "Make a wish. Take a bite."}&rdquo;
              </p>
            </div>

            {/* Draggable 2D Stickers Layer */}
            {stickers.map((stk) => (
              <button
                key={stk.id}
                type="button"
                onPointerDown={(e) => {
                  e.stopPropagation();
                  setDraggingId(stk.id);
                  try {
                    stageRef.current?.setPointerCapture(e.pointerId);
                  } catch {
                    // ignore capture unsupported
                  }
                }}
                onDoubleClick={() =>
                  setStickers((prev) => prev.filter((item) => item.id !== stk.id))
                }
                title="Kéo để di chuyển • Nhấn đúp để xóa sticker"
                aria-label={`Sticker ${stk.type}`}
                className="absolute z-20 p-1.5 rounded-full bg-white/75 hover:bg-white border border-[#FE82DE]/60 shadow-sm cursor-grab active:cursor-grabbing transition-transform hover:scale-110"
                style={{
                  left: `${stk.xPct}%`,
                  top: `${stk.yPct}%`,
                  transform: "translate(-50%, -50%)",
                }}
              >
                {renderStickerIcon(stk.type, 26)}
              </button>
            ))}
          </div>

          {/* Canvas Hint & Actions */}
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#4A3B32]">
            <span>
              Kéo sticker trên khung bánh để sắp xếp • Nhấn đúp sticker để gỡ bỏ.
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setStickers([])}
                className="px-3 py-1.5 rounded-full wishes-btn-outline text-[11px] inline-flex items-center gap-1"
              >
                <Trash2 className="w-3.5 h-3.5" />
                <span>Xóa Sticker</span>
              </button>
              <button
                type="button"
                onClick={() =>
                  setStickers([
                    { id: "reset-1", type: "star-pink", xPct: 18, yPct: 22 },
                    { id: "reset-2", type: "star-cyan", xPct: 82, yPct: 24 },
                  ])
                }
                className="px-3 py-1.5 rounded-full wishes-btn-outline text-[11px] inline-flex items-center gap-1"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Mặc định</span>
              </button>
            </div>
          </div>
        </div>

        {/* RIGHT COLUMN: Controls & Customizer Panel */}
        <div className="lg:col-span-6 bg-white rounded-3xl border-2 border-[#FE82DE]/60 p-5 sm:p-6 shadow-editorial space-y-5">
          {/* Step 1: Choose Cake Color Swatch */}
          <div>
            <p className="text-xs font-black uppercase tracking-wider text-[#1E1B18] mb-3">
              1. Chọn Màu Bánh
            </p>
            <div className="flex flex-wrap items-center gap-3.5">
              {CAKE_TEMPLATES.map((cake) => {
                const active = cake.id === selectedCakeId;
                return (
                  <button
                    key={cake.id}
                    type="button"
                    onClick={() => setSelectedCakeId(cake.id)}
                    title={cake.colorLabel}
                    aria-label={cake.colorLabel}
                    aria-pressed={active}
                    className={`relative w-14 h-14 rounded-full p-1 transition-all flex items-center justify-center ${
                      active
                        ? "ring-2 ring-[#FF2E9B] ring-offset-2 scale-105 bg-[#FFEAF6]"
                        : "border border-[#1E1B18]/15 hover:border-[#FF2E9B] bg-white hover:scale-105"
                    }`}
                  >
                    <span
                      className="w-full h-full rounded-full overflow-hidden border border-[#1E1B18]/10 block"
                      style={{ background: cake.swatchBg }}
                    >
                      {cake.imageSrc ? (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img
                          src={cake.imageSrc}
                          alt={cake.colorLabel}
                          className={`w-full h-full ${
                            cake.imageSrc.endsWith(".png")
                              ? "object-contain p-1"
                              : "object-cover"
                          }`}
                        />
                      ) : null}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Step 2: Size & Flavor */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <p className="text-xs font-black uppercase tracking-wider text-[#1E1B18] mb-2">
                2. Kích Thước (Size)
              </p>
              <div className="space-y-1.5">
                {SIZES.map((s) => (
                  <button
                    key={s.id}
                    type="button"
                    onClick={() => setSelectedSizeId(s.id)}
                    className={`w-full px-3 py-2 rounded-xl border text-xs font-bold flex items-center justify-between transition-colors ${
                      s.id === selectedSizeId
                        ? "bg-[#FF2E9B] border-[#FF2E9B] text-white"
                        : "bg-white border-[#1E1B18]/15 text-[#1E1B18] hover:border-[#FF2E9B]"
                    }`}
                  >
                    <span>{s.label}</span>
                    <span>{s.price.toLocaleString("vi-VN")}đ</span>
                  </button>
                ))}
              </div>
            </div>

            <div>
              <p className="text-xs font-black uppercase tracking-wider text-[#1E1B18] mb-2">
                3. Cốt Bánh Signature
              </p>
              <div className="space-y-1.5">
                {FLAVORS.map((fl) => (
                  <button
                    key={fl.id}
                    type="button"
                    onClick={() => setSelectedFlavorId(fl.id)}
                    className={`w-full px-3 py-2 rounded-xl border text-xs font-bold text-left transition-colors ${
                      fl.id === selectedFlavorId
                        ? "bg-[#00E5FF] border-[#1E1B18] text-[#1E1B18]"
                        : "bg-white border-[#1E1B18]/15 text-[#1E1B18] hover:border-[#00E5FF]"
                    }`}
                  >
                    {fl.label}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Step 4: Patterns & Cake Colors */}
          <div>
            <p className="text-xs font-black uppercase tracking-wider text-[#1E1B18] mb-2">
              4. Thêm Hoa Văn &amp; Màu Bánh Bạn Muốn
            </p>
            <div className="flex flex-wrap items-center gap-2 mb-3">
              {FRAME_COLORS.map((fc) => (
                <button
                  key={fc.id}
                  type="button"
                  onClick={() => setFrameColorId(fc.id)}
                  aria-label={`Chọn màu khung ${fc.name}`}
                  className={`px-3 py-1.5 rounded-full border text-[11px] font-bold flex items-center gap-1.5 ${
                    fc.id === frameColorId
                      ? "border-[#1E1B18] ring-2 ring-[#FF2E9B]"
                      : "border-[#1E1B18]/20"
                  }`}
                >
                  <span
                    className="w-3.5 h-3.5 rounded-full border border-[#1E1B18]/30"
                    style={{ backgroundColor: fc.hex }}
                  />
                  <span>{fc.name}</span>
                </button>
              ))}
            </div>

            <div className="grid grid-cols-4 gap-2">
              {STICKER_PALETTE.map((st) => (
                <button
                  key={st.type}
                  type="button"
                  onClick={() => addSticker(st.type)}
                  className="p-2 rounded-2xl bg-[#FFF6FB] hover:bg-[#FFEAF6] border border-[#FE82DE]/50 hover:border-[#FF2E9B] flex flex-col items-center gap-1 transition-transform hover:-translate-y-0.5"
                >
                  {renderStickerIcon(st.type, 22)}
                  <span className="text-[10px] font-bold text-[#1E1B18]">
                    + {st.label}
                  </span>
                </button>
              ))}
            </div>
          </div>

          {/* Step 5: Wish Message */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                Người nhận thiệp
              </label>
              <input
                type="text"
                maxLength={24}
                value={recipientName}
                onChange={(e) => setRecipientName(e.target.value)}
                placeholder="VD: Minh Anh / Chính Mình"
                className="w-full px-3 py-2 rounded-xl border border-[#1E1B18]/20 text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                Lời chúc điều ước
              </label>
              <input
                type="text"
                maxLength={45}
                value={wishText}
                onChange={(e) => setWishText(e.target.value)}
                placeholder="Make a wish. Take a bite."
                className="w-full px-3 py-2 rounded-xl border border-[#1E1B18]/20 text-xs font-bold text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
              />
            </div>
          </div>

          {/* Final Price & Actions */}
          <div className="pt-4 border-t border-[#FE82DE]/40 flex flex-col sm:flex-row items-center justify-between gap-3">
            <div>
              <span className="text-[11px] text-[#4A3B32] block">
                Tổng cấu hình bánh Custom:
              </span>
              <span className="text-2xl font-black text-[#FF2E9B]">
                {activeSize.price.toLocaleString("vi-VN")} VNĐ
              </span>
            </div>

            <div className="flex flex-wrap items-center gap-2 w-full sm:w-auto">
              <button
                type="button"
                onClick={() => setStoryOpen(true)}
                className="flex-1 sm:flex-initial px-4 py-3 rounded-full wishes-btn-cyan text-xs font-black inline-flex items-center justify-center gap-1.5 border border-[#1E1B18]/15"
              >
                <Share2 className="w-4 h-4" />
                <span>Xuất Thiệp 9:16</span>
              </button>

              <button
                type="button"
                onClick={handleAddCustomOrder}
                className="flex-1 sm:flex-initial px-5 py-3 rounded-full wishes-btn-pink text-xs font-black inline-flex items-center justify-center gap-1.5 shadow-pink"
              >
                {addedFeedback ? (
                  <>
                    <Check className="w-4 h-4" />
                    <span>Đã Thêm!</span>
                  </>
                ) : (
                  <>
                    <ShoppingBag className="w-4 h-4" />
                    <span>Đặt Bánh Này</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      <StoryCardModal
        isOpen={storyOpen}
        onClose={() => setStoryOpen(false)}
        cakeDetails={{
          cakeLabel: activeCake.label,
          imageSrc: activeCake.imageSrc,
          sizeLabel: activeSize.label,
          flavorLabel: activeFlavor.label,
          frameColor: activeFrame.hex,
          frameName: activeFrame.name,
          recipientName,
          wishText,
          price: activeSize.price,
          stickers,
        }}
      />
    </section>
  );
}
