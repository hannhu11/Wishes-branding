import type { CartItem } from "@/context/CartContext";
import { STOREFRONT_MENU_ITEMS, WISHES_PRODUCTS } from "@/data/wishesData";

export const WISH_CART_STORAGE_KEY = "wish_cart_v8";

export const LEGACY_CART_STORAGE_KEYS = [
  "wish_cart_v7",
  "wish_cart_v6",
  "wish_cart_v5",
  "wish_cart_v4",
  "wishes_cart_v3",
  "wishes_cart_v2",
  "wishes_cart_v1",
];

// Whitelisted real asset paths served from public/assets/*
export const VALID_ASSET_IMAGE_PATHS = new Set<string>([
  "/assets/hero/hero-campaign-1.jpg",
  "/assets/hero/hero-campaign-2.jpg",
  "/assets/hero/hero-campaign-3.jpg",
  "/assets/hero/hero-campaign-4.jpg",
  "/assets/catalogue/melon-cheesecake-18cm.jpg",
  "/assets/catalogue/signature-banoffee-20cm.jpg",
  "/assets/catalogue/signature-banoffee-20cm-ribbon.jpg",
  "/assets/catalogue/banoffee-tux-cat-10cm.jpg",
  "/assets/catalogue/mewi-cheesecake-12cm.jpg",
  "/assets/catalogue/banoffee-slice.jpg",
  "/assets/catalogue/cheesecake-slice.jpg",
  "/assets/catalogue/cinnamon-roll.jpg",
  "/assets/catalogue/tart.jpg",
  "/assets/catalogue/wishes-cookie.jpg",
  "/assets/wish-club/club-hero-table.jpg",
  "/assets/wish-club/club-house-box.jpg",
  "/assets/wish-club/club-chef-craft.jpg",
  "/assets/wish-club/club-member-look.jpg",
  "/assets/wish-club/club-ode-to-wish.jpg",
  "/assets/wish-club/club-wish-chu.jpg",
  "/assets/wish-club/canva-tier-badge.jpg",
  "/assets/wish-club/canva-club-frame.jpg",
  "/assets/products/croissant-pink.png",
  "/assets/products/croissant-plate.jpg",
  "/assets/products/croissant-tray.jpg",
  "/assets/products/cinnamon-roll-stars.png",
  "/assets/products/cinnamon-rolls-platter.jpg",
  "/assets/products/cinnamon-roll-closeup.jpg",
  "/assets/products/cookie-bear-blanket.png",
  "/assets/products/cookie-assorted-flatlay.jpg",
  "/assets/products/cookie-seasalt-choco.jpg",
  "/assets/products/cookie-star-swirl.png",
  "/assets/products/cookie-bear-twin.png",
  "/assets/products/cookie-bear-choco.png",
  "/assets/products/cookie-bear-pink.png",
  "/assets/products/egg-tart-plate.jpg",
  "/assets/products/egg-tart-tray.jpg",
  "/assets/products/cake-cat-white.png",
  "/assets/products/cake-cat-black.png",
  "/assets/products/cake-cat-star-white.jpg",
  "/assets/products/cake-cat-rainbow.jpg",
  "/assets/products/cake-cat-glasses.jpg",
  "/assets/store/wish-govap-store.jpg",
]);

export const DEFAULT_CAKE_FALLBACK_IMG = "/assets/catalogue/mewi-cheesecake-12cm.jpg";

// Remap obsolete v1-v4 asset paths (deleted PNGs or old menu paths) -> live curated paths
const LEGACY_IMAGE_PATH_REMAP: Record<string, string> = {
  "/assets/products/cinnamon-roll-glaze.png": "/assets/catalogue/cinnamon-roll.jpg",
  "/assets/products/cinnamon-roll-glazed.png": "/assets/catalogue/cinnamon-roll.jpg",
  "/assets/products/cinnamon-roll-stars.png": "/assets/catalogue/cinnamon-roll.jpg",
  "/assets/products/cookie-bear-sleep.png": "/assets/catalogue/wishes-cookie.jpg",
  "/assets/products/cookie-bear-blanket.png": "/assets/catalogue/wishes-cookie.jpg",
  "/assets/products/cake-dory-snowman.jpg": "/assets/catalogue/melon-cheesecake-18cm.jpg",
  "/assets/products/cake-frosty-kiss.jpg": "/assets/catalogue/signature-banoffee-20cm.jpg",
  "/assets/products/cake-swiss-roll.jpg": "/assets/catalogue/signature-banoffee-20cm.jpg",
  "/assets/products/cake-egg-chococake.jpg": "/assets/catalogue/cheesecake-slice.jpg",
  "/assets/products/egg-tart-plate.jpg": "/assets/catalogue/tart.jpg",
  "/assets/products/egg-tart-tray.jpg": "/assets/catalogue/tart.jpg",
  "/assets/products/croissant-pink.png": "/assets/catalogue/cinnamon-roll.jpg",
};

