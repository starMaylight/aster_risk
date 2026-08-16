"""
Aster Risk - Stone/wood family variant resources

Generates blockstates, models, item models, loot tables, recipes and tags for:
  - meteorite / silver : stairs, slab, wall, button, pressure_plate
  - lunar (wood)       : stairs, slab, fence, fence_gate, door, trapdoor,
                         button, pressure_plate, sign, hanging sign

Run from project root:
  python scripts/generate_variants.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "src" / "main" / "resources"
NS = "aster_risk"

BLOCKSTATES = RES / "assets" / NS / "blockstates"
MODELS_BLOCK = RES / "assets" / NS / "models" / "block"
MODELS_ITEM = RES / "assets" / NS / "models" / "item"
LOOT = RES / "data" / NS / "loot_tables" / "blocks"
RECIPES = RES / "data" / NS / "recipes"
TAGS_BLOCK = RES / "data" / "minecraft" / "tags" / "blocks"
TAGS_ITEM = RES / "data" / "minecraft" / "tags" / "items"

written = []


def write(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    written.append(str(path.relative_to(RES)))


# ---------------------------------------------------------------- families
# name -> (base block id for recipes, texture, is_wood)
FAMILIES = {
    "meteorite": ("aster_risk:meteorite_block", f"{NS}:block/meteorite_block", False),
    "silver": ("aster_risk:silver_block", f"{NS}:block/silver_block", False),
    "lunar": ("aster_risk:lunarplanks", f"{NS}:block/lunar_planks", True),
}


# ---------------------------------------------------------------- models
def gen_models(name, tex, is_wood):
    m = f"{NS}:block/{name}"

    # stairs
    write(MODELS_BLOCK / f"{name}_stairs.json",
          {"parent": "minecraft:block/stairs", "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(MODELS_BLOCK / f"{name}_stairs_inner.json",
          {"parent": "minecraft:block/inner_stairs", "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(MODELS_BLOCK / f"{name}_stairs_outer.json",
          {"parent": "minecraft:block/outer_stairs", "textures": {"bottom": tex, "top": tex, "side": tex}})

    # slab
    write(MODELS_BLOCK / f"{name}_slab.json",
          {"parent": "minecraft:block/slab", "textures": {"bottom": tex, "top": tex, "side": tex}})
    write(MODELS_BLOCK / f"{name}_slab_top.json",
          {"parent": "minecraft:block/slab_top", "textures": {"bottom": tex, "top": tex, "side": tex}})

    # button / pressure plate
    write(MODELS_BLOCK / f"{name}_button.json",
          {"parent": "minecraft:block/button", "textures": {"texture": tex}})
    write(MODELS_BLOCK / f"{name}_button_pressed.json",
          {"parent": "minecraft:block/button_pressed", "textures": {"texture": tex}})
    write(MODELS_BLOCK / f"{name}_button_inventory.json",
          {"parent": "minecraft:block/button_inventory", "textures": {"texture": tex}})
    write(MODELS_BLOCK / f"{name}_pressure_plate.json",
          {"parent": "minecraft:block/pressure_plate_up", "textures": {"texture": tex}})
    write(MODELS_BLOCK / f"{name}_pressure_plate_down.json",
          {"parent": "minecraft:block/pressure_plate_down", "textures": {"texture": tex}})

    if not is_wood:
        # wall
        write(MODELS_BLOCK / f"{name}_wall_post.json",
              {"parent": "minecraft:block/template_wall_post", "textures": {"wall": tex}})
        write(MODELS_BLOCK / f"{name}_wall_side.json",
              {"parent": "minecraft:block/template_wall_side", "textures": {"wall": tex}})
        write(MODELS_BLOCK / f"{name}_wall_side_tall.json",
              {"parent": "minecraft:block/template_wall_side_tall", "textures": {"wall": tex}})
        write(MODELS_BLOCK / f"{name}_wall_inventory.json",
              {"parent": "minecraft:block/wall_inventory", "textures": {"wall": tex}})
        return

    # ---- wood only ----
    # fence
    write(MODELS_BLOCK / f"{name}_fence_post.json",
          {"parent": "minecraft:block/fence_post", "textures": {"texture": tex}})
    write(MODELS_BLOCK / f"{name}_fence_side.json",
          {"parent": "minecraft:block/fence_side", "textures": {"texture": tex}})
    write(MODELS_BLOCK / f"{name}_fence_inventory.json",
          {"parent": "minecraft:block/fence_inventory", "textures": {"texture": tex}})

    # fence gate
    for suffix, parent in [
        ("fence_gate", "template_fence_gate"),
        ("fence_gate_open", "template_fence_gate_open"),
        ("fence_gate_wall", "template_fence_gate_wall"),
        ("fence_gate_wall_open", "template_fence_gate_wall_open"),
    ]:
        write(MODELS_BLOCK / f"{name}_{suffix}.json",
              {"parent": f"minecraft:block/{parent}", "textures": {"texture": tex}})

    # door
    door_top = f"{NS}:block/{name}_door_top"
    door_bottom = f"{NS}:block/{name}_door_bottom"
    for suffix, parent in [
        ("door_bottom_left", "door_bottom_left"),
        ("door_bottom_left_open", "door_bottom_left_open"),
        ("door_bottom_right", "door_bottom_right"),
        ("door_bottom_right_open", "door_bottom_right_open"),
        ("door_top_left", "door_top_left"),
        ("door_top_left_open", "door_top_left_open"),
        ("door_top_right", "door_top_right"),
        ("door_top_right_open", "door_top_right_open"),
    ]:
        write(MODELS_BLOCK / f"{name}_{suffix}.json",
              {"parent": f"minecraft:block/{parent}",
               "textures": {"top": door_top, "bottom": door_bottom}})

    # trapdoor
    trap = f"{NS}:block/{name}_trapdoor"
    for suffix, parent in [
        ("trapdoor_bottom", "template_orientable_trapdoor_bottom"),
        ("trapdoor_top", "template_orientable_trapdoor_top"),
        ("trapdoor_open", "template_orientable_trapdoor_open"),
    ]:
        write(MODELS_BLOCK / f"{name}_{suffix}.json",
              {"parent": f"minecraft:block/{parent}", "textures": {"texture": trap}})

    # signs use a particle-only model
    for sign in ["sign", "wall_sign", "hanging_sign", "wall_hanging_sign"]:
        write(MODELS_BLOCK / f"{name}_{sign}.json",
              {"parent": "minecraft:block/block", "textures": {"particle": tex}})


# ---------------------------------------------------------------- blockstates
def stairs_blockstate(name):
    variants = {}
    model = f"{NS}:block/{name}_stairs"
    inner = f"{NS}:block/{name}_stairs_inner"
    outer = f"{NS}:block/{name}_stairs_outer"
    # facing -> (y rotation for straight)
    facing_y = {"east": 0, "south": 90, "west": 180, "north": 270}
    for facing, y in facing_y.items():
        for half in ["bottom", "top"]:
            for shape, base in [("straight", model), ("inner_left", inner), ("inner_right", inner),
                                ("outer_left", outer), ("outer_right", outer)]:
                key = f"facing={facing},half={half},shape={shape}"
                rot_y = y
                x = 0
                if half == "top":
                    x = 180
                # vanilla rotation offsets
                if shape == "inner_left":
                    rot_y = (y + 270) % 360 if half == "bottom" else (y + 270) % 360
                elif shape == "outer_left":
                    rot_y = (y + 270) % 360 if half == "bottom" else (y + 270) % 360
                if half == "top" and shape in ("inner_left", "outer_left"):
                    rot_y = y
                elif half == "top" and shape in ("inner_right", "outer_right"):
                    rot_y = (y + 90) % 360
                entry = {"model": base}
                if rot_y:
                    entry["y"] = rot_y
                if x:
                    entry["x"] = x
                if shape != "straight" or half == "top":
                    entry["uvlock"] = True
                variants[key] = entry
    return {"variants": variants}


def wall_blockstate(name):
    post = f"{NS}:block/{name}_wall_post"
    side = f"{NS}:block/{name}_wall_side"
    tall = f"{NS}:block/{name}_wall_side_tall"
    multipart = [
        {"when": {"up": "true"}, "apply": {"model": post}},
    ]
    for direction, y in [("north", None), ("east", 90), ("south", 180), ("west", 270)]:
        for state, model in [("low", side), ("tall", tall)]:
            apply = {"model": model, "uvlock": True}
            if y:
                apply["y"] = y
            multipart.append({"when": {direction: state}, "apply": apply})
    return {"multipart": multipart}


def fence_blockstate(name):
    post = f"{NS}:block/{name}_fence_post"
    side = f"{NS}:block/{name}_fence_side"
    multipart = [{"apply": {"model": post}}]
    for direction, y in [("north", None), ("east", 90), ("south", 180), ("west", 270)]:
        apply = {"model": side, "uvlock": True}
        if y:
            apply["y"] = y
        multipart.append({"when": {direction: "true"}, "apply": apply})
    return {"multipart": multipart}


def fence_gate_blockstate(name):
    variants = {}
    facing_y = {"south": 0, "west": 90, "north": 180, "east": 270}
    for facing, y in facing_y.items():
        for in_wall in ["false", "true"]:
            for open_ in ["false", "true"]:
                suffix = "fence_gate"
                if in_wall == "true":
                    suffix += "_wall"
                if open_ == "true":
                    suffix += "_open"
                entry = {"model": f"{NS}:block/{name}_{suffix}", "uvlock": True}
                if y:
                    entry["y"] = y
                variants[f"facing={facing},in_wall={in_wall},open={open_}"] = entry
    return {"variants": variants}


def door_blockstate(name):
    variants = {}
    facing_y = {"east": 0, "south": 90, "west": 180, "north": 270}
    for facing, y in facing_y.items():
        for half in ["lower", "upper"]:
            for hinge in ["left", "right"]:
                for open_ in ["false", "true"]:
                    part = "bottom" if half == "lower" else "top"
                    suffix = f"door_{part}_{hinge}"
                    rot = y
                    if open_ == "true":
                        suffix += "_open"
                        # 開いた扉はヒンジ側に90度回る
                        rot = (y + (90 if hinge == "left" else 270)) % 360
                    entry = {"model": f"{NS}:block/{name}_{suffix}"}
                    if rot:
                        entry["y"] = rot
                    variants[f"facing={facing},half={half},hinge={hinge},open={open_}"] = entry
    return {"variants": variants}


def trapdoor_blockstate(name):
    variants = {}
    facing_y = {"north": 0, "south": 180, "east": 90, "west": 270}
    for facing, y in facing_y.items():
        for half in ["bottom", "top"]:
            for open_ in ["false", "true"]:
                if open_ == "true":
                    model = f"{NS}:block/{name}_trapdoor_open"
                    entry = {"model": model, "uvlock": True}
                    rot = y
                    if half == "top":
                        entry["x"] = 180
                        rot = (y + 180) % 360
                    if rot:
                        entry["y"] = rot
                else:
                    model = f"{NS}:block/{name}_trapdoor_{'top' if half == 'top' else 'bottom'}"
                    entry = {"model": model, "uvlock": True}
                    if y:
                        entry["y"] = y
                variants[f"facing={facing},half={half},open={open_}"] = entry
    return {"variants": variants}


def button_blockstate(name):
    variants = {}
    for face, x in [("floor", None), ("wall", None), ("ceiling", 180)]:
        for facing, y in [("north", 180), ("south", 0), ("west", 90), ("east", 270)]:
            for powered in ["false", "true"]:
                model = f"{NS}:block/{name}_button" + ("_pressed" if powered == "true" else "")
                entry = {"model": model}
                rot_x = None
                rot_y = None
                if face == "floor":
                    rot_y = {"north": 180, "south": 0, "west": 90, "east": 270}[facing]
                elif face == "wall":
                    rot_x = 90
                    rot_y = {"north": 0, "south": 180, "west": 270, "east": 90}[facing]
                    entry["uvlock"] = True
                else:  # ceiling
                    rot_x = 180
                    rot_y = {"north": 0, "south": 180, "west": 90, "east": 270}[facing]
                if rot_x:
                    entry["x"] = rot_x
                if rot_y:
                    entry["y"] = rot_y
                variants[f"face={face},facing={facing},powered={powered}"] = entry
    return {"variants": variants}


def pressure_plate_blockstate(name):
    return {"variants": {
        "powered=false": {"model": f"{NS}:block/{name}_pressure_plate"},
        "powered=true": {"model": f"{NS}:block/{name}_pressure_plate_down"},
    }}


def slab_blockstate(name, base_model):
    return {"variants": {
        "type=bottom": {"model": f"{NS}:block/{name}_slab"},
        "type=top": {"model": f"{NS}:block/{name}_slab_top"},
        "type=double": {"model": base_model},
    }}


def sign_blockstates(name):
    model = f"{NS}:block/{name}_sign"
    write(BLOCKSTATES / f"{name}_sign.json", {"variants": {"": {"model": model}}})
    write(BLOCKSTATES / f"{name}_wall_sign.json", {"variants": {"": {"model": model}}})
    hang = f"{NS}:block/{name}_hanging_sign"
    write(BLOCKSTATES / f"{name}_hanging_sign.json", {"variants": {"": {"model": hang}}})
    write(BLOCKSTATES / f"{name}_wall_hanging_sign.json", {"variants": {"": {"model": hang}}})


# ---------------------------------------------------------------- loot tables
def simple_loot(block_id):
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1,
            "bonus_rolls": 0,
            "entries": [{"type": "minecraft:item", "name": block_id}],
            "conditions": [{"condition": "minecraft:survives_explosion"}],
        }],
    }


def slab_loot(block_id):
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1,
            "bonus_rolls": 0,
            "entries": [{
                "type": "minecraft:item",
                "name": block_id,
                "functions": [
                    {
                        "function": "minecraft:set_count",
                        "count": 2,
                        "conditions": [{
                            "condition": "minecraft:block_state_property",
                            "block": block_id,
                            "properties": {"type": "double"},
                        }],
                    },
                    {"function": "minecraft:explosion_decay"},
                ],
            }],
            "conditions": [{"condition": "minecraft:survives_explosion"}],
        }],
    }


def door_loot(block_id):
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1,
            "bonus_rolls": 0,
            "entries": [{
                "type": "minecraft:item",
                "name": block_id,
                "conditions": [{
                    "condition": "minecraft:block_state_property",
                    "block": block_id,
                    "properties": {"half": "lower"},
                }],
            }],
            "conditions": [{"condition": "minecraft:survives_explosion"}],
        }],
    }


# ---------------------------------------------------------------- recipes
def shaped(pattern, key, result, count=1, group=None):
    r = {"type": "minecraft:crafting_shaped", "pattern": pattern, "key": key,
         "result": {"item": result, "count": count}}
    if group:
        r["group"] = group
    return r


def stonecut(base, result, count=1):
    return {"type": "minecraft:stonecutting", "ingredient": {"item": base},
            "result": result, "count": count}


def gen_recipes(name, base, is_wood):
    p = RECIPES / "variants"
    B = {"item": base}

    write(p / f"{name}_stairs.json",
          shaped(["#  ", "## ", "###"], {"#": B}, f"{NS}:{name}_stairs", 4))
    write(p / f"{name}_slab.json",
          shaped(["###"], {"#": B}, f"{NS}:{name}_slab", 6))
    write(p / f"{name}_button.json",
          {"type": "minecraft:crafting_shapeless", "ingredients": [B],
           "result": {"item": f"{NS}:{name}_button"}})
    write(p / f"{name}_pressure_plate.json",
          shaped(["##"], {"#": B}, f"{NS}:{name}_pressure_plate"))

    if not is_wood:
        write(p / f"{name}_wall.json",
              shaped(["###", "###"], {"#": B}, f"{NS}:{name}_wall", 6))
        # 石材系は石切台にも対応
        for suffix, count in [("stairs", 1), ("slab", 2), ("wall", 1)]:
            write(p / f"{name}_{suffix}_from_stonecutting.json",
                  stonecut(base, f"{NS}:{name}_{suffix}", count))
        return

    stick = {"item": "minecraft:stick"}
    write(p / f"{name}_fence.json",
          shaped(["#S#", "#S#"], {"#": B, "S": stick}, f"{NS}:{name}_fence", 3))
    write(p / f"{name}_fence_gate.json",
          shaped(["S#S", "S#S"], {"#": B, "S": stick}, f"{NS}:{name}_fence_gate"))
    write(p / f"{name}_door.json",
          shaped(["##", "##", "##"], {"#": B}, f"{NS}:{name}_door", 3))
    write(p / f"{name}_trapdoor.json",
          shaped(["###", "###"], {"#": B}, f"{NS}:{name}_trapdoor", 2))
    write(p / f"{name}_sign.json",
          shaped(["###", "###", " S "], {"#": B, "S": stick}, f"{NS}:{name}_sign", 3))
    write(p / f"{name}_hanging_sign.json",
          shaped(["C C", "###", "###"],
                 {"#": B, "C": {"item": "minecraft:chain"}},
                 f"{NS}:{name}_hanging_sign", 6))


# ---------------------------------------------------------------- tags
def merge_tag(path: Path, values):
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
    else:
        data = {"replace": False, "values": []}
    existing = data.setdefault("values", [])
    for v in values:
        if v not in existing:
            existing.append(v)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    written.append(str(path.relative_to(RES)))


def gen_tags():
    stone_names = ["meteorite", "silver"]
    pick, axe = [], []
    stairs, slabs, walls = [], [], []
    fences, fence_gates, doors, trapdoors = [], [], [], []
    buttons, plates = [], []
    wooden_stairs, wooden_slabs, wooden_buttons, wooden_plates = [], [], [], []
    wooden_doors, wooden_trapdoors, wooden_fences = [], [], []
    standing_signs, wall_signs, ceiling_hanging, wall_hanging = [], [], [], []

    for n in stone_names:
        ids = [f"{NS}:{n}_stairs", f"{NS}:{n}_slab", f"{NS}:{n}_wall",
               f"{NS}:{n}_button", f"{NS}:{n}_pressure_plate"]
        pick += ids
        stairs.append(f"{NS}:{n}_stairs")
        slabs.append(f"{NS}:{n}_slab")
        walls.append(f"{NS}:{n}_wall")
        buttons.append(f"{NS}:{n}_button")
        plates.append(f"{NS}:{n}_pressure_plate")

    n = "lunar"
    wood_ids = [f"{NS}:{n}_stairs", f"{NS}:{n}_slab", f"{NS}:{n}_fence", f"{NS}:{n}_fence_gate",
                f"{NS}:{n}_door", f"{NS}:{n}_trapdoor", f"{NS}:{n}_button", f"{NS}:{n}_pressure_plate",
                f"{NS}:{n}_sign", f"{NS}:{n}_wall_sign",
                f"{NS}:{n}_hanging_sign", f"{NS}:{n}_wall_hanging_sign"]
    axe += wood_ids
    stairs.append(f"{NS}:{n}_stairs")
    slabs.append(f"{NS}:{n}_slab")
    fences.append(f"{NS}:{n}_fence")
    fence_gates.append(f"{NS}:{n}_fence_gate")
    doors.append(f"{NS}:{n}_door")
    trapdoors.append(f"{NS}:{n}_trapdoor")
    buttons.append(f"{NS}:{n}_button")
    plates.append(f"{NS}:{n}_pressure_plate")
    wooden_stairs.append(f"{NS}:{n}_stairs")
    wooden_slabs.append(f"{NS}:{n}_slab")
    wooden_buttons.append(f"{NS}:{n}_button")
    wooden_plates.append(f"{NS}:{n}_pressure_plate")
    wooden_doors.append(f"{NS}:{n}_door")
    wooden_trapdoors.append(f"{NS}:{n}_trapdoor")
    wooden_fences.append(f"{NS}:{n}_fence")
    standing_signs.append(f"{NS}:{n}_sign")
    wall_signs.append(f"{NS}:{n}_wall_sign")
    ceiling_hanging.append(f"{NS}:{n}_hanging_sign")
    wall_hanging.append(f"{NS}:{n}_wall_hanging_sign")

    merge_tag(TAGS_BLOCK / "mineable" / "pickaxe.json", pick)
    merge_tag(TAGS_BLOCK / "mineable" / "axe.json", axe)
    merge_tag(TAGS_BLOCK / "needs_iron_tool.json",
              [f"{NS}:meteorite_stairs", f"{NS}:meteorite_slab", f"{NS}:meteorite_wall"])

    both = [
        ("stairs.json", stairs), ("slabs.json", slabs), ("walls.json", walls),
        ("fences.json", fences), ("fence_gates.json", fence_gates),
        ("doors.json", doors), ("trapdoors.json", trapdoors),
        ("buttons.json", buttons), ("pressure_plates.json", plates),
        ("wooden_stairs.json", wooden_stairs), ("wooden_slabs.json", wooden_slabs),
        ("wooden_buttons.json", wooden_buttons), ("wooden_pressure_plates.json", wooden_plates),
        ("wooden_doors.json", wooden_doors), ("wooden_trapdoors.json", wooden_trapdoors),
        ("wooden_fences.json", wooden_fences),
    ]
    for fname, vals in both:
        if not vals:
            continue
        merge_tag(TAGS_BLOCK / fname, vals)
        merge_tag(TAGS_ITEM / fname, vals)

    merge_tag(TAGS_BLOCK / "standing_signs.json", standing_signs)
    merge_tag(TAGS_BLOCK / "wall_signs.json", wall_signs)
    merge_tag(TAGS_BLOCK / "ceiling_hanging_signs.json", ceiling_hanging)
    merge_tag(TAGS_BLOCK / "wall_hanging_signs.json", wall_hanging)
    merge_tag(TAGS_ITEM / "signs.json", [f"{NS}:lunar_sign"])
    merge_tag(TAGS_ITEM / "hanging_signs.json", [f"{NS}:lunar_hanging_sign"])
    # 可燃物
    merge_tag(TAGS_BLOCK / "planks.json", [])


# ---------------------------------------------------------------- main
def main():
    for name, (base, tex, is_wood) in FAMILIES.items():
        gen_models(name, tex, is_wood)

        base_model = f"{NS}:block/{base.split(':')[1]}"
        write(BLOCKSTATES / f"{name}_stairs.json", stairs_blockstate(name))
        write(BLOCKSTATES / f"{name}_slab.json", slab_blockstate(name, base_model))
        write(BLOCKSTATES / f"{name}_button.json", button_blockstate(name))
        write(BLOCKSTATES / f"{name}_pressure_plate.json", pressure_plate_blockstate(name))

        write(MODELS_ITEM / f"{name}_stairs.json", {"parent": f"{NS}:block/{name}_stairs"})
        write(MODELS_ITEM / f"{name}_slab.json", {"parent": f"{NS}:block/{name}_slab"})
        write(MODELS_ITEM / f"{name}_button.json", {"parent": f"{NS}:block/{name}_button_inventory"})
        write(MODELS_ITEM / f"{name}_pressure_plate.json", {"parent": f"{NS}:block/{name}_pressure_plate"})

        write(LOOT / f"{name}_stairs.json", simple_loot(f"{NS}:{name}_stairs"))
        write(LOOT / f"{name}_slab.json", slab_loot(f"{NS}:{name}_slab"))
        write(LOOT / f"{name}_button.json", simple_loot(f"{NS}:{name}_button"))
        write(LOOT / f"{name}_pressure_plate.json", simple_loot(f"{NS}:{name}_pressure_plate"))

        if not is_wood:
            write(BLOCKSTATES / f"{name}_wall.json", wall_blockstate(name))
            write(MODELS_ITEM / f"{name}_wall.json", {"parent": f"{NS}:block/{name}_wall_inventory"})
            write(LOOT / f"{name}_wall.json", simple_loot(f"{NS}:{name}_wall"))
        else:
            write(BLOCKSTATES / f"{name}_fence.json", fence_blockstate(name))
            write(BLOCKSTATES / f"{name}_fence_gate.json", fence_gate_blockstate(name))
            write(BLOCKSTATES / f"{name}_door.json", door_blockstate(name))
            write(BLOCKSTATES / f"{name}_trapdoor.json", trapdoor_blockstate(name))
            sign_blockstates(name)

            write(MODELS_ITEM / f"{name}_fence.json", {"parent": f"{NS}:block/{name}_fence_inventory"})
            write(MODELS_ITEM / f"{name}_fence_gate.json", {"parent": f"{NS}:block/{name}_fence_gate"})
            write(MODELS_ITEM / f"{name}_trapdoor.json", {"parent": f"{NS}:block/{name}_trapdoor_bottom"})
            write(MODELS_ITEM / f"{name}_door.json",
                  {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{name}_door"}})
            write(MODELS_ITEM / f"{name}_sign.json",
                  {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{name}_sign"}})
            write(MODELS_ITEM / f"{name}_hanging_sign.json",
                  {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{name}_hanging_sign"}})

            write(LOOT / f"{name}_fence.json", simple_loot(f"{NS}:{name}_fence"))
            write(LOOT / f"{name}_fence_gate.json", simple_loot(f"{NS}:{name}_fence_gate"))
            write(LOOT / f"{name}_door.json", door_loot(f"{NS}:{name}_door"))
            write(LOOT / f"{name}_trapdoor.json", simple_loot(f"{NS}:{name}_trapdoor"))
            write(LOOT / f"{name}_sign.json", simple_loot(f"{NS}:{name}_sign"))
            write(LOOT / f"{name}_wall_sign.json", simple_loot(f"{NS}:{name}_sign"))
            write(LOOT / f"{name}_hanging_sign.json", simple_loot(f"{NS}:{name}_hanging_sign"))
            write(LOOT / f"{name}_wall_hanging_sign.json", simple_loot(f"{NS}:{name}_hanging_sign"))

        gen_recipes(name, base, is_wood)

    gen_tags()
    print(f"generated {len(written)} files")


if __name__ == "__main__":
    main()
