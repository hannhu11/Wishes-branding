# WISH Pastry 3D Store — Architectural & Spatial Spec Sheet (V2)

> **Coordinate System:** Blender Native **Z-Up, Meters** (`X`: Left `-West` → Right `+East`; `Y`: Street `-South` → Back Wall `+North`; `Z`: Elevation Up).
> **glTF 2.0 Export Basis:** Right-handed Y-Up (`x_gltf = x_bl`, `y_gltf = z_bl`, `z_gltf = -y_bl`, determinant `+1`).

---

## 1. Site & Architectural Dimensions (`scene_types.LAYOUT` + V2 Millwork)

| Zone / Datum | Bounds / Elevation (Meters) | Notes |
| :--- | :--- | :--- |
| **Site Envelope** | `X: -9.00 .. +9.00` (18.00m) × `Y: -5.50 .. +10.50` (16.00m) | Asphalt road (`Y: -5.50..-2.56`), gutter (`-2.56..-2.40`), 12 chamfered granite curb blocks (`Z=+0.024`), limestone plaza (`paver_plaza` PBR) |
| **Flanking Wing Walls** | `X: -9.00..-4.20` & `+4.20..+9.00`, `Y: 1.25..1.95` (`Z=0..2.80m`) | Honed limestone courtyard walls (`bevel_box` piers/coping); West bay features airy low `1.08m` balustrade (`5` lathe stone balusters + grounded forged-iron crest rail, 5 spindles, brass finials & `2.4cm` center disc rosette `X=-5.25..-4.20`) |
| **Brass Curb Mosaic Inlay** | `X: -2.52 .. -0.48` × `Y: -2.18 .. -1.86` (`Z=0.00..0.0048`) | Terrazzo mat framed in `brass` with extruded `BRAND_VECTORS["WISH_WORDMARK"]` flush in sidewalk |
| **Store Footprint** | `X: -4.20 .. +4.20` (8.40m) × `Y: 0.00 .. +6.80` (6.80m) | Wall thickness `0.18m`; clear interior `X: -4.02 .. +4.02` (8.04m); `3.80m` main ceiling |
| **Vestibule & Doors** | Recessed to `Y = +0.28`, `X: -2.55 .. -0.45` (`Z=0.08..3.18`) | Checkerboard patio (`Y=-1.24..-0.25`), mosaic terrazzo entry mat (`Y=-0.25..+0.28`), steel French doors (`+28°` open) + hanging `"OPEN"` brass plaque |
| **Piers & 3D Fluted Dado** | `Z = 0.00 .. 3.18m` (`Y: -0.24 .. 0.00`) | Honed Travertine (`white_matte`) shafts with `8` half-round vertical flutes/pier, stepped capitals, & 3D fluted `pink_rose_arch` / `white_matte` dado slats (including vestibule returns) |
| **Wave Canvas Awnings** | Window `X: +0.40..+3.80`; Door `X: -2.60..-0.40` | `wave_sheet` pleated canvas (`14` waves, `slope=29°`) & `cyan_tile_solid` canopy (`10` waves, `slope=25°`) + scalloped valances + `lathe` brass spear finials |
| **Fascia & 3D Bezier Crests** | `Z = 3.16 .. 4.12m` (`Y: -0.39 .. +0.05`) | Triple-stepped cornice framing `3.60m × 0.72m` (`5:1`) ivory porcelain signboard, flanked by extruded `HOUSE_STAR_ICON` & `W_STAR_MARK` (`cutaway_hide=True`) |
| **Asymmetric Gable Crown** | `Z = 4.12 .. 5.49m` (`peak X = -1.10m`) | Recessed blush pediment, `0.90m` deep standing-seam `pink_deep` roof (`10` L + `14` R low-profile `15mm` ribs inset behind `-0.46` drip lip) & white eaves bargeboard, sculpted stone scroll corbels (`Fascia_Corbel_*`), Star Oculus (`X=-1.10, Z=4.68`), coursed stone/rose masonry chimney + `2` `lathe` pots (`cutaway_hide=True`) |
| **Interior Floor & Grid** | `Z_FLOOR = 0.08m` (`X: -4.02..+4.02`, `Y: 0.00..6.80`) | `floor_terrazzo_cream` slabs with `2m` brass expansion divider grid + café brass inlay border (`X: 2.02..3.94`, `Y: 1.65..5.95`) |
| **Main Ceiling & Track** | `Z_CEIL = 3.80m` (Light well `Z = 3.80..4.35m`) | Recessed warm perimeter LED cove, oak clerestory, 6 `bevel_box` oak rafters, 2 black-steel track rails + 8 swivel spots (`cutaway_hide=True`) |
| **Kitchen Alcove & Door** | `X: 1.82 .. 3.10`, `Y: 6.80 .. 8.20` | Reeded frosted-glass oak door cracked `+10°` revealing stainless steel chef prep table (`Z=0.89m`) & glowing deck oven (alcove walls `Z<=3.12m` & ceiling `cutaway_hide=True`) |
| **Display Window Plinth** | `Z_WINDOW_PLINTH = 0.78m` (`X=1.75, Y=0.58`) | 20-flute `lathe` blush/travertine French pedestal with brass collar & polished terrazzo top |
| **Sidewalk Planter Soils** | `L: (-3.85, -0.55)`, `R: (+3.95, -0.55)`, **`Z_PLANTER_SOIL = 0.440m`** | 18-flute `lathe` French urns (`rim Z=0.460m`, `soil r=0.208m`) hosting `confection-sculpt-v2` woody trunks & 95-leaf `botanical_shrub` canopies |
| **Main L-Counter & Vitrine** | Counter `Z=0.94m`; Vitrine `0.96 / 1.24 / 1.54m` | Bullnose terrazzo counter, rear cold-air grille, center post at `X=-0.47m`, lower risers (`0.985m`, `1.000m`), & 4× `18.0°` upper marble-brass risers (`(cx, 4.116292, 1.294675)`) |
| **Rear Espresso Bar** | `X: -4.00..+1.65, Y: 6.03..6.78`, **`Z_REAR_BAR_TOP = 0.900m`** | 7-bay oak shaker bar + L-return (`X=-4.00..-3.30, Y=4.85..6.03`), 2-group porcelain/rose-pink/chrome espresso machine (`espresso_gauge` dial, `oak_dark` paddles, V-spouts, 20-bar grille, warmer `Z=1.310m` + 6 C-handled cups) & 48-seg burr grinder (`glass_frosted` hopper + 4 chrome cage struts/collars) |
| **Back Wall Shelves & Menu** | Shelves `Z=1.98 / 2.48 / 2.98m`; Menu `X=-0.78..+0.34, Z=1.68..3.06` | `1.04m × 1.30m` (`4:5`) menu board in `pink_rose_arch` + `brass` bezel with brass picture lamp; 9 rounded blush shelves in `L`, `CR`, `FR` wings |
| **Banquette & Bistro Tables** | Seat `Z=0.50m`, Left Bench `0.52m`, Table `Z=0.78m` | 15-flute tufted velvet banquette, 2 `lathe` brass pedestal tables, 4 oak/rattan chairs with tapered `tube_curve` legs & brass ferrules |

