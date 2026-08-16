"""
Aster Risk - Stone / sand family resources + registration snippets

Covers the eclipsestone & lunarstone stone families and the starfall sand family:
blockstates, models, item models, loot tables, recipes (crafting + stonecutting),
tags and language entries.

Run from project root:
  python scripts/generate_stone_family.py
"""

import collections
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "src" / "main" / "resources"
NS = "aster_risk"

BS = RES / "assets" / NS / "blockstates"
MB = RES / "assets" / NS / "models" / "block"
MI = RES / "assets" / NS / "models" / "item"
LOOT = RES / "data" / NS / "loot_tables" / "blocks"
RECIPES = RES / "data" / NS / "recipes" / "variants"
TB = RES / "data" / "minecraft" / "tags" / "blocks"
TI = RES / "data" / "minecraft" / "tags" / "items"

count = 0


def write(path: Path, data):
    global count
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    count += 1


def merge_tag(path: Path, values):
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"replace": False, "values": []}
    vals = data.setdefault("values", [])
    for v in values:
        if v not in vals:
            vals.append(v)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- shared builders
def cube_all(block, tex):
    write(MB / f"{block}.json", {"parent": "minecraft:block/cube_all",
                                 "textures": {"all": tex, "particle": tex}})
    write(BS / f"{block}.json", {"variants": {"": {"model": f"{NS}:block/{block}"}}})
    write(MI / f"{block}.json", {"parent": f"{NS}:block/{block}"})
    write(LOOT / f"{block}.json", simple_loot(f"{NS}:{block}"))


def simple_loot(bid):
    return {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0,
            "entries": [{"type": "minecraft:item", "name": bid}],
            "conditions": [{"condition": "minecraft:survives_explosion"}]}]}


def slab_loot(bid):
    return {"type": "minecraft:block", "pools": [{"rolls": 1, "bonus_rolls": 0,
            "entries": [{"type": "minecraft:item", "name": bid, "functions": [
                {"function": "minecraft:set_count", "count": 2, "conditions": [
                    {"condition": "minecraft:block_state_property", "block": bid,
                     "properties": {"type": "double"}}]},
                {"function": "minecraft:explosion_decay"}]}],
            "conditions": [{"condition": "minecraft:survives_explosion"}]}]}


def stairs_bs(name):
    variants = {}
    model, inner, outer = (f"{NS}:block/{name}_stairs", f"{NS}:block/{name}_stairs_inner",
                           f"{NS}:block/{name}_stairs_outer")
    facing_y = {"east": 0, "south": 90, "west": 180, "north": 270}
    for facing, y in facing_y.items():
        for half in ["bottom", "top"]:
            for shape, base in [("straight", model), ("inner_left", inner), ("inner_right", inner),
                                ("outer_left", outer), ("outer_right", outer)]:
                rot, x = y, 180 if half == "top" else 0
                if half == "bottom" and shape in ("inner_left", "outer_left"):
                    rot = (y + 270) % 360
                elif half == "top" and shape in ("inner_right", "outer_right"):
                    rot = (y + 90) % 360
                e = {"model": base}
                if rot:
                    e["y"] = rot
                if x:
                    e["x"] = x
                if shape != "straight" or half == "top":
                    e["uvlock"] = True
                variants[f"facing={facing},half={half},shape={shape}"] = e
    return {"variants": variants}


def wall_bs(name):
    post, side, tall = (f"{NS}:block/{name}_wall_post", f"{NS}:block/{name}_wall_side",
                        f"{NS}:block/{name}_wall_side_tall")
    mp = [{"when": {"up": "true"}, "apply": {"model": post}}]
    for d, y in [("north", None), ("east", 90), ("south", 180), ("west", 270)]:
        for st, m in [("low", side), ("tall", tall)]:
            ap = {"model": m, "uvlock": True}
            if y:
                ap["y"] = y
            mp.append({"when": {d: st}, "apply": ap})
    return {"multipart": mp}


