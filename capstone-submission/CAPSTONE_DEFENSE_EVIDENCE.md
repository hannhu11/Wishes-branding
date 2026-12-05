# WISH Pastry — V5 Capstone Defense Evidence & Production Audit Log

**Brand:** WISH Pastry — *"Make a Wish. Take a Bite."* (`https://wishesvn.store` • `@wish.bake` • Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh)  
**Scope Documented:** 2D Couture Packaging Architecture (`public/assets/packaging/`, `capstone-submission/packaging/`), Prepress Technical Print Sheets + Portable Vector SVGs (`capstone-submission/packaging/sheets/`), Campaign Master KVs & Social Posters (`capstone-submission/kv_and_social/`), and Verified Layered `.psd` Masters (`psd_writer.py` + `validate_psd()`).  
**Palette Lock:** Slide 15 Official Sweetcore System (`#FFFFFF` Snow White, `#00E5FF` Electric Cyan / `#007A8C` Deep, `#FF2E9B` Hot Magenta / `#C81473` Deep, `#FE82DE` Bubblegum Pink, `#CEFF05` Acid Lime / `#4E6300` Deep, `#FFF96D` Lemon Yellow, `#1E1B18` Warm Ink).  
**Wordmark Lock:** Unified curly hot-pink `Wish` crest (`Wishes/logo wish-15.png` / `BRAND_VECTORS`); zero legacy `WISHES` block marks.

---

## 1. Pipeline Modernization & Typography Architecture (V3/V4 → V5)

- **Deterministic High-DPI Rendering Engine (`capstone-submission/scripts/wish_html_psd_engine.py`):** Replaced rigid `ImageDraw.rectangle` procedural layouts (and archived legacy V3 `.jsx` ExtendScript helpers `Build_Packaging_In_Photoshop.jsx` / `Build_KV_Social_In_Photoshop.jsx`) with semantic HTML5/CSS3/SVG templates rendered via isolated headless Chromium (Playwright) at true **300 DPI** pixel targets (`2400×1350`, `2560×1440`, `1600×2000`, `2048×2048`, `1200×1200`, `1080×1350`, `1080×1920`).
- **Optical Bilingual Typography Guard:** Local `@font-face` binds `AButterflyOnaDaffodil.ttf` strictly to English display headlines (enforced programmatically by `assert_display_english_only()` so Vietnamese glyphs never drop out), paired with local static weights of `Epilogue` (`Light` through `Black`) for Vietnamese diacritics, pricing, specs, and colophon micro-copy. Print board body/spec readability on `2400×1350` canvases was raised to print-legible sizes (`15–22 px` spec headers/bodies, `42–52 px` titles, `16–18 px` footer swatches and captions).
- **Automated Layered Photoshop Export (`psd_writer.py`):** Each `.psd` captures isolated transparent RGBA layers by toggling CSS `.psd-isolate` DOM visibility across grouped semantic containers (`Background`, `Photography` / `Dieline_Technical_Art`, `Frames_Ornament` / `Studio_3D_PathTraced`, `Brand_Logo`, `Typography`, `Badges`), then verifies header, layer structure, DPI, and PIL composite readback via `validate_psd()`.
- **Tooling Transparency (MCP Accounts Verification):** Verified via `list_plugin_accounts`: only Google Drive OAuth2 (`gdrive`) is connected in this session; Figma and Stitch MCP accounts are unauthenticated/unbound, so no auth bypass was attempted and all vector marks, scalloped Swiss lace bands, curved foil seals, ISO/IEC 18004 QR codes (`wishesvn.store`), and technical dielines are authored directly in clean inline SVG.

---

## 2. Visual, Structural & Content Fixes Verified in V5

