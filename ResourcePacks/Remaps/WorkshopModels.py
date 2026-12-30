"""Model recipes for magic instruments, multipart casings and coloured furnishings."""
import json
import re

from . import ModelAudit
from .Furnishings import EXTRA_DYES, DYES
from .Festive import _holder


SIDES = ("north", "east", "south", "west", "up", "down")
BLOCK = "minecraft:block/"
FAMILY = "assets/dyenamicsandfriends/models/"


def _box(slot, low, high):
    return {"from": low, "to": high, "faces": {side: {"texture": "#" + slot} for side in SIDES}}


def _piece(slots, parts):
    return {"parent": "minecraft:block/block", "ambientocclusion": False,
            "textures": dict(slots, particle="#" + next(iter(slots))), "elements": parts}


def _strands(center, top, bottom, wool, item=False):
    # The centre and wall templates have different normals. Leave the gaps between the cords open.
    z = 8 if center else 1

    def cord(left, low, right, high, depth, slot):
        a = [left, low, z - depth]
        b = [right, high, z + depth]
        return _box(slot, a if center else a[::-1], b if center else b[::-1])

    parts = []
    if top:
        parts.append(cord(0, 14, 16, 16, 1, "rod"))
    for i in (2, 6, 10, 14):
        y = 1 if bottom else 0
        parts.append(cord(i - 0.5, y, i + 0.5, 14 if top else 16, 0.5, "thread"))
        if bottom:
            parts.append(cord(i - 1, 0, i + 1, 1, 1, "rod"))
    model = _piece({"thread": wool, "rod": BLOCK + "honeycomb_block"}, parts)
    if item:
        model["display"] = {"gui": {"rotation": [10, -15, 0], "scale": [0.85] * 3}}
    return model


def _curtain(state, wool, left):
    # Original Furnish planes face north at z=15. A narrow waist keeps the view through an open window.
    bands = {
        "compact": [(0, 5, 6), (5, 7, 4), (7, 12, 5), (12, 16, 8)],
        "top": [(0, 6, 4), (6, 11, 6), (11, 14, 8), (14, 16, 10)],
        "middle": [(0, 7, 4), (7, 9, 3), (9, 16, 4)],
        "bottom": [(0, 4, 7), (4, 11, 5), (11, 16, 4)],
    }
    parts = []
    for low, high, width in bands[state]:
        for index, x in enumerate(range(0, width, 2)):
            a, b = x, min(width, x + 2)
            if left:
                a, b = 16 - b, 16 - a
            front = 14 if index % 2 else 14.5
            slot = "trim" if (high - low == 2 and low in (5, 7)) else "cloth"
            parts.append(_box(slot, [a, low, front], [b, high, 15.5]))
    return _piece({"cloth": wool, "trim": BLOCK + "gold_block"}, parts)


def _dyed(path, original, originals):
    name = path[len(FAMILY):-5]
    match = re.fullmatch(r"block/furnish/curtain/(.+)_open_(left|right)_(compact|top|middle|bottom)", name)
    if match and match[1] in EXTRA_DYES:
        parts = original.get("elements", [])
        if len(parts) == 1 and parts[0].get("from") == [0, 0, 15] and parts[0].get("to") == [16, 16, 15]:
            return _curtain(match[3], "dyenamics:block/" + match[1] + "_wool", match[2] == "left")
    match = re.fullmatch(r"block/bumblezone/string_curtain/(.+)_(wall|center)_(top_end|top|middle|bottom)", name)
    if match and match[1] in EXTRA_DYES:
        expected = "dyenamicsandfriends:block/bumblezone/template_" + match[2] + "_" + match[3]
        if original.get("parent") == expected and ModelAudit.parent(original) in originals:
            return _strands(match[2] == "center", "top" in match[3], match[3] in ("top_end", "bottom"),
                            "dyenamics:block/" + match[1] + "_wool")
    match = re.fullmatch(r"block/suppsquared/sacks/(.+)_open", name)
    if match and match[1] in EXTRA_DYES and original.get("parent") == "supplementaries:block/sack_open":
        if ModelAudit.parent(original) in originals:
            cloth = "dyenamics:block/" + match[1] + "_wool"
            return _piece({"cloth": cloth, "inside": BLOCK + "black_wool"}, [
                _box("cloth", [2, 0, 2], [14, 12, 14]), _box("inside", [4, 12, 4], [12, 12.2, 12]),
                _box("cloth", [3, 12, 3], [13, 14, 4]), _box("cloth", [3, 12, 12], [13, 14, 13]),
                _box("cloth", [3, 12, 4], [4, 14, 12]), _box("cloth", [12, 12, 4], [13, 14, 12])])
    if not name.startswith("item/") or original.get("parent") not in ("item/generated", "minecraft:item/generated"):
        return
    for dye in EXTRA_DYES:
        solid = "dyenamics:block/" + dye + "_concrete"
        if name == f"item/bumblezone_{dye}_string_curtain":
            return _strands(True, True, True, "dyenamics:block/" + dye + "_wool", True)
        if name in (f"item/supplementaries_{dye}_candle_holder", f"item/suppsquared_{dye}_gold_candle_holder"):
            result = _holder(solid)
            if "supplementaries" in name:
                result["textures"]["metal"] = BLOCK + "iron_block"
            return result
        if name == f"item/bumblezone_{dye}_super_candle_base":
            return _piece({"wax": solid, "wick": BLOCK + "black_wool"}, [
                _box("wax", [4, 0, 4], [12, 13, 12]), _box("wick", [7.5, 13, 7.5], [8.5, 15, 8.5])])
        if name == f"item/chalk_{dye}_chalk":
            return _piece({"chalk": solid}, [_box("chalk", [6, 2, 6], [10, 14, 10])])
        if name == f"item/chalk/chalk_box_{dye}":
            parts = [_box("wood", [1, 2, 4], [15, 7, 12])]
            parts += [_box("chalk", [x, 7, 6], [x + 2, 12, 8]) for x in (3, 7, 11)]
            return _piece({"chalk": solid, "wood": BLOCK + "oak_planks"}, parts)


