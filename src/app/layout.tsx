import type { Metadata, Viewport } from "next";
import { Playfair_Display, Montserrat, Plus_Jakarta_Sans } from "next/font/google";
import ClientProviders from "@/components/ClientProviders";
import "./globals.css";

const playfair = Playfair_Display({
  subsets: ["latin", "vietnamese"],
  variable: "--font-serif",
  display: "swap",
  style: ["normal", "italic"],
});

const montserrat = Montserrat({
  subsets: ["latin", "vietnamese"],
  variable: "--font-display",
  display: "swap",
  weight: ["400", "500", "600", "700", "800", "900"],
});

const jakarta = Plus_Jakarta_Sans({
  subsets: ["latin", "vietnamese"],
  variable: "--font-sans",
  display: "swap",
  weight: ["400", "500", "600", "700"],
});

export const viewport: Viewport = {
  themeColor: "#ED3995",
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
};

export const metadata: Metadata = {
  metadataBase: new URL("https://wishesvn.store"),
  title: "WISHES — The Little Toy House | Tiệm Bánh Ngọt Thủ Công & 3D Cake Lab Sài Gòn",
  description:
    "WISHES Boutique Pastry (28 Thảo Điền, TP. Thủ Đức) — Make a wish, take a bite. Khám phá 42 mẫu bánh kem nghệ thuật Pháp, tùy biến bánh 3D trực tuyến và hộp quà Ngôi Nhà Đồ Chơi độc bản.",
  keywords: [
    "Wishes",
    "Wishes Boutique Pastry",
    "The Little Toy House",
    "Bánh kem sinh nhật Thảo Điền",
    "Tùy biến bánh kem 3D",
    "Bánh ngọt Pháp thủ công Sài Gòn",
    "Haute Patisserie Saigon",
    "Animal Party Cake",
  ],
  authors: [{ name: "WISHES Boutique Pastry" }],
  alternates: {
    canonical: "https://wishesvn.store/",
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
  icons: {
    icon: [
      { url: "/brand/logo-icon-magenta.svg?v=3", type: "image/svg+xml" },
      { url: "/favicon.ico?v=3", sizes: "any" },
    ],
    apple: "/logo-icon.png?v=3",
  },
  openGraph: {
    title: "WISHES — The Toyhouse Pastry Ballet | 3D Spatial Bakery",
    description:
      "Make a wish, take a bite. Trải nghiệm tiệm bánh ngọt 3D tương tác, 42 tuyệt tác độc bản và hệ bao bì Ngôi Nhà Đồ Chơi tại Thảo Điền.",
    url: "https://wishesvn.store/",
    siteName: "WISHES Boutique Pastry",
    type: "website",
    locale: "vi_VN",
    images: [
      {
        url: "/assets/v2-studio/toyhouse-storefront.png?v=25",
        width: 960,
        height: 960,
        alt: "WISHES Boutique Pastry — The Little Toy House",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "WISHES — The Toyhouse Pastry Ballet",
    description: "Make a wish, take a bite. Tiệm bánh ngọt 3D tương tác tại 28 Thảo Điền, Sài Gòn.",
    images: ["/assets/v2-studio/toyhouse-storefront.png?v=25"],
  },
};

const structuredData = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Bakery",
      "@id": "https://wishesvn.store/#bakery",
      name: "WISHES Boutique Pastry",
      alternateName: "WISHES — The Little Toy House",
      url: "https://wishesvn.store/",
      image: "https://wishesvn.store/assets/v2-studio/toyhouse-storefront.png?v=25",
      logo: "https://wishesvn.store/brand/logo-magenta.svg",
      description:
        "Tiệm bánh ngọt thủ công Pháp kết hợp xưởng tùy biến bánh 3D tương tác và bao bì Ngôi Nhà Đồ Chơi độc quyền tại Thảo Điền, TP. Thủ Đức.",
      address: {
        "@type": "PostalAddress",
        streetAddress: "28 Đường Thảo Điền, Phường An Khánh",
        addressLocality: "TP. Thủ Đức",
        addressRegion: "TP. Hồ Chí Minh",
        postalCode: "700000",
        addressCountry: "VN",
      },
      geo: {
        "@type": "GeoCoordinates",
        latitude: 10.8038,
        longitude: 106.7336,
      },
      openingHoursSpecification: [
        {
          "@type": "OpeningHoursSpecification",
          dayOfWeek: [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
          ],
          opens: "07:30",
          closes: "21:30",
        },
      ],
      priceRange: "35.000₫ - 1.095.000₫",
      servesCuisine: ["French Pâtisserie", "Celebration Cakes", "Artisan Viennoiserie"],
      telephone: "+84-1900-6868",
    },
    {
      "@type": "WebSite",
      "@id": "https://wishesvn.store/#website",
      url: "https://wishesvn.store/",
      name: "WISHES Boutique Pastry",
      publisher: { "@id": "https://wishesvn.store/#bakery" },
      inLanguage: "vi-VN",
    },
    {
      "@type": "ItemList",
      name: "WISHES Signature Celebration Cakes & Artisan Pastries",
      numberOfItems: 4,
      itemListElement: [
        {
          "@type": "ListItem",
          position: 1,
          item: {
            "@type": "Product",
            name: "Parisian Lambeth Cherry Celebration Cake",
            image: "https://wishesvn.store/assets/lookbook-v2/cake_01.png?v=25",
            description: "Cốt Genoise vani Madagascar, mứt dâu Đà Lạt và viền kem sò Wilton #21.",
            offers: {
              "@type": "Offer",
              priceCurrency: "VND",
              price: "420000",
              availability: "https://schema.org/InStock",
              url: "https://wishesvn.store/cake-lab/",
            },
          },
        },
        {
          "@type": "ListItem",
          position: 2,
          item: {
            "@type": "Product",
            name: "Y2K Cool Cat Star 3D Sculpted Cake",
            image: "https://wishesvn.store/assets/lookbook-v2/cake_02.png?v=25",
            description: "Bánh kem điêu khắc linh thú Mèo Ngầu Y2K kính ngôi sao.",
            offers: {
              "@type": "Offer",
              priceCurrency: "VND",
              price: "485000",
              availability: "https://schema.org/InStock",
              url: "https://wishesvn.store/cake-lab/",
            },
          },
        },
        {
          "@type": "ListItem",
          position: 3,
          item: {
            "@type": "Product",
            name: "Coquette Satin Ribbon Heart Cake",
            image: "https://wishesvn.store/assets/lookbook-v2/cake_03.png?v=25",
            description: "Bánh trái tim bất đối xứng viền bèo nhún #104 thắt nơ lụa hồng phấn.",
            offers: {
              "@type": "Offer",
              priceCurrency: "VND",
              price: "468000",
              availability: "https://schema.org/InStock",
              url: "https://wishesvn.store/cake-lab/",
            },
          },
        },
        {
          "@type": "ListItem",
          position: 4,
          item: {
            "@type": "Product",
            name: "Blue Bow French Butter Croissant",
            image: "https://wishesvn.store/assets/lookbook-v2/cake_07.png?v=25",
            description: "Bánh sừng bò bơ Pháp Échiré ngàn lớp thắt nơ lụa xanh baby.",
            offers: {
              "@type": "Offer",
              priceCurrency: "VND",
              price: "58000",
              availability: "https://schema.org/InStock",
              url: "https://wishesvn.store/#menu",
            },
          },
        },
      ],
    },
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="vi"
      className={`${playfair.variable} ${montserrat.variable} ${jakarta.variable} motion-safe:scroll-smooth`}
    >
      <head>
        <link rel="icon" href="/brand/logo-icon-magenta.svg?v=3" type="image/svg+xml" />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData) }}
        />
      </head>
      <body className="bg-wishes-cream text-wishes-brown min-h-screen selection:bg-wishes-magenta/20 selection:text-wishes-magenta bg-noise">
        <ClientProviders>{children}</ClientProviders>
      </body>
    </html>
  );
}
