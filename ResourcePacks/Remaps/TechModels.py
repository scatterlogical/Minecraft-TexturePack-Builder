"""Resource-pack parts, machine skins and inventory assemblies using already stitched sprites."""
from copy import deepcopy
import json
import re


_BLOCK = "minecraft:block/"
_ITEM = "minecraft:item/"
_METAL = "modern_industrialization:"
_ORI = "oritech:"
_NEO = "neovitae:item/"
_DYES = "white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black"
_DYES = frozenset(_DYES.split())
_DISPLAY = {
    "ground": {"translation": [0, 2, 0], "scale": [0.5] * 3},
    "head": {"rotation": [0, 180, 0], "translation": [0, 13, 7]},
    "thirdperson_righthand": {"translation": [0, 3, 1], "scale": [0.55] * 3},
    "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68] * 3},
    "fixed": {"rotation": [0, 180, 0]},
}
_HANDHELD = {
    **_DISPLAY,
    "thirdperson_righthand": {"rotation": [0, -90, 55], "translation": [0, 4, 0.5], "scale": [0.85] * 3},
    "thirdperson_lefthand": {"rotation": [0, 90, -55], "translation": [0, 4, 0.5], "scale": [0.85] * 3},
    "firstperson_lefthand": {"rotation": [0, 90, -25], "translation": [1.13, 3.2, 1.13], "scale": [0.68] * 3},
}


def _path(sprite):
    namespace, _, name = sprite.partition(":")
    return f"assets/{namespace}/textures/{name}.png"


def _color(dye):
    return _BLOCK + dye + "_concrete"


def _panel(key, x, y, width, height, depth=0.5, solid=True):
    # Render both sides. Never give an alpha-cut sprite a rectangular opaque edge.
    faces = {"south": {"uv": [0, 0, 16, 16], "texture": "#" + key},
             "north": {"uv": [16, 0, 0, 16], "texture": "#" + key}}
    if solid:
        for side in ("east", "west", "up", "down"):
            faces[side] = {"uv": [2, 2, 14, 6], "texture": "#" + key}
    return {"from": [x, y, 8 - depth], "to": [x + width, y + height, 8 + depth], "faces": faces}


def _icon(textures, pieces, handheld=False):
    return {"ambientocclusion": False, "gui_light": "front", "display": _HANDHELD if handheld else _DISPLAY,
            "textures": {"particle": next(iter(textures.values())), **textures}, "elements": pieces}


def _badge(sprite, emblem, handheld=False):
    return _icon({"base": sprite, "emblem": emblem},
                 [_panel("base", 0, 0, 16, 16, solid=False), _panel("emblem", 0, 9, 7, 7, 0.85, False)], handheld)


# Liquid and label materials are an identifying palette, not a claim of real-world chemical colours.
# Match steam and sulfuric acid across mods, retain separate bands for pressurized variants and isotopes.
_BUCKETS = {
    "acetylene": "black yellow", "acrylic_acid": "white lime", "argon": "purple white",
    "benzene": "brown black", "butadiene": "gray orange", "caprolactam": "white brown",
    "chlorine": "lime yellow", "chromium_hydrochloric_solution": "green pink", "cryofluid": "cyan white",
    "deuterium": "light_blue cyan", "diethyl_ether": "light_gray yellow", "ethylbenzene": "brown orange",
    "ethylene": "yellow orange", "heavy_water_steam": "light_gray blue", "helium_3": "pink purple",
    "helium": "pink white", "helium_plasma": "magenta pink", "high_pressure_heavy_water": "blue red",
    "high_pressure_heavy_water_steam": "gray blue", "high_pressure_steam": "light_gray red",
    "high_pressure_water": "light_blue red", "hydrochloric_acid": "lime white", "hydrogen": "white light_blue",
    "liquid_air": "light_blue light_gray", "manganese_sulfuric_solution": "pink yellow", "methane": "gray blue",
    "nitrogen": "cyan blue", "oxygen": "light_blue white", "platinum_sulfuric_solution": "yellow gray",
    "propene": "orange brown", "purified_platinum_sulfuric_solution": "yellow white", "sodium_hydroxide": "white cyan",
    "soldering_alloy": "gray light_gray", "steam": "light_gray white", "styrene": "white black",
    "styrene_butadiene": "black white", "sulfuric_acid": "yellow lime", "toluene": "brown yellow",
    "tritium": "lime cyan", "uu_matter": "magenta purple", "vinyl_chloride": "green white",
    "npk_fertilizer": "brown lime", "phosphoric_acid": "orange lime", "potassium_chloride": "lime purple",
    "potassium_hydroxide": "purple cyan", "sheol_fire": "orange red", "silicon_wash": "gray cyan",
    "strange_matter": "purple magenta", "liquid_chorus": "purple pink", "menril_resin": "cyan green",
}


