"""
Aster Risk - Lunar wood family textures

Covers the lunar tree material: planks, log, log end grain, trapdoor, and the
sign / hanging sign entity textures.

Two things this replaces:

* planks / log / log_top used to be pure per-pixel random noise (254 unique
  colours in a 16x16), which read as static rather than wood. They are now
  structured board / bark patterns built from the same palette as the door.

* the hanging sign entity texture was laid out like a *standing* sign - board
  at y0..14 with a post pasted at y14..20. The hanging sign model reads a top
  beam at y0..6, chains at y6..12 and the board at y12..24, so every part
  sampled the wrong pixels. The regions below follow the vanilla layout.

The door itself lives in scripts/generate_model_aligned_textures.py; the
palette here is kept in sync with it.

Run from project root:
  python scripts/generate_lunar_wood_textures.py
"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "aster_risk" / "textures"

# Shared with generate_model_aligned_textures.py (lunar door)
SEAM = (0x33, 0x2E, 0x4A, 255)
SHADOW = (0x55, 0x4B, 0x69, 255)
BASE = (0x6E, 0x62, 0x85, 255)
LIGHT = (0x81, 0x75, 0x95, 255)
HI = (0x93, 0x88, 0xA3, 255)

# Bark runs a little darker and cooler than the milled faces
BARK_DARK = (0x2A, 0x26, 0x3E, 255)
BARK_SHADOW = (0x3E, 0x37, 0x55, 255)
BARK_BASE = (0x4E, 0x45, 0x66, 255)
BARK_LIGHT = (0x60, 0x56, 0x79, 255)

CHAIN_DARK = (0x5A, 0x62, 0x74, 255)
CHAIN_LIGHT = (0xAE, 0xB8, 0xCB, 255)


def blank(w=16, h=16):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def rect(img, x1, y1, x2, y2, color):
    """Fill [x1,x2) x [y1,y2)."""
    px = img.load()
    w, h = img.size
    for y in range(max(0, y1), min(h, y2)):
        for x in range(max(0, x1), min(w, x2)):
            px[x, y] = color


def dots(img, coords, color):
    px = img.load()
    w, h = img.size
    for x, y in coords:
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = color


# =============================================================================
# Planks / log / end grain
# =============================================================================

# Four horizontal boards, with the vertical butt joint staggered per row the
# way vanilla plank textures do it.
PLANK_ROWS = [
    (0, 4, BASE, 11),
    (4, 8, LIGHT, 5),
    (8, 12, SHADOW, 13),
    (12, 16, BASE, 3),
]

# Grain dashes: (x, y, length). Kept fixed so the texture is reproducible.
PLANK_GRAIN = [
    (1, 1, 3), (6, 2, 2), (12, 1, 2), (9, 2, 2),
    (2, 5, 2), (5, 6, 3), (10, 5, 3), (14, 6, 2),
    (0, 9, 2), (4, 10, 3), (8, 9, 2), (14, 10, 2),
    (2, 13, 3), (7, 14, 2), (10, 13, 2), (13, 14, 2),
]


def generate_planks():
    img = blank()
    for y1, y2, colour, joint in PLANK_ROWS:
        rect(img, 0, y1, 16, y2, colour)
        rect(img, 0, y1, 16, y1 + 1, SEAM)          # board seam
        rect(img, joint, y1 + 1, joint + 1, y2, SHADOW)   # butt joint
    for gx, gy, length in PLANK_GRAIN:
        dots(img, [((gx + i) % 16, gy) for i in range(length)], SHADOW)
    img.save(ASSETS / "block" / "lunar_planks.png")
    print("  -> lunar_planks.png")


# Bark: vertical strips of varying width, tiles both ways.
BARK_STRIPS = [
    (0, 3, BARK_BASE),
    (3, 5, BARK_LIGHT),
    (5, 9, BARK_SHADOW),
    (9, 12, BARK_BASE),
    (12, 16, BARK_LIGHT),
]

BARK_KNOTS = [
    (1, 2), (1, 3), (4, 7), (4, 8), (6, 1), (7, 11), (7, 12),
    (10, 4), (10, 5), (13, 9), (14, 2), (14, 14), (11, 13),
]


def generate_log():
    img = blank()
    for x1, x2, colour in BARK_STRIPS:
        rect(img, x1, 0, x2, 16, colour)
        rect(img, x1, 0, x1 + 1, 16, BARK_DARK)     # groove between strips
    for kx, ky in BARK_KNOTS:
        dots(img, [(kx, ky)], BARK_DARK)
    img.save(ASSETS / "block" / "lunar_log.png")
    print("  -> lunar_log.png")


# Growth rings, outermost first: (radius, colour). Circular rather than square
# so the end grain does not look like nested boxes.
LOG_RINGS = [
    (6.6, SHADOW),
    (5.4, BASE),
    (4.2, LIGHT),
    (3.0, BASE),
    (1.8, LIGHT),
    (0.0, HI),
]


def generate_log_top():
    img = blank()
    px = img.load()
    rect(img, 0, 0, 16, 16, BARK_BASE)              # bark border
    rect(img, 1, 1, 15, 15, BARK_DARK)
    for y in range(2, 14):
        for x in range(2, 14):
            d = ((x + 0.5 - 8.0) ** 2 + (y + 0.5 - 8.0) ** 2) ** 0.5
            for radius, colour in LOG_RINGS:
                if d >= radius:
                    px[x, y] = colour
                    break
    dots(img, [(5, 9), (10, 6), (9, 4), (6, 11)], SHADOW)
    img.save(ASSETS / "block" / "lunar_log_top.png")
    print("  -> lunar_log_top.png")


def generate_trapdoor():
    """Same 3x4 panel layout as before, repainted in the door's palette."""
    img = blank()
    rect(img, 0, 0, 16, 16, SEAM)
    for x1, x2 in ((1, 6), (7, 9), (10, 15)):
        for y1, y2 in ((1, 4), (5, 8), (9, 12), (13, 15)):
            rect(img, x1, y1, x2, y2, BASE)
            rect(img, x1, y1, x2, y1 + 1, LIGHT)
            rect(img, x1, y2 - 1, x2, y2, SHADOW)
    img.save(ASSETS / "block" / "lunar_trapdoor.png")
    print("  -> lunar_trapdoor.png")


