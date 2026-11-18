"use client";
import React, { useState } from "react";
import Image from "next/image";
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
import { WishesStarIcon, WishesCakeIcon } from "@/components/icons/WishesIcons";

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

  // Form State
  const [customerName, setCustomerName] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [deliveryAddress, setDeliveryAddress] = useState("");
  const [deliveryDate, setDeliveryDate] = useState(() => {
    // Default to tomorrow or today
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    return tomorrow.toISOString().slice(0, 10);
  });
  const [deliveryTimeSlot, setDeliveryTimeSlot] = useState("Chiều (13:00 - 17:00)");
  const [cakeMessage, setCakeMessage] = useState("");
  const [candlesRequirement, setCandlesRequirement] = useState("Nến sinh nhật vàng ánh sao (Miễn phí)");
  const [specialNotes, setSpecialNotes] = useState("");
  const [includeCard, setIncludeCard] = useState(true);

  // Submission State
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  if (!isOpen) return null;

  // Shipping calculation
  const shippingFee = subtotal >= 200000 || subtotal === 0 ? 0 : 30000;
  const finalTotal = subtotal + shippingFee;

  const handleSubmitOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage(null);

    // Validation
    if (!customerName.trim()) {
      setErrorMessage("Vui lòng nhập họ và tên của bạn");
      return;
    }
    if (!phoneNumber.trim()) {
      setErrorMessage("Vui lòng nhập số điện thoại để tiệm liên hệ xác nhận");
      return;
    }
    const cleanPhone = phoneNumber.replace(/[\s.-]/g, "");
    if (!/^(0|\+84)[3|5|7|8|9][0-9]{8}$/.test(cleanPhone) && cleanPhone.length < 9) {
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
      const generatedOrderId = `WISHES-${dateStr}-${randomSuffix}`;

      const orderData: CustomerOrderData = {
        orderId: generatedOrderId,
        customerName: customerName.trim(),
        phoneNumber: phoneNumber.trim(),
        deliveryAddress: deliveryAddress.trim() || "Nhận trực tiếp tại tiệm 28 Thảo Điền, P. An Khánh, TP. Thủ Đức",
        deliveryDate,
        deliveryTimeSlot,
        cakeMessage: cakeMessage.trim(),
        candlesRequirement: `${candlesRequirement}${includeCard ? " + Thiệp chúc viết tay" : ""}`,
        specialNotes: specialNotes.trim(),
        items: [...items],
        subtotal,
        shippingFee,
        total: finalTotal,
        createdAt: new Date().toISOString(),
        status: "pending_confirmation",
      };

      // Try sending to /api/orders (if server is configured)
      try {
        await fetch("/api/orders", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(orderData),
        });
      } catch (apiErr) {
        // Non-blocking fallback
      }

      // Save order in localStorage for store review & customer history
      try {
        const stored = localStorage.getItem("wishes_store_orders");
        const list = stored ? JSON.parse(stored) : [];
        list.unshift(orderData);
        localStorage.setItem("wishes_store_orders", JSON.stringify(list));
      } catch (e) {
        // ignore
      }

      // Set state and launch Success Modal
      setLastCompletedOrder(orderData);
      clearCart();
      closeCart();
      setIsOrderSuccessOpen(true);
    } catch (err) {
      console.error(err);
      setErrorMessage("Có lỗi khi tạo đơn hàng. Vui lòng thử lại hoặc gọi Hotline 1900 6868");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 overflow-hidden">
      {/* Dark Blur Backdrop */}
      <div
        onClick={closeCart}
        className="absolute inset-0 bg-black/50 backdrop-blur-sm transition-opacity animate-fade-in"
      />

      <div className="fixed inset-y-0 right-0 max-w-full flex pl-6 sm:pl-10">
        <div className="w-screen max-w-xl bg-wishes-cream flex flex-col shadow-2xl border-l border-wishes-magenta/20 overflow-hidden animate-slideLeft">
          {/* Header */}
          <div className="p-5 sm:p-6 bg-white border-b border-wishes-brown/10 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2.5 rounded-full bg-wishes-magenta/10 text-wishes-magenta">
                <ShoppingBag className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-lg sm:text-xl font-black text-wishes-brown font-display flex items-center gap-2">
                  <span>Giỏ Bánh Wishes</span>
                  {totalCount > 0 && (
                    <span className="px-2 py-0.5 rounded-full bg-wishes-magenta text-white text-[11px] font-bold">
                      {totalCount} món
                    </span>
                  )}
                </h2>
                <p className="text-[11px] text-wishes-brown/60 font-sans">
                  Đặt bánh trực tiếp • Tiệm gọi xác nhận trong 15 phút
                </p>
              </div>
            </div>

            <button
              onClick={closeCart}
              className="p-2 rounded-full hover:bg-wishes-brown/5 text-wishes-brown/60 hover:text-wishes-brown transition-colors"
              aria-label="Đóng giỏ hàng"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Drawer Body */}
          <div className="flex-1 overflow-y-auto p-5 sm:p-6 space-y-6">
            {/* If Cart Empty */}
            {items.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center py-12">
                <div className="w-24 h-24 rounded-full bg-wishes-magenta/10 flex items-center justify-center mb-4 text-wishes-magenta">
                  <WishesCakeIcon size={44} />
                </div>
                <h3 className="text-lg font-black text-wishes-brown font-display">
                  Giỏ Bánh Đang Trống
                </h3>
                <p className="mt-1.5 text-xs text-wishes-brown/60 max-w-xs leading-relaxed font-sans">
                  Hãy ghé qua thực đơn bánh thủ công Haute Pâtisserie để chọn cho mình một món quà ngọt ngào nhé!
                </p>
                <button
                  onClick={() => {
                    closeCart();
                    const el = document.getElementById("menu");
                    if (el) el.scrollIntoView({ behavior: "smooth" });
                  }}
                  className="mt-6 px-6 py-2.5 rounded-full candy-btn text-xs font-black shadow-magenta hover:scale-105 active:scale-95 transition-transform"
                >
                  Khám Phá Thực Đơn
                </button>
              </div>
            ) : (
              <>
                {/* 1. Item List */}
                <div className="space-y-3">
                  <div className="flex items-center justify-between pb-2 border-b border-wishes-brown/10 text-xs font-bold text-wishes-brown/70 uppercase tracking-wider">
                    <span>Món Đã Chọn ({totalCount})</span>
                    <button
                      onClick={clearCart}
                      className="text-[11px] text-red-500 hover:underline flex items-center gap-1 font-semibold"
                    >
                      <Trash2 className="w-3 h-3" />
                      Xóa tất cả
                    </button>
                  </div>

                  {items.map((item) => (
                    <div
                      key={item.id}
                      className="p-3.5 rounded-2xl bg-white border border-wishes-magenta/15 shadow-sm flex items-start sm:items-center gap-3 group hover:border-wishes-magenta/30 transition-colors"
                    >
                      <div className="relative w-16 h-16 rounded-xl bg-wishes-cream overflow-hidden shrink-0 flex items-center justify-center p-1 border border-wishes-brown/5">
                        <Image
                          src={item.imageSrc}
                          alt={item.name}
                          fill
                          className="object-contain p-1"
                        />
                      </div>

                      <div className="flex-1 min-w-0 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                        <div className="min-w-0">
                          <h4 className="text-xs sm:text-sm font-black text-wishes-brown line-clamp-2 leading-snug font-display">
                            {item.name}
                          </h4>
                          {item.nameEn && (
                            <p className="text-[10px] text-wishes-brown/50 truncate uppercase tracking-wider mt-0.5">
                              {item.nameEn}
                            </p>
                          )}
                          {item.customNote && (
                            <p className="text-[10.5px] text-wishes-brown/75 line-clamp-2 mt-0.5 leading-snug">
                              {item.customNote}
                            </p>
                          )}
                          <p className="mt-1 text-xs font-bold text-wishes-magenta">
                            {item.price.toLocaleString("vi-VN")} ₫
                          </p>
                        </div>

                        {/* Quantity Controls */}
                        <div className="flex items-center gap-2 shrink-0 self-end sm:self-center">
                          <div className="flex items-center border border-wishes-brown/15 rounded-full bg-wishes-cream/80 p-0.5">
                            <button
                              onClick={() => updateQuantity(item.id, -1)}
                              className="w-6 h-6 rounded-full flex items-center justify-center hover:bg-white text-wishes-brown transition-colors"
                              aria-label="Giảm"
                            >
                              <Minus className="w-3 h-3" />
                            </button>
                            <span className="w-7 text-center text-xs font-black text-wishes-brown">
                              {item.quantity}
                            </span>
                            <button
                              onClick={() => updateQuantity(item.id, 1)}
                              className="w-6 h-6 rounded-full flex items-center justify-center hover:bg-white text-wishes-brown transition-colors"
                              aria-label="Tăng"
                            >
                              <Plus className="w-3 h-3" />
                            </button>
                          </div>

                          <button
                            onClick={() => removeItem(item.id)}
                            className="p-1.5 rounded-full text-wishes-brown/30 hover:text-red-500 hover:bg-red-50 transition-colors"
                            aria-label="Xóa món"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>

                {/* 2. Complimentary Gifts & Candles Options */}
                <div className="p-4 rounded-2xl bg-gradient-to-br from-pink-50 to-white border border-wishes-magenta/20 shadow-sm space-y-3">
                  <div className="flex items-center gap-2 text-xs font-black text-wishes-magenta uppercase tracking-wider">
                    <Gift className="w-4 h-4 text-wishes-magenta" />
                    <span>Quà Tặng Kèm Miễn Phí Từ Wishes</span>
                  </div>

                  <div className="space-y-2 text-xs text-wishes-brown/80">
                    <label className="flex items-center gap-2 cursor-pointer select-none">
                      <input
                        type="checkbox"
                        checked={includeCard}
                        onChange={(e) => setIncludeCard(e.target.checked)}
                        className="w-4 h-4 rounded text-wishes-magenta focus:ring-wishes-magenta accent-wishes-magenta"
                      />
                      <span>Tặng kèm <strong>Thiệp chúc viết tay cao cấp</strong> (Wishes Letterpress Card)</span>
                    </label>

                    <div className="pt-1">
                      <span className="text-[11px] font-bold block text-wishes-brown/70 mb-1">
                        Chọn loại nến đi kèm:
                      </span>
                      <select
                        value={candlesRequirement}
                        onChange={(e) => setCandlesRequirement(e.target.value)}
                        className="w-full text-xs font-bold px-3 py-2 rounded-xl bg-white border border-wishes-brown/15 text-wishes-brown focus:border-wishes-magenta focus:outline-none"
                      >
                        <option value="Nến sinh nhật vàng ánh sao (Miễn phí)">
                          Nến sinh nhật vàng ánh sao (Set 10 cây xoắn pastel) - Miễn phí
                        </option>
                        <option value="Nến số sinh nhật (Tiệm sẽ gọi hỏi số tuổi)">
                          Nến số sinh nhật (Tiệm gọi hỏi số tuổi cụ thể) - Miễn phí
                        </option>
                        <option value="Không cần nến sinh nhật">
                          Không cần nến sinh nhật
                        </option>
                      </select>
                    </div>
                  </div>
                </div>

                {/* 3. Customer Information Form (Quick Order - No Login) */}
                <form id="wishes-order-form" onSubmit={handleSubmitOrder} className="space-y-4 pt-2">
                  <div className="pb-2 border-b border-wishes-brown/10">
                    <h3 className="text-sm font-black text-wishes-brown font-display flex items-center gap-2 uppercase tracking-wide">
                      <User className="w-4 h-4 text-wishes-magenta" />
                      <span>Thông Tin Đặt Bánh &amp; Nhận Hàng</span>
                    </h3>
                    <p className="text-[11px] text-wishes-brown/60">
                      Không cần đăng nhập • Tiệm sẽ gọi điện xác nhận trong 15 phút
                    </p>
                  </div>

                  {/* Customer Name & Phone */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-[11px] font-black uppercase text-wishes-brown mb-1">
                        Họ và tên bạn <span className="text-red-500">*</span>
                      </label>
                      <div className="relative">
                        <User className="absolute left-3 top-2.5 w-4 h-4 text-wishes-brown/40" />
                        <input
                          type="text"
                          required
                          value={customerName}
                          onChange={(e) => setCustomerName(e.target.value)}
                          placeholder="Ví dụ: Nguyễn Thảo Vy"
                          className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-wishes-brown/15 text-wishes-brown placeholder:text-wishes-brown/30 focus:border-wishes-magenta focus:ring-1 focus:ring-wishes-magenta focus:outline-none"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-[11px] font-black uppercase text-wishes-brown mb-1">
                        Số điện thoại <span className="text-red-500">*</span>
                      </label>
                      <div className="relative">
                        <Phone className="absolute left-3 top-2.5 w-4 h-4 text-wishes-brown/40" />
                        <input
                          type="tel"
                          required
                          value={phoneNumber}
                          onChange={(e) => setPhoneNumber(e.target.value)}
                          placeholder="0901 234 567"
                          className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-wishes-brown/15 text-wishes-brown placeholder:text-wishes-brown/30 focus:border-wishes-magenta focus:ring-1 focus:ring-wishes-magenta focus:outline-none"
                        />
                      </div>
                    </div>
                  </div>

                  {/* Delivery Address */}
                  <div>
                    <label className="block text-[11px] font-black uppercase text-wishes-brown mb-1">
                      Địa chỉ nhận bánh (hoặc ghi &quot;Nhận tại tiệm&quot;)
                    </label>
                    <div className="relative">
                      <MapPin className="absolute left-3 top-2.5 w-4 h-4 text-wishes-brown/40" />
                      <input
                        type="text"
                        value={deliveryAddress}
                        onChange={(e) => setDeliveryAddress(e.target.value)}
                        placeholder="Số nhà, tên đường, Phường, Quận, TP.HCM..."
                        className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-wishes-brown/15 text-wishes-brown placeholder:text-wishes-brown/30 focus:border-wishes-magenta focus:ring-1 focus:ring-wishes-magenta focus:outline-none"
                      />
                    </div>
                  </div>

                  {/* Delivery Date & Time Slot */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-[11px] font-black uppercase text-wishes-brown mb-1">
                        Ngày nhận bánh
                      </label>
                      <div className="relative">
                        <Calendar className="absolute left-3 top-2.5 w-4 h-4 text-wishes-brown/40 pointer-events-none" />
                        <input
                          type="date"
                          value={deliveryDate}
                          onChange={(e) => setDeliveryDate(e.target.value)}
                          className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-wishes-brown/15 text-wishes-brown focus:border-wishes-magenta focus:outline-none"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-[11px] font-black uppercase text-wishes-brown mb-1">
                        Khung giờ giao
                      </label>
                      <div className="relative">
                        <Clock className="absolute left-3 top-2.5 w-4 h-4 text-wishes-brown/40 pointer-events-none" />
                        <select
                          value={deliveryTimeSlot}
                          onChange={(e) => setDeliveryTimeSlot(e.target.value)}
                          className="w-full text-xs font-bold pl-9 pr-3 py-2.5 rounded-xl bg-white border border-wishes-brown/15 text-wishes-brown focus:border-wishes-magenta focus:outline-none"
                        >
                          <option value="Sáng (08:30 - 12:00)">Sáng: 08:30 - 12:00</option>
                          <option value="Chiều (13:00 - 17:00)">Chiều: 13:00 - 17:00</option>
                          <option value="Tối (17:00 - 20:30)">Tối: 17:00 - 20:30</option>
                        </select>
                      </div>
                    </div>
                  </div>

                  {/* Cake Custom Message */}
                  <div>
                    <label className="block text-[11px] font-black uppercase text-wishes-brown mb-1">
                      Viết chữ lên bánh (Lời nhắn / Tên chủ tiệc)
                    </label>
                    <input
                      type="text"
                      maxLength={40}
                      value={cakeMessage}
                      onChange={(e) => setCakeMessage(e.target.value)}
                      placeholder="VD: Happy 20th Birthday Minh Thu! (Tối đa 40 ký tự)"
                      className="w-full text-xs font-bold px-3 py-2.5 rounded-xl bg-white border border-wishes-brown/15 text-wishes-brown placeholder:text-wishes-brown/30 focus:border-wishes-magenta focus:ring-1 focus:ring-wishes-magenta focus:outline-none"
                    />
                  </div>

                  {/* Special Notes */}
                  <div>
                    <label className="block text-[11px] font-black uppercase text-wishes-brown mb-1">
                      Ghi chú thêm cho tiệm bánh
                    </label>
                    <textarea
                      rows={2}
                      value={specialNotes}
                      onChange={(e) => setSpecialNotes(e.target.value)}
                      placeholder="Dặn dò thêm: ít ngọt, thắt nơ hồng pastel, giao trước 5 giờ..."
                      className="w-full text-xs font-medium px-3 py-2 rounded-xl bg-white border border-wishes-brown/15 text-wishes-brown placeholder:text-wishes-brown/30 focus:border-wishes-magenta focus:ring-1 focus:ring-wishes-magenta focus:outline-none"
                    />
                  </div>

                  {/* Error Notification */}
                  {errorMessage && (
                    <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-red-600 text-xs font-bold">
                      {errorMessage}
                    </div>
                  )}

                  {/* Store Commitment Policy */}
                  <div className="p-3 rounded-xl bg-white/70 border border-wishes-brown/10 text-[11px] space-y-1 text-wishes-brown/75">
                    <p className="flex items-center gap-1.5 font-bold text-wishes-brown">
                      <ShieldCheck className="w-4 h-4 text-emerald-600 shrink-0" />
                      Quy trình xác nhận đơn hàng Wishes:
                    </p>
                    <p className="pl-5 text-[10px] leading-relaxed">
                      1. Bạn nhấn nút Đặt Bánh phía dưới → Đơn chuyển thẳng về bộ phận điều phối.
                    </p>
                    <p className="pl-5 text-[10px] leading-relaxed">
                      2. Cửa hàng sẽ <strong>gọi điện thoại trực tiếp trong 15 phút</strong> để chốt thời gian và phương thức thanh toán (COD hoặc chuyển khoản QR).
                    </p>
                  </div>
                </form>
              </>
            )}
          </div>

          {/* Drawer Footer with Calculation & CTA */}
          {items.length > 0 && (
            <div className="p-5 sm:p-6 bg-white border-t border-wishes-brown/10 shadow-lg space-y-3">
              <div className="space-y-1.5 text-xs text-wishes-brown/70">
                <div className="flex justify-between">
                  <span>Tạm tính ({totalCount} món):</span>
                  <span className="font-bold text-wishes-brown">
                    {subtotal.toLocaleString("vi-VN")} ₫
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span>Phí vận chuyển bảo quản lạnh:</span>
                  <span className="font-bold text-emerald-600">
                    {shippingFee === 0 ? "MIỄN PHÍ (Freeship)" : `${shippingFee.toLocaleString("vi-VN")} ₫`}
                  </span>
                </div>
                <div className="flex justify-between text-sm sm:text-base font-black text-wishes-brown pt-2 border-t border-wishes-brown/10">
                  <span className="font-display">Tổng đơn bánh:</span>
                  <span className="text-wishes-magenta font-display">
                    {finalTotal.toLocaleString("vi-VN")} ₫
                  </span>
                </div>
              </div>

              <button
                type="submit"
                form="wishes-order-form"
                disabled={isSubmitting}
                className="w-full py-3.5 rounded-full candy-btn text-xs sm:text-sm font-black flex items-center justify-center gap-2 shadow-magenta hover:scale-[1.02] active:scale-95 transition-all disabled:opacity-60"
              >
                {isSubmitting ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    <span>Đang gửi đơn về cửa hàng...</span>
                  </>
                ) : (
                  <>
                    <WishesStarIcon size={16} className="text-[#FAF076]" />
                    <span>GỬI ĐƠN ĐẶT BÁNH NGAY</span>
                    <ArrowRight className="w-4 h-4" />
                  </>
                )}
              </button>

              <p className="text-center text-[10px] text-wishes-brown/50">
                Hotline hỗ trợ gấp: <strong>1900 6868</strong> • 28 Thảo Điền, TP. Thủ Đức
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
