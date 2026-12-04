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
| `exports\WISH_Pastry_Store_3D.glb` *(24.56 MB)* | Mô hình **Full cửa hàng PBR V3** (5,481 thành phần, 79 vật liệu có Normal/ORM/Clearcoat/SSS/Sheen, nhúng sẵn 42 PNG & 6 camera) | Click đúp mở bằng **3D Viewer** có sẵn trên Windows 10/11, hoặc kéo thả vào **https://gltf-viewer.donmccurdy.com/** / **Figma** |
| `exports\WISH_Pastry_Store_Cutaway.glb` *(23.47 MB)* | Phiên bản **Dollhouse Cutaway V3** (5,283 thành phần — ẩn 198 chi tiết trần, mái & bảng hiệu trên để nhìn xuyên nội thất) | Mở bằng **Windows 3D Viewer** hoặc trình duyệt WebGL |
| `exports\WISH_Pastry_Store_3D.obj` (+ `.mtl`) *(68.01 MB)* | File lưới đa giác chuẩn trao đổi với SketchUp, Rhino, 3ds Max, Maya, Three.js (486,318 đỉnh / 552,034 tam giác) | Mở bằng mọi phần mềm 3D (đã gán link texture tương đối `../textures/`) |
| `exports\WISH_Packaging_Lineup_3D.glb` *(9.83 MiB)* | Studio **Trọn bộ Bao bì 3D Couture V3** (511 node, 42 vật liệu, 5 camera — Size L đóng & mở nắp khoe Melon Cheesecake, khay trượt Size M, Cube Size S, Túi XS, Thìa Ngôi Sao, Folder & Bao thư) | Mở bằng **Windows 3D Viewer** hoặc WebGL |
| `renders\` | **10 ảnh render 3D PBR 1920×1280** (`01..06` cửa hàng + `07..08` cận cảnh bánh/ghế + `09..10` studio bao bì) với HDR studio reflection, SSAO & bóng nắng | Mở xem trực tiếp bằng Windows Photos / trình duyệt |
| `thesis_evidence\` | **Bộ bằng chứng khóa luận V3**: ảnh `clay/` (AO đất sét), `wireframe/` (lưới đa giác) và 4 bảng tổng hợp `proof_sheets/proof_01..04_*.png` | Đưa thẳng vào Slide & Báo cáo Bảo vệ Đồ án |

---

## 3. Khi Đã Cài Blender: 2 Cách Sinh File `.blend` Gốc Chỉ Với 1 Bước

Khi ổ cứng có thêm dung lượng và bạn đã cài **Blender 3.6+** (tải miễn phí tại [blender.org](https://www.blender.org/download/)):

### Cách 1: Chạy 1-Click bằng `RUN_IN_BLENDER.bat` (Khuyên dùng)
1. Mở thư mục `blender-wish-store\`.
2. Nháy đúp chuột vào **`RUN_IN_BLENDER.bat`**.
3. Script tự tìm Blender trên máy, dựng toàn bộ 8 Collection, tự động đóng gói 41 file ảnh PBR (`BaseColor`, `Normal`, `ORM`) vào trong file (`Pack Resources`) và xuất ra:
   - `exports\WISH_Pastry_Store_3D.blend`
4. Nếu muốn **render tự động tất cả 6 góc Camera** (hoặc xuất pass **Clay / Wireframe** để nộp khóa luận) ra ảnh PNG sắc nét trong `renders\`, mở Command Prompt/PowerShell tại thư mục này và chạy:
   ```bat
   RUN_IN_BLENDER.bat --render
   blender --background --python scripts/build_wish_store_blender.py -- --mode clay --render
   blender --background --python scripts/build_wish_store_blender.py -- --mode wireframe --render
   blender --background --python scripts/build_wish_packaging_blender.py -- --render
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
| `01_Exterior_Facade` | Quảng trường lát đá vỉa hè + chữ `WISH` khảm đồng, hàng rào lan can trái, mặt tiền đá Travertine soi rãnh fluted kết hợp nan hồng `#DF428E`, bảng hiệu Bezier `WISH` & ngôi sao nổi 3D, mái hiên sóng vải gợn nếp 3D, cửa kính đôi mở hé tay nắm ngôi sao, 2 cây cảnh tán lá thật & bảng chữ A gỗ sồi | Mặt tiền dưới, mái hiên & cây cảnh giữ lại; bảng hiệu, gờ mái đứng & cổng phụ tầng trên ẩn |
| `02_Interior_Shell` | Sàn Terrazzo mài nẹp chỉ đồng, gạch men xanh Aqua nổi khối vát cạnh, tường thạch cao hồng phấn, bảng Menu sáng đèn, 3 tầng kệ nổi, cửa vòm bếp kính sọc hé mở | Hiển thị đầy đủ |
| `03_Counters_Display` | Quầy chữ L Terrazzo cong, tủ kính lạnh trưng bày 2 tầng (tầng trên nghiêng `18°` viền đồng) có dải LED ấm, 3 đèn thả sứ, đèn ray spotlight & quầy pha chế máy Espresso hồng/inox kiểu La Marzocco kèm máy xay hạt | Hiển thị đầy đủ |
| `04_Pastries_Cakes` | Điêu khắc chi tiết từng dòng bánh trên đế gốm có chân múi `lathe`: Melon Cheesecake Cat (`ø18cm` kèm cherry lõm cuống), Signature Banoffee (`ø20cm` tai bông kem sò xoắn & bản **Nơ Satin Mint**), Banoffee Tux Cat (`ø10cm`), Mewi Cheesecake (`ø12cm` kèm nến), các lát bánh cắt tầng, Cinnamon Roll cuộn xoắn ốc rưới glaze, 3 vị Tart vỏ xếp ly (`custard` nướng cháy mặt, `ube`, `socola`), Croissant 7 lớp phủ dâu, khay Wishes Cookie gấu & thẻ giá | Hiển thị đầy đủ |
| `05_Packaging_Gifts` | Hộp bánh Ngôi Nhà WISH (`Size L/M/S/XS`) có cửa sổ kính vòm, ruy băng nơ 3D & quai xách, hũ muỗng ngôi sao lòng sâu, kệ ruy băng, thẻ tích điểm Loyalty, máy POS, tách espresso có quai & lọ trang trí | Hiển thị đầy đủ |
| `06_Cafe_Seating_Decor` | Ghế băng nhung hồng chia 15 múi kèm gối tựa ngôi sao vàng, 2 bàn bistro Terrazzo-đồng, 4 ghế gỗ Oak đan mây Pháp, rèm sóng vải buộc nơ, biển kính mờ Neon `"Make a Wish. Take a Bite."` không viền đen, logo nổi Bezier `W★` & ngôi nhà, tranh chiến dịch | Hiển thị đầy đủ |
| `07_Lighting_Cameras` | Nắng mai xiên góc qua cửa kính, đèn Nishita sky, đèn rọi tủ bánh/khu cafe và 6 góc máy quay chuẩn studio (`VERTICAL` FOV) | Hiển thị đầy đủ |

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

