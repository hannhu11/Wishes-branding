import type { Metadata } from "next";
import React from "react";

export const metadata: Metadata = {
  title: "Thực Đơn",
  description:
    "Thực đơn bánh thủ công WISH Pastry — Croissant, Cinnamon Roll, Cookie Gấu, Egg Tart 8 vị và Bánh Kem Nghệ Thuật 10–16cm.",
};

export default function MenuLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
