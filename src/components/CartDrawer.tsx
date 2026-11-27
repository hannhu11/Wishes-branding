"use client";
import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  X,
  ShoppingBag,
  Trash2,
  Plus,
  Minus,
  Calendar,
  Clock,
  MapPin,
  Phone,
  User,
  Gift,
  ArrowRight,
  ShieldCheck,
} from "lucide-react";
import { useCart, CustomerOrderData } from "@/context/CartContext";
import { BRAND_CONTACT } from "@/data/wishesData";
import { WishesStarIcon, WishesCakeIcon } from "@/components/icons/WishesIcons";
import {
  resolveValidCartImage,
  handleSafeImageError,
} from "@/lib/cartMigration";

export default function CartDrawer() {
  const {
    items,
    isOpen,
    closeCart,
    updateQuantity,
    removeItem,
    clearCart,
    subtotal,
    totalCount,
    setLastCompletedOrder,
    setIsOrderSuccessOpen,
  } = useCart();

  const [customerName, setCustomerName] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [deliveryAddress, setDeliveryAddress] = useState("");
  const [deliveryDate, setDeliveryDate] = useState(() => {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    return tomorrow.toISOString().slice(0, 10);
  });
  const [deliveryTimeSlot, setDeliveryTimeSlot] = useState("Chiều (13:00 - 17:00)");
  const [cakeMessage, setCakeMessage] = useState("");
  const [candlesRequirement, setCandlesRequirement] = useState("Nến sinh nhật sao pastel (Miễn phí)");
  const [specialNotes, setSpecialNotes] = useState("");
  const [includeCard, setIncludeCard] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!isOpen) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") closeCart();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [isOpen, closeCart]);

  if (!isOpen) return null;

  const shippingFee = subtotal >= 200000 || subtotal === 0 ? 0 : 25000;
  const finalTotal = subtotal + shippingFee;

  const handleSubmitOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage(null);

    if (!customerName.trim()) {
      setErrorMessage("Vui lòng nhập họ và tên của bạn");
      return;
    }
    if (!phoneNumber.trim()) {
      setErrorMessage("Vui lòng nhập số điện thoại để tiệm liên hệ xác nhận");
      return;
    }
    const cleanPhone = phoneNumber.replace(/[\s.-]/g, "");
    if (!/^(0|\+84)[35789][0-9]{8}$/.test(cleanPhone) && cleanPhone.length < 9) {
      setErrorMessage("Số điện thoại chưa đúng định dạng (VD: 0901234567)");
      return;
    }
    if (items.length === 0) {
      setErrorMessage("Giỏ bánh đang trống, vui lòng chọn ít nhất 1 món bánh");
      return;
    }

    setIsSubmitting(true);

    try {
      const dateStr = new Date().toISOString().slice(0, 10).replace(/-/g, "");
      const randomSuffix = Math.floor(1000 + Math.random() * 9000);
      const generatedOrderId = `WISH-${dateStr}-${randomSuffix}`;

      const orderData: CustomerOrderData = {
        orderId: generatedOrderId,
        customerName: customerName.trim(),
        phoneNumber: phoneNumber.trim(),
        deliveryAddress:
          deliveryAddress.trim() || `Nhận trực tiếp tại ${BRAND_CONTACT.address}`,
        deliveryDate,
        deliveryTimeSlot,
        cakeMessage: cakeMessage.trim(),
        candlesRequirement: `${candlesRequirement}${includeCard ? " + Thiệp chúc WISH" : ""}`,
        specialNotes: specialNotes.trim(),
        items: [...items],
        subtotal,
        shippingFee,
        total: finalTotal,
        createdAt: new Date().toISOString(),
        status: "pending_confirmation",
      };

      if (process.env.NEXT_PUBLIC_ENABLE_ORDER_API === "true") {
        try {
          await fetch("/api/orders", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(orderData),
          });
        } catch {
          // Non-blocking fallback
        }
      }

      try {
        const stored = localStorage.getItem("wishes_store_orders");
        const list = stored ? JSON.parse(stored) : [];
        list.unshift(orderData);
        localStorage.setItem("wishes_store_orders", JSON.stringify(list));
      } catch {
        // ignore storage errors
      }

      setLastCompletedOrder(orderData);
      clearCart();
      closeCart();
      setIsOrderSuccessOpen(true);
    } catch {
      setErrorMessage(`Có lỗi khi tạo đơn hàng. Vui lòng liên hệ ${BRAND_CONTACT.email}`);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 overflow-hidden"
      role="dialog"
      aria-modal="true"
      aria-label="Giỏ Bánh WISH"
    >
      <div
        onClick={closeCart}
        className="absolute inset-0 bg-[#1E1B18]/45 backdrop-blur-xs transition-opacity"
      />

      <div className="fixed inset-y-0 right-0 max-w-full flex pl-6 sm:pl-10">
        <div className="w-screen max-w-xl bg-white flex flex-col shadow-2xl border-l-2 border-[#FE82DE] overflow-hidden">
          {/* Header */}
          <div className="p-5 sm:p-6 bg-white border-b border-[#FE82DE]/40 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-full bg-[#FFEAF6] text-[#FF2E9B]">
                <ShoppingBag className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-lg sm:text-xl font-black text-[#1E1B18] flex items-center gap-2">
                  <span>Giỏ Bánh WISH</span>
                  {totalCount > 0 && (
                    <span className="px-2.5 py-0.5 rounded-full bg-[#FF2E9B] text-white text-[11px] font-bold">
                      {totalCount} món
                    </span>
                  )}
                </h2>
                <p className="text-[11px] text-[#4A3B32]">
                  Không cần đăng nhập • Tiệm gọi xác nhận trong 15 phút
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={closeCart}
              className="p-2 rounded-full hover:bg-[#FFEAF6] text-[#1E1B18] hover:text-[#FF2E9B] transition-colors"
              aria-label="Đóng giỏ hàng"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Drawer Body */}
          <div className="flex-1 overflow-y-auto p-5 sm:p-6 space-y-6">
            {items.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center py-12">
                <div className="w-24 h-24 rounded-full bg-[#FFEAF6] flex items-center justify-center mb-4 text-[#FF2E9B]">
                  <WishesCakeIcon size={44} />
                </div>
                <h3 className="text-lg font-black text-[#1E1B18]">
                  Giỏ Bánh Đang Trống
                </h3>
                <p className="mt-1.5 text-xs text-[#4A3B32] max-w-xs leading-relaxed">
                  Hãy chọn cho mình một chiếc Croissant, Cinnamon Roll, Cookie Gấu, Egg Tart hoặc Bánh Kem Mèo nhé!
                </p>
                <Link
                  href="/menu"
                  onClick={closeCart}
                  className="mt-6 px-6 py-2.5 rounded-full wishes-btn-pink text-xs shadow-pink"
                >
                  Khám Phá Thực Đơn
                </Link>
              </div>
            ) : (
              <>
                <div className="space-y-3">
                  <div className="flex items-center justify-between pb-2 border-b border-[#1E1B18]/10 text-xs font-bold text-[#4A3B32] uppercase tracking-wider">
                    <span>Món Đã Chọn ({totalCount})</span>
                    <button
                      type="button"
                      onClick={clearCart}
                      className="text-[11px] text-[#FF2E9B] hover:underline flex items-center gap-1 font-bold"
                    >
                      <Trash2 className="w-3 h-3" />
                      Xóa tất cả
                    </button>
                  </div>

                  {items.map((item) => {
                    const resolvedThumbSrc = resolveValidCartImage(
                      item.imageSrc,
                      item.id,
                      item.name
                    );
                    return (
                    <div
                      key={`${item.id}-${item.customNote || ""}`}
                      className="p-3.5 rounded-2xl bg-white border border-[#FE82DE]/40 shadow-sm flex items-start sm:items-center gap-3 hover:border-[#FF2E9B] transition-colors"
                    >
                      <div
                        className={`relative w-16 h-16 rounded-xl bg-[#FFF6FB] overflow-hidden shrink-0 flex items-center justify-center border border-[#FE82DE]/30 ${
                          resolvedThumbSrc.endsWith(".png") ? "p-1" : ""
                        }`}
                      >
                        {resolvedThumbSrc ? (
                          // eslint-disable-next-line @next/next/no-img-element
                          <img
                            src={resolvedThumbSrc}
                            alt={item.name}
                            onError={(e) => handleSafeImageError(e)}
                            className={`w-full h-full ${
                              resolvedThumbSrc.endsWith(".png") ? "object-contain" : "object-cover"
                            }`}
                          />
                        ) : (
                          <WishesCakeIcon size={24} className="text-[#FF2E9B]" />
                        )}
                      </div>

                      <div className="flex-1 min-w-0 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                        <div className="min-w-0">
                          <h4 className="text-xs sm:text-sm font-black text-[#1E1B18] line-clamp-2 leading-snug">
                            {item.name}
                          </h4>
                          {item.nameEn && (
                            <p className="text-[10px] text-[#4A3B32] truncate uppercase tracking-wider mt-0.5">
                              {item.nameEn}
                            </p>
                          )}
                          {item.customNote && (
                            <p className="text-[10.5px] text-[#007A8C] font-semibold mt-0.5 leading-snug break-words">
                              {item.customNote}
                            </p>
                          )}
                          <p className="mt-1 text-xs font-black text-[#FF2E9B]">
                            {item.price.toLocaleString("vi-VN")} ₫
                          </p>
                        </div>

                        <div className="flex items-center gap-2 shrink-0 self-end sm:self-center">
                          <div className="flex items-center border border-[#1E1B18]/15 rounded-full bg-[#FFF6FB] p-0.5">
                            <button
                              type="button"
                              onClick={() => updateQuantity(item.id, -1, item.customNote)}
                              className="w-6 h-6 rounded-full flex items-center justify-center hover:bg-white text-[#1E1B18] transition-colors"
                              aria-label="Giảm"
                            >
                              <Minus className="w-3 h-3" />
                            </button>
                            <span className="w-7 text-center text-xs font-black text-[#1E1B18]">
                              {item.quantity}
                            </span>
                            <button
                              type="button"
                              onClick={() => updateQuantity(item.id, 1, item.customNote)}
                              className="w-6 h-6 rounded-full flex items-center justify-center hover:bg-white text-[#1E1B18] transition-colors"
                              aria-label="Tăng"
                            >
                              <Plus className="w-3 h-3" />
                            </button>
                          </div>

                          <button
                            type="button"
                            onClick={() => removeItem(item.id, item.customNote)}
                            className="p-1.5 rounded-full text-[#4A3B32] hover:text-[#FF2E9B] hover:bg-[#FFEAF6] transition-colors"
                            aria-label="Xóa món"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </div>
                    </div>
                    );
                  })}
                </div>

                {/* Complimentary Gift Options */}
                <div className="p-4 rounded-2xl bg-[#ECFDFF] border border-[#00E5FF]/60 space-y-3">
                  <div className="flex items-center gap-2 text-xs font-black text-[#007A8C] uppercase tracking-wider">
                    <Gift className="w-4 h-4 text-[#FF2E9B]" />
                    <span>Quà Tặng Kèm Từ WISH</span>
                  </div>

                  <div className="space-y-2 text-xs text-[#1E1B18]">
                    <label className="flex items-center gap-2 cursor-pointer select-none">
                      <input
                        type="checkbox"
                        checked={includeCard}
                        onChange={(e) => setIncludeCard(e.target.checked)}
                        className="w-4 h-4 rounded accent-[#FF2E9B]"
                      />
                      <span>
                        Tặng kèm <strong>Thiệp chúc WISH</strong> &amp; thìa ngôi sao
                      </span>
                    </label>

                    <div className="pt-1">
                      <span className="text-[11px] font-bold block text-[#4A3B32] mb-1">
                        Chọn loại nến đi kèm:
                      </span>
                      <select
                        value={candlesRequirement}
                        onChange={(e) => setCandlesRequirement(e.target.value)}
                        className="w-full text-xs font-bold px-3 py-2 rounded-xl bg-white border border-[#1E1B18]/15 text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                      >
                        <option value="Nến sinh nhật sao pastel (Miễn phí)">
                          Nến sinh nhật sao pastel - Miễn phí
                        </option>
                        <option value="Nến số sinh nhật (Tiệm gọi hỏi số)">
                          Nến số sinh nhật - Miễn phí
                        </option>
                        <option value="Không cần nến sinh nhật">
                          Không cần nến sinh nhật
                        </option>
                      </select>
                    </div>
                  </div>
                </div>

                {/* Guest Order Form */}
                <form id="wishes-order-form" onSubmit={handleSubmitOrder} className="space-y-4 pt-2">
                  <div className="pb-2 border-b border-[#1E1B18]/10">
                    <h3 className="text-sm font-black text-[#1E1B18] flex items-center gap-2 uppercase tracking-wide">
                      <User className="w-4 h-4 text-[#FF2E9B]" />
                      <span>Thông Tin Đặt Bánh &amp; Nhận Hàng</span>
                    </h3>
                    <p className="text-[11px] text-[#4A3B32]">
                      Không cần đăng nhập • Xác nhận trực tiếp qua điện thoại
                    </p>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                        Họ và tên bạn <span className="text-[#FF2E9B]">*</span>
                      </label>
                      <div className="relative">
                        <User className="absolute left-3 top-2.5 w-4 h-4 text-[#6E5D53]" />
                        <input
                          type="text"
                          required
                          value={customerName}
                          onChange={(e) => setCustomerName(e.target.value)}
                          placeholder="Ví dụ: Nguyễn Thảo Vy"
                          className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-[#1E1B18]/15 text-[#1E1B18] placeholder:text-[#6E5D53]/60 focus:border-[#FF2E9B] focus:outline-none"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                        Số điện thoại <span className="text-[#FF2E9B]">*</span>
                      </label>
                      <div className="relative">
                        <Phone className="absolute left-3 top-2.5 w-4 h-4 text-[#6E5D53]" />
                        <input
                          type="tel"
                          required
                          value={phoneNumber}
                          onChange={(e) => setPhoneNumber(e.target.value)}
                          placeholder="0901 234 567"
                          className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-[#1E1B18]/15 text-[#1E1B18] placeholder:text-[#6E5D53]/60 focus:border-[#FF2E9B] focus:outline-none"
                        />
                      </div>
                    </div>
                  </div>

                  <div>
                    <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                      Địa chỉ nhận bánh (hoặc ghi &quot;Nhận tại tiệm&quot;)
                    </label>
                    <div className="relative">
                      <MapPin className="absolute left-3 top-2.5 w-4 h-4 text-[#6E5D53]" />
                      <input
                        type="text"
                        value={deliveryAddress}
                        onChange={(e) => setDeliveryAddress(e.target.value)}
                        placeholder="Số nhà, đường, Phường, Quận, TP.HCM..."
                        className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-[#1E1B18]/15 text-[#1E1B18] placeholder:text-[#6E5D53]/60 focus:border-[#FF2E9B] focus:outline-none"
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                        Ngày nhận bánh
                      </label>
                      <div className="relative">
                        <Calendar className="absolute left-3 top-2.5 w-4 h-4 text-[#6E5D53] pointer-events-none" />
                        <input
                          type="date"
                          value={deliveryDate}
                          onChange={(e) => setDeliveryDate(e.target.value)}
                          className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-[#1E1B18]/15 text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                        Khung giờ giao
                      </label>
                      <div className="relative">
                        <Clock className="absolute left-3 top-2.5 w-4 h-4 text-[#6E5D53] pointer-events-none" />
                        <select
                          value={deliveryTimeSlot}
                          onChange={(e) => setDeliveryTimeSlot(e.target.value)}
                          className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-[#1E1B18]/15 text-[#1E1B18] focus:border-[#FF2E9B] focus:outline-none"
                        >
                          <option value="Sáng (08:30 - 12:00)">Sáng: 08:30 - 12:00</option>
                          <option value="Chiều (13:00 - 17:00)">Chiều: 13:00 - 17:00</option>
                          <option value="Tối (17:00 - 20:30)">Tối: 17:00 - 20:30</option>
                        </select>
                      </div>
                    </div>
                  </div>

                  <div>
                    <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                      Lời chúc viết trên bánh / thiệp
                    </label>
                    <input
                      type="text"
                      maxLength={40}
                      value={cakeMessage}
                      onChange={(e) => setCakeMessage(e.target.value)}
                      placeholder="VD: Make a wish! (Tối đa 40 ký tự)"
                      className="w-full text-xs font-bold px-3 py-2.5 rounded-xl bg-white border border-[#1E1B18]/15 text-[#1E1B18] placeholder:text-[#6E5D53]/60 focus:border-[#FF2E9B] focus:outline-none"
                    />
                  </div>

                  <div>
                    <label className="block text-[11px] font-black uppercase text-[#1E1B18] mb-1">
                      Ghi chú thêm cho tiệm bánh
                    </label>
                    <textarea
                      rows={2}
                      value={specialNotes}
                      onChange={(e) => setSpecialNotes(e.target.value)}
                      placeholder="Dặn dò thêm về hương vị, giao hàng..."
                      className="w-full text-xs font-medium px-3 py-2 rounded-xl bg-white border border-[#1E1B18]/15 text-[#1E1B18] placeholder:text-[#6E5D53]/60 focus:border-[#FF2E9B] focus:outline-none"
                    />
                  </div>

                  {errorMessage && (
                    <div className="p-3 rounded-xl bg-[#FFEAF6] border border-[#FF2E9B] text-[#C81473] text-xs font-bold">
                      {errorMessage}
                    </div>
                  )}

                  <div className="p-3 rounded-xl bg-[#FFF6FB] border border-[#FE82DE]/40 text-[11px] space-y-1 text-[#4A3B32]">
                    <p className="flex items-center gap-1.5 font-bold text-[#1E1B18]">
                      <ShieldCheck className="w-4 h-4 text-[#007A8C] shrink-0" />
                      Quy trình xác nhận đơn hàng WISH:
                    </p>
                    <p className="pl-5 text-[10.5px] leading-relaxed">
                      Cửa hàng tại {BRAND_CONTACT.address} sẽ gọi xác nhận trong 15 phút và chốt phương thức thanh toán (COD / Chuyển khoản).
                    </p>
                  </div>
                </form>
              </>
            )}
          </div>

          {items.length > 0 && (
            <div className="p-5 sm:p-6 bg-white border-t border-[#FE82DE]/40 shadow-lg space-y-3">
              <div className="space-y-1.5 text-xs text-[#4A3B32]">
                <div className="flex justify-between">
                  <span>Tạm tính ({totalCount} món):</span>
                  <span className="font-bold text-[#1E1B18]">
                    {subtotal.toLocaleString("vi-VN")} ₫
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span>Phí giao hàng nội thành:</span>
                  <span className="font-bold text-[#007A8C]">
                    {shippingFee === 0 ? "MIỄN PHÍ (Từ 200k)" : `${shippingFee.toLocaleString("vi-VN")} ₫`}
                  </span>
                </div>
                <div className="flex justify-between text-sm sm:text-base font-black text-[#1E1B18] pt-2 border-t border-[#1E1B18]/10">
                  <span>Tổng đơn bánh:</span>
                  <span className="text-[#FF2E9B]">
                    {finalTotal.toLocaleString("vi-VN")} ₫
                  </span>
                </div>
              </div>

              <button
                type="submit"
                form="wishes-order-form"
                disabled={isSubmitting}
                className="w-full py-3.5 rounded-full wishes-btn-pink text-xs sm:text-sm font-black flex items-center justify-center gap-2 shadow-pink disabled:opacity-60"
              >
                {isSubmitting ? (
                  <span>Đang gửi đơn về cửa hàng...</span>
                ) : (
                  <>
                    <WishesStarIcon size={16} className="text-[#FFF96D]" />
                    <span>GỬI ĐƠN ĐẶT BÁNH NGAY</span>
                    <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>

              <p className="text-center text-[10.5px] text-[#4A3B32]">
                {BRAND_CONTACT.email} • {BRAND_CONTACT.address}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
