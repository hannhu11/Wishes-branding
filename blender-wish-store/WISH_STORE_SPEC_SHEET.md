# WISH Pastry 3D Store — Architectural & Spatial Spec Sheet

> **Coordinate System:** Blender Native **Z-Up, Meters** (`X`: Left `-West` → Right `+East`; `Y`: Street `-South` → Back Wall `+North`; `Z`: Elevation Up).
> **glTF 2.0 Export Basis:** Right-handed Y-Up (`x_gltf = x_bl`, `y_gltf = z_bl`, `z_gltf = -y_bl`, determinant `+1`).

---

## 1. Site & Architectural Dimensions (`scene_types.LAYOUT`)

| Zone / Datum | Bounds / Elevation (Meters) | Notes |
| :--- | :--- | :--- |
| **Site Envelope** | `X: -5.40 .. +5.40` (10.80m) × `Y: -2.80 .. +7.40` (10.20m) | Asphalt road (`Y: -2.80..-2.24`), concrete curb (`Z=0.015`), sidewalk (`Z=0.00`) |
| **Store Footprint** | `X: -4.20 .. +4.20` (8.40m) × `Y: 0.00 .. +6.80` (6.80m) | Wall thickness `0.18m`; clear interior `X: -4.02 .. +4.02` (8.04m) |
| **Patio Entry Apron** | `X: -2.65 .. -0.35` × `Y: -1.10 .. -0.05` (`Z=0.00..0.007`) | 6×3 pastel blush/cream checkerboard tiles outside double door |
| **Interior Floor (`Z_FLOOR`)** | `Z = 0.08m` (`X: -4.02..+4.02`, `Y: 0.00..6.80`) | Cream terrazzo slab + brass inlay border around café (`X: 2.00..3.94`, `Y: 1.65..5.95`) |
| **Fascia & Signboard** | `Z = 3.18 .. 4.06m` (`Y: -0.285..+0.02`) | `4.00m × 0.80m` UV fascia signboard, scalloped pink valance, 3D house-star emblem (`cutaway_hide=True`) |
| **Asymmetric Gable Crown** | `Z = 4.06 .. 5.38m` (`peak X = -1.10m`) | Blush pentagon parapet, pitched `#FF2E9B` coping, `#CEFF05` chimney (`X=2.60..3.20`), star transom (`cutaway_hide=True`) |
| **Main Ceiling (`Z_CEIL`)** | `Z = 3.80m` (Light well `Z = 3.80..4.35m`) | Mezzanine oak clerestory transoms + 6 transverse oak rafters (`00_Roof_Ceiling`, `cutaway_hide=True`) |
| **Display Window Plinth** | `Z_WINDOW_PLINTH = 0.78m` (`X=1.75, Y=0.58`) | Circular blush/terrazzo/brass pedestal inside right picture window |
| **Left Window Bench** | `Z_LEFT_BENCH = 0.52m` (`X: -4.00..-3.44, Y: 0.34..2.41`) | Terrazzo ledge + pastel pink velvet pad & bolster |
| **Main L-Counter (`Z_COUNTER_TOP`)** | `Z = 0.94m` (`X: -1.96..+1.66`, `Y: 3.56..4.44`) | Bullnose `r=0.14m` terrazzo counter + left service wing (`X: -1.96..-1.16, Y: 4.44..5.45`) |
| **Glass Vitrine Decks** | Bottom `0.96m` / Mid `1.24m` / Top `1.52m` | `X: -1.92..+0.44`, `Y: 3.58..4.40`, brushed chrome rails, LED top bar, rear sliders |
| **Back Wall Shelves** | `Z_SHELF_1=1.98`, `Z_SHELF_2=2.48`, `Z_SHELF_3=2.98` | `Y: 6.44..6.80` (`0.04m` thick, `r=0.07m` front bullnose) in 3 wings (`L`, `CR`, `FR`) |
| **Wall Menu Board** | `X: -0.78..+0.34, Y=6.76, Z=1.68..3.06` | Slim `#FF2E9B` molding frame tightly enclosing `1.04m × 1.30m` `sign_menu_board` (`4:5`) |
| **Banquette & Bistro Tables** | Seat `Z_BANQUETTE_SEAT=0.50m`, Table `Z_TABLE_TOP=0.78m` | 15-flute tufted velvet banquette (`X: 3.40..4.00, Y: 2.00..5.80`); 2 Ø0.76m tables + 4 oak/cane chairs |

---

## 2. Blender Collection Hierarchy (8 Collections)