# =============================================================================
# Sign entity textures
#
# Region tables are taken straight from the vanilla model layouts, so the art
# lands on the right faces.
#
# Standing sign - board 24x12x2 at texOffs(0,0), stick 2x14x2 at texOffs(0,14)
# Hanging sign  - plank 16x2x4 at texOffs(0,0), board 14x10x2 at texOffs(0,12),
#                 chains between them at y6..12
# =============================================================================

def wood_panel(img, x1, y1, x2, y2, face=BASE, grain=SHADOW, border=SEAM):
    """A milled wood face with a dark border and horizontal grain."""
    rect(img, x1, y1, x2, y2, face)
    rect(img, x1, y1, x2, y1 + 1, border)
    rect(img, x1, y2 - 1, x2, y2, border)
    rect(img, x1, y1, x1 + 1, y2, border)
    rect(img, x2 - 1, y1, x2, y2, border)
    for gy in range(y1 + 2, y2 - 1, 3):
        rect(img, x1 + 1, gy, x2 - 1, gy + 1, grain)


def generate_sign_entity():
    img = blank(64, 32)
    # board: up / down / east / north / west / south
    rect(img, 2, 0, 26, 2, LIGHT)
    rect(img, 26, 0, 50, 2, SHADOW)
    rect(img, 0, 2, 2, 14, SHADOW)
    wood_panel(img, 2, 2, 26, 14, face=LIGHT)
    rect(img, 26, 2, 28, 14, SHADOW)
    wood_panel(img, 28, 2, 52, 14, face=BASE)
    # stick
    rect(img, 2, 14, 4, 16, SHADOW)
    rect(img, 4, 14, 6, 16, SEAM)
    rect(img, 0, 16, 2, 30, SEAM)
    rect(img, 2, 16, 4, 30, BASE)
    rect(img, 4, 16, 6, 30, SHADOW)
    rect(img, 6, 16, 8, 30, SEAM)
    img.save(ASSETS / "entity" / "signs" / "lunar.png")
    print("  -> entity/signs/lunar.png")


# Chain artwork, transcribed from the vanilla hanging sign so the links land on
# the model's chain quads. '#' is metal, '.' is empty.
CHAIN_MASK = [
    "#.#...............####........",
    "###...###........#.##.#.......",
    "......#.#.......###..###......",
    "......#.#......#.#....#.#.....",
    "###...###.....###......###....",
    "#.#...........#.#......#.#....",
]


