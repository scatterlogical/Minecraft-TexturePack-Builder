"""Silent Gear workstations and static components, plus Ars Elemental block and item models."""
from copy import deepcopy
import re

from .DecorModels import _box, _encode, _face, _png, _skin, _sprite


# These are material slots from the native model, never the custom assembled-tool renderer.
WORKSHOP = {
    "alloy_smelter_pieces": "create:block/industrial_iron_block",
    "alloy_smelter_heater": "blast_furnace_front_on",
    "metal": "magma",
    "grader_lense": "actuallyadditions:block/diamatine_crystal_block",
    "grader_lense_on": "actuallyadditions:block/empowered_diamatine_crystal_block",
    "glass_pieces": "glass",
    "press_hammer_off": "piston_side",
    "press_hammer_on": "create:block/mechanical_press_top",
    "crystalizer_core": "actuallyadditions:block/palis_crystal_block",
    "crystalizer_core_on": "actuallyadditions:block/empowered_palis_crystal_block",
    "crystal": "actuallyadditions:block/empowered_emeradic_crystal_block",
    "cloth": "white_wool",
    "belt": "black_concrete",
    "belt_on": "create:block/belt",
    "salvager_pistons": "piston_side",
    "salvager_pistons_on": "piston_top",
    "small": "minecraft:item/end_crystal",
    "stone_anvil": "polished_andesite",
}
KITS = {"very_crude": "oak_planks", "crude": "spruce_planks", "sturdy": "iron_block",
        "crimson": "silentgear:block/crimson_steel_block", "azure": "silentgear:block/azure_electrum_block"}
# Silvery donors keep the built-in material tint in layer zero.
PARTS = {
    "boot_plates": "iron_boots", "chestplate_plates": "iron_chestplate", "helmet_plates": "iron_helmet",
    "legging_plates": "iron_leggings", "elytra_wings": "elytra", "fishing_reel_and_hook": "fishing_rod",
    "necklace_chain": "aether:item/accessories/iron_pendant", "ring_shank": "aether:item/accessories/iron_ring",
    "prospector_hammer_head": "silentgear:item/hammer/main_generic_hc",
    "saw_blade": "create:block/static_saw", "shear_blades": "shears",
    "slingshot_limbs": "silentgear:item/crossbow/main_generic_hc", "trident_prongs": "trident",
}
PATTERNS = {
    "bracelet": "aether:item/accessories/golden_ring", "coating": "glass_bottle", "elytra": "elytra",
    "knife": "farmersdelight:item/iron_knife", "lining": "leather", "necklace": "aether:item/accessories/iron_pendant",
    "ring": "aether:item/accessories/iron_ring", "saw": "create:block/static_saw", "shears": "shears",
    "spear": "iron_spear", "trident": "trident",
}
MATERIALS = {
    "alloy_ingot": "iron_ingot", "custom_ingot": "iron_ingot", "crude_alloy": "alltheores:item/raw_silver",
    "super_alloy": "alltheores:item/silver_ingot", "sheet_metal": "alltheores:item/iron_plate",
    "custom_gem": "quartz", "hybrid_gem": "quartz",
}


def _item(name):
    return name if ":" in name else "minecraft:item/" + name


def _labelled_case(material, tier):
    parts = [_box((1, 3, 4), (15, 9, 12), "case"), _box((1, 9, 4), (15, 11, 12), "lid"),
             _box((5, 13, 7), (11, 14, 9), "metal")]
    for x in (4, 11):
        parts.append(_box((x, 11, 7), (x + 1, 14, 9), "metal"))
    for z in (3.5, 12):
        parts.append(_box((7, 8, z), (9, 10, z + 0.5), "catch"))
    for i in range(tier):
        x = 8 - tier + i * 2
        parts.append(_box((x, 4, 12), (x + 1, 6, 12.25), "metal"))
    return {"parent": "minecraft:block/block", "elements": parts,
            "textures": {"case": _sprite(material), "lid": _sprite("gray_concrete"), "particle": "#case",
                         "metal": _sprite("iron_block"), "catch": _sprite("gold_block")},
            "display": {"gui": {"rotation": [20, 205, 0], "scale": [0.82] * 3}}}


