"""Use local geometry and named material slots to replace packed furniture and decor sheets."""
from copy import deepcopy
import json
import re


WOODS = "acacia bamboo birch cherry crimson dark_oak jungle mangrove oak spruce warped".split()
DYES = "black blue brown cyan gray green light_blue light_gray lime magenta orange pink purple red white yellow".split()
SIDES = ("north", "south", "east", "west", "up", "down")
IRON = "iron_block"
DARK = "gray_concrete"
CERAMIC = "quartz_block_side"
STEEL = "create:block/industrial_iron_block"


def _sprite(name):
    return name if ":" in name else "minecraft:block/" + name


def _png(name):
    space, path = _sprite(name).split(":", 1)
    return "assets/" + space + "/textures/" + path + ".png"


def _model_path(name):
    return "assets/" + name.replace(":", "/models/") + ".json"


def _encode(data):
    return json.dumps(data, separators=(",", ":"), sort_keys=True).encode("ascii")


def _face(element, side, texture, full=False):
    """Project the block material onto a face at roughly one texel unit per model unit."""
    lengths = [min(16, max(1, abs(a - b))) for a, b in zip(element["from"], element["to"])]
    x, y, z = lengths
    w, h = (x, z) if side in ("up", "down") else (z if side in ("east", "west") else x, y)
    if full:
        w, h = 16, 16
    return {"texture": "#" + texture, "uv": [8 - w / 2, 8 - h / 2, 8 + w / 2, 8 + h / 2]}


def _box(low, high, slot, sides=SIDES):
    part = {"from": list(low), "to": list(high)}
    part["faces"] = {side: _face(part, side, slot) for side in sides}
    return part


def _skin(element, slot, full=False):
    for side, face in element["faces"].items():
        face.pop("rotation", None)
        face.update(_face(element, side, slot, full))
    return element


def _lattice(panel):
    # The original inset is a transparent sprite. Replace the two-sided plane with open wooden slats.
    start, end = panel["from"], panel["to"]
    axis = 2 if start[0] == end[0] else 0
    depth = 2 - axis
    for upright in (True, False):
        along = axis if upright else 1
        distance = end[along] - start[along]
        count = 2 if upright else 3
        for index in range(1, count + 1):
            low, high = list(start), list(end)
            centre = low[along] + distance * index / (count + 1)
            low[along], high[along] = centre - 0.35, centre + 0.35
            low[depth] -= 0.4 if upright else 0.3
            high[depth] += 0.4 if upright else 0.3
            yield _box(low, high, "texture")


def _fixture(parent, elements, slots):
    """Retain the original basin recess, hot/cold taps, glass and open lattice."""
    if parent in ("basin", "bath", "bath_head", "bath_bottom", "kitchen_sink"):
        if len(elements) != {"basin": 11, "bath": 18, "bath_head": 11, "bath_bottom": 7, "kitchen_sink": 11}[parent]:
            return None
        slots.update(china=CERAMIC, tap=IRON, hot="red_concrete", cold="blue_concrete")
        layout = {
            "basin": "ccccchbttmm",
            "bath_bottom": "mcccctt",
            "bath_head": "cccchbttmtt",
            "bath": "cccchbttmttmcccctt",
            "kitchen_sink": "mmmmmtthbtt",
        }[parent]
        roles = dict(c="china", t="tap", h="hot", b="cold", m="texture")
        return [_skin(e, roles[k]) for e, k in zip(elements, layout)]
    if parent == "toilet" and len(elements) == 15:
        slots["china"] = CERAMIC
        # Leave a hole in the seat instead of covering the bowl with a fully opaque plank.
        material = [_skin(e, "texture" if i in (3, 4, 5, 6, 9, 10, 11, 12, 13) else "china")
                    for i, e in enumerate(elements) if i != 2]
        for x, z, xx, zz in ((2, 5, 14, 6), (2, 12, 14, 16), (2, 6, 6, 12), (10, 6, 14, 12)):
            material.append(_box((x, 10, z), (xx, 10, zz), "texture", ("up",)))
        return material
    if parent == "storage_jar" and len(elements) == 5:
        slots["glass"] = "glass"
        return [_skin(e, "glass" if i in (1, 2) else "texture", i in (1, 2)) for i, e in enumerate(elements)]
    if parent in ("lattice_fence", "lattice_fence_connection", "lattice_fence_gate_closed", "lattice_fence_gate_open",
                  "lattice_fence_center"):
        result = []
        for e in elements:
            if e["from"][0] == e["to"][0] or e["from"][2] == e["to"][2]:
                result.extend(_lattice(e))
            else:
                result.append(_skin(e, "texture"))
        return result