def _bucket(name):
    if name in _BUCKETS:
        fill, stripe = map(_color, _BUCKETS[name].split())
    elif name in {"molten_adamant", "molten_biosteel", "molten_duratium", "molten_energite", "molten_fluxite"}:
        fill = _ORI + "block/" + name[7:] + "_block"
        stripe = _BLOCK + "magma"
    else:
        return
    # Fit the inset to the trapezoidal mouth on the supplied BDcraft pail.
    parts = [_panel("pail", 0, 0, 16, 16, solid=False), _panel("fill", 3.25, 10.75, 9.25, 1.5, 0.65),
             _panel("fill", 4.75, 10.25, 6, 2.75, 0.7), _panel("stripe", 5, 3, 6, 1.75, 0.65)]
    if name.startswith("high_pressure_"):
        parts.append(_panel("band", 4, 8, 8, 0.75, 0.7))
    return _icon({"pail": _ITEM + "bucket", "fill": fill, "stripe": stripe, "band": _BLOCK + "gold_block"}, parts)


def _metal_icon(name):
    material, _, form = name.rpartition("_")
    if form in ("bolt", "ring") and material:
        metal = (_BLOCK if material in {"iron", "gold", "copper"} else _METAL + "block/") + material + "_block"
        if form == "ring":
            parts = [_panel("metal", 5, 13, 6, 2), _panel("metal", 5, 1, 6, 2),
                     _panel("metal", 1, 5, 2, 6), _panel("metal", 13, 5, 2, 6)]
            for x in (3, 11):
                for y in (3, 11):
                    parts.append(_panel("metal", x - 0.5, y - 0.5, 3, 3, 0.55))
        else:
            parts = [_panel("metal", 6, 1, 4, 10), _panel("metal", 3, 11, 10, 4, 1)]
            parts.extend(_panel("metal", 5.5, y, 5, 1, 0.8) for y in (2, 4, 6, 8))
        return _icon({"metal": metal}, parts)
    dust = re.fullmatch(r"(.+)_(tiny|crushed)_dust", name)
    if dust:
        base = _METAL + "item/" + dust[1] + "_dust"
        if dust[1] == "redstone":
            base = _ITEM + "redstone"
        if dust[2] == "tiny":
            return _icon({"dust": base}, [_panel("dust", 3, 3, 10, 10, solid=False)])
        return _icon({"dust": base}, [_panel("dust", x, y, 9, 9, depth, False)
                                      for x, y, depth in ((4, 7, 0.4), (0, 1, 0.55), (7, 1, 0.7))])
    if name.endswith("_hot_ingot"):
        return _badge(_METAL + "item/" + name[:-10] + "_ingot", _ITEM + "blaze_powder")
    if name.endswith("_rod_magnetic"):
        return _badge(_METAL + "item/" + name[:-9], _ITEM + "redstone")
    if name == "silicon_double_ingot":
        return _icon({"ingot": _METAL + "item/silicon_ingot"},
                     [_panel("ingot", 1, 3, 13, 13, 0.4, False), _panel("ingot", 3, 0, 13, 13, 0.6, False)])


def _circuit(name):
    part = re.fullmatch(r"(.+)_(floppy_disk|logic_array)", name)
    if not part or part[1] not in _DYES:
        return
    if part[2] == "floppy_disk":
        pieces = [_panel("case", 1, 1, 14, 14), _panel("label", 3, 2, 10, 6, 0.6),
                  _panel("metal", 4, 10, 8, 5, 0.6), _panel("dark", 8, 11, 2, 3, 0.7)]
    else:
        pieces = [_panel("case", 2, 2, 12, 12), _panel("dark", 5, 5, 6, 6, 0.75)]
        for pos in (4, 7, 10):
            pieces.extend([_panel("metal", pos, 1, 1.5, 3, 0.65), _panel("metal", pos, 12, 1.5, 3, 0.65),
                           _panel("metal", 1, pos, 3, 1.5, 0.65), _panel("metal", 12, pos, 3, 1.5, 0.65)])
    return _icon({"case": _color(part[1]), "label": _color("white"), "metal": _BLOCK + "iron_block",
                  "dark": _BLOCK + "coal_block"}, pieces)


_ROUTER_MARKS = {
    "player_module": "leather_helmet", "sync_upgrade": "block/repeater", "energy_distributor_module": "glowstone_dust",
    "activator_module": "flint_and_steel", "fluid_module_2": "lava_bucket", "muffler_upgrade": "feather",
    "dropper_module": "block/dropper_front", "range_up_augment": "arrow", "speed_upgrade": "sugar",
    "pickup_delay_augment": "block/repeater",
    "range_down_augment": "spectral_arrow", "sender_module_3": "ender_eye", "filter_round_robin_augment": "ender_pearl",
    "vacuum_module": "block/hopper_top", "energy_distributor_module_pull": "blaze_powder",
    "bulk_item_filter": "block/hopper_top",
    "tag_filter": "name_tag", "redstone_augment": "redstone", "regulator_augment": "block/comparator",
    "security_upgrade": "iron_helmet", "mimic_augment": "armor_stand", "fluid_module": "water_bucket",
    "placer_module": "brick", "energy_upgrade": "glowstone_dust", "extruder_module_2": "diamond",
    "puller_module_1": "fishing_rod", "blast_upgrade": "gunpowder", "creative_module": "enchanted_book",
    "regex_filter": "writable_book", "xp_vacuum_augment": "experience_bottle", "energy_output_module": "blaze_rod",
    "breaker_module": "iron_pickaxe", "void_module": "ink_sac", "camouflage_upgrade": "leather",
    "sender_module_2": "ender_pearl", "distributor_module_pull": "lead",
    "stack_upgrade": "iron_ingot", "mod_filter": "book", "flinger_module": "firework_rocket",
    "distributor_module": "bundle", "inspection_filter": "ender_eye", "fast_pickup_augment": "sugar",
    "detector_module": "block/comparator", "stack_augment": "iron_ingot", "pushing_augment": "slime_ball",
    "puller_module_2": "carrot_on_a_stick", "extruder_module_1": "iron_ingot", "sender_module_1": "arrow",
    "fluid_upgrade": "water_bucket",
}


