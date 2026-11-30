import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import { Dancing_Script } from "next/font/google";
import ClientProviders from "@/components/ClientProviders";
import "./globals.css";

const displayFont = localFont({
  src: "../../public/fonts/AButterflyOnaDaffodil.ttf",
  variable: "--font-display",
  display: "swap",
});

const dancingScriptFont = Dancing_Script({
  subsets: ["vietnamese", "latin"],
  weight: ["500", "600", "700"],
  variable: "--font-display-vn",
  display: "swap",
});

const epilogueFont = localFont({
  src: [
    {
      path: "../../public/fonts/Epilogue-VariableFont_wght.ttf",
      style: "normal",
    },
    {
      path: "../../public/fonts/Epilogue-Italic-VariableFont_wght.ttf",
      style: "italic",
    },
  ],
  variable: "--font-sans",
  display: "swap",
});

export const viewport: Viewport = {
  themeColor: "#FF2E9B",
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
};

export const metadata: Metadata = {
  metadataBase: new URL("https://wishesvn.store"),
  title: {
    default: "Make a Wish. Take a Bite.",
    template: "%s • Make a Wish. Take a Bite.",
  },
  description:
    "WISH Pastry (Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh) — Make a Wish. Take a Bite. Tiệm bánh thủ công với Croissant, Cinnamon Roll, Cookie Gấu, Egg Tart 8 vị và Bánh Kem Mèo Nghệ Thuật.",
  keywords: [
    "Wish",
    "Wish Bake",
    "Wish Pastry",
    "Make a Wish Take a Bite",
    "Bánh kem nghệ thuật Gò Vấp",
    "Croissant thủ công",
    "Egg Tart",
    "Cookie gấu",
    "Cinnamon Roll",
  ],
  authors: [{ name: "WISH Pastry" }],
  alternates: {
    canonical: "https://wishesvn.store/",
  },
  robots: {
    index: true,
    follow: true,
  },
  icons: {
    icon: [
      { url: "/brand/wish-logomark.svg?v=32", type: "image/svg+xml" },
      { url: "/favicon.ico?v=32", sizes: "any" },
    ],
    apple: "/brand/wish-icon.png?v=32",
  },
  openGraph: {
    title: "Make a Wish. Take a Bite.",
    description:
      "Tiệm bánh pastry thủ công mang đến những niềm vui ngọt ngào mỗi ngày — Croissant, Cinnamon Roll, Cookie, Egg Tart & Bánh Kem Nghệ Thuật.",
    url: "https://wishesvn.store/",
    siteName: "WISH Pastry",
    type: "website",
    locale: "vi_VN",
    images: [
      {
        url: "/assets/products/cake-cat-star-white.jpg",
        width: 1080,
        height: 1080,
        alt: "WISH Pastry — Make a Wish. Take a Bite.",
      },
    ],
  },
};

const structuredData = {
  "@context": "https://schema.org",
  "@type": "Bakery",
  name: "WISH Pastry",
  url: "https://wishesvn.store/",
  email: "wishbake@gmail.com",
  logo: "https://wishesvn.store/brand/wish-logo.png",
  description:
    "Tiệm bánh pastry thủ công tại TP. Hồ Chí Minh với Croissant, Cinnamon Roll, Cookie, Egg Tart và Bánh Kem Nghệ Thuật.",
  address: {
    "@type": "PostalAddress",
    streetAddress: "Phan Huy Ích",
    addressLocality: "Gò Vấp",
    addressRegion: "TP. Hồ Chí Minh",
    addressCountry: "VN",
  },
  openingHours: "Mo-Su 08:30-21:00",
  priceRange: "20.000₫ - 450.000₫",
  sameAs: ["https://www.instagram.com/wish.bake/"],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="vi"
      className={`${displayFont.variable} ${dancingScriptFont.variable} ${epilogueFont.variable} motion-safe:scroll-smooth`}
    >
      <head>
        <link rel="icon" href="/brand/wish-logomark.svg?v=32" type="image/svg+xml" />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }}
        />
      </head>
      <body className="bg-white text-[#1E1B18] font-sans min-h-screen antialiased">
        <ClientProviders>{children}</ClientProviders>
      </body>
    </html>
  );
}
