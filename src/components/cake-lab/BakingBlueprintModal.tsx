import React from "react";
import {
  FileText,
  Ruler,
  Layers,
  Thermometer,
  Scissors,
  CheckCircle,
  Download,
  Printer,
  ShieldCheck,
  Compass,
  Award,
  Type,
  Package,
  Camera,
  X,
} from "lucide-react";
import {
  CakeShape,
  SpongeType,
  GeleeType,
  MousseType,
  FrostingFinish,
  PipingStyle,
  PipingPosition,
  ToppingConfig,
  AccessoryItem,
  TypographyState,
  SPONGE_OPTIONS,
  GELEE_OPTIONS,
  MOUSSE_OPTIONS,
  FROSTING_PALETTE,
  PIPING_STYLES,
  ACCESSORY_CATALOG,
  FONT_OPTIONS,
} from "./types";

interface BlueprintLineItem {
  id: string;
  name: string;
  count: number;
  totalPrice: number;
  unitPrice: number;
}

export interface CapturedBlueprintPhotos {
  topDown?: string;
  front?: string;
  iso?: string;
  profile?: string;
}

interface BlueprintModalProps {
  isOpen: boolean;
  onClose: () => void;
  shape: CakeShape;
  size: number;
  dailyPortion?: 1 | 3 | 6;
  sponge: SpongeType;
  gelee: GeleeType;
  mousse: MousseType;
  finish: FrostingFinish;
  frostingColor: string;
  pipingStyle: PipingStyle;
  pipingColor: string;
  pipingPosition?: PipingPosition;
  toppings?: ToppingConfig;
  accessories?: AccessoryItem[];
  typography?: TypographyState;
  customerName: string;
  wishText: string;
  handwrittenText?: string;
  aestheticScore: number;
  estimatedPrice?: string;
  lineItems?: BlueprintLineItem[];
  blueprintPhotos?: CapturedBlueprintPhotos | null;
}