def _router(name):
    group = next((kind for kind in ("upgrade", "augment", "module", "filter") if "_" + kind in name), "augment")
    color = {"upgrade": "gold_block", "module": "iron_block", "augment": "copper_block", "filter": "emerald_block"}
    if name not in _ROUTER_MARKS and name not in ("blank_upgrade", "blank_module", "augment_core"):
        return
    textures = {"frame": _BLOCK + color[group], "board": _color("gray")}
    parts = [_panel("frame", 1, 1, 14, 14), _panel("board", 2, 2, 12, 12, 0.65)]
    if name in _ROUTER_MARKS:
        symbol = _ROUTER_MARKS[name]
        textures["mark"] = "minecraft:" + symbol if "/" in symbol else _ITEM + symbol
        parts.append(_panel("mark", 2, 2, 12, 12, 0.8, False))
    if name == "vacuum_module":
        textures["intake"] = _color("cyan")
        parts.append(_panel("intake", 4, 12, 8, 2, 0.9))
    return _icon(textures, parts)


def _orb(tier, stage):
    # Each fill step raises the blood surface in the same housing. The override predicates stay on the root item.
    rims = {"weak": "copper", "apprentice": "iron", "magician": "gold", "master": "diamond",
            "archmage": "amethyst", "transcendent": "netherite"}
    if tier not in rims:
        return
    pieces = [_panel("rim", 1, 4, 14, 8), _panel("rim", 4, 1, 8, 14, 0.6), _panel("rim", 2, 2, 12, 12, 0.7),
              _panel("well", 3, 3, 10, 10, 0.8)]
    if stage:
        pieces.append(_panel("blood", 3, 3, 10, stage * 2, 0.95))
    pieces.extend((_panel("glint", 4, 10, 1, 2, 1.05), _panel("glint", 5, 11, 1, 1, 1.05)))
    return _icon({"rim": _BLOCK + rims[tier] + "_block", "well": _BLOCK + "obsidian",
                  "blood": _BLOCK + "redstone_block", "glint": _color("white")}, pieces)


def _vitae(name, model):
    orb = re.fullmatch(r"variant/(blood_orb_([a-z]+))_(?:empty|fill_([1-5]))", name)
    if orb:
        layers = {"layer0": _NEO + orb[1]}
        if orb[3]:
            layers["layer1"] = layers["layer0"] + "_fill_" + orb[3]
        if model == {"parent": _ITEM + "generated", "textures": layers}:
            return _orb(orb[2], int(orb[3] or 0))
    formula = re.fullmatch(r"(.+_anointment)_(3|l|xl|strong)", name)
    if formula and model == {"parent": _ITEM + "generated", "textures": {"layer0": _NEO + name}}:
        strength = {"3": "diamond", "l": "iron", "xl": "gold", "strong": "emerald"}[formula[2]]
        parts = [_panel("formula", 0, 0, 16, 16, solid=False), _panel("seal", 0.5, 11.5, 4, 4, 0.65)]
        return _icon({"formula": _NEO + formula[1], "seal": _BLOCK + strength + "_block"}, parts)
    form = re.fullmatch(r"lex_vitae/(base|sword|hoe|axe|pickaxe|shovel)_(\w+?)(_in_hand)?", name)
    if name == "lex_vitae":
        if model.get("textures") == {"layer0": _NEO + "lex_vitae/base_dormant"}:
            return dict(model, textures={"layer0": _NEO + "sentient_sword_deactivated"})
    if not form or model.get("textures") != {"layer0": _NEO + name}:
        return
    # Keep the separate transforms loader and the original parent for the enlarged in-hand model.
    tool, spirit, hand = form.groups()
    if model.get("parent") != (_NEO + "lex_vitae_in_hand" if hand else _ITEM + "handheld"):
        return
    if tool == "base":
        donor = "sentient_sword_deactivated" if spirit == "dormant" else "base_spiritus_soul_" + spirit
    else:
        donor = "sentient_" + ("scythe" if tool == "hoe" else tool)
        if spirit != "raw":
            donor += "_" + spirit
    return dict(model, textures={"layer0": _NEO + donor})



_REMOTE_ICONS = {
    "camera_monitor": _ITEM + "ender_eye", "remote_access_mine": _BLOCK + "tnt_side",
    "remote_access_sentry": _ITEM + "arrow", "sonic_security_system": _BLOCK + "note_block",
    "codebreaker": _ITEM + "iron_pickaxe",
}
_REMOTE_STATES = {"idle": "light_gray", "linked": "lime", "not_linked": "red", "": "yellow",
                  "decoding": "orange", "failure": "red", "success": "lime"}