def _workstation(model, covered):
    slots = model["textures"]
    changes = {}
    for key, value in slots.items():
        if value.startswith("silentgear:block/") and _png(value) not in covered:
            name = value.split("/")[-1]
            replacement = WORKSHOP.get(name)
            if replacement:
                if name == "press_hammer_on" and _png(replacement) not in covered:
                    replacement = "piston_top"
                if name == "belt_on" and _png(replacement) not in covered:
                    replacement = "gray_wool"
                changes[key] = _sprite(replacement)
    if not changes or not model.get("elements"):
        return None
    for part in model["elements"]:
        for side, face in part["faces"].items():
            slot = face["texture"].removeprefix("#")
            if slot == "missing" and slots.get("5", "").startswith("silentgear:block/grader_lense"):
                slot = "5"
            if slot in changes:
                fit = slots[slot].endswith(("/glass_pieces", "/alloy_smelter_heater", "/small"))
                face.update(_face(part, side, slot, fit))
    slots.update(changes)
    return model


def _part_shape(name):
    # Neutral metals are tinted by CompoundPartItem.getColor at runtime. Avoid hard-coding an alloy hue.
    shapes = {
        "bracelet_band": [(2, 4, 5, 12), (11, 4, 14, 12), (5, 10, 11, 13), (5, 3, 11, 6)],
        "setting": [(3, 4, 13, 7), (4, 7, 6, 11), (10, 7, 12, 11), (7, 7, 9, 9)],
        "tip": [(5, 3, 11, 6), (6, 6, 10, 10), (7, 10, 9, 14)],
        "coating": [(4, 3, 12, 9), (6, 9, 10, 12)],
    }
    parts = []
    for x, y, xx, yy in shapes[name]:
        part = _box((x, y, 6), (xx, yy, 10), "metal")
        for face in part["faces"].values():
            face["tintindex"] = 0
        parts.append(part)
    if name == "coating":
        parts.append(_box((5, 12, 5), (11, 14, 11), "lid"))
        parts.append(_box((3, 2, 5), (13, 10, 11), "glass"))
    parts.append(_box((11, 1, 10), (15, 5, 11), "badge"))
    return {"parent": "minecraft:block/block", "elements": parts,
            "textures": {"metal": _sprite("iron_block"), "badge": _sprite("gold_block"), "particle": "#metal",
                         "lid": _sprite("spruce_planks"), "glass": _sprite("glass")},
            "display": {"gui": {"rotation": [12, 195, 0], "scale": [0.9] * 3}}}


def _silent(name, model):
    slots = model["textures"]
    if name == "shield_base" and slots == {"0": "silentgear:item/shield_base"}:
        parts = model.get("elements", [])
        if [e.get("name") for e in parts] != ["handle", "inner", "outer1", "outer2", "outer3", "outer4"]:
            return None
        # The original tints the handle/frame with the rod and the panel with the main material.
        for i, part in enumerate(parts):
            _skin(part, "panel" if i == 1 else "rim")
        model["textures"] = {"panel": _sprite("stripped_birch_log"), "rim": _sprite("iron_block"),
                             "particle": "#panel"}
        return model
    if model.get("parent") != "minecraft:item/generated" or set(model) != {"parent", "textures"}:
        return None
    primary = slots.get("layer0", "")
    if name.endswith("_repair_kit") and primary == "silentgear:item/" + name:
        tier = name.removesuffix("_repair_kit")
        if tier in KITS:
            return _labelled_case(KITS[tier], list(KITS).index(tier) + 1)
    if "silentgear:item/part_marker" in slots.values():
        if name in PARTS:
            model["textures"] = {"layer0": _item(PARTS[name]), "layer1": "silentgear:item/part_marker"}
            return model
        if name in ("bracelet_band", "setting", "coating", "tip"):
            return _part_shape(name)
    if name in MATERIALS and slots.get("layer1") == primary + "_highlight":
        model["textures"] = {"layer0": _item(MATERIALS[name])}
        return model
    if primary in ("silentgear:item/blueprint", "silentgear:item/template"):
        pattern = slots.get("layer1", "").removeprefix("silentgear:item/blueprint_")
        if pattern in PATTERNS:
            # Both faces retain the existing pattern background. The glyph is inset to keep its border readable.
            parts = []
            for side, point, shift in (("north", 7.5, -0.02), ("south", 8.5, 0.02)):
                for slot, border, z in (("page", 0, point), ("glyph", 3, point + shift)):
                    part = _box((border, border, z), (16 - border, 16 - border, z), slot, (side,))
                    parts.append(_skin(part, slot, True))
            return {"parent": "minecraft:block/block", "elements": parts, "gui_light": "front",
                    "textures": {"page": primary, "glyph": _item(PATTERNS[pattern]), "particle": "#page"},
                    "display": {"gui": {"rotation": [0, 180, 0], "scale": [1] * 3}}}
    if name == "blueprint_book" and "silentgear:item/blueprint_book_cover" in slots.values():
        parts = [_box((2, 2, 2), (14, 5, 14), "pages"), _box((1, 1, 1), (15, 2, 15), "cover"),
                 _box((1, 5, 1), (15, 6, 15), "cover"), _box((1, 2, 1), (2, 5, 15), "cover"),
                 _box((4, 6.02, 4), (12, 6.02, 12), "stamp", ("up",))]
        _skin(parts[-1], "stamp", True)
        return {"parent": "minecraft:block/block", "elements": parts,
                "textures": {"pages": _sprite("white_concrete"), "cover": _sprite("blue_concrete"),
                             "stamp": "silentgear:item/blueprint", "particle": "#cover"},
                "display": {"gui": {"rotation": [55, 215, 0], "translation": [0, 2, 0], "scale": [0.78] * 3}}}


