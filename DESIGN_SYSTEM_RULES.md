# WISHES DESIGN SYSTEM RULES & SPECIFICATIONS
> **Haute Pâtisserie & 3D Digital Twin Ecosystem**
> **Tác giả:** Dương Thị Thảo Quyên
> **Đồ Án Tốt Nghiệp Thiết Kế Mỹ Thuật Số • FPT University Fall 2026 • Khóa GFA26GD60**
> **Production Live URL:** `https://wishesvn.store` (VPS: `161.118.196.170`)

---

## 1. TRIẾT LÝ THIẾT KẾ & BẢN SẮC THƯƠNG HIỆU (BRAND DNA)
Wishes là thương hiệu tiệm bánh ngọt nghệ thuật cao cấp kết hợp nền tảng kỹ thuật số 3D tiên tiến (Digital Twin). Thiết kế kết hợp giữa hai trường phái:
- **Haute Pâtisserie Pháp Cổ Điển:** Tinh tế, chuẩn xác, tôn vinh nghệ thuật Lambeth piping, tráng gương chocolate Valrhona và bơ tươi Échiré.
- **Y2K Sweetcore & Harajuku Kawaii:** Hiện đại, ngọt ngào, phá cách với các hình thái bánh điêu khắc độc bản (Mèo ngầu sao cam, Cún con tai cụp, Trái tim wonky bất đối xứng).

---

## 2. HỆ THỐNG MÀU SẮC (COLOR FOUNDATION TOKENS)

### 2.1. Màu Cốt Lõi (Core Brand Colors — Slide 25-26 & Figma Edu gGeC9mV7QGEvSgRrwEAzpm)
| Token Name | Hex Code | Pantone Match | Ứng Dụng & Ý Nghĩa Thị Giác |
| :--- | :--- | :--- | :--- |
| `wishes-magenta` | `#ED3995` | **Pantone Rhodamine Red C** | Màu nhận diện chủ đạo, nút bấm candy gradient, huy hiệu tương tác |
| `wishes-sky` | `#5ECAE7` | **Pantone 298 C** | Màu nhấn Y2K Sweetcore, viền thứ cấp, hào quang phủ sáng 3D |
| `wishes-cream` | `#FFF9F5` | **Pantone 7506 CP** | Màu nền canvas tổng thể, tạo cảm giác ấm áp của bột bánh nướng |
| `wishes-brown` | `#544013` | **Pantone 4625 C** | Màu văn bản chính, đường viền thanh lịch, tương phản chuẩn WCAG AAA |
| `wishes-yellow` | `#FAF076` | **Pantone 100 C** | Màu nhấn ánh sáng nến ước nguyện, ngôi sao Sweetcore hoàng kim |
| `wishes-mint` | `#75C7A1` | **Pantone 345 C** | Điểm nhấn thảo mộc tươi mát, tem nhãn sinh thái |

### 2.2. Bảng Màu Bề Mặt & Hoàn Thiện (Frosting & Finish Palette)
- **Rustic Buttercream:** `#FFF8E7` (Kem bơ mộc, phản quang dịu nhẹ, roughness 0.38)
- **Mirror Glaze Guanaja:** `#2C1810` (Tráng gương chocolate 70%, roughness 0.05, clearcoat 1.0)
- **Velvet Spray Fraise:** `#FFB6C1` (Phun nhung mịn như phấn, roughness 0.65)
- **Matcha Kyoto:** `#C8E6C9` (Trà xanh Uji, dịu mát, roughness 0.40)
- **Sunset Bellini:** `#FFCCBC` (Ombre cam đào hoàng hôn)
- **Rococo Blue:** `#BBDEFB` (Xanh pastel Marie Antoinette)

---

## 3. HỆ THỐNG KIỂU CHỮ (TYPOGRAPHY SYSTEM)