function isLegacyRibbonBanoffeeId(rawId?: string): boolean {
  if (!rawId) return false;
  const normalized = rawId.trim().toLowerCase();
  return (
    normalized === "signature-banoffee-ribbon-20cm" ||
    normalized.startsWith("signature-banoffee-ribbon-20cm-") ||
    normalized === "signature-banoffee-20cm-ribbon" ||
    normalized.startsWith("signature-banoffee-20cm-ribbon-")
  );
}

function stripQueryHash(src: string): string {
  return src.split("?")[0].split("#")[0].trim();
}

export function resolveValidCartImage(
  rawPath: string | undefined | null,
  itemId?: string,
  itemName?: string
): string {
  const normalizedId = (itemId || "").trim().toLowerCase();
  const normalizedName = (itemName || "").trim().toLowerCase();

  // Remap deprecated ribbon product IDs/names to the canonical Signature Banoffee image
  if (
    isLegacyRibbonBanoffeeId(normalizedId) ||
    (!normalizedId && (normalizedName.includes("ribbon") || normalizedName.includes("nơ")))
  ) {
    return "/assets/catalogue/signature-banoffee-20cm.jpg";
  }

  if (rawPath && typeof rawPath === "string") {
    const clean = stripQueryHash(rawPath);
    if (VALID_ASSET_IMAGE_PATHS.has(clean)) {
      return clean;
    }
    if (LEGACY_IMAGE_PATH_REMAP[clean]) {
      return LEGACY_IMAGE_PATH_REMAP[clean];
    }
  }

  // Explicit ID & legacy alias checks (most specific first)
  if (
    normalizedId === "combo-6-wishes-cookie" ||
    normalizedId.startsWith("combo-6-wishes-cookie-") ||
    normalizedId === "wishes-cookie" ||
    normalizedId.startsWith("wishes-cookie-") ||
    normalizedId === "cookie" ||
    normalizedId.startsWith("cookie-") ||
    normalizedId.includes("combo-gau-que") ||
    normalizedId.includes("combo-tiec-ngot")
  ) {
    return "/assets/catalogue/wishes-cookie.jpg";
  }
  if (
    normalizedId === "combo-3-tart" ||
    normalizedId.startsWith("combo-3-tart-") ||
    normalizedId.includes("combo-tra-chieu") ||
    normalizedId.includes("combo-tu-thuong") ||
    normalizedId === "egg-tart" ||
    normalizedId.startsWith("egg-tart-")
  ) {
    return "/assets/catalogue/tart.jpg";
  }
  if (normalizedId === "croissant" || normalizedId.startsWith("croissant-")) {
    return "/assets/catalogue/cinnamon-roll.jpg";
  }
  if (normalizedId === "small-cat-black") {
    return "/assets/catalogue/banoffee-tux-cat-10cm.jpg";
  }
  if (normalizedId === "small-cat-white" || normalizedId === "small-cakes") {
    return "/assets/catalogue/mewi-cheesecake-12cm.jpg";
  }
  if (
    normalizedId === "big-cakes" ||
    normalizedId === "big-cat-white" ||
    normalizedId === "big-cat-black"
  ) {
    return "/assets/catalogue/signature-banoffee-20cm.jpg";
  }

  const allCatalog = [...STOREFRONT_MENU_ITEMS, ...WISHES_PRODUCTS].sort(
    (a, b) => b.id.length - a.id.length
  );

  const byId = allCatalog.find(
    (p) => normalizedId === p.id || normalizedId.startsWith(`${p.id}-`)
  );
  if (byId && VALID_ASSET_IMAGE_PATHS.has(byId.imageSrc)) {
    return byId.imageSrc;
  }

  if (normalizedName.includes("melon")) {
    return "/assets/catalogue/melon-cheesecake-18cm.jpg";
  }
  if (normalizedName.includes("ribbon") || normalizedName.includes("nơ")) {
    return "/assets/catalogue/signature-banoffee-20cm.jpg";
  }
  if (normalizedName.includes("banoffee") && normalizedName.includes("slice")) {
    return "/assets/catalogue/banoffee-slice.jpg";
  }
  if (normalizedName.includes("cheesecake") && normalizedName.includes("slice")) {
    return "/assets/catalogue/cheesecake-slice.jpg";
  }
  if (normalizedName.includes("banoffee") && (normalizedName.includes("tux") || normalizedName.includes("10"))) {
    return "/assets/catalogue/banoffee-tux-cat-10cm.jpg";
  }
  if (normalizedName.includes("banoffee")) {
    return "/assets/catalogue/signature-banoffee-20cm.jpg";
  }
  if (normalizedName.includes("mewi") || normalizedName.includes("12cm")) {
    return "/assets/catalogue/mewi-cheesecake-12cm.jpg";
  }
  if (normalizedName.includes("cinnamon") || normalizedName.includes("cuộn quế")) {
    return "/assets/catalogue/cinnamon-roll.jpg";
  }
  if (normalizedName.includes("cookie") || normalizedName.includes("quy")) {
    return "/assets/catalogue/wishes-cookie.jpg";
  }
  if (normalizedName.includes("tart")) {
    return "/assets/catalogue/tart.jpg";
  }
  if (normalizedName.includes("croissant") || normalizedName.includes("sừng bò")) {
    return "/assets/catalogue/cinnamon-roll.jpg";
  }
  if (normalizedName.includes("mèo đen")) {
    return "/assets/catalogue/banoffee-tux-cat-10cm.jpg";
  }
  if (normalizedName.includes("mèo")) {
    return "/assets/catalogue/mewi-cheesecake-12cm.jpg";
  }

  return DEFAULT_CAKE_FALLBACK_IMG;
}

