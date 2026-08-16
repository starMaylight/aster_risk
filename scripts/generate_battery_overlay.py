"""
Aster Risk - Mana Battery face-mode overlay texture

16x16 grayscale indicator. Rendered tinted per mode:
  IN   = blue / OUT = orange / BOTH = purple

White pixels take the tint at full brightness, darker pixels become the
outline so the marker stays readable on any block colour.

Run from project root:
  python scripts/generate_battery_overlay.py
"""

from PIL import Image
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src" / "main" / "resources" / "assets" / "aster_risk" / "textures" / "block" / "mana_battery_overlay.png"

# . = transparent / O = outline(暗) / M = 中間 / W = 明部（ティント最大）
TEMPLATE = [
    "................",
    "................",
    "..OOOOOOOOOOOO..",
    "..OMMMMMMMMMMO..",
    "..OMWWWWWWWWMO..",
    "..OMWWWWWWWWMO..",
    "..OMWW.WW.WWMO..",
    "..OMW..WW..WMO..",
    "..OMW..WW..WMO..",
    "..OMWW.WW.WWMO..",
    "..OMWWWWWWWWMO..",
    "..OMWWWWWWWWMO..",
    "..OMMMMMMMMMMO..",
    "..OOOOOOOOOOOO..",
    "................",
    "................",
]

PALETTE = {
    "O": (60, 60, 60, 255),      # 外枠（ティントすると濃い色になる）
    "M": (150, 150, 150, 255),   # 中間調
    "W": (255, 255, 255, 255),   # ティントがそのまま出る
}

if __name__ == "__main__":
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(TEMPLATE):
        for x, ch in enumerate(row):
            color = PALETTE.get(ch)
            if color is not None:
                px[x, y] = color
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT)
    print(f"  -> {OUT}")