def _outdoor(parent, elements, slots):
    if parent.startswith("trampoline"):
        slots.update(mat="black_wool", supports=IRON)
        for e in elements:
            bottom, top = e["from"][1], e["to"][1]
            if (bottom, top) not in ((11, 12), (10, 13), (2, 10), (0, 2)):
                return None
            _skin(e, "mat" if bottom == 11 else "texture" if bottom == 10 else "supports")
        return elements
    if parent in ("cooler_open", "cooler_closed") and len(elements) == 2:
        slots.update(lid="white_concrete", recess=DARK)
        box, lid = elements
        _skin(box, "texture")
        _skin(lid, "lid")
        if parent == "cooler_open":
            box["faces"].pop("up", None)
            for x, z, xx, zz in ((1, 3, 15, 4), (1, 12, 15, 13), (1, 4, 2, 12), (14, 4, 15, 12)):
                elements.append(_box((x, 9, z), (xx, 9, zz), "lid", ("up",)))
            interior = _box((2, 9, 4), (14, 3, 12), "recess", ("up", "north", "south", "east", "west"))
            elements.append(interior)
        return elements
    if parent == "grill" and len(elements) == 14:
        slots.update(wheel="black_concrete", metal=IRON, fuel="coal_block", grate="iron_bars")
        for i, e in enumerate(elements):
            role = {0: "wheel", 13: "wheel", 5: "texture", 6: "texture", 7: "grate", 8: "grate"}
            _skin(e, role.get(i, "metal"), i in (7, 8))
        for i in (5, 6):
            elements[i]["faces"].pop("up", None)
            elements[i]["faces"].pop("down", None)
        elements.append(_box((1, 11, 1), (15, 13, 15), "fuel", ("up", "down")))
        return elements


def _appliance(parent, elements, slots):
    if parent in ("lightswitch_off", "lightswitch_on", "doorbell") and len(elements) == 1:
        slots.update(metal=IRON, recess="black_concrete")
        _skin(elements[0], "texture")
        elements.append(_box((6.5, 5.5, 2), (9.5, 10.5, 2.2), "recess"))
        y = {"doorbell": 7, "lightswitch_off": 6, "lightswitch_on": 8}[parent]
        elements.append(_box((7, y, 2.2), (9, y + 2, 3), "metal"))
        return elements
    if parent in ("fridge", "fridge_open", "fridge_closed", "freezer_open", "freezer_closed"):
        slots.update(handle=IRON, gasket=DARK)
        for i, e in enumerate(elements[:]):
            _skin(e, "texture" if i % 4 < 2 else "handle")
            if i == 0 and parent.endswith("_open"):
                # Two pale shelves and a dark liner remain visible behind the swung door.
                e["faces"]["south"].update(_face(e, "south", "gasket"))
                for y in (5, 10):
                    elements.append(_box((1, y, 13), (15, y + 0.5, 14), "handle"))
        return elements
    if parent in ("toaster", "toaster_cooking") and len(elements) == 3:
        slots.update(handle=IRON, slots="black_concrete", live="magma")
        for i, e in enumerate(elements):
            _skin(e, "texture" if i == 1 else "handle")
        for z in (6, 9):
            role = "live" if parent.endswith("_cooking") else "slots"
            elements.append(_box((4, 7.01, z), (12, 7.01, z + 1), role, ("up",)))
        return elements
    if parent in ("electricity_generator_off", "electricity_generator_on") and len(elements) == 4:
        on = parent.endswith("_on")
        slots.update(vent=STEEL, face="furnace_front_on" if on else "furnace_front",
                     indicator="lime_concrete" if on else "red_concrete")
        for i, e in enumerate(elements):
            _skin(e, ("texture", "vent", "vent", "indicator")[i])
        elements[0]["faces"]["south"].update(_face(elements[0], "south", "face", True))
        return elements