### A. Prepress CAD Geometry & Honest Proof Scaling (`capstone-submission/packaging/pkg_svg_dielines.py`)
All 6 standalone technical print sheets (`2360×1220 @ 300 DPI`) and portable `_vector.svg` masters (with base64-inlined image logos via `_inline_file_uris`) ship with **`3 mm` outer bleed**, **`5 mm` inner safe zone**, **4-corner crop and registration crosshairs**, embedded **Die-Cut Trim / Fold Score / Bleed / Safe / Frosted PET / Glue-Lock Seam legend**, Slide 15 swatch bar, and mathematically calibrated `PROOF SCALE 1:N (REAL_MM=PRINTED_MM PRINTED)` metadata computed at `11.8110236 px/mm`:
1. **`WISH_Print_01` (`Size L Couture House Box` — `240×240×180 mm`, `PROOF SCALE 1:9.43`):** Alternating triangular pitched gable peaks (front/back) and rectangular hinged roof slopes with ribbon slots (left/right), real `45°` crash-lock base hooks and catch slots, `#CEFF05` scalloped awning over frosted PET window, Slide 26 interior bakery shelves/clock/Yellow Star Mat spread, plus a 3-step assembly sequence diagram (`build_size_l_assembly_svg()`) integrated onto `packaging-size-l.png`.
2. **`WISH_Print_02` (`Size M Music-Box Pastry Sleeve & Tray` — `220×140×90 mm`, `PROOF SCALE 1:6.93`):** Complete `220 mm` sleeve width + all 5 vertical sleeve panel dimensions (`25 / 140 / 140 / 90 / 140 / 40 mm`), treble clef + star notes + cloud arch cutout + cyan lace spine + pink pull-out pastry tray w/ confetti wings.
3. **`WISH_Print_03` (`Size S Cube & Size XS Carry Bag`, `PROOF SCALE 1:7.57`):**
   - *Size S Cube (`120×120×100 mm`):* Redrew all 4 cube walls at true proportional `100 mm` height (`0.833×` of `120 mm` base), inset all 4 pink piano-key strips `10 px` clear of dashed fold creases, and added full dimensions to the Size S outer polka-dot sleeve (`120 mm PANEL`, `480 mm SLEEVE SPAN (4 × 120 MM)` × `100 mm`).
   - *Size XS Gable Carry Bag (`150×100×200 mm`):* Full 4-panel + `18 mm` glue flap wrap (`150 mm FRONT + 100 mm GUSSET + 150 mm BACK + 100 mm GUSSET`) with `45°` V-gusset fold lines, Slide 28 arched PET window, yellow/white striped skirt, and explicit origin reconciliation note documenting how Slide 28's `15×10×20 cm` gusset carry bag evolved from the `đồ án/túi xs_*` `10×20 cm` flat pouch study. Physically distinguishes Petite fit: Size S houses `ø10–12cm` cat cakes (`Banoffee Tux Cat`, `Mewi`), while the `100 mm`-gusset XS bag carries single petite pastries and takeaway treats cleanly.
4. **`WISH_Print_04` (`CIP A4 Couture Presentation Folder` — `220×310 mm`, `PROOF SCALE 1:5.25`):** Corrected slogan typography plaque (`Make a Wish. Take a Bite.`), padded 2-line closure tab (`Phan Huy Ích, Gò Vấp / wishesvn.store`), and unified curly `Wish` star-house business card.
5. **`WISH_Print_05` (`CIP DL Gift Envelope` — `220×110 mm`, `PROOF SCALE 1:3.90`):** True unfolded 4-flap cross-fold envelope dieline (`312 mm` wing span, `156×156 mm` center pocket crease box, hinged cyan scalloped top flap, mitered side glue wings, peel-and-seal bottom flap) paired with the `"For You, With a Wish"` interior house liner and DL letter format.
6. **`WISH_Print_06` (`304 Chrome Star Spoon & Velvet Keepsake Sleeve`, `PROOF SCALE 1:1.00 (138MM=137.9MM PRINTED)`):** Dual-view orthographic CAD (**Top Plan + Side Elevation Profile**) detailing the **`138 mm`** single-piece length, **`3.2 mm / R1.2 mm` star-crown bevel**, **`3.8→2.4 mm` tapered oval stem**, **`8.5 mm` bowl scoop**, and the **`165 × 48 mm` blush velvet drawstring sleeve** with explicit **`Ø 22 mm GOLD WISH WAX-SEAL EMBLEM`** and **`SATIN DRAWSTRING CORD`** callouts.

