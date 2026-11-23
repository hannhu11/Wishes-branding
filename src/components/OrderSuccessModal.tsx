"use client";
import React, { useEffect } from "react";
import { Calendar, MapPin, X, ShoppingBag } from "lucide-react";
import { useCart } from "@/context/CartContext";
import { BRAND_CONTACT } from "@/data/wishesData";
import { WishesRibbonBowIcon } from "@/components/icons/WishesIcons";

export default function OrderSuccessModal() {
  const { isOrderSuccessOpen, setIsOrderSuccessOpen, lastCompletedOrder } = useCart();

  useEffect(() => {
    if (!isOrderSuccessOpen) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") setIsOrderSuccessOpen(false);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [isOrderSuccessOpen, setIsOrderSuccessOpen]);

  if (!isOrderSuccessOpen || !lastCompletedOrder) return null;

  const orderSubtotal =
    typeof lastCompletedOrder.subtotal === "number"
      ? lastCompletedOrder.subtotal
      : lastCompletedOrder.items.reduce(
          (sum, item) => sum + item.price * item.quantity,
          0
        );
  const orderShipping =
    typeof lastCompletedOrder.shippingFee === "number"
      ? lastCompletedOrder.shippingFee
      : Math.max(0, lastCompletedOrder.total - orderSubtotal);

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#1E1B18]/55 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
      aria-label="Đặt bánh thành công"
    >
      <div className="relative w-full max-w-lg max-h-[92vh] overflow-y-auto bg-white rounded-3xl p-5 sm:p-8 shadow-2xl border-2 border-[#FE82DE]">
        <button
          type="button"
          onClick={() => setIsOrderSuccessOpen(false)}
          className="absolute top-4 right-4 p-2 rounded-full text-[#4A3B32] hover:text-[#FF2E9B] hover:bg-[#FFEAF6] transition-colors"
          aria-label="Đóng"
        >
          <X className="w-5 h-5" />
        </button>

        <div className="text-center mt-1">
          <div className="flex justify-center mb-3">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src="/brand/wish-logo.png"
              alt="WISH Pastry"
              className="h-11 w-auto object-contain"
            />
          </div>

          <span className="block text-[11px] font-black uppercase tracking-widest text-[#FF2E9B]">
            Đơn Hàng Đã Gửi Thành Công
          </span>

          <h3 className="text-2xl sm:text-3xl font-black text-[#1E1B18] mt-1">
            Cảm Ơn Bạn Đã Chọn WISH!
          </h3>

          <p className="mt-2 text-xs font-mono font-bold text-[#1E1B18]">
            Mã đơn:{" "}
            <span className="text-[#FF2E9B] font-black">
              {lastCompletedOrder.orderId}
            </span>
          </p>
        </div>

        <div className="mt-5 p-4 rounded-2xl bg-[#ECFDFF] border border-[#00E5FF] text-center text-xs leading-relaxed text-[#1E1B18]">
          <p className="font-bold text-[#1E1B18]">
            WISH sẽ gọi điện thoại xác nhận trong 15 phút:
          </p>
          <p className="mt-0.5 text-[#4A3B32]">
            Cửa hàng tại {BRAND_CONTACT.address} sẽ gọi tới số{" "}
            <strong className="text-[#FF2E9B] font-black">
              {lastCompletedOrder.phoneNumber}
            </strong>{" "}
            để xác nhận chi tiết và thời gian giao bánh.
          </p>
        </div>

        <div className="mt-5 p-4 rounded-2xl bg-[#FFF6FB] border border-[#FE82DE]/40 text-xs space-y-2.5">
          <div className="flex items-center justify-between pb-2 border-b border-[#1E1B18]/10 font-bold">
            <span className="text-[#4A3B32]">Người nhận:</span>
            <span className="text-[#1E1B18] font-black">{lastCompletedOrder.customerName}</span>
          </div>

          <div className="flex items-start justify-between pb-2 border-b border-[#1E1B18]/10 gap-2">
            <span className="text-[#4A3B32] shrink-0 flex items-center gap-1">
              <MapPin className="w-3.5 h-3.5 text-[#FF2E9B]" />
              Giao đến:
            </span>
            <span className="text-[#1E1B18] font-medium text-right text-[11px]">
              {lastCompletedOrder.deliveryAddress}
            </span>
          </div>

          <div className="flex items-center justify-between pb-2 border-b border-[#1E1B18]/10">
            <span className="text-[#4A3B32] flex items-center gap-1">
              <Calendar className="w-3.5 h-3.5 text-[#007A8C]" />
              Thời gian nhận:
            </span>
            <span className="text-[#1E1B18] font-bold text-[11px]">
              {lastCompletedOrder.deliveryDate} • {lastCompletedOrder.deliveryTimeSlot}
            </span>
          </div>

          {lastCompletedOrder.cakeMessage && (
            <div className="pb-2 border-b border-[#1E1B18]/10">
              <span className="text-[#4A3B32] block text-[10px] font-bold uppercase">
                Lời chúc ghi trên bánh:
              </span>
              <span className="text-[#FF2E9B] font-bold italic mt-0.5 block">
                &ldquo;{lastCompletedOrder.cakeMessage}&rdquo;
              </span>
            </div>
          )}

          <div className="pt-1">
            <span className="text-[#4A3B32] block text-[10px] font-bold uppercase mb-1">
              Món đã đặt ({lastCompletedOrder.items.reduce((s, i) => s + i.quantity, 0)} món):
            </span>
            <div className="max-h-36 overflow-y-auto space-y-1.5 pr-1">
              {lastCompletedOrder.items.map((it, idx) => (
                <div key={idx} className="space-y-0.5">
                  <div className="flex justify-between items-center text-[11px] gap-2">
                    <span className="text-[#1E1B18] font-semibold truncate">
                      {it.quantity}x {it.name}
                    </span>
                    <span className="font-bold text-[#1E1B18] shrink-0">
                      {(it.price * it.quantity).toLocaleString("vi-VN")} ₫
                    </span>
                  </div>
                  {it.customNote && (
                    <p className="text-[10px] text-[#007A8C] font-medium leading-snug pl-3 break-words">
                      {it.customNote}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="pt-2 border-t border-[#1E1B18]/10 space-y-1.5 text-[11px]">
            <div className="flex justify-between items-center text-[#4A3B32]">
              <span>Tạm tính:</span>
              <span className="font-bold text-[#1E1B18]">
                {orderSubtotal.toLocaleString("vi-VN")} ₫
              </span>
            </div>
            <div className="flex justify-between items-center text-[#4A3B32]">
              <span>Phí giao hàng:</span>
              <span className="font-bold text-[#007A8C]">
                {orderShipping === 0
                  ? "Miễn phí"
                  : `${orderShipping.toLocaleString("vi-VN")} ₫`}
              </span>
            </div>
            <div className="pt-1.5 border-t border-[#1E1B18]/15 flex justify-between items-center text-sm font-black text-[#1E1B18]">
              <span>Tổng thanh toán:</span>
              <span className="text-[#FF2E9B] text-base">
                {lastCompletedOrder.total.toLocaleString("vi-VN")} ₫
              </span>
            </div>
          </div>
        </div>

        <div className="mt-6">
          <button
            type="button"
            onClick={() => setIsOrderSuccessOpen(false)}
            className="w-full py-3 rounded-full wishes-btn-pink text-xs font-black shadow-pink flex items-center justify-center gap-2"
          >
            <ShoppingBag className="w-4 h-4" />
            <span>Tiếp Tục Khám Phá WISH</span>
          </button>
        </div>

        <p className="mt-4 text-center text-[10px] text-[#4A3B32] font-bold flex items-center justify-center gap-1.5">
          <span>Make A Wish • Take A Bite</span>
          <WishesRibbonBowIcon size={13} className="text-[#FF2E9B]" />
          <span>{BRAND_CONTACT.website}</span>
        </p>
      </div>
    </div>
  );
}