---

## 2. Blender Collection Hierarchy (8 Collections)

| Collection | Architectural Scope (`wish_arch_spec.py`) | Prop Scope (`wish_props_spec.py`) | Cutaway Behavior |
| :--- | :--- | :--- | :--- |
| `00_Roof_Ceiling` | Ceiling soffits, perimeter LED cove, mezzanine light well, oak clerestory, 6 oak rafters, 2 track rails + 8 swivel spots, roof deck (72 meshes) | — | **Hidden** (`cutaway_hide=True`) |
| `01_Exterior_Facade` | Street plaza (`paver_plaza` `0.65×`), granite curb, brass mosaic inlay, wing walls & low West balustrade + grounded crest rail/disc rosette, fluted piers & 3D rose dado (incl. vestibule), French doors, wave awnings, 3D Bezier/multi-hole fascia, deep standing-seam gable w/ inset seams, scroll corbels, coursed chimney, planters, sconces, oak A-frame (468 meshes; 90 `cutaway_hide=True`) | Botanical planter trunks, 4-canopy `botanical_shrub` foliage & star blossoms | Lower facade & awnings **Visible**; Fascia, Corbels, Gable & Chimney **Hidden** |
| `02_Interior_Shell` | Sealed walls, oak baseboards (`2.4×`), oak-brass dado cap over aqua tiles, `+10°` kitchen door + prep table + deck oven, menu board & lamp, 9 shelves, shaker wainscoting (133 meshes; 5 `cutaway_hide=True`) | — | Full back/right walls **Visible**; Front-left upper clerestory, alcove walls (`L/R/Back`) & ceiling **Hidden** |
| `03_Counters_Display` | L-counter (`terrazzo` `1.2×`), vitrine (`Post_FC/BC=-0.47m`) + cold grille + lower/`18.0°` upper marble-brass risers, rear L-shaped oak shaker bar, 2-group espresso machine (`white_ceramic`/`pink_rose_arch` + `chrome` trim, `espresso_gauge` dial, `WISH` badge, paddles, V-spouts, 20-bar grille, 6 C-handled cups), 48-seg burr grinder (`glass_frosted` hopper + chrome cage + bean mound), 3 lathe pendants, starburst chandelier (265 meshes) | — | **Visible** |
| `04_Pastries_Cakes` | — | Cloche cake, vitrine cakes on fluted lathe stands, `price_tag_card` porcelain price cards, slices, exposed-coil spiral rolls, blistered ruffled tarts, croissants, cookies | **Visible** |
| `05_Packaging_Gifts` | — | POS monitor, loyalty stand, star-spoon jar, rear bar canisters/spools, counter & shelf house boxes, C-handled cafe/bar cups | **Visible** |
| `06_Cafe_Seating_Decor` | 15-flute banquette, window bench (`terrazzo` `1.2×`), 2 lathe brass/terrazzo tables, 4 oak (`2.4×`) / rattan (`1.6×`) chairs with brass ferrules (113 meshes) | Tableware, banquette pillows, neon sign on `glass_neon_backing` w/ standoffs, 3D Bezier `W★`/`House`, wave-sheet tied curtains, framed art | **Visible** |
| `07_Lighting_Cameras` | 12 lights (`1 SUN`, `5 AREA`, `6 POINT`) + 6 cameras (`Cam_01`..`Cam_06`) | — | Always active |

