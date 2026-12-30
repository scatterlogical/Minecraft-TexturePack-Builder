"""Chipped pond plants, iron grilles, torches, lanterns and workbench icons."""
from copy import deepcopy
import hashlib
import json
from . import ChipModels as geometry
from . import ModelAudit


BASE = "assets/chipped/"
BLOCK = BASE + "models/block/"
ITEM = BASE + "models/item/"
MC = "minecraft:block/"


def _pad(name):
    material = "green_concrete" if name.startswith("dark_") else "moss_block"
    if name.startswith("light_"):
        material = "lime_terracotta"
    parts = []
    if "micro" in name:
        positions = [(3, 5, 2), (11, 4, 3), (6, 12, 3)]
    elif "paddle" in name:
        positions = [(8, 6, 5)]
    else:
        positions = [(8, 8, 8 if name.startswith("large") else 7)]
    for x, z, radius in positions:
        # Merge adjacent spans to keep both sides watertight without coplanar overlaps.
        spans = []
        for j in range(-radius, radius):
            width = max(1, round((radius ** 2 - (j + 0.5) ** 2) ** 0.5))
            if "rough" in name and j % 3 == 0:
                width = max(1, width - 1)
            left, right = x - width, x + width
            if "broken" in name and j in (-3, -2, -1, 4):
                right -= 4 if j < 0 else 2
            if "pacman" in name and abs(j) < 5:
                right = x + abs(j)
            if "leaf" in name:
                left, right = max(left, 3), min(right, 13)
            if spans and spans[-1][:2] == [left, right]:
                spans[-1][-1] += 1
            else:
                spans.append([left, right, z + j, z + j + 1])
        for a, b, c, d in spans:
            parts.append(geometry._box([a, 0, c], [b, 0.25, d], "pad"))
    if "paddle" in name:
        parts.append(geometry._box([7, 0, 11], [9, 0.25, 16], "stem"))
    if "flowering" in name:
        for x, z in ((5, 7), (9, 7), (7, 5), (7, 9)):
            parts.append(geometry._box([x, 0.25, z], [x + 2, 1.25, z + 2], "flower"))
        parts.append(geometry._box([7, 0.25, 7], [9, 1.75, 9], "center"))
    model = geometry._model(dict(pad=material, stem="green_wool", flower="pink_wool", center="yellow_wool",
                                 particle=material), parts)
    model["display"] = {"gui": {"rotation": [75, 20, 0], "translation": [0, 2, 0], "scale": [0.85] * 3}}
    return model


def _roots(kind):
    accents = {"blue": "blue_orchid", "crimson": "weeping_vines_plant", "flowery": "pink_petals",
               "leafy": "vine", "lush": "cave_vines_plant"}
    if kind == "thin":
        return geometry._model(dict(roots="mangrove_roots_side", particle="mangrove_roots_side"), [
            geometry._box([0, 0, 8], [16, 16, 8], "roots", ("north", "south")),
            geometry._box([8, 0, 0], [8, 16, 16], "roots", ("west", "east"))])
    if kind not in accents:
        return
    parts = [
        geometry._box([0, 0, 8], [16, 16, 8], "roots", ("north", "south")),
        geometry._box([8, 0, 0], [8, 16, 16], "roots", ("west", "east")),
        geometry._box([0, 8, 0], [16, 8, 16], "top", ("up", "down")),
    ]
    for x, z in ((2, 3), (6, 13)):
        faces = {side: {"texture": "#accent", "uv": [0, 0, 16, 16]} for side in ("north", "south")}
        parts.append({"from": [x, 3, z], "to": [x + 8, 11, z], "faces": faces})
    return geometry._model(dict(roots="mangrove_roots_side", top="mangrove_roots_top",
                                accent=accents[kind], particle="mangrove_roots_side"), parts)


def _torch(kind, wall):
    colors = {"crimson": "redstone_block", "green": "lime_concrete", "yellow": "yellow_concrete",
              "lightstick": "sea_lantern"}
    if kind not in colors:
        return
    x, y = (0, 3.5) if wall else (8, 0)
    low = y + (5 if kind == "lightstick" else 8)
    parts = [geometry._box([x - 1, y, 7], [x + 1, low, 9], "handle"),
             geometry._box([x - 1.5, low, 6.5], [x + 1.5, y + 10, 9.5], "lamp")]
    if wall:
        for part in parts:
            part["rotation"] = {"axis": "z", "angle": -22.5, "origin": [0, 3.5, 8]}
    return geometry._model(dict(lamp=colors[kind], particle=colors[kind], handle="dark_oak_planks"), parts)