def generate_hanging_sign_entity():
    img = blank(64, 32)

    # --- top beam (plank): 16 wide, 2 tall, 4 deep at texOffs(0,0)
    rect(img, 4, 0, 20, 4, LIGHT)      # up
    rect(img, 20, 0, 36, 4, SHADOW)    # down
    rect(img, 0, 4, 4, 6, SHADOW)      # east
    rect(img, 4, 4, 20, 6, BASE)       # north
    rect(img, 20, 4, 24, 6, SHADOW)    # west
    rect(img, 24, 4, 40, 6, BASE)      # south
    rect(img, 4, 0, 20, 1, SEAM)
    rect(img, 4, 4, 20, 5, HI)
    rect(img, 24, 4, 40, 5, LIGHT)
    for gx in range(5, 20, 4):
        rect(img, gx, 0, gx + 1, 4, SHADOW)
        rect(img, gx + 16, 0, gx + 17, 4, SEAM)

    # --- chains
    px = img.load()
    for row, line in enumerate(CHAIN_MASK):
        for col, ch in enumerate(line):
            if ch == "#":
                px[col, 6 + row] = CHAIN_LIGHT if (col + row) % 2 == 0 else CHAIN_DARK

    # --- board: 14 wide, 10 tall, 2 deep at texOffs(0,12)
    rect(img, 2, 12, 16, 14, LIGHT)    # up
    rect(img, 16, 12, 30, 14, SHADOW)  # down
    rect(img, 0, 14, 2, 24, SHADOW)    # east
    wood_panel(img, 2, 14, 16, 24, face=LIGHT)   # north - the written face
    rect(img, 16, 14, 18, 24, SHADOW)  # west
    wood_panel(img, 18, 14, 32, 24, face=BASE)   # south

    img.save(ASSETS / "entity" / "signs" / "hanging" / "lunar.png")
    print("  -> entity/signs/hanging/lunar.png")


def generate_gui_hanging_sign():
    """Background of the hanging sign edit screen (16x16)."""
    img = blank()
    for y1, y2, colour in ((0, 4, LIGHT), (4, 8, BASE), (8, 12, LIGHT), (12, 16, BASE)):
        rect(img, 0, y1, 16, y2, colour)
        rect(img, 0, y1, 16, y1 + 1, SHADOW)
    img.save(ASSETS / "gui" / "hanging_signs" / "lunar.png")
    print("  -> gui/hanging_signs/lunar.png")


# =============================================================================
# Sign item icons
# =============================================================================

def generate_sign_items():
    sign = blank()
    rect(sign, 1, 1, 15, 9, BASE)
    rect(sign, 1, 1, 15, 2, LIGHT)
    rect(sign, 1, 8, 15, 9, SEAM)
    rect(sign, 1, 1, 2, 9, SEAM)
    rect(sign, 14, 1, 15, 9, SEAM)
    rect(sign, 2, 3, 14, 4, SHADOW)
    rect(sign, 2, 6, 14, 7, SHADOW)
    rect(sign, 7, 9, 9, 15, BASE)
    rect(sign, 7, 9, 8, 15, SEAM)
    sign.save(ASSETS / "item" / "lunar_sign.png")

    hang = blank()
    rect(hang, 2, 1, 14, 3, BASE)          # top beam
    rect(hang, 2, 1, 14, 2, LIGHT)
    rect(hang, 2, 2, 14, 3, SEAM)
    dots(hang, [(4, 3), (4, 4), (11, 3), (11, 4)], CHAIN_LIGHT)  # chains
    rect(hang, 3, 5, 13, 13, BASE)         # board
    rect(hang, 3, 5, 13, 6, LIGHT)
    rect(hang, 3, 12, 13, 13, SEAM)
    rect(hang, 3, 5, 4, 13, SEAM)
    rect(hang, 12, 5, 13, 13, SEAM)
    rect(hang, 4, 7, 12, 8, SHADOW)
    rect(hang, 4, 10, 12, 11, SHADOW)
    hang.save(ASSETS / "item" / "lunar_hanging_sign.png")
    print("  -> item/lunar_sign.png + item/lunar_hanging_sign.png")


if __name__ == "__main__":
    for d in (ASSETS / "block", ASSETS / "item",
              ASSETS / "entity" / "signs" / "hanging",
              ASSETS / "gui" / "hanging_signs"):
        d.mkdir(parents=True, exist_ok=True)

    print("Wood blocks:")
    generate_planks()
    generate_log()
    generate_log_top()
    generate_trapdoor()
    print("Signs:")
    generate_sign_entity()
    generate_hanging_sign_entity()
    generate_gui_hanging_sign()
    generate_sign_items()
    print("Done.")
