"use client";
import React, { createContext, useContext, useState, useEffect, ReactNode } from "react";
import {
  WISH_CART_STORAGE_KEY,
  purgeLegacyCartStorage,
  sanitizeCartItems,
  resolveValidCartImage,
} from "@/lib/cartMigration";

export interface CartItem {
  id: string;
  name: string;
  nameEn?: string;
  category: "cake" | "pastry" | "gift" | "custom";
  price: number;
  imageSrc: string;
  quantity: number;
  customNote?: string;
  flavorNotes?: string[];
}

export interface CustomerOrderData {
  orderId: string;
  customerName: string;
  phoneNumber: string;
  deliveryAddress: string;
  deliveryDate: string;
  deliveryTimeSlot: string;
  cakeMessage?: string;
  candlesRequirement?: string;
  specialNotes?: string;
  items: CartItem[];
  subtotal: number;
  shippingFee: number;
  total: number;
  createdAt: string;
  status: "pending_confirmation" | "confirmed" | "baking" | "delivering";
}

interface CartContextType {
  items: CartItem[];
  isOpen: boolean;
  openCart: () => void;
  closeCart: () => void;
  toggleCart: () => void;
  addItem: (product: {
    id: string;
    name: string;
    nameEn?: string;
    category?: "cake" | "pastry" | "gift" | "custom";
    price: number;
    imageSrc?: string;
    flavorNotes?: string[];
  }, quantity?: number, customNote?: string) => void;
  removeItem: (id: string, customNote?: string) => void;
  updateQuantity: (id: string, delta: number, customNote?: string) => void;
  clearCart: () => void;
  totalCount: number;
  subtotal: number;
  lastCompletedOrder: CustomerOrderData | null;
  setLastCompletedOrder: (order: CustomerOrderData | null) => void;
  isOrderSuccessOpen: boolean;
  setIsOrderSuccessOpen: (open: boolean) => void;
}

const CartContext = createContext<CartContextType | undefined>(undefined);

export function CartProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<CartItem[]>([]);
  const [isOpen, setIsOpen] = useState(false);
  const [isLoaded, setIsLoaded] = useState(false);
  const [lastCompletedOrder, setLastCompletedOrder] = useState<CustomerOrderData | null>(null);
  const [isOrderSuccessOpen, setIsOrderSuccessOpen] = useState(false);

  // Purge stale unversioned/old keys and hydrate validated v4 items
  useEffect(() => {
    purgeLegacyCartStorage();
    try {
      const saved = localStorage.getItem(WISH_CART_STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        setItems(sanitizeCartItems(parsed));
      }
    } catch (e) {
      console.warn("Failed to load cart from localStorage", e);
    } finally {
      setIsLoaded(true);
    }
  }, []);

  // Save to versioned storage key whenever items change
  useEffect(() => {
    if (!isLoaded) return;
    try {
      localStorage.setItem(WISH_CART_STORAGE_KEY, JSON.stringify(items));
    } catch (e) {
      console.warn("Failed to save cart to localStorage", e);
    }
  }, [items, isLoaded]);

  const openCart = () => setIsOpen(true);
  const closeCart = () => setIsOpen(false);
  const toggleCart = () => setIsOpen((prev) => !prev);

  const addItem = (
    product: {
      id: string;
      name: string;
      nameEn?: string;
      category?: "cake" | "pastry" | "gift" | "custom";
      price: number;
      imageSrc?: string;
      flavorNotes?: string[];
    },
    quantity: number = 1,
    customNote?: string
  ) => {
    const safeImage = resolveValidCartImage(
      product.imageSrc,
      product.id,
      product.name
    );
    setItems((prev) => {
      const existingIndex = prev.findIndex((item) => item.id === product.id && item.customNote === customNote);
      if (existingIndex > -1) {
        const updated = [...prev];
        updated[existingIndex].quantity += quantity;
        updated[existingIndex].imageSrc = safeImage;
        return updated;
      }
      return [
        ...prev,
        {
          id: product.id,
          name: product.name,
          nameEn: product.nameEn,
          category: product.category || "cake",
          price: product.price,
          imageSrc: safeImage,
          quantity,
          customNote,
          flavorNotes: product.flavorNotes,
        },
      ];
    });
  };

  const removeItem = (id: string, customNote?: string) => {
    setItems((prev) =>
      prev.filter((item) =>
        customNote === undefined
          ? item.id !== id
          : !(item.id === id && (item.customNote || "") === (customNote || ""))
      )
    );
  };

  const updateQuantity = (id: string, delta: number, customNote?: string) => {
    setItems((prev) =>
      prev
        .map((item) => {
          const matches =
            customNote === undefined
              ? item.id === id
              : item.id === id && (item.customNote || "") === (customNote || "");
          if (matches) {
            const newQty = item.quantity + delta;
            return newQty > 0 ? { ...item, quantity: newQty } : null;
          }
          return item;
        })
        .filter(Boolean) as CartItem[]
    );
  };

  const clearCart = () => {
    setItems([]);
    purgeLegacyCartStorage();
    try {
      localStorage.removeItem(WISH_CART_STORAGE_KEY);
    } catch (e) {
      // ignore
    }
  };

  const totalCount = items.reduce((acc, item) => acc + item.quantity, 0);
  const subtotal = items.reduce((acc, item) => acc + item.price * item.quantity, 0);

  return (
    <CartContext.Provider
      value={{
        items,
        isOpen,
        openCart,
        closeCart,
        toggleCart,
        addItem,
        removeItem,
        updateQuantity,
        clearCart,
        totalCount,
        subtotal,
        lastCompletedOrder,
        setLastCompletedOrder,
        isOrderSuccessOpen,
        setIsOrderSuccessOpen,
      }}
    >
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error("useCart must be used within a CartProvider");
  }
  return context;
}