*Architecture totals (`wish_arch_spec.py` V2.1 verified): **1,051 MeshItems** (`145,478` vertices / `154,924` triangles), **167** `cutaway_hide=True` items, **12** lights, **6** cameras.*

---

## 3. Canonical V2 PBR Material Keys (`scene_types.py`)

| Material Key | Surface Role in V2 Architecture |
| :--- | :--- |
| `white_matte` | Honed Travertine Cream Ivory (`#F5EFE8`) piers, pilasters, fluted shafts, stepped cornices, chimney, wing walls |
| `pink_rose_arch` | Architectural Raspberry Rose (`#DF428E`) 3D fluted dado slats, scalloped valances, menu molding, chimney pot |
| `pink_deep` | Deep Rose-Berry (`#B81968`) standing-seam pitched roof slopes, parapet coping, secondary chimney pot |
| `pink_blush` / `pink_blush_gloss` | Powdery French blush limewash upper walls & gable tympanum / gloss shelves & spun lathe pendant shades |
| `pink_hot` / `brass` | Satin extruded `BRAND_VECTORS` 3D fascia emblems (`HOUSE_STAR_ICON`, `W_STAR_MARK`), brushed brass door hardware, floor grid, table pedestals, awning spear finials |
| `cyan` / `cyan_tile_solid` | Aqua enamel awning fascia trim / glazed aqua doorway wave canopy, star oculus ring, right fluted planter |
| `wall_aqua_tiles` / `floor_terrazzo_cream` | Glossy glazed ceramic backsplash (`normal`+`orm`+`clearcoat 1.0`) / warm speckled terrazzo slabs (`terrazzo_matte`, `terrazzo_polished`) |
| `plaster_grey` / `curb_granite` / `road_asphalt` | European limestone plaza (`paver_plaza` PBR) / modular chamfered granite street curb / charcoal street asphalt |
| `oak` / `oak_dark` / `rattan` | Honey white oak rafters, baseboards, kitchen door, A-frame, chair frames, shaker cabinets / walnut portafilter handles & flutes / woven octagonal chair cane |
| `ink_steel` / `chrome` | Forged charcoal steel French doors, grid windows, track-light rails, vitrine cold-air grille / mirror-polished espresso machine & vitrine rails |
| `awning_stripes` / `wall_pink_stripes` | Woven corrugated canvas awning stripes (`fabric_weave` PBR) / tactile silk-matte blush cafe wallpaper |
| `espresso_gauge` | Dual-scale 0–16 BAR analog espresso pressure dial (`espresso_gauge.png`, `fit_front` square face recessed cleanly inside `brass` torus bezel) |
| `glass_clear` / `glass_frosted` | Ultra-clear low-glare showcase & storefront glazing (`alpha=0.045`, `clearcoat=0.0`) / reeded frosted kitchen door & mezzanine clerestory |

