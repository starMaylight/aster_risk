"""
Aster Risk - Model-aligned block texture generator

Some block textures were drawn as "front view illustrations" of the whole
block (icon style, transparent surroundings) while their models are real 3D
geometry that samples sub-rectangles of the texture. The result is that the
drawing does not line up with the geometry at all.

This script redraws those textures as proper *atlases* whose regions match
exactly the UV rectangles used by the corresponding block model, and rewrites
the resonator models so every face maps to a dedicated, non-overlapping region.

Run from project root:
  python scripts/generate_model_aligned_textures.py
"""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "aster_risk"
BLOCK_TEX = ASSETS / "textures" / "block"
ITEM_TEX = ASSETS / "textures" / "item"
BLOCK_MODELS = ASSETS / "models" / "block"


def blank(w=16, h=16):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def rect(img, x1, y1, x2, y2, color):
    """Fill [x1,x2) x [y1,y2) - half open, matching model UV rectangles."""
    px = img.load()
    w, h = img.size
    for y in range(max(0, y1), min(h, y2)):
        for x in range(max(0, x1), min(w, x2)):
            px[x, y] = color


def outline(img, x1, y1, x2, y2, color):
    rect(img, x1, y1, x2, y1 + 1, color)
    rect(img, x1, y2 - 1, x2, y2, color)
    rect(img, x1, y1, x1 + 1, y2, color)
    rect(img, x2 - 1, y1, x2, y2, color)


def dots(img, coords, color):
    px = img.load()
    w, h = img.size
    for x, y in coords:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = color


# =============================================================================
# Resonators
#
# The model has three stacked boxes. Each box face now maps to its own region
# of the 16x16 texture, sized exactly like the face so nothing is stretched:
#
#   base_top     [0, 0] - [ 8,  8]   8x8   (up/down of the 8x8x3 base)
#   crystal_side [8, 0] - [14,  6]   6x6
#   crystal_top  [8, 6] - [14, 12]   6x6
#   base_side    [0, 8] - [ 8, 11]   8x3
#   pillar_side  [0,11] - [ 4, 16]   4x5
#   pillar_top   [4,11] - [ 8, 15]   4x4
# =============================================================================

RESONATOR_UV = {
    "base_top": (0, 0, 8, 8),
    "crystal_side": (8, 0, 14, 6),
    "crystal_top": (8, 6, 14, 12),
    "base_side": (0, 8, 8, 11),
    "pillar_side": (0, 11, 4, 16),
    "pillar_top": (4, 11, 8, 15),
}

# Shared dark pedestal stone
STONE_DARK = (0x28, 0x2C, 0x35, 255)
STONE_SHADOW = (0x32, 0x37, 0x41, 255)
STONE_BASE = (0x42, 0x48, 0x54, 255)
STONE_LIGHT = (0x50, 0x55, 0x5F, 255)
STONE_HI = (0x63, 0x6A, 0x77, 255)

RESONATOR_CRYSTALS = {
    # (core, base, edge, rim)
    "resonator_tier1": ((0xE6, 0xF2, 0xFF, 255), (0xC8, 0xE1, 0xFF, 255),
                        (0xAA, 0xC3, 0xE6, 255), (0x8C, 0xA5, 0xC8, 255)),
    "resonator_tier2": ((0xF0, 0xDC, 0xFF, 255), (0xDC, 0xB4, 0xFF, 255),
                        (0xB4, 0x8C, 0xDC, 255), (0x96, 0x6E, 0xBE, 255)),
    "resonator_tier3": ((0xFF, 0xFC, 0xE1, 255), (0xFF, 0xF5, 0xC8, 255),
                        (0xFF, 0xDC, 0x96, 255), (0xE1, 0xBE, 0x78, 255)),
}