def build_variants(name, tex, base_block, do_wall=True, do_button=False):
    """階段/ハーフ(/塀)(/ボタン・感圧板) 一式"""
    write(MB / f"{name}_stairs.json", {"parent": "minecraft:block/stairs",
          "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(MB / f"{name}_stairs_inner.json", {"parent": "minecraft:block/inner_stairs",
          "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(MB / f"{name}_stairs_outer.json", {"parent": "minecraft:block/outer_stairs",
          "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(BS / f"{name}_stairs.json", stairs_bs(name))
    write(MI / f"{name}_stairs.json", {"parent": f"{NS}:block/{name}_stairs"})
    write(LOOT / f"{name}_stairs.json", simple_loot(f"{NS}:{name}_stairs"))

    write(MB / f"{name}_slab.json", {"parent": "minecraft:block/slab",
          "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(MB / f"{name}_slab_top.json", {"parent": "minecraft:block/slab_top",
          "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(BS / f"{name}_slab.json", {"variants": {
        "type=bottom": {"model": f"{NS}:block/{name}_slab"},
        "type=top": {"model": f"{NS}:block/{name}_slab_top"},
        "type=double": {"model": base_block}}})
    write(MI / f"{name}_slab.json", {"parent": f"{NS}:block/{name}_slab"})
    write(LOOT / f"{name}_slab.json", slab_loot(f"{NS}:{name}_slab"))

    if do_wall:
        for suf, parent in [("wall_post", "template_wall_post"), ("wall_side", "template_wall_side"),
                            ("wall_side_tall", "template_wall_side_tall"),
                            ("wall_inventory", "wall_inventory")]:
            write(MB / f"{name}_{suf}.json", {"parent": f"minecraft:block/{parent}",
                                              "textures": {"wall": tex}})
        write(BS / f"{name}_wall.json", wall_bs(name))
        write(MI / f"{name}_wall.json", {"parent": f"{NS}:block/{name}_wall_inventory"})
        write(LOOT / f"{name}_wall.json", simple_loot(f"{NS}:{name}_wall"))

    if do_button:
        for suf, parent in [("button", "button"), ("button_pressed", "button_pressed"),
                            ("button_inventory", "button_inventory")]:
            write(MB / f"{name}_{suf}.json", {"parent": f"minecraft:block/{parent}",
                                              "textures": {"texture": tex}})
        variants = {}
        for face in ["floor", "wall", "ceiling"]:
            for facing in ["north", "south", "west", "east"]:
                for powered in ["false", "true"]:
                    e = {"model": f"{NS}:block/{name}_button" + ("_pressed" if powered == "true" else "")}
                    if face == "floor":
                        ry = {"north": 180, "south": 0, "west": 90, "east": 270}[facing]
                    elif face == "wall":
                        e["x"] = 90
                        e["uvlock"] = True
                        ry = {"north": 0, "south": 180, "west": 270, "east": 90}[facing]
                    else:
                        e["x"] = 180
                        ry = {"north": 0, "south": 180, "west": 90, "east": 270}[facing]
                    if ry:
                        e["y"] = ry
                    variants[f"face={face},facing={facing},powered={powered}"] = e
        write(BS / f"{name}_button.json", {"variants": variants})
        write(MI / f"{name}_button.json", {"parent": f"{NS}:block/{name}_button_inventory"})
        write(LOOT / f"{name}_button.json", simple_loot(f"{NS}:{name}_button"))

        write(MB / f"{name}_pressure_plate.json", {"parent": "minecraft:block/pressure_plate_up",
                                                   "textures": {"texture": tex}})
        write(MB / f"{name}_pressure_plate_down.json", {"parent": "minecraft:block/pressure_plate_down",
                                                        "textures": {"texture": tex}})
        write(BS / f"{name}_pressure_plate.json", {"variants": {
            "powered=false": {"model": f"{NS}:block/{name}_pressure_plate"},
            "powered=true": {"model": f"{NS}:block/{name}_pressure_plate_down"}}})
        write(MI / f"{name}_pressure_plate.json", {"parent": f"{NS}:block/{name}_pressure_plate"})
        write(LOOT / f"{name}_pressure_plate.json", simple_loot(f"{NS}:{name}_pressure_plate"))


def shaped(pattern, key, result, cnt=1):
    return {"type": "minecraft:crafting_shaped", "pattern": pattern, "key": key,
            "result": {"item": result, "count": cnt}}


def stonecut(base, result, cnt=1):
    return {"type": "minecraft:stonecutting", "ingredient": {"item": base},
            "result": result, "count": cnt}


# ---------------------------------------------------------------- families
STONE = {
    "eclipsestone": "eclipse_stone",
    "lunarstone": "lunar_stone",
}

all_blocks = []
pickaxe_tag = []
stairs_tag, slabs_tag, walls_tag, buttons_tag, plates_tag = [], [], [], [], []


def t(stem):
    return f"{NS}:block/{stem}"


for fam, stem in STONE.items():
    base_tex = t(stem)
    decor = {
        f"polished_{fam}": t(f"polished_{stem}"),
        f"{fam}_bricks": t(f"{stem}_bricks"),
        f"cracked_{fam}_bricks": t(f"cracked_{stem}_bricks"),
        f"{fam}_tiles": t(f"{stem}_tiles"),
        f"cracked_{fam}_tiles": t(f"cracked_{stem}_tiles"),
        f"chiseled_{fam}": t(f"chiseled_{stem}"),
    }
    for bid, tex in decor.items():
        cube_all(bid, tex)
        all_blocks.append(bid)
        pickaxe_tag.append(f"{NS}:{bid}")

    # 階段/ハーフ/塀を持つもの
    for bid, tex in [(fam, base_tex), (f"polished_{fam}", decor[f"polished_{fam}"]),
                     (f"{fam}_bricks", decor[f"{fam}_bricks"]),
                     (f"{fam}_tiles", decor[f"{fam}_tiles"])]:
        build_variants(bid, tex, f"{NS}:block/{bid}", do_wall=True,
                       do_button=(bid == fam))
        for suf, bucket in [("stairs", stairs_tag), ("slab", slabs_tag), ("wall", walls_tag)]:
            bucket.append(f"{NS}:{bid}_{suf}")
            pickaxe_tag.append(f"{NS}:{bid}_{suf}")
            all_blocks.append(f"{bid}_{suf}")
    buttons_tag.append(f"{NS}:{fam}_button")
    plates_tag.append(f"{NS}:{fam}_pressure_plate")
    pickaxe_tag += [f"{NS}:{fam}_button", f"{NS}:{fam}_pressure_plate"]
    all_blocks += [f"{fam}_button", f"{fam}_pressure_plate"]

    # --- レシピ ---
    B = {"item": f"{NS}:{fam}"}
    write(RECIPES / f"polished_{fam}.json", shaped(["##", "##"], {"#": B}, f"{NS}:polished_{fam}", 4))
    write(RECIPES / f"{fam}_bricks.json",
          shaped(["##", "##"], {"#": {"item": f"{NS}:polished_{fam}"}}, f"{NS}:{fam}_bricks", 4))
    write(RECIPES / f"{fam}_tiles.json",
          shaped(["##", "##"], {"#": {"item": f"{NS}:{fam}_bricks"}}, f"{NS}:{fam}_tiles", 4))
    write(RECIPES / f"chiseled_{fam}.json",
          shaped(["#", "#"], {"#": {"item": f"{NS}:{fam}_slab"}}, f"{NS}:chiseled_{fam}"))
    # ひび割れは焼成
    for kind in ["bricks", "tiles"]:
        write(RECIPES / f"cracked_{fam}_{kind}.json",
              {"type": "minecraft:smelting", "ingredient": {"item": f"{NS}:{fam}_{kind}"},
               "result": f"{NS}:cracked_{fam}_{kind}", "experience": 0.1, "cookingtime": 200})

    for bid in [fam, f"polished_{fam}", f"{fam}_bricks", f"{fam}_tiles"]:
        write(RECIPES / f"{bid}_stairs.json",
              shaped(["#  ", "## ", "###"], {"#": {"item": f"{NS}:{bid}"}}, f"{NS}:{bid}_stairs", 4))
        write(RECIPES / f"{bid}_slab.json",
              shaped(["###"], {"#": {"item": f"{NS}:{bid}"}}, f"{NS}:{bid}_slab", 6))
        write(RECIPES / f"{bid}_wall.json",
              shaped(["###", "###"], {"#": {"item": f"{NS}:{bid}"}}, f"{NS}:{bid}_wall", 6))
        for suf, cnt in [("stairs", 1), ("slab", 2), ("wall", 1)]:
            write(RECIPES / f"{bid}_{suf}_from_{fam}_stonecutting.json",
                  stonecut(f"{NS}:{fam}", f"{NS}:{bid}_{suf}", cnt))
    for target in [f"polished_{fam}", f"{fam}_bricks", f"{fam}_tiles", f"chiseled_{fam}"]:
        write(RECIPES / f"{target}_from_{fam}_stonecutting.json",
              stonecut(f"{NS}:{fam}", f"{NS}:{target}"))
    write(RECIPES / f"{fam}_button_stone.json",
          {"type": "minecraft:crafting_shapeless", "ingredients": [B],
           "result": {"item": f"{NS}:{fam}_button"}})
    write(RECIPES / f"{fam}_pressure_plate_stone.json",
          shaped(["##"], {"#": B}, f"{NS}:{fam}_pressure_plate"))

# ---------------------------------------------------------------- sand family
sand_top = t("starfall_sandstone_top")
sand_bottom = t("starfall_sandstone_bottom")
sand_side = t("starfall_sandstone")

# 砂岩は上下と側面で別テクスチャ
write(MB / "starfall_sandstone.json", {"parent": "minecraft:block/cube_bottom_top",
      "textures": {"top": sand_top, "bottom": sand_bottom, "side": sand_side, "particle": sand_side}})
write(BS / "starfall_sandstone.json", {"variants": {"": {"model": f"{NS}:block/starfall_sandstone"}}})
write(MI / "starfall_sandstone.json", {"parent": f"{NS}:block/starfall_sandstone"})
write(LOOT / "starfall_sandstone.json", simple_loot(f"{NS}:starfall_sandstone"))
all_blocks.append("starfall_sandstone")
pickaxe_tag.append(f"{NS}:starfall_sandstone")

for bid, tex in [("chiseled_starfall_sandstone", t("chiseled_starfall_sandstone")),
                 ("cut_starfall_sandstone", t("cut_starfall_sandstone")),
                 ("smooth_starfall_sandstone", t("smooth_starfall_sandstone"))]:
    if bid == "smooth_starfall_sandstone":
        cube_all(bid, tex)
    else:
        write(MB / f"{bid}.json", {"parent": "minecraft:block/cube_bottom_top",
              "textures": {"top": sand_top, "bottom": sand_bottom, "side": tex, "particle": tex}})
        write(BS / f"{bid}.json", {"variants": {"": {"model": f"{NS}:block/{bid}"}}})
        write(MI / f"{bid}.json", {"parent": f"{NS}:block/{bid}"})
        write(LOOT / f"{bid}.json", simple_loot(f"{NS}:{bid}"))
    all_blocks.append(bid)
    pickaxe_tag.append(f"{NS}:{bid}")

build_variants("starfall_sandstone", sand_side, f"{NS}:block/starfall_sandstone", do_wall=True)
for suf, bucket in [("stairs", stairs_tag), ("slab", slabs_tag), ("wall", walls_tag)]:
    bucket.append(f"{NS}:starfall_sandstone_{suf}")
    pickaxe_tag.append(f"{NS}:starfall_sandstone_{suf}")
    all_blocks.append(f"starfall_sandstone_{suf}")

# cut は slab のみ / smooth は stairs + slab
for bid, tex, kinds in [("cut_starfall_sandstone", t("cut_starfall_sandstone"), ["slab"]),
                        ("smooth_starfall_sandstone", t("smooth_starfall_sandstone"), ["stairs", "slab"])]:
    if "stairs" in kinds:
        write(MB / f"{bid}_stairs.json", {"parent": "minecraft:block/stairs",
              "textures": {"bottom": tex, "top": tex, "side": tex}})
        write(MB / f"{bid}_stairs_inner.json", {"parent": "minecraft:block/inner_stairs",
              "textures": {"bottom": tex, "top": tex, "side": tex}})
        write(MB / f"{bid}_stairs_outer.json", {"parent": "minecraft:block/outer_stairs",
              "textures": {"bottom": tex, "top": tex, "side": tex}})
        write(BS / f"{bid}_stairs.json", stairs_bs(bid))
        write(MI / f"{bid}_stairs.json", {"parent": f"{NS}:block/{bid}_stairs"})
        write(LOOT / f"{bid}_stairs.json", simple_loot(f"{NS}:{bid}_stairs"))
        stairs_tag.append(f"{NS}:{bid}_stairs")
        pickaxe_tag.append(f"{NS}:{bid}_stairs")
        all_blocks.append(f"{bid}_stairs")
    write(MB / f"{bid}_slab.json", {"parent": "minecraft:block/slab",
          "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(MB / f"{bid}_slab_top.json", {"parent": "minecraft:block/slab_top",
          "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(BS / f"{bid}_slab.json", {"variants": {
        "type=bottom": {"model": f"{NS}:block/{bid}_slab"},
        "type=top": {"model": f"{NS}:block/{bid}_slab_top"},
        "type=double": {"model": f"{NS}:block/{bid}"}}})
    write(MI / f"{bid}_slab.json", {"parent": f"{NS}:block/{bid}_slab"})
    write(LOOT / f"{bid}_slab.json", slab_loot(f"{NS}:{bid}_slab"))
    slabs_tag.append(f"{NS}:{bid}_slab")
    pickaxe_tag.append(f"{NS}:{bid}_slab")
    all_blocks.append(f"{bid}_slab")