def _security(name, model):
    if model.get("parent") != _ITEM + "generated" or model["textures"] != {"layer0": "securitycraft:item/" + name}:
        return
    if name.startswith("secret_") and name.endswith("_hanging_sign"):
        wood = name[7:-13]
        return _icon({"plank": _BLOCK + wood + "_planks", "chain": _BLOCK + "iron_block",
                      "secret": _ITEM + "ender_eye"},
                     [_panel("chain", 3, 12, 1.5, 4), _panel("chain", 11.5, 12, 1.5, 4),
                      _panel("plank", 0, 2, 16, 10), _panel("secret", 4, 3, 8, 8, 0.7, False)])
    for device, symbol in _REMOTE_ICONS.items():
        if name != device and not name.startswith(device + "_"):
            continue
        state = name[len(device):].lstrip("_")
        if state not in _REMOTE_STATES:
            return
        icon = _icon({"body": _color("gray"), "screen": _BLOCK + "iron_block", "symbol": symbol,
                      "status": _color(_REMOTE_STATES[state]), "socket": _color("black")},
                     [_panel("body", 2, 0, 12, 15), _panel("screen", 3, 5, 10, 9, 0.6),
                      _panel("symbol", 4, 5.5, 8, 8, 0.7, False), _panel("status", 4, 1, 8, 3, 0.6),
                      _panel("socket", 9, 15, 2, 1)])
        if "overrides" in model:
            icon["overrides"] = model["overrides"]
        return icon
    symbols = {"whitelist": "paper", "blacklist": "ink_sac", "harming": "iron_sword", "storage": "bundle",
               "smart": "redstone", "disguise": "leather_helmet"}
    if name.endswith("_module") and name[:-7] in symbols:
        return _icon({"body": _BLOCK + "iron_block", "plate": _color("blue"), "icon": _ITEM + symbols[name[:-7]]},
                     [_panel("body", 1, 3, 14, 10), _panel("plate", 2, 4, 12, 8, 0.65),
                      _panel("icon", 4, 4, 8, 8, 0.75, False)])


def _network_icon(name, model):
    if model.get("parent") not in ("cyclopscore:item/flat", "item/generated") or "loader" in model:
        return
    if set(model) - {"parent", "textures", "overrides"}:
        return
    if name == "menril_door":
        return _icon({"bottom": _BLOCK + "warped_door_bottom", "top": _BLOCK + "warped_door_top"},
                     [_panel("bottom", 4, 0, 8, 8, solid=False), _panel("top", 4, 8, 8, 8, solid=False)])
    if name in ("menril_torch", "menril_torch_stone"):
        torch = "soul_torch" if name == "menril_torch" else "redstone_torch"
        return dict(model, textures={"layer0": _BLOCK + torch})
    if name.startswith("bucket_"):
        return _bucket(name[7:])
    if name in ("crystalized_chorus_chunk", "crystalized_menril_chunk"):
        shard = "amethyst_shard" if "chorus" in name else "prismarine_crystals"
        return dict(model, textures={"layer0": _ITEM + shard})
    if name == "on_the_dynamics_of_integration":
        return _badge(_ITEM + "book", "integrateddynamics:item/menril_berries")
    if name == "labeller":
        return _badge(_ITEM + "name_tag", _ITEM + "feather")
    if name == "wrench":
        return dict(model, textures={"layer0": "ae2:item/certus_quartz_wrench"})
    modes = {"wrench_offset": _ITEM + "arrow", "wrench_offset_side": _BLOCK + "observer_front",
             "wrench_config": _ITEM + "writable_book", "wrench_config_settings": "ae2:item/wooden_gear",
             "wrench_config_aspect": _ITEM + "ender_eye"}
    if name in modes:
        return _badge("ae2:item/certus_quartz_wrench", modes[name])


def _inventory(namespace, name, model):
    if namespace == "neovitae":
        return _vitae(name, model)
    if namespace == "securitycraft":
        return _security(name, model)
    if namespace == "integrateddynamics":
        return _network_icon(name, model)
    if set(model) != {"parent", "textures"}:
        return
    parent = model["parent"]
    if parent == _ITEM + "handheld" and namespace == "justdirethings" and name.endswith("_active"):
        if model["textures"] == {"layer0": "justdirethings:item/" + name} and "_" in name[:-7]:
            return _badge("justdirethings:item/" + name[:-7], "ars_nouveau:item/lightning", True)
    if parent != _ITEM + "generated":
        return
    if namespace == "modularrouters":
        return _router(name)
    if namespace == "little_big_redstone":
        return _circuit(name)
    if model["textures"] != {"layer0": namespace + ":item/" + name}:
        return
    if name.endswith("_bucket") and namespace in ("modern_industrialization", "extended_industrialization", "oritech"):
        return _bucket(name[:-7].removeprefix("still_"))
    if namespace == "modern_industrialization":
        return _metal_icon(name)
    if namespace == "justdirethings":
        mat = re.fullmatch(r"template_(blazegold|ferricore|eclipsealloy|celestigem)", name)
        if mat:
            label = mat[1] if mat[1] == "celestigem" else mat[1] + "_ingot"
            return _badge(_ITEM + "netherite_upgrade_smithing_template", "justdirethings:item/" + label)
    if namespace == "oritech" and name.endswith("_paint"):
        swatches = {"camo": "moss_block", "diamond": "diamond_block", "redstone": "redstone_block",
                    "sculk": "sculk", "netherite": "netherite_block", "orange": "orange_concrete",
                    "white": "white_concrete", "industrial": "iron_block", "fluxite": "oritech:block/fluxite_block"}
        if name[:-6] in swatches:
            swatch = swatches[name[:-6]]
            return _icon({"brush": _ITEM + "brush", "paint": swatch if ":" in swatch else _BLOCK + swatch},
                         [_panel("brush", 0, 0, 16, 16, solid=False), _panel("paint", 0, 10, 6, 6, 0.7)])