def _furniture(name, template, slots):
    if "_ceiling_fan" in name:
        wood, _, finish = name.removesuffix("_ceiling_fan").rpartition("_")
        if wood not in WOODS or finish not in ("dark", "light"):
            return None
        slots.update(texture=wood + "_planks", mount=DARK if finish == "dark" else IRON, lamp="redstone_lamp_on")
        if template in ("ceiling_fan_blade", "ceiling_fan"):
            return "fan"
        return "base"
    for suffix in ("_kitchen_sink", "_storage_jar", "_lattice_fence_gate", "_lattice_fence", "_bath",
                   "_basin", "_toilet", "_trampoline", "_grill", "_cooler"):
        if name.endswith(suffix):
            material = name.removesuffix(suffix)
            if material in WOODS:
                slots["texture"] = material + "_planks"
            elif material in DYES:
                slots["texture"] = material + ("_wool" if suffix == "_trampoline" else "_concrete")
            else:
                return None
            return "outdoor" if suffix in ("_trampoline", "_grill", "_cooler") else "fixture"
    if name.startswith(("dark_", "light_")):
        slots["texture"] = DARK if name.startswith("dark") else "white_concrete"
        return "appliance"


def _refurbished(model, template, name, source):
    slots = {}
    family = _furniture(name, template, slots)
    if not family:
        return None
    if family == "fan":
        # Keep Framework's non-vanilla blade rotations, which are not legal vanilla element angles.
        if source.get("loader") != "framework:open_model":
            return None
        if template == "ceiling_fan_blade":
            return {"texture": slots["texture"]}
        if len(source.get("components", [])) != 17:
            return None
        body = deepcopy(source)
        components = body["components"]
        body["components"] = [_skin(e, "mount") for e in components[:3]]
        body["components"].extend(_skin(e, "texture") for e in components[13:])
        body["components"][1]["faces"]["down"].update(_face(components[1], "down", "lamp", True))
        model.pop("parent")
        model.update(body)
        return slots
    parts = deepcopy(source.get("elements", []))
    if not parts or "loader" in source or any(face.get("texture") != "#texture" for element in parts
                                             for face in element.get("faces", {}).values()):
        return None
    if family == "base":
        if template not in ("ceiling_fan_base_on", "ceiling_fan_base_off") or len(parts) not in (4, 9):
            return None
        # The native light shines through a mask. Give its underside a separate lit or unlit lens.
        parts = [_skin(e, "mount") for e in parts[:3]]
        if template.endswith("_off"):
            slots["lamp"] = "redstone_lamp"
        parts[1]["faces"]["down"].update(_face(parts[1], "down", "lamp", True))
    else:
        handler = {"fixture": _fixture, "outdoor": _outdoor, "appliance": _appliance}[family]
        parts = handler(template, parts, slots)
    if parts:
        model["elements"] = parts
        return slots


