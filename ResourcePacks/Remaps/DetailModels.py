"""Furniture, instruments, seasonal items and machines built solely from existing atlas sprites."""
import json
import re
from string import ascii_lowercase

from . import Festive

_SUP = "supplementaries"
_UTIL = "excessive_utilities"
_MERRY = "merrymaking"
_SIDES = ("north", "south", "east", "west", "up", "down")
_BLOCK = "minecraft:block/"
_BASE = "minecraft:block/block"


def _png(sprite):
    namespace, name = sprite.split(":", 1) if ":" in sprite else ("minecraft", sprite)
    return f"assets/{namespace}/textures/{name}.png"


def _box(slot, x, y, z, right, top, back, tint=None, cull=False):
    faces = {}
    for side in _SIDES:
        face = {"texture": "#" + slot}
        if tint is not None:
            face["tintindex"] = tint
        if cull:
            face["cullface"] = side
        faces[side] = face
    return {"from": [x, y, z], "to": [right, top, back], "faces": faces}


def _model(sprites, elements):
    return {"parent": _BASE, "textures": {"particle": "#" + next(iter(sprites)), **sprites},
            "elements": elements}


def _point(side, u, v, depth):
    # Local screen coordinates for each outward-facing panel. North faces have reversed world X.
    return {
        "north": [16 - u, 16 - v, depth], "south": [u, 16 - v, 16 - depth],
        "west": [depth, 16 - v, u], "east": [16 - depth, 16 - v, 16 - u],
        "up": [u, 16 - depth, v], "down": [u, depth, 16 - v],
    }[side]


def _face(side, slot, x, y, right, bottom, depth=0, cull=True, uv=None):
    points = (_point(side, x, y, depth), _point(side, right, bottom, depth))
    face = {"texture": "#" + slot, "uv": uv or [x, y, right, bottom]}
    if cull:
        face["cullface"] = side
    return {"from": list(map(min, *points)), "to": list(map(max, *points)), "faces": {side: face}}


# Seven separate bars retain exact decimal levels on all faces, including two-digit compression tiers.
_BARS = ((0, 0, 4, 1), (3, 1, 4, 3), (3, 4, 4, 6), (0, 6, 4, 7), (0, 4, 1, 6),
         (0, 1, 1, 3), (0, 3, 4, 4))
_DIGITS = ("abcdef", "bc", "abged", "abgcd", "fgbc", "afgcd", "afgecd", "abc", "abcdefg", "abcdfg")


def _numeral(number):
    text = str(number)
    for index, digit in enumerate(text):
        origin = 6 if len(text) == 1 else 3.5 + 5 * index
        if digit == "1" and len(text) == 1:
            origin -= 1.5
        if digit in "017":
            yield origin + 3, 7.5, origin + 4, 8.5
        if digit == "0":
            yield origin, 7.5, origin + 1, 8.5
        for bar in _DIGITS[int(digit)]:
            left, top, right, bottom = _BARS[ord(bar) - ord("a")]
            yield origin + left, 4.5 + top, origin + right, 4.5 + bottom


# Rectangular strokes for a custom alphabet. The lamp's original rune property still selects A through Z.
_STROKES = {
    "a": (5, 3, 11, 4.5), "b": (10, 4.5, 11.5, 7.5), "c": (10, 8.5, 11.5, 11.5),
    "d": (5, 11.5, 11, 13), "e": (4.5, 8.5, 6, 11.5), "f": (4.5, 4.5, 6, 7.5),
    "g": (4.5, 7.5, 11.5, 8.5), "h": (7.25, 4.5, 8.75, 7.5), "i": (7.25, 8.5, 8.75, 11.5),
    "j": (7.25, 7.5, 8.75, 8.5), "k": (4.5, 7.5, 6, 8.5), "l": (10, 7.5, 11.5, 8.5),
    "m": (6, 6, 7.5, 7.5), "n": (8.5, 8.5, 10, 10), "o": (8.5, 6, 10, 7.5),
    "p": (6, 8.5, 7.5, 10), "q": (11, 11.5, 12.5, 13.4), "r": (8.5, 7.5, 10, 8.5),
}
_LETTERS = ("abcefg", "cdefg", "afked", "bcdeg", "afged", "afge", "afkedcnr", "fbgec", "ahjid",
            "blcde", "fkeojn", "fked", "fkeblch", "fkeblcmjn", "abcdefkl",
            "abfge", "abcldefkq", "abfgen", "afgcd", "ahji", "fkedclb", "fbklnpd", "fkeblcid",
            "fbmojnpec", "fbgi", "abojped")


