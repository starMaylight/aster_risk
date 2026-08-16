"""
Aster Risk - Derived textures for the eclipse / lunar stone and starfall sand families

Builds polished / bricks / tiles / chiseled / cracked / cut / smooth variants
directly from the existing base textures so palettes stay consistent.

Run from project root:
  python scripts/generate_stone_family_textures.py
"""

import random
from PIL import Image
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCKS = ROOT / "src" / "main" / "resources" / "assets" / "aster_risk" / "textures" / "block"

random.seed(20260727)


def load(name):
    return Image.open(BLOCKS / name).convert("RGBA")


def palette(img, count=5):
    """明度順に代表色を抽出"""
    px = [p for p in img.getdata() if p[3] > 0]
    px.sort(key=lambda c: c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114)
    n = len(px)
    return [px[min(n - 1, (i * n) // count + n // (count * 2))] for i in range(count)]


def shade(c, delta):
    return (
        max(0, min(255, c[0] + delta)),
        max(0, min(255, c[1] + delta)),
        max(0, min(255, c[2] + delta)),
        255,
    )


def noisy(base, spread=10, size=16):
    """平坦な下地にわずかなノイズを載せる"""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    for y in range(size):
        for x in range(size):
            px[x, y] = shade(base, random.randint(-spread, spread))
    return img


def polished(src):
    """磨いた石: 平坦＋わずかな段差"""
    pal = palette(src)
    base = pal[2]
    img = noisy(base, 6)
    px = img.load()
    for y in range(16):
        for x in range(16):
            if y in (0,) or x in (0,):
                px[x, y] = shade(base, 16)
            elif y == 15 or x == 15:
                px[x, y] = shade(base, -16)
    return img


def bricks(src):
    """レンガ: 2段組み、目地はやや暗い"""
    pal = palette(src)
    base, mortar = pal[2], pal[0]
    img = noisy(base, 8)
    px = img.load()
    for y in range(16):
        for x in range(16):
            # 横目地
            if y in (0, 8):
                px[x, y] = shade(mortar, 0)
    # 縦目地（段ごとにずらす）
    for y in range(1, 8):
        px[7, y] = shade(mortar, 0)
    for y in range(9, 16):
        px[0, y] = shade(mortar, 0)
        px[15, y] = shade(mortar, 0)
    return img


def tiles(src):
    """タイル: 4分割の格子"""
    pal = palette(src)
    base, mortar = pal[3], pal[0]
    img = noisy(base, 7)
    px = img.load()
    for i in range(16):
        px[i, 0] = mortar
        px[i, 8] = mortar
        px[0, i] = mortar
        px[8, i] = mortar
    return img


def chiseled(src):
    """模様入り: 中央に彫刻風の意匠"""
    pal = palette(src)
    dark, base, light = pal[0], pal[2], pal[4]
    img = noisy(base, 5)
    px = img.load()
    for i in range(16):
        px[i, 0] = dark
        px[i, 15] = dark
        px[0, i] = dark
        px[15, i] = dark
    # 中央の菱形
    for y in range(3, 13):
        for x in range(3, 13):
            d = abs(x - 7.5) + abs(y - 7.5)
            if d < 3.0:
                px[x, y] = light
            elif d < 4.5:
                px[x, y] = shade(base, -18)
    return img


def cracked(src_img):
    """ひび割れ: 元テクスチャに暗い亀裂を描く"""
    img = src_img.copy()
    px = img.load()
    pal = palette(src_img)
    crack = shade(pal[0], -25)
    for _ in range(5):
        x = random.randint(1, 14)
        y = random.randint(1, 14)
        for _ in range(random.randint(4, 9)):
            if 0 <= x < 16 and 0 <= y < 16:
                px[x, y] = crack
            x += random.choice((-1, 0, 1))
            y += random.choice((0, 1, 1))
            x = max(0, min(15, x))
            y = max(0, min(15, y))
    return img


def sandstone_side(src):
    """砂岩の側面: 上部に帯、下は粒状"""
    pal = palette(src)
    base, dark, light = pal[2], pal[1], pal[4]
    img = noisy(base, 9)
    px = img.load()
    for x in range(16):
        px[x, 0] = shade(light, 6)
        px[x, 1] = shade(light, 0)
        px[x, 2] = shade(dark, -6)
        px[x, 15] = shade(dark, -10)
    return img


def sandstone_top(src):
    pal = palette(src)
    return noisy(pal[3], 7)


def sandstone_bottom(src):
    pal = palette(src)
    return noisy(pal[1], 7)


def cut_sandstone(src):
    """切り出し砂岩: 4分割の枠"""
    pal = palette(src)
    base, line = pal[3], pal[1]
    img = noisy(base, 5)
    px = img.load()
    for i in range(16):
        px[i, 0] = line
        px[i, 8] = line
        px[0, i] = line
        px[8, i] = line
    return img


def smooth_sandstone(src):
    pal = palette(src)
    return noisy(pal[3], 3)


def chiseled_sandstone(src):
    """模様入り砂岩"""
    pal = palette(src)
    dark, base, light = pal[1], pal[3], pal[4]
    img = noisy(base, 4)
    px = img.load()
    for i in range(16):
        px[i, 0] = dark
        px[i, 15] = dark
        px[0, i] = dark
        px[15, i] = dark
    # 中央に星のシルエット
    star = [
        (7, 3), (8, 3),
        (7, 4), (8, 4),
        (4, 6), (5, 6), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6), (11, 6),
        (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7),
        (6, 8), (7, 8), (8, 8), (9, 8),
        (6, 9), (7, 9), (8, 9), (9, 9),
        (5, 10), (6, 10), (9, 10), (10, 10),
        (4, 11), (5, 11), (10, 11), (11, 11),
    ]
    for x, y in star:
        px[x, y] = light
    return img


FAMILIES = {
    "eclipsestone": "eclipse_stone.png",
    "lunarstone": "lunar_stone.png",
}

if __name__ == "__main__":
    made = []

    for name, tex in FAMILIES.items():
        src = load(tex)
        stem = tex.replace(".png", "")

        polished(src).save(BLOCKS / f"polished_{stem}.png")
        made.append(f"polished_{stem}")

        b = bricks(src)
        b.save(BLOCKS / f"{stem}_bricks.png")
        made.append(f"{stem}_bricks")
        cracked(b).save(BLOCKS / f"cracked_{stem}_bricks.png")
        made.append(f"cracked_{stem}_bricks")

        t = tiles(src)
        t.save(BLOCKS / f"{stem}_tiles.png")
        made.append(f"{stem}_tiles")
        cracked(t).save(BLOCKS / f"cracked_{stem}_tiles.png")
        made.append(f"cracked_{stem}_tiles")

        chiseled(src).save(BLOCKS / f"chiseled_{stem}.png")
        made.append(f"chiseled_{stem}")

    # --- 砂 ---
    sand = load("starfall_sand.png")
    sandstone_side(sand).save(BLOCKS / "starfall_sandstone.png")
    sandstone_top(sand).save(BLOCKS / "starfall_sandstone_top.png")
    sandstone_bottom(sand).save(BLOCKS / "starfall_sandstone_bottom.png")
    cut_sandstone(sand).save(BLOCKS / "cut_starfall_sandstone.png")
    smooth_sandstone(sand).save(BLOCKS / "smooth_starfall_sandstone.png")
    chiseled_sandstone(sand).save(BLOCKS / "chiseled_starfall_sandstone.png")
    made += ["starfall_sandstone(+top/bottom)", "cut_starfall_sandstone",
             "smooth_starfall_sandstone", "chiseled_starfall_sandstone"]

    for m in made:
        print("  ->", m)
    print(f"{len(made)} textures")
