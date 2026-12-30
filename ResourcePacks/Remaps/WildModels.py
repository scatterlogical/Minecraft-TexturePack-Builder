"""Aura devices, magical tools and lanterns and Deeper and Darker handhelds."""
import json
import re

from .DetailModels import _box, _face, _model, _png, _SIDES
from .Masonry import _door_model


_B = "minecraft:block/"
_I = "minecraft:item/"
_A = "ars_nouveau:block/"
_D = "deeperdarker:block/"
_N = "naturesaura:block/"
_F = "farmersdelight:block/"


def _icon(textures, parts, angle=(10, -18, 0)):
    result = _model(textures, parts)
    result["gui_light"] = "front"
    result["display"] = {"gui": {"rotation": list(angle), "scale": [0.95] * 3}}
    return result


def _transmitter(name, original):
    match = re.fullmatch(r"(?:(\w+)_)?sculk_transmitter(_linked)?", name)
    if not match:
        return
    dye, linked = match.groups()
    band = _B + dye + "_wool" if dye else _D + "sculk_stone"
    eye = _B + ("sea_lantern" if linked else "black_concrete")
    pieces = [_box("stone", 4, 1, 6, 12, 12, 10), _box("band", 3, 2, 5, 13, 10, 11),
              _box("stone", 5, 4, 4, 11, 9, 5), _box("eye", 6, 5, 3.75, 10, 8, 4),
              _box("metal", 5, 12, 7, 6, 15, 9), _box("metal", 10, 12, 7, 11, 15, 9)]
    if linked:
        pieces.append(_box("eye", 5, 14, 6.8, 11, 15.5, 9.2))
    result = _icon(dict(stone=_D + "polished_sculk_stone", band=band, eye=eye, metal=_B + "iron_block"), pieces)
    if "overrides" in original:
        result["overrides"] = original["overrides"]
    return result


def _wood_item(name):
    if not name.startswith(("bloom_", "echo_")):
        return
    species, kind = name.split("_", 1)
    prefix = _D + species
    wood = prefix + "_planks"
    if kind == "door":
        return json.loads(_door_model(prefix + "_door_bottom", prefix + "_door_top"))
    if kind == "hanging_sign":
        parts = [_box("wood", 1, 2, 7, 15, 10, 9)]
        for x in (3, 12):
            parts.extend([_box("iron", x, 10, 7, x + 1, 15, 9),
                          _box("iron", x - .5, 12, 7.5, x + 1.5, 14, 8.5)])
        return _icon(dict(wood=wood, iron=_B + "iron_block"), parts)
    if kind not in ("boat", "chest_boat"):
        return
    parts = [_box("wood", 1, 3, 4, 15, 4, 12), _box("wood", 1, 4, 3, 15, 7, 4),
             _box("wood", 1, 4, 12, 15, 7, 13), _box("wood", 0, 4, 4, 1, 7, 12),
             _box("wood", 15, 4, 4, 16, 7, 12), _box("wood", 3, 4, 4, 5, 5, 12)]
    textures = {"wood": wood}
    if kind == "chest_boat":
        textures.update(chest=_B + "oak_planks", hinge=_B + "iron_block", rim=_B + "dark_oak_planks")
        parts.extend([_box("chest", 8, 4, 5, 14, 11, 11), _box("rim", 7.9, 8.5, 4.9, 14.1, 9.2, 11.1),
                      _box("hinge", 10.5, 8, 4.5, 11.5, 10, 5)])
    return _icon(textures, parts, (28, -22, 0))