def _instrument(name, model):
    match = re.fullmatch(r"(.+)/(searching|[0-7])", name)
    if not match or model.get("parent") != "minecraft:item/handheld":
        return
    family, state = match.groups()
    tiers = {
        "divination_rod_t1": "copper_block", "divination_rod_t2": "iron_block",
        "divination_rod_t3": "gold_block", "divination_rod_t4": "diamond_block",
        "amethyst_divination_rod": "amethyst_block", "true_sight_staff": "emerald_block",
        "sulfur_attuned_divination_rod_abundant": "green_concrete",
        "sulfur_attuned_divination_rod_common": "blue_concrete",
        "sulfur_attuned_divination_rod_rare": "purple_concrete",
        "sulfur_attuned_divination_rod_precious": "orange_concrete",
    }
    if family not in tiers or state == "searching":
        # Keep animated search feedback in the original mod.
        return
    parts = [_box("grip", [7, 0, 7], [9, 3, 9]), _box("trim", [6, 3, 7], [10, 4, 9]),
             _box("trim", [6, 4, 7], [7, 12, 9]), _box("trim", [9, 4, 7], [10, 12, 9])]
    level = int(state) + 1
    parts.append(_box("signal", [7, 4, 7.1], [9, 4 + level, 8.9]))
    if level < 8:
        parts.append(_box("grip", [7, 4 + level, 7.1], [9, 12, 8.9]))
    parts += [_box("trim", [5, 12, 7], [11, 13, 9]), _box("trim", [5, 13, 7], [6, 16, 9]),
              _box("trim", [10, 13, 7], [11, 16, 9])]
    if "sulfur" in family or family == "true_sight_staff":
        parts.append(_box("gem", [7, 13, 7], [9, 15, 9]))
    result = _piece({"grip": BLOCK + "black_wool", "trim": BLOCK + tiers[family],
                     "signal": BLOCK + "sea_lantern", "gem": BLOCK + "gold_block"}, parts)
    result["display"] = {
        "gui": {"rotation": [0, 0, -35], "scale": [1.05] * 3},
        "thirdperson_righthand": {"rotation": [0, -65, 5], "translation": [0, 4, 1], "scale": [0.9] * 3},
        "firstperson_righthand": {"rotation": [0, -40, 5], "translation": [1, 3, 1], "scale": [0.8] * 3},
    }
    return result


def _vessel(name, model):
    match = re.fullmatch(r"(aureal_tank|blood_test_tube)(?:/\1)?(_max)?(?:_([0-5]))?", name)
    if not match or model.get("parent") != "minecraft:item/generated":
        return
    tank = match[1] == "aureal_tank"
    stage = int(match[3]) + 1 if match[3] else 0
    width = 4 if tank else 2
    cap = "diamond_block" if match[2] else ("gold_block" if tank else "spruce_planks")
    x, r = 8 - width, 8 + width
    parts = [_box("rim", [x, 1, x], [r, 2, r]), _box("rim", [x, 13, x], [r, 15, r])]
    for a in (x, r - 1):
        for b in (x, r - 1):
            parts.append(_box("rim", [a, 2, b], [a + 1, 13, b + 1]))
    if stage:
        height = 11 * stage / (4 if tank else 6)
        parts.append(_box("liquid", [x + 1, 2, x + 1], [r - 1, 2 + height, r - 1]))
    result = _piece({"rim": BLOCK + cap, "liquid": BLOCK + ("yellow_concrete" if tank else "redstone_block")}, parts)
    if "overrides" in model:
        result["overrides"] = model["overrides"]
    result["display"] = {"gui": {"rotation": [10, -18, 0], "scale": [1] * 3}}
    return result


