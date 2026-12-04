# HỒ SƠ CHỨNG CỨ KHÓA LUẬN TỐT NGHIỆP (V3 CAPSTONE RESCUE PACK)

> **Dự án:** WISH Pastry — *Make a Wish. Take a Bite.* (`GFA26GD60`)  
> **Địa chỉ cửa hàng concept:** Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh • `https://wishesvn.store`  
> **Phạm vi bàn giao V3:** Khắc phục toàn bộ góp ý của Hội đồng phản biện & teammate Quítly — Tái thiết kế 100% Hệ thống Bao bì (2D + `.psd` + 3D), Nâng cấp Cửa hàng & Bánh 3D Blender chuẩn Mastercraft + Bằng chứng Clay/Wireframe/PBR, và hoàn thiện trọn bộ **Master Key Visual (KV) + 6 Social Media Posts (`.png` + `.psd` nhiều layer)**.

---

## 1. Bảng Đối Chiếu Khắc Phục Theo Yêu Cầu Hội Đồng

| Hạng mục bị phản biện / thiếu | Vấn đề trước đây | Giải pháp nâng cấp V3 đã thực hiện | Tệp chứng cứ & nguồn |
| :--- | :--- | :--- | :--- |
| **1. Bao bì (`"Bao bì — Cút hết"`)** | Màu `#00E5FF` / `#CEFF05` / `#FF2E9B` chói gắt, họa tiết trái tim có cánh & khóa nhạc rời rạc, chữ ngược/nhòe, lỗi chính tả *"Best enjoyed with 5 days"* | Tái thiết kế đồng bộ **Haute Pâtisserie Sweetcore Maison**: Porcelain Ivory (`#FAF5F0`), Blush Pearl (`#FFE5F3`), Whisper Aqua (`#D9F6FC`), ép nhũ vàng Champagne Brass (`#C8A048`), sửa chuẩn *"Handcrafted Fresh Daily • Best Enjoyed Within 48 Hours"*, dieline có đường cắt/cấn/gấp/thước đo + cập nhật trực tiếp lên trang `/packaging/` | `public/assets/packaging/*.png`<br>`capstone-submission/packaging/`<br>`src/data/wishesData.ts` |
| **2. Chưa có file làm việc Photoshop (`.psd`)** | Người dùng chưa cài Photoshop trên máy; team cần file `.psd` tách layer để chỉnh sửa trực tiếp | Viết engine nhị phân Python `psd_writer.py` xuất **15 file `.psd` chuẩn v1 RGBA** có đầy đủ **Layer Groups gốc** (`lsct`), tên Unicode, nén RLE + kèm script ExtendScript `.jsx` | `capstone-submission/scripts/psd_writer.py`<br>`capstone-submission/packaging/psd/*.psd`<br>`capstone-submission/kv_and_social/psd/*.psd` |
| **3. Mô hình 3D Cửa hàng & Bánh (`"độ blender = 0"`)** | V2.2 bị đánh giá thiếu độ tinh xảo: ghế mây thẳng đơ, vách nỉ phẳng, mặt tiền nan sọc nhựa, bánh ít khối nổi 3D, chưa có trạm đóng gói 3D riêng | Nâng cấp lên **5,481 đối tượng / 79 vật liệu PBR / 42 map texture**: mặt tiền hộp đèn `WISH` đúc 3D, vòm cửa kính nan sắt cong, bồn hoa tán lá đa cành, bảng thực đơn kính khung đồng, ghế gỗ uốn cong *bentwood* + bọc mây, ghế băng chần nút *diamond tufted*, bánh mèo nhiều búi kem sò *rosette* + mắt sao 4 cánh + ngôi sao fondant nổi + nơ lụa + ren giấy *doily*, và scene riêng `WISH_Packaging_Lineup_3D.glb` | `blender-wish-store/scripts/`<br>`blender-wish-store/exports/*.glb`<br>`blender-wish-store/exports/WISH_Pastry_Store_3D.obj` |
| **4. Bằng chứng nộp Khóa luận (`Clay / Wireframe / Shader`)** | Chỉ có ảnh beauty, thiếu dẫn chứng quá trình dựng lưới, chất liệu và cấu trúc hộp | Xuất đầy đủ **10 ảnh Beauty (1920×1280 SSAA 2×)**, **4 ảnh Clay Ambient Occlusion**, **3 ảnh Wireframe Topology** và **4 Bảng chứng cứ tổng hợp A3 (`proof_01..04`)** + hỗ trợ render `--mode beauty|clay|wireframe` ngay trong Blender | `blender-wish-store/renders/`<br>`blender-wish-store/thesis_evidence/clay/`<br>`blender-wish-store/thesis_evidence/wireframe/`<br>`blender-wish-store/thesis_evidence/proof_sheets/` |
| **5. Thiếu Key Visual & Social Post (`"chưa có gì cả"`)** | Slide KV bỏ trống (`8 shots`), chưa có bài đăng Facebook/Instagram | Thiết kế mới **3 Master Key Visual** (`16:9` Billboard, `4:5` POSM Standee có mã QR, `1:1` Flagship Cake) + **6 Social Post** hoàn chỉnh (đã lồng ghép trực tiếp ảnh 3D Cửa hàng V3 & Bao bì V3 mới nhất, giá khớp `Website.docx`), xuất cả PNG 300 DPI & `.psd` tách layer | `capstone-submission/kv_and_social/`<br>`capstone-submission/kv_and_social/psd/` |

