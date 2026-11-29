# CẤU HÌNH DỰ ÁN: WISH PASTRY (`NEN FILE PDF`) — WEB, UI/UX, 3D & DESIGN SYSTEM

> Cấu hình cấp dự án cho workspace **`c:\Users\ADMIN\Downloads\NEN FILE PDF`** (**WISH Pastry — Make a Wish. Take a Bite.** | Next.js 14 Static Export, TypeScript Strict, Tailwind CSS, GSAP 3, Lenis, Framer Motion, Three.js & Brand Asset Pipeline).
> Kế thừa và đồng bộ hoàn toàn với chính sách **Paid Pro Smart Tiered Routing** tại `~/.gemini/GEMINI.md` — **bỏ quy tắc ép `Model='flash'`** cũ.

---

## 1. Bối cảnh Kỹ thuật & Kiến trúc Workspace
- **Framework & Build (`next.config.mjs`, `tsconfig.json`):**
  - **Next.js 14 App Router** với `output: "export"`, `trailingSlash: true`, `images: { unoptimized: true }`, `transpilePackages: ["gsap"]`.
  - **TypeScript `strict: true`** với alias `@/*` -> `./src/*`.
  - Lưu ý tĩnh hóa (Static Export): Mọi route (`/`, `/menu`, `/cake-lab`, `/packaging`, `/about`) và component phải tương thích `next build` static export; luôn kiểm tra `npm run lint` và `npm run build` sau khi sửa code.
- **Design Tokens & Typography (`tailwind.config.ts`, `src/app/globals.css`, `src/app/layout.tsx`):**
  - **Bảng màu chính thức WISH (`wishes.*`):**
    - Canvas: `#FFFFFF` (`--wishes-canvas`)
    - Pink Hot / Soft / Lace / Stripe / Deep: `#FF2E9B` / `#FE82DE` / `#FFD3EE` / `#FFE4F5` / `#C81473`
    - Cyan / Deep / Soft / Pale: `#00E5FF` / `#007A8C` / `#B5F7FF` / `#ECFDFF`
    - Lime / Deep: `#CEFF05` / `#4E6300`
    - Yellow / Deep: `#FFF96D` / `#7A6A00`
    - Ink / Soft / Muted: `#1E1B18` / `#4A3B32` / `#6E5D53`
  - **Fonts:** `--font-display` (`AButterflyOnaDaffodil.ttf`) & `--font-sans` (`Epilogue-VariableFont_wght.ttf`).
  - **Motion & Audio Stack:** `gsap` (`ScrollTrigger`, `Timeline`), `framer-motion`, `@studio-freight/lenis`, `canvas-confetti`, `howler`, `lucide-react`.
- **Cấu trúc Thư mục Trọng tâm:**
  - `src/app/` — App Router pages & metadata/SEO (`robots.ts`, `sitemap.ts`, `api/orders/route.ts`).
  - `src/components/` — UI sections (`EditorialHero`, `ProductMenu`, `CakeLab`, `PackagingUnboxing`, `CartDrawer`, `Navbar`, `Preloader`, `CustomCursor`, `AudioPlayer`, `PinkLaceBorder`, `Colophon`).
  - `src/context/` — `CartContext.tsx`, `LanguageContext.tsx` (song ngữ VI/EN — mọi copy UI mới phải hỗ trợ đầy đủ cả 2 ngôn ngữ nếu chạm vào hệ thống dịch).
  - `src/data/wishesData.ts` & `src/lib/cartMigration.ts` — Dữ liệu sản phẩm & logic giỏ hàng.
  - `scripts/`, `Wishes/`, `đồ án/`, `public/` — Pipeline xử lý asset, mockup bao bì, Cloudflare setup, và công cụ tạo hình/3D.

---

## 2. Quy tắc Subagent & Phân tầng Mô hình Mạnh nhất (Paid Pro Tier)

> **Nguyên tắc vàng:** Tận dụng tối đa các model flagship mạnh nhất trong gói Paid Pro hiện tại. Tuyệt đối **KHÔNG** hạ cấp tác vụ suy luận, thiết kế UI/UX, lập trình GSAP/Three.js hoặc kiểm toán chất lượng xuống `flash`.