SAND = {"item": f"{NS}:starfallsand"}
write(RECIPES / "starfall_sandstone.json", shaped(["##", "##"], {"#": SAND}, f"{NS}:starfall_sandstone"))
write(RECIPES / "cut_starfall_sandstone.json",
      shaped(["##", "##"], {"#": {"item": f"{NS}:starfall_sandstone"}}, f"{NS}:cut_starfall_sandstone", 4))
write(RECIPES / "chiseled_starfall_sandstone.json",
      shaped(["#", "#"], {"#": {"item": f"{NS}:starfall_sandstone_slab"}}, f"{NS}:chiseled_starfall_sandstone"))
write(RECIPES / "smooth_starfall_sandstone.json",
      {"type": "minecraft:smelting", "ingredient": {"item": f"{NS}:starfall_sandstone"},
       "result": f"{NS}:smooth_starfall_sandstone", "experience": 0.1, "cookingtime": 200})
for suf, cnt in [("stairs", 4), ("slab", 6), ("wall", 6)]:
    pat = ["#  ", "## ", "###"] if suf == "stairs" else (["###"] if suf == "slab" else ["###", "###"])
    write(RECIPES / f"starfall_sandstone_{suf}.json",
          shaped(pat, {"#": {"item": f"{NS}:starfall_sandstone"}}, f"{NS}:starfall_sandstone_{suf}", cnt))