def _reader(name, model, originals, protected):
    matched = re.fullmatch(r"part_(\w+)_(reader|writer)(?:_(active|inactive|error))?", name)
    if not matched:
        return
    family, device, state = matched.groups()
    # Keep the original tiered housing and orientation. The rear and main flange identify the network type.
    # The projecting writer tip shows the output state independently of the network.
    finishes = {"audio": "note_block", "block": "stone_bricks", "effect": "amethyst_block",
                "entity": "pink_concrete", "extradimensional": "crying_obsidian", "fluid": "light_blue_concrete",
                "inventory": "barrel_side", "machine": "blast_furnace_side", "network": "cyan_concrete",
                "redstone": "redstone_block", "world": "moss_block"}
    if family not in finishes or bool(state) != (device == "writer"):
        return
    path = "assets/integrateddynamics/models/block/part_" + device + ".json"
    if model.get("parent") != "integrateddynamics:block/part_" + device or path in protected:
        return
    pieces = deepcopy(originals.get(path, {}).get("elements", []))
    if len(pieces) != 4 or set(model["textures"]) != {"back", "front"}:
        return
    if state and pieces[0].get("from") != [6, 6, 14]:
        return
    lights = {"active": "lime_concrete", "inactive": "gray_concrete", "error": "red_concrete"}
    textures = {"back": _BLOCK + finishes[family], "front": _BLOCK + "iron_block", "particle": "#back"}
    if state:
        textures["light"] = _BLOCK + lights[state]
    for index, piece in enumerate(pieces):
        for side, face in piece["faces"].items():
            if state and index == 0:
                key = "light"
            elif side == "north" or index == (3 if state else 0):
                key = "back"
            else:
                key = "front"
            face.update(texture="#" + key, uv=[0, 0, 16, 16])
    return dict(model, textures=textures, elements=pieces)


def _lamp(name, model):
    match = re.fullmatch(r"illuminant_(slab|panel)(_.+)?", name)
    if not match:
        return
    kind, suffix = match[1], match[2] or ""
    if suffix and suffix[1:] not in _DYES:
        return
    slots = model["textures"].copy()
    if slots.get("up") != f"simplylight:block/{kind}/" + name:
        return
    slots["up"] = "simplylight:block/full_block/illuminant" + suffix + "_block_on"
    if not suffix and {"sides", "down"}.issubset(slots):
        slots.update(sides=_BLOCK + "iron_block", down=_BLOCK + "smooth_stone")
    return dict(model, textures=slots)


def _wire(name, model):
    match = re.fullmatch(r"(.+)_network_cable(?:_(node|edge|line|elbow))?", name)
    if not match or match[1] not in _DYES:
        return
    if model["textures"] != {"wire": f"morered:block/{match[1]}_network_cable"}:
        return
    # The native wire-parts loader retains responsibility for picking the elbow, line, edge and node.
    return dict(model, textures={"wire": _color(match[1])})


def _chip(name, model):
    if model.get("loader") != "little_big_redstone:microchip" or not name.endswith("_microchip"):
        return
    dye = name[:-10]
    if dye not in _DYES:
        return
    slots = model["textures"].copy()
    if slots.get("base") != "little_big_redstone:block/microchip/side/" + dye:
        return
    # Keep signal overlays and custom renderer intact. Only the board material changes.
    slots.update(base=_color(dye), base_up=_color(dye), base_down=_BLOCK + dye + "_terracotta", particle=_color(dye))
    return dict(model, textures=slots)


