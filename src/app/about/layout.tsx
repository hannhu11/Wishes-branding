import type { Metadata } from "next";
import React from "react";

export const metadata: Metadata = {
  title: "Về Wish",
  description:
    "Câu chuyện thương hiệu WISH Pastry — Make a Wish. Take a Bite. Triết lý ngọt ngào và 4 giá trị cốt lõi.",
};

export default function AboutLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