### A. Quy tắc gọi `invoke_subagent` (Built-in & Custom Subagents)
| Subagent / Vai trò | `Model` bắt buộc | Nhiệm vụ chuyên trách |
| :--- | :--- | :--- |
| **`self`** (Deep Frontend / Architecture) | **`inherit`** *(ưu tiên)* hoặc **`pro`** | Tái cấu trúc kiến trúc Next.js, TypeScript phức tạp, state/cart/i18n, xử lý lỗi khó. |
| **`research`** (Codebase & Spec Research) | **`inherit`** hoặc **`pro`** | Khảo sát codebase đa file, đối chiếu design tokens, kiểm tra tác động chéo giữa routes/components. |
| **Custom Agents (`define_subagent`)** | **`inherit`** hoặc **`pro`** | Các chuyên gia Web/UI/3D/QA định nghĩa theo nhu cầu dự án (xem Mục 3). |
| **`image-generator`** | Mặc định hệ thống | Sinh/chỉnh sửa visual asset, texture, ảnh editorial Sweetcore theo bảng màu WISH. |
| **`browser`** | **`flash`** *(chuẩn hệ thống)* | Mở `localhost`, test tương tác UI (giỏ hàng, Cake Lab, responsive mobile/desktop), chụp kiểm chứng DOM/LCP. |
| Tác vụ cơ học hàng loạt | **`flash`** / **`flash_lite`** | Quét danh sách file ảnh trong `public/`/`Wishes/`, kiểm tra asset trùng lặp hoặc dọn file rác theo lô. |

### B. Quy tắc `/swarm` & `/teamwork` (Multi-Agent Shared Board)
- **Kiến trúc sư UI/UX, Design System & Phản biện chéo (`Architect / Auditor`):**
  - Dùng **`gemini-4-hydrogen-xhigh`** (hoặc **`gemini-4-hydrogen-high`**, **`gemini-4-neon-xhigh`**).
  - Kết hợp **`claude-opus-5-5-high`** khi cần kiểm toán độc lập khác họ mô hình (review UX, accessibility, layout/overflow, TypeScript edge cases).
- **Kỹ sư Frontend, Motion GSAP & Three.js (`Coder / Motion Builder`):**
  - Dùng **`gemini-4-neon-high`**, **`gemini-4-hydrogen-high`**, hoặc **`claude-sonnet-5-5-high`**.
- **Nghiên cứu Mẫu Thiết kế, Token & Tài nguyên (`Design Investigator`):**
  - Dùng **`gemini-4-neon-high`**, **`gemini-4-argon-high`**, hoặc **`gemini-pro-orchestrator-neon`**.
- **Kiểm tra nhanh / Quét nhẹ:** **`gemini-4-neon-medium`** hoặc **`gemini-3.8-flash-high`**.
- **Dự phòng Quota:** Chuyển ngang cùng đẳng cấp (**`Gemini 4` $\leftrightarrow$ `Claude 5.5`**), không hạ xuống `Flash` cho tác vụ khó.

---

## 3. Đội hình Custom Subagent Khuyên dùng (khởi tạo bằng `define_subagent`)

Khi tác vụ lớn cần chia vai chuyên sâu (hoặc chạy song song), Lead Agent có thể định nghĩa và gọi các subagent chuyên biệt sau với **`Model='inherit'`** (hoặc **`'pro'`**):

1. **`ui-architect`** *(System & Visual Designer)*
   - **Quyền:** `EnableWriteTools=true`, `EnableMCPTools=true`.
   - **Sở trường:** Tuân thủ `wishes.*` tokens, `AButterflyOnaDaffodil` + `Epilogue`, `impeccable`, `ui-ux-pro-max`, `design-system`, `modern-web-guidance`, kết nối Figma / Stitch / Refero MCP.
2. **`motion-3d-engineer`** *(GSAP & Three.js Specialist)*
   - **Quyền:** `EnableWriteTools=true`.
   - **Sở trường:** GSAP 3 (`ScrollTrigger`, `Timeline`, `Flip`, `matchMedia`), Lenis sync, Three.js / React Three Fiber (`threejs-surrealism`), animation 60fps bằng `transform`/`opacity`, cleanup đúng chuẩn React 18 StrictMode và hỗ trợ `prefers-reduced-motion`.
3. **`brand-asset-producer`** *(Packaging, Canva & Media Pipeline)*
   - **Quyền:** `EnableWriteTools=true`, `EnableMCPTools=true`.
   - **Sở trường:** Đồng bộ nhận diện WISH Pastry, thao tác Canva MCP / Google Flow, chạy/cập nhật pipeline mockup Python (`scripts/`) và tối ưu hóa asset trong `public/`.