# Oritech packs its machines into UV sheets. Only resurface known rigid parts. Retain the original coordinates,
# element rotations, lighting metadata and item transforms. Exclude glow volumes, glass, custom skins and fluids.
_ADDONS = {
    "machine_acceptor_addon": "lapis_block", "machine_burst_addon": "orange_concrete",
    "machine_capacitor_addon": "gold_block", "machine_efficiency_addon": "emerald_block",
    "machine_fluid_addon": "blue_concrete", "machine_hunter_addon": "brown_concrete",
    "machine_processing_addon": "copper_block", "machine_redstone_addon": "redstone_block",
    "machine_silk_touch_addon": "white_concrete", "machine_speed_addon": "cyan_concrete",
    "machine_ultimate_addon": "netherite_block", "machine_yield_addon": "diamond_block",
    "quarry_addon": "yellow_concrete", "steam_boiler_addon": "cut_copper",
}
_HOUSINGS = {
    "reactor_energy_port": "gold_block", "reactor_absorber_port": "lapis_block", "reactor_fuel_port": "lime_concrete",
    "reactor_redstone_port": "redstone_block", "reactor_heat_pipe": "copper_block",
    "reactor_reflector": "iron_block", "reactor_vent": "iron_block", "accelerator_ring": "diamond_block",
    "accelerator_motor": "copper_block", "accelerator_sensor": "lime_concrete",
    "item_pipe": "orange_concrete", "item_pipe_motor": "copper_block", "energy_pipe": "red_concrete",
    "fluid_pipe": "blue_concrete", "generic_pipe": "gray_concrete", "superconductor": "diamond_block",
    "item_filter_block": "gold_block", "power_pole_block": "copper_block", "pump_trunk_block": "cyan_concrete",
    "destroyer_block": "red_concrete", "placer_block": "yellow_concrete", "fertilizer_block": "lime_concrete",
    "small_storage_block": "barrel_side", "large_storage_block": "gold_block",
    "creative_storage_block": "purple_concrete",
    "machine_inventory_proxy_addon": "barrel_side", "tech_lever": "redstone_block", "tech_lever_on": "redstone_block",
    "tech_button": "redstone_block", "frame_gantry_arm": "iron_block",
}
_FRAME = frozenset("base sideWall frame support edge clip_side frame_side groundpad backpanel sidepanel".split())
_TIP = frozenset("redstone_bit chamber energy_container inner tankA tankB barrel_inner".split())


def _machine(name, model):
    pieces = model.get("elements")
    slots = {key: value for key, value in model["textures"].items() if key != "particle"}
    if not pieces or len(slots) != 1 or "loader" in model or "parent" in model:
        return
    key, source = next(iter(slots.items()))
    if not source.startswith("oritech:block/"):
        return
    sheet = source.split("/", 1)[1]
    addon = re.sub(r"_(off|on|powered)$", "", sheet)
    if addon not in _ADDONS and sheet not in _HOUSINGS:
        return
    if not all(e.get("faces") and all(f.get("texture") == "#" + key for f in e["faces"].values()) for e in pieces):
        return
    colors = {"case": _ORI + "block/machine_plating_block", "frame": _ORI + "block/iron_plating_block",
              "trim": _BLOCK + _ADDONS.get(addon, _HOUSINGS.get(sheet, "")), "particle": "#case"}
    if addon in _ADDONS:
        if sheet.endswith("_powered"):
            colors["status"] = _BLOCK + "redstone_lamp_on"
        elif sheet.endswith("_on"):
            colors["status"] = _BLOCK + "emerald_block"
        elif sheet.endswith("_off"):
            colors["status"] = _BLOCK + "coal_block"
        else:
            return
    if model["textures"].get("particle") == "oritech:block/machine_particle_texture":
        colors["particle"] = model["textures"]["particle"]
    if name.startswith("tech_"):
        colors["status"] = _BLOCK + ("redstone_lamp_on" if name.endswith("_on") else "redstone_lamp")
    parts = deepcopy(pieces)
    for index, piece in enumerate(parts):
        label = piece.get("name", "")
        role = "case"
        if label in _FRAME or label in {"screw", "rail", "straight_frame", "stator"}:
            role = "frame"
        elif label in {"goldPiece", "gold_plate", "gold_clip", "port", "guide_straight", "guide_bent",
                       "cable", "tank", "core", "inner", "blade", "diagonal", "chest_like", "cableInterface"}:
            role = "trim"
        if addon in _ADDONS:
            if index == len(parts) - 1 or label in _TIP or label == "extraRing":
                role = "status"
            elif role != "frame":
                role = "trim"
        elif sheet.endswith("_pipe") or sheet == "item_pipe_motor" or sheet == "superconductor":
            role = "frame" if label == "straight_frame" else "trim"
        elif label in {"guide_redstone", "redstone_base"}:
            role = "red"
            colors["red"] = _BLOCK + "redstone_block"
        elif label in {"inv_reader", "temp_reader"}:
            role = "reader"
            colors["reader"] = _BLOCK + ("barrel_top" if label == "inv_reader" else "magma")
        elif name.startswith("tech_"):
            role = "status" if index == len(parts) - 1 else "frame"
        elif not label and index and role == "case":
            role = "trim"
        for direction, face in piece["faces"].items():
            face.update(texture="#" + role, uv=[0, 0, 16, 16])
            if sheet.endswith("_pipe") and direction in {"north", "south"}:
                face["texture"] = "#case"
    # Never collapse the operational states of an upgrade into a shared finish.
    used = {face["texture"] for e in parts for face in e["faces"].values()}
    if addon in _ADDONS and not {"#trim", "#status"}.issubset(used):
        return
    return dict(model, textures=colors, elements=parts)


