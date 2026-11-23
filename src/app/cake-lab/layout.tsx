import type { Metadata } from "next";
import React from "react";

export const metadata: Metadata = {
  title: "Đặt Bánh",
  description:
    "Đặt bánh kem thủ công theo màu bánh, kích thước, hoa văn trang trí và viết lời chúc trực tiếp trên bánh WISH.",
};

export default function CakeLabLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