def draw_resonator(name, crystal):
    core, base, edge, rim = crystal
    img = blank()

    # --- base top (8x8): slate plate with a chamfered rim and corner studs
    x1, y1, x2, y2 = RESONATOR_UV["base_top"]
    rect(img, x1, y1, x2, y2, STONE_BASE)
    outline(img, x1, y1, x2, y2, STONE_DARK)
    rect(img, x1 + 2, y1 + 2, x2 - 2, y2 - 2, STONE_LIGHT)
    dots(img, [(x1 + 1, y1 + 1), (x2 - 2, y1 + 1),
               (x1 + 1, y2 - 2), (x2 - 2, y2 - 2)], STONE_HI)

    # --- base side (8x3): lit top edge, body, shadowed foot
    x1, y1, x2, y2 = RESONATOR_UV["base_side"]
    rect(img, x1, y1, x2, y1 + 1, STONE_LIGHT)
    rect(img, x1, y1 + 1, x2, y1 + 2, STONE_BASE)
    rect(img, x1, y1 + 2, x2, y2, STONE_DARK)
    dots(img, [(x1 + 1, y1 + 1), (x2 - 2, y1 + 1)], STONE_HI)

    # --- pillar side (4x5): narrow column with a glowing seam
    x1, y1, x2, y2 = RESONATOR_UV["pillar_side"]
    rect(img, x1, y1, x2, y2, STONE_SHADOW)
    rect(img, x1 + 1, y1, x1 + 3, y2, STONE_BASE)
    rect(img, x1 + 1, y1 + 1, x1 + 3, y2 - 1, rim)
    dots(img, [(x1 + 1, y1 + 2), (x1 + 2, y1 + 2)], edge)

    # --- pillar top (4x4): hidden under the crystal, kept consistent anyway
    x1, y1, x2, y2 = RESONATOR_UV["pillar_top"]
    rect(img, x1, y1, x2, y2, STONE_BASE)
    rect(img, x1 + 1, y1 + 1, x2 - 1, y2 - 1, STONE_LIGHT)

    # --- crystal side (6x6): faceted gem, darker at the silhouette
    x1, y1, x2, y2 = RESONATOR_UV["crystal_side"]
    rect(img, x1, y1, x2, y2, rim)
    rect(img, x1 + 1, y1, x2 - 1, y2, edge)
    rect(img, x1 + 1, y1 + 1, x2 - 1, y2 - 1, base)
    rect(img, x1 + 2, y1 + 2, x2 - 2, y2 - 2, core)
    dots(img, [(x1, y1), (x2 - 1, y1), (x1, y2 - 1), (x2 - 1, y2 - 1)], rim)
    dots(img, [(x1 + 1, y2 - 1), (x2 - 2, y2 - 1)], rim)

    # --- crystal top (6x6): bright core radiating out
    x1, y1, x2, y2 = RESONATOR_UV["crystal_top"]
    rect(img, x1, y1, x2, y2, edge)
    rect(img, x1 + 1, y1 + 1, x2 - 1, y2 - 1, base)
    rect(img, x1 + 2, y1 + 2, x2 - 2, y2 - 2, core)
    dots(img, [(x1, y1), (x2 - 1, y1), (x1, y2 - 1), (x2 - 1, y2 - 1)], rim)

    img.save(BLOCK_TEX / f"{name}.png")
    return img