| Collection | Architectural Scope (`wish_arch_spec.py`) | Prop Scope (`wish_props_spec.py`) | Cutaway Behavior |
| :--- | :--- | :--- | :--- |
| `00_Roof_Ceiling` | Ceiling soffits, mezzanine light well, oak clerestory, 6 oak rafters, roof deck (34 meshes) | — | **Hidden** (`cutaway_hide=True`) |
| `01_Exterior_Facade` | Site ground/curb, patio apron, floor slabs, striped piers, swung French door, picture window, window plinth, gable fascia/signage, awnings, planters, sconces, A-frame (190 meshes; 18 fascia/gable `cutaway_hide=True`) | — | Lower facade & awnings **Visible**; Fascia & Gable **Hidden** |
| `02_Interior_Shell` | Sealed back/left/right walls, aqua tile backsplash, kitchen corridor & frosted door, menu board, 9 blush shelves, cyan dado & pink stripe wall (93 meshes; 4 upper clerestory `cutaway_hide=True`) | — | Full back/right walls **Visible**; Front-left upper clerestory **Hidden** |
| `03_Counters_Display` | L-shaped terrazzo counter & wing, cooling vents, oak cabinets, glass vitrine & mid shelf, 3 cone pendants, star chandelier (77 meshes) | — | **Visible** |
| `04_Pastries_Cakes` | — | Window cloche cake, vitrine celebration/petite cakes, slices, rolls, tarts, croissants, cookies | **Visible** |
| `05_Packaging_Gifts` | — | POS monitor, loyalty stand, star-spoon jar, counter & shelf house boxes (`Size L/M/S/XS`) | **Visible** |
| `06_Cafe_Seating_Decor` | Tufted velvet banquette, left terrazzo bench, 2 brass/terrazzo bistro tables, 4 oak & woven cane chairs (103 meshes) | Tableware, banquette star pillows, neon slogan, `W★` relief, tied-back curtains, framed posters | **Visible** |
| `07_Lighting_Cameras` | 11 lights (`1 SUN`, `5 AREA`, `5 POINT`) + 6 cameras (`Cam_01`..`Cam_06`) | — | Always active |

*Architecture totals (`wish_arch_spec.py`): **497 MeshItems** (`84,991` vertices / `127,352` triangles), **56** `cutaway_hide=True` items, **11** lights, **6** cameras.*

---

## 3. Canonical WISH Brand & Architectural Material Palette (`scene_types.py`)