def _panel(material, legend, strokes, inset=0):
    # Keep edges flush and recess the backing slightly, so no glyph intersects the adjacent block.
    sprites = {"body": material, "plate": _BLOCK + "black_concrete", "mark": legend}
    parts = []
    strokes = list(strokes)
    for side in _SIDES:
        for rect in ((inset, inset, 16 - inset, 2.5), (inset, 13.5, 16 - inset, 16 - inset),
                     (inset, 2.5, 2.5, 13.5), (13.5, 2.5, 16 - inset, 13.5)):
            parts.append(_face(side, "body", *rect, inset, not inset))
        parts.append(_face(side, "plate", 2.25, 2.25, 13.75, 13.75, inset + 0.04, not inset))
        parts.extend(_face(side, "mark", *rect, inset, not inset) for rect in strokes)
    return _model(sprites, parts)


def _checker(low, high):
    parts = []
    for side in _SIDES:
        base = 0 if side in ("north", "south") else 1
        if side in ("up", "down"):
            depth = 16 - high if side == "up" else low
            rows = (0, 8)
        else:
            depth = 0
            rows = range(16 - high, 16 - low, 8)
        for y in rows:
            for x in (0, 8):
                slot = ("dark", "light")[(base + x // 8 + y // 8) % 2]
                parts.append(_face(side, slot, x, y, x + 8, y + 8, depth, depth == 0))
    return _model({"dark": _BLOCK + "polished_blackstone", "light": _BLOCK + "quartz_block_top"}, parts)


def _machine(doc, on_front):
    textures = dict(doc["textures"])
    textures.update(north=on_front[:-3], indicator=_BLOCK + "lime_concrete", bezel=_BLOCK + "black_concrete")
    for key, sprite in list(textures.items()):
        if sprite == "excessive_utilities:block/generator/magmatic/side":
            textures[key] = "excessive_utilities:block/machine_block/side"
    body = _box("north", 0, 0, 0, 16, 16, 16, cull=True)
    for side in _SIDES:
        body["faces"][side]["texture"] = "#" + side
    # The glowing strip and two green indicators distinguish powered machines from their idle counterparts.
    del body["faces"]["north"]
    return _model(textures, [
        body, _face("north", "north", 0, 0, 16, 13), _face("north", "north", 0, 13, 2, 16),
        _face("north", "north", 14, 13, 16, 16), _face("north", "bezel", 2, 13, 14, 16, 0.04),
        _face("north", "indicator", 3, 14, 9, 15), _face("north", "indicator", 10, 14, 11, 15),
        _face("north", "indicator", 12, 14, 13, 15),
    ])


def _utilities(add, ns, name, doc):
    textures = doc.get("textures", {})
    if ns == _SUP:
        if match := re.fullmatch(r"block/end_lamps/end_stone_lamp_([a-z])", name):
            letter = match[1]
            strokes = (_STROKES[key] for key in _LETTERS[ascii_lowercase.index(letter)])
            add(_panel(_BLOCK + "end_stone_bricks", _BLOCK + "sea_lantern", strokes))
        elif match := re.fullmatch(r"block/redstone_illuminator_(\d|1[0-5])", name):
            power = int(match[1])
            body = _BLOCK + ("redstone_lamp_on" if power else "redstone_lamp")
            add(_panel(body, _BLOCK + ("redstone_block" if power else "gray_concrete"), _numeral(power)))
        elif name in ("block/checker_block", "block/checker_slab", "block/checker_slab_top"):
            add(_checker(8 if name.endswith("_top") else 0, 8 if name.endswith("_slab") else 16))
    if ns != _UTIL:
        return
    if match := re.fullmatch(r"block/compressed_(cobblestone|cobbled_deepslate|gravel|sand|dirt)_([1-9]|1[0-6])", name):
        if textures.get("texture") == _BLOCK + match[1]:
            add(_panel(textures["texture"], _BLOCK + "gold_block", _numeral(int(match[2]))))
    elif match := re.fullmatch(r"block/redstone_lantern_(\d|1[0-5])", name):
        add(_panel(_BLOCK + "redstone_block", _BLOCK + "sea_lantern", _numeral(int(match[1])), 1))
    elif name.endswith("_generator_on") and textures.keys() >= set(_SIDES):
        if re.fullmatch(r"excessive_utilities:block/generator/\w+/front_on", textures.get("north", "")):
            add(_machine(doc, textures["north"]))
    elif name == "block/magmatic_generator_off":
        add(_replace(doc, {"excessive_utilities:block/generator/magmatic/side":
                           "excessive_utilities:block/machine_block/side"}))
    elif name == "block/antenna":
        add(_replace(doc, {"excessive_utilities:block/terraformer/antenna/" + key: _BLOCK + material
                           for key, material in (("base", "iron_block"), ("side", "copper_block"),
                                                 ("top", "gold_block"))}))
    elif name.startswith("block/ender_quarry_") and name.endswith("_upgrade"):
        role = textures.get("texture", "").rsplit("/", 1)[-1]
        family, _, level = role.partition("_")
        if family in ("speed", "fortune") and level in ("one", "two", "three"):
            material = "emerald_block" if family == "fortune" else "gold_block"
            number = ("one", "two", "three").index(level) + 1
            strokes = [(3.5 + 3 * i, 4, 5.5 + 3 * i, 12) for i in range(number)]
            strokes = [(x + 1.5 * (3 - number), y, end + 1.5 * (3 - number), bottom)
                       for x, y, end, bottom in strokes]
            add(_panel(_BLOCK + material, _BLOCK + "white_concrete", strokes, 1))
        elif role in ("silk_touch", "world_hole"):
            material = "white_wool" if role == "silk_touch" else "crying_obsidian"
            add(_model({"upgrade": _BLOCK + material}, [_box("upgrade", 1, 1, 1, 15, 15, 15)]))


def _replace(doc, substitutions):
    textures = {key: substitutions.get(value, value) for key, value in doc["textures"].items()}
    return dict(doc, textures=textures)


def _spikes(tipped):
    suffix = "_tipped" if tipped else ""
    sprites = {"base": "supplementaries:block/bamboo_spikes_base" + suffix, "wood": _BLOCK + "bamboo_block",
               "edge": _BLOCK + "stripped_bamboo_block"}
    parts = [_box("base", 0, 0, 15, 16, 16, 16)]
    if tipped:
        del sprites["edge"]
        sprites["coating"] = _BLOCK + "white_concrete"
    for x, y in ((4, 4), (4, 12), (8, 8), (12, 4), (12, 12)):
        parts.append(_box("wood", x - 1.25, y - 1.25, 6, x + 1.25, y + 1.25, 15))
        if tipped:
            parts.append(_box("coating", x - 1, y - 1, 4, x + 1, y + 1, 6, tint=1))
            parts.append(_box("coating", x - 0.5, y - 0.5, 2, x + 0.5, y + 0.5, 4, tint=2))
        else:
            parts.extend([_box("edge", x - 1, y - 1, 4, x + 1, y + 1, 6),
                          _box("edge", x - 0.5, y - 0.5, 2, x + 0.5, y + 0.5, 4)])
    return _model(sprites, parts)


def _daub(kind, textures):
    parts = []
    for side in _SIDES:
        for rect in ((0, 0, 16, 2), (0, 14, 16, 16), (0, 2, 2, 14), (14, 2, 16, 14)):
            parts.append(_face(side, "beam", *rect))
        parts.append(_face(side, "daub", 1.75, 1.75, 14.25, 14.25, 0.06))
        if kind == "frame":
            continue
        mirrored = textures.get(side, "").endswith("_f")
        angles = (45, -45) if kind == "cross_brace" else (-45 if mirrored else 45,)
        for index, angle in enumerate(angles):
            element = _face(side, "beam", 7.25, 0.35, 8.75, 15.65, index * 0.03)
            axis = "z" if side in ("north", "south") else "x" if side in ("west", "east") else "y"
            element["rotation"] = {"origin": [8, 8, 8], "axis": axis,
                                   "angle": -angle if side in ("north", "west", "down") else angle}
            parts.append(element)
    return _model({"beam": _BLOCK + "stripped_dark_oak_log", "daub": "supplementaries:block/daub"}, parts)


def _safe(opened):
    body = _box("case", 1, 0, 1, 15, 16, 15)
    for side in ("up", "down"):
        body["faces"][side] = {"texture": "#base", "cullface": side}
    del body["faces"]["north"]
    parts = [body]
    for rect in ((1, 0, 15, 2), (1, 14, 15, 16), (1, 2, 3, 14), (13, 2, 15, 14)):
        parts.append(_face("north", "case", *rect, 1, False))
    if opened:
        parts.extend([_box("dark", 3, 2, 1.1, 13, 14, 2), _box("base", 3, 7, 1, 13, 8, 1.1)])
    else:
        parts.extend([_box("base", 3, 2, 1, 13, 14, 2), _box("dark", 6, 6, 0.7, 10, 10, 1),
                      _box("handle", 5, 7.5, 0.3, 11, 8.5, 0.7), _box("handle", 7.5, 5, 0.4, 8.5, 11, 0.7)])
    return _model({"case": "supplementaries:block/safe_side", "base": "supplementaries:block/safe_bottom",
                   "dark": _BLOCK + "black_concrete", "handle": _BLOCK + "gold_block"}, parts)


def _hourglass(item):
    sprites = {"cap": _BLOCK + "gold_block", "rail": _BLOCK + "dark_oak_planks",
               "sand": _BLOCK + "sand", "glass": _BLOCK + "glass"}
    parts = [_box("cap", 4, 0, 4, 12, 2, 12), _box("cap", 4, 14, 4, 12, 16, 12),
             _box("glass", 5, 2, 5, 11, 7, 11), _box("glass", 5, 9, 5, 11, 14, 11),
             _box("glass", 7, 7, 7, 9, 9, 9)]
    parts.extend(_box("rail", x, 2, z, x + 1, 14, z + 1) for x in (4, 11) for z in (4, 11))
    if item:
        parts.extend([_box("sand", 5.2, 2, 5.2, 10.8, 4, 10.8), _box("sand", 6, 4, 6, 10, 5, 10),
                      _box("sand", 7.7, 5, 7.7, 8.3, 10, 8.3), _box("sand", 6, 9, 6, 10, 11, 10)])
    else:
        # World glass lies along Z. Leave the moving sand to Supplementaries.
        for part in parts:
            for key in ("from", "to"):
                x, y, z = part[key]
                part[key] = [x, z, y]
    return dict(_model(sprites, parts), render_type="minecraft:cutout")


def _cannon(wood):
    sprites = {"barrel": _BLOCK + "polished_blackstone", "band": _BLOCK + "iron_block",
               "carriage": _BLOCK + "spruce_planks", "core": _BLOCK + "black_concrete"}
    bottom = 6 if wood else 4
    parts = [_box("carriage", 5, bottom - 2, 4, 11, bottom, 13),
             _box("barrel", 6, bottom, 1, 10, bottom + 4, 13),
             _box("band", 5.5, bottom - 0.5, 2, 10.5, bottom + 4.5, 3),
             _box("band", 5.5, bottom - 0.5, 10, 10.5, bottom + 4.5, 11),
             _box("core", 6.6, bottom + 0.6, 0.9, 9.4, bottom + 3.4, 1)]
    if wood:
        sprites["hull"] = _BLOCK + wood + "_planks"
        parts.extend([_box("hull", 1, 2, 1, 15, 4, 15), _box("hull", 1, 4, 1, 3, 7, 15),
                      _box("hull", 13, 4, 1, 15, 7, 15), _box("hull", 3, 4, 13, 13, 7, 15),
                      _box("hull", 3, 4, 1, 13, 5, 3)])
    else:
        parts.extend(_box("carriage", x, 1, 6, x + 2, 6, 11) for x in (3, 11))
    return _model(sprites, parts)


def _cart(cargo):
    sprites = {"iron": _BLOCK + "iron_block", "wheels": _BLOCK + "polished_blackstone"}
    parts = [_box("iron", 1, 3, 2, 15, 5, 14), _box("iron", 1, 5, 2, 15, 7, 3),
             _box("iron", 1, 5, 13, 15, 7, 14), _box("iron", 1, 5, 3, 2, 7, 13),
             _box("iron", 14, 5, 3, 15, 7, 13)]
    parts.extend(_box("wheels", x, 1, z, x + 3, 3, z + 2) for x in (2, 11) for z in (2, 12))
    if cargo == "benchcart":
        sprites["seat"] = _BLOCK + "oak_planks"
        parts.extend([_box("seat", 3, 5, 4, 13, 8, 12), _box("seat", 3, 8, 4, 13, 13, 6)])
    else:
        dispenser = cargo == "dispenser_minecart"
        sprites["front"] = _BLOCK + ("dispenser_front" if dispenser else "note_block")
        sprites["top"] = _BLOCK + ("furnace_top" if dispenser else "jukebox_top")
        sprites["side"] = _BLOCK + ("furnace_side" if dispenser else "note_block")
        payload = _box("side", 3, 5, 3, 13, 15, 13)
        payload["faces"]["north"] = {"texture": "#front", "uv": [0, 0, 16, 16]}
        payload["faces"]["up"] = {"texture": "#top", "uv": [0, 0, 16, 16]}
        parts.append(payload)
    return _model(sprites, parts)


def _furniture(add, ns, name, doc):
    if (ns, name) in (("railways", "item/benchcart"), ("railways", "item/jukeboxcart"),
                      (_SUP, "item/dispenser_minecart")):
        add(_cart(name[5:]))
    if ns != _SUP:
        return
    if name.startswith(("block/faucet", "block/goblet", "block/fire_pit")) and "textures" in doc:
        # The custom loaders keep their own liquid and rotation data.
        add(_replace(doc, {"supplementaries:block/faucet": _BLOCK + "copper_block",
                           "supplementaries:block/goblet": _BLOCK + "gold_block",
                           "supplementaries:block/fire_pit_fire": _BLOCK + "fire_0",
                           "supplementaries:block/fire_pit_top": _BLOCK + "magma",
                           "supplementaries:block/fire_pit_top_off": _BLOCK + "coal_block"}))
    elif name in ("block/safe_closed", "block/safe_open"):
        add(_safe(name.endswith("_open")))
    elif name in ("block/hourglass", "item/hourglass", "item/hourglass_3d"):
        add(_hourglass(name.startswith("item/")))
    elif name in ("item/faucet", "item/item_shelf"):
        if name == "item/faucet":
            add(_model({"copper": _BLOCK + "copper_block", "tap": _BLOCK + "iron_block"}, [
                _box("copper", 5, 5, 13, 11, 11, 15), _box("copper", 6, 6, 3, 10, 10, 13),
                _box("copper", 6, 3, 3, 10, 6, 7), _box("tap", 7, 10, 5, 9, 12, 7),
                _box("tap", 4, 12, 5, 12, 13, 7)]))
        else:
            add(_model({"shelf": "supplementaries:block/item_shelf"}, [_box("shelf", 0, 6, 5, 16, 9, 11)]))
    elif re.fullmatch(r"(block|item)/bamboo_spikes(_tipped)?", name):
        add(_spikes(name.endswith("_tipped")))
    elif match := re.fullmatch(r"block/daub_(frame|brace|brace_f|cross_brace)", name):
        add(_daub(match[1], doc["textures"]))
    elif match := re.fullmatch(r"item/cannon(?:_(?:boat|raft)_(\w+))?", name):
        add(_cannon(match[1]))
    elif match := re.fullmatch(r"item/candle_holder_(cupric|ender|soul|spectacle)", name):
        material = {"cupric": "oxidized_copper", "ender": "purpur_block",
                    "soul": "light_blue_concrete", "spectacle": "magenta_glazed_terracotta"}[match[1]]
        add(Festive._holder(_BLOCK + material))


def _bulbs(style, white):
    colors = ("sea_lantern",) if white else ("red_concrete", "yellow_concrete", "lime_concrete", "light_blue_concrete")
    sprites = {"wire": _BLOCK + "green_wool", "cap": _BLOCK + "gold_block"}
    parts = []
    if style == "ornaments":
        for i, (x, y) in enumerate(((5, 5), (11, 5), (8, 11))):
            sprites[str(i)] = _BLOCK + colors[i % len(colors)]
            parts.extend([_box(str(i), x - 2.5, y - 2.5, 5.5, x + 2.5, y + 2.5, 10.5),
                          _box("cap", x - 1, y + 2.5, 7, x + 1, y + 3.5, 9)])
        return _model(sprites, parts)
    count = 6 if style == "tree" else 4
    parts.append(_box("wire", 0, 12, 7, 16, 13, 9))
    for index in range(count):
        x = (index + 0.5) * 16 / count
        x = round(x, 2)
        sprites[str(index)] = _BLOCK + colors[index % len(colors)]
        width = 0.9 if style in ("tree", "icicle") else 1.4
        length = (8, 5, 9, 6)[index] if style in ("icicle", "twinkling") else 3 if style == "tree" else 5
        parts.extend([_box("cap", x - 0.75, 11, 7.25, x + 0.75, 12, 8.75),
                      _box(str(index), x - width, 11 - length, 8 - width, x + width, 11, 8 + width)])
        if style == "twinkling":
            parts.append(_box("cap", x - 1.9, 8, 7.6, x + 1.9, 9, 8.4))
    return _model(sprites, parts)


def _clothing(name):
    base = "red_wool" if "red" in name or "santa" in name or "striped" in name else "green_wool"
    if "reindeer" in name:
        base = "brown_wool"
    sprites = {"cloth": _BLOCK + base, "trim": _BLOCK + "white_wool", "gold": _BLOCK + "gold_block"}
    if name.endswith("sweater"):
        parts = [_box("cloth", 4, 3, 6, 12, 14, 10), _box("cloth", 1, 5, 6, 4, 14, 10),
                 _box("cloth", 12, 5, 6, 15, 14, 10), _box("trim", 4, 2, 6, 12, 3, 10),
                 _box("trim", 1, 4, 6, 4, 5, 10), _box("trim", 12, 4, 6, 15, 5, 10),
                 _box("trim", 6, 13, 5.8, 10, 14.1, 10.2), _box("trim", 5, 8, 5.6, 11, 9, 6),
                 _box("trim", 7.5, 5.5, 5.6, 8.5, 11.5, 6), _box("gold", 7, 7.5, 5.2, 9, 9.5, 5.6)]
    elif name.endswith("pants"):
        parts = [_box("cloth", 3, 10, 6, 13, 14, 10), _box("trim", 3, 14, 6, 13, 15, 10)]
        for x in (3, 9):
            parts.append(_box("cloth", x, 1, 6, x + 4, 10, 10))
            for y in (2, 5, 8):
                parts.append(_box("trim", x, y, 5.8, x + 4, y + 1, 6))
            if "plaid" in name:
                parts.append(_box("gold", x + 1, 1, 5.6, x + 2, 13, 5.8))
    elif name.endswith("slippers"):
        parts = []
        for x in (2, 9):
            parts.extend([_box("cloth", x, 3, 2, x + 5, 6, 13), _box("cloth", x, 6, 8, x + 5, 9, 13),
                          _box("trim", x, 9, 8, x + 5, 10, 13)])
        if "reindeer" in name:
            sprites["nose"] = _BLOCK + "red_wool"
            parts.extend(_box("nose", x, 4, 1, x + 2, 6, 2) for x in (3.5, 10.5))
    elif name.endswith("ears"):
        parts = [_box("cloth", 2, 4, 7, 14, 6, 9)]
        for x in (3, 11):
            parts.extend([_box("cloth", x, 6, 7, x + 2, 15, 9),
                          _box("cloth", x - 2, 9, 7, x + 4, 11, 9)])
    else:
        parts = [_box("trim", 2, 2, 2, 14, 5, 14), _box("cloth", 3, 5, 3, 13, 9, 13),
                 _box("cloth", 5, 9, 5, 13, 12, 11), _box("cloth", 9, 12, 6, 15, 14, 10),
                 _box("trim", 13, 9, 6, 16, 12, 10)]
    return _model(sprites, parts)


def _festive(add, name, doc):
    if not name.startswith("item/") or doc.get("parent") not in ("minecraft:item/generated", "item/generated"):
        return
    icon = doc["textures"].get("layer0", "").removeprefix("merrymaking:item/")
    if match := re.fullmatch(r"item/(classic|tree|icicle|twinkling)_lights_(multi|white)", name):
        add(_bulbs(match[1], match[2] == "white"))
    elif icon in ("ornaments", "ornaments_white"):
        add(_bulbs("ornaments", icon.endswith("_white")))
    elif icon in ("red_santa_hat", "red_ugly_christmas_sweater", "green_ugly_christmas_sweater",
                  "reindeer_ears", "reindeer_slippers", "santa_slippers", "plaid_pajama_pants", "striped_pajama_pants"):
        add(_clothing(icon))
    elif icon == "roof_tiles":
        add(_model({"roof": "merrymaking:block/roof/roof"},
                   [_box("roof", 0, 2 + 3 * i, 4 * i, 16, 5 + 3 * i, 4 * i + 4) for i in range(4)]))
    elif icon == "tree_garland":
        add(_model({"leaves": _BLOCK + "green_wool", "berry": _BLOCK + "red_wool"},
                   [_box("leaves", 0, 8, 6, 4, 12, 10), _box("leaves", 4, 6, 6, 12, 10, 10),
                    _box("leaves", 12, 8, 6, 16, 12, 10), _box("berry", 1, 8, 5, 4, 11, 6),
                    _box("berry", 7, 6, 5, 9, 8, 6), _box("berry", 12, 8, 5, 15, 11, 6)]))
    elif icon == "stocking":
        add(_model({"sock": _BLOCK + "red_wool", "trim": _BLOCK + "white_wool"}, [
            _box("trim", 7, 12, 6, 15, 15, 10), _box("sock", 8, 2, 6, 14, 12, 10),
            _box("sock", 4, 2, 6, 8, 7, 10), _box("trim", 2, 2, 6, 4, 7, 10)]))
    elif match := re.fullmatch(r"(left|right)_(corner|diag|vert)_template", icon):
        add(_template(*match.groups()))
    elif icon.endswith("pine_mantel"):
        material = {"pine_mantel": "stripped_spruce_log", "exposed_pine_mantel": "stripped_oak_log",
                    "weathered_pine_mantel": "stripped_dark_oak_log", "aged_pine_mantel": "spruce_log"}.get(icon)
        if material:
            add(Festive._mantel(_BLOCK + material))


def _shards(count):
    # Assemble the pearl in visible segments while retaining the mod's count predicates.
    sprites = {"core": _BLOCK + "dark_prismarine", "glint": _BLOCK + "prismarine_bricks"}
    parts = []
    for x, y in ((4, 0), (8, 0), (0, 4), (12, 4), (0, 8), (12, 8), (4, 12), (8, 12))[:count]:
        parts.append(_box("core", x, y, 6, x + 4, y + 4, 10))
    if count >= 3:
        parts.append(_box("glint", 4, 4, 5, 12, 8, 11))
    if count >= 6:
        parts.append(_box("glint", 4, 8, 5, 12, 12, 11))
    return _model(sprites, parts)


def _rainbow(name):
    sprites = {"frame": "excessive_utilities:block/machine_block/side",
               "cap": "excessive_utilities:block/machine_block/top"}
    parts = []
    low = 8 if name.endswith("top_slab") else 0
    high = 8 if name.endswith("bottom_slab") else 16
    colors = ("red", "orange", "yellow", "lime", "cyan", "blue", "purple")
    for side in _SIDES[:4]:
        start, end = 16 - high, 16 - low
        parts.append(_face(side, "frame", 0, start, 16, start + 2))
        parts.append(_face(side, "frame", 0, end - 2, 16, end))
        parts.append(_face(side, "frame", 0, start + 2, 1, end - 2))
        parts.append(_face(side, "frame", 15, start + 2, 16, end - 2))
        for i, color in enumerate(colors):
            sprites[color] = _BLOCK + color + "_concrete"
            parts.append(_face(side, color, 1 + 2 * i, start + 2, 3 + 2 * i, end - 2))
    parts.append(_face("up", "cap", 0, 0, 16, 16, 16 - high, high == 16))
    parts.append(_face("down", "cap", 0, 0, 16, 16, low, low == 0))
    return _model(sprites, parts)


def _orchid(stage):
    # Different heights for all ages, including the first red buds at stage five.
    height = 2 + 1.6 * stage
    parts = [_box("stem", 7.5, 0, 7.5, 8.5, height, 8.5)]
    sprites = {"stem": _BLOCK + "green_concrete", "leaf": _BLOCK + "lime_terracotta"}
    for i in range(1 + stage // 2):
        y = i * 2.75 + 0.5
        start = 8.5 if i % 2 else max(2, 5.5 - stage / 2)
        end = 10.5 + stage / 2 if i % 2 else 7.5
        parts.append(_box("leaf", start, y, 7, end, y + 0.8, 9))
    if stage >= 5:
        sprites["bud"] = _BLOCK + "redstone_block"
        size = stage - 4
        parts.append(_box("bud", 8 - size, height - 0.5, 8 - size, 8 + size, height + 1, 8 + size))
    if stage == 7:
        sprites["pollen"] = _BLOCK + "gold_block"
        parts.append(_box("pollen", 7, height + 1, 7, 9, height + 2, 9))
        for x, z in ((8, 4), (8, 12), (4, 8), (12, 8)):
            parts.append(_box("bud", x - 1.5, height, z - 1.5, x + 1.5, height + 1.5, z + 1.5))
    return _model(sprites, parts)


def _more_utilities(add, name):
    if name == "block/creative_chest":
        add(_model({"case": _BLOCK + "purpur_block", "rim": _BLOCK + "crying_obsidian",
                    "lock": _BLOCK + "gold_block"}, [
            _box("case", 1, 0, 1, 15, 8, 15), _box("rim", 1, 8, 1, 15, 9, 15),
            _box("case", 1, 9, 1, 15, 14, 15), _box("lock", 6, 6, 0, 10, 11, 1)]))
    elif name in ("block/rainbow_generator", "block/rainbow_generator_top_slab", "block/rainbow_generator_bottom_slab"):
        add(_rainbow(name))
    elif name in ("block/furnace_off", "block/furnace_on"):
        shell = "excessive_utilities:block/machine_block/"
        front = "furnace_front_on" if name.endswith("_on") else "furnace_front"
        body = _box("side", 0, 0, 0, 16, 16, 16, cull=True)
        for side in ("north", "up", "down"):
            body["faces"][side]["texture"] = "#" + side
        add(_model({"side": shell + "side", "up": shell + "top", "down": shell + "bottom",
                    "north": _BLOCK + front}, [body]))
    elif match := re.fullmatch(r"block/red_orchid_([0-7])", name):
        add(_orchid(int(match[1])))
    elif name == "item/red_orchid":
        add(_orchid(7))
    elif name == "block/transfer_pipe_arm_blocked":
        add(_model({"tube": "excessive_utilities:block/transfer_pipe/pipe", "stop": _BLOCK + "red_concrete"},
                   [_box("tube", 6, 6, 1, 10, 10, 6), _box("stop", 5.5, 5.5, 0, 10.5, 10.5, 1)]))


def _more_furniture(add, name, doc):
    if name in ("block/sack_open", "block/sack_closed") and len(doc.get("elements", ())) >= 2:
        sprites = {"cloth": "supplementaries:block/sack_front", "hem": _BLOCK + "brown_wool",
                   "inside": _BLOCK + "black_concrete"}
        if name.endswith("closed"):
            add(_replace(doc, {"supplementaries:block/sack_closed": _BLOCK + "brown_wool"}))
        else:
            parts = [doc["elements"][0], _box("inside", 4, 12, 4, 12, 12.1, 12),
                     _box("hem", 3, 12, 3, 13, 14, 4), _box("hem", 3, 12, 12, 13, 14, 13),
                     _box("hem", 3, 12, 4, 4, 14, 12), _box("hem", 12, 12, 4, 13, 14, 12)]
            sprites.update({k: v for k, v in doc["textures"].items() if k in ("1", "2", "3")})
            add(_model(sprites, parts))
    elif name in ("block/clock", "block/clock_2"):
        # Movable hands use the original pivot. Keep both dials on the two-sided clock.
        sprites = {"case": doc["textures"].get("1", _BLOCK + "spruce_planks"),
                   "dial": _BLOCK + "quartz_block_top",
                   "tick": _BLOCK + "black_concrete", "pin": _BLOCK + "gold_block"}
        double = name == "block/clock_2"
        parts = [_box("case", 0, 0, 1, 16, 16, 15 if double else 16)]
        for side in ("north", "south") if double else ("north",):
            parts.append(_face(side, "dial", 1, 1, 15, 15, 0.96, False))
            for x, y in ((8, 2), (11, 3), (13, 5), (14, 8), (13, 11), (11, 13), (8, 14),
                         (5, 13), (3, 11), (2, 8), (3, 5), (5, 3)):
                parts.append(_face(side, "tick", x - 0.45, y - 0.45, x + 0.45, y + 0.45, 0.92, False))
        parts.append(_box("pin", 7, 7, 0, 9, 9, 1))
        if double:
            parts.append(_box("pin", 7, 7, 15, 9, 9, 16))
        add(_model(sprites, parts))
    elif name in ("item/globe", "item/globe_sepia"):
        sepia = name.endswith("sepia")
        sprites = {"sea": _BLOCK + ("sandstone" if sepia else "blue_concrete"),
                   "land": _BLOCK + ("brown_terracotta" if sepia else "green_terracotta"),
                   "axle": _BLOCK + "gold_block", "base": _BLOCK + "dark_oak_planks"}
        add(_model(sprites, [
            _box("base", 3, 0, 3, 13, 2, 13), _box("axle", 7, 2, 7, 9, 4, 9),
            _box("sea", 3, 4, 3, 13, 14, 13), _box("axle", 7, 14, 7, 9, 16, 9),
            _box("land", 4, 9, 2.9, 8, 13, 3), _box("land", 6, 6, 2.9, 7, 9, 3),
            _box("land", 10, 7, 2.9, 13, 11, 3), _box("land", 13, 7, 3, 13.1, 11, 7),
            _box("land", 2.9, 6, 6, 3, 12, 12), _box("land", 6, 8, 13, 10, 12, 13.1)]))
    elif name == "block/lock_block":
        add(_panel(_BLOCK + "iron_block", _BLOCK + "gold_block",
                   [(7, 5, 9, 7), (6, 7, 10, 8), (7, 8, 9, 11)]))


def _template(side, role):
    x = 3 if side == "left" else 11
    parts = [_box("board", 1, 1, 7, 15, 15, 8)]
    stripe = _box("mark", x, 3, 6.5, x + 2, 13, 7)
    if role == "corner":
        parts.append(_box("mark", 5, 11, 6.5, 11, 13, 7))
    elif role == "diag":
        stripe = _box("mark", 7, 2, 6.5, 9, 14, 7)
        stripe["rotation"] = {"axis": "z", "angle": 45 if side == "left" else -45, "origin": [8, 8, 8]}
    parts.append(stripe)
    return _model({"board": _BLOCK + "spruce_planks", "mark": _BLOCK + "white_concrete"}, parts)


def generate(originals, covered, protected):
    """Only remove unmatched local bindings and retain item predicates and model-specific transforms."""
    changes = {}
    for path, doc in originals.items():
        if path in protected or not path.startswith(("assets/supplementaries/models/", "assets/merrymaking/models/",
                                                    "assets/excessive_utilities/models/", "assets/railways/models/")):
            continue
        ns = path.split("/")[1]
        name = path.split("/models/")[1][:-5]
        textures = doc.get("textures")
        if not isinstance(textures, dict) or not all(isinstance(value, str) for value in textures.values()):
            continue
        local = {value for value in textures.values() if value.startswith(ns + ":")}
        if not any(_png(value) not in covered and _png(value) not in protected for value in local):
            continue

        def add(model):
            if doc.get("loader") and model.get("loader") != doc["loader"]:
                return
            updated = set(model["textures"].values())
            removed = local - updated
            if not removed or any(_png(value) in protected for value in removed):
                return
            if any(_png(value) not in covered for value in updated if not value.startswith("#")):
                return
            for key in ("overrides", "display", "gui_light"):
                if key in doc:
                    model[key] = doc[key]
            changes[path] = json.dumps(model, separators=(",", ":"), sort_keys=True).encode("ascii")

        if ns == _MERRY:
            _festive(add, name, doc)
        elif ns == _UTIL and re.fullmatch(r"item/ender_shard(_[2-8])?", name):
            if match := re.fullmatch(r"excessive_utilities:item/ender_shard/([1-8])", textures.get("layer0", "")):
                add(_shards(int(match[1])))
        else:
            _utilities(add, ns, name, doc)
            _furniture(add, ns, name, doc)
            if ns == _UTIL:
                _more_utilities(add, name)
            elif ns == _SUP:
                _more_furniture(add, name, doc)
    return changes