def write_resonator_model(name):
    """Rewrite the model so each face uses its own atlas region."""
    u = RESONATOR_UV

    def face(tex_uv, rot=None):
        f = {"texture": "#all", "uv": list(tex_uv)}
        if rot:
            f["rotation"] = rot
        return f

    model = {
        "parent": "minecraft:block/block",
        "render_type": "minecraft:cutout",
        "textures": {
            "all": f"aster_risk:block/{name}",
            "particle": f"aster_risk:block/{name}",
        },
        "elements": [
            {
                "name": "base",
                "from": [4, 0, 4],
                "to": [12, 3, 12],
                "faces": {
                    "north": face(u["base_side"]),
                    "south": face(u["base_side"]),
                    "east": face(u["base_side"]),
                    "west": face(u["base_side"]),
                    "up": face(u["base_top"]),
                    "down": face(u["base_top"]),
                },
            },
            {
                "name": "pillar",
                "from": [6, 3, 6],
                "to": [10, 8, 10],
                "faces": {
                    "north": face(u["pillar_side"]),
                    "south": face(u["pillar_side"]),
                    "east": face(u["pillar_side"]),
                    "west": face(u["pillar_side"]),
                    "up": face(u["pillar_top"]),
                },
            },
            {
                "name": "crystal",
                "from": [5, 8, 5],
                "to": [11, 14, 11],
                "faces": {
                    "north": face(u["crystal_side"]),
                    "south": face(u["crystal_side"]),
                    "east": face(u["crystal_side"]),
                    "west": face(u["crystal_side"]),
                    "up": face(u["crystal_top"]),
                    "down": face(u["crystal_top"]),
                },
            },
        ],
    }
    path = BLOCK_MODELS / f"{name}.json"
    path.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")


def generate_resonators():
    for name, crystal in RESONATOR_CRYSTALS.items():
        draw_resonator(name, crystal)
        write_resonator_model(name)
        print(f"  -> {name}.png + models/block/{name}.json")


# =============================================================================
# Lunar collector
#
# Model regions (see models/block/lunar_collector.json):
#   base  sides  side   uv [2, 4, 14, 16]   12x12
#   base  up     top    uv [2, 2, 14, 14]   12x12 (hidden under the rim)
#   base  down   bottom uv [2, 2, 14, 14]   12x12
#   rim   sides  side   uv [1, 2, 15,  4]   14x2
#   rim   up/dn  top    uv [1, 1, 15, 15]   14x14
#
# So the *visible* dish lives in top[1..15], the rim band in side[y2..y4] and
# the body panel in side[x2..14, y4..16]. Everything is drawn opaque, because
# the block is a solid machine - the old circular disc left the corners
# transparent and the rim sampled them.
# =============================================================================

C_FRAME_DARK = (0x3C, 0x41, 0x4B, 255)
C_FRAME = (0x82, 0x9B, 0xBE, 255)
C_FRAME_LIGHT = (0xC0, 0xC8, 0xD7, 255)
C_PANEL = (0x96, 0xA0, 0xAF, 255)
C_LENS_DEEP = (0x50, 0x78, 0xB4, 255)
C_LENS = (0x96, 0xC8, 0xFF, 255)
C_LENS_LIGHT = (0xC8, 0xE6, 0xFF, 255)
C_GLASS = (0xAA, 0xC3, 0xE6, 255)