_NETWORK = {
    "coal_generator_front_off": "blast_furnace_front", "coal_generator_front_on": "blast_furnace_front_on",
    "coal_generator_side": "blast_furnace_side", "variablestore_top": "blast_furnace_top",
    "variablestore_front": "bookshelf", "variablestore_side": "warped_planks",
    "crystalized_menril_brick": "prismarine_bricks", "crystalized_chorus_brick": "purpur_block",
    "door_menril_lower": "warped_door_bottom", "door_menril_upper": "warped_door_top",
    "menril_torch": "soul_torch", "menril_torch_stone": "redstone_torch",
    "energy_battery_up": "iron_block", "energy_battery_side": "redstone_lamp",
    "energy_battery_side_full": "redstone_lamp_on", "energy_battery_side_creative": "purple_glazed_terracotta",
    "proxy_top": "iron_block", "proxy_side": "blast_furnace_side", "proxy_back": "observer_back",
    "logic_programmer_top": "crafting_table_top", "logic_programmer_side": "chiseled_bookshelf_side",
    "delay_top": "repeater", "delay_front": "observer_back", "delay_side": "furnace_side",
    "proxy_front": "observer_front", "materializer_front": "dispenser_front",
}
_ROUTER = {"back": "observer_back", "bottom": "blast_furnace_top", "other": "blast_furnace_side",
           "side": "blast_furnace_side", "top": "furnace_top", "front": "redstone_lamp",
           "front_active": "redstone_lamp_on"}


_IE = "immersiveengineering:block/"
_IE_WOOD = _IE + "wooden_decoration/"
_IE_METAL = _IE + "metal_decoration/"
_DOOR_WOOD = {"steel": "iron", "treated": "spruce", "treated_framed": "oak"}


def _warning(symbol, item):
    # Keep directional signs readable in the world and inventory, including double arrows.
    arrow = re.fullmatch(r"arrow_(double_)?(up|down|left|right)", symbol)
    if not arrow and symbol != "attention":
        return
    textures = {"plate": _IE + "metal/storage_steel", "field": _color("yellow"), "ink": _color("black")}
    parts = [_panel("plate", 1, 1, 14, 14), _panel("field", 2, 2, 12, 12, 0.6)]
    marks = []
    if symbol == "attention":
        marks.extend([(7, 7, 2, 6), (7, 3, 2, 2)])
    else:
        for x in ((5.5, 10.5) if arrow[1] else (8,)):
            marks.extend([(x - 1, 3, 2, 7), (x - 2, 9, 4, 2), (x - 1, 11, 2, 2)])
    for index, (x, y, width, height) in enumerate(marks):
        if arrow:
            if arrow[2] in ("down", "left"):
                y = 16 - y - height
            if arrow[2] in ("right", "left"):
                x, y, width, height = y, x, height, width
        parts.append(_panel("ink", x, y, width, height, 0.7 + 0.01 * index))
    if item:
        return _icon(textures, parts)
    for index, part in enumerate(parts):
        part["from"][2] = 0 if not index else 1
        part["to"][2] -= 7.5
        if index:
            del part["faces"]["north"]
    return {"parent": _BLOCK + "block", "textures": {**textures, "particle": "#plate"}, "elements": parts}


def _engineering(name, model, item):
    if name.startswith("warning_sign_"):
        symbol = name[13:]
        base = _IE_METAL + "sign/"
        slots = {"layer0": base + "base_front", "layer1": base + "icon_" + symbol} if item else {
            "icon": base + "icon_" + symbol}
        if model["textures"] == slots:
            return _warning(symbol, item)
    if item:
        sign = re.fullmatch(r"(steel|aluminum|treated_wood)(_hanging)?_sign", name)
        if sign:
            material = _IE_WOOD + "treated_wood_horizontal" if sign[1] == "treated_wood" else (
                _IE + "metal/storage_" + sign[1])
            if sign[2]:
                parts = [_panel("support", 3, 12, 1.5, 4), _panel("support", 11.5, 12, 1.5, 4),
                         _panel("board", 0, 2, 16, 10)]
            else:
                parts = [_panel("support", 7, 0, 2, 5), _panel("board", 0, 5, 16, 10)]
            return _icon({"board": material, "support": _BLOCK + "iron_block"}, parts)
        if name in {"steel_door", "treated_door", "treated_door_framed"}:
            species = _DOOR_WOOD[name.replace("_door", "")]
            return _icon({"bottom": _BLOCK + species + "_door_bottom", "top": _BLOCK + species + "_door_top"},
                         [_panel("bottom", 4, 0, 8, 8, solid=False), _panel("top", 4, 8, 8, 8, solid=False)])
        return
    slots = model["textures"].copy()
    for key, target in slots.items():
        for material, species in _DOOR_WOOD.items():
            category = _IE_METAL if material == "steel" else _IE_WOOD
            stem = material.split("_")[0]
            suffix = "_framed" if material.endswith("_framed") else ""
            if target == f"{category}{stem}_trapdoor{suffix}":
                slots[key] = _BLOCK + species + "_trapdoor"
            for half in ("bottom", "top"):
                if target == f"{category}{stem}_door{suffix}_{half}":
                    slots[key] = _BLOCK + species + "_door_" + half
    return dict(model, textures=slots)


_PIPE_CASINGS = {
    "bronze": "bronze", "steel": "steel", "stainless_steel": "clean_stainless_steel", "titanium": "solid_titanium",
    "iridium": "plasma_handling_iridium", "nuclear_alloy": "nuclear",
}