### B. Campaign Key Visuals, Social Posters & Data Consistency (`capstone-submission/kv_and_social/build_kv_social_v5.py`)
- **Solid Subject Cutouts & Grounded Contact Planes (`extract_studio_subject_rgba`):** Upgraded silhouette masking with LAB-chroma/luminance floor-shadow detection and solid-cake `clean_ribbon_holes=False` masks on `Melon Cheesecake` and `Signature Banoffee` (`KV_03`, `SOCIAL_02`), eliminating table-floor halos and white cake-board rim cutouts while seating boards flush onto grounded oval contact planes.
- **Wish Club Loyalty Reconciliation (`SOCIAL_04_WishClub_Loyalty_1x1`):** Replaced rounded equal-card boilerplate with asymmetrical rotated SVG perforated stamp-tickets and overlapping VIP seal (`10.000đ = 1 Point`). Copy locks to the shipped web application (`src/components/WishClubView.tsx`): **`Ode to Wish`** (`< 4.000.000đ • 0–399 điểm`, 10% OFF + `50.000đ` birthday voucher) and **`Wish-Chu`** (`>= 4.000.000đ • 400+ điểm`, 25% OFF max 100k + `100.000đ` birthday voucher), deliberately resolving `Website.docx`'s internal contradiction between `2.000.000đ (200 pts)` and `5.000.000đ (400 pts)`.
- **Editorial Composition & Collision Fixes:** Cleared top-left lime house icon out of `Wish` logo clearspace and raised Polaroid clearance above footer (`KV_01`); seated cake spread cleanly below scalloped lace (`KV_02`); synced `Melon Cheesecake` seal & docs copy (`KV_03`); separated `SOCIAL_01` chef silhouette below lace divider; pushed cookies cleanly above full-bleed magenta footer wave (`SOCIAL_06`); broke `SOCIAL_03`'s symmetrical bottom grid into a tall Size L arch + tilted Size M capsule (`Pull-Out Pastry Tray`) + overlapping lime-ringed Size S/XS oval medallion (`12×12×10 • 15×10×20 Bag`).
- **Bright Gallery Cyclorama & Storefront V5 3D Embeds:** Integrated `#178` bright near-white graded studio renders (`bg RGB ~248,247,247`) into Boards `01–06` & `SOCIAL_03` via dynamic `studio_edge_bg_css()` + `object-fit:contain`, plus `#198`/`#200` `1440×960` Storefront renders (`01` `240 spp` w/ full right-frieze curly `Wish` & cyan accents; `03` `384 spp` downward-`RectAreaLight` salon free of wall/ceiling drip shadows) and tight `3:2` `10_packaging_open_hero.png` into `packaging-storyboard-showcase.png` (`07`) & `SOCIAL_05`.

---

## 3. Verified Production Asset Inventory (Post-Final-Build Audit)

