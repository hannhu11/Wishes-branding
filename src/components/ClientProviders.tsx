"use client";
import React, { ReactNode } from "react";
import { LanguageProvider } from "@/context/LanguageContext";
import { CartProvider } from "@/context/CartContext";
import CartDrawer from "@/components/CartDrawer";
import OrderSuccessModal from "@/components/OrderSuccessModal";

export default function ClientProviders({ children }: { children: ReactNode }) {
  return (
    <LanguageProvider>
      <CartProvider>
        {children}
        <CartDrawer />
        <OrderSuccessModal />
      </CartProvider>
    </LanguageProvider>
  );
}