def _crockery(name):
    # Build hollow vessels with a visible rim. A single opaque material on the original item sprite
    # would have turned the whole icon, including the handle opening, into a coloured rectangle.
    colour, _, kind = name.partition("_")
    if colour not in ("blue", "terracotta", "wood", "white", "yellow"):
        return None
    if kind not in ("bowl", "cup", "plate", "crockery_combo"):
        return None
    sprite = "handcrafted:block/crockery/" + ("bowl/" if kind == "bowl" else "") + colour + "_crockery"
    parts = []
    if kind in ("plate", "crockery_combo"):
        parts.append(_box([1, 4, 1], [15, 5, 15], "clay"))
        for x, z, xx, zz in ((1, 1, 15, 2), (1, 14, 15, 15), (1, 2, 2, 14), (14, 2, 15, 14)):
            parts.append(_box([x, 5, z], [xx, 6, zz], "clay"))
    if kind != "plate":
        x, z, w, y, h = {"bowl": (2, 2, 12, 4, 6), "cup": (3, 4, 8, 3, 10),
                         "crockery_combo": (5, 5, 6, 5, 7)}[kind]
        parts.append(_box([x, y, z], [x + w, y + 1, z + w], "clay"))
        for a, b, c, d in ((0, 0, w, 1), (0, w - 1, w, w), (0, 1, 1, w - 1), (w - 1, 1, w, w - 1)):
            parts.append(_box([x + a, y + 1, z + b], [x + c, y + h, z + d], "clay"))
        if kind != "bowl":
            for dy in (1, h - 2):
                parts.append(_box([x + w, y + dy, 7], [x + w + 3, y + dy + 1, 9], "clay"))
            parts.append(_box([x + w + 3, y + 1, 7], [x + w + 4, y + h - 1, 9], "clay"))
    return {"parent": "minecraft:block/block", "textures": {"clay": sprite, "particle": "#clay"},
            "display": {"gui": {"rotation": [30, 210, 0], "translation": [0, 1, 0], "scale": [0.78] * 3}},
            "elements": parts}


