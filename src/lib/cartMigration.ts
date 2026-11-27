import type React from "react";
import { STOREFRONT_MENU_ITEMS, WISHES_PRODUCTS } from "@/data/wishesData";

export const WISH_CART_STORAGE_KEY = "wish_cart_v4";

export const LEGACY_CART_STORAGE_KEYS = [
  "wishes_cart_items_v2",
  "wishes_cart_items_v1",
  "wishes_cart_items",
  "wish_cart_v3",
];

export const DEFAULT_FALLBACK_CAKE_IMAGE = "/assets/products/cake-cat-white.png";

/**
 * Exact case-sensitive whitelist of valid image paths in `public/`.
 * Verified directly against disk so stale V1/V2 or deleted image paths
 * never survive into CartContext hydration.
 */
export const VALID_ASSET_IMAGE_PATHS = new Set<string>([
  "/assets/packaging/cip-envelope.png",
  "/assets/packaging/cip-folder.png",
  "/assets/packaging/gift-star-spoon.png",
  "/assets/packaging/packaging-size-l.png",
  "/assets/packaging/packaging-size-m.png",
  "/assets/packaging/packaging-size-s-xs.png",
  "/assets/products/cake-cat-black.png",
  "/assets/products/cake-cat-glasses.jpg",
  "/assets/products/cake-cat-rainbow.jpg",
  "/assets/products/cake-cat-star-white.jpg",
  "/assets/products/cake-cat-white.png",
  "/assets/products/cinnamon-roll-closeup.jpg",
  "/assets/products/cinnamon-roll-stars.png",
  "/assets/products/cinnamon-rolls-platter.jpg",
  "/assets/products/cookie-assorted-flatlay.jpg",
  "/assets/products/cookie-bear-blanket.png",
  "/assets/products/cookie-bear-choco.png",
  "/assets/products/cookie-bear-pink.png",
  "/assets/products/cookie-bear-twin.png",
  "/assets/products/cookie-seasalt-choco.jpg",
  "/assets/products/cookie-star-swirl.png",
  "/assets/products/croissant-pink.png",
  "/assets/products/croissant-plate.jpg",
  "/assets/products/croissant-tray.jpg",
  "/assets/products/egg-tart-plate.jpg",
  "/assets/products/egg-tart-tray.jpg",
  "/assets/store/wish-govap-store.jpg",
  "/brand/wish-icon.png",
  "/brand/wish-logo-white.png",
  "/brand/wish-logo.png",
]);

export function normalizeAssetPath(rawPath?: string): string {
  if (!rawPath || typeof rawPath !== "string") return "";
  const trimmed = rawPath.trim();
  if (!trimmed) return "";
  const withSlash = trimmed.startsWith("/") ? trimmed : `/${trimmed}`;
  return withSlash.split("?")[0];
}

export function isValidLocalAssetPath(rawPath?: string): boolean {
  const clean = normalizeAssetPath(rawPath);
  return clean.length > 0 && VALID_ASSET_IMAGE_PATHS.has(clean);
}

/**
 * Resolves any missing, obsolete, or malformed image path against live
 * WISHES catalog products or verified local fallback images.
 */
export function resolveValidCartImage(
  rawPath?: string,
  itemId?: string,
  itemName?: string
): string {
  if (isValidLocalAssetPath(rawPath)) {
    return rawPath!.trim().startsWith("/")
      ? rawPath!.trim()
      : `/${rawPath!.trim()}`;
  }

  const normalizedId = (itemId || "").toLowerCase();
  const normalizedName = (itemName || "").toLowerCase();

  const allCatalog = [...STOREFRONT_MENU_ITEMS, ...WISHES_PRODUCTS];
  const matchedProduct = allCatalog.find(
    (p) =>
      normalizedId.startsWith(p.id.toLowerCase()) ||
      normalizedName.includes(p.displayName.toLowerCase()) ||
      normalizedName.includes(p.viName.toLowerCase())
  );

  if (matchedProduct && isValidLocalAssetPath(matchedProduct.imageSrc)) {
    return matchedProduct.imageSrc;
  }

  if (normalizedName.includes("cinnamon") || normalizedName.includes("cuộn quế")) {
    return "/assets/products/cinnamon-roll-stars.png";
  }
  if (normalizedName.includes("croissant") || normalizedName.includes("sừng bò")) {
    return "/assets/products/croissant-pink.png";
  }
  if (normalizedName.includes("cookie") || normalizedName.includes("gấu")) {
    return "/assets/products/cookie-bear-blanket.png";
  }
  if (normalizedName.includes("egg tart") || normalizedName.includes("tart")) {
    return "/assets/products/egg-tart-plate.jpg";
  }

  return DEFAULT_FALLBACK_CAKE_IMAGE;
}

export interface HydratableCartItem {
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

/**
 * Purges legacy V1/V2/V3 storage keys so removed items (like old glazed cinnamon rolls
 * with dead image paths) cannot survive into the current storefront.
 */
export function purgeLegacyCartStorage(): void {
  if (typeof window === "undefined") return;
  try {
    for (const legacyKey of LEGACY_CART_STORAGE_KEYS) {
      localStorage.removeItem(legacyKey);
    }
  } catch {
    // Ignore storage access errors
  }
}

/**
 * Validates hydrated `wish_cart_v4` JSON entries, ensuring valid schema and verified
 * existing image paths for every line item.
 */
export function sanitizeCartItems(raw: unknown): HydratableCartItem[] {
  if (!Array.isArray(raw)) return [];
  const validCategories = new Set(["cake", "pastry", "gift", "custom"]);

  return raw
    .filter((entry): entry is Record<string, unknown> => {
      if (!entry || typeof entry !== "object") return false;
      const obj = entry as Record<string, unknown>;
      return (
        typeof obj.id === "string" &&
        obj.id.trim().length > 0 &&
        typeof obj.name === "string" &&
        obj.name.trim().length > 0 &&
        typeof obj.price === "number" &&
        Number.isFinite(obj.price) &&
        obj.price > 0 &&
        typeof obj.quantity === "number" &&
        Number.isFinite(obj.quantity) &&
        obj.quantity >= 1
      );
    })
    .map((obj) => {
      const cat = typeof obj.category === "string" && validCategories.has(obj.category)
        ? (obj.category as HydratableCartItem["category"])
        : "cake";
      return {
        id: String(obj.id),
        name: String(obj.name),
        nameEn: typeof obj.nameEn === "string" ? obj.nameEn : undefined,
        category: cat,
        price: Number(obj.price),
        imageSrc: resolveValidCartImage(
          typeof obj.imageSrc === "string" ? obj.imageSrc : undefined,
          String(obj.id),
          String(obj.name)
        ),
        quantity: Math.max(1, Math.floor(Number(obj.quantity))),
        customNote: typeof obj.customNote === "string" ? obj.customNote : undefined,
        flavorNotes: Array.isArray(obj.flavorNotes)
          ? obj.flavorNotes.filter((n): n is string => typeof n === "string")
          : undefined,
      };
    });
}

/**
 * Loop-safe `onError` handler for `<img>` elements.
 */
export function handleSafeImageError(
  e: React.SyntheticEvent<HTMLImageElement>,
  fallbackSrc: string = DEFAULT_FALLBACK_CAKE_IMAGE
): void {
  const img = e.currentTarget;
  if (img.dataset.fallbackApplied === "true") return;
  img.dataset.fallbackApplied = "true";
  img.src = fallbackSrc;
}