---

## 2. Danh Mục Chi Tiết Tệp Bàn Giao Cho Team & Hội Đồng

### A. Bộ Master Key Visual & Social Media (`capstone-submission/kv_and_social/`)
Mỗi thiết kế đi kèm file PNG hoàn thiện **và** file `.psd` tách rõ 6 Layer Group (`Background`, `Photography`, `Frames_Ornament`, `Brand_Logo`, `Typography`, `Badges`):
1. `KV_01_Hero_Billboard_16x9.png` / `.psd` (`2560×1440`, 25 layers) — Keynote Campaign Billboard (`W0653`, `W0404`, `W0273`).
2. `KV_02_POSM_Standee_4x5.png` / `.psd` (`1600×2000`, 25 layers) — LookBook Standee (`W0741`), Tasting Notes & QR `wishesvn.store`.
3. `KV_03_Flagship_Square_1x1.png` / `.psd` (`2048×2048`, 23 layers) — Song tấu Celebration Cakes (`Melon Cheesecake` & `Signature Banoffee`).
4. `SOCIAL_01_Brand_Manifesto_4x5.png` / `.psd` (`1080×1350`, 20 layers) — Thông điệp *"Don't wait for a special occasion. Make every Tuesday a Wish."*
5. `SOCIAL_02_CatCake_Menu_4x5.png` / `.psd` (`1080×1350`, 24 layers) — Menu 4 dòng bánh mèo (`450k / 400k / 280k / 300k`).
6. `SOCIAL_03_Couture_Packaging_Unboxing_4x5.png` / `.psd` (`1080×1350`, 23 layers) — Trọn bộ Bao bì V3 & Thìa Ngôi Sao.
7. `SOCIAL_04_WishClub_Loyalty_1x1.png` / `.psd` (`1200×1200`, 20 layers) — Chính sách `10.000đ = 1 Point` • Hạng `Ode to Wish` & `Wish-Chu` chuẩn `Website.docx`.
8. `SOCIAL_05_GoVap_Boutique_Invite_4x5.png` / `.psd` (`1080×1350`, 20 layers) — Gọi mời ghé tiệm Phan Huy Ích, Gò Vấp với ảnh render **3D Storefront V3**.
9. `SOCIAL_06_Story_DailyBakes_9x16.png` / `.psd` (`1080×1920`, 23 layers) — Instagram Story bánh nướng sáng (`Cinnamon Roll 55k`, `Tart 45k`, `Cookie 120k`).

