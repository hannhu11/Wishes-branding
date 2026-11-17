import os, zipfile, shutil, xml.etree.ElementTree as ET, re
from pathlib import Path

PPTX_PATH = Path(r"C:\Users\ADMIN\Downloads\NEN FILE PDF\30%.pptx")
DO_AN_DIR = Path(r"C:\Users\ADMIN\Downloads\NEN FILE PDF\đồ án")
OUT_DIR = Path(r"public\assets\v2-packaging-reference")
OUT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Extract all raw media from 30%.pptx
if PPTX_PATH.exists():
    pptx_media_out = OUT_DIR / "from_30_pptx"
    pptx_media_out.mkdir(exist_ok=True)
    with zipfile.ZipFile(PPTX_PATH, "r") as z:
        for file_info in z.infolist():
            if file_info.filename.startswith("ppt/media/"):
                target = pptx_media_out / Path(file_info.filename).name
                with z.open(file_info) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
        # Also map slide -> media files
        mapping = {}
        for snum in range(1, 69):
            rels_path = f"ppt/slides/_rels/slide{snum}.xml.rels"
            if rels_path in z.namelist():
                rroot = ET.fromstring(z.read(rels_path))
                mfiles = [rel.attrib.get("Target", "").split("/")[-1] for rel in rroot if "media/" in rel.attrib.get("Target", "")]
                mapping[snum] = mfiles
        for s in [17,18,19,20,25,26,28,30,31,37,38,42,43,44,45,46,47,50,51,53,57,58,59,61,62,63]:
            print(f"Slide {s:02d} -> {mapping.get(s, [])}")
    print(f"[OK] Extracted media from {PPTX_PATH}")

# 2. Extract all files from 'đồ án' folder
if DO_AN_DIR.exists():
    do_an_out = OUT_DIR / "from_do_an_folder"
    do_an_out.mkdir(exist_ok=True)
    exts = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".pdf", ".ai", ".psd", ".glb"}
    for idx, p in enumerate(sorted(DO_AN_DIR.rglob("*"))):
        if p.is_file() and p.suffix.lower() in exts:
            safe_name = f"{idx:03d}_{p.name}"
            shutil.copy2(p, do_an_out / safe_name)
    print(f"[OK] Extracted files from {DO_AN_DIR}")
