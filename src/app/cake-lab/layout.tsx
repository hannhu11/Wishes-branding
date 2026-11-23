import type { Metadata } from "next";
import React from "react";

export const metadata: Metadata = {
  title: "Đặt Bánh",
  description:
    "Đặt bánh kem thủ công theo màu bánh, kích thước và thêm hoa văn nghệ thuật, lời chúc trên thiệp WISH.",
};

export default function CakeLabLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