def _archwood(model, variant):
    # Keep each original state rotation and cap. Use a different, animated gold seam for every bark variant.
    textures = model["textures"]
    horizontal = model["parent"].endswith("_horizontal")
    all_bark = "all" in textures
    bark = "ars_nouveau:block/archwood_log"
    end = bark if all_bark else textures["end"]
    parts = []
    for i, side in enumerate(("north", "south", "east", "west")):
        base = (variant + i) % 4
        x = (3, 6, 10, 12)[base]
        y = (7, 3, 6, 4)[base]
        # Split the face, leaving no coplanar overlap or depth offset on adjacent logs.
        for a, b, c, d, key in ((0, 0, x, 16, "side"), (x + 1, 0, 16, 16, "side"),
                                 (x, 0, x + 1, y, "side"), (x, y, x + 1, y + 5, "vein"),
                                 (x, y + 5, x + 1, 16, "side")):
            low, high = [a, b, 0], [c, d, 16]
            if i >= 2:
                low, high = [0, b, a], [16, d, c]
            uv = [16 - c, 16 - d, 16 - a, 16 - b] if side in ("north", "east") else [a, 16 - d, c, 16 - b]
            parts.append({"from": low, "to": high,
                          "faces": {side: {"texture": "#" + key, "cullface": side, "uv": uv}}})
    ends = _box((0, 0, 0), (16, 16, 16), "end", ("up", "down"))
    for side, face in ends["faces"].items():
        face["cullface"] = side
    if horizontal:
        ends["faces"]["up"]["rotation"] = 180
    return {"parent": "minecraft:block/block", "elements": parts + [ends],
            "textures": {"side": bark, "end": end, "particle": "#side", "vein": _sprite("glowstone")}}


