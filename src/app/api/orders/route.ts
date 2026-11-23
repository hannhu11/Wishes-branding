import { NextResponse } from "next/server";
import fs from "fs";
import path from "path";

export async function POST(request: Request) {
  try {
    const body = await request.json();
    const {
      customerName,
      phoneNumber,
      deliveryAddress,
      deliveryDate,
      deliveryTimeSlot,
      cakeMessage,
      candlesRequirement,
      specialNotes,
      items,
      subtotal,
      shippingFee,
      total,
    } = body;

    // Validate required fields
    if (!customerName || !customerName.trim()) {
      return NextResponse.json(
        { success: false, message: "Vui lòng nhập họ và tên của bạn" },
        { status: 400 }
      );
    }

    if (!phoneNumber || !phoneNumber.trim()) {
      return NextResponse.json(
        { success: false, message: "Vui lòng nhập số điện thoại để tiệm liên hệ xác nhận" },
        { status: 400 }
      );
    }

    if (!items || !items.length) {
      return NextResponse.json(
        { success: false, message: "Giỏ hàng hiện chưa có món nào" },
        { status: 400 }
      );
    }

    // Generate Order ID: WISHES-YYYYMMDD-XXXX
    const dateStr = new Date().toISOString().slice(0, 10).replace(/-/g, "");
    const randomSuffix = Math.floor(1000 + Math.random() * 9000);
    const orderId = `WISHES-${dateStr}-${randomSuffix}`;

    const newOrder = {
      orderId,
      customerName: customerName.trim(),
      phoneNumber: phoneNumber.trim(),
      deliveryAddress: (deliveryAddress || "").trim(),
      deliveryDate: deliveryDate || new Date().toISOString().slice(0, 10),
      deliveryTimeSlot: deliveryTimeSlot || "Sáng (08:30 - 12:00)",
      cakeMessage: (cakeMessage || "").trim(),
      candlesRequirement: (candlesRequirement || "Nến tiêu chuẩn Wishes").trim(),
      specialNotes: (specialNotes || "").trim(),
      items,
      subtotal: subtotal || 0,
      shippingFee: shippingFee || 0,
      total: total || subtotal || 0,
      createdAt: new Date().toISOString(),
      status: "pending_confirmation",
    };

    // Store into local file for persistence
    try {
      const dataDir = path.join(process.cwd(), "data");
      if (!fs.existsSync(dataDir)) {
        fs.mkdirSync(dataDir, { recursive: true });
      }
      const filePath = path.join(dataDir, "orders.json");
      let existingOrders = [];
      if (fs.existsSync(filePath)) {
        try {
          const raw = fs.readFileSync(filePath, "utf-8");
          existingOrders = JSON.parse(raw);
        } catch (e) {
          existingOrders = [];
        }
      }
      existingOrders.unshift(newOrder);
      fs.writeFileSync(filePath, JSON.stringify(existingOrders, null, 2), "utf-8");
    } catch (fsErr) {
      console.warn("Could not write order to disk:", fsErr);
    }

    return NextResponse.json({
      success: true,
      message: "Đặt bánh thành công! Cửa hàng WISHES sẽ sớm gọi xác nhận.",
      order: newOrder,
    });
  } catch (error) {
    console.error("Order processing error:", error);
    return NextResponse.json(
      { success: false, message: "Có lỗi khi xử lý đơn hàng, vui lòng thử lại hoặc liên hệ wishesbake@gmail.com" },
      { status: 500 }
    );
  }
}

export async function GET() {
  try {
    const filePath = path.join(process.cwd(), "data", "orders.json");
    if (fs.existsSync(filePath)) {
      const raw = fs.readFileSync(filePath, "utf-8");
      const orders = JSON.parse(raw);
      return NextResponse.json({ success: true, count: orders.length, orders });
    }
    return NextResponse.json({ success: true, count: 0, orders: [] });
  } catch (e) {
    return NextResponse.json({ success: false, orders: [] });
  }
}