### A. Packaging Showcase Boards (`public/assets/packaging/`, 2400×1350 @ 300 DPI PNG)
| Asset File | Size (px) | DPI | File Size | Primary Embedded 3D & CAD Content |
| :--- | :---: | :---: | :---: | :--- |
| `packaging-size-l.png` | `2400×1350` | `300.0` | `1247.9 KB` | Slide 26 House Box flat + interior CAD, 3-step fold diagram, `hero_size_l.png`, `W0625.jpg` |
| `packaging-size-m.png` | `2400×1350` | `300.0` | `977.3 KB` | Slide 27 Music-Box 5-panel sleeve + pink tray CAD, `hero_size_m.png` |
| `packaging-size-s-xs.png` | `2400×1350` | `300.0` | `1118.5 KB` | Size S `120×120×100 mm` cube + `480×100 mm` sleeve, XS `150×100×200 mm` bag CAD, `hero_size_s_xs.png` |
| `cip-folder.png` | `2400×1350` | `300.0` | `949.5 KB` | Slide 21–22 A4 Folder + Star-House card CAD, `hero_stationery.png` |
| `cip-envelope.png` | `2400×1350` | `300.0` | `901.9 KB` | Slide 23 4-flap unfolded + DL envelope + house liner CAD, `hero_stationery.png`, `Envelope_29x11cm.png` |
| `gift-star-spoon.png` | `2400×1350` | `300.0` | `1081.4 KB` | 2-view Orthographic `138 mm` Star Spoon + velvet sleeve CAD, `hero_star_spoon.png` |
| `packaging-storyboard-showcase.png` | `2400×1350` | `300.0` | `2423.6 KB` | 3-Act TVC filmstrip (`W0215`, `W0404`, `W0561`) + `01_hero_3quarter_exterior` (`1440×960`), `03_interior_counter_showcase` (`1440×960 @ 384 spp`), `10_packaging_open_hero` (`1440×960`) |

### B. Standalone Prepress Print Proofs & Portable Vector SVGs (`capstone-submission/packaging/sheets/`)
| Sheet Prefix (`2360×1220 @ 300 DPI`) | PNG Size | Portable `.svg` Size | Calibrated Print Scale |
| :--- | :---: | :---: | :--- |
| `WISH_Print_01_SizeL_HouseBox` | `272.5 KB` | `192.7 KB` | `PROOF SCALE 1:9.43 (960MM=101.8MM PRINTED)` |
| `WISH_Print_02_SizeM_PastrySleeve` | `197.1 KB` | `112.1 KB` | `PROOF SCALE 1:6.93 (220MM=31.7MM PRINTED)` |
| `WISH_Print_03_SizeS_XS_CubeAndBag` | `210.6 KB` | `138.9 KB` | `PROOF SCALE 1:7.57 (200MM=26.4MM PRINTED)` |
| `WISH_Print_04_CIP_Folder_A4` | `151.8 KB` | `106.4 KB` | `PROOF SCALE 1:5.25 (310MM=59.1MM PRINTED)` |
| `WISH_Print_05_CIP_Envelope_DL` | `189.1 KB` | `105.6 KB` | `PROOF SCALE 1:3.90 (220MM=56.4MM PRINTED)` |
| `WISH_Print_06_Gift_StarSpoon` | `199.4 KB` | `15.9 KB` | `PROOF SCALE 1:1.00 (138MM=137.9MM PRINTED)` |

### C. Master Key Visuals & Social Posters (`capstone-submission/kv_and_social/`, 300 DPI PNG)
| Poster Asset | Size (px) | DPI | PNG Size | Topic & Verified Content |
| :--- | :---: | :---: | :---: | :--- |
| `KV_01_Hero_Billboard_16x9.png` | `2560×1440` | `300.0` | `3061.3 KB` | Master horizontal campaign KV w/ Polaroid & QR |
| `KV_02_POSM_Standee_4x5.png` | `1600×2000` | `300.0` | `2828.4 KB` | Standing Gò Vấp POSM w/ campaign & cake spread |
| `KV_03_Flagship_Square_1x1.png` | `2048×2048` | `300.0` | `1251.9 KB` | Melon Cheesecake (`450.000đ`) & Signature Banoffee (`400.000đ`) |
| `SOCIAL_01_Brand_Manifesto_4x5.png` | `1080×1350` | `300.0` | `1130.4 KB` | Brand manifesto & chef lookbook portrait cutout |
| `SOCIAL_02_CatCake_Menu_4x5.png` | `1080×1350` | `300.0` | `604.9 KB` | 4-Cake menu grid on soft squircle plinths w/ docs pricing |
| `SOCIAL_03_Couture_Packaging_Unboxing_4x5.png` | `1080×1350` | `300.0` | `648.0 KB` | V5 Packaging lineup arch + asymmetrical Size L / M / S-XS collage |
| `SOCIAL_04_WishClub_Loyalty_1x1.png` | `1200×1200` | `300.0` | `322.7 KB` | Wish Club perforated stamp-tickets (`<4M / 0–399 pts` & `≥4M / 400+ pts`) |
| `SOCIAL_05_GoVap_Boutique_Invite_4x5.png` | `1080×1350` | `300.0` | `1207.7 KB` | Gò Vấp Flagship invite (`01_hero_3quarter_exterior` + `03_interior_counter_showcase` @ `1440×960`) |
| `SOCIAL_06_Story_DailyBakes_9x16.png` | `1080×1920` | `300.0` | `588.1 KB` | Vertical story cutouts: Cinnamon Roll (`45k`), Tart (`60k`), Cookie (`60k`) |