def _catcher(name, model):
    if model.get("parent") != "forbidden_arcanus:item/template_quantum_catcher":
        return
    shade = name.removesuffix("_quantum_catcher")
    if shade not in DYES and name != "quantum_catcher":
        return
    shell = shade + "_concrete" if shade in DYES else "gold_block"
    parts = []
    for y in (2, 12):
        for z in (2, 12):
            parts.append(_box("frame", [2, y, z], [14, y + 2, z + 2]))
        for x in (2, 12):
            parts.append(_box("frame", [x, y, 4], [x + 2, y + 2, 12]))
    for x in (2, 12):
        for z in (2, 12):
            parts.append(_box("frame", [x, 4, z], [x + 2, 12, z + 2]))
    parts.append(_box("core", [5, 5, 5], [11, 11, 11]))
    return _piece({"frame": BLOCK + shell, "core": BLOCK + "amethyst_block"}, parts)


def _casing(model):
    # Use each original side code to position the trim. Keep the facing of every multiblock seam.
    if model.get("parent") not in ("minecraft:block/cube", "minecraft:block/cube_all"):
        return
    slots = model["textures"]
    base = slots.get("all", slots.get("particle", ""))
    match = re.fullmatch(r"neovitae:block/(swift_|hellforged_)?sanguine_casing", base)
    if not match:
        return
    material = {None: "red_nether_bricks", "swift_": "cut_copper", "hellforged_": "polished_blackstone"}[match[1]]
    parts = []
    for face in SIDES:
        sprite = slots.get(face, base)
        code = sprite.removeprefix("neovitae:block/sanguine_crafter/" + base.split("/")[-1] + "_")
        if sprite == base:
            code = "tblr"
        elif code != "open" and not re.fullmatch("[tblr_]+", code):
            return
        if code == "open":
            code = ""
        left, right = 2 if "l" in code else 0, 14 if "r" in code else 16
        top, bottom = 2 if "t" in code else 0, 14 if "b" in code else 16
        rects = [(left, top, right, bottom, "plate"), (0, 0, 16, top, "rim"), (0, bottom, 16, 16, "rim"),
                 (0, top, left, bottom, "rim"), (right, top, 16, bottom, "rim")]
        if "_" in code:
            # Mark the first endpoint so reversed diagonal codes remain distinct.
            rects = [r for r in rects if r[4] != "plate"]
            rects.extend([(4, 2, 12, 14, "plate"), (2, 4, 4, 12, "plate"), (12, 4, 14, 12, "plate")])
            for u in (2, 12):
                for v in (2, 12):
                    corner = ("t" if v == 2 else "b") + ("l" if u == 2 else "r")
                    slot = "stud" if corner == code.split("_")[0] else "plate"
                    rects.append((u, v, u + 2, v + 2, slot))
        for a, b, c, d, slot in rects:
            if a == c or b == d:
                continue
            lo, hi = {
                "north": ([16 - c, 16 - d, 0], [16 - a, 16 - b, 16]),
                "south": ([a, 16 - d, 0], [c, 16 - b, 16]),
                "east": ([0, 16 - d, 16 - c], [16, 16 - b, 16 - a]),
                "west": ([0, 16 - d, a], [16, 16 - b, c]),
                "up": ([a, 0, b], [c, 16, d]),
                "down": ([a, 0, 16 - d], [c, 16, 16 - b]),
            }[face]
            spec = {"texture": "#" + slot, "cullface": face, "uv": [a, b, c, d]}
            parts.append({"from": lo, "to": hi, "faces": {face: spec}})
    return _piece({"plate": BLOCK + material, "rim": BLOCK + "netherite_block", "stud": BLOCK + "gold_block"}, parts)


def generate(originals, covered, protected):
    output = {}
    namespaces = {"dyenamicsandfriends", "neovitae", "forbidden_arcanus", "theurgy", "occultism"}
    for path, model in originals.items():
        if path in protected or "/models/" not in path or "loader" in model:
            continue
        namespace = path.split("/")[1]
        if namespace not in namespaces:
            continue
        slots = ModelAudit.textures(model)
        if not slots or not all(isinstance(v, str) for v in slots.values()):
            continue
        name = path.split("/models/")[1][:-5]
        result = None
        if namespace == "dyenamicsandfriends":
            result = _dyed(path, model, originals)
        elif namespace == "neovitae" and name.startswith("block/") and "sanguine_casing" in name:
            result = _casing(model)
        elif namespace == "forbidden_arcanus" and name.startswith("item/"):
            result = _vessel(name[5:], model) or _catcher(name[5:], model)
        elif namespace == "theurgy" and name.startswith("item/"):
            result = _instrument(name[5:], model)
        elif namespace == "occultism":
            if re.fullmatch("item/true_sight_staff_[0-7]", name):
                result = _instrument("true_sight_staff/" + name[-1], model)
        if not result or model.get("overrides") != result.get("overrides"):
            continue
        old = {ModelAudit.resource(v) for v in slots.values()} - {None}
        if old & covered or old & protected:
            continue
        if all(ModelAudit.resource(v) in covered for v in result["textures"].values() if not v.startswith("#")):
            output[path] = json.dumps(result, separators=(",", ":"), sort_keys=True).encode("ascii")
    return output
