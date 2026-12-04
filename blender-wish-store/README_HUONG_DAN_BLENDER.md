# Hướng Dẫn Mô Hình 3D Cửa Hàng WISH Pastry (Đồ án GFA26GD60)

> **WISH Pastry — Make a Wish. Take a Bite.**  
> Chi nhánh concept: **Phan Huy Ích, Gò Vấp, TP.HCM**

---

## 1. Vì sao dự án dùng Blender + Chuẩn glTF 2.0 (`.glb`)?

- **Phần mềm 3D chuẩn:** **Blender** (phiên bản khuyến nghị **Blender 4.2 LTS** hoặc **3.6 LTS** trở lên) — hoàn toàn **miễn phí, mã nguồn mở**, bộ cài gọn (~350 MB tải về / ~1 GB sau cài đặt), không nặng hàng chục GB và không cần bản quyền trả phí như 3ds Max hay Cinema 4D.
- **Pipeline Dual-Output thông minh:** Toàn bộ hình khối kiến trúc, nội thất, quầy tủ bánh, 11 dòng bánh/bộ bao bì WISH, vật liệu PBR và UV texture được xuất đồng thời ra:
  1. **Chuẩn công nghiệp `glTF 2.0 (.glb)` & `.obj/.mtl`** — xem được **ngay lập tức** không cần cài Blender.
  2. **Bộ script Blender Python gốc (`build_wish_store_blender.py`)** — dựng ra file `.blend` gốc đầy đủ 8 Collection, vật liệu Principled BSDF (Blender 3.6 & 4.x), 6 góc Camera và hệ thống đèn Cycles/AgX chỉ bằng 1 cú click.

---

## 2. Cách Xem Mô Hình 3D NGAY HÔM NAY (Chưa Cần Cài Blender)