def _gleam(name):
    match = re.fullmatch(r"porous_sculk_gleam_([0-6])", name)
    if not match and name not in ("gloomslate_light", "lite_block", "bordered_lite_block", "sculk_gleam"):
        return
    dark = _D + ("gloomslate" if name == "gloomslate_light" else "sculk_stone")
    light = _B + ("glowstone" if "lite" in name else "sea_lantern")
    elements = []
    for side in _SIDES:
        if match and side not in ("up", "down"):
            # Seven distinct reservoir levels, independent of the block's world rotation.
            level = 16 - 2.5 * int(match[1])
            elements.append(_face(side, "base", 0, 0, 16, level))
            if level < 16:
                elements.append(_face(side, "light", 0, level, 16, 16))
        else:
            rim = {"gloomslate_light": 4, "bordered_lite_block": 2, "sculk_gleam": 1}.get(name, 0)
            if rim:
                elements.extend([_face(side, "base", 0, 0, 16, rim), _face(side, "base", 0, 16 - rim, 16, 16),
                                 _face(side, "base", 0, rim, rim, 16 - rim),
                                 _face(side, "base", 16 - rim, rim, 16, 16 - rim)])
            elements.append(_face(side, "light", rim, rim, 16 - rim, 16 - rim))
    return _model(dict(light=light, base=dark), elements)


_FIXTURES = {"archwood": _A + "archwood_planks", "golden": _B + "gold_block", "sourcestone": _A + "sourcestone",
             "polished_sourcestone": _A + "smooth_sourcestone", "": _B + "iron_block", "soul": _B + "iron_block"}


def _fixture(name, item, parent):
    match = re.fullmatch(r"(?:(golden|archwood|sourcestone|polished_sourcestone|soul)_)?"
                         r"(chain|lantern|magelight_lantern)(_hanging)?", name)
    if not match:
        return
    wood, what, hanging = match.groups()
    slots = {"rim": _FIXTURES[wood or ""]}
    parts = []
    if what == "chain":
        if not item and parent != _B + "chain":
            return
        for y in (0, 5, 10):
            for a in (6, 9):
                parts.append(_box("rim", 7.5, y, a, 8.5, y + 6, a + 1) if y == 5 else
                             _box("rim", a, y, 7.5, a + 1, y + 6, 8.5))
            for b in (y, y + 5):
                parts.append(_box("rim", 7.5, b, 7, 8.5, b + 1, 9) if y == 5 else
                             _box("rim", 7, b, 7.5, 9, b + 1, 8.5))
    else:
        if not item and parent != _B + ("template_hanging_lantern" if hanging else "template_lantern"):
            return
        y = 2 if hanging else 0
        slots["core"] = (_B + "sea_lantern" if wood == "soul" else _A + "source_gem_lamp_on"
                         if what == "magelight_lantern" else _B + "glowstone")
        parts = [_box("rim", 5, y, 5, 11, y + 1, 11), _box("core", 5.1, y + 1, 5.1, 10.9, y + 7, 10.9),
                 _box("rim", 5, y + 7, 5, 11, y + 8, 11), _box("rim", 6, y + 8, 6, 10, y + 9, 10),
                 _box("rim", 6.5, y + 11, 7.5, 9.5, y + 12, 8.5)]
        for x in (5, 10.25):
            for z in (5, 10.25):
                parts.append(_box("rim", x, y + 1, z, x + .75, y + 7, z + .75))
        for x in (6.5, 8.5):
            parts.append(_box("rim", x, y + 9, 7.5, x + 1, y + 11, 8.5))
        if hanging:
            parts.append(_box("rim", 7.5, 14, 7, 8.5, 16, 9))
    return _icon(slots, parts, (13, -30, 0)) if item else _model(slots, parts)


_DEVICES = {
    "animal_generator": "bone", "animal_spawner": "egg", "aura_detector": "ender_eye",
    "auto_crafter": "iron_pickaxe", "chorus_generator": "chorus_fruit", "conversion_catalyst": "gold_nugget",
    "crushing_catalyst": "flint", "ender_crate": "ender_pearl", "firework_generator": "firework_rocket",
    "flower_generator": "honeycomb", "generator_limit_remover": "shears", "hopper_upgrade": "hopper",
    "item_distributor": "minecart", "lower_limiter": "redstone", "moss_generator": "vines",
    "oak_generator": "stick", "pickup_stopper": "iron_bars", "placer": "brick", "potion_generator": "potion",
    "projectile_generator": "arrow", "rf_converter": "lightning_rod", "slime_split_generator": "slime_ball",
    "snow_creator": "snowball", "time_changer": "ender_eye", "weather_changer": "water_bucket",
}


