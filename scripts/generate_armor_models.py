"""
Aster Risk - Armor Model Texture Generator

Recolours the vanilla iron armour sheets (64x32) into each material set.

The previous version bucketed the source luminance into exactly four flat
tiers, which threw away vanilla's shading: every face ended up as a flat fill
ringed by the darkest tier, so the worn armour read as a stack of outlined
boxes instead of plate wrapped around the body. It now maps luminance through
a smooth ramp built from the same four palette colours, so the vanilla
shading survives and the worn armour matches the item icons.

Sets listed in ACCENTS additionally get their secondary colour painted onto
the torso stripe / hem / crown band, mirroring their item icons.

Run from project root:
  python scripts/generate_armor_models.py
"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "src" / "main" / "resources" / "assets" / "aster_risk" / "textures" / "models" / "armor"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Iron armor template paths (vanilla bedrock samples)
BEDROCK = Path("C:/Users/yanas/MCreatorWorkspace/bedrock-samples-v1.26.30.25-preview-full/resource_pack/textures/models/armor")
IRON_1 = BEDROCK / "iron_1.png"
IRON_2 = BEDROCK / "iron_2.png"


# =============================================================================
# Color palettes - 4 brightness levels each
# Format: (highlight, base, shadow, dark)
# Kept in sync with PALETTES in scripts/generate_textures.py so the worn
# armour and the inventory icon use the same colours.
# =============================================================================
PALETTES = {
    "silver": (
        (235, 240, 250),
        (190, 200, 215),
        (140, 150, 170),
        (60, 70, 90),
    ),
    "lunar": (
        (215, 225, 250),
        (155, 175, 220),
        (105, 125, 175),
        (40, 55, 100),
    ),
    "meteorite": (
        (130, 110, 95),
        (95, 75, 65),
        (60, 45, 40),
        (30, 20, 15),
    ),
    "void": (
        (110, 80, 145),
        (75, 50, 110),
        (45, 25, 75),
        (15, 5, 30),
    ),
    "stellar": (
        (255, 240, 165),
        (235, 200, 90),
        (180, 145, 50),
        (95, 65, 25),
    ),
    "stellar_endgame": (
        (255, 255, 235),
        (255, 225, 130),
        (200, 165, 60),
        (110, 80, 30),
    ),
    "eclipse": (
        (160, 80, 165),
        (95, 35, 110),
        (50, 15, 65),
        (15, 5, 25),
    ),
}

# Secondary colour, as (highlight, base, shadow, dark)
ACCENTS = {
    "stellar": ((225, 205, 255), (150, 105, 205), (100, 65, 150), (55, 30, 90)),
    "eclipse": ((215, 165, 255), (150, 80, 210), (95, 40, 145), (40, 12, 70)),
    "stellar_endgame": ((240, 225, 255), (170, 130, 225), (110, 75, 165),
                        (60, 35, 105)),
}

RAMP_STEPS = 16


def build_ramp(palette, steps=RAMP_STEPS):
    """Interpolate dark -> shadow -> base -> highlight into a smooth ramp."""
    stops = [palette[3], palette[2], palette[1], palette[0]]
    ramp = []
    for i in range(steps):
        t = i / (steps - 1) * (len(stops) - 1)
        k = min(int(t), len(stops) - 2)
        f = t - k
        ramp.append(tuple(
            round(stops[k][c] * (1 - f) + stops[k + 1][c] * f) for c in range(3)
        ))
    return ramp


# =============================================================================
# Accent regions, in 64x32 texture coordinates.
#
# HumanoidModel UV layout: head texOffs(0,0) 8x8x8, body texOffs(16,16) 8x12x4,
# arm texOffs(40,16) 4x12x4, leg texOffs(0,16) 4x12x4.
# =============================================================================

ACCENT_RECTS_LAYER1 = [
    (0, 9, 32, 12),     # crown / circlet band around all four head sides
    (23, 20, 26, 32),   # torso front stripe
    (35, 20, 38, 32),   # torso back stripe
    (16, 29, 40, 32),   # torso hem, all the way round
    (40, 29, 56, 32),   # sleeve cuffs
]

ACCENT_RECTS_LAYER2 = [
    (16, 20, 40, 22),   # belt around the waist
    (23, 22, 26, 26),   # short front stripe on the skirt
    (0, 28, 16, 31),    # leg bands
]


def luminance(r, g, b):
    return r * 0.299 + g * 0.587 + b * 0.114


def recolor(src, palette, accent=None, accent_rects=()):
    """Recolour by mapping source luminance onto the palette ramp."""
    src = src.convert("RGBA")
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    sp, op = src.load(), out.load()
    w, h = src.size

    lums = [luminance(*sp[x, y][:3])
            for y in range(h) for x in range(w) if sp[x, y][3] > 0]
    if not lums:
        return out
    lo, hi = min(lums), max(lums)
    span = max(1.0, hi - lo)

    base_ramp = build_ramp(palette)
    accent_ramp = build_ramp(accent) if accent else None

    def in_accent(x, y):
        return any(x1 <= x < x2 and y1 <= y < y2 for x1, y1, x2, y2 in accent_rects)

    for y in range(h):
        for x in range(w):
            r, g, b, a = sp[x, y]
            if a == 0:
                continue
            t = (luminance(r, g, b) - lo) / span
            idx = min(RAMP_STEPS - 1, max(0, round(t * (RAMP_STEPS - 1))))
            ramp = accent_ramp if (accent_ramp and in_accent(x, y)) else base_ramp
            c = ramp[idx]
            op[x, y] = (c[0], c[1], c[2], a)

    return out


def generate_armor_models():
    if not IRON_1.exists() or not IRON_2.exists():
        print(f"ERROR: Iron armor templates not found at:\n  {IRON_1}\n  {IRON_2}")
        return

    iron_1 = Image.open(IRON_1)
    iron_2 = Image.open(IRON_2)

    for name, palette in PALETTES.items():
        accent = ACCENTS.get(name)
        layer1 = recolor(iron_1, palette, accent,
                         ACCENT_RECTS_LAYER1 if accent else ())
        layer2 = recolor(iron_2, palette, accent,
                         ACCENT_RECTS_LAYER2 if accent else ())
        layer1.save(OUT_DIR / f"{name}_layer_1.png")
        layer2.save(OUT_DIR / f"{name}_layer_2.png")
        print(f"  -> {name}_layer_1.png + {name}_layer_2.png")


if __name__ == "__main__":
    print("Generating armor model textures from vanilla iron template...")
    generate_armor_models()
    print(f"\nDone. Models written to {OUT_DIR}")
