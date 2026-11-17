"use client";
import React from "react";
import { PhoneCall, Calendar, MapPin, X, ShoppingBag } from "lucide-react";
import { useCart } from "@/context/CartContext";
import { WishesStarIcon, WishesRibbonBowIcon } from "@/components/icons/WishesIcons";

export default function OrderSuccessModal() {
  const { isOrderSuccessOpen, setIsOrderSuccessOpen, lastCompletedOrder } = useCart();

  if (!isOrderSuccessOpen || !lastCompletedOrder) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
      <div className="relative w-full max-w-lg bg-white rounded-3xl p-6 sm:p-8 shadow-2xl border border-wishes-magenta/20 overflow-hidden transform transition-all animate-scaleUp">
        {/* Luxury Awning Accent Top Stripe */}
        <div className="absolute top-0 left-0 right-0 h-2 bg-gradient-to-r from-wishes-magenta via-wishes-yellow to-wishes-sky" />

        {/* Close Button */}
        <button
          onClick={() => setIsOrderSuccessOpen(false)}
          className="absolute top-4 right-4 p-2 rounded-full text-wishes-brown/40 hover:text-wishes-magenta hover:bg-wishes-magenta/10 transition-colors"
          aria-label="Đóng"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Success Icon Stage */}
        <div className="text-center mt-2">
          <div className="inline-flex p-3.5 rounded-full bg-[#FAF076]/35 text-[#ED3995] mb-3 border border-[#ED3995]/20">
            <WishesStarIcon size={32} className="text-[#ED3995]" />
          </div>

          <span className="block text-[11px] font-black uppercase tracking-widest text-wishes-magenta">
            Đơn Hàng Đã Gửi Thành Công
          </span>

          <h3 className="text-2xl sm:text-3xl font-black text-wishes-brown font-display mt-1">
            Cảm Ơn Bạn Đã Chọn Wishes!
          </h3>

          <div className="mt-2 inline-block px-3 py-1 rounded-full bg-wishes-cream border border-wishes-magenta/20 text-xs font-mono font-bold text-wishes-brown">
            Mã đơn: <span className="text-wishes-magenta font-black">{lastCompletedOrder.orderId}</span>
          </div>
        </div>

        {/* Store Confirmation Notice Alert */}
        <div className="mt-5 p-4 rounded-2xl bg-amber-50/80 border border-amber-200/80 flex items-start gap-3 text-xs leading-relaxed text-amber-950">
          <PhoneCall className="w-5 h-5 text-wishes-magenta shrink-0 mt-0.5 animate-bounce" />
          <div>
            <p className="font-bold text-wishes-brown">
              Tiệm bánh WISHES sẽ gọi điện thoại xác nhận trong 15 phút:
            </p>
            <p className="mt-0.5 text-amber-900/80">
              Điều phối viên tiệm bánh tại Thảo Điền sẽ gọi tới số{" "}
              <strong className="text-wishes-magenta font-black">{lastCompletedOrder.phoneNumber}</strong> để xác nhận chi tiết lời chúc trên bánh và thời gian giao hàng chính xác.
            </p>
          </div>
        </div>

        {/* Order Details Summary */}
        <div className="mt-5 p-4 rounded-2xl bg-wishes-cream/80 border border-wishes-brown/10 text-xs space-y-2.5">
          <div className="flex items-center justify-between pb-2 border-b border-wishes-brown/10 font-bold">
            <span className="text-wishes-brown/70">Người nhận:</span>
            <span className="text-wishes-brown font-black">{lastCompletedOrder.customerName}</span>
          </div>

          <div className="flex items-start justify-between pb-2 border-b border-wishes-brown/10 gap-2">
            <span className="text-wishes-brown/70 shrink-0 flex items-center gap-1">
              <MapPin className="w-3.5 h-3.5 text-wishes-magenta" />
              Giao đến:
            </span>
            <span className="text-wishes-brown font-medium text-right text-[11px]">
              {lastCompletedOrder.deliveryAddress || "Nhận trực tiếp tại tiệm 28 Thảo Điền"}
            </span>
          </div>

          <div className="flex items-center justify-between pb-2 border-b border-wishes-brown/10">
            <span className="text-wishes-brown/70 flex items-center gap-1">
              <Calendar className="w-3.5 h-3.5 text-wishes-sky" />
              Thời gian nhận:
            </span>
            <span className="text-wishes-brown font-bold text-[11px]">
              {lastCompletedOrder.deliveryDate} • {lastCompletedOrder.deliveryTimeSlot}
            </span>
          </div>

          {lastCompletedOrder.cakeMessage && (
            <div className="pb-2 border-b border-wishes-brown/10">
              <span className="text-wishes-brown/70 block text-[10px] font-bold uppercase">
                Lời chúc ghi trên bánh:
              </span>
              <span className="text-wishes-magenta font-bold italic mt-0.5 block">
                &ldquo;{lastCompletedOrder.cakeMessage}&rdquo;
              </span>
            </div>
          )}

          {/* Items summary */}
          <div className="pt-1">
            <span className="text-wishes-brown/70 block text-[10px] font-bold uppercase mb-1">
              Món đã đặt ({lastCompletedOrder.items.reduce((s, i) => s + i.quantity, 0)} món):
            </span>
            <div className="max-h-24 overflow-y-auto space-y-1 pr-1">
              {lastCompletedOrder.items.map((it, idx) => (
                <div key={idx} className="flex justify-between items-center text-[11px]">
                  <span className="text-wishes-brown/90 truncate max-w-[240px]">
                    {it.quantity}x {it.name}
                  </span>
                  <span className="font-bold text-wishes-brown">
                    {(it.price * it.quantity).toLocaleString("vi-VN")} ₫
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="pt-2 border-t border-wishes-brown/15 flex justify-between items-center text-sm font-black text-wishes-brown">
            <span>Tổng thanh toán:</span>
            <span className="text-wishes-magenta text-base font-display">
              {lastCompletedOrder.total.toLocaleString("vi-VN")} ₫
            </span>
          </div>
        </div>

        {/* Action Button */}
        <div className="mt-6 flex flex-col sm:flex-row gap-3">
          <button
            onClick={() => setIsOrderSuccessOpen(false)}
            className="flex-1 py-3 rounded-full bg-wishes-magenta text-white text-xs font-black shadow-magenta hover:bg-[#d62880] transition-transform hover:scale-[1.02] active:scale-95 text-center flex items-center justify-center gap-2"
          >
            <ShoppingBag className="w-4 h-4" />
            <span>Tiếp Tục Dạo Tiệm Bánh</span>
          </button>
        </div>

        {/* Footer Love Note */}
        <p className="mt-4 text-center text-[10px] text-wishes-brown/55 font-bold flex items-center justify-center gap-1.5">
          <span>Make A Wish • Take A Bite</span>
          <WishesRibbonBowIcon size={13} className="text-[#ED3995]" />
          <span>Wishes Haute Pâtisserie</span>
        </p>
      </div>
    </div>
  );
}