| Material Key | Blender Material Name | Hex | Roughness / Metallic | Texture / Optical Notes |
| :--- | :--- | :--- | :--- | :--- |
| `pink_hot` | `WISH_Pink_Hot` | `#FF2E9B` | `0.35 / 0.00` | Cornice, gable coping, scalloped valances, A-frame, menu frame |
| `pink_soft` | `WISH_Pink_Soft` | `#FE82DE` | `0.38 / 0.00` | Left ribbed planter, chandelier accent star |
| `pink_blush` | `WISH_Pink_Blush` | `#FFD3EE` | `0.62 / 0.00` | Gable parapet, pilasters, upper back plaster, window plinth drum |
| `pink_blush_gloss` | `WISH_Pink_Blush_Gloss` | `#FFD3EE` | `0.22 / 0.00` | Floating shelves, counter pendant lamp shades |
| `pink_velvet` | `WISH_Pink_Velvet` | `#F6A6CE` | `0.82 / 0.00` | Tufted banquette seat & fluted backrest, left bench pad |
| `cyan` | `WISH_Cyan` | `#00E5FF` | `0.28 / 0.00` | Door entrance canopy, star transom ring, awning piping, right planter, dado beadwork |
| `cyan_pale` | `WISH_Cyan_Pale` | `#ECFDFF` | `0.30 / 0.00` | Right wall wainscot base |
| `lime` | `WISH_Lime` | `#CEFF05` | `0.35 / 0.00` | Asymmetric gable chimney accent |
| `yellow_star` | `WISH_Star_Yellow` | `#FFF96D` | `0.25 / 0.00` | 3D star door handles, fascia stars, planter picks, chandelier stars |
| `white_matte` | `WISH_White_Matte` | `#FFFFFF` | `0.55 / 0.00` | Structural fascia, ceiling soffits, roof deck, baseboards |
| `cream_plaster` | `WISH_Cream_Plaster` | `#FFF9F5` | `0.68 / 0.00` | Exterior stucco backing, banquette plinth, patio tiles |
| `plaster_grey` | `WISH_Sidewalk_Grey` | `#E2E4EC` | `0.82 / 0.00` | Street concrete sidewalk and curb |
| `tuxedo_black` | `Pastry_Tuxedo_Frosting` | `#1D1B1C` | `0.42 / 0.00` | Street asphalt road strip (`Y < -2.24`) |
| `terrazzo_matte` | `WISH_Terrazzo_Matte` | `#F5ECE2` (base tex) | `0.38 / 0.00` | `floor_terrazzo_cream.png` — floor slab, counter body, pier plinths |
| `terrazzo_polished` | `WISH_Terrazzo_Polished` | `#F5ECE2` (base tex) | `0.18 / 0.00` | `floor_terrazzo_cream.png` — counter slab, sills, bistro tabletops |
| `wall_facade_stripes` | `WISH_Wall_Facade_Stripes` | `#FF2E9B`/`#FFFFFF` | `0.45 / 0.00` | `wall_facade_stripes.png` — exterior front piers & window dado |
| `awning_stripes` | `WISH_Awning_Stripes` | `#FF2E9B`/`#FFFFFF` | `0.72 / 0.00` | `wall_facade_stripes.png` (double-sided) — right sloped awning |
| `wall_aqua_tiles` | `WISH_Wall_Aqua_Tiles` | `#82DDF2` | `0.16 / 0.00` | `wall_aqua_tiles.png` — back & rear-left glossy subway tiles |
| `wall_pink_stripes` | `WISH_Wall_Pink_Stripes` | `#FFE4F5`/`#FFD3EE` | `0.62 / 0.00` | `wall_pink_stripes.png` — right wall upper striped wallpaper |
| `sign_main_fascia` | `WISH_Sign_Main_Fascia` | `#FFFFFF` | `0.62 / 0.00` | `sign_main_fascia.png` (`1600×320`, `5:1` on `4.00m×0.80m`) |
| `sign_menu_board` | `WISH_Sign_Menu_Board` | `#FFFFFF` | `0.58 / 0.00` | `sign_menu_board.png` (`1024×1280`, `4:5` on `1.04m×1.30m`) |
| `sign_aframe_street` | `WISH_Sign_AFrame` | `#FFFFFF` | `0.65 / 0.00` | `sign_aframe_street.png` (`640×960`, `2:3` on `0.50m×0.75m`) |
| `oak` | `WISH_Oak_Wood` | `#BA8C5E` | `0.58 / 0.00` | Ceiling rafters, clerestory, kitchen door, chair frames, cab doors |
| `rattan` | `WISH_Rattan_Cane` | `#D9B686` | `0.74 / 0.00` | Woven cafe chair seats & backrest ribs |
| `ink_steel` | `WISH_Black_Steel` | `#1E1B18` | `0.32 / 0.75` | French doors, grid window mullions, counter/banquette toe-kicks |
| `brass` | `WISH_Brushed_Brass` | `#E3BE62` | `0.22 / 0.92` | Floor inlays, table bases/rims, pendant stems, door handles, sconces |
| `chrome` | `WISH_Brushed_Chrome` | `#E3E8EE` | `0.18 / 0.95` | Vitrine rails/posts/brackets, cold bed, cooling vent grille |
| `glass_clear` | `WISH_Clear_Glass` | `#ECFDFF` | `0.04 / 0.05` | `alpha=0.18`, `transmission=0.90`, double-sided — windows, doors, vitrine |
| `glass_frosted` | `WISH_Frosted_Glass` | `#F5F7FA` | `0.38 / 0.00` | `alpha=0.65`, `transmission=0.45` — kitchen door & mezzanine clerestory |
| `emissive_warm` | `WISH_Warm_LED_Glow` | `#FFE8C2` | `0.15 / 0.00` | Emission `5.5` — star transom, vitrine LED, pendants, sconces, kitchen alcove |
| `foliage` / `foliage_deep` | `Planter_Foliage*` | `#74C69D` / `#40916C` | `0.72 / 0.00` | Sculpted sidewalk planter shrubs |

---

## 4. Curated Camera Shots (`build_cameras()`)

| Camera Name | Location `(X, Y, Z)` | Target `(X, Y, Z)` | Lens / FOV | Composition Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `Cam_01_Hero_3Quarter_Exterior` | `(-4.80, -6.20, 2.55)` | `(0.15, 1.80, 2.25)` | `32mm / 54°` | Hero 3/4 street view: gable crown, lime chimney, fascia, swung door, awning, planters, A-frame |
| `Cam_02_Front_Facade_Elevation` | `(0.00, -8.80, 2.55)` | `(0.00, 0.00, 2.55)` | `40mm / 44°` | Straight architectural storefront elevation across full `8.40m` frontage |
| `Cam_03_Interior_Counter_Showcase` | `(-2.90, 0.85, 1.58)` | `(0.30, 4.45, 1.38)` | `26mm / 62°` | Matches `wish-govap-store.jpg` composition: bullnose counter, vitrine, shelves, rafters, kitchen door |
| `Cam_04_Pastry_Vitrine_Closeup` | `(-0.75, 2.35, 1.42)` | `(-0.65, 3.98, 1.14)` | `42mm / 42°` | Close-up into both lower Celebration/Petite and upper Daily Bakes glass vitrine decks |
| `Cam_05_Dollhouse_Cutaway_Iso` | `(-6.20, -6.80, 10.40)` | `(0.30, 3.60, 0.40)` | `33mm / 40°` | High isometric dollhouse cutaway capturing entire interior, counter, café, neon, and street A-frame |
| `Cam_06_Cafe_Photospot_Corner` | `(1.15, 1.15, 1.48)` | `(3.45, 3.95, 1.55)` | `30mm / 56°` | Cozy café zone: bistro tables, oak/cane chairs, tufted banquette, neon sign, curtains, star chandelier |