### 3.1. Phân Cấp Font (Font Families)
1. **Display & Brand Monogram:** `Playfair Display Swash` / `Playfair Display` (Serif thanh lịch, đường nét lượn sóng mang đậm phong cách tạp chí thời trang ẩm thực Pháp).
2. **UI & Navigation:** `Plus Jakarta Sans` / `Inter` (Sans-serif hình học hiện đại, độ nét cao trên màn hình Retina, kerning tối ưu).
3. **Blueprint & Thông Số Kỹ Thuật:** `Monospace` (`Fira Code`, `SF Mono` cho kích thước mm, nhiệt độ nướng, mã Pantone, hóa đơn itemized bill).

### 3.2. Tỉ Lệ Phông Chữ (Type Scale)
- **Hero Title:** `clamp(2.5rem, 5vw, 4.25rem)` • Line height 1.1 • Weight 700
- **Section Heading:** `1.75rem (28px)` • Line height 1.25 • Weight 700
- **Card Title / Preset Name:** `1.125rem (18px)` • Line height 1.3 • Weight 600
- **Body Text:** `0.875rem (14px)` • Line height 1.5 • Weight 400
- **Technical Caption / Badges:** `0.6875rem (11px)` • Uppercase • Tracking 0.08em

---

## 4. QUY CHUẨN MÔ HÌNH HÓA 3D & CHẤT LIỆU (THREE.JS / WEBGL PBR)

### 4.1. Thông Số Vật Liệu Vật Lý (MeshPhysicalMaterial)
- **Kem Bơ Bánh:**
  - `roughness: 0.35 - 0.42`
  - `clearcoat: 0.20 - 0.30`
  - `transmission: 0.04 - 0.06` (Mô phỏng độ trong mờ xuyên thấu của chất béo bơ tự nhiên)
  - `bumpScale: 0.003` (Vân micro-crumb tự nhiên)
- **Quả Cherry Tươi Đọng Sương:**
  - `color: #B8001F`
  - `roughness: 0.04`
  - `clearcoat: 1.0`
  - `clearcoatRoughness: 0.02`
  - `ior: 1.48`
  - Cuống cherry: Chiều dài cong tham số với nốt sẹo thắt, màu nâu gỗ tự nhiên `#5D4037`.
- **Hạt Cốm Đường & Ngọc Trai:**
  - `roughness: 0.15`
  - `metalness: 0.1`
  - `clearcoat: 0.8`

### 4.2. Thiết Lập Ánh Sáng Studio 3 Điểm (3-Point Studio Lighting)
- **Key Light:** DirectionalLight `[4, 7, 5]`, intensity 1.65, màu vàng ấm `#FFF5EA`, bật đổ bóng `castShadow` với `mapSize: [1024, 1024]`.
- **Fill Light:** PointLight `[-4, 3, 4]`, intensity 0.75, màu hồng phấn mềm `#FFE5EC`.
- **Rim / Back Light:** PointLight `[-3, 3, -4]`, intensity 1.4, màu xanh pastel `#A0C4FF` tạo đường viền sáng nổi bật vật thể khỏi phông nền.
- **Ambient Light:** Intensity 0.45, màu kem `#FFF8F0`.

### 4.3. Tối Ưu Hóa Hiệu Năng 60 FPS
- Khống chế DPR: `dpr={typeof window !== "undefined" ? Math.min(window.devicePixelRatio, 1.5) : 1}` để triệt tiêu hiện tượng lag trên màn hình 3x/4x Super Retina mà vẫn giữ được độ sắc nét.
- Kỹ thuật InView Lazy Render: Khi người dùng cuộn khỏi khu vực Canvas 3D, thiết lập `frameloop="never"` giúp giải phóng 100% tài nguyên GPU cho các thao tác lướt trang.

---