### D. Layered Photoshop `.psd` Verification (`validate_psd()`, 15/15 Passed @ 300.0 DPI)
All 15 `.psd` files passed header verification, group hierarchy integrity checks, and full PIL composite rendering:
- **Packaging PSDs (`capstone-submission/packaging/psd/`, `2400×1350`, `16 layers` each):**
  - `WISH_Pkg_01_SizeL_HouseBox.psd` (`11047.0 KB`, mean RGB `[240.72, 235.91, 237.5]`)
  - `WISH_Pkg_02_SizeM_PastrySleeve.psd` (`10180.2 KB`, mean RGB `[238.89, 234.57, 240.5]`)
  - `WISH_Pkg_03_SizeS_XS_CubeAndBag.psd` (`10671.9 KB`, mean RGB `[234.54, 239.23, 239.78]`)
  - `WISH_Pkg_04_CIP_Folder_A4.psd` (`10528.1 KB`, mean RGB `[234.49, 239.39, 243.96]`)
  - `WISH_Pkg_05_CIP_Envelope_DL.psd` (`9935.7 KB`, mean RGB `[242.31, 234.95, 241.99]`)
  - `WISH_Pkg_06_Gift_StarSpoon.psd` (`10336.3 KB`, mean RGB `[244.16, 238.38, 241.85]`)
- **KV & Social PSDs (`capstone-submission/kv_and_social/psd/`, `18 layers` each):**
  - `KV_01_Hero_Billboard_16x9.psd` (`2560×1440`, `18532.5 KB`, mean RGB `[214.4, 208.61, 217.48]`)
  - `KV_02_POSM_Standee_4x5.psd` (`1600×2000`, `14804.6 KB`, mean RGB `[218.74, 208.06, 218.99]`)
  - `KV_03_Flagship_Square_1x1.psd` (`2048×2048`, `6458.6 KB`, mean RGB `[235.16, 237.04, 236.71]`)
  - `SOCIAL_01_Brand_Manifesto_4x5.psd` (`1080×1350`, `6459.7 KB`, mean RGB `[220.13, 212.74, 225.21]`)
  - `SOCIAL_02_CatCake_Menu_4x5.psd` (`1080×1350`, `2934.0 KB`, mean RGB `[230.89, 232.76, 228.74]`)
  - `SOCIAL_03_Couture_Packaging_Unboxing_4x5.psd` (`1080×1350`, `4850.5 KB`, mean RGB `[242.9, 235.19, 241.16]`)
  - `SOCIAL_04_WishClub_Loyalty_1x1.psd` (`1200×1200`, `2247.4 KB`, mean RGB `[235.9, 234.72, 237.29]`)
  - `SOCIAL_05_GoVap_Boutique_Invite_4x5.psd` (`1080×1350`, `6598.9 KB`, mean RGB `[208.79, 205.73, 203.08]`)
  - `SOCIAL_06_Story_DailyBakes_9x16.psd` (`1080×1920`, `2861.8 KB`, mean RGB `[241.35, 213.01, 222.83]`)