Bạn đã có sẵn bộ file hoàn chỉnh trong thư mục `blender-wish-store\`:

| Tệp / Thư mục | Công dụng | Cách mở nhanh trên Windows |
| :--- | :--- | :--- |
| `exports\WISH_Pastry_Store_3D.glb` *(6.75 MB)* | Mô hình **Full cửa hàng** (2,271 thành phần, 309,384 tam giác, nhúng sẵn 13 PNG & 6 camera) | Click đúp mở bằng **3D Viewer** có sẵn trên Windows 10/11, hoặc kéo thả vào **https://gltf-viewer.donmccurdy.com/** / **Figma** |
| `exports\WISH_Pastry_Store_Cutaway.glb` *(6.19 MB)* | Phiên bản **Dollhouse Cutaway** (2,215 thành phần — ẩn 56 chi tiết mái và bảng hiệu tầng trên để nhìn xuyên nội thất) | Mở bằng **Windows 3D Viewer** hoặc trình duyệt WebGL |
| `exports\WISH_Pastry_Store_3D.obj` (+ `.mtl`) *(36.96 MB)* | File lưới đa giác chuẩn trao đổi với SketchUp, Rhino, 3ds Max, Maya, Three.js | Mở bằng mọi phần mềm 3D (đã gán link texture tương đối `../textures/`) |
| `renders\` | **6 ảnh render 3D PBR đã tạo sẵn** (`01_hero_3quarter_exterior.png` .. `06_cafe_seating_neon_corner.png`) từ 6 góc camera chuẩn; tự cập nhật lại nếu chạy `--render` trong Blender | Mở xem trực tiếp bằng Windows Photos / trình duyệt |

---

## 3. Khi Đã Cài Blender: 2 Cách Sinh File `.blend` Gốc Chỉ Với 1 Bước

Khi ổ cứng có thêm dung lượng và bạn đã cài **Blender 3.6+** (tải miễn phí tại [blender.org](https://www.blender.org/download/)):

### Cách 1: Chạy 1-Click bằng `RUN_IN_BLENDER.bat` (Khuyên dùng)
1. Mở thư mục `blender-wish-store\`.
2. Nháy đúp chuột vào **`RUN_IN_BLENDER.bat`**.
3. Script tự tìm Blender trên máy, dựng toàn bộ 8 Collection, tự động đóng gói 13 file ảnh PNG vào trong file (`Pack Resources`) và xuất ra:
   - `exports\WISH_Pastry_Store_3D.blend`
4. Nếu muốn **render tự động tất cả 6 góc Camera** ra ảnh PNG sắc nét trong `renders\`, mở Command Prompt/PowerShell tại thư mục này và chạy:
   ```bat
   RUN_IN_BLENDER.bat --render
   ```
   *(Hoặc chạy `RUN_IN_BLENDER.bat --cutaway` để xuất riêng file `.blend` chế độ Dollhouse Cutaway).*

### Cách 2: Chạy trực tiếp trong giao diện Blender (`Scripting` tab)
1. Mở phần mềm **Blender**.
2. Chuyển sang tab **Scripting** trên thanh menu trên cùng -> bấm **Open** -> chọn file `blender-wish-store\scripts\build_wish_store_blender.py`.
3. Bấm nút **Run Script** (biểu tượng Play ▶).
4. Quay lại tab **Layout**, bấm phím **`0`** trên bàn phím số (Numpad) để ngắm trực tiếp qua Camera chính (`Cam_01_Hero_3Quarter_Exterior`), hoặc chuyển Viewport Shading sang **Rendered** để xem ánh sáng thực tế!

> **Cách nhanh khác:** Mở Blender -> `File > Import > glTF 2.0 (.glb/.gltf)` -> chọn `exports\WISH_Pastry_Store_3D.glb` (đã có sẵn toàn bộ mesh, texture đóng gói và 6 camera). Tuy nhiên chạy `build_wish_store_blender.py` sẽ có thêm đầy đủ hệ đèn Cycles, thế giới ánh sáng pastel và shader Clearcoat/Transmission chuẩn Blender.

---

## 4. Cấu Trúc 8 Collection Trong Scene

| Collection | Thành phần chính | Cutaway (`_Cutaway.glb`) |
| :--- | :--- | :--- |
| `00_Roof_Ceiling` | Trần phẳng, hệ xà gồ gỗ Oak chéo, ô sáng tầng lửng, tấm mái | **Ẩn** để nhìn xuyên nội thất |
| `01_Exterior_Facade` | Vỉa hè, mặt tiền sọc `#FF2E9B`, bảng hiệu mái nhà WISH, mái hiên sọc, cửa kính đôi tay nắm ngôi sao, bồn cây, bảng chữ A | Mặt tiền dưới giữ lại; bảng hiệu/mái trên ẩn |
| `02_Interior_Shell` | Sàn Terrazzo kem, tường gạch Aqua bóng, tường sọc hồng pastel, bảng Menu sáng đèn, 3 tầng kệ nổi, vòm hành lang bếp | Hiển thị đầy đủ |
| `03_Counters_Display` | Quầy chữ L Terrazzo, tủ kính lạnh trưng bày bánh có dải LED ấm, 3 đèn thả hồng & đèn chùm ngôi sao khu cafe | Hiển thị đầy đủ |
| `04_Pastries_Cakes` | Toàn bộ bánh trưng bày: Melon Cheesecake Cat (`ø18cm`), Signature Banoffee (`ø20cm` + bản Nơ Mint), Banoffee Tux Cat (`ø10cm`), Mewi Cheesecake (`ø12cm`), các lát bánh, Cinnamon Roll, 3 vị Tart, Croissant phủ hồng & Cookie | Hiển thị đầy đủ |
| `05_Packaging_Gifts` | Hộp bánh Ngôi Nhà WISH (`Size L` hồng, `Size S/XS` xanh), hũ muỗng ngôi sao, thẻ tích điểm Loyalty, máy POS & chuông đồng | Hiển thị đầy đủ |
| `06_Cafe_Seating_Decor` | Ghế băng nhung hồng, 2 bàn bistro Terrazzo-đồng, 4 ghế gỗ Oak đan mây, gối tựa ngôi sao vàng, rèm buộc nơ, biển Neon `"Make a Wish. Take a Bite."`, tranh chiến dịch | Hiển thị đầy đủ |
| `07_Lighting_Cameras` | Đèn mặt trời, đèn sky fill, đèn rọi tủ bánh/khu cafe và 6 góc máy quay chuẩn studio | Hiển thị đầy đủ |

