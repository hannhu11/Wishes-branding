/*
 * WISH Pastry — Master Key Visuals (KV) & Social Media Campaign Builder
 * Adobe Photoshop ExtendScript (.jsx) Companion Script
 * =====================================================================
 * Builds all 9 WISH Pastry campaign deliverables at 300 DPI with genuine
 * editable Adobe Photoshop Layer Groups (Background, Photography,
 * Frames_Ornament, Brand_Logo, Typography, Badges) and live editable
 * Type Layers (AButterflyOnaDaffodil for English display, Epilogue for
 * Vietnamese & editorial sans-serif copy).
 *
 * Run inside Adobe Photoshop CC / CS6+:
 *   File -> Scripts -> Browse... -> Build_KV_Social_In_Photoshop.jsx
 *
 * Asset Roots (auto-resolved relative to this script's repository root):
 *   - Wishes/Hình/Campaign/ & LookBook/
 *   - Wishes/Hình/Catalogue/
 *   - Wishes/logo wish-15.png
 *   - public/assets/packaging/ (V3 Couture Packaging boards)
 *   - blender-wish-store/renders/01_hero_3quarter_exterior.png
 */

#target photoshop
app.bringToFront();

(function () {
    var origRulerUnits = app.preferences.rulerUnits;
    var origTypeUnits = app.preferences.typeUnits;
    var origDialogs = app.displayDialogs;
    app.preferences.rulerUnits = Units.PIXELS;
    app.preferences.typeUnits = TypeUnits.PIXELS;
    app.displayDialogs = DialogModes.NO;

    // -----------------------------------------------------------------------
    // Resolve Workspace Paths
    // -----------------------------------------------------------------------
    var scriptFile = new File($.fileName);
    var outDir = scriptFile.parent;
    var psdDir = new Folder(outDir.fsName + "/psd");
    if (!psdDir.exists) psdDir.create();
    var rootDir = outDir.parent.parent;

    var DIR_CAMPAIGN = rootDir.fsName + "/Wishes/Hình/Campaign/";
    var DIR_LOOKBOOK = DIR_CAMPAIGN + "LookBook/";
    var DIR_CAT = rootDir.fsName + "/Wishes/Hình/Catalogue/";
    var DIR_PKG = rootDir.fsName + "/public/assets/packaging/";
    var DIR_STORE = rootDir.fsName + "/blender-wish-store/renders/";
    var FILE_LOGO = rootDir.fsName + "/Wishes/logo wish-15.png";

    // -----------------------------------------------------------------------
    // Unified V3 Maison Couture Color Palette
    // -----------------------------------------------------------------------
    function hexColor(hex) {
        var c = new SolidColor();
        c.rgb.hexValue = hex.replace("#", "");
        return c;
    }

    var COL = {
        IVORY: hexColor("FAF5F0"),
        WHITE: hexColor("FFFFFF"),
        CREAM: hexColor("FFFBF7"),
        BLUSH: hexColor("FFE8F4"),
        BLUSH_DEEP: hexColor("FFD4EA"),
        AQUA: hexColor("DCF6FC"),
        AQUA_SOFT: hexColor("EDFBFE"),
        BUTTER: hexColor("FFFBE3"),
        BRASS: hexColor("C8A048"),
        BRASS_DARK: hexColor("9A7222"),
        PINK: hexColor("FF2E9B"),
        PINK_DEEP: hexColor("C81473"),
        CYAN_DEEP: hexColor("007284"),
        INK: hexColor("3A241A"),
        COCOA: hexColor("684F43")
    };

    // -----------------------------------------------------------------------
    // Safe Font Resolver (fallback gracefully if PostScript name differs)
    // -----------------------------------------------------------------------
    function resolveFont(candidates, fallback) {
        for (var i = 0; i < candidates.length; i++) {
            try {
                app.fonts.getByName(candidates[i]);
                return candidates[i];
            } catch (e) {}
        }
        return fallback || "ArialMT";
    }

    var FONT = {
        DISPLAY: resolveFont(["AButterflyOnaDaffodil", "AButterflyOnaDaffodil-Regular", "Georgia-Italic"], "Georgia"),
        REG: resolveFont(["Epilogue-Regular", "Epilogue", "HelveticaNeue", "ArialMT"], "ArialMT"),
        MED: resolveFont(["Epilogue-Medium", "Epilogue-Regular", "ArialMT"], "ArialMT"),
        SEMI: resolveFont(["Epilogue-SemiBold", "Epilogue-Bold", "Arial-BoldMT"], "Arial-BoldMT"),
        BOLD: resolveFont(["Epilogue-Bold", "Arial-BoldMT"], "Arial-BoldMT"),
        XBOLD: resolveFont(["Epilogue-ExtraBold", "Epilogue-Bold", "Arial-BoldMT"], "Arial-BoldMT"),
        ITALIC: resolveFont(["Epilogue-SemiBoldItalic", "Epilogue-MediumItalic", "Epilogue-Italic", "Arial-ItalicMT"], "Arial-ItalicMT")
    };

    // -----------------------------------------------------------------------
    // Document & Layer Group Helpers
    // -----------------------------------------------------------------------
    function createMaisonDoc(name, w, h) {
        var doc = app.documents.add(w, h, 300, name, NewDocumentMode.RGB, DocumentFill.TRANSPARENT);
        var groups = {};
        var names = ["Background", "Photography", "Frames_Ornament", "Brand_Logo", "Typography", "Badges"];
        for (var i = 0; i < names.length; i++) {
            var g = doc.layerSets.add();
            g.name = names[i];
            groups[names[i]] = g;
        }
        // Order bottom-to-top: Background at bottom, Badges at top
        for (var j = 1; j < names.length; j++) {
            groups[names[j]].move(groups[names[j - 1]], ElementPlacement.PLACEBEFORE);
        }
        return { doc: doc, groups: groups };
    }

    function fillRectLayer(doc, parentGroup, name, x, y, w, h, color, strokeWidth, strokeColor) {
        var lyr = parentGroup.artLayers.add();
        lyr.name = name;
        doc.activeLayer = lyr;
        doc.selection.select([[x, y], [x + w, y], [x + w, y + h], [x, y + h]]);
        if (color) {
            doc.selection.fill(color, ColorBlendMode.NORMAL, 100, false);
        }
        if (strokeWidth && strokeColor) {
            doc.selection.stroke(strokeColor, strokeWidth, StrokeLocation.INSIDE, ColorBlendMode.NORMAL, 100, false);
        }
        doc.selection.deselect();
        return lyr;
    }

    function placeImageCover(doc, parentGroup, name, filePath, x, y, w, h, containMode) {
        var f = new File(filePath);
        if (!f.exists) {
            // Create clear placeholder frame if optional asset hasn't been generated yet
            return fillRectLayer(doc, parentGroup, name + " (Missing Asset)", x, y, w, h, COL.BLUSH, 2, COL.BRASS);
        }
        var srcDoc = app.open(f);
        var sw = srcDoc.width.as("px");
        var sh = srcDoc.height.as("px");
        var scale = containMode ? Math.min(w / sw, h / sh) : Math.max(w / sw, h / sh);
        var nw = Math.max(1, Math.round(sw * scale));
        var nh = Math.max(1, Math.round(sh * scale));
        srcDoc.resizeImage(UnitValue(nw, "px"), UnitValue(nh, "px"), 300, ResampleMethod.BICUBICSHARPER);
        srcDoc.flatten();
        srcDoc.selection.selectAll();
        srcDoc.selection.copy();
        srcDoc.close(SaveOptions.DONOTSAVECHANGES);

        app.activeDocument = doc;
        doc.activeLayer = parentGroup;
        doc.selection.select([[x, y], [x + w, y], [x + w, y + h], [x, y + h]]);
        var pasted = doc.paste(true); // Paste Into clipped mask bounds!
        pasted.name = name;
        pasted.move(parentGroup, ElementPlacement.INSIDE);
        doc.selection.deselect();
        return pasted;
    }

    function placeLogo(doc, parentGroup, name, x, y, targetW) {
        var f = new File(FILE_LOGO);
        if (!f.exists) return null;
        var srcDoc = app.open(f);
        srcDoc.trim(TrimType.TRANSPARENT, true, true, true, true);
        var sw = srcDoc.width.as("px");
        var sh = srcDoc.height.as("px");
        var targetH = Math.max(1, Math.round((targetW / sw) * sh));
        srcDoc.resizeImage(UnitValue(targetW, "px"), UnitValue(targetH, "px"), 300, ResampleMethod.BICUBICSHARPER);
        srcDoc.selection.selectAll();
        srcDoc.selection.copy();
        srcDoc.close(SaveOptions.DONOTSAVECHANGES);

        app.activeDocument = doc;
        var lyr = doc.paste();
        lyr.name = name;
        lyr.move(parentGroup, ElementPlacement.INSIDE);
        var b = lyr.bounds;
        lyr.translate(x - b[0].as("px"), y - b[1].as("px"));
        return lyr;
    }

    function addTextLayer(doc, parentGroup, name, text, x, y, sizePx, fontName, color, justify, tracking, boxW) {
        var lyr = parentGroup.artLayers.add();
        lyr.kind = LayerKind.TEXT;
        lyr.name = name;
        var ti = lyr.textItem;
        if (boxW && boxW > 0) {
            ti.kind = TextType.PARAGRAPHTEXT;
            ti.width = UnitValue(boxW, "px");
            ti.height = UnitValue(sizePx * 6, "px");
        } else {
            ti.kind = TextType.POINTTEXT;
        }
        ti.font = fontName;
        ti.size = UnitValue(sizePx, "px");
        ti.color = color;
        ti.justification = justify || Justification.LEFT;
        if (tracking) ti.tracking = tracking;
        ti.contents = text;
        ti.position = [UnitValue(x, "px"), UnitValue(y, "px")];
        return lyr;
    }

    function addPillBadge(doc, parentGroup, name, text, cx, cy, w, h, bgColor, txtColor, borderColor, sizePx) {
        var x = Math.round(cx - w / 2);
        var y = Math.round(cy - h / 2);
        fillRectLayer(doc, parentGroup, name + " BG", x, y, w, h, bgColor, borderColor ? 2 : 0, borderColor);
        addTextLayer(doc, parentGroup, name + " Text", text, cx, cy + Math.round(sizePx * 0.35), sizePx, FONT.BOLD, txtColor, Justification.CENTER, 120);
    }

    function saveOutputs(doc, slug) {
        var psdFile = new File(psdDir.fsName + "/" + slug + ".psd");
        var psdOpts = new PhotoshopSaveOptions();
        psdOpts.layers = true;
        psdOpts.embedColorProfile = true;
        psdOpts.maximizeCompatibility = true;
        doc.saveAs(psdFile, psdOpts, true, Extension.LOWERCASE);

        var pngFile = new File(outDir.fsName + "/" + slug + ".png");
        var pngOpts = new PNGSaveOptions();
        pngOpts.compression = 6;
        pngOpts.interlaced = false;
        doc.saveAs(pngFile, pngOpts, true, Extension.LOWERCASE);
        doc.close(SaveOptions.DONOTSAVECHANGES);
    }

    // -----------------------------------------------------------------------
    // 1. KV_01_Hero_Billboard_16x9 (2560 x 1440)
    // -----------------------------------------------------------------------
    function buildKV01() {
        var ctx = createMaisonDoc("KV_01_Hero_Billboard_16x9", 2560, 1440);
        var doc = ctx.doc, g = ctx.groups;
        fillRectLayer(doc, g.Background, "Porcelain Ivory Canvas", 0, 0, 2560, 1440, COL.IVORY);
        fillRectLayer(doc, g.Background, "Gallery Blush Wash", 1078, 0, 1482, 1440, COL.BLUSH);

        placeImageCover(doc, g.Photography, "Hero Pastry Spread W0653", DIR_CAMPAIGN + "W0653.jpg", 1126, 98, 810, 680, false);
        placeImageCover(doc, g.Photography, "Baker Giant Spoon W0404", DIR_CAMPAIGN + "W0404.jpg", 1966, 98, 496, 680, false);
        placeImageCover(doc, g.Photography, "Peeking Baker W0273", DIR_CAMPAIGN + "W0273.jpg", 1126, 812, 810, 528, false);

        fillRectLayer(doc, g.Frames_Ornament, "Editorial Brass Border", 36, 36, 2488, 1368, null, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "Heritage Card Aqua", 1966, 812, 496, 528, COL.AQUA_SOFT, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "Hero Frame Brass", 1118, 90, 826, 696, null, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "Baker Frame Brass", 1958, 90, 512, 696, null, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "Peek Frame Brass", 1118, 804, 826, 544, null, 3, COL.BRASS);

        placeLogo(doc, g.Brand_Logo, "WISH Signature Wordmark", 120, 212, 410);

        addTextLayer(doc, g.Typography, "Masthead Left", "MAISON WISH PATISSERIE", 120, 122, 20, FONT.SEMI, COL.COCOA, Justification.LEFT, 220);
        addTextLayer(doc, g.Typography, "Masthead Right", "CAMPAIGN 2026", 1016, 122, 20, FONT.SEMI, COL.BRASS_DARK, Justification.RIGHT, 200);
        addTextLayer(doc, g.Typography, "Headline Line 1", "Make a Wish.", 118, 598, 122, FONT.DISPLAY, COL.INK, Justification.LEFT);
        addTextLayer(doc, g.Typography, "Headline Line 2", "Take a Bite.", 118, 742, 122, FONT.DISPLAY, COL.PINK_DEEP, Justification.LEFT);
        addTextLayer(doc, g.Typography, "Subtitle", "The Sweet Revenge of an Adult", 120, 916, 36, FONT.ITALIC, COL.CYAN_DEEP, Justification.LEFT);
        addTextLayer(doc, g.Typography, "Brand Story Copy", "Không cần chờ một dịp đặc biệt để tự thưởng cho chính mình. Mỗi chiếc bánh kem nghệ thuật và bánh nướng tại WISH đều được làm thủ công mới mỗi sáng — ít đường, không hương liệu nhân tạo.", 120, 970, 25, FONT.REG, COL.COCOA, Justification.LEFT, 0, 880);
        addTextLayer(doc, g.Typography, "Footer URL", "wishesvn.store   •   @wish.bake", 120, 1326, 24, FONT.BOLD, COL.INK, Justification.LEFT);
        addTextLayer(doc, g.Typography, "Footer Hours", "08:00 – 21:00 Daily  •  Gò Vấp", 1016, 1326, 22, FONT.MED, COL.COCOA, Justification.RIGHT);
        addTextLayer(doc, g.Typography, "Seal Year", "EST. 2026\rGO VAP • SAIGON", 2214, 1010, 34, FONT.BOLD, COL.INK, Justification.CENTER, 120);
        addTextLayer(doc, g.Typography, "Seal Craft", "ARTISANAL SWEETCORE\rHandcrafted Fresh Daily", 2214, 1200, 20, FONT.SEMI, COL.CYAN_DEEP, Justification.CENTER, 100);

        addPillBadge(doc, g.Badges, "Est 2026 Pill", "EST. 2026  •  PHAN HUY ÍCH, GÒ VẤP, HCMC", 390, 1196, 540, 46, COL.BLUSH, COL.PINK_DEEP, COL.BRASS, 18);
        saveOutputs(doc, "KV_01_Hero_Billboard_16x9");
    }

    // -----------------------------------------------------------------------
    // 2. KV_02_POSM_Standee_4x5 (1600 x 2000)
    // -----------------------------------------------------------------------
    function buildKV02() {
        var ctx = createMaisonDoc("KV_02_POSM_Standee_4x5", 1600, 2000);
        var doc = ctx.doc, g = ctx.groups;
        fillRectLayer(doc, g.Background, "Blush Outer Mat", 0, 0, 1600, 2000, COL.BLUSH);
        fillRectLayer(doc, g.Background, "Porcelain Ivory Card", 60, 60, 1480, 1880, COL.IVORY, 3, COL.BRASS);

        placeImageCover(doc, g.Photography, "LookBook Model W0741", DIR_LOOKBOOK + "W0741.jpg", 122, 392, 810, 1040, false);
        placeImageCover(doc, g.Photography, "Dessert Table W0688", DIR_CAMPAIGN + "W0688.jpg", 974, 392, 504, 368, false);
        placeImageCover(doc, g.Photography, "Melon Cheesecake Macro", DIR_CAT + "BÁNH KEM - BÁNH SINH NHẬT/Melon Cheesecake _ ⌀18cm.jpg", 974, 796, 504, 310, false);

        fillRectLayer(doc, g.Frames_Ornament, "Model Brass Frame", 114, 384, 826, 1056, null, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "CutIn 1 Brass Frame", 968, 386, 516, 380, null, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "CutIn 2 Brass Frame", 968, 790, 516, 322, null, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "Tasting Notes Card", 974, 1142, 504, 290, COL.CREAM, 3, COL.BRASS);

        placeLogo(doc, g.Brand_Logo, "WISH Standee Logo", 622, 152, 356);

        addTextLayer(doc, g.Typography, "Brow", "ATELIER DE PATISSERIE  •  SAIGON  •  EST. 2026", 800, 130, 19, FONT.SEMI, COL.COCOA, Justification.CENTER, 200);
        addTextLayer(doc, g.Typography, "Subheadline", "Wish for Every Sweet Moment", 800, 360, 27, FONT.ITALIC, COL.CYAN_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Tasting Header", "TASTING NOTES", 1226, 1188, 20, FONT.BOLD, COL.BRASS_DARK, Justification.CENTER, 180);
        addTextLayer(doc, g.Typography, "Tasting Body", "• Melon Soda Mousse & Velvety Cream Cheese\r• Signature Banoffee Banana Caramel & Cocoa\r• Low Sugar • Fresh Baked Every Morning", 1010, 1236, 18, FONT.REG, COL.INK, Justification.LEFT, 0, 440);
        addTextLayer(doc, g.Typography, "Display Quote", "Make a Wish. Take a Bite.", 800, 1564, 82, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Vietnamese Quote", "Tự trao cho mình những niềm vui ngọt ngào mà tuổi thơ từng phải chờ đợi.", 800, 1626, 24, FONT.MED, COL.COCOA, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Boutique Footer", "FLAGSHIP BOUTIQUE — Phan Huy Ích, Gò Vấp, TP. Hồ Chí Minh\r08:00 – 21:00 Daily  •  wishesvn.store  •  @wish.bake", 130, 1770, 22, FONT.SEMI, COL.INK, Justification.LEFT, 0, 1020);
        addPillBadge(doc, g.Badges, "QR Callout", "WISHESVN.STORE", 1390, 1800, 200, 50, COL.INK, COL.WHITE, COL.BRASS, 16);
        saveOutputs(doc, "KV_02_POSM_Standee_4x5");
    }

    // -----------------------------------------------------------------------
    // 3. KV_03_Flagship_Square_1x1 (2048 x 2048)
    // -----------------------------------------------------------------------
    function buildKV03() {
        var ctx = createMaisonDoc("KV_03_Flagship_Square_1x1", 2048, 2048);
        var doc = ctx.doc, g = ctx.groups;
        fillRectLayer(doc, g.Background, "Porcelain Ivory Canvas", 0, 0, 2048, 2048, COL.IVORY);
        fillRectLayer(doc, g.Background, "Left Card Surface", 156, 486, 824, 1020, COL.WHITE, 3, COL.BRASS);
        fillRectLayer(doc, g.Background, "Right Card Surface", 1068, 486, 824, 1020, COL.WHITE, 3, COL.BRASS);

        placeImageCover(doc, g.Photography, "Melon Cheesecake 18cm", DIR_CAT + "BÁNH KEM - BÁNH SINH NHẬT/Melon Cheesecake _ ⌀18cm.jpg", 180, 510, 776, 700, false);
        placeImageCover(doc, g.Photography, "Signature Banoffee 20cm", DIR_CAT + "BÁNH KEM - BÁNH SINH NHẬT/Signature Banoffee _ ⌀20cm.jpg", 1092, 510, 776, 700, false);

        fillRectLayer(doc, g.Frames_Ornament, "Outer Brass Border", 54, 54, 1940, 1940, null, 3, COL.BRASS);
        placeLogo(doc, g.Brand_Logo, "WISH Crown Wordmark", 839, 142, 370);

        addTextLayer(doc, g.Typography, "Collection Brow", "FLAGSHIP CELEBRATION COLLECTION  •  EST. 2026", 1024, 118, 22, FONT.SEMI, COL.CYAN_DEEP, Justification.CENTER, 220);
        addTextLayer(doc, g.Typography, "Title", "Signature Celebration Cakes", 1024, 434, 92, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Left Name", "Melon Cheesecake", 568, 1296, 58, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Left Price", "ø18cm   •   450.000đ", 568, 1362, 34, FONT.XBOLD, COL.PINK_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Right Name", "Signature Banoffee", 1480, 1296, 58, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Right Price", "ø20cm   •   400.000đ", 1480, 1362, 34, FONT.XBOLD, COL.PINK_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Slogan", "Make a Wish. Take a Bite.", 1024, 1696, 84, FONT.DISPLAY, COL.PINK_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Footer", "wishesvn.store  •  @wish.bake  •  Phan Huy Ích, Gò Vấp, HCMC  •  08:00 – 21:00", 1024, 1904, 24, FONT.SEMI, COL.COCOA, Justification.CENTER);

        addPillBadge(doc, g.Badges, "Badge Left", "NEW IN  •  01", 568, 524, 210, 42, COL.CYAN_DEEP, COL.WHITE, null, 17);
        addPillBadge(doc, g.Badges, "Badge Right", "SIGNATURE  •  02", 1480, 524, 240, 42, COL.PINK_DEEP, COL.WHITE, null, 17);
        saveOutputs(doc, "KV_03_Flagship_Square_1x1");
    }

    // -----------------------------------------------------------------------
    // 4. SOCIAL_01_Brand_Manifesto_4x5 (1080 x 1350)
    // -----------------------------------------------------------------------
    function buildSocial01() {
        var ctx = createMaisonDoc("SOCIAL_01_Brand_Manifesto_4x5", 1080, 1350);
        var doc = ctx.doc, g = ctx.groups;
        fillRectLayer(doc, g.Background, "Porcelain Ivory Canvas", 0, 0, 1080, 1350, COL.IVORY);
        fillRectLayer(doc, g.Background, "Top Blush Ribbon", 0, 0, 1080, 20, COL.BLUSH_DEEP);
        fillRectLayer(doc, g.Background, "Bottom Blush Ribbon", 0, 1330, 1080, 20, COL.BLUSH_DEEP);

        placeImageCover(doc, g.Photography, "Baker Making A Wish W0565", DIR_CAMPAIGN + "W0565.jpg", 92, 152, 896, 686, false);
        fillRectLayer(doc, g.Frames_Ornament, "Editorial Brass Border", 34, 34, 1012, 1282, null, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "Hero Brass Frame", 84, 144, 912, 702, null, 3, COL.BRASS);
        placeLogo(doc, g.Brand_Logo, "WISH Header Wordmark", 86, 56, 172);

        addTextLayer(doc, g.Typography, "Series Tag", "BRAND MANIFESTO  •  01", 994, 98, 18, FONT.SEMI, COL.COCOA, Justification.RIGHT, 160);
        addTextLayer(doc, g.Typography, "Quote Line 1", "Don't wait for a special occasion.", 540, 954, 60, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Quote Line 2", "Make every Tuesday a Wish.", 540, 1044, 68, FONT.DISPLAY, COL.PINK_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "VN Insight", "Bạn không cần một lý do để tự thưởng cho bản thân.\rHãy ăn bánh khi vui, khi mệt, hay đơn giản chỉ là lúc thèm.", 540, 1164, 22, FONT.REG, COL.COCOA, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Footer", "wishesvn.store  •  @wish.bake  •  Gò Vấp, HCMC", 540, 1292, 19, FONT.BOLD, COL.INK, Justification.CENTER);

        addPillBadge(doc, g.Badges, "Sweet Revenge Pill", "THE SWEET REVENGE OF AN ADULT", 540, 840, 440, 44, COL.CREAM, COL.PINK_DEEP, COL.BRASS, 17);
        saveOutputs(doc, "SOCIAL_01_Brand_Manifesto_4x5");
    }

    // -----------------------------------------------------------------------
    // 5. SOCIAL_02_CatCake_Menu_4x5 (1080 x 1350)
    // -----------------------------------------------------------------------
    function buildSocial02() {
        var ctx = createMaisonDoc("SOCIAL_02_CatCake_Menu_4x5", 1080, 1350);
        var doc = ctx.doc, g = ctx.groups;
        fillRectLayer(doc, g.Background, "Porcelain Ivory Canvas", 0, 0, 1080, 1350, COL.IVORY);
        fillRectLayer(doc, g.Frames_Ornament, "Outer Brass Border", 34, 34, 1012, 1282, null, 2, COL.BRASS);
        placeLogo(doc, g.Brand_Logo, "WISH Menu Logo", 462, 54, 156);

        var items = [
            { name: "Melon Cheesecake", meta: "Celebration Cake • ø18cm", price: "450.000đ", tag: "NEW IN", col: COL.CYAN_DEEP, file: DIR_CAT + "BÁNH KEM - BÁNH SINH NHẬT/Melon Cheesecake _ ⌀18cm.jpg" },
            { name: "Signature Banoffee", meta: "Celebration Cake • ø20cm", price: "400.000đ", tag: "SIGNATURE", col: COL.PINK_DEEP, file: DIR_CAT + "BÁNH KEM - BÁNH SINH NHẬT/Signature Banoffee _ ⌀20cm.jpg" },
            { name: "Banoffee Tux Cat", meta: "Petite Cake • ø10cm", price: "280.000đ", tag: "PETITE", col: COL.BRASS_DARK, file: DIR_CAT + "BÁNH KEM NHỎ/Banoffee tux cat _ ⌀10cm.jpg" },
            { name: "Mewi Cheesecake", meta: "Petite Cake • ø12cm", price: "300.000đ", tag: "NEW IN", col: COL.CYAN_DEEP, file: DIR_CAT + "BÁNH KEM NHỎ/Mewi Cheesecake _ ⌀12cm.jpg" }
        ];
        var cw = 446, ch = 444, gx0 = 80, gy0 = 262, gap = 28;
        for (var i = 0; i < 4; i++) {
            var r = Math.floor(i / 2), c = i % 2;
            var x = gx0 + c * (cw + gap), y = gy0 + r * (ch + gap);
            fillRectLayer(doc, g.Background, "Card " + (i + 1) + " BG", x, y, cw, ch, COL.WHITE, 2, COL.BRASS);
            placeImageCover(doc, g.Photography, items[i].name, items[i].file, x + 14, y + 14, cw - 28, 272, false);
            addTextLayer(doc, g.Typography, items[i].name + " Title", items[i].name, x + cw / 2, y + 328, 26, FONT.BOLD, COL.INK, Justification.CENTER);
            addTextLayer(doc, g.Typography, items[i].name + " Meta", items[i].meta, x + cw / 2, y + 362, 18, FONT.REG, COL.COCOA, Justification.CENTER);
            addTextLayer(doc, g.Typography, items[i].name + " Price", items[i].price, x + cw / 2, y + 408, 30, FONT.XBOLD, COL.PINK_DEEP, Justification.CENTER);
            addPillBadge(doc, g.Badges, items[i].name + " Tag", items[i].tag, x + 84, y + 40, 120, 30, items[i].col, COL.WHITE, null, 13);
        }

        addTextLayer(doc, g.Typography, "Header Title", "Signature Cat Cakes", 540, 196, 66, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Header Sub", "Bánh kem tạo hình thủ công  •  Ít đường, không hương liệu nhân tạo", 540, 236, 20, FONT.MED, COL.CYAN_DEEP, Justification.CENTER);
        fillRectLayer(doc, g.Frames_Ornament, "Footer Bar", 80, 1206, 920, 90, COL.BLUSH, 2, COL.BRASS);
        addTextLayer(doc, g.Typography, "Delivery Note", "Đặt trước 2 ngày  •  Giao 12km từ WISH Gò Vấp (<10km: 30k | 10-12km: 50k)\rwishesvn.store   •   @wish.bake   •   08:00 – 21:00", 540, 1244, 19, FONT.SEMI, COL.INK, Justification.CENTER);
        saveOutputs(doc, "SOCIAL_02_CatCake_Menu_4x5");
    }

    // -----------------------------------------------------------------------
    // 6. SOCIAL_03_Couture_Packaging_Unboxing_4x5 (1080 x 1350)
    // -----------------------------------------------------------------------
    function buildSocial03() {
        var ctx = createMaisonDoc("SOCIAL_03_Couture_Packaging_Unboxing_4x5", 1080, 1350);
        var doc = ctx.doc, g = ctx.groups;
        fillRectLayer(doc, g.Background, "Porcelain Ivory Canvas", 0, 0, 1080, 1350, COL.IVORY);
        fillRectLayer(doc, g.Frames_Ornament, "Outer Brass Border", 34, 34, 1012, 1282, null, 2, COL.BRASS);
        placeLogo(doc, g.Brand_Logo, "WISH Packaging Logo", 462, 52, 156);

        fillRectLayer(doc, g.Background, "Size L Card", 80, 242, 920, 424, COL.WHITE, 2, COL.BRASS);
        fillRectLayer(doc, g.Background, "Size M Card", 80, 690, 448, 302, COL.WHITE, 2, COL.BRASS);
        fillRectLayer(doc, g.Background, "Size S/XS Card", 552, 690, 448, 302, COL.WHITE, 2, COL.BRASS);
        fillRectLayer(doc, g.Background, "Star Spoon Card", 80, 1016, 920, 214, COL.WHITE, 2, COL.BRASS);

        placeImageCover(doc, g.Photography, "V3 Size L House Box", DIR_PKG + "packaging-size-l.png", 92, 254, 896, 362, true);
        placeImageCover(doc, g.Photography, "V3 Size M Sleeve", DIR_PKG + "packaging-size-m.png", 90, 700, 428, 244, true);
        placeImageCover(doc, g.Photography, "V3 Size S & XS", DIR_PKG + "packaging-size-s-xs.png", 562, 700, 428, 244, true);
        placeImageCover(doc, g.Photography, "V3 Embossed Star Spoon", DIR_PKG + "gift-star-spoon.png", 92, 1028, 376, 190, true);

        addTextLayer(doc, g.Typography, "Title", "Couture Maison Packaging", 540, 188, 62, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Subtitle", "Hệ thống bao bì thủ công  •  Porcelain Ivory, Blush Pearl & Champagne Foil", 540, 224, 19, FONT.MED, COL.CYAN_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Size L Cap", "SIZE L  •  COUTURE HOUSE CAKE BOX (24x24x18 cm)", 102, 648, 17, FONT.BOLD, COL.INK, Justification.LEFT);
        addTextLayer(doc, g.Typography, "Size M Cap", "SIZE M  •  PASTRY TRAY & SLEEVE", 98, 974, 16, FONT.BOLD, COL.INK, Justification.LEFT);
        addTextLayer(doc, g.Typography, "Size S Cap", "SIZE S & XS  •  CUBE & GIFT BAG", 570, 974, 16, FONT.BOLD, COL.INK, Justification.LEFT);
        addTextLayer(doc, g.Typography, "Spoon Title", "Embossed Star Spoon", 490, 1094, 42, FONT.DISPLAY, COL.INK, Justification.LEFT);
        addTextLayer(doc, g.Typography, "Spoon Copy", "Thìa thép không gỉ dập nổi biểu tượng ngôi sao WISH, kèm túi nhung hồng pastel & tem niêm phong ánh kim.", 490, 1126, 18, FONT.REG, COL.COCOA, Justification.LEFT, 0, 480);
        addTextLayer(doc, g.Typography, "Footer", "Handcrafted Fresh Daily  •  Best Enjoyed Within 48 Hours  •  wishesvn.store", 540, 1296, 18, FONT.SEMI, COL.PINK_DEEP, Justification.CENTER);

        addPillBadge(doc, g.Badges, "Badge L", "HERO • SIZE L", 174, 276, 148, 30, COL.PINK_DEEP, COL.WHITE, null, 13);
        addPillBadge(doc, g.Badges, "Badge M", "SIZE M", 148, 722, 96, 30, COL.CYAN_DEEP, COL.WHITE, null, 13);
        addPillBadge(doc, g.Badges, "Badge S", "SIZE S / XS", 634, 722, 126, 30, COL.BRASS_DARK, COL.WHITE, null, 13);
        saveOutputs(doc, "SOCIAL_03_Couture_Packaging_Unboxing_4x5");
    }

    // -----------------------------------------------------------------------
    // 7. SOCIAL_04_WishClub_Loyalty_1x1 (1200 x 1200)
    // -----------------------------------------------------------------------
    function buildSocial04() {
        var ctx = createMaisonDoc("SOCIAL_04_WishClub_Loyalty_1x1", 1200, 1200);
        var doc = ctx.doc, g = ctx.groups;
        fillRectLayer(doc, g.Background, "Porcelain Ivory Canvas", 0, 0, 1200, 1200, COL.IVORY);
        fillRectLayer(doc, g.Background, "Ode to Wish Card", 78, 374, 504, 628, COL.WHITE, 3, COL.CYAN_DEEP);
        fillRectLayer(doc, g.Background, "Ode Header Tint", 78, 374, 504, 186, COL.AQUA);
        fillRectLayer(doc, g.Background, "Wish-Chu Card", 618, 374, 504, 628, COL.CREAM, 4, COL.BRASS);
        fillRectLayer(doc, g.Background, "Chu Header Tint", 618, 374, 504, 186, COL.BLUSH);

        placeImageCover(doc, g.Photography, "Member Vignette W0625", DIR_CAMPAIGN + "W0625.jpg", 96, 1034, 92, 92, false);
        fillRectLayer(doc, g.Frames_Ornament, "Outer Brass Border", 34, 34, 1132, 1132, null, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "Bottom Info Frame", 78, 1020, 1044, 120, null, 2, COL.BRASS);
        placeLogo(doc, g.Brand_Logo, "WISH Club Logo", 515, 56, 170);

        addTextLayer(doc, g.Typography, "Title", "Wish Club", 600, 214, 82, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Subtitle", "Chương trình Khách Hàng Thân Thiết  •  Tích điểm & Đổi quà WISH", 600, 254, 21, FONT.MED, COL.COCOA, Justification.CENTER);

        addTextLayer(doc, g.Typography, "Ode Title", "Ode to Wish", 330, 480, 56, FONT.DISPLAY, COL.CYAN_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Ode Req", "Tích lũy dưới 2.000.000đ hoặc 200 điểm", 330, 526, 18, FONT.SEMI, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Ode KPI", "10% OFF", 330, 650, 52, FONT.XBOLD, COL.CYAN_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Ode Perks", "• Tặng 10% OFF cho hóa đơn đầu tiên\r• Nhận voucher sinh nhật 50.000đ\r• Tích điểm mọi hóa đơn bánh kem & bánh ngọt\r• Đăng ký tự động bằng số điện thoại chính chủ", 118, 744, 19, FONT.MED, COL.INK, Justification.LEFT, 0, 430);

        addTextLayer(doc, g.Typography, "Chu Title", "Wish-Chu", 870, 480, 56, FONT.DISPLAY, COL.PINK_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Chu Req", "Tích lũy từ 5.000.000đ hoặc 400 điểm", 870, 526, 18, FONT.SEMI, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Chu KPI", "25% OFF", 870, 650, 52, FONT.XBOLD, COL.PINK_DEEP, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Chu Perks", "• Quà lên hạng: 25% OFF 1 hóa đơn (tối đa 100k)\r• Nhận voucher sinh nhật 100.000đ\r• Ưu tiên nhận tin bánh mới & ưu đãi WISH\r• Quy đổi điểm nhận merchandise độc quyền", 658, 744, 19, FONT.MED, COL.INK, Justification.LEFT, 0, 430);

        addTextLayer(doc, g.Typography, "Footer Info", "Tự động kích hoạt bằng số điện thoại ngay hóa đơn đầu tiên  •  wishesvn.store  •  @wish.bake", 210, 1086, 19, FONT.SEMI, COL.INK, Justification.LEFT, 0, 890);

        addPillBadge(doc, g.Badges, "Points Rate Banner", "10.000đ  =  1 POINT   •   ĐỔI QUÀ & NÂNG HẠNG", 600, 308, 660, 54, COL.INK, COL.BUTTER, COL.BRASS, 20);
        addPillBadge(doc, g.Badges, "Tier 01 Pill", "TIER 01  •  WELCOME", 330, 398, 224, 32, COL.CYAN_DEEP, COL.WHITE, null, 14);
        addPillBadge(doc, g.Badges, "Tier 02 Pill", "TIER 02  •  VIP MEMBER", 870, 398, 240, 32, COL.PINK_DEEP, COL.WHITE, null, 14);
        saveOutputs(doc, "SOCIAL_04_WishClub_Loyalty_1x1");
    }

    // -----------------------------------------------------------------------
    // 8. SOCIAL_05_GoVap_Boutique_Invite_4x5 (1080 x 1350)
    // -----------------------------------------------------------------------
    function buildSocial05() {
        var ctx = createMaisonDoc("SOCIAL_05_GoVap_Boutique_Invite_4x5", 1080, 1350);
        var doc = ctx.doc, g = ctx.groups;
        fillRectLayer(doc, g.Background, "Porcelain Ivory Canvas", 0, 0, 1080, 1350, COL.IVORY);
        fillRectLayer(doc, g.Background, "Top Awning Band", 0, 0, 1080, 38, COL.BLUSH_DEEP);

        placeImageCover(doc, g.Photography, "3D Flagship Exterior", DIR_STORE + "01_hero_3quarter_exterior.png", 72, 316, 936, 624, false);

        fillRectLayer(doc, g.Frames_Ornament, "Outer Brass Border", 36, 36, 1008, 1278, null, 2, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "Render Brass Frame", 64, 308, 952, 640, null, 3, COL.BRASS);
        fillRectLayer(doc, g.Frames_Ornament, "Invite Info Card", 72, 978, 936, 248, COL.CREAM, 3, COL.BRASS);
        placeLogo(doc, g.Brand_Logo, "WISH Flagship Logo", 446, 92, 188);

        addTextLayer(doc, g.Typography, "Brow", "FLAGSHIP BOUTIQUE REVEAL  •  SAIGON", 540, 74, 17, FONT.SEMI, COL.CYAN_DEEP, Justification.CENTER, 200);
        addTextLayer(doc, g.Typography, "Title", "Visit Our Go Vap Boutique", 540, 248, 62, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Subtitle", "Góc tiệm bánh thủ công Parisian-Seoul Sweetcore giữa lòng Gò Vấp", 540, 286, 21, FONT.ITALIC, COL.COCOA, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Address", "BOUTIQUE ADDRESS\rPhan Huy Ích, Gò Vấp\rTP. Hồ Chí Minh, Việt Nam", 116, 1036, 22, FONT.BOLD, COL.INK, Justification.LEFT, 0, 390);
        addTextLayer(doc, g.Typography, "Hours", "OPENING HOURS\r08:00 – 21:00 Daily\rDine-in • Takeaway • 12km Delivery", 584, 1036, 22, FONT.BOLD, COL.INK, Justification.LEFT, 0, 390);
        addTextLayer(doc, g.Typography, "Footer", "wishesvn.store   •   @wish.bake   •   wishbake@gmail.com", 540, 1284, 20, FONT.BOLD, COL.INK, Justification.CENTER);

        addPillBadge(doc, g.Badges, "Preview Tag", "FLAGSHIP EXTERIOR  •  EST. 2026", 240, 350, 296, 32, COL.IVORY, COL.INK, COL.BRASS, 13);
        addPillBadge(doc, g.Badges, "Hours Pill", "OPEN DAILY 08:00 – 21:00", 864, 906, 250, 32, COL.PINK_DEEP, COL.WHITE, null, 13);
        saveOutputs(doc, "SOCIAL_05_GoVap_Boutique_Invite_4x5");
    }

    // -----------------------------------------------------------------------
    // 9. SOCIAL_06_Story_DailyBakes_9x16 (1080 x 1920)
    // -----------------------------------------------------------------------
    function buildSocial06() {
        var ctx = createMaisonDoc("SOCIAL_06_Story_DailyBakes_9x16", 1080, 1920);
        var doc = ctx.doc, g = ctx.groups;
        fillRectLayer(doc, g.Background, "Porcelain Ivory Canvas", 0, 0, 1080, 1920, COL.IVORY);
        fillRectLayer(doc, g.Frames_Ornament, "Outer Brass Border", 36, 36, 1008, 1848, null, 2, COL.BRASS);
        placeLogo(doc, g.Brand_Logo, "WISH Story Wordmark", 428, 204, 224);

        var items = [
            { idx: "01", title: "Cinnamon Roll", price: "55k  •  55.000đ", desc: "Bánh cuộn quế mềm xốp, nhân kem cacao–quế thơm ấm, phủ glaze đường.", file: DIR_CAT + "BÁNH NƯỚNG/Cinnamon Roll.jpg", left: true },
            { idx: "02", title: "Signature Tart", price: "45k  •  Combo 3: 120k", desc: "Vỏ puff pastry giòn xốp ít đường. 3 vị: Ube, Kem trứng & Socola.", file: DIR_CAT + "BÁNH NƯỚNG/Tart.jpg", left: false },
            { idx: "03", title: "Wishes Cookie", price: "120k / hộp 6  (Lẻ 25k)", desc: "Bánh quy bơ thủ công ngoài giòn trong dẻo mềm với 6 mẫu tạo hình.", file: DIR_CAT + "BÁNH NƯỚNG/Wishes Cookie.jpg", left: true }
        ];
        for (var i = 0; i < 3; i++) {
            var y = 488 + i * 378;
            fillRectLayer(doc, g.Background, "Bake Card " + (i + 1), 78, y, 924, 340, COL.WHITE, 3, COL.BRASS);
            var px = items[i].left ? 96 : 646;
            var tx = items[i].left ? 464 : 114;
            placeImageCover(doc, g.Photography, items[i].title, items[i].file, px, y + 18, 338, 304, false);
            addTextLayer(doc, g.Typography, items[i].title + " Name", items[i].title, tx, y + 108, 52, FONT.DISPLAY, COL.INK, Justification.LEFT);
            addTextLayer(doc, g.Typography, items[i].title + " Desc", items[i].desc, tx, y + 140, 20, FONT.REG, COL.COCOA, Justification.LEFT, 0, 480);
            addTextLayer(doc, g.Typography, items[i].title + " Price", items[i].price, tx, y + 294, 32, FONT.XBOLD, COL.PINK_DEEP, Justification.LEFT);
        }

        addTextLayer(doc, g.Typography, "Story Title", "Fresh Morning Bakes", 540, 392, 74, FONT.DISPLAY, COL.INK, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Story Sub", "Nướng mới mỗi sáng  •  Ít đường, không chất bảo quản", 540, 426, 22, FONT.MED, COL.COCOA, Justification.CENTER);
        addTextLayer(doc, g.Typography, "Story Footer", "Phan Huy Ích, Gò Vấp  •  08:00 – 21:00 Daily  •  @wish.bake", 540, 1804, 21, FONT.SEMI, COL.COCOA, Justification.CENTER);

        addPillBadge(doc, g.Badges, "Morning Tag", "BAKED FRESH EVERY MORNING  •  08:00 AM", 540, 162, 520, 42, COL.AQUA, COL.CYAN_DEEP, COL.BRASS, 16);
        addPillBadge(doc, g.Badges, "Story CTA", "ORDER FRESH NOW  •  WISHESVN.STORE", 540, 1710, 620, 66, COL.PINK_DEEP, COL.WHITE, COL.BRASS, 22);
        saveOutputs(doc, "SOCIAL_06_Story_DailyBakes_9x16");
    }

    // Execute all 9 deliverables
    buildKV01();
    buildKV02();
    buildKV03();
    buildSocial01();
    buildSocial02();
    buildSocial03();
    buildSocial04();
    buildSocial05();
    buildSocial06();

    app.preferences.rulerUnits = origRulerUnits;
    app.preferences.typeUnits = origTypeUnits;
    app.displayDialogs = origDialogs;
    alert("WISH Pastry KV & Social Media Suite (9 PNGs + 9 Layered PSDs) generated successfully!");
})();