def _device(name):
    if name not in _DEVICES:
        return
    logo = {"moss_generator": _B + "vine", "flower_generator": _B + "poppy", "pickup_stopper": _B + "iron_bars",
            "rf_converter": _I + "redstone", "time_changer": _I + "_bdc/clock",
            "auto_crafter": _B + "crafting_table_top", "oak_generator": _B + "oak_sapling",
            "hopper_upgrade": _B + "hopper_top"}.get(name, _I + _DEVICES[name])
    frame = _N + ("ancient_planks" if name in ("ender_crate", "oak_generator") else "infused_brick")
    top = _B + ("crafting_table_top" if name == "auto_crafter" else "chiseled_stone_bricks")
    band = _N + ("gold_brick" if name.endswith("_generator") else "infused_iron_block")
    if name == "rf_converter":
        band = _B + "copper_block"
    parts = [_face("up", "top", 0, 0, 16, 16), _face("down", "base", 0, 0, 16, 16)]
    for side in _SIDES[:4]:
        parts.extend([_face(side, "band", 0, 0, 16, 2), _face(side, "base", 0, 2, 16, 14),
                      _face(side, "band", 0, 14, 16, 16),
                      _face(side, "logo", 3, 3, 13, 13, depth=-0.015, uv=[0, 0, 16, 16])])
    model = _model(dict(base=frame, top=top, band=band, logo=logo), parts)
    model["render_type"] = "minecraft:cutout"
    return model


_CHARMS = {
    "golden_charm": "gold_block", "dispel_protection_charm": "amethyst_block", "ender_mask_charm": "obsidian",
    "fire_resistance_charm": "magma", "night_vision_charm": "glowstone", "powdered_snow_walk_charm": "snow",
    "sonic_boom_protection_charm": "sculk", "undying_charm": "emerald_block", "void_protection_charm": "end_stone",
    "water_breathing_charm": "prismarine",
}

_FINDERS = {"netherite": "ancient_debris_side", "outpost": "dark_oak_planks", "end_city": "purpur_block",
            "fortress": "nether_bricks", "loot": "gold_block"}


def _charm(name):
    parts = [_box("gold", 2, 4, 7, 14, 10, 9), _box("gold", 4, 2, 6.95, 12, 12, 9.05),
             _box("gem", 4, 4, 6, 12, 10, 10), _box("gem", 5, 3, 6.2, 11, 11, 9.8),
             _box("gold", 6, 12, 7.5, 7, 15, 8.5), _box("gold", 9, 12, 7.5, 10, 15, 8.5),
             _box("gold", 7, 14, 7.5, 9, 15, 8.5)]
    return _icon(dict(gold=_B + "gold_block", gem=_B + _CHARMS[name]), parts)


def _finder(name):
    target = name.removesuffix("_finder")
    parts = [_box("handle", 7, 0, 7, 9, 7, 9), _box("metal", 3, 6, 7, 13, 14, 9),
             _box("metal", 4, 5, 6.95, 12, 15, 9.05), _box("target", 4, 7, 6, 12, 13, 10),
             _box("eye", 7, 9, 5.9, 9, 11, 10.1)]
    return _icon(dict(handle=_N + "ancient_planks", metal=_N + "infused_iron_block",
                      target=_B + _FINDERS[target], eye=_B + "sea_lantern"), parts, (0, -10, -25))