---

## 5. Danh Sách 6 Góc Camera Chuẩn (`Cam_01` .. `Cam_06`)

| Tên Camera | Góc nhìn & Mục đích trình bày |
| :--- | :--- |
| `Cam_01_Hero_3Quarter_Exterior` | Góc 3/4 ngoại thất từ vỉa hè nhìn toàn bộ mặt tiền cửa hàng WISH |
| `Cam_02_Front_Facade_Elevation` | Góc chính diện mặt tiền nhấn bảng hiệu ngôi sao, mái hiên sọc & cửa sổ bánh |
| `Cam_03_Interior_Counter_Showcase` | Góc bên trong hướng thẳng vào quầy tủ bánh lạnh, bảng Menu & kệ hộp quà |
| `Cam_04_Pastry_Vitrine_Closeup` | Cận cảnh chi tiết từng mẫu bánh kem & bánh nướng bên trong tủ kính |
| `Cam_05_Dollhouse_Cutaway_Iso` | Góc Isometric từ trên cao xuống lý tưởng cho `WISH_Pastry_Store_Cutaway.glb` |
| `Cam_06_Cafe_Photospot_Corner` | Góc check-in khu bàn cafe, ghế băng nhung hồng, rèm và đèn Neon slogan |

---

## 6. Hệ Vật Liệu PBR & Bảng Màu WISH (GFA26GD60)

| Nhóm | Token / Tên Vật Liệu | Mã Màu Hex | Thuộc tính PBR nổi bật |
| :--- | :--- | :--- | :--- |
| Brand Accent | `WISH_Pink_Hot` | `#FF2E9B` | Sơn satin (`Roughness 0.35`) |
| Brand Deep | `WISH_Pink_Deep` | `#D4167A` | Viền & chỉ nổi (`Roughness 0.40`) |
| Pastel Wall | `WISH_Pink_Blush` / `Stripes` | `#FFD3EE` / `#FFE4F5` | Tường lì & giấy dán sọc (`Roughness 0.62`) |
| Sky Aqua | `WISH_Cyan` / `Wall_Aqua_Tiles` | `#00E5FF` / `#82DDF2` | Gạch men bóng Clearcoat (`Roughness 0.16`) |
| Accent Spark | `WISH_Lime` / `WISH_Star_Yellow` | `#CEFF05` / `#FFF96D` | Chi tiết ống khói & ngôi sao (`Roughness 0.25–0.35`) |
| Stone & Base | `WISH_Cream_Plaster` / `Terrazzo` | `#FFF9F5` / `#F5ECE2` | Đá Terrazzo mài (`Roughness 0.18–0.38`) |
| Wood & Craft | `WISH_Oak_Wood` / `Rattan` | `#BA8C5E` / `#D9B686` | Gỗ sồi tự nhiên & mây đan (`Roughness 0.58–0.74`) |
| Metal & Glass | `WISH_Brushed_Brass` / `Clear_Glass` | `#E3BE62` / `#ECFDFF` | Kim loại (`Metallic 0.92`) & Kính trong (`Alpha 0.20`) |
| Neon & LED | `WISH_Sign_Neon_Slogan` / `Warm_LED` | `#FF2E9B` / `#FFE8C2` | Phát sáng (`Emission Strength 2.2–5.5`) |
