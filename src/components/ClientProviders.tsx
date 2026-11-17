"use client";
import React, { ReactNode } from "react";
import { CartProvider } from "@/context/CartContext";
import CartDrawer from "@/components/CartDrawer";
import OrderSuccessModal from "@/components/OrderSuccessModal";

export default function ClientProviders({ children }: { children: ReactNode }) {
  return (
    <CartProvider>
      {children}
      <CartDrawer />
      <OrderSuccessModal />
    </CartProvider>
  );
}