def _elemental(name, model):
    slots = model["textures"]
    parent = model.get("parent", "")
    if parent in ("minecraft:block/cube_column", "minecraft:block/cube_column_horizontal", "block/cube_all"):
        side = slots.get("side", slots.get("all", ""))
        pattern = re.fullmatch("ars_elemental:block/yellow_archwood_log(?:_([123]))?", side)
        if pattern and ("all" in slots or "end" in slots):
            return _archwood(model, int(pattern[1] or "0"))
    if parent == "minecraft:block/cube_column" and name in ("air_upstream", "water_upstream", "magma_upstream"):
        theme = {"air_upstream": ("chiseled_quartz_block", "ars_nouveau:block/source_gem_lamp_on"),
                 "water_upstream": ("prismarine_bricks", "water_still"),
                 "magma_upstream": ("polished_blackstone_bricks", "magma")}[name]
        bottom, opening = theme
        body = _box((0, 0, 0), (16, 16, 16), "body", ("north", "south", "east", "west", "down"))
        for face, desc in body["faces"].items():
            desc["cullface"] = face
        parts = [body]
        for a, b, c, d in ((0, 0, 16, 2), (0, 14, 16, 16), (0, 2, 2, 14), (14, 2, 16, 14)):
            parts.append(_box((a, 16, b), (c, 16, d), "trim", ("up",)))
        parts.append(_box((2, 16, 2), (14, 16, 14), "mouth", ("up",)))
        return {"parent": "minecraft:block/block", "elements": parts,
                "textures": {"body": _sprite(bottom), "trim": _sprite("gold_block"),
                             "mouth": _sprite(opening), "particle": "#body"}}
    parts = model.get("elements", [])
    if name in ("chaining_prism_lens", "piercing_prism_lens", "homing_prism_lens", "homing_prism"):
        if len(parts) not in (13, 19):
            return None
        crystal = {"piercing_prism_lens": "diamond_block", "chaining_prism_lens": "amethyst_block"}.get(
            name, "emerald_block")
        for i, part in enumerate(parts):
            _skin(part, "lens" if i == (0 if len(parts) == 13 else 11) else "case")
        model["textures"] = {"lens": _sprite(crystal), "case": _sprite("gold_block"), "particle": "#lens"}
        return model
    if name == "air_focus_3d" and len(parts) == 5:
        for i, part in enumerate(parts):
            _skin(part, "air" if i == 2 else "trim")
        model["textures"] = {"trim": _sprite("gold_block"), "air": _sprite("white_glazed_terracotta"),
                             "particle": "#air"}
        return model
    if name == "mermaid_rock" and len(parts) == 28:
        for i, part in enumerate(parts):
            _skin(part, "stone" if i < 16 else "pearl" if i == 24 else "shrine")
        model["textures"] = {"stone": _sprite("dark_prismarine"), "shrine": _sprite("prismarine_bricks"),
                             "pearl": _sprite("sea_lantern"), "particle": "#stone"}
        return model
    if name == "everfull_urn" and len(parts) == 5:
        for i, part in enumerate(parts):
            _skin(part, "clay" if i in (0, 3) else "rim")
        parts[2]["faces"]["up"].update(_face(parts[2], "up", "water"))
        model["textures"] = {"clay": _sprite("blue_glazed_terracotta"), "rim": _sprite("gold_block"),
                             "water": _sprite("water_still"), "particle": "#clay"}
        return model
    if name in ("mirror_shield", "soulbound") and parent == "minecraft:item/generated":
        seal = "ars_nouveau:item/enchanters_mirror" if name == "mirror_shield" else "minecraft:item/ender_pearl"
        parts = []
        for side, z in (("north", 7.5), ("south", 8.5)):
            parts.append(_skin(_box((0, 0, z), (16, 16, z), "book", (side,)), "book", True))
            closer = 7.4 if z < 8 else 8.6
            parts.append(_skin(_box((8, 2, closer), (15, 9, closer), "seal", (side,)), "seal", True))
        return {"parent": "minecraft:block/block", "gui_light": "front", "elements": parts,
                "textures": {"book": "minecraft:item/enchanted_book", "seal": seal, "particle": "#book"},
                "display": {"gui": {"rotation": [0, 180, 0], "scale": [1] * 3}}}
    replacements = {"source_vines" + suffix: "cave_vines" + suffix for suffix in ("", "_lit", "_plant", "_plant_lit")}
    replacements.update(sparkflower="biomesoplenty:block/glowflower")
    items = {"flashjack_shards": "ars_nouveau:item/starbuncle_shards", "siren_shards": "prismarine_shard",
             "flashpine_pod": "pitcher_pod"}
    for slot, value in list(slots.items()):
        stem = value.split("/")[-1]
        if value.startswith("ars_elemental:block/") and stem in replacements:
            slots[slot] = _sprite(replacements[stem])
            return model
        if value.startswith("ars_elemental:item/") and stem in items and slot == "layer0":
            slots[slot] = _item(items[stem])
            return model


def _cast(name, model):
    kind = name.removesuffix("_cast")
    if kind not in PATTERNS or not name.endswith("_cast") or model.get("parent") != "minecraft:item/generated":
        return None
    parts = [_box((1, 1, 7), (15, 15, 9), "brass")]
    for side, z in (("north", 6.97), ("south", 9.03)):
        glyph = _box((3, 3, z), (13, 13, z), "tool", (side,))
        parts.append(_skin(glyph, "tool", True))
    return {"parent": "minecraft:block/block", "elements": parts,
            "textures": {"brass": _sprite("gold_block"), "tool": _item(PATTERNS[kind]), "particle": "#brass"},
            "display": {"gui": {"rotation": [5, 195, 0], "scale": [1] * 3}}}