def generate_collector():
    # ---- top: dish that reads correctly inside the rim's [1,1]-[15,15] window
    top = blank()
    rect(top, 0, 0, 16, 16, C_FRAME_DARK)          # 1px bleed for the rim edge
    rect(top, 1, 1, 15, 15, C_FRAME)               # rim ring
    outline(top, 1, 1, 15, 15, C_FRAME_LIGHT)
    rect(top, 2, 2, 14, 14, C_FRAME_DARK)          # dish wall
    rect(top, 3, 3, 13, 13, C_GLASS)               # lens outer
    rect(top, 4, 4, 12, 12, C_LENS)                # lens
    rect(top, 5, 5, 11, 11, C_LENS_LIGHT)
    rect(top, 6, 6, 10, 10, C_LENS)
    rect(top, 7, 7, 9, 9, C_LENS_LIGHT)
    # corner bolts on the rim ring
    dots(top, [(2, 2), (13, 2), (2, 13), (13, 13)], C_FRAME_LIGHT)
    top.save(BLOCK_TEX / "lunar_collector_top.png")

    # ---- side: rows 2..4 are the rim band, rows 4..16 the body panel
    side = blank()
    rect(side, 0, 0, 16, 16, C_FRAME_DARK)
    # rim band (sampled x1..15, y2..4)
    rect(side, 0, 2, 16, 4, C_FRAME)
    rect(side, 0, 2, 16, 3, C_FRAME_LIGHT)
    dots(side, [(3, 3), (8, 3), (12, 3)], C_PANEL)
    # body panel (sampled x2..14, y4..16)
    rect(side, 2, 4, 14, 16, C_PANEL)
    rect(side, 2, 4, 14, 5, C_FRAME_LIGHT)
    rect(side, 2, 15, 14, 16, C_FRAME_DARK)
    rect(side, 3, 6, 13, 13, C_FRAME_DARK)         # recessed window
    rect(side, 4, 7, 12, 12, C_LENS_DEEP)
    rect(side, 5, 8, 11, 11, C_LENS)
    rect(side, 6, 9, 10, 10, C_LENS_LIGHT)
    dots(side, [(2, 5), (13, 5), (2, 14), (13, 14)], C_FRAME_LIGHT)
    side.save(BLOCK_TEX / "lunar_collector_side.png")

    # ---- bottom: plain machined plate, opaque across the sampled 2..14 box
    bottom = blank()
    rect(bottom, 0, 0, 16, 16, C_FRAME_DARK)
    rect(bottom, 2, 2, 14, 14, C_FRAME)
    rect(bottom, 4, 4, 12, 12, C_FRAME_DARK)
    rect(bottom, 5, 5, 11, 11, C_PANEL)
    dots(bottom, [(3, 3), (12, 3), (3, 12), (12, 12)], C_FRAME_LIGHT)
    bottom.save(BLOCK_TEX / "lunar_collector_bottom.png")
    print("  -> lunar_collector_top/side/bottom.png")


# =============================================================================
# Lunar door
#
# Built like a vanilla wooden door instead of a metal panel door: a field of
# vertical planks running the full width, three hinge plates on the left edge
# and a ring handle on the right. The two halves are cut from one continuous
# 16x32 drawing so the planks and grain line up across the seam.
#
# Vanilla's door model samples x13..16 for the thin side faces, so those
# columns are ordinary plank - the old texture had a fully transparent column
# at x=15, which made the door's edge see-through.
# =============================================================================

D_SEAM = (0x33, 0x2E, 0x4A, 255)
D_SHADOW = (0x55, 0x4B, 0x69, 255)
D_BASE = (0x6E, 0x62, 0x85, 255)
D_LIGHT = (0x81, 0x75, 0x95, 255)
D_HI = (0x93, 0x88, 0xA3, 255)
D_METAL = (0xC2, 0xCB, 0xDC, 255)
D_METAL_DARK = (0x87, 0x90, 0xA4, 255)
WINDOW = (0, 0, 0, 0)

# Plank bands, left to right. Each is (x_start, x_end, base, light).
DOOR_PLANKS = [
    (0, 3, D_BASE, D_LIGHT),
    (3, 6, D_LIGHT, D_HI),
    (6, 10, D_SHADOW, D_BASE),
    (10, 13, D_BASE, D_LIGHT),
    (13, 16, D_LIGHT, D_HI),
]

# Fixed grain speckles so the texture is reproducible run to run.
DOOR_GRAIN = [
    (1, 2), (2, 7), (1, 13), (2, 19), (1, 24), (2, 29),
    (4, 3), (4, 14), (5, 20), (4, 25), (5, 30),
    (7, 2), (8, 12), (7, 17), (8, 22), (7, 26), (8, 30),
    (11, 3), (12, 13), (11, 23), (12, 28),
    (14, 2), (14, 15), (14, 26),
]