## 5. BỘ QUY CHUẨN XUẤT ẢNH INSTAGRAM STORY 9:16 (STORY CARD PIPELINE)
- **Kích Thước Xuất Chuẩn:** `1080px × 1920px` (Tỉ lệ vàng 9:16 cho Instagram Stories, Facebook Reels, Zalo Diary).
- **Cấu Trúc Bố Cục Thẻ:**
  1. **Khung Viền Kép Hoàng Gia:** Viền đôi màu chocolate `#544013` và chỉ vàng ánh kim, góc điểm xuyết hoa sao Sweetcore ★.
  2. **Tiêu Đề Thương Hiệu:** `Wishes Boutique` font Playfair swash, khẩu hiệu `Haute Pâtisserie • 3D Digital Twin`.
  3. **Tâm Điểm Mô Hình 3D:** Khung ảnh 3D thật được chụp trực tiếp từ engine WebGL ở 3 góc (Isometric 3D phối cảnh, Top-down bản vẽ mặt trên, Front trực diện), đặt trên đệm hào quang mờ.
  4. **Thông Số Bánh & Chip Pantone:** Tên bánh, đường kính cm, bảng mã màu Pantone và hệ màu RGB/HEX.
  5. **Thành Phần Cốt Bánh:** Sponge, Gelee, Mousse, Piping rõ ràng từng lớp.
  6. **Lời Chúc & Đề Tặng:** Chữ viết tay mềm mại `Thân tặng [Tên Khách Hàng]` cùng thông điệp ước nguyện.
  7. **Dấu Ấn Nghệ Thuật & Bản Quyền:**
     - Chứng thực: `100% ARTISANAL DIGITAL CONFECTIONERY`.
     - Tác giả: **DƯƠNG THỊ THẢO QUYÊN** (FPT FALL 2026).
- **Công Nghệ Kết Xuất:** Sử dụng Off-Screen HTML5 Canvas render vector + bitmap ở độ phân giải gốc 1080×1920, xuất trực tiếp thành file PNG chất lượng cao và hỗ trợ sao chép 1 chạm vào Clipboard.

---

## 6. THƯ VIỆN ĐỀ CƯƠNG 42 MẪU BÁNH (CURATED LOOKBOOK STANDARDS)
Hệ thống quản lý 42 mẫu đề cương được phân bố thành 2 nhóm danh mục:
1. **Celebration Cakes (25 mẫu):** Tròn cổ điển, Trái tim wonky, Chữ nhật Baroque, 2 tầng hoàng gia, Mèo Y2K, Cún tai cụp, Thỏ Harajuku, Gấu Bento Hàn Quốc.
2. **Daily Baked Goods (17 mẫu):** Croissant ngàn lớp bơ Échiré, Croissant thắt nơ dâu, Quế cuộn men kem phô mai, Tart trứng custard Lisboa brûlée, Bánh quy Sablé bơ nâu chú gấu, Giant Dark Chocolate Chunk.

Mỗi mẫu đề cương phải đáp ứng đầy đủ:
- Tên và phân loại slide đề xuất tương ứng.
- Giá tiền niêm yết chuẩn VND.
- Cấu trúc 4 tầng vị giác (Sponge, Gelee, Mousse, Finish).
- Topping & phụ kiện điêu khắc cụ thể.
- Lời bình giám tuyển mỹ thuật (Curator Critique) phân tích cấu trúc hình học và cảm quan thẩm mỹ.

## 7. HỒ SƠ ĐỐI CHIẾU FIGMA EDU & MINH CHỨNG THIẾT KẾ ĐỒ ÁN (GRADUATION DESIGN EVIDENCE)

> **Dành cho Hội đồng Chấm Đồ Án Tốt Nghiệp Thiết Kế Mỹ Thuật Số (Digital Art & Design — FPT University)**