def _suit(name, old):
    group, _, piece = name.partition("_")
    if group not in ("machinaguard", "technomancer", "artificer"):
        return
    layers = old.get("textures", {})
    if not layers.get("layer0", "").endswith("_tint") or not layers.get("layer1", "").endswith("_brass"):
        return
    piece = {"cap": "helmet", "tunic": "chestplate", "pants": "leggings", "shoes": "boots"}.get(piece, piece)
    # The native colour handler dyes layer zero. Preserve that index for the cloth,
    # and retain index one on the brass fittings across the different suits.
    fabric = _B + ("iron_block" if group == "machinaguard" else "white_wool")
    parts = []

    def cloth(*box):
        parts.append(_box("base", *box, tint=0))

    def trim(*box):
        parts.append(_box("brass", *box, tint=1))

    if piece == "helmet":
        cloth(3, 8.5, 3, 13, 13, 13)
        cloth(3, 4, 8, 13, 7.5, 13)
        trim(2, 7.5, 2, 14, 8.5, 14)
        if group == "technomancer":
            cloth(5, 13, 5, 11, 15, 11)
        if group == "machinaguard":
            trim(7, 4, 3, 9, 7.5, 4)
        elif group == "artificer":
            trim(4, 8.5, 2.5, 7, 11, 3)
            trim(9, 8.5, 2.5, 12, 11, 3)
    elif piece == "chestplate":
        cloth(4, 2, 5, 12, 13, 11)
        for x in (1, 12):
            cloth(x, 9, 5, x + 3, 14, 11)
            trim(x, 8, 4.9, x + 3, 9, 11.1)
        trim(4, 3, 4.8, 12, 4, 11.2)
        if group == "machinaguard":
            trim(5, 8, 4, 11, 11, 5)
        elif group == "technomancer":
            cloth(3, 1, 4.95, 13, 3, 11.05)
            trim(7, 6, 4.5, 9, 13, 5)
    elif piece in ("boots", "leggings"):
        for x in (3, 9):
            if piece == "boots":
                cloth(x, 3, 6, x + 4, 11, 11)
                cloth(x, 3, 3, x + 4, 6, 6)
                trim(x, 2, 3, x + 4, 3, 11)
                trim(x, 10, 5.9, x + 4, 11, 6)
            else:
                cloth(x, 2, 5, x + 4, 11, 11)
                trim(x, 3, 4.9, x + 4, 4, 11.1)
            if group == "machinaguard":
                trim(x + 1, 6, 4.5, x + 3, 9, 6)
            elif group == "technomancer":
                trim(x, 5, 4.8, x + 4, 6, 5.1 if piece == "leggings" else 6)
        if piece == "leggings":
            cloth(3, 11, 5, 13, 13, 11)
            trim(3, 13, 4.9, 13, 14, 11.1)
    else:
        return
    return _icon(dict(base=fabric, brass="create:block/brass_block"), parts, (13, -23, 0))


_FOOD = {
    "heating_tray_side": "cooking_pot_tray_side", "heating_tray_top": "cooking_pot_tray_top",
    "bamboo_basket_side": "basket_side", "bamboo_basket_top": "basket_top",
    "bamboo_basket_handle": "basket_handle", "bamboo_basket_bottom": "basket_bottom",
    "pumpkin_pie_top": "merrymaking:block/pie/pumpkin_top", "pumpkin_pie_inner": "apple_pie_inner",
    "roast_chicken": "roast_chicken_body", "roast_chicken_details": "roast_chicken_gibs",
    "roast_chicken_leftovers": "roast_chicken_eaten", "roast_chicken_side_dish": "carrot_crate_top",
    "honey_glazed_ham": "honey_glazed_ham_body", "honey_glazed_ham_details": "honey_glazed_ham_bone",
    "honey_glazed_ham_side_dish": "potato_crate_top", "tray": "cooking_pot_tray_top",
    "platter": "cutting_board", "bowl": _B + "stripped_oak_log", "gleaming_salad": "cabbage_crate_top",
    "gleaming_salad_details": "quark:block/golden_carrot_crate_top",
    "gleaming_salad_leftovers": "cutting_board", "shepherds_pie_leftovers": "tray_pie_leftover",
    "honey_glazed_ham_leftovers": "honey_glazed_ham_bone",
    **{f"tomatoes_on_rope_stage{i}": f"tomatoes_vine_stage{i}" for i in range(4)},
}


def _swap(old, sprites, covered):
    slots = dict(old.get("textures", {}))
    for key, sprite in list(slots.items()):
        if sprite in sprites and _png(sprite) not in covered and _png(sprites[sprite]) in covered:
            slots[key] = sprites[sprite]
    if slots != old.get("textures", {}):
        return dict(old, textures=slots)


