# HỒ SƠ CHỨNG CỨ KHÓA LUẬN TỐT NGHIỆP (V4 CAPSTONE PATH-TRACED & EDITORIAL EDITION)

> **Dự án:** WISH Pastry — *Make a Wish. Take a Bite.* (`GFA26GD60`)  
> **Địa chỉ cửa hàng concept:** Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh • `https://wishesvn.store`  
> **Phạm vi bàn giao V4:** Nâng cấp toàn diện đạt chuẩn 10/10 Đồ án Tốt nghiệp ngành Digital Art & Design — kết xuất **RTX 3050 Hardware Path Tracing (`three-gpu-pathtracer` + AgX Tone Mapping + khúc xạ kính KHR)** cho Cửa hàng & Bao bì 3D, đồng bộ 100% bảng màu chuẩn **Slide 15** (`#FFFFFF`, `#00E5FF`, `#FF2E9B`, `#FE82DE`, `#CEFF05`, `#FFF96D`, `#1E1B18`), tái thiết kế trọn bộ **6 Bao bì (`.png` + bản in 300 DPI + `.psd`)** và **3 Master KV + 6 Social Post (`.png` + `.psd`)** theo bố cục Thụy Sĩ tinh giản, không khung bo tròn mẫu AI.

---

## 1. Bảng Đối Chiếu Khắc Phục Theo Yêu Cầu Hội Đồng

| Hạng mục bị phản biện / thiếu | Vấn đề trước đây | Giải pháp nâng cấp V4 đã thực hiện | Tệp chứng cứ & nguồn |
| :--- | :--- | :--- | :--- |
| **1. Bao bì (`"Bao bì — Cút hết"` & bản dựng V3)** | Bản cũ có họa tiết sai tông; bản V3 từng dùng nền beige `#FAF5F0`, khung bo tròn thẻ `01/02/03` kiểu mẫu AI và hình vector giả 3D | Tái thiết kế bố cục Thụy Sĩ nền trắng `#FFFFFF` đồng bộ **Slide 15 (`#FF2E9B`, `#00E5FF`, `#FE82DE`, `#FFF96D`)**, loại bỏ hoàn toàn thẻ bo tròn `01/02/03`, tích hợp ảnh chụp **Studio Path-Traced 3D RTX 3050** lên bảng trình bày và giữ sạch bản in kỹ thuật 300 DPI (`sheets/*.png`), đồng bộ `?v=40` lên route `/packaging/` | `public/assets/packaging/*.png`<br>`capstone-submission/packaging/`<br>`blender-wish-store/renders_pkg_v4/`<br>`src/data/wishesData.ts` |
| **2. Chưa có file làm việc Photoshop (`.psd`)** | Team cần file `.psd` tách layer để chỉnh sửa trực tiếp | Engine nhị phân Python `psd_writer.py` xuất **15 file `.psd` chuẩn v1 RGBA** có đầy đủ **Layer Groups gốc** (`lsct`), tên Unicode, nén RLE + kiểm định `validate_psd()` 100% (`19–22` layer cho Bao bì, `6` group cho KV/Social) | `capstone-submission/scripts/psd_writer.py`<br>`capstone-submission/packaging/psd/*.psd`<br>`capstone-submission/kv_and_social/psd/*.psd` |
| **3. Mô hình 3D Cửa hàng & Bánh (`"độ blender = 0" / "nhựa"`)** | Rasterizer cũ tạo bóng đổ cứng, kính phẳng và cảm giác nhựa; V3 bị nhiễu hạt ở vòm studio | Chuyển sang **RTX 3050 Hardware Multi-Bounce Path Tracing (`AgX` Tone Mapping, `4` bounces GI, `10` bounces kính truyền qua)** kết hợp lọc khử đốm song phương giữ nét typo; hoàn thiện `5,567` chi tiết cửa hàng (`24.34 MB` `.glb`), `522` node bao bì (`8.90 MB` `.glb`) & `4` map UV `1024×1024` bao bì | `blender-wish-store/scripts/`<br>`blender-wish-store/exports/*.glb`<br>`blender-wish-store/exports/WISH_Pastry_Store_3D.obj` |
| **4. Bằng chứng nộp Khóa luận (`Clay / Wireframe / Shader`)** | Thiếu dẫn chứng quy trình & bảng tổng hợp bị lỗi thẻ AI beige | Xuất đầy đủ **10 ảnh Beauty Path-Traced + 5 ảnh Studio Solo Bao bì (`hero_*.png`)**, **4 ảnh Clay Ambient Occlusion**, **3 ảnh Wireframe Topology** và **4 Bảng chứng cứ V4 nền trắng Thụy Sĩ (`proof_01..04`)** | `blender-wish-store/renders/`<br>`blender-wish-store/renders_pkg_v4/`<br>`blender-wish-store/thesis_evidence/` |
| **5. Thiếu Key Visual & Social Post (`"chưa có gì cả"`)** | Slide KV bỏ trống (`8 shots`), bản nháp đầu còn khung vàng đồng & nền be | Thiết kế mới **3 Master Key Visual** (`16:9` Billboard, `4:5` POSM Standee + QR, `1:1` Flagship Cake) + **6 Social Post** hoàn chỉnh trên nền giấy `#FFFFFF` & bảng màu Slide 15, tích hợp ảnh Campaign thật, **3D Storefront Path-Traced V4** (`01`, `03`) & **3D Packaging Studio V4** (`09`, `hero_*`), xuất PNG 300 DPI + `.psd` tách layer | `capstone-submission/kv_and_social/`<br>`capstone-submission/kv_and_social/psd/` |