write(RECIPES / "smooth_starfall_sandstone_stairs.json",
      shaped(["#  ", "## ", "###"], {"#": {"item": f"{NS}:smooth_starfall_sandstone"}},
             f"{NS}:smooth_starfall_sandstone_stairs", 4))
write(RECIPES / "smooth_starfall_sandstone_slab.json",
      shaped(["###"], {"#": {"item": f"{NS}:smooth_starfall_sandstone"}},
             f"{NS}:smooth_starfall_sandstone_slab", 6))
write(RECIPES / "cut_starfall_sandstone_slab.json",
      shaped(["###"], {"#": {"item": f"{NS}:cut_starfall_sandstone"}},
             f"{NS}:cut_starfall_sandstone_slab", 6))
for target, cnt in [("starfall_sandstone_stairs", 1), ("starfall_sandstone_slab", 2),
                    ("starfall_sandstone_wall", 1), ("cut_starfall_sandstone", 1),
                    ("chiseled_starfall_sandstone", 1)]:
    write(RECIPES / f"{target}_from_starfall_sandstone_stonecutting.json",
          stonecut(f"{NS}:starfall_sandstone", f"{NS}:{target}", cnt))
write(RECIPES / "cut_starfall_sandstone_slab_from_stonecutting.json",
      stonecut(f"{NS}:cut_starfall_sandstone", f"{NS}:cut_starfall_sandstone_slab", 2))