export default function BakingBlueprintModal({
  isOpen,
  onClose,
  shape,
  size,
  dailyPortion = 1,
  sponge,
  gelee,
  mousse,
  finish,
  frostingColor,
  pipingStyle,
  pipingColor,
  pipingPosition = "dual-rim",
  toppings,
  accessories,
  typography,
  customerName,
  wishText,
  handwrittenText,
  aestheticScore,
  estimatedPrice,
  lineItems = [],
  blueprintPhotos,
}: BlueprintModalProps) {
  const [specCode, setSpecCode] = React.useState("102401");

  React.useEffect(() => {
    if (isOpen) {
      setSpecCode(Date.now().toString().slice(-6));
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const isDailyPastry =
    shape === "cookie" ||
    shape === "cookie-bear" ||
    shape === "croissant" ||
    shape === "croissant-bow" ||
    shape === "cinnamon-roll" ||
    shape === "egg-tart";

  const spongeObj = SPONGE_OPTIONS.find((s) => s.id === sponge);
  const geleeObj = GELEE_OPTIONS.find((g) => g.id === gelee);
  const mousseObj = MOUSSE_OPTIONS.find((m) => m.id === mousse);
  const colorObj = FROSTING_PALETTE.find((c) => c.hex === frostingColor);
  const pipingObj = PIPING_STYLES.find((p) => p.id === pipingStyle);

  // Parse accessories
  const accessoryLines: string[] = [];
  if (accessories && accessories.length > 0) {
    accessories.forEach((item) => {
      const entry = ACCESSORY_CATALOG.find((cat) => cat.type === item.type);
      const name = entry?.name || item.type;
      const layoutLabel =
        item.layout === "center"
          ? "Tâm bánh"
          : item.layout === "ring"
          ? "Vòng tròn rim"
          : item.layout === "corners"
          ? "4 góc"
          : item.layout === "front-arc"
          ? "Vòng cung mặt trước"
          : item.layout === "scatter"
          ? "Rải ngẫu hứng"
          : "Tùy biến";
      accessoryLines.push(`${item.count}× ${name} (${layoutLabel})`);
    });
  } else if (toppings) {
    if (toppings.cherry) accessoryLines.push("1× Quả Cherry đỏ bóng cuống cong");
    if (toppings.strawberry) accessoryLines.push("4× Dâu tây tươi đọng sương");
    if (toppings.sprinkles) accessoryLines.push("Kẹo cốm ngọc trai pastel rải đều");
    if (toppings.ribbonBow) accessoryLines.push("1× Nơ lụa satin xanh baby (Signature Pastry)");
    if (toppings.spiralCandle) accessoryLines.push("1× Nến xoắn ốc pastel");
    if (toppings.crown) accessoryLines.push("1× Vương miện giấy sinh nhật hoàng gia (Signature Pastry)");
    if (toppings.enamelPin) accessoryLines.push("1× Huy hiệu kim loại mạ vàng Enamel Pin (Signature Pastry)");
  }

  const pipingPositionLabel =
    pipingPosition === "dual-rim"
      ? "Cả viền đỉnh & chân đế (Dual-Rim Lambeth)"
      : pipingPosition === "top-only"
      ? "Chỉ viền đỉnh bánh (Top Rim Only)"
      : pipingPosition === "full-lambeth-swag"
      ? "Full Lambeth Swag (Ren đỉnh, chân đế & rèm võng quý tộc)"
      : "Tiêu chuẩn";

  const fontObj = FONT_OPTIONS.find((f) => f.id === typography?.font);
  const finalWishMessage = isDailyPastry
    ? wishText || "Make a Wish"
    : typography?.text || handwrittenText || wishText || "Nguyện điều ngọt ngào nhất";

  const shapeTitle =
    shape === "round"
      ? "Tròn Cổ Điển (Classic Round)"
      : shape === "heart"
      ? "Trái Tim Wonky (Harajuku Heart)"
      : shape === "rectangle"
      ? "Chữ Nhật Baroque (Sheet Cake)"
      : shape === "two-tier"
      ? "Hoàng Gia 2 Tầng Lệch (Royal 2-Tier Castle)"
      : shape === "cat-y2k"
      ? "Mèo Y2K Đeo Kính (Y2K Kitty Glasses Cake - Signature Pastry)"
      : shape === "puppy-bow"
      ? "Cún Puppy Nơ Xanh (Harajuku Ribbon Puppy - Signature Pastry)"
      : shape === "bunny-bow"
      ? "Thỏ Harajuku Tai Dài Đính Nơ (Harajuku Bunny Bow Cake)"
      : shape === "bear-face"
      ? "Gấu Bento Hàn Quốc Mặt Tròn (Korean Bento Bear Cake)"
      : shape === "cookie" || shape === "cookie-bear"
      ? "Bánh Quy Gấu Mềm Đắp Chăn (Artisanal Cookie Bear)"
      : shape === "croissant" || shape === "croissant-bow"
      ? "Croissant Bơ Pháp Thắt Nơ Lụa (French Butter Croissant)"
      : shape === "cinnamon-roll"
      ? "Cinnamon Roll Quế Chảy (Signature Cinnamon Glaze)"
      : shape === "egg-tart"
      ? "Tart Trứng Custard Bồ Đào Nha (Pastéis de Nata)"
      : String(shape).toUpperCase();

  const dimensionSpec = isDailyPastry
    ? shape === "croissant" || shape === "croissant-bow"
      ? "130 × 85 mm (Cao 55 mm)"
      : shape === "cinnamon-roll"
      ? "Ø 110 mm (Cao 55 mm)"
      : shape === "egg-tart"
      ? "Ø 85 mm (Cao 38 mm)"
      : "110 × 80 mm (Dày 18 mm)"
    : shape === "two-tier"
    ? `Đế Ø ${size * 10} mm + Ngọn Ø ${Math.round(size * 6)} mm`
    : `Ø ${size * 10} mm (Dung sai cho phép ±5mm)`;

  const heightSpec = isDailyPastry
    ? "Chuẩn bánh nướng lò mỗi sáng"
    : shape === "two-tier"
    ? "190 mm (2 Tầng Cung Đình + 4 Trụ Dowel)"
    : "110 mm (Cốt bánh 90mm + Bông kem đỉnh 20mm)";

  const finishLabel =
    finish === "rustic-buttercream"
      ? "Kem Bơ Gợn Dao Mộc (Rustic Buttercream)"
      : finish === "mirror-glaze"
      ? "Thạch Tráng Gương Thủy Tinh (Mirror Glaze)"
      : finish === "velvet-spray"
      ? "Phun Nhung Tuyết Mịn (Velvet Spray)"
      : finish === "airbrush-stars"
      ? "Xịt Sơn Ngôi Sao Y2K (Airbrush Stars)"
      : finish === "ombre-gradient"
      ? "Loang Màu Ombré 2 Tầng Nghệ Thuật"
      : finish === "holographic-glitter"
      ? "Ánh Kim Tuyến Y2K Lấp Lánh (Holographic Glitter)"
      : finish === "jelly-glass"
      ? "Thạch Jelly Thủy Tinh Căng Bóng (Jelly Glass)"
      : String(finish).replace("-", " ").toUpperCase();

  const handleDownload = () => {
    const html = `<!doctype html><html lang="vi"><head><meta charset="utf-8"/><title>Wishes Baking Blueprint ${specCode}</title><style>body{font-family:system-ui,-apple-system,sans-serif;max-width:860px;margin:32px auto;padding:24px;color:#544013;background:#FFF9F5}h1{color:#ED3995;margin:0 0 4px}table{width:100%;border-collapse:collapse;margin-top:16px;background:#fff;border-radius:12px;overflow:hidden}td,th{padding:10px 14px;border-bottom:1px solid #f0e4d8;text-align:left;font-size:13px}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin:16px 0}.grid img{width:100%;border-radius:12px;border:1px solid #ead8c7;background:#fff}</style></head><body><h1>WISHES HAUTE PÂTISSERIE — HỒ SƠ GIA CÔNG BÁNH</h1><p><strong>Mã bản vẽ:</strong> #${specCode} • <strong>Tổng chi phí:</strong> ${estimatedPrice}</p>${
      blueprintPhotos
        ? `<div class="grid">${blueprintPhotos.front ? `<img src="${blueprintPhotos.front}" alt="Front"/>` : ""}${blueprintPhotos.iso ? `<img src="${blueprintPhotos.iso}" alt="Iso"/>` : ""}${blueprintPhotos.topDown ? `<img src="${blueprintPhotos.topDown}" alt="Top"/>` : ""}${blueprintPhotos.profile ? `<img src="${blueprintPhotos.profile}" alt="Profile"/>` : ""}</div>`
        : ""
    }<table><tr><th>Hạng mục</th><th>Thông số chế tác</th></tr><tr><td>Hình thái & Kích thước</td><td>${shapeTitle} • ${dimensionSpec} (${heightSpec})</td></tr><tr><td>Bề mặt & Màu sắc</td><td>${finishLabel} • Kem ${frostingColor} • Viền ${pipingColor}</td></tr><tr><td>Lời chúc trên bánh / thiệp</td><td>${finalWishMessage}</td></tr></table></body></html>`;
    const blob = new Blob([html], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `wishes-blueprint-${specCode.toLowerCase()}.html`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/65 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="relative w-full max-w-4xl rounded-3xl bg-white p-6 sm:p-8 shadow-2xl border-4 border-wishes-blue/50 flex flex-col max-h-[92vh] overflow-y-auto font-sans">
        {/* Close Button */}
        <button
          onClick={onClose}
          className="absolute top-5 right-5 w-8 h-8 rounded-full bg-stone-100 hover:bg-stone-200 flex items-center justify-center text-wishes-chocolate font-bold transition-colors"
          aria-label="Đóng bản vẽ"
        >
          <X className="w-4 h-4" />
        </button>

        {/* Blueprint Title Header */}
        <div className="flex items-start sm:items-center justify-between gap-4 pb-5 border-b border-wishes-chocolate/15">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-wishes-blue/30 flex items-center justify-center text-wishes-chocolate flex-shrink-0">
              <FileText className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-[10px] uppercase font-bold tracking-widest text-wishes-cherry bg-wishes-pink/30 px-2 py-0.5 rounded-full">
                  Baking Production Blueprint 1:1
                </span>
                <span className="text-[10px] text-stone-500 font-mono">SPEC-WISHES-{specCode}</span>
                {estimatedPrice && (
                  <span className="text-[10px] font-serif font-black text-white bg-wishes-cherry px-2.5 py-0.5 rounded-full shadow-2xs">
                    {estimatedPrice}
                  </span>
                )}
              </div>
              <h3 className="text-xl sm:text-2xl font-serif-swash font-bold text-wishes-chocolate mt-0.5">
                Hồ Sơ Kỹ Thuật Gia Công Bánh Thủ Công
              </h3>
              <p className="text-xs text-wishes-chocolate/70">
                Tiêu chuẩn thi công xưởng bánh Wishes • Liên thông Khách hàng ⇄ Thợ làm bánh
              </p>
            </div>
          </div>

          {/* Wishes Quality Seal */}
          <div className="hidden sm:flex flex-col items-center bg-amber-50 p-2.5 rounded-2xl border border-amber-300 text-center">
            <Award className="w-5 h-5 text-amber-700 mb-0.5" />
            <span className="text-[8px] font-bold uppercase text-amber-900 tracking-wider">
              Wishes Certified
            </span>
            <span className="text-[11px] font-serif font-black text-amber-800">{aestheticScore}/100</span>
          </div>
        </div>

        {/* --- 4-ANGLE WORKSHOP PHOTO SPECIFICATION (BẢN VẼ GIA CÔNG 4 GÓC 1:1) --- */}
        {blueprintPhotos && (
          <div className="my-5 p-4 rounded-3xl bg-stone-50/90 border-2 border-wishes-blue/50 shadow-sm">
            <div className="flex items-center justify-between mb-3 pb-2 border-b border-stone-200">
              <div className="flex items-center gap-2">
                <Camera className="w-4 h-4 text-wishes-cherry" />
                <span className="text-xs font-bold uppercase tracking-wider text-wishes-chocolate">
                  Hồ Sơ Ảnh Chụp Thực Tế 4 Góc Kỹ Thuật Cho Thợ Bánh (4-Angle Workshop Sheet)
                </span>
              </div>
              <span className="text-[10px] text-stone-500 font-mono bg-white px-2 py-0.5 rounded-full border border-stone-200">
                1:1 Real-time Captured
              </span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {/* Angle 1: Top-down */}
              <div className="rounded-2xl border border-stone-200 bg-white p-2 flex flex-col items-center shadow-xs">
                <div className="w-full aspect-square rounded-xl overflow-hidden bg-stone-100/70 flex items-center justify-center border border-stone-200/60 relative group">
                  {blueprintPhotos.topDown ? (
                    <img src={blueprintPhotos.topDown} alt="Góc Trên Xuống (90°)" className="w-full h-full object-contain hover:scale-105 transition-transform" />
                  ) : (
                    <div className="text-[10px] text-stone-400">Đang tạo ảnh...</div>
                  )}
                  <span className="absolute bottom-1 right-1 text-[8px] font-mono bg-black/60 text-white px-1.5 py-0.5 rounded">90° Top</span>
                </div>
                <div className="mt-2 text-center">
                  <div className="text-[10.5px] font-bold text-wishes-chocolate">1. Từ Trên Xuống</div>
                  <div className="text-[9px] text-stone-500">Định vị bắt chữ & kẹo cốm</div>
                </div>
              </div>

              {/* Angle 2: Front elevation */}
              <div className="rounded-2xl border border-stone-200 bg-white p-2 flex flex-col items-center shadow-xs">
                <div className="w-full aspect-square rounded-xl overflow-hidden bg-stone-100/70 flex items-center justify-center border border-stone-200/60 relative group">
                  {blueprintPhotos.front ? (
                    <img src={blueprintPhotos.front} alt="Góc Chính Diện (0°)" className="w-full h-full object-contain hover:scale-105 transition-transform" />
                  ) : (
                    <div className="text-[10px] text-stone-400">Đang tạo ảnh...</div>
                  )}
                  <span className="absolute bottom-1 right-1 text-[8px] font-mono bg-black/60 text-white px-1.5 py-0.5 rounded">0° Front</span>
                </div>
                <div className="mt-2 text-center">
                  <div className="text-[10.5px] font-bold text-wishes-chocolate">2. Chính Diện</div>
                  <div className="text-[9px] text-stone-500">Tỷ lệ tầng & nơ ruy-băng</div>
                </div>
              </div>

              {/* Angle 3: Isometric */}
              <div className="rounded-2xl border border-stone-200 bg-white p-2 flex flex-col items-center shadow-xs">
                <div className="w-full aspect-square rounded-xl overflow-hidden bg-stone-100/70 flex items-center justify-center border border-stone-200/60 relative group">
                  {blueprintPhotos.iso ? (
                    <img src={blueprintPhotos.iso} alt="Góc Nghiêng 45°" className="w-full h-full object-contain hover:scale-105 transition-transform" />
                  ) : (
                    <div className="text-[10px] text-stone-400">Đang tạo ảnh...</div>
                  )}
                  <span className="absolute bottom-1 right-1 text-[8px] font-mono bg-black/60 text-white px-1.5 py-0.5 rounded">45° Iso</span>
                </div>
                <div className="mt-2 text-center">
                  <div className="text-[10.5px] font-bold text-wishes-chocolate">3. Nghiêng Mỹ Thuật</div>
                  <div className="text-[9px] text-stone-500">Độ nổi kem & phối cảnh</div>
                </div>
              </div>

              {/* Angle 4: Profile */}
              <div className="rounded-2xl border border-stone-200 bg-white p-2 flex flex-col items-center shadow-xs">
                <div className="w-full aspect-square rounded-xl overflow-hidden bg-stone-100/70 flex items-center justify-center border border-stone-200/60 relative group">
                  {blueprintPhotos.profile ? (
                    <img src={blueprintPhotos.profile} alt="Góc Hông Trái" className="w-full h-full object-contain hover:scale-105 transition-transform" />
                  ) : (
                    <div className="text-[10px] text-stone-400">Đang tạo ảnh...</div>
                  )}
                  <span className="absolute bottom-1 right-1 text-[8px] font-mono bg-black/60 text-white px-1.5 py-0.5 rounded">Profile</span>
                </div>
                <div className="mt-2 text-center">
                  <div className="text-[10.5px] font-bold text-wishes-chocolate">4. Góc Hông & Mặt Cắt</div>
                  <div className="text-[9px] text-stone-500">Viền ren & thắt nơ hông</div>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* 4 Technical Columns */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 my-6">
          {/* 1. Geometric Specs */}
          <div className="p-4 rounded-2xl bg-wishes-cream/40 border border-wishes-chocolate/10 space-y-2 text-xs">
            <div className="font-bold text-wishes-cherry flex items-center gap-1.5">
              <Ruler className="w-4 h-4" />
              <span>1. THÔNG SỐ HÌNH HỌC & CỐT BÁNH</span>
            </div>
            <div className="text-wishes-chocolate/85 space-y-1">
              <div>• Hình thái bánh: <strong>{shapeTitle}</strong></div>
              {isDailyPastry && (
                <div>• Khẩu phần đặt: <strong>{dailyPortion === 1 ? "1 cái" : `Set ${dailyPortion} cái`}</strong></div>
              )}
              <div>• Kích thước: <strong>{dimensionSpec}</strong></div>
              <div>• Chiều cao tổng thể: <strong>{heightSpec}</strong></div>
              <div>• Trọng lượng dự kiến: <strong>~{isDailyPastry ? 120 * dailyPortion : size * 70} gram</strong></div>
              <div>• Đế lót bánh: <strong>Giấy bồi ép cứng 350gsm phủ màng chống trượt</strong></div>

              {!isDailyPastry && (shape === "two-tier" || size >= 20 || shape === "rectangle") && (
                <div className="mt-2 p-2 rounded-xl bg-amber-100/80 border border-amber-300 text-[10.5px] text-amber-950 font-medium space-y-0.5">
                  <div className="font-bold text-amber-900 flex items-center gap-1">
                    <ShieldCheck className="w-3.5 h-3.5 text-amber-700 flex-shrink-0" />
                    <span>Gia Cố Kết Cấu Bánh Nhiều Tầng &amp; Cỡ Lớn:</span>
                  </div>
                  <div>• 4 cọc dowel gỗ sồi thực phẩm Ø6mm trung tâm + Đế lót tầng cứng</div>
                  <div>• Khóa cốt bánh tầng đáy vững chắc chống sụt lún khi giao nhận qua shipper</div>
                </div>
              )}
            </div>
          </div>

          {/* 2. Color & Flavor Palette */}
          <div className="p-4 rounded-2xl bg-wishes-cream/40 border border-wishes-chocolate/10 space-y-2 text-xs">
            <div className="font-bold text-wishes-cherry flex items-center gap-1.5">
              <Layers className="w-4 h-4" />
              <span>{isDailyPastry ? "2. NGUYÊN LIỆU BƠ SỮA & LỚP PHỦ" : "2. MÃ MÀU THỰC PHẨM & KỸ THUẬT PHỦ KEM"}</span>
            </div>
            {isDailyPastry ? (
              <div className="text-wishes-chocolate/85 space-y-1">
                <div>• Bơ sử dụng: <strong>Bơ Pháp Échiré AOP nguyên chất</strong></div>
                <div>• Lớp phủ đặc trưng: <strong>{shape === "croissant" || shape === "croissant-bow" ? "Egg-wash vàng giòn + Nơ lụa satin" : shape === "cinnamon-roll" ? "Kem phô mai Mascarpone & cốm sao" : shape === "egg-tart" ? "Đường caramen nướng lửa mặt" : "Gối kem đường & tạo hình gấu Valrhona"}</strong></div>
                <div>• Bảo quản khuyên dùng: <strong>Thưởng thức ngon nhất trong 24h</strong></div>
              </div>
            ) : (
              <div className="text-wishes-chocolate/85 space-y-1">
                <div>
                  • Kem phủ chính: <strong>{colorObj?.pantone || "Pantone 189 C"}</strong> ({frostingColor})
                </div>
                <div className="text-[11px] text-stone-600 pl-2">↳ Hương vị: {colorObj?.flavorExtract || "Vani Bourbon"}</div>
                <div>• Kiểu hoàn thiện: <strong>{finishLabel}</strong></div>
                <div>• Kem viền ren: <strong>Pantone 705 C</strong> (Trắng bơ Mascarpone)</div>
                <div>• Đui bắt kem: <strong>{pipingObj?.name}</strong></div>
                <div>• Vị trí bắt kem: <strong>{pipingPositionLabel}</strong></div>
              </div>
            )}
          </div>

          {/* 3. Layer Anatomy Cutaway Spec */}
          <div className="p-4 rounded-2xl bg-wishes-cream/40 border border-wishes-chocolate/10 space-y-2 text-xs">
            <div className="font-bold text-wishes-cherry flex items-center gap-1.5">
              <Scissors className="w-4 h-4" />
              <span>{isDailyPastry ? "3. KỸ THUẬT NƯỚNG LÒ THỦ CÔNG" : "3. KẾT CẤU BÓC TÁCH 5 LỚP (INTERNAL LAYERING)"}</span>
            </div>
            {isDailyPastry ? (
              <div className="text-wishes-chocolate/85 space-y-1">
                <div>• Thời gian ủ bột: <strong>Ủ lạnh chậm 48 giờ ở 4°C</strong></div>
                <div>• Nhiệt độ nướng: <strong>{shape === "egg-tart" ? "230°C • 18 phút (caramen mặt)" : "185°C • 16–20 phút (nướng đối lưu)"}</strong></div>
                <div>• Kết cấu lõi: <strong>{shape === "croissant" || shape === "croissant-bow" ? "27 lớp cán ngàn lá (Alvéolage tổ ong)" : shape === "cinnamon-roll" ? "Brioche xoắn mềm ẩm thơm quế Ceylon" : shape === "egg-tart" ? "Vỏ ngàn lớp ôm nhân custard vani lỏng mịn" : "Bánh quy bơ Pháp giòn nhẹ"}</strong></div>
              </div>
            ) : (
              <div className="text-wishes-chocolate/85 space-y-1">
                <div>• L5 (Đỉnh): <strong>15mm</strong> Kem phủ hoàn thiện ({finish})</div>
                <div>• L4: <strong>25mm</strong> {mousseObj?.name} ({mousseObj?.bloomStrength})</div>
                {gelee !== "none" ? (
                  <div>• L3: <strong>12mm</strong> {geleeObj?.name} ({geleeObj?.viscosity})</div>
                ) : (
                  <div>• L3: Bỏ qua tầng gelée sốt trái cây</div>
                )}
                <div>• L2: <strong>35mm</strong> {spongeObj?.name} (Nướng {spongeObj?.bakingTemp})</div>
                <div>• L1 (Đế): <strong>10mm</strong> Feuilletine Crunch hạnh nhân giòn rụm</div>
              </div>
            )}
          </div>

          {/* 4. Kitchen SOP, Typography & Accessories */}
          <div className="p-4 rounded-2xl bg-wishes-cream/40 border border-wishes-chocolate/10 space-y-2 text-xs">
            <div className="font-bold text-wishes-cherry flex items-center gap-1.5">
              <Thermometer className="w-4 h-4" />
              <span>4. BẢO QUẢN & QUY CÁCH TRANG TRÍ</span>
            </div>
            <div className="text-wishes-chocolate/85 space-y-1">
              <div>
                • Bảo quản tiêu chuẩn:{" "}
                <strong>{isDailyPastry ? "Nhiệt độ phòng mát 20°C – 24°C" : "2°C – 5°C (Độ ẩm 65%)"}</strong>
              </div>
              <div>
                • Vận chuyển:{" "}
                <strong>{isDailyPastry ? "Hộp / Túi giấy Wishes chống ẩm" : "Hộp House Box 3D + Thùng giữ nhiệt kèm đá gel khô"}</strong>
              </div>
              <div>
                • Hạn sử dụng tốt nhất: <strong>{isDailyPastry ? "24 giờ (ngon nhất trong ngày)" : "72 giờ sau khi hoàn tất"}</strong>
              </div>
              <div>
                • Phụ kiện đính kèm:{" "}
                <strong>
                  {isDailyPastry
                    ? "Trang trí đặc trưng theo mẫu nướng thủ công"
                    : accessoryLines.length > 0
                    ? accessoryLines.join(", ")
                    : "Tối giản"}
                </strong>
              </div>
              <div>
                • Thông điệp thiệp / lời chúc: <em>&ldquo;{finalWishMessage}&rdquo;</em>
              </div>
              {!isDailyPastry && typography && typography.text && (
                <div className="text-[11px] text-stone-600 pl-2">
                  ↳ Font: {fontObj?.name || typography.font} • Dạng:{" "}
                  {typography.curve === "plaque"
                    ? "Biển Socola Trắng Viền Vàng Hoàng Gia"
                    : typography.curve === "arc-top" || typography.curve === "arc-bottom"
                    ? "Bắt Kem Nổi 3D Uốn Vòng Cung"
                    : "Bắt Kem Nổi 3D Trực Tiếp"}
                </div>
              )}
              <div>• Khách hàng đặt: <strong>{customerName || "Bồ Công Anh"}</strong></div>
            </div>
          </div>
        </div>

        {/* 5. Itemized Production Bill Table */}
        {lineItems && lineItems.length > 0 && (
          <div className="mb-6 p-4 rounded-2xl bg-amber-50/60 border border-amber-200/80 space-y-2 text-xs">
            <div className="font-bold text-amber-950 flex items-center justify-between pb-1.5 border-b border-amber-200">
              <span className="flex items-center gap-1.5">
                <FileText className="w-4 h-4 text-amber-800" />
                <span>5. DỰ TOÁN CHI TIẾT &amp; BẢNG KÊ NGUYÊN LIỆU (ITEMIZED PRODUCTION BILL)</span>
              </span>
              <span className="font-mono text-wishes-cherry font-black text-sm">
                {estimatedPrice}
              </span>
            </div>
            <div className="divide-y divide-amber-100">
              {lineItems.map((item) => (
                <div key={item.id} className="py-1 flex justify-between items-center text-[11px]">
                  <span className="text-stone-700">
                    {item.count > 1 ? `${item.count}× ` : ""}
                    {item.name}
                  </span>
                  <span className="font-mono font-bold text-stone-900">
                    {item.totalPrice.toLocaleString("vi-VN")}đ
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex flex-col sm:flex-row gap-3 pt-2 border-t border-wishes-chocolate/15">
          <button
            onClick={handleDownload}
            className="flex-1 py-3 px-4 rounded-2xl candy-btn text-xs font-bold flex items-center justify-center gap-2 shadow-pastel"
          >
            <Download className="w-4 h-4" />
            <span>Tải Hồ Sơ Blueprint PDF (Bản Vẽ Cho Thợ Bánh)</span>
          </button>
          <button
            onClick={() => window.print()}
            className="py-3 px-5 rounded-2xl bg-white border border-wishes-chocolate/20 hover:bg-stone-50 text-xs font-bold text-wishes-chocolate flex items-center justify-center gap-2"
          >
            <Printer className="w-4 h-4" />
            <span>In Bản Vẽ</span>
          </button>
        </div>
      </div>
    </div>
  );
}
