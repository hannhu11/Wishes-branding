import os
import hashlib
from PIL import Image, ImageOps, ImageDraw

CANVA_BASE = r"C:\Users\ADMIN\.gemini\antigravity\brain\cf21660c-971f-4597-a8ec-3ee8a551e34c\scratch\canva_exports"
OUT_DIR = r"c:\Users\ADMIN\Downloads\NEN FILE PDF\public\assets\lookbook-v2"
STUDIO_DIR = r"c:\Users\ADMIN\Downloads\NEN FILE PDF\public\assets\v2-studio"

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(STUDIO_DIR, exist_ok=True)


def crop_square(path: str, box=None, size: int = 800) -> Image.Image:
    im = Image.open(path).convert("RGB")
    if box is not None:
        im = im.crop(box)
    else:
        im = ImageOps.fit(im, (size, size), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    return im.resize((size, size), Image.Resampling.LANCZOS)


# 1. Stage Hero Scrollytelling Editorial Renders (800-1080px right-side crops from Vol 1)
crop_square(os.path.join(CANVA_BASE, "vol1", "slide_01.png"), (840, 0, 1920, 1080), 960).save(
    os.path.join(STUDIO_DIR, "toyhouse-storefront.png"), optimize=True
)
crop_square(os.path.join(CANVA_BASE, "vol1", "slide_02.png"), (840, 0, 1920, 1080), 960).save(
    os.path.join(STUDIO_DIR, "animal-party-table.png"), optimize=True
)
crop_square(os.path.join(CANVA_BASE, "vol1", "slide_03.png"), (780, 0, 1860, 1080), 960).save(
    os.path.join(STUDIO_DIR, "ingredient-ballet-anatomy.png"), optimize=True
)

# 2. Exact 1-to-1 Mapping for all 42 Curated Lookbook Cakes & Pastries (ZERO DUPLICATES)
SOURCES = {
    1:  ("public/assets/lookbook/lookbook_12.png", None),                                     # 01. Parisian Lambeth Cherry
    2:  ("public/assets/extracted_images/p58_01_product_line___celebration_cak.png", None),   # 02. Y2K Cool Cat Star
    3:  (os.path.join(CANVA_BASE, "vol2", "slide_01.png"), (840, 0, 1920, 1080)),             # 03. Coquette Ribbon Heart
    4:  ("public/assets/extracted_images/p59_01_celebration_cakes___big_and_sm.png", None),   # 04. Puppy Love Birthday
    5:  ("public/assets/extracted_images/p42_01_cookie_overview.png", None),                  # 05. Sleepy Bear Blanket Cookie
    6:  (os.path.join(CANVA_BASE, "vol2", "slide_02.png"), (840, 0, 1920, 1080)),             # 06. Baroque Heritage Rectangle
    7:  ("public/assets/extracted_images/p45_01_croissant_details.png", None),                # 07. Blue Bow Butter Croissant
    8:  (os.path.join(CANVA_BASE, "vol2", "slide_03.png"), (840, 0, 1920, 1080)),             # 08. Royal 2-Tier Swan Princess
    9:  ("public/assets/extracted_images/p40_02_cinnamon_roll_intro.png", None),              # 09. Cinnamon Roll Com Sao
    10: ("public/assets/extracted_images/p43_02_egg_tart_overview.png", None),                # 10. Custard Egg Tart Hoang Kim
    11: (os.path.join(CANVA_BASE, "vol2", "slide_04.png"), (840, 0, 1920, 1080)),             # 11. Sweet Harajuku Strawberry
    12: (os.path.join(CANVA_BASE, "vol2", "slide_05.png"), (840, 0, 1920, 1080)),             # 12. Valrhona Dark Choco Heritage
    13: (os.path.join(CANVA_BASE, "vol2", "slide_06.png"), (840, 0, 1920, 1080)),             # 13. Harajuku Pink Bunny Bow
    14: (os.path.join(CANVA_BASE, "vol2", "slide_07.png"), (840, 0, 1920, 1080)),             # 14. Korean Bento Bear Sunshine
    15: (os.path.join(CANVA_BASE, "vol2", "slide_08.png"), (840, 0, 1920, 1080)),             # 15. Cyber Cyan Y2K Glitter
    16: (os.path.join(CANVA_BASE, "vol2", "slide_09.png"), (840, 0, 1920, 1080)),             # 16. Electric Barbie Coquette Heart
    17: (os.path.join(CANVA_BASE, "vol2", "slide_10.png"), (895, 0, 1920, 1025)),             # 17. Matcha Forest Fairy Crown
    18: (os.path.join(CANVA_BASE, "vol3", "slide_02.png"), (840, 0, 1920, 1080)),             # 18. Lavender Dream Galaxy
    19: (os.path.join(CANVA_BASE, "vol3", "slide_03.png"), (840, 0, 1920, 1080)),             # 19. Sunshine Daisy Retro Bento
    20: (os.path.join(CANVA_BASE, "vol3", "slide_04.png"), (840, 0, 1920, 1080)),             # 20. Ruby Jelly Glass Coquette Heart
    21: (os.path.join(CANVA_BASE, "vol3", "slide_05.png"), (840, 0, 1920, 1080)),             # 21. L'Opera Baroque Noir
    22: ("public/assets/extracted_images/p34_03_product_category_overview.png", None),        # 22. Coquette Baby Ribbon Heart
    23: (os.path.join(CANVA_BASE, "vol3", "slide_06.png"), (840, 0, 1920, 1080)),             # 23. Uji Matcha Karesansui Garden
    24: ("public/assets/lookbook/lookbook_13.png", None),                                     # 24. Y2K Cyber Angel Hologram
    25: (os.path.join(CANVA_BASE, "vol1", "slide_04.png"), (1010, 0, 1920, 910)),            # 25. Chateau de Versailles 2-Tier
    26: ("public/assets/extracted_images/p38_03_cake_advantages_and_disadvanta.png", None),   # 26. Fluffy Puppy Pastel Cloud
    27: (os.path.join(CANVA_BASE, "vol3", "slide_07.png"), (840, 0, 1920, 1080)),             # 27. Usagi Harajuku Dream
    28: ("public/assets/extracted_images/p34_01_product_category_overview.png", None),        # 28. Seoul Bento Teddy Party
    29: (os.path.join(CANVA_BASE, "vol3", "slide_08.png"), (840, 0, 1920, 1080)),             # 29. Valrhona Truffle & Feuille d'Or
    30: (os.path.join(CANVA_BASE, "vol3", "slide_09.png"), (840, 0, 1920, 1080)),             # 30. Sunset Peach Bellini Glow
    31: ("public/assets/extracted_images/p44_01_croissant_intro.png", None),                  # 31. Croissant Feuillete au Beurre
    32: ("public/assets/extracted_images/p44_02_croissant_intro.png", None),                  # 32. Croissant Coquette Fraise & No Lua
    33: ("public/assets/extracted_images/p61_01_product___cinnamon_roll_pricin.png", None),   # 33. Swedish Kanelbulle Star Glaze
    34: ("public/assets/extracted_images/p63_01_product___egg_tart_pricing.png", None),       # 34. Lisbon Pastel de Nata Brulee
    35: ("public/assets/extracted_images/p42_02_cookie_overview.png", None),                  # 35. Sable Normand Bear Cookie
    36: (os.path.join(CANVA_BASE, "vol3", "slide_10.png"), (1140, 340, 1900, 1080)),          # 36. New York Giant Valrhona Chunk Cookie
    37: (os.path.join(CANVA_BASE, "vol3", "slide_10.png"), (830, 40, 1590, 800)),             # 37. Red Velvet Lava Cream Cheese Cookie
    38: ("public/assets/extracted_images/p39_01_baked_goods_category.png", None),             # 38. Uji Matcha / Artisan Tartlet
    39: ("public/assets/extracted_images/p38_01_cake_advantages_and_disadvanta.png", None),   # 39. Rococo Marie Antoinette Blue
    40: ("public/assets/extracted_images/p34_02_product_category_overview.png", None),        # 40. Lavender Starlight Constellation
    41: ("public/assets/extracted_images/p38_02_cake_advantages_and_disadvanta.png", None),   # 41. Sakura Hanami Chiffon Cloud
    42: (os.path.join(CANVA_BASE, "vol3", "slide_11.png"), (840, 0, 1920, 1080)),             # 42. Crown Jewel Princess Cake
}


def dhash(im: Image.Image, hash_size: int = 8) -> int:
    gray = im.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = list(gray.getdata())
    bits = 0
    for r in range(hash_size):
        for c in range(hash_size):
            bits = (bits << 1) | (1 if pixels[r * (hash_size + 1) + c] > pixels[r * (hash_size + 1) + c + 1] else 0)
    return bits


md5_set = {}
dhashes = {}
sheet = Image.new("RGB", (7 * 210, 6 * 230), (255, 249, 245))
draw = ImageDraw.Draw(sheet)

for idx in range(1, 43):
    src, box = SOURCES[idx]
    im = crop_square(src, box, 800)
    out_path = os.path.join(OUT_DIR, f"cake_{idx:02d}.png")
    im.save(out_path, optimize=True)
    raw_bytes = open(out_path, "rb").read()
    m = hashlib.md5(raw_bytes).hexdigest()
    assert m not in md5_set, f"Duplicate MD5 at {idx} vs {md5_set[m]}"
    md5_set[m] = idx
    dh = dhash(im)
    for prev_idx, prev_dh in dhashes.items():
        dist = bin(dh ^ prev_dh).count("1")
        assert dist >= 6, f"Perceptual near-duplicate between cake_{idx:02d} and cake_{prev_idx:02d} (dist={dist})"
    dhashes[idx] = dh

    r, c = divmod(idx - 1, 7)
    sheet.paste(im.resize((190, 190)), (c * 210 + 10, r * 230 + 10))
    draw.text((c * 210 + 14, r * 230 + 205), f"cake_{idx:02d}.png (800x800)", fill=(84, 64, 19))

sheet_path = r"C:\Users\ADMIN\.gemini\antigravity\brain\cf21660c-971f-4597-a8ec-3ee8a551e34c\scratch\v2_42_cakes_verified.jpg"
sheet.save(sheet_path, quality=88)
print(f"SUCCESS: 42/42 unique MD5s & perceptual dHashes verified! Saved contact sheet -> {sheet_path}")