for target, cnt in [("smooth_starfall_sandstone_stairs", 1), ("smooth_starfall_sandstone_slab", 2)]:
    write(RECIPES / f"{target}_from_stonecutting.json",
          stonecut(f"{NS}:smooth_starfall_sandstone", f"{NS}:{target}", cnt))

# ---------------------------------------------------------------- tags
merge_tag(TB / "mineable" / "pickaxe.json", pickaxe_tag)
for fname, vals in [("stairs.json", stairs_tag), ("slabs.json", slabs_tag), ("walls.json", walls_tag),
                    ("buttons.json", buttons_tag), ("pressure_plates.json", plates_tag)]:
    if vals:
        merge_tag(TB / fname, vals)
        merge_tag(TI / fname, vals)

# ---------------------------------------------------------------- language
EN_WORD = {"eclipsestone": "Eclipse Stone", "lunarstone": "Lunar Stone"}
JA_WORD = {"eclipsestone": "蝕石", "lunarstone": "月の石"}
EN_SUF = {"stairs": " Stairs", "slab": " Slab", "wall": " Wall",
          "button": " Button", "pressure_plate": " Pressure Plate"}
JA_SUF = {"stairs": "の階段", "slab": "のハーフブロック", "wall": "の塀",
          "button": "のボタン", "pressure_plate": "の感圧板"}

