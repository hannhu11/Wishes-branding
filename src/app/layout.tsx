import type { Metadata, Viewport } from "next";
import localFont from "next/font/local";
import ClientProviders from "@/components/ClientProviders";
import "./globals.css";

const displayFont = localFont({
  src: "../../public/fonts/AButterflyOnaDaffodil.ttf",
  variable: "--font-display",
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
  title: "WISHES — Make a Wish. Take a Bite. | Tiệm Bánh Pastry Thủ Công",
  description:
    "WISHES Pastry (Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh) — Make a Wish, Take a Bite. Khám phá 5 dòng bánh thủ công Croissant, Cinnamon Roll, Cookie, Egg Tart và Bánh Kem Nghệ Thuật.",
  keywords: [
    "Wishes",
    "Wishes Bake",
    "Wishes Pastry",
    "Make a Wish Take a Bite",
    "Bánh kem nghệ thuật Gò Vấp",
    "Croissant thủ công",
    "Egg Tart",
    "Cookie gấu",
    "Cinnamon Roll",
  ],
  authors: [{ name: "WISHES Pastry" }],
  alternates: {
    canonical: "https://wishesvn.store/",
  },
  robots: {
    index: true,
    follow: true,
  },
  icons: {
    icon: [
      { url: "/brand/wishes-logomark.svg", type: "image/svg+xml" },
      { url: "/favicon.ico", sizes: "any" },
    ],
    apple: "/brand/wishes-logomark.svg",
  },
  openGraph: {
    title: "WISHES — Make a Wish. Take a Bite.",
    description:
      "Thương hiệu bánh pastry thủ công mang đến những niềm vui nhỏ bé mỗi ngày — Croissant, Cinnamon Roll, Cookie, Egg Tart & Visual Art Cakes.",
    url: "https://wishesvn.store/",
    siteName: "WISHES Pastry",
    type: "website",
    locale: "vi_VN",
    images: [
      {
        url: "/assets/products/cake-cat-star-white.jpg",
        width: 1080,
        height: 1080,
        alt: "WISHES Pastry — Make a Wish. Take a Bite.",
      },
    ],
  },
};

const structuredData = {
  "@context": "https://schema.org",
  "@type": "Bakery",
  name: "WISHES Pastry",
  url: "https://wishesvn.store/",
  email: "wishesbake@gmail.com",
  logo: "https://wishesvn.store/brand/wishes-full-logo.svg",
  description:
    "Thương hiệu bánh pastry thủ công tại TP. Hồ Chí Minh với 5 dòng bánh cốt lõi: Croissant, Cinnamon Roll, Cookie, Egg Tart và Bánh Kem Nghệ Thuật.",
  address: {
    "@type": "PostalAddress",
    streetAddress: "Phan Huy Ích",
    addressLocality: "Gò Vấp",
    addressRegion: "TP. Hồ Chí Minh",
    addressCountry: "VN",
  },
  priceRange: "20.000₫ - 450.000₫",
  sameAs: ["https://www.instagram.com/wishes.bake/"],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="vi"
      className={`${displayFont.variable} ${epilogueFont.variable} motion-safe:scroll-smooth`}
    >
      <head>
        <link rel="icon" href="/brand/wishes-logomark.svg" type="image/svg+xml" />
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