def _bars(name, shape):
    vined = name == "vined_iron_bars"
    if shape == "item":
        parts = [geometry._box([x, 0, 7], [x + 2, 16, 9], "post") for x in (2, 7, 12)]
        for x in (4, 9):
            for y in (2, 12):
                parts.append(geometry._box([x, y, 7.5], [x + 3, y + 2, 8.5], "band"))
    elif shape == "post":
        parts = [geometry._box([7, 0, 7], [9, 16, 9], "post", ("down", "up"))]
    elif shape in ("noside", "noside_alt"):
        face = "north" if shape == "noside" else "east"
        parts = [geometry._box([7, 0, 7], [9, 16, 9], "post", (face,))]
    elif shape in ("side", "side_alt"):
        z = 0 if shape == "side" else 9
        face = "north" if shape == "side" else "south"
        parts = [geometry._box([7, 0, 7], [9, 16, 9], "post", (face,))]
        parts.extend(geometry._box([7, y, z], [9, y + 2, z + 7], "band") for y in (2, 12))
        parts.extend(geometry._box([7.25, a, z + 3], [8.75, b, z + 5], "post")
                     for a, b in ((0, 2), (4, 12), (14, 16)))
    else:
        return
    band = "moss_block" if vined else "polished_deepslate"
    return geometry._model(dict(post="iron_block", band=band, particle="iron_block"), parts)


def _tool(name):
    if name == "alchemy_book":
        return {"parent": "minecraft:item/generated", "textures": {"layer0": "minecraft:item/enchanted_book"}}
    if name == "needles":
        parts = [geometry._box([x, 1, 7], [x + 0.75, 14, 7.75], "steel") for x in (4, 8, 12)]
        parts.extend(geometry._box([x - 0.5, 14, 6.5], [x + 1.25, 15, 8.25], "trim") for x in (4, 8, 12))
    elif name == "saw":
        parts = [geometry._box([1, 6, 7], [12, 10, 9], "steel"), geometry._box([12, 5, 6], [15, 11, 10], "grip")]
        parts.extend(geometry._box([x, 5, 7.5], [x + 1, 6, 8.5], "steel") for x in (1, 3, 5, 7, 9, 11))
    else:
        return
    return geometry._model(dict(steel="iron_block", grip="oak_planks", trim="gold_block", particle="iron_block"), parts)


# Match the exact element order. Each token assigns one original workbench part to a full donor face.
BENCHES = {
    "alchemy_bench": (
        "d022cfd822e601d0984992e37f8c3fffd3dec2db7af980dedc89bcb9efd4b0cb",
        "dark_oak_planks stripped_dark_oak_log*4 iron_bars*2 purple_wool*3 terracotta brewing_stand "
        "crafting_table_top bookcase*12 iron_bars*2",
    ),
    "botanist_workbench": (
        "e8597bc91c1e02dcea18b3b3f8c7ce76480c46cc637c669e886d2025a475a893",
        "item/book spruce_planks birch_planks oak_planks stripped_oak_log*2 barrel_side iron_block "
        "copper_block chain*3 terracotta*4 pink_tulip*2 terracotta dirt terracotta*4 "
        "lily_of_the_valley*2 green_wool*3 dirt",
    ),
    "carpenters_table": (
        "2518589df92deb33b9cd4f9b6db72772604014b68234b66fa5d8e08ca94aba6f",
        "spruce_log*4 oak_planks stripped_oak_log stonecutter_saw spruce_planks birch_planks "
        "item/iron_axe",
    ),
    "glassblower": (
        "789a0851c0f719ee652629ac9c02f566846b4e478596d7fcf8021b4f6e961884",
        "furnace_side polished_andesite dark_oak_log*2 glass iron_bars*3 item/glass_bottle",
    ),
    "loom_table": (
        "54f027f0746bacdbea54bdd3846ff47d1992aded18d6516538c484c384d0dbee",
        "spruce_planks*4 white_wool loom_front stripped_spruce_log*2 loom_side dark_oak_log*4 "
        "spruce_planks item/shears red_wool",
    ),
    "mason_table": (
        "2ca0b48bb9a215a33fe15b8bd37e77544ac7e6a746cf959bb217b724930590cc",
        "polished_andesite*4 grindstone_side iron_block*2 stone_bricks*4 iron_bars*4 item/iron_pickaxe",
    ),
    "tinkering_table": (
        "41867e0a3b9d2911add989166923f17a88bf94dc94439a73980065082ad620b5",
        "spruce_planks oak_planks stripped_dark_oak_log*4 spruce_planks barrel_side gold_block "
        "crafting_table_top copper_block lever*2 iron_block lever*2 redstone_lamp_on lever*2 "
        "iron_block*5",
    ),
}