def _shelf(model, source, overlay):
    match = re.fullmatch(r"handcrafted:block/shelf/overlay/(books|pots|potions|cobwebs)_(left|right|middle|single)",
                         overlay)
    if not match or len(source.get("elements", [])) != 2:
        return None
    subject, section = match.groups()
    x1 = 1.5 if section in ("left", "single") else 0.25
    x2 = 14.5 if section in ("right", "single") else 15.75
    slots = {"books": ("bookshelf",), "cobwebs": ("cobweb",), "pots": ("terracotta", "brown_terracotta"),
             "potions": ("minecraft:item/experience_bottle", "minecraft:item/honey_bottle")}[subject]
    parts = [deepcopy(source["elements"][0])]
    if subject in ("books", "cobwebs"):
        part = _box([x1, 1, -0.015], [x2, 15, -0.015], "overlay", ("north",))
        parts.append(_skin(part, "overlay", True))
    else:
        for index in range(6):
            centre = x1 + (x2 - x1) * (index % 3 + 0.5) / 3
            y = 1.5 + (index // 3) * 7
            x = centre - 2
            if subject == "potions":
                key = "overlay" if index % 2 else "decoration"
                part = _box([x, y, -0.015], [x + 4, y + 4, -0.015], key, ("north",))
                parts.append(_skin(part, key, True))
            else:
                parts.append(_box([x + 0.5, y, -0.35], [x + 3.5, y + 3, 0], "overlay", ("north",)))
                parts.append(_box([x, y + 3, -0.35], [x + 4, y + 4, 0], "decoration", ("north",)))
    model["elements"] = parts
    return dict(zip(("overlay", "decoration"), slots))


def _handcrafted(model, source, covered):
    textures = model["textures"]
    old = textures.get("texture", "")
    if old.startswith("handcrafted:block/trim/") and old.endswith("_normal") and _png(old) not in covered:
        # Normal and thin trim share materials. Preserve the thicker geometry but rescale packed UVs.
        if model.get("parent") not in ("handcrafted:block/trim/normal_corner_trim",
                                       "handcrafted:block/trim/normal_pillar_trim"):
            return None
        parts = deepcopy(source.get("elements", []))
        if len(parts) not in (2, 5):
            return None
        model["elements"] = [_skin(e, "texture") for e in parts]
        return {"texture": old.removesuffix("_normal") + "_thin"}
    overlay = textures.get("overlay", "")
    if model.get("parent") == "handcrafted:block/shelf" and overlay and _png(overlay) not in covered:
        return _shelf(model, source, overlay)
    front = textures.get("front")
    if front == "handcrafted:block/oven/oven_front_on" and _png(front) not in covered:
        return {"front": "furnace_front_on"}


def _board(parts, colour):
    # Board text is rendered separately. Preserve both original display planes at exactly z=3 and z=13.
    for part in parts:
        if all(f.get("texture") == "#7" for f in part["faces"].values()):
            _skin(part, "7")
            if part["from"] == [0, 0, 3]:
                part["faces"]["north"].update(_face(part, "north", "display", True))
            elif part["to"] == [16, 16, 13]:
                part["faces"]["south"].update(_face(part, "south", "display", True))
    return {"7": "dndecor:block/dark_metal/" + colour, "particle": "#7", "display": "black_concrete"}


def _chain():
    parts = []
    # Two perpendicular, interlocking links per block. The next cell closes the half links on the seam.
    for y1, y2 in ((0, 5), (11, 16)):
        for x in (4, 10):
            parts.append(_box([x, y1, 7], [x + 2, y2, 9], "0"))
    for y in (3, 11):
        parts.append(_box([6, y, 7], [10, y + 2, 9], "0"))
    for z in (4, 10):
        parts.append(_box([7, 1, z], [9, 15, z + 2], "0"))
    for y in (1, 13):
        parts.append(_box([7, y, 6], [9, y + 2, 10], "0"))
    return parts


def _decor(model, source, covered):
    textures = model["textures"]
    board = textures.get("7", "")
    parent = model.get("parent", "")
    if board.startswith("dndecor:block/display_boards/") and _png(board) not in covered:
        if parent not in ("dndecor:block/display_board_base/block", "dndecor:block/display_board_base/item"):
            return None
        parts = deepcopy(source.get("elements", []))
        if len(parts) not in (4, 10):
            return None
        model["elements"] = parts
        return _board(parts, board.split("/")[-1])
    old = textures.get("0", "")
    if not old.startswith("dndecor:block/"):
        return None
    material = {"gold": "gold_block", "iron": IRON, "industrial": STEEL, "netherite": "netherite_block",
                "zinc": "create:block/zinc_block", "brass": "create:block/brass_block", "copper": "copper_block",
                "andesite": "create:block/andesite_casing"}.get(old.split("/")[-1])
    if old.startswith("dndecor:block/large_chains/") and parent == "dndecor:block/large_chain" and material:
        # Even previously assigned opaque material sprites need actual links instead of two crossed rectangles.
        model["elements"] = _chain()
        return {"0": material}
    if parent.startswith("dndecor:block/frontlight/") and old.startswith("dndecor:block/frontlight/") and material:
        parts = deepcopy(source.get("elements", []))
        if len(parts) not in (1, 3) or "north" not in parts[0].get("faces", {}):
            return None
        slots = {"0": material, "particle": "#0", "lens": "redstone_lamp" + ("" if "_off" in parent else "_on")}
        for i, e in enumerate(parts):
            if i and "grate" in parent:
                slots["grate"] = "iron_bars"
                _skin(e, "grate", True)
            else:
                _skin(e, "0")
        parts[0]["faces"]["north"].update(_face(parts[0], "north", "lens", True))
        model["elements"] = parts
        return slots


def _macaw(model, source):
    name = model["textures"].get("main", "")
    if not name.startswith("mcwlights:block/") or not name.endswith("_ceiling_fan"):
        return None
    wood = name.split("/")[-1].removesuffix("_ceiling_fan")
    if wood not in WOODS or model.get("parent") != "mcwlights:block/parent/ceiling_fan_light":
        return None
    # The original has four overlapping sets of blades with different UV masks. Keep the primary four
    # full-length blades and their hubs so an opaque wood donor does not make a solid disc.
    parts = deepcopy(source.get("elements", []))
    if len(parts) != 68:
        return None
    for index, part in enumerate(parts[:17]):
        key = "lamp" if index == 3 else "main" if 4 <= index <= 15 else "metal"
        _skin(part, key, index == 3)
    model["elements"] = parts[:17]
    return {"main": wood + "_planks", "particle": "#main", "metal": IRON, "lamp": "redstone_lamp_on"}


def _pine_trim(model, source, covered):
    textures = model["textures"]
    wall = textures.get("0", "") if "layer0" not in textures else textures["layer0"]
    match = re.fullmatch(r"mcwholidays:block/(red|green|blue|purple|yellow|colorful|bottom)_"
                         r"(ornament|garland)_wall_deco_([12])", wall)
    parent = model.get("parent", "")
    if match and _png(wall) not in covered and parent in ("mcwholidays:block/parent/wall_deco",
                                                          "minecraft:item/generated"):
        colour, style, design = match.groups()
        model["textures"] = {}
        is_item = parent == "minecraft:item/generated"
        z = 8 if is_item else 15.9
        if is_item:
            model["parent"] = "minecraft:block/block"
            model["display"] = {"gui": {"rotation": [0, 180, 0], "scale": [0.95] * 3}}
        pieces = []
        if style == "ornament":
            pieces.append(_box([7, 11, z - 1], [9, 15, z], "metal"))
            widths = [3, 5, 6, 6, 5, 3] if design == "1" else [1, 3, 5, 5, 3, 1]
            for i, width in enumerate(widths):
                low = 1 + i * 2
                key = "metal" if design == "2" and i == 3 else "bauble"
                pieces.append(_box([8 - width, low, z - 1.2], [8 + width, low + 2, z], key))
        else:
            for i in range(8):
                y = (11 if colour != "bottom" else 5) - min(i, 7 - i) * (1 if design == "1" else -1)
                pieces.append(_box([i * 2, y - 2, z - 1], [i * 2 + 2, y + 2, z], "pine"))
                if i % 2:
                    key = "bauble" if i != 5 or colour != "colorful" else "other"
                    pieces.append(_box([i * 2 - 1, y - 3, z - 2], [i * 2 + 1, y, z - 1], key))
        model["elements"] = pieces
        material = {"colorful": "red", "bottom": "yellow"}.get(colour, colour)
        return {"particle": "#bauble", "bauble": material + "_glazed_terracotta", "metal": "gold_block",
                "pine": "green_wool", "other": "blue_glazed_terracotta"}
    if not parent.startswith("mcwholidays:block/parent/") or not source.get("elements"):
        return None
    slots = {}
    for slot, value in textures.items():
        if not value.startswith("mcwholidays:block/") or _png(value) in covered:
            continue
        stem = value.split("/")[-1]
        bulb = re.fullmatch(r"(?:(red|green|blue|purple|yellow|orange)_)?christmas_lights(_on)?", stem)
        ornament = re.fullmatch(r"(red|green|blue|purple|yellow)_ornament_wall_deco_([12])", stem)
        if bulb:
            slots[slot] = "actuallyadditions:block/lamp_" + (bulb[1] or "white") + (bulb[2] or "")
        if ornament:
            slots[slot] = ornament[1] + ("_glazed_terracotta" if ornament[2] == "1" else "_concrete")
    if not slots:
        return None
    parts = deepcopy(source["elements"])
    for element in parts:
        keys = {f["texture"].removeprefix("#") for f in element["faces"].values()}
        if not keys.intersection(slots):
            continue
        if len(keys) != 1:
            return None
        key = next(iter(keys))
        span = [abs(x - y) for x, y in zip(element["from"], element["to"])]
        if "christmas_lights" in textures[key] and max(span) >= 8 and min(span) == 0:
            # Reduce flat catenary masks to a narrow cord. Keep the existing rotation and anchoring.
            slots["wire"] = "black_wool"
            key = "wire"
            if span[1] > 1:
                element["to"][1] = element["from"][1] + 0.55
        _skin(element, key, True)
    model["elements"] = parts
    return slots


def _accessories(model, source, originals, protected):
    textures = model["textures"]
    icon = textures.get("layer0", "")
    parent = model.get("parent", "")
    if icon in ("mcwbridges:item/bridge_lantern", "mcwbridges:item/bridge_torch") and len(textures) == 1:
        kind = icon.split("_")[-1]
        template = "assets/mcwbridges/models/block/" + kind + "_side.json"
        if template not in originals or template in protected:
            return None
        parts = deepcopy(originals[template].get("elements", []))
        if len(parts) != (4 if kind == "lantern" else 1):
            return None
        for e in parts:
            for role in ("from", "to"):
                e[role][1] += 5
                e[role][2] += 6.5
            if "rotation" in e:
                e["rotation"]["origin"][1] += 5
                e["rotation"]["origin"][2] += 6.5
        model.update(parent="minecraft:block/block", elements=parts, textures={},
                     display={"gui": {"rotation": [20, 210, 0], "scale": [1.3] * 3}})
        return {kind: kind, "particle": "#" + kind}
    if icon in ("mcwfurnitures:item/cabinet_door", "mcwfurnitures:item/cabinet_drawer") and len(textures) == 1:
        if icon.endswith("_drawer"):
            parts = [_box([1, 5, 5], [15, 11, 7], "panel"), _box([5, 7, 7], [11, 9, 8], "knob")]
            for x in (1, 14):
                parts.append(_box([x, 5, -2], [x + 1, 11, 5], "panel"))
            parts.append(_box([2, 5, -2], [14, 6, 5], "panel"))
        else:
            parts = [_box([3, 1, 7], [13, 15, 9], "panel"), _box([10, 7, 9], [12, 9, 10], "knob")]
        model.update(parent="minecraft:block/block", textures={}, elements=parts)
        return {"panel": "oak_planks", "knob": IRON, "particle": "#panel"}
    if (parent == "mcwfurnitures:block/parent/glass_kitchen_cabinet"
            and textures.get("4") == "mcwfurnitures:block/cabinet"):
        parts = deepcopy(source.get("elements", []))
        if not parts:
            return None
        for part in parts:
            for side, face in part["faces"].items():
                if face.get("texture") == "#4":
                    face.update(_face(part, side, "4", True))
        model["elements"] = parts
        return {"4": "glass"}
    return {k: "stripped_mangrove_log" for k, v in textures.items() if v == "mcwbridges:block/red_stripped_wood"}


def _lantern(model, source):
    textures = model["textures"]
    parent = model.get("parent")
    styles = {"bell": "gold_block", "chain": STEEL, "covered": "copper_block", "cross": IRON,
              "festive": "red_concrete", "striped": "create:block/brass_block", "tavern": "spruce_planks"}
    target = textures.get("lantern", textures.get("0", ""))
    if not target.startswith("mcwlights:block/") or not target.endswith("_lantern"):
        return None
    kind = target.split("/")[-1].removesuffix("_lantern")
    if kind not in styles:
        return None
    wall = parent == "mcwlights:block/parent/wall_lantern"
    hanging = parent == "minecraft:block/template_hanging_lantern"
    if not wall and not hanging and parent != "minecraft:block/template_lantern":
        return None
    y, z = int(hanging), 10 if wall else 8
    pieces = [_box([5, y, z - 3], [11, y + 1, z + 3], "frame"),
              _box([5.25, y + 1, z - 2.75], [10.75, y + 6, z + 2.75], "bulb"),
              _box([5, y + 6, z - 3], [11, y + 7, z + 3], "frame"),
              _box([6, y + 7, z - 2], [10, y + 9, z + 2], "frame")]
    if kind in ("cross", "striped", "chain", "tavern"):
        for level in ((2, 4) if kind == "striped" else (3,)):
            pieces.append(_box([5, y + level, z - 3], [11, y + level + 0.6, z + 3], "frame"))
    if kind in ("covered", "cross", "chain", "tavern"):
        for x in (5, 10.3):
            for depth in (z - 3, z + 2.3):
                pieces.append(_box([x, y + 1, depth], [x + 0.7, y + 6, depth + 0.7], "frame"))
    if wall:
        if len(source.get("elements", [])) != 6:
            return None
        pieces.extend(deepcopy(source["elements"][2:]))
        model["textures"].pop("0")
    else:
        model["textures"].pop("lantern")
        top = 16 if hanging else 11
        for x in (6.5, 8.8):
            pieces.append(_box([x, y + 9, 7.5], [x + 0.7, top - 0.6, 8.5], "frame"))
        pieces.append(_box([6.5, top - 0.6, 7.5], [9.5, top, 8.5], "frame"))
    model["elements"] = pieces
    return {"frame": styles[kind], "bulb": "glowstone", "particle": "#frame", "lantern": "#frame"}


def generate(originals, covered, protected):
    """Only modify recognised variants with available materials. Preserve higher-priority models."""
    result = {}
    prefixes = tuple("assets/" + ns + "/models/" for ns in
                     ("dndecor", "handcrafted", "mcwlights", "refurbished_furniture",
                      "mcwbridges", "mcwfurnitures", "mcwholidays"))
    for path, original in originals.items():
        if not path.startswith(prefixes) or path in protected or not isinstance(original, dict):
            continue
        textures = original.get("textures")
        if not isinstance(textures, dict) or not all(isinstance(v, str) for v in textures.values()):
            continue
        if "loader" in original or "overrides" in original:
            continue
        parent = original.get("parent", "")
        parent_path = _model_path(parent)
        if parent_path in protected and not parent_path.startswith("assets/minecraft/"):
            continue
        source = originals.get(parent_path, {})
        if not isinstance(source, dict):
            continue
        family = path.split("/")[1]
        model = dict(original, textures=dict(textures))
        slots = None
        if family == "handcrafted":
            icon = textures.get("layer0", "")
            if parent == "minecraft:item/generated" and icon.startswith("handcrafted:item/crockery/"):
                if _png(icon) not in covered and len(textures) == 1:
                    icon_model = _crockery(icon.split("/")[-1])
                    if icon_model and _png(icon_model["textures"]["clay"]) in covered:
                        result[path] = _encode(icon_model)
                continue
            slots = _handcrafted(model, source, covered)
        elif family == "refurbished_furniture":
            target = textures.get("texture", "")
            if not target.startswith("refurbished_furniture:block/") or _png(target) in covered:
                continue
            if parent.startswith(("refurbished_furniture:block/", "refurbished_furniture:item/")):
                slots = _refurbished(model, parent.split("/")[-1], target.split("/")[-1], source)
            elif target.endswith("/doorbell") and len(original.get("elements", [])) == 1:
                slots = {"texture": "white_concrete"}
                model["elements"] = _appliance("doorbell", deepcopy(original["elements"]), slots)
                if path.endswith("_pressed.json"):
                    model["elements"][-1]["to"][2] = 2.4
        elif family == "mcwlights" and _png(textures.get("main", "")) not in covered:
            slots = _macaw(model, source) or _lantern(model, source)
        elif family in ("mcwbridges", "mcwfurnitures"):
            slots = _accessories(model, source, originals, protected)
        elif family == "mcwholidays":
            slots = _pine_trim(model, source, covered)
        elif family == "dndecor":
            slots = _decor(model, source, covered)
        if not slots:
            continue
        materials = {k: v if v.startswith("#") else _sprite(v) for k, v in slots.items()}
        if any(_png(v) not in covered for v in materials.values() if not v.startswith("#")):
            continue
        model["textures"].update(materials)
        result[path] = _encode(model)
    return result
