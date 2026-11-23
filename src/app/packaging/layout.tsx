import type { Metadata } from "next";
import React from "react";

export const metadata: Metadata = {
  title: "Hộp Quà & Bao Bì",
  description:
    "Hệ thống hộp quà ngôi nhà WISH Size L, M, S, XS, Thìa Ngôi Sao dập nổi và bộ thiệp quà tặng.",
};

export default function PackagingLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