en, ja = {}, {}


def add(bid, e, j):
    en[f"block.{NS}.{bid}"] = e
    ja[f"block.{NS}.{bid}"] = j


for fam in STONE:
    E, J = EN_WORD[fam], JA_WORD[fam]
    add(f"polished_{fam}", f"Polished {E}", f"磨かれた{J}")
    add(f"{fam}_bricks", f"{E} Bricks", f"{J}レンガ")
    add(f"cracked_{fam}_bricks", f"Cracked {E} Bricks", f"ひび割れた{J}レンガ")
    add(f"{fam}_tiles", f"{E} Tiles", f"{J}タイル")
    add(f"cracked_{fam}_tiles", f"Cracked {E} Tiles", f"ひび割れた{J}タイル")
    add(f"chiseled_{fam}", f"Chiseled {E}", f"模様入り{J}")
    for prefix_en, prefix_ja, bid in [
            (E, J, fam), (f"Polished {E}", f"磨かれた{J}", f"polished_{fam}"),
            (f"{E} Brick", f"{J}レンガ", f"{fam}_bricks"),
            (f"{E} Tile", f"{J}タイル", f"{fam}_tiles")]:
        for suf in ["stairs", "slab", "wall"]:
            add(f"{bid}_{suf}", prefix_en + EN_SUF[suf], prefix_ja + JA_SUF[suf])
    for suf in ["button", "pressure_plate"]:
        add(f"{fam}_{suf}", E + EN_SUF[suf], J + JA_SUF[suf])

SE, SJ = "Starfall Sandstone", "流星砂岩"
add("starfall_sandstone", SE, SJ)
add("chiseled_starfall_sandstone", f"Chiseled {SE}", f"模様入り{SJ}")
add("cut_starfall_sandstone", f"Cut {SE}", f"切り出した{SJ}")
add("smooth_starfall_sandstone", f"Smooth {SE}", f"滑らかな{SJ}")
for suf in ["stairs", "slab", "wall"]:
    add(f"starfall_sandstone_{suf}", SE + EN_SUF[suf], SJ + JA_SUF[suf])
add("cut_starfall_sandstone_slab", f"Cut {SE} Slab", f"切り出した{SJ}のハーフブロック")
add("smooth_starfall_sandstone_stairs", f"Smooth {SE} Stairs", f"滑らかな{SJ}の階段")
add("smooth_starfall_sandstone_slab", f"Smooth {SE} Slab", f"滑らかな{SJ}のハーフブロック")

for name, data in [("en_us.json", en), ("ja_jp.json", ja)]:
    path = RES / "assets" / NS / "lang" / name
    d = json.load(io.open(path, encoding="utf-8"), object_pairs_hook=collections.OrderedDict)
    added = [k for k in data if k not in d]
    for k, v in data.items():
        d.setdefault(k, v)
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print(f"{name}: {len(d)} keys (+{len(added)})")

# ---------------------------------------------------------------- registration snippets
items = "\n".join(f"\tpublic static final RegistryObject<Item> {b.upper()} = block(ModBlocks.{b.upper()});"
                  for b in all_blocks)
(ROOT / "build" / "variant_items.txt").parent.mkdir(parents=True, exist_ok=True)
(ROOT / "build" / "variant_items.txt").write_text(items, encoding="utf-8")

tabs = "\n".join(f"            event.accept(ModItems.{b.upper()}.get());" for b in all_blocks)
(ROOT / "build" / "variant_tabs.txt").write_text(tabs, encoding="utf-8")

print(f"generated {count} resource files / {len(all_blocks)} blocks")
print("snippets -> build/variant_items.txt , build/variant_tabs.txt")