---

## 4. Curated Camera Shots (`build_cameras()`)

| Camera Name | Location `(X, Y, Z)` | Target `(X, Y, Z)` | Lens / FOV | Composition Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `Cam_01_Hero_3Quarter_Exterior` | `(-5.10, -6.50, 2.35)` | `(0.10, 1.80, 2.25)` | `35mm / 48°` | Grounded 3/4 street view: limestone plaza, granite curb, brass `"WISH"` inlay, travertine piers, wave awnings, 3D Bezier crests, gable & chimney |
| `Cam_02_Front_Facade_Elevation` | `(0.00, -8.90, 2.40)` | `(0.00, 0.20, 2.40)` | `41mm / 43°` | Full frontage elevation framed by flanking cream limestone garden wing walls |
| `Cam_03_Interior_Counter_Showcase` | `(-2.95, 0.78, 1.56)` | `(0.35, 4.55, 1.36)` | `27mm / 60°` | Hero boutique interior: terrazzo counter, vitrine, behind-counter espresso bar, menu board, shelves, rafters & track lights |
| `Cam_04_Pastry_Vitrine_Closeup` | `(-0.72, 2.08, 1.42)` | `(-0.68, 3.98, 1.20)` | `44mm / 40°` | Full-frame vitrine showcase: lower celebration/petite cakes (`Melon` through `Slices`) and `18.0°` angled upper pastry risers (minimized apron, clear of center post & menu board) |
| `Cam_05_Dollhouse_Cutaway_Iso` | `(-6.10, -6.70, 10.20)` | `(0.30, 3.55, 0.45)` | `33mm / 40°` | Isometric cutaway showcasing full site, espresso bar, counter, vitrine, illuminated kitchen glimpse & café |
| `Cam_06_Cafe_Photospot_Corner` | `(1.10, 1.15, 1.46)` | `(3.45, 3.95, 1.52)` | `31mm / 55°` | Cozy café corner: bistro tables, oak/rattan chairs, tufted banquette, neon sign, drapes, `W★`/`House`, & framed art |