## 6. Hệ Vật Liệu PBR (`BaseColor` + `Normal` + `ORM` + `Clearcoat` + `SSS`)

| Nhóm | Token / Tên Vật Liệu | Mã Màu Hex | Thuộc tính PBR nổi bật |
| :--- | :--- | :--- | :--- |
| Brand Focal | `WISH_Pink_Hot` / `Pink_Rose_Arch` | `#EB338D` / `#DF428E` | Sơn bóng Clearcoat (`Roughness 0.28–0.32`, `Coat 0.35–0.55`) cho logo nổi & nan gốm |
| Architectural Stone | `WISH_Limestone_Ivory` / `Venetian_Plaster` | `#F5EFE8` / `#EFE6DC` | Trát vữa đá vôi mài kèm `stucco_plaster_normal` & `ORM` (`Roughness 0.70–0.74`) |
| Pastel Wall | `WISH_Pink_Blush_Plaster` / `Stripes` | `#F2D2E1` / `#F9E6F0` | Tường limewash phấn & sọc lụa mờ (`Roughness 0.68–0.72`) |
| Sky Aqua Tiles | `WISH_Wall_Aqua_Tiles` / `Aqua_Ceramic` | `#88D6E4` | Gạch men vát cạnh có `normal` mạch vữa + `Coat 1.0` phản chiếu ánh nắng |
| Street & Floor | `WISH_Street_Paver` / `Terrazzo_Matte` | `#DED9D4` / `#EDE3D7` | Đá lát vỉa hè & đá mài Terrazzo hạt mịn (`normal` + `ORM` + chỉ đồng `B_metallic`) |
| Wood & Cane | `WISH_Oak_Timber` / `Woven_Cane` | `#B48458` / `#D4B080` | Thớ gỗ sồi mảnh & mây đan lục giác Pháp (`normal` + `ORM` chiều sâu lỗ đan) |
| Confectionery | `Pastry_Cake_*` / `Baked_Crust` / `Custard` | Đa sắc WISH | Skin kem bơ vẽ tay + `frosting_swirl_normal`, `Subsurface 0.32`, cherry & glaze `Coat 1.0` |
| Metal & Glass | `WISH_Champagne_Brass` / `Polished_Chrome` / `Clear_Glass` | `#DBB356` / `#DDE3E9` | Kim loại (`Metallic 0.94–0.96`) & Kính siêu trong (`Alpha 0.035–0.045`, không sương mờ) |
| Neon & LED | `WISH_Sign_Neon_Decal` / `Warm_LED` | `#FF2E9B` / `#FFE2B3` | Chữ Neon hồng phát sáng trên kính acrylic trong (`doubleSided=False`, `Emission 1.35–4.8`) |