4. **`web-qa-auditor`** *(Build, A11y, LCP & Memory Guard)*
   - **Quyền:** `EnableWriteTools=true`.
   - **Sở trường:** Kiểm tra `npm run lint`, `npm run build` (static export), `a11y-debugging`, `debug-optimize-lcp`, `memory-leak-debugging`, kiểm chứng trực tiếp file và log thật trước khi báo cáo (kết hợp `browser` subagent `Model='flash'` để test giao diện thực tế).

---

## 4. Kỹ năng & Công cụ HOẠT ĐỘNG (ACTIVE)

- **UI/UX, Brand & Design System:** `ui-ux-pro-max`, `impeccable`, `design-system`, `ui-styling`, `design`, `design-dna`, `brand`, `banner-design`, `slides`, `taste-skill`, `creative-director`.
- **Motion, 3D & Video/Showcase:** `motion-design-gsap`, `gsap-core`, `gsap-scrolltrigger`, `gsap-timeline`, `gsap-react`, `gsap-plugins`, `gsap-performance`, `gsap-frameworks`, `gsap-utils`, `ui-animation`, `threejs-surrealism`, `d3-visualization`, `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `slideshow`.
- **Web Quality, Browser & Performance:** `modern-web-guidance`, `chrome-devtools`, `chrome-extensions`, `a11y-debugging`, `debug-optimize-lcp`, `memory-leak-debugging`, `troubleshooting`.
- **MCP & Creative Platforms:**
  - **Figma:** `figma`, `figma-use`, `figma-design-to-code`, `figma-generate-design`, `figma-generate-library`, `figma-implement-motion`, `figma-use-motion`, `figma-code-connect`, `figma-shaders`, `figma-3d-transforms`.
  - **Canva:** `canva`, `canva-brand-check`, `canva-design-feedback`, `canva-edit-design`, `canva-implement-feedback`, `canva-resize-for-social-media`, `canva-bulk-create`.
  - **Design Discovery & AI Studio:** `stitch-remote` (UI/UX Design System), `refero` (UI reference), `google-flow` (3D Sweetcore mockups & art direction).

---

## 5. Kỹ năng & Công cụ BỊ CẤM TRONG DỰ ÁN NÀY (PROHIBITED)
- ❌ **Học thuật / Viết báo / Toán học:** `academic-paper`, `latex-document`, `check-citations`, `proof-writer`, `formula-derivation`, `scientific-literature`.
- ❌ **Khoa học / Y sinh / Hóa sinh:** Toàn bộ `science`, `structural-biology`, `pymol`, `pubmed_database`, `biomolecular_structure_viewer_mcp`.
- ❌ **Data Warehouse / Cloud Big Data / Kaggle:** Toàn bộ `data-agent-kit-plugin_dak-*` (BigQuery, Spark, AlloyDB, Spanner, GCS, Firestore...), `kaggle` (trừ khi người dùng yêu cầu đích danh).
- ❌ **Phần cứng / Nhúng:** `esp32-iot-server` và các công cụ vi điều khiển.

---

## 6. Tiêu chuẩn Chất lượng, Bảo mật & Nghiệm thu (Definition of Done)
1. **Giữ đúng bản sắc WISH Pastry:** Mọi UI mới ưu tiên nền trắng editorial `#FFFFFF`, sọc hồng/cyan đặc trưng, tương phản chữ đạt chuẩn WCAG trên nền sáng/hồng/cyan (`#1E1B18` / `#007A8C` / `#C81473`), không tự ý phá vỡ hệ thống token trong `tailwind.config.ts`.
2. **Hiệu năng & An toàn React 18:** Luôn cleanup GSAP (`gsap.context()` / `ScrollTrigger.kill()`), Lenis RAF, `ResizeObserver`, `Audio`/`Howler` instances khi unmount để tránh memory leak.
3. **Bảo mật Tuyệt đối (Zero Secret Leaks):** Tuyệt đối không ghi API key, token (Figma, Refero, Stitch, Cloudflare, Tencent...) vào code frontend, `GEMINI.md`, báo cáo hay Git commit. Chỉ dùng biến môi trường trong `.env.local` (đã nằm trong `.gitignore`).
4. **Lead Agent Verification:** Mọi kết quả từ subagent/swarm phải được kiểm tra trực tiếp bằng file thực tế, `npm run lint`, `npm run build` hoặc test trình duyệt thực tế trước khi kết luận hoàn tất.
