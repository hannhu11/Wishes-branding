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
  title: "WISHES — Tiệm Bánh Ngọt Thủ Công Haute Pâtisserie",
  description: "WISHES Boutique Pastry — Tiệm bánh ngọt nghệ thuật Pháp tại 28 Thảo Điền, TP. Thủ Đức. Make a wish. Take a bite.",
  keywords: ["Wishes", "Boutique Pastry", "Bánh Kem Sinh Nhật", "Tiệm Bánh Thảo Điền", "Bánh Pháp Thủ Công", "3D Cake Customizer"],
  authors: [{ name: "Wishes Haute Pâtisserie" }],
  icons: {
    icon: [
      { url: "/brand/logo-icon-magenta.svg?v=3", type: "image/svg+xml" },
      { url: "/favicon.ico?v=3", sizes: "any" },
    ],
    apple: "/logo-icon.png?v=3",
  },
  openGraph: {
    title: "Wishes — Boutique Pastry E-Commerce",
    description: "Make a wish. Take a bite. Boutique Pastry Experience in 3D Surrealism.",
    type: "website",
    locale: "vi_VN",
    images: ["/brand/logo-magenta.svg?v=3"],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="vi" className={`${playfair.variable} ${montserrat.variable} ${jakarta.variable} scroll-smooth`}>
      <head>
        <link rel="icon" href="/brand/logo-icon-magenta.svg?v=3" type="image/svg+xml" />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{
            __html: JSON.stringify({
              "@context": "https://schema.org",
              "@type": "Bakery",
              name: "WISHES Boutique Pastry",
              image: "/brand/logo-magenta.svg",
              description:
                "WISHES Boutique Pastry — Tiệm bánh ngọt Pháp thủ công và tùy biến bánh 3D cao cấp tại Thảo Điền, Sài Gòn. Make a wish. Take a bite.",
              address: {
                "@type": "PostalAddress",
                streetAddress: "28 Đường Thảo Điền, Phường An Khánh",
                addressLocality: "TP. Thủ Đức",
                addressRegion: "Hồ Chí Minh",
                addressCountry: "VN",
              },
              priceRange: "45.000đ - 520.000đ",
              servesCuisine: "Haute Pâtisserie Parisienne, Artisan Cakes, Viennoiserie",
              telephone: "1900 6868",
              brand: {
                "@type": "Brand",
                name: "WISHES Haute Pâtisserie",
              },
            }),
          }}
        />
      </head>
      <body className="bg-wishes-cream text-wishes-brown min-h-screen selection:bg-wishes-magenta/20 selection:text-wishes-magenta bg-noise">
        <ClientProviders>
          {children}
        </ClientProviders>
      </body>
    </html>
  );
}