def _special_block(name, model):
    if model.get("parent") != "minecraft:block/cube_all" or model["textures"] != {"all": "silentgear:block/" + name}:
        return None
    if name == "crimson_iron_ore":
        from .ChipModels import _inlay

        return _inlay("netherrack", "silentgear:block/crimson_iron_block",
                      [(2, 3, 5, 5), (4, 5, 7, 6), (10, 2, 12, 5), (10, 9, 14, 11), (5, 11, 8, 14)])
    if name == "paint_mixer":
        parts = [_box((0, 0, 0), (16, 14, 16), "case")]
        for a, b, c, d in ((0, 0, 16, 3), (0, 13, 16, 16), (0, 3, 3, 13), (13, 3, 16, 13)):
            parts.append(_box((a, 14, b), (c, 16, d), "rim"))
        for key, x, z in (("red", 3, 3), ("blue", 8, 3), ("green", 3, 8), ("yellow", 8, 8)):
            parts.append(_box((x, 14.5, z), (x + 5, 14.5, z + 5), key, ("up",)))
        parts.append(_box((7, 14, 7), (9, 16, 9), "rim"))
        colours = {k: _sprite(k + "_concrete") for k in ("red", "blue", "green", "yellow")}
        return {"parent": "minecraft:block/block", "elements": parts,
                "textures": dict(colours, case=_sprite("cauldron_side"), rim=_sprite("iron_block"), particle="#rim")}


def _small_items(name, model):
    if model.get("parent") != "minecraft:item/generated" or len(model["textures"]) != 1:
        return None
    if name == "golden_nether_banana":
        parts = []
        for side, z in (("north", 7.5), ("south", 8.5)):
            for key, low, high in (("fruit", 0, 16), ("shine", 10, 16)):
                y = z if key == "fruit" else (7.45 if z < 8 else 8.55)
                parts.append(_skin(_box((low, low, y), (high, high, y), key, (side,)), key, True))
        return {"parent": "minecraft:block/block", "gui_light": "front", "elements": parts,
                "textures": {"fruit": "silentgear:item/nether_banana", "shine": _item("gold_nugget"),
                             "particle": "#fruit"}, "display": {"gui": {"rotation": [0, 180, 0], "scale": [1] * 3}}}
    if name == "crushed_shulker_shell":
        parts = []
        for x, y, z, size in ((1, 4, 5, 5), (5, 6, 10, 4), (9, 5, 2, 4), (10, 8, 9, 4), (4, 10, 6, 3)):
            parts.append(_box((x, y, z), (x + size, y + 2, z + size), "shell"))
        return {"parent": "minecraft:block/block", "elements": parts,
                "textures": {"shell": _sprite("shulker_box"), "particle": "#shell"}}
    fallback = {
        "raw_azure_silver": "alltheores:item/raw_silver", "emerald_shard": "actuallyadditions:item/emeradic_crystal",
        "fine_silk_cloth": "ars_nouveau:item/blank_thread", "fluffy_puff": "snowball",
        "fluffy_seeds": "beetroot_seeds", "bort": "coal",
    }
    if name in fallback:
        model["textures"] = {"layer0": _item(fallback[name])}
        return model


def generate(originals, covered, protected):
    output = {}
    roots = ("assets/silentgear/models/", "assets/ars_elemental/models/", "assets/sgearmetalworks/models/")
    for path, original in originals.items():
        if path in protected or not path.startswith(roots):
            continue
        if not isinstance(original, dict) or "loader" in original:
            continue
        slots = original.get("textures")
        if not isinstance(slots, dict) or not all(isinstance(v, str) for v in slots.values()):
            continue
        namespaces = ("silentgear:", "ars_elemental:", "sgearmetalworks:")
        if not any(v.startswith(namespaces) and _png(v) not in covered for v in slots.values()):
            continue
        if any(v.startswith(namespaces) and _png(v) in protected for v in slots.values()):
            continue
        name = path.rsplit("/", 1)[-1][:-5]
        source = deepcopy(original)
        if path.startswith("assets/ars_elemental/"):
            revised = _elemental(name, source)
        elif path.startswith("assets/sgearmetalworks/"):
            revised = _cast(name, source)
        elif "/models/block/" in path:
            revised = _special_block(name, source) or _workstation(source, covered)
        else:
            revised = _silent(name, source) or _small_items(name, source)
        if not revised:
            continue
        additions = set(revised["textures"].values()) - set(slots.values())
        if all(v.startswith("#") or _png(v) in covered for v in additions):
            output[path] = _encode(revised)
    return output