### 7.1. Định Danh & Liên Kết Hồ Sơ Figma Chính Thức
- **Figma Design File URL:** [https://www.figma.com/design/gGeC9mV7QGEvSgRrwEAzpm](https://www.figma.com/design/gGeC9mV7QGEvSgRrwEAzpm)
- **Figma File Key:** `gGeC9mV7QGEvSgRrwEAzpm`
- **Tài khoản thiết kế:** Dương Thị Thảo Quyên (`QUYENDTT` • Đồ án `GFA26GD60`)
- **Gói bản quyền giáo dục:** Figma for Education (Figma Edu Professional)

### 7.2. Bảng Đối Chiếu 1:1 Design Tokens (Figma Variables ↔ Code Tokens)
| Token Figma | Mã Hex | Tailwind Class | CSS Variable | Công Năng Trong Dự Án |
| :--- | :--- | :--- | :--- | :--- |
| `Brand/Primary` | `#ED3995` | `bg-wishes-magenta` / `text-wishes-magenta` | `--magenta` | Nhận diện cốt lõi, nút bấm candy gradient, đường dẫn chính |
| `Brand/Secondary` | `#5ECAE7` | `bg-wishes-sky` / `text-wishes-sky` | `--sky` | Màu nhấn Y2K Sweetcore, nơ lụa, hào quang sáng 3D |
| `Surface/Canvas` | `#FFF9F5` | `bg-wishes-cream` | `--cream` | Nền canvas tổng thể mang sắc vị bơ Échiré ấm cúng |
| `Typography/Text` | `#544013` | `text-wishes-brown` / `border-wishes-brown` | `--brown` | Văn bản chính, đường viền thanh lịch, tương phản chuẩn WCAG AAA |
| `Accent/Yellow` | `#FAF076` | `bg-wishes-yellow` / `text-wishes-yellow` | `--yellow` | Ngôi sao Sweetcore 5 cánh, ngọn lửa nến sinh nhật |
| `Accent/Mint` | `#75C7A1` | `bg-wishes-mint` / `text-wishes-mint` | `--mint` | Điểm xuyết thảo mộc tươi mới, tem dán tự nhiên |

### 7.3. Phân Cấp Kiến Trúc Atomic Design (Figma Components ↔ Code Hierarchy)
1. **Atoms (Nguyên Tử):**
   - **Màu sắc:** Bảng 6 biến màu thương hiệu đồng bộ giữa Figma Styles và Tailwind Config.
   - **Kiểu chữ:** Cấu trúc 3 font (`Playfair Display Swash` - Display; `Fredoka`/`Comfortaa` - Slogan; `Plus Jakarta Sans` - Body).
   - **Hệ Icon Bản Quyền:** Loại bỏ hoàn toàn ký tự rác `✦` và Lucide generic `Sparkles`, thay thế bằng **Ngôi Sao Sweetcore 5 Cánh (★)** từ Slide 25–26, quả cherry ruby bóng bẩy, nơ lụa thủ công và các icon bánh artisanal (`Cake`, `Package`, `Star`).
2. **Molecules (Phân Tử):**
   - **Top Ticker Marquee:** Dải băng chạy chữ tiệm bánh Pop-up phân cách bằng hoa sao Sweetcore ★.
   - **Feature Badges:** Huy hiệu thẩm mỹ Lambeth piping với viền kem kép bo tròn.
   - **Smart Piping Controls:** Bút vẽ kem 3D với thuật toán làm mượt Chaikin và tem bắt kem 1-chạm.
3. **Organisms (Sinh Thể):**
   - **Hero Stage:** Chiếc bánh Signature Wonky bồng bềnh lơ lửng kèm 6 loại bánh thật xoay parallax 3D.
   - **Brand Story (Acts 01–03):** Vũ điệu tầng bánh giải mã 4 lớp ruột và Hộp Ngôi Nhà tương tác 3D.
   - **Artisan Menu:** Danh mục 8 dòng sản phẩm với giá bán, thành phần và liên kết mở phòng 3D.
   - **3D Cake Lab & 3D Packaging:** Hai trung tâm kỹ thuật số tương tác WebGL 60 FPS độc bản.
4. **Templates & Pages:**
   - Single Page Application kết hợp Dynamic 3D Routes được xây dựng chuẩn mực trên Next.js 14 App Router.

---

*Hết tài liệu thiết kế. Mọi cập nhật tuân thủ tuyệt đối cấu trúc Design Tokens và quy chuẩn mỹ thuật của đồ án Wishes.*
