import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Join Wish Club — Thẻ Thành Viên | WISH Pastry",
  description:
    "Tham gia Wish Club để tích Ngôi Sao từ mỗi đơn bánh thủ công tại WISH Gò Vấp, nhận ưu đãi thành viên lên đến 12% & bánh sinh nhật miễn phí.",
};

export default function WishClubLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return children;
}
