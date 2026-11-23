import type { Metadata } from "next";
import React from "react";

export const metadata: Metadata = {
  title: "Đặt Bánh | WISH Pastry",
  description:
    "Đặt bánh kem thủ công theo màu bánh, kích thước, cốt bánh Signature và thêm hoa văn, lời chúc trên thiệp WISH.",
};

export default function CakeLabLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
