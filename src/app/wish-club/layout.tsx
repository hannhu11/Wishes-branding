import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Join Wish Club — Khách Hàng Thân Thiết | WISH Pastry",
  description:
    "Tham gia Wish Club với 2 hạng Ode to Wish & Wish-Chu tại WISH Gò Vấp. Tích điểm 10.000đ = 1 Point để nâng hạng, đổi merchandise từ Wish và nhận voucher sinh nhật đến 100.000đ.",
};

export default function WishClubLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return children;
}