---

## 2. Danh Mục Chi Tiết Tệp Bàn Giao Cho Team & Hội Đồng

### A. Bộ Master Key Visual & Social Media (`capstone-submission/kv_and_social/`)
Mỗi thiết kế đi kèm file PNG 300 DPI **và** file `.psd` tách rõ 6 Layer Group (`Background`, `Photography`, `Frames_Ornament`, `Brand_Logo`, `Typography`, `Badges`):
1. `KV_01_Hero_Billboard_16x9.png` / `.psd` (`2560×1440`, `10` layers / `6` groups) — Keynote Campaign Billboard (`W0565`, `W0301`) + QR `wishesvn.store`.
2. `KV_02_POSM_Standee_4x5.png` / `.psd` (`1600×2000`, `8` layers / `6` groups) — Campaign Hero Standee (`W0697` / `W0565`) & QR `wishesvn.store`.
3. `KV_03_Flagship_Square_1x1.png` / `.psd` (`2048×2048`, `9` layers / `6` groups) — Song tấu Celebration Cakes (`Melon Cheesecake` & `Signature Banoffee`).
4. `SOCIAL_01_Brand_Manifesto_4x5.png` / `.psd` (`1080×1350`, `7` layers / `6` groups) — Thông điệp *"Don't wait for a special occasion. Make every Tuesday a Wish."* (`W0581`, `W0759`).
5. `SOCIAL_02_CatCake_Menu_4x5.png` / `.psd` (`1080×1350`, `9` layers / `6` groups) — Menu 4 dòng bánh mèo (`450k / 400k / 280k / 300k`).
6. `SOCIAL_03_Couture_Packaging_Unboxing_4x5.png` / `.psd` (`1080×1350`, `9` layers / `6` groups) — Trọn bộ **Bao bì 3D Path-Traced V4** (`09_packaging_lineup_studio`, `hero_size_l`, `hero_size_m`, `hero_size_s_xs`).
7. `SOCIAL_04_WishClub_Loyalty_1x1.png` / `.psd` (`1200×1200`, `6` layers / `6` groups) — Chính sách `10.000đ = 1 Point` • Hạng `Ode to Wish` & `Wish-Chu` chuẩn `Website.docx`.
8. `SOCIAL_05_GoVap_Boutique_Invite_4x5.png` / `.psd` (`1080×1350`, `7` layers / `6` groups) — Gọi mời ghé tiệm Phan Huy Ích, Gò Vấp với ảnh kết xuất **RTX 3050 3D Storefront V4** (`01`, `03`).
9. `SOCIAL_06_Story_DailyBakes_9x16.png` / `.psd` (`1080×1920`, `9` layers / `6` groups) — Instagram Story bánh nướng sáng (`Cinnamon Roll 55k`, `Signature Tart 45k`, `Wishes Cookie 120k`).

### B. Bộ Bao Bì V4 (`capstone-submission/packaging/` & `public/assets/packaging/`)
- **6 Presentation Boards (`2400×1350` @ 300 DPI):** `packaging-size-l.png`, `packaging-size-m.png`, `packaging-size-s-xs.png`, `cip-folder.png`, `cip-envelope.png`, `gift-star-spoon.png` (kết hợp ảnh 3D Path-Traced RTX 3050 `renders_pkg_v4/hero_*.png`).
- **6 File `.psd` Dieline & Mockup Tách Layer (`19–22` layers/file):** `WISH_Pkg_01_SizeL_HouseBox.psd` .. `WISH_Pkg_06_Gift_StarSpoon.psd`.
- **6 Standalone Print Sheets (`sheets/`):** Bản trải phẳng sạch chuẩn in 300 DPI (`2384×988`), không dính khung 3D mockup hay lề cắt mất thước.
- **4 Texture UV đồng bộ lên mô hình 3D (`blender-wish-store/textures/`):** `box_house_pink_tex.png`, `box_house_blue_tex.png`, `packaging_couture_m_tex.png`, `packaging_bag_xs_tex.png`.

### C. Bộ Mô Hình & Bằng Chứng 3D Blender / RTX 3050 (`blender-wish-store/`)
- **`exports/WISH_Pastry_Store_3D.glb`** (`24.34 MB` | `5,567` items, `42` texture PNGs, `6` cameras).
- **`exports/WISH_Pastry_Store_Cutaway.glb`** (`23.30 MB` | `5,369` items).
- **`exports/WISH_Pastry_Store_3D.obj` + `.mtl`** (`67.90 MB` | `550,094` tris).
- **`exports/WISH_Packaging_Lineup_3D.glb`** (`8.90 MB` | `522` nodes, `10` cameras — toàn bộ hệ bao bì 3D, thìa ngôi sao, folder, bao thư & thẻ VIP).
- **`renders/01..10_*.png` & `renders_pkg_v4/hero_*.png`**: 10 ảnh kiến trúc/nội thất/showcase + 5 ảnh cận studio bao bì kết xuất bằng **RTX 3050 Hardware Path Tracing + AgX Tone Mapping**.
- **`thesis_evidence/clay/clay_01..04.png` & `wireframe/wire_01..03.png`**: Ảnh render đất sét AO & lưới đa giác chứng minh kỹ thuật dựng hình sạch sẽ.
- **`thesis_evidence/proof_sheets/proof_01..04_*.png`**: 4 bảng phân tích tổng hợp V4 nền trắng Thụy Sĩ (`PBR Shaders`, `Packaging 2D->3D`, `Clay->Wire->Beauty Topology`, `KV & Social Showcase`).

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