def generate_lunar_door():
    full = blank(16, 32)

    # --- plank field
    for x1, x2, base, light in DOOR_PLANKS:
        rect(full, x1, 0, x2, 32, base)
        rect(full, x1, 0, x1 + 1, 32, D_SEAM)      # seam between planks
        rect(full, x2 - 1, 0, x2, 32, D_SHADOW)    # shaded right edge
        rect(full, x1 + 1, 0, x1 + 2, 32, light)   # lit face of the plank
    for gx, gy in DOOR_GRAIN:
        dots(full, [(gx, gy), (gx, gy + 1)], D_SHADOW)

    # 1px dark outline on the outermost columns/rows, drawn last so nothing
    # bleeds into it. The previous version put the dark frame at x12..13 with a
    # lighter strip outboard of it, so the door read as having its border inset
    # instead of on the edge.
    rect(full, 0, 0, 1, 32, D_SEAM)
    rect(full, 15, 0, 16, 32, D_SEAM)
    rect(full, 0, 0, 16, 1, D_SEAM)
    rect(full, 0, 31, 16, 32, D_SEAM)

    # --- window in the upper half, framed so it does not cut the planks raw
    rect(full, 3, 4, 13, 11, D_SEAM)
    rect(full, 4, 5, 12, 10, WINDOW)
    rect(full, 3, 10, 13, 11, D_SHADOW)   # sill
    rect(full, 3, 4, 13, 5, D_SEAM)       # lintel

    # --- hinges on the left edge, same rows as a vanilla door
    for hy in (3, 15, 27):
        rect(full, 0, hy, 2, hy + 2, D_METAL)
        rect(full, 0, hy + 1, 2, hy + 2, D_METAL_DARK)

    # --- ring handle on the right, in the lower half
    rect(full, 11, 18, 14, 21, D_METAL)
    rect(full, 12, 19, 13, 20, D_SHADOW)
    dots(full, [(11, 18), (13, 18), (11, 20), (13, 20)], D_METAL_DARK)
    rect(full, 12, 16, 13, 18, D_METAL_DARK)

    full.crop((0, 0, 16, 16)).save(BLOCK_TEX / "lunar_door_top.png")
    full.crop((0, 16, 16, 32)).save(BLOCK_TEX / "lunar_door_bottom.png")

    # item icon: the same door drawn small, so inventory matches the block
    icon = blank()
    rect(icon, 3, 0, 13, 16, D_BASE)
    rect(icon, 3, 0, 4, 16, D_SEAM)
    rect(icon, 12, 0, 13, 16, D_SEAM)
    rect(icon, 3, 0, 13, 1, D_SEAM)
    rect(icon, 3, 15, 13, 16, D_SEAM)
    rect(icon, 6, 1, 7, 15, D_SEAM)
    rect(icon, 9, 1, 10, 15, D_SEAM)
    rect(icon, 4, 1, 5, 15, D_LIGHT)
    rect(icon, 7, 1, 8, 15, D_HI)
    rect(icon, 10, 1, 11, 15, D_LIGHT)
    rect(icon, 5, 3, 11, 7, D_SEAM)
    rect(icon, 6, 4, 10, 6, D_SHADOW)
    dots(icon, [(4, 2), (4, 7), (4, 12)], D_METAL)
    rect(icon, 10, 10, 12, 12, D_METAL)
    dots(icon, [(11, 11)], D_SHADOW)
    icon.save(ITEM_TEX / "lunar_door.png")
    print("  -> lunar_door_top/bottom.png + item/lunar_door.png")


# =============================================================================
# Altar core - the top block's side faces were sampling a horizontal slice of
# the radial glow meant for the top face. Point them at the side texture.
# =============================================================================

def fix_altar_core_model():
    path = BLOCK_MODELS / "altar_core.json"
    model = json.loads(path.read_text(encoding="utf-8"))
    changed = False
    for el in model.get("elements", []):
        if el.get("name") != "top_core":
            continue
        for name in ("north", "south", "east", "west"):
            face = el["faces"].get(name)
            if face and face.get("texture") != "#side":
                face["texture"] = "#side"
                face["uv"] = [4, 4, 12, 8]
                changed = True
    if changed:
        path.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8")
        print("  -> models/block/altar_core.json (top_core sides use #side)")


if __name__ == "__main__":
    print("Resonators:")
    generate_resonators()
    print("Lunar collector:")
    generate_collector()
    print("Lunar door:")
    generate_lunar_door()
    print("Altar core:")
    fix_altar_core_model()
    print("Done.")