### B. Bộ Bao Bì Couture V3 (`capstone-submission/packaging/` & `public/assets/packaging/`)
- **6 Presentation Boards (`2400×1350`):** `packaging-size-l.png`, `packaging-size-m.png`, `packaging-size-s-xs.png`, `cip-folder.png`, `cip-envelope.png`, `gift-star-spoon.png`.
- **6 File `.psd` Dieline & Mockup Tách Layer (`19–22` layers/file):** `WISH_Pkg_01_SizeL_HouseBox.psd` .. `WISH_Pkg_06_Gift_StarSpoon.psd`.
- **6 Standalone Print Sheets (`sheets/`):** Bản trải phẳng sạch chuẩn in 300 DPI.
- **4 Texture UV đồng bộ lên mô hình 3D (`blender-wish-store/textures/`):** `box_house_pink_tex.png`, `box_house_blue_tex.png`, `packaging_couture_m_tex.png`, `packaging_bag_xs_tex.png`.

### C. Bộ Mô Hình & Bằng Chứng 3D Blender (`blender-wish-store/`)
- **`exports/WISH_Pastry_Store_3D.glb`** (`24.56 MB` | `5,481` items, `1,446` unique geometries, `79` PBR materials, `42` texture PNGs, `6` cameras).
- **`exports/WISH_Pastry_Store_Cutaway.glb`** (`23.47 MB` | `5,283` items).
- **`exports/WISH_Pastry_Store_3D.obj` + `.mtl`** (`68.01 MB` | `486,318` verts, `552,034` tris).
- **`exports/WISH_Packaging_Lineup_3D.glb`** (`9.83 MiB` | `511` nodes, `42` materials, `21` textures, `5` cameras — 6 trạm trưng bày trọn bộ bao bì 3D + bánh kem & thìa ngôi sao).
- **`renders/01..10_*.png`**: 10 ảnh Beauty PBR (`1920×1280` SSAA 2×).
- **`thesis_evidence/clay/clay_01..04.png` & `wireframe/wire_01..03.png`**: Ảnh render đất sét AO & lưới đa giác chứng minh kỹ thuật dựng hình sạch sẽ.
- **`thesis_evidence/proof_sheets/proof_01..04_*.png`**: 4 bảng phân tích tổng hợp (`PBR Shaders`, `2D-to-3D Packaging`, `Clay->Wire->Beauty Topology`, `KV & Social Showcase`).

---

## 3. Hướng Dẫn Mở File Nguồn Cho Teammate (Photoshop & Blender)

### Mở & Chỉnh Sửa File Thiết Kế Trong Adobe Photoshop
1. Vào thư mục `capstone-submission/packaging/psd/` hoặc `capstone-submission/kv_and_social/psd/` và mở trực tiếp bất kỳ tệp `.psd` nào trong **Adobe Photoshop**. Toàn bộ Layer Group (`Background`, `Photography`, `Dieline_Exterior`, `Foil_and_Brand_Marks`, `Typography`, `Badges`...) đều giữ nguyên cấu trúc ẩn/hiện độc lập.
2. Nếu muốn Photoshop tự động dựng lại lưới guide, đường bleed hoặc chạy lại bố cục từ ảnh gốc: mở Photoshop -> `File > Scripts > Browse...` -> chọn `Build_Packaging_In_Photoshop.jsx` hoặc `Build_KV_Social_In_Photoshop.jsx`.

### Chạy & Render Bằng Chứng Ngay Trong Blender (Khi Đã Cài Blender 3.6 / 4.2+)
```bat
REM Dựng file .blend cửa hàng hoàn chỉnh + Compositor Cycles Glare + Modifiers Bevel/Subsurf
cd blender-wish-store
blender --background --python scripts/build_wish_store_blender.py -- --mode beauty --render
blender --background --python scripts/build_wish_store_blender.py -- --mode clay --render
blender --background --python scripts/build_wish_store_blender.py -- --mode wireframe --render

REM Dựng & render riêng studio 6 trạm Bao bì 3D
blender --background --python scripts/build_wish_packaging_blender.py -- --render
```