def _choose(ns, item, name, old, covered):
    parent = old.get("parent", "")
    if ns == "ars_technica" and item:
        return _suit(name, old)
    if ns == "ars_additions":
        if item and name in _CHARMS:
            return _charm(name)
        if item and name == "polished_sourcestone_door":
            door = "ars_additions:block/polished_sourcestone_door_"
            return json.loads(_door_model(door + "bottom", door + "top"))
        return _fixture(name, item, parent)
    if ns == "naturesaura":
        if not item and name.startswith("infused_"):
            return _swap(old, {_N + "infused_stone": _B + "mossy_cobblestone"}, covered)
        if not item and name == "nether_grass":
            return _swap(old, {_N + "nether_grass": _B + "crimson_nylium_side"}, covered)
        if not item and name == "nether_wart_mushroom":
            return _swap(old, {_N + "nether_wart_mushroom": _B + "nether_wart_block"}, covered)
        if item and name.endswith("_finder") and name[:-7] in _FINDERS:
            return _finder(name)
        if not item and parent in (_B + "cube_bottom_top", _B + "cube_all"):
            return _device(name)
    if ns == "deeperdarker":
        if item:
            return _transmitter(name, old) or _wood_item(name)
        sprites = {
            _D + "echo_log": _B + "warped_stem", _D + "stripped_echo_log_top": _B + "stripped_warped_stem_top",
            _D + "echo_leaves": "biomesoplenty:block/magic_leaves", _D + "gloomy_grass": _B + "warped_roots",
            _D + "glowing_grass": _B + "nether_sprouts", _D + "sculk_tendrils": _B + "twisting_vines",
            _D + "sculk_tendrils_plant": _B + "twisting_vines_plant",
            _D + "glowing_roots": _B + "cave_vines_lit", _D + "glowing_roots_plant": _B + "cave_vines_plant_lit",
        }
        if name in ("gloomslate_redstone_ore", "gloomslate_copper_ore"):
            sprites[_D + name] = _B + name.replace("gloomslate", "deepslate")
        if name in ("sculk_stone_redstone_ore", "sculk_stone_copper_ore") and parent == _B + "cube_all":
            # Keep the dark sculk stone visible around a deepslate ore centre.
            ore = _B + name.replace("sculk_stone", "deepslate")
            faces = []
            for side in _SIDES:
                faces.extend([_face(side, "rock", 0, 0, 16, 2), _face(side, "rock", 0, 14, 16, 16),
                              _face(side, "rock", 0, 2, 2, 14), _face(side, "rock", 14, 2, 16, 14),
                              _face(side, "ore", 2, 2, 14, 14, uv=[0, 0, 16, 16])])
            return _model(dict(rock=_D + "sculk_stone", ore=ore), faces)
        mapped = _swap(old, sprites, covered)
        if mapped:
            return mapped
        if parent in (_B + "cube_all", _B + "cube_column"):
            return _gleam(name)
    if ns == "farmersdelight" and not item:
        sprites = {_F + key: value if ":" in value else _F + value for key, value in _FOOD.items()}
        return _swap(old, sprites, covered)


def generate(originals, covered, protected):
    output = {}
    namespaces = {"naturesaura", "deeperdarker", "ars_technica", "ars_additions", "farmersdelight"}
    for path, old in originals.items():
        parts = path.split("/")
        if len(parts) != 5 or parts[1] not in namespaces or parts[2] != "models" or path in protected:
            continue
        if parts[3] not in ("item", "block") or not path.endswith(".json") or "loader" in old:
            continue
        item = parts[3] == "item"
        if item and old.get("parent") not in (_I + "generated", "item/generated", _I + "handheld"):
            continue
        if "overrides" in old and "sculk_transmitter" not in path:
            continue
        original = old.get("textures", {})
        if not isinstance(original, dict) or not all(isinstance(v, str) for v in original.values()):
            continue
        references = [_png(v) for v in original.values() if not v.startswith("#")]
        if not references or all(v in covered for v in references):
            continue
        model = _choose(parts[1], item, parts[-1][:-5], old, covered)
        if model is None:
            continue
        if any(_png(v) not in covered and v not in original.values()
               for v in model.get("textures", {}).values() if not v.startswith("#")):
            continue
        output[path] = json.dumps(model, separators=(",", ":")).encode("ascii")
    return output