def _casing(name, model):
    match = re.fullmatch(r"(.+)_machine_casing_pipe", name)
    if not match or match[1] not in _PIPE_CASINGS or model.get("parent") != _BLOCK + "cube_all":
        return
    casing = _METAL + "block/" + _PIPE_CASINGS[match[1]] + "_machine_casing"
    pipe = _METAL + "block/" + match[1] + "_block" if match[1] != "nuclear_alloy" else _METAL + "block/nuclear_casing"
    # Keep the full cube footprint. Route two risers through the metal casing and show the caps on both ends.
    pieces = []
    for x, end in ((0, 2), (2, 5), (5, 11), (11, 14), (14, 16)):
        pipe_band = x in (2, 11)
        faces = {}
        for side in ("north", "south", "up", "down", "east", "west"):
            if side == "east" and end != 16 or side == "west" and x != 0:
                continue
            face = {"texture": "#pipe" if pipe_band else "#shell", "cullface": side}
            if pipe_band:
                face["uv"] = [1, 1, 15, 15]
            faces[side] = face
        pieces.append({"from": [x, 0, 0], "to": [end, 16, 16], "faces": faces})
    return {"parent": _BLOCK + "block", "textures": {"shell": casing, "pipe": pipe, "particle": "#shell"},
            "elements": pieces}


def _surface(namespace, name, model, originals, protected):
    if (namespace == "securitycraft" and name in ("alarm", "alarm_lit")
            and set(model["textures"]) == {"0", "2", "particle"}):
        lit = name == "alarm_lit"
        return dict(model, textures={"0": _BLOCK + ("redstone_lamp_on" if lit else "redstone_lamp"),
                                     "2": _color("red" if lit else "gray"), "particle": "#2"})
    if namespace == "simplylight":
        return _lamp(name, model)
    if namespace == "little_big_redstone":
        return _chip(name, model)
    if namespace == "oritech":
        return _machine(name, model)
    if namespace == "integrateddynamics" and name.startswith("part_"):
        return _reader(name, model, originals, protected)
    if namespace == "justdirethings":
        device = re.fullmatch(r"(blockswapper|clicker|dropper)t([12])", name)
        if device and model.get("parent") == _BLOCK + "orientable_with_bottom":
            kind, tier = device.groups()
            side = "justdirethings:block/blockplacert" + tier + "_side"
            bottom = "justdirethings:block/blockplacert" + tier + "_bottom"
            if name == "droppert1":
                bottom = model["textures"].get("bottom", bottom)
            front = {"blockswapper": "piston_top_sticky", "clicker": "observer_front", "dropper": "dropper_front"}
            return dict(model, textures={"front": _BLOCK + front[kind], "top": _BLOCK + front[kind],
                                         "side": side, "bottom": bottom})
        if name == "blockbreakert1_active":
            return dict(model, textures=dict(model["textures"], top=_BLOCK + "redstone_lamp_on"))
        if name in {"generatort1", "generatorfluidt1"} and model.get("elements"):
            top = "blast_furnace_top" if name == "generatort1" else "barrel_top"
            return dict(model, textures={**model["textures"], "1": _BLOCK + top, "2": _BLOCK + "blast_furnace_side"})
    if namespace == "integrateddynamics":
        replacements = {"integrateddynamics:block/" + k: _BLOCK + v for k, v in _NETWORK.items()}
    elif namespace == "modularrouters":
        replacements = {"modularrouters:block/modular_router_" + k: _BLOCK + v for k, v in _ROUTER.items()}
    else:
        return
    return dict(model, textures={k: replacements.get(v, v) for k, v in model["textures"].items()})


_NAMESPACES = frozenset({
    "modern_industrialization", "extended_industrialization", "neovitae", "justdirethings", "oritech",
    "immersiveengineering",
    "integrateddynamics", "modularrouters", "simplylight", "morered", "securitycraft", "little_big_redstone",
})


def generate(originals, covered, protected):
    """Only change uncovered local slots. Keep the original model if any new reference is unavailable."""
    result = {}
    for path, model in originals.items():
        if path in protected or not path.endswith(".json") or "/models/" not in path:
            continue
        prefix, name = path[:-5].split("/models/", 1)
        namespace = prefix.removeprefix("assets/")
        if namespace not in _NAMESPACES or not name.startswith(("item/", "block/")):
            continue
        if not isinstance(model, dict):
            continue
        textures = model.get("textures")
        if not isinstance(textures, dict) or not textures or not all(isinstance(v, str) for v in textures.values()):
            continue
        kind, stem = name.split("/", 1)
        if namespace == "immersiveengineering":
            updated = _engineering(stem, model, kind == "item")
        elif namespace == "modern_industrialization" and kind == "block":
            updated = _casing(stem, model)
        elif namespace == "morered":
            updated = _wire(stem, model)
        elif kind == "item":
            updated = _inventory(namespace, stem, model)
        else:
            updated = _surface(namespace, stem, model, originals, protected)
        if not updated or model == updated:
            continue
        old = {v for v in textures.values() if ":" in v}
        new = {v for v in updated["textures"].values() if ":" in v}
        if any(_path(v) not in covered for v in new - old):
            continue
        removed = {_path(v) for v in old - new}
        if not removed or removed & covered or removed & protected:
            continue
        result[path] = json.dumps(updated, separators=(",", ":"), ensure_ascii=True).encode("ascii")
    return result
