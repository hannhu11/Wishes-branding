#target photoshop
/*
 * ============================================================================
 * WISH PASTRY — COUTURE PACKAGING SYSTEM V3 (Adobe Photoshop ExtendScript)
 * ============================================================================
 * Reconstructs all 6 Couture Packaging V3 Presentation Boards (2400x1350 @ 300 DPI)
 * inside Adobe Photoshop CC / CS6+ with:
 *   - Named LayerSets (Background_Paper, Artwork_Dielines, Foil_and_Brand_Marks,
 *     Typography_and_Specs)
 *   - Exact V3 Haute Pâtisserie Sweetcore Maison Color Swatches
 *   - Bleed, Margin & Masthead Guides
 *   - Editable Live Photoshop TextLayers (Epilogue / AButterflyOnaDaffodil)
 *   - Automated placement of 300 DPI standalone sheets & verified WISH brand logo
 *   - Automatic PSD + PNG export into ./psd/ and ./exports_ps/
 *
 * Usage:
 *   In Adobe Photoshop: File -> Scripts -> Browse -> Build_Packaging_In_Photoshop.jsx
 * ============================================================================
 */

app.bringToFront();

(function () {
    var origRulerUnits = app.preferences.rulerUnits;
    var origTypeUnits = app.preferences.typeUnits;
    app.preferences.rulerUnits = Units.PIXELS;
    app.preferences.typeUnits = TypeUnits.POINTS;

    var SCRIPT_DIR = File($.fileName).parent;
    var PROJECT_ROOT = SCRIPT_DIR.parent.parent;
    var SHEETS_DIR = new Folder(SCRIPT_DIR.fsName + "/sheets");
    var PSD_OUT_DIR = new Folder(SCRIPT_DIR.fsName + "/psd");
    var PNG_OUT_DIR = new Folder(SCRIPT_DIR.fsName + "/exports_ps");
    var LOGO_FILE = new File(PROJECT_ROOT.fsName + "/Wishes/logo wish-15.png");

    if (!PSD_OUT_DIR.exists) PSD_OUT_DIR.create();
    if (!PNG_OUT_DIR.exists) PNG_OUT_DIR.create();

    // Official V3 Haute Pâtisserie Palette
    var COLORS = {
        ivory:       [250, 245, 240], // #FAF5F0 Soft Porcelain Ivory
        alabaster:   [255, 251, 247], // #FFFBF7 Warm Alabaster
        blush:       [255, 229, 243], // #FFE5F3 Blush Pearl
        aqua:        [217, 246, 252], // #D9F6FC Whisper Aqua
        buttercream: [255, 252, 228], // #FFFCE4 Buttercream
        magenta:     [255,  46, 155], // #FF2E9B Wishes Magenta
        roseDeep:    [217,  30, 124], // #D91E7C Deep Couture Rose
        cyanDeep:    [  0, 122, 140], // #007A8C Deep Parisian Teal
        gold:        [200, 160,  72], // #C8A048 Champagne Brass Foil
        espresso:    [ 67,  42,  30], // #432A1E Dark Espresso Ink
        taupe:       [122,  99,  86]  // #7A6356 Warm Taupe
    };

    function rgbColor(arr) {
        var c = new SolidColor();
        c.rgb.red = arr[0];
        c.rgb.green = arr[1];
        c.rgb.blue = arr[2];
        return c;
    }

    function fillLayer(doc, colorArr) {
        doc.selection.selectAll();
        doc.selection.fill(rgbColor(colorArr));
        doc.selection.deselect();
    }

    function fillRect(doc, x0, y0, x1, y1, colorArr) {
        var region = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
        doc.selection.select(region);
        doc.selection.fill(rgbColor(colorArr));
        doc.selection.deselect();
    }

    function strokeRect(doc, x0, y0, x1, y1, colorArr, widthPx) {
        var region = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
        doc.selection.select(region);
        doc.selection.stroke(rgbColor(colorArr), widthPx, StrokeLocation.INSIDE);
        doc.selection.deselect();
    }

    function addTextLayer(container, name, contents, x, y, sizePt, colorArr, fontName) {
        var lyr = container.artLayers.add();
        lyr.kind = LayerKind.TEXT;
        lyr.name = name;
        var ti = lyr.textItem;
        ti.contents = contents;
        ti.position = [x, y];
        ti.size = UnitValue(sizePt, "pt");
        ti.color = rgbColor(colorArr);
        try {
            ti.font = fontName;
        } catch (e) {
            ti.font = "ArialMT";
        }
        return lyr;
    }

    function placeSmartFile(doc, fileObj, targetLayerSet, layerName, x, y, targetW, targetH) {
        if (!fileObj.exists) return null;
        var desc = new ActionDescriptor();
        desc.putPath(charIDToTypeID("null"), fileObj);
        desc.putEnumerated(charIDToTypeID("FTcs"), charIDToTypeID("QCSt"), charIDToTypeID("Qcsa"));
        executeAction(charIDToTypeID("Plc "), desc, DialogModes.NO);

        var placed = doc.activeLayer;
        placed.name = layerName;
        placed.move(targetLayerSet, ElementPlacement.INSIDE);

        var bounds = placed.bounds;
        var curW = bounds[2].as("px") - bounds[0].as("px");
        var curH = bounds[3].as("px") - bounds[1].as("px");
        if (curW > 0 && curH > 0 && (targetW > 0 || targetH > 0)) {
            var scale = 100.0;
            if (targetW > 0 && targetH > 0) {
                scale = Math.min((targetW / curW) * 100.0, (targetH / curH) * 100.0);
            } else if (targetH > 0) {
                scale = (targetH / curH) * 100.0;
            } else {
                scale = (targetW / curW) * 100.0;
            }
            placed.resize(scale, scale, AnchorPosition.MIDDLECENTER);
        }

        // Translate to exact (x, y) top-left anchor
        var b2 = placed.bounds;
        var dx = x - b2[0].as("px");
        var dy = y - b2[1].as("px");
        placed.translate(dx, dy);
        return placed;
    }

    // 6 Official Couture Packaging V3 Deliverables
    var BOARDS = [
        {
            code: "SIZE L • 01/06",
            title: "Couture House Cake Box",
            subtitle: "24 x 24 x 18 cm • Interior Maison Toile & Frosted Arch Window",
            dims: "24 x 24 x 18 cm (Celebration Cakes)",
            sheet: "WISH_Print_01_SizeL_HouseBox_300dpi.png",
            outBase: "WISH_Pkg_01_SizeL_HouseBox"
        },
        {
            code: "SIZE M • 02/06",
            title: "Signature Pastry Sleeve & Tray",
            subtitle: "22 x 14 x 9 cm • Coordinated Pastel Aqua & Rose Ribbon Lockup",
            dims: "22 x 14 x 9 cm (Pastry Combo)",
            sheet: "WISH_Print_02_SizeM_PastrySleeve_300dpi.png",
            outBase: "WISH_Pkg_02_SizeM_PastrySleeve"
        },
        {
            code: "S & XS • 03/06",
            title: "Petite Cake Cube (S) & Boutique Carry Bag (XS)",
            subtitle: "Size S 12x12x10 cm & Size XS 15x10x20 cm • Grosgrain Handles & Arch Window",
            dims: "S: 12x12x10 cm • XS: 15x10x20 cm",
            sheet: "WISH_Print_03_SizeS_XS_CubeAndBag_300dpi.png",
            outBase: "WISH_Pkg_03_SizeS_XS_CubeAndBag"
        },
        {
            code: "CIP A4 • 04/06",
            title: "A4 Couture Presentation Folder",
            subtitle: "22 x 31 cm Closed • Calm Porcelain Ivory, Upright Foil Crest & Toile Interior",
            dims: "22 x 31 cm Closed • 44.5 x 31 cm Open",
            sheet: "WISH_Print_04_CIP_Folder_A4_300dpi.png",
            outBase: "WISH_Pkg_04_CIP_Folder_A4"
        },
        {
            code: "CIP DL • 05/06",
            title: "DL Couture Gift Envelope",
            subtitle: "22 x 11 cm • Striped Pastel Flap Liner & Embossed Gold Star Seal",
            dims: "22 x 11 cm (Standard DL Gift Card)",
            sheet: "WISH_Print_05_CIP_Envelope_DL_300dpi.png",
            outBase: "WISH_Pkg_05_CIP_Envelope_DL"
        },
        {
            code: "GIFT • 06/06",
            title: "WISH Embossed Chrome Star Spoon",
            subtitle: "138 mm 304 Mirror Chrome Spoon • Blush Velvet Keepsake Sleeve & Brass Seal",
            dims: "138 mm Spoon • 165 x 48 mm Sleeve",
            sheet: "WISH_Print_06_Gift_StarSpoon_300dpi.png",
            outBase: "WISH_Pkg_06_Gift_StarSpoon"
        }
    ];

    var W = 2400, H = 1350, DPI = 300;

    for (var i = 0; i < BOARDS.length; i++) {
        var spec = BOARDS[i];
        var doc = app.documents.add(W, H, DPI, spec.outBase, NewDocumentMode.RGB, DocumentFill.TRANSPARENT);

        // Print & Layout Guides
        doc.guides.add(Direction.HORIZONTAL, 28);
        doc.guides.add(Direction.HORIZONTAL, 166);
        doc.guides.add(Direction.HORIZONTAL, 1176);
        doc.guides.add(Direction.HORIZONTAL, H - 28);
        doc.guides.add(Direction.VERTICAL, 68);
        doc.guides.add(Direction.VERTICAL, W - 68);

        // 1. Background_Paper Group
        var grpBg = doc.layerSets.add();
        grpBg.name = "Background_Paper";
        var bgLyr = grpBg.artLayers.add();
        bgLyr.name = "Porcelain_Ivory_Canvas";
        fillLayer(doc, COLORS.ivory);

        var frameLyr = grpBg.artLayers.add();
        frameLyr.name = "Champagne_Gold_Perimeter_Frame";
        strokeRect(doc, 28, 28, W - 28, H - 28, COLORS.gold, 2);
        fillRect(doc, 68, 165, W - 68, 167, COLORS.gold);
        fillRect(doc, 68, 1176, W - 68, 1296, COLORS.alabaster);
        strokeRect(doc, 68, 1176, W - 68, 1296, COLORS.gold, 2);

        // 2. Artwork_Dielines Group (places 300 DPI standalone sheet)
        var grpArt = doc.layerSets.add();
        grpArt.name = "Artwork_Dielines";
        var sheetFile = new File(SHEETS_DIR.fsName + "/" + spec.sheet);
        placeSmartFile(doc, sheetFile, grpArt, "Dieline_300DPI_Master", 56, 178, W - 112, 988);

        // 3. Foil_and_Brand_Marks Group
        var grpBrand = doc.layerSets.add();
        grpBrand.name = "Foil_and_Brand_Marks";
        placeSmartFile(doc, LOGO_FILE, grpBrand, "WISH_Authentic_Logo", 68, 66, 0, 64);

        // 4. Typography_and_Specs Group (Live Editable Text Layers)
        var grpType = doc.layerSets.add();
        grpType.name = "Typography_and_Specs";
        addTextLayer(grpType, "Eyebrow", "MAISON WISH PASTRY • COUTURE PACKAGING SYSTEM V3", 232, 78, 10, COLORS.cyanDeep, "Epilogue-Bold");
        addTextLayer(grpType, "Board_Title", spec.title, 232, 118, 23, COLORS.espresso, "Epilogue-ExtraBold");
        addTextLayer(grpType, "Board_Subtitle", spec.subtitle, 232, 146, 11, COLORS.taupe, "Epilogue-Medium");
        addTextLayer(grpType, "Sheet_Badge", spec.code + "  |  " + spec.dims, 1840, 108, 12, COLORS.roseDeep, "Epilogue-Bold");
        addTextLayer(grpType, "Mandatory_Care_Copy", "Handcrafted Fresh Daily • Best Enjoyed Within 48 Hours • Keep Refrigerated 2°C – 6°C", 96, 1226, 10, COLORS.espresso, "Epilogue-SemiBold");
        addTextLayer(grpType, "Mandatory_Footer", "EST. 2026 • PHAN HUY ÍCH, GÒ VẤP, SAIGON  •  wishesvn.store", 96, 1266, 10, COLORS.cyanDeep, "Epilogue-Bold");

        // Save Native Photoshop PSD
        var psdOpts = new PhotoshopSaveOptions();
        psdOpts.layers = true;
        psdOpts.embedColorProfile = true;
        psdOpts.alphaChannels = true;
        doc.saveAs(new File(PSD_OUT_DIR.fsName + "/" + spec.outBase + "_PS.psd"), psdOpts, true, Extension.LOWERCASE);

        // Export Presentation PNG
        var pngOpts = new PNGSaveOptions();
        pngOpts.compression = 6;
        doc.saveAs(new File(PNG_OUT_DIR.fsName + "/" + spec.outBase + ".png"), pngOpts, true, Extension.LOWERCASE);

        doc.close(SaveOptions.DONOTSAVECHANGES);
    }

    app.preferences.rulerUnits = origRulerUnits;
    app.preferences.typeUnits = origTypeUnits;
    alert("WISH Couture Packaging V3: Generated " + BOARDS.length + " editable 300 DPI PSDs & PNGs!");
})();