def _bench(name, model):
    expected, groups = BENCHES[name]
    if hashlib.sha256(json.dumps(model, sort_keys=True).encode("ascii")).hexdigest() != expected:
        return
    assignments = []
    for group in groups.split():
        material, _, size = group.partition("*")
        assignments.extend([material] * int(size or 1))
    result = deepcopy(model)
    result.pop("texture_size", None)
    parts = result["elements"]
    textures = {"particle": MC + ("oak_planks" if name != "mason_table" else "polished_andesite")}
    for part, material in zip(parts, assignments, strict=True):
        for side, face in part["faces"].items():
            donor = material
            if material == "bookcase":
                donor = ("red_wool", "blue_wool", "green_wool")[int(part["from"][1] // 2.25) % 3]
                if any(a == b for a, b in zip(part["from"], part["to"])):
                    donor = "item/book"
            if material == "furnace_side" and side in ("north", "south"):
                donor = "furnace_front_on"
            if material == "grindstone_side" and side not in ("north", "south"):
                donor = "grindstone_round"
            if material == "loom_side" and side in ("north", "south"):
                donor = "loom_front"
            key = donor.replace("/", "_")
            textures[key] = ("minecraft:" if "/" in donor else MC) + donor
            face.update(texture="#" + key, uv=[0, 0, 16, 16])
    result["textures"] = textures
    return result


def _block(path, model):
    name = path[len(BLOCK):-5]
    parent = model.get("parent", "")
    if name in BENCHES:
        return _bench(name, model)
    if parent == MC + "lily_pad":
        return _pad(name)
    if parent == MC + "mangrove_roots":
        return _roots(name.removesuffix("_mangrove_roots"))
    if "redstone_" in name and parent in (MC + "template_torch", MC + "template_torch_wall"):
        return _torch(name.split("_redstone_")[0], "_wall_" in name)
    if "_iron_bars_pane_" in name and parent.startswith(MC + "template_glass_pane"):
        base, shape = name.split("_pane_", 1)
        if base in ("supported_iron_bars", "vined_iron_bars"):
            return _bars(base, shape)
    if name in ("paper_lantern", "paper_lantern_2", "paper_lantern_2_hanging"):
        height = 9 if name == "paper_lantern" else 6
        y = 9 if name.endswith("hanging") else 3
        parts = [geometry._box([4, y, 4], [12, y + height, 12], "shade"),
                 geometry._box([4, y - 1, 4], [12, y, 12], "trim"),
                 geometry._box([4, y + height, 4], [12, y + height + 1, 12], "trim")]
        return geometry._model(dict(shade="white_wool", trim="spruce_planks", particle="white_wool"), parts)
    if parent in (MC + "cube_column", MC + "cube_column_horizontal"):
        side = model.get("textures", {}).get("side", "")
        if not side.startswith("chipped:block/") or side.count("/") != 2:
            return
        _, material, stem = side.split("/")
        if material.endswith(("_log", "_stem")) and not material.startswith("stripped"):
            style = stem.removesuffix("_" + material)
            motifs = {"overgrown": ("moss_block", geometry._frame(2)),
                      "shrooming": ("shroomlight", geometry._frame(1, 2)),
                      "edge_cut": ("stripped_" + material, geometry._posts(0, 13, size=3)),
                      "firewood": ("stripped_" + material, geometry._bands(0, 4, 8, 12))}
            if style in motifs:
                trim, strokes = motifs[style]
                return geometry._inlay(material, trim, strokes, material + "_top", parent.endswith("_horizontal"))


def generate(originals, covered, protected):
    output = {}
    for path, model in sorted(originals.items()):
        if not path.startswith((BLOCK, ITEM)) or path in protected or "loader" in model or "overrides" in model:
            continue
        slots = ModelAudit.textures(model)
        if not slots or not all(isinstance(v, str) for v in slots.values()):
            continue
        missing = {ModelAudit.resource(v) for v in slots.values() if v.startswith("chipped:")} - covered
        if not missing or missing & protected:
            continue
        vine = {"lush_vine": "cave_vines_plant", "warped_vine": "twisting_vines_plant",
                "nether_vine": "weeping_vines_plant", "poisonous_vine": "vine"}.get(path.split("/")[-1][:-5])
        if vine and len(missing) == 1 and next(iter(missing)).startswith(BASE + "textures/block/vine/"):
            target = next(iter(missing))
            if ModelAudit.resource(MC + vine) in covered:
                replacements = {k: MC + vine if ModelAudit.resource(v) == target else v for k, v in slots.items()}
                result = dict(model, textures=replacements)
                output[path] = json.dumps(result, sort_keys=True, separators=(",", ":")).encode("ascii")
            continue
        if (path.startswith(BLOCK) and model.get("parent") == MC + "cube_column"
                and slots.get("end") == "chipped:block/mushroom_stem/smooth_mushroom_stem"
                and ModelAudit.resource(slots.get("side")) in covered
                and ModelAudit.resource(MC + "mushroom_block_inside") in covered):
            result = dict(model, textures=dict(slots, end=MC + "mushroom_block_inside"))
            output[path] = json.dumps(result, sort_keys=True, separators=(",", ":")).encode("ascii")
            continue
        if path.startswith(BLOCK):
            result = _block(path, model)
        elif model.get("parent") == "minecraft:item/generated":
            name = path[len(ITEM):-5]
            if BLOCK + name + ".json" in output:
                result = {"parent": "chipped:block/" + name}
            elif name in ("supported_iron_bars", "vined_iron_bars"):
                result = _bars(name, "item")
            else:
                result = _tool(name)
        else:
            continue
        if result and all(ModelAudit.resource(sprite) in covered for sprite in result.get("textures", {}).values()):
            output[path] = json.dumps(result, sort_keys=True, separators=(",", ":")).encode("ascii")
    return output