export function purgeLegacyCartStorage(): void {
  if (typeof window === "undefined") return;
  try {
    for (const oldKey of LEGACY_CART_STORAGE_KEYS) {
      window.localStorage.removeItem(oldKey);
    }
  } catch {
    // Non-fatal in private browsing / blocked storage
  }
}

export function sanitizeCartItems(raw: unknown): CartItem[] {
  if (!Array.isArray(raw)) return [];
  const cleanList: CartItem[] = [];

  for (const entry of raw) {
    if (!entry || typeof entry !== "object") continue;
    const item = entry as Partial<CartItem>;
    if (
      !item.id ||
      !item.name ||
      typeof item.price !== "number" ||
      !Number.isFinite(item.price) ||
      item.price <= 0
    ) {
      continue;
    }

    const quantity =
      typeof item.quantity === "number" && Number.isFinite(item.quantity)
        ? Math.max(1, Math.min(99, Math.floor(item.quantity)))
        : 1;

    const rawId = String(item.id);
    const isLegacyRibbonBanoffee = isLegacyRibbonBanoffeeId(rawId);

    // Normalize legacy v6 bare 120k Wishes Cookie box entry if encountered directly
    const isLegacyV6CookieBox =
      rawId === "wishes-cookie" && !item.customNote && item.price === 120000;

    const cleanId = isLegacyRibbonBanoffee
      ? "signature-banoffee-20cm"
      : isLegacyV6CookieBox
        ? "combo-6-wishes-cookie"
        : rawId;
    const cleanName = isLegacyRibbonBanoffee
      ? "Signature Banoffee | ø20cm"
      : isLegacyV6CookieBox
        ? "Combo 6 Wishes Cookie"
        : String(item.name);
    const cleanNameEn = isLegacyRibbonBanoffee
      ? "Signature Banoffee | ø20cm"
      : isLegacyV6CookieBox
        ? "Wishes Cookie Box (6 Pcs)"
        : item.nameEn
          ? String(item.nameEn)
          : undefined;
    const cleanCategory = isLegacyRibbonBanoffee
      ? "cake"
      : isLegacyV6CookieBox
        ? "gift"
        : item.category === "cake" ||
            item.category === "pastry" ||
            item.category === "gift" ||
            item.category === "custom"
          ? item.category
          : "pastry";
    const cleanCustomNote = item.customNote ? String(item.customNote) : undefined;
    const cleanImageSrc = isLegacyRibbonBanoffee
      ? "/assets/catalogue/signature-banoffee-20cm.jpg"
      : resolveValidCartImage(item.imageSrc, cleanId, cleanName);

    if (cleanId === "signature-banoffee-20cm") {
      const existing = cleanList.find(
        (existingItem) =>
          existingItem.id === cleanId &&
          (existingItem.customNote || "") === (cleanCustomNote || "") &&
          existingItem.price === item.price
      );
      if (existing) {
        existing.quantity = Math.min(99, existing.quantity + quantity);
        continue;
      }
    }

    cleanList.push({
      id: cleanId,
      name: cleanName,
      nameEn: cleanNameEn,
      category: cleanCategory,
      price: item.price,
      quantity,
      imageSrc: cleanImageSrc,
      customNote: cleanCustomNote,
      flavorNotes: Array.isArray(item.flavorNotes)
        ? item.flavorNotes.map(String)
        : undefined,
    });
  }

  return cleanList;
}

export function handleSafeImageError(
  e: React.SyntheticEvent<HTMLImageElement>,
  fallbackSrc: string = DEFAULT_CAKE_FALLBACK_IMG
): void {
  const img = e.currentTarget;
  if (img.dataset.fallbackApplied === "true") return;
  img.dataset.fallbackApplied = "true";
  img.src = fallbackSrc;
}
