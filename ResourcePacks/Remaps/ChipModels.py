"""Chipped inlays, timber cuts and shaped blocks made from existing atlas sprites."""

import json

BASE = "assets/chipped/models/"
BLOCK = BASE + "block/"
ITEM = BASE + "item/"
SIDES = ("north", "south", "west", "east")
ALL = (*SIDES, "up", "down")
MATERIALS = {
    "ancient_debris": "ancient_debris_side", "basalt": "basalt_side", "borderless_bricks": "bricks",
    "endstone": "end_stone", "lodestone": "lodestone_side", "magma_block": "magma", "quartz_block": "quartz_block_side",
    "snow_block": "snow",
}
DARK = {
    "ancient_debris", "basalt", "blackstone", "coal_block", "crying_obsidian", "dark_prismarine", "deepslate",
    "gilded_blackstone", "mud", "nether_bricks", "netherrack", "obsidian", "red_nether_bricks", "soul_sand",
    "black_concrete", "brown_concrete", "gray_concrete", "blue_concrete", "purple_concrete",
    "stripped_dark_oak_log", "stripped_crimson_stem", "stripped_warped_stem", "stripped_mangrove_log",
}


def _sprite(name):
    return name if ":" in name else "minecraft:block/" + MATERIALS.get(name, name)


def _png(sprite):
    namespace, name = sprite.split(":", 1)
    return f"assets/{namespace}/textures/{name}.png"


def _model(textures, elements):
    return {"parent": "minecraft:block/block", "textures": {k: _sprite(v) for k, v in textures.items()},
            "elements": elements}


def _frame(thickness=1, inset=0):
    start, end = inset, 16 - inset
    return [(start, start, end, start + thickness), (start, end - thickness, end, end),
            (start, start, start + thickness, end), (end - thickness, start, end, end)]


def _posts(*offsets, size=1):
    return [(x, 0, x + size, 16) for x in offsets]


def _bands(*offsets, size=1):
    return [(0, y, 16, y + size) for y in offsets]


# Rectangles are expressed in face-local model units. Adjacent strokes share edges.
EYES = [(3, 4, 6, 7), (10, 4, 13, 7)]
SQUINT = [(3, 5, 6, 6), (10, 5, 13, 6)]
SMILE = [(3, 9, 5, 12), (5, 11, 11, 13), (11, 9, 13, 12)]
FROWN = [(3, 11, 5, 13), (5, 9, 11, 11), (11, 11, 13, 13)]
GRIM = [(2, 3, 4, 5), (4, 4, 7, 7), (9, 4, 12, 7), (12, 3, 14, 5)]
MOTIFS = {
    "angry": GRIM + FROWN,
    "crying": SQUINT + [(3, 6, 4, 10), (12, 6, 13, 10), (6, 10, 10, 13)],
    "duh": [(3, 4, 5, 6), (10, 3, 13, 7), (4, 10, 11, 12), (9, 12, 11, 14)],
    "glad": EYES + SMILE,
    "sad": EYES + FROWN,
    "unamused": SQUINT + [(4, 10, 12, 11)],
    "creeper": [(2, 3, 6, 7), (10, 3, 14, 7), (6, 7, 10, 12), (4, 9, 6, 14), (10, 9, 12, 14)],
    "spider": [(6, 4, 10, 12), (4, 6, 12, 7), (4, 9, 12, 10), (3, 3, 5, 6), (11, 3, 13, 6),
               (3, 10, 5, 13), (11, 10, 13, 13), (1, 7, 5, 8), (11, 7, 15, 8)],
    "heart": [(3, 3, 7, 5), (9, 3, 13, 5), (2, 5, 14, 8), (4, 8, 12, 10), (6, 10, 10, 12), (7, 12, 9, 13)],
    "horned": [(2, 2, 4, 7), (12, 2, 14, 7), (3, 6, 13, 8), (5, 8, 11, 11), (7, 11, 9, 14)],
    "keyhole": [(6, 3, 10, 4), (5, 4, 11, 8), (7, 8, 9, 11), (6, 11, 10, 13)],
    "d_sign": [(4, 3, 6, 13), (6, 3, 10, 5), (6, 11, 10, 13), (10, 5, 12, 11)],
    "f_sign": [(4, 3, 12, 5), (4, 5, 6, 13), (6, 7, 10, 9)],
    "i_sign": [(4, 3, 12, 5), (4, 11, 12, 13), (7, 5, 9, 11)],
    "k_sign": [(4, 3, 6, 13), (6, 7, 9, 9), (8, 5, 10, 7), (8, 9, 10, 11), (10, 3, 12, 5), (10, 11, 12, 13)],
    "l_sign": [(4, 3, 6, 11), (4, 11, 12, 13)],
    "m_sign": [(3, 3, 5, 13), (11, 3, 13, 13), (5, 4, 7, 6), (9, 4, 11, 6), (7, 6, 9, 9)],
    "sign": [(7, 3, 9, 13), (3, 6, 13, 8), (5, 3, 11, 4), (5, 12, 11, 13)],
    "patient": SQUINT + SMILE,
    "stern": GRIM + [(4, 10, 12, 11)],
    "wise": EYES + [(2, 2, 7, 3), (9, 2, 14, 3), (7, 7, 9, 10), (4, 10, 12, 11), (6, 11, 10, 14)],
    "watching": [(3, 6, 13, 10), (5, 5, 11, 6), (5, 10, 11, 11)],
    "wider_watching": [(1, 6, 15, 10), (3, 4, 13, 6), (3, 10, 13, 12)],
    "wither_engraved": [(1, 5, 5, 9), (6, 3, 10, 8), (11, 5, 15, 9), (3, 9, 13, 10), (7, 8, 9, 14)],
}
MOTIFS.update(happy=MOTIFS["glad"], lauching=SQUINT + [(4, 9, 12, 12), (6, 12, 10, 14)],
              meming=MOTIFS["duh"], reanimated=GRIM + [(3, 10, 13, 12)], glowing=EYES,
              scared=EYES + [(6, 9, 10, 13)])


def _partition(strokes):
    """Split the face along inlay boundaries. No overlay quads or coplanar surfaces."""
    edges = sorted({0, 16, *(y for x, a, right, b in strokes for y in (a, b))})
    previous = {}
    for top, bottom in zip(edges, edges[1:]):
        intervals = sorted((x, right) for x, a, right, b in strokes if a <= top < b)
        cuts = []
        for left, right in intervals:
            if cuts and cuts[-1][1] >= left:
                cuts[-1] = (cuts[-1][0], max(cuts[-1][1], right))
            else:
                cuts.append((left, right))
        current = {}
        cursor = 0
        for left, right in cuts + [(16, 16)]:
            for x, end, slot in ((cursor, left, "base"), (left, right, "trim")):
                if x < end:
                    key = (x, end, slot)
                    current[key] = previous.pop(key, top)
            cursor = right
        for (x, end, slot), y in previous.items():
            yield x, y, end, top, slot
        previous = current
    for (x, end, slot), y in previous.items():
        yield x, y, end, 16, slot


def _inlay(base, trim, strokes, cap=None, horizontal=False):
    # Opposite faces can share an element. North and east reverse U to keep lettering legible.
    textures = dict(base=base, trim=trim, particle=base)
    pieces = {}

    def face(bounds, direction, slot, rotate=False):
        quad = {"texture": "#" + slot, "cullface": direction}
        if rotate:
            quad["rotation"] = 180
        pieces.setdefault(bounds, {})[direction] = quad

    for x, y, end, bottom, slot in _partition(strokes):
        low, high = 16 - bottom, 16 - y
        face((x, low, 0, end, high, 16), "south", slot)
        face((16 - end, low, 0, 16 - x, high, 16), "north", slot)
        face((0, low, x, 16, high, end), "west", slot)
        face((0, low, 16 - end, 16, high, 16 - x), "east", slot)
        if not cap:
            face((x, 0, y, end, 16, bottom), "up", slot)
            face((x, 0, low, end, 16, high), "down", slot)
    if cap:
        textures["end"] = cap
        face((0, 0, 0, 16, 16, 16), "up", "end", horizontal)
        face((0, 0, 0, 16, 16, 16), "down", "end")
    return _model(textures, [{"from": box[:3], "to": box[3:], "faces": faces} for box, faces in pieces.items()])


def _column(material, style, horizontal):
    cap = material + "_top"
    if material.startswith("stripped_") and style == "knotted":
        return _inlay(material, "spruce_planks", _frame(2, 4), cap, horizontal)
    if material.startswith("stripped_") and style in MOTIFS:
        trim = "birch_planks" if material in DARK else "dark_oak_planks"
        return _inlay(material, trim, MOTIFS[style], cap, horizontal)
    if material == "hay_block":
        bindings = {
            "antique": ("brown_wool", _bands(3, 11, size=2)), "detailed": ("red_wool", _bands(2, 4, 11, 13)),
            "fertile": ("green_wool", _bands(3, 11, size=2)), "pale": ("white_wool", _bands(2, 13)),
            "rich": ("gold_block", _bands(6, size=4)), "swampy": ("moss_block", _bands(1, 4, 10, 14)),
        }
    elif material == "bone_block":
        bindings = {
            "crunched": ("calcite", _bands(3, 7, 11, size=2)), "dark": ("soul_soil", _posts(1, 6, 11, size=3)),
            "roped": ("spruce_planks", _bands(7, size=2)), "double_roped": ("spruce_planks", _bands(3, 11, size=2)),
            "gilded_basalt": ("gilded_blackstone", _frame(3)), "fractured": ("tuff", _bands(5, 12) + _posts(9)),
            "weaved": ("sandstone", _bands(3, 11, size=2) + _posts(3, 11, size=2)),
        }
    elif material in ("acacia_log", "crimson_stem", "warped_stem"):
        stripped = "stripped_" + material
        bindings = {
            "center_cut": (stripped, _posts(4, size=8)), "edge_cut": (stripped, _posts(0, 13, size=3)),
            "glowing": ("shroomlight", _posts(3, 11, size=2)), "glittering": ("glowstone", _frame(1, 2)),
            "crying": ("crying_obsidian", MOTIFS["crying"]), "bundled": (stripped, _bands(3, 11, size=2)),
            "firewood": (stripped, _bands(0, 4, 8, 12)),
        }
    elif material == "mushroom_stem":
        cap = "mushroom_block_inside"
        bindings = {
            "blooming": ("red_mushroom_block", _bands(0, 12, size=4)), "grimy": ("mud", _bands(12, size=4)),
            "old": ("brown_mushroom_block", SPOTS["sprinkled"]),
            "smooth": ("mushroom_block_inside", _bands(0, 15)),
            "poisonous": ("lime_terracotta", _posts(2, 7, 12, size=2)),
        }
    else:
        return
    if style in bindings:
        trim, cuts = bindings[style]
        base = material + "_side" if material in ("bone_block", "hay_block") else material
        return _inlay(base, trim, cuts, cap, horizontal)


def _cube(material, style):
    if style in MOTIFS:
        trim = "sandstone_top" if material in DARK else "black_concrete"
        return _inlay(material, trim, MOTIFS[style])
    if material.endswith("_froglight") or material in ("glowstone", "shroomlight", "sea_lantern"):
        fixtures = {
            "ad_astra": ("iron_block", _frame(2) + _bands(7, size=2)), "ancient": ("gold_block", _frame(2, 1)),
            "barred": ("polished_blackstone", _frame() + _posts(4, 8, 12)),
            "elemental": ("prismarine", _frame(2) + _frame(1, 4)), "exposed": ("iron_block", _bands(0, 15)),
            "glass": ("light_blue_concrete", _frame()), "reinforced": ("copper_block", _frame(3)),
            "round": ("dark_oak_planks", _frame(2) + [(x, y, x+2, y+2) for x in (2, 12) for y in (2, 12)]),
            "fancy": ("gold_block", _frame(1, 1) + _frame(1, 3)), "framed": ("spruce_planks", _frame(2)),
            "polished": ("quartz_block", _frame(1, 1)), "lodestone": ("lodestone", _frame(3)),
        }
        if style in fixtures:
            trim, cuts = fixtures[style]
            return _inlay(material + "_side" if material.endswith("_froglight") else material, trim, cuts)
    if material == "lodestone" and style == "sea_lantern":
        return _inlay("sea_lantern", material, _frame(3))
    if material == "mangrove_planks" and style in ("chiseled", "shelved"):
        cuts = _frame(2, 1) if style == "chiseled" else _posts(0, 15) + _bands(0, 5, 10, 15)
        return _inlay(material, "stripped_mangrove_log", cuts)


def _box(a, b, slot, faces=ALL):
    return {"from": a, "to": b, "faces": {f: {"texture": "#" + slot} for f in faces}}


# Heights, half-widths. The base and shaft meet at radius 4, both tips meet at radius 1.
SPIKES = {
    "base": [(4, 6), (8, 5), (16, 4)], "middle": [(16, 4)], "frustum": [(7, 4), (16, 3)],
    "tip": [(5, 3), (10, 2), (13, 1)], "tip_merge": [(5, 3), (10, 2), (16, 1)],
}


def _spike(material, direction, stage):
    elements = []
    rows = SPIKES[stage] if stage else [(4, 6), (7, 5), (9, 4), (11, 3), (14, 2), (16, 1)]
    low = 0
    down = direction == "down"
    for high, radius in rows:
        y, end = (16 - high, 16 - low) if down else (low, high)
        # Inner caps are redundant. Keep the exposed shoulder and both ends.
        faces = ALL if not low else (*SIDES, "down" if down else "up")
        elements.append(_box([8 - radius, y, 8 - radius], [8 + radius, end, 8 + radius], "stone", faces))
        low = high
    return _model(dict(stone=material, particle=material), elements)


def _lamp(stem, hanging, original):
    soul = "_soul_lantern" in stem
    kind = stem.removesuffix("_soul_lantern" if soul else "_lantern")
    light = "sea_lantern" if soul else "glowstone"
    trim = "polished_blackstone" if soul else "polished_deepslate"
    shade = light
    radius, height = 3, 8
    elements = []
    if kind in ("big", "donut", "tall", "wide"):
        # These use a packed UV sheet. Reuse each solid original volume, reassigning the shell and frame.
        for piece in original.get("elements", []):
            a, b = piece["from"], piece["to"]
            if piece.get("rotation", {}).get("angle") or any(x >= y for x, y in zip(a, b)):
                continue
            dark = b[1] <= 1 or (a[1] >= 8 and (kind == "wide" or a[1] >= 13))
            if kind == "donut" and a == [6, 13, 6]:
                a = [6, 14, 6]  # The original cap intersects the upper band.
            elements.append(_box(a, b, "trim" if dark else "light"))
        if not elements:
            return
        height = 10 if kind == "wide" else 15
        elements += [_box([7, height, 7], [9, height + 1, 9], "trim")]
        return _model(dict(trim=trim, light=light, particle=trim), elements)
    if kind.endswith("_paper"):
        color = kind[:-6]
        shade = {"golden": "yellow_wool", "dark_blue": "blue_wool", "blue": "light_blue_wool"}.get(
            color, color + "_wool")
        radius, height = (3, 6) if soul else (4, 9)
    elif kind.startswith("small_"):
        shade = kind[6:] + "_wool"
        radius, height = 2, 4
    elif kind.endswith("_tube"):
        shade = kind[:-5] + "_wool"
        radius, height = 2, 10
    elif kind == "ender":
        shade, trim = "purple_concrete", "obsidian"
    elif kind == "wooden_cage":
        trim, height = "spruce_planks", 10
    elif kind == "burning_coal":
        shade, trim = "magma_block", "coal_block"
    elif kind == "iron_bowl":
        trim, radius, height = "iron_block", 4, 4
    elif kind == "checkered_iron":
        trim = "iron_block"
    elif kind != "wrought_iron":
        return
    base = 14 - height if hanging else 2
    top = base + height
    edge = 8 - radius
    end = 8 + radius
    elements.extend([
        _box([edge, base - 1, edge], [end, base, end], "trim"),
        _box([edge, base, edge], [end, top, end], "shade", SIDES),
        _box([edge, top, edge], [end, top + 1, end], "trim"),
        _box([7, top + 1, 7], [9, top + 2, 9], "trim"),
    ])
    if hanging:
        elements.append(_box([7, base - 2, 7], [9, base - 1, 9], "light"))
    else:
        elements.append(_box([edge + 1, 0, edge + 1], [end - 1, 1, end - 1], "trim"))
    for x in (edge, end):
        for z in (edge, end):
            elements.append(_box([x - .4, base - .5, z - .4], [x + .4, top + .5, z + .4], "trim"))
    if shade != light or kind == "checkered_iron":
        mid = base + height // 2
        elements.append(_box([edge - .2, mid - 1, edge - .2], [end + .2, mid, end + .2], "light"))
    return _model(dict(trim=trim, shade=shade, light=light, particle=trim), elements)


# Textured patches of contrasting material on fungal caps and spore-bearing blocks.
SPOTS = {
    "dotted": [(x, y, x + 2, y + 2) for x in (3, 11) for y in (3, 11)] + [(7, 7, 9, 9)],
    "dusted": [(2, 5, 3, 6), (8, 3, 9, 4), (12, 7, 13, 8), (4, 12, 5, 13), (10, 10, 11, 11)],
    "freckled": [(1, 2, 3, 4), (5, 8, 7, 10), (9, 3, 11, 5), (11, 10, 13, 12), (3, 13, 5, 15)],
    "spotted": [(1, 3, 5, 7), (10, 1, 15, 6), (5, 10, 10, 15)],
    "sprinkled": [(1, 2, 4, 3), (5, 9, 6, 12), (12, 10, 15, 11), (7, 4, 10, 5), (1, 6, 2, 9)],
    "scaled": [(1, 4, 7, 6), (9, 4, 15, 6), (5, 11, 11, 13), (0, 11, 3, 13), (13, 11, 16, 13)],
    "smooth": _frame(1),
}


def _organic(material, style):
    if material in ("brown_mushroom_block", "red_mushroom_block"):
        tone, _, pattern = style.rpartition("_")
        colors = {"dark": "brown_terracotta", "light": "mushroom_block_inside", "white": "white_concrete",
                  "": "mushroom_stem"}
        if pattern in SPOTS and tone in colors:
            return _inlay(material, colors[tone], SPOTS[pattern])
    if material in ("nether_wart_block", "warped_wart_block"):
        patterns = {
            "dried": ("soul_soil", "sprinkled"),
            "erratic": ("netherrack", "sprinkled"), "eyed": ("shroomlight", "dotted"),
            "patched": ("netherrack", "spotted"), "porous": ("blackstone", "freckled"),
            "scaled": ("soul_sand", "scaled"), "seared": ("magma_block", "sprinkled"),
            "semi_spongy": ("soul_soil", "dusted"), "spongy": ("soul_soil", "spotted"),
            "bubbling": ("shroomlight", "freckled"), "crumbled": ("warped_nylium", "scaled"),
            "rough": ("warped_stem", "spotted"), "scabbed": ("nether_wart_block", "spotted"),
        }
        if style in patterns:
            trim, pattern = patterns[style]
            return _inlay(material, trim, SPOTS[pattern])
    if material == "moss_block" and style == "crunchy":
        return _inlay("moss_block", "coarse_dirt", SPOTS["dusted"])
    if material == "sand":
        choices = {"pearl": ("sand", "calcite"), "tar": ("soul_sand", "blackstone"),
                   "lush_red": ("red_sand", "moss_block")}
        if style in choices:
            base, trim = choices[style]
            return _inlay(base, trim, SPOTS["sprinkled"])
    if material == "moss_block" and style in ("blue", "lime", "red", "yellow", "spongy"):
        trim = "sponge" if style == "spongy" else style + "_wool"
        return _inlay(material, trim, SPOTS["freckled"])
    if material == "sponge":
        choices = {"fine": ("wet_sponge", "dusted"), "bulby": ("wet_sponge", "spotted"),
                   "smooth": ("yellow_terracotta", "smooth"), "lush": ("moss_block", "freckled")}
        if style in choices:
            trim, pattern = choices[style]
            return _inlay(material, trim, SPOTS[pattern])
    if material.endswith("_wool") and style == "knitted":
        return _inlay(material, "white_wool", SPOTS["scaled"])
    if material == "prismarine" and style == "granite":
        return _inlay(material, "granite", SPOTS["spotted"])
    if material == "gilded_blackstone" and style == "special":
        return _inlay(material, "gold_block", _frame(1, 2))


def _fruit(material, stem):
    if material == "melon":
        colors = {"golden": "gold_block", "swampy": "moss_block", "ripe": "red_terracotta", "sunny": "yellow_wool",
                  "dark": "green_terracotta",
                  "sweet": "pink_terracotta", "tropics": "lime_wool"}
        key = stem.removesuffix("_melon")
        if key in colors:
            return _inlay("melon_side", colors[key], _posts(2, 7, 12, size=2), "melon_top")
        return
    if material == "dried_kelp_block":
        colors = {
            "blue": "warped_wart_block", "brown": "brown_mushroom_block", "crimson": "crimson_stem",
            "rough_crimson": "nether_wart_block", "leafy": "moss_block", "shroomy": "red_mushroom_block",
            "sugarcane": "bamboo_block",
        }
        key = stem.removesuffix("_dried_kelp_block")
        if key in colors:
            return _inlay("dried_kelp_side", colors[key], _bands(3, 11, size=2), "dried_kelp_top")
        return
    if material not in ("pumpkin", "carved_pumpkin", "jack_o_lantern"):
        return
    key = stem.removesuffix("_side")
    if material != "pumpkin":
        key = key.removesuffix("_" + material)
        key = {"end_purple": "end_pumpkin_purple", "end": "end_pumpkin", "nether": "nether_pumpkin"}.get(key, key)
    colors = {
        "kabotchkin": "green_terracotta",
        "dewkin": "lime_terracotta", "rosekin": "pink_terracotta", "pimpkin": "magenta_terracotta",
        "dirty_dewkin": "mud", "dirty_rosekin": "coarse_dirt", "overgrown_autumnkin": "moss_block",
        "overgrown_lumpkin": "green_wool", "overgrown_pimpkin": "lime_wool", "end_pumpkin": "end_stone",
        "end_pumpkin_purple": "purpur_block", "nether_pumpkin": "nether_wart_block", "wide_eyed": "orange_wool",
    }
    if key not in colors:
        return
    if key.startswith("dirty_"):
        cuts = _bands(13, size=3) + SPOTS["freckled"]
    elif key.startswith("overgrown_"):
        cuts = _bands(0, size=3) + SPOTS["sprinkled"]
    else:
        cuts = _posts(1, 6, 11, size=3)
    model = _inlay("pumpkin_side", colors[key], cuts, "pumpkin_top")
    if material != "pumpkin":
        # Keep the east-facing carved or lit expression and the original state rotations.
        for element in model["elements"]:
            element["faces"].pop("east", None)
        model["elements"] = [e for e in model["elements"] if e["faces"]]
        model["textures"]["carving"] = _sprite(material)
        face = {"texture": "#carving", "cullface": "east"}
        model["elements"].append({"from": [0, 0, 0], "to": [16, 16, 16], "faces": {"east": face}})
    return model


# Each tuft has an anchor, horizontal radius and height. Multi-tuft centres must lie on different
# diagonals so that the two crossed planes of each plant never share a plane with any other.
TUFTS = {
    "single": [(8, 8, 7, 12)],
    "short": [(8, 8, 6, 8)],
    "narrow": [(8, 8, 4, 13)],
    "wide": [(8, 8, 8, 10)],
    "tall": [(8, 8, 7, 16)],
    "pair": [(5, 8, 5, 11), (12, 7, 4, 8)],
    "cluster": [(4, 5, 4, 10), (11, 6, 5, 13), (8, 12, 4, 7)],
    "trio": [(4, 7, 4, 9), (12, 8, 4, 9), (8, 5, 4, 12)],
    "low": [(5, 4, 4, 6), (10, 10, 6, 8), (4, 12, 4, 5)],
    "lush": [(6, 7, 6, 15), (11, 5, 5, 11), (10, 12, 4, 8), (4, 11, 4, 7)],
}
PLANTS = {
    "umbrella": ("wide", "warped_roots"),
    "button": ("short", ""), "wicked": ("narrow", "crimson_roots"), "franken": ("pair", "warped_roots"),
    "bulbed": ("tall", "nether_sprouts"), "bulb": ("single", "nether_sprouts"), "bushel": ("lush", ""),
    "cluster": ("cluster", ""), "trio": ("trio", ""), "double": ("pair", ""), "hooded": ("wide", ""),
    "mini": ("short", ""), "micro": ("low", ""),
}
ROOTS = {
    "flowered": ("cluster", "crimson_fungus"), "sprouting": ("pair", "warped_roots"),
    "budding_bulb": ("short", "crimson_fungus"), "bloom": ("lush", "crimson_fungus"),
    "bramble": ("cluster", "warped_roots"), "bud": ("single", "crimson_fungus"),
    "bulb": ("pair", "crimson_fungus"), "floret": ("trio", "crimson_fungus"),
    "flowered_bulb": ("tall", "crimson_fungus"), "small_bud": ("short", ""),
    "sprouting_bulb": ("pair", "nether_sprouts"), "wilted_bud": ("low", ""), "wilted_bulb": ("wide", ""),
    "flowering": ("single", "warped_fungus"), "half_grown": ("short", ""), "lily": ("wide", "warped_fungus"),
    "mangled": ("pair", "crimson_roots"), "overgrown": ("lush", ""), "stem": ("narrow", ""),
    "wiggly": ("pair", ""), "young": ("low", ""),
}
SPROUTS = {
    "corny": ("trio", "warped_roots"), "corrupted": ("pair", "crimson_roots"), "high": ("tall", ""),
    "bolby": ("short", "warped_fungus"), "bushy": ("lush", ""), "creeping": ("low", ""),
    "crusted": ("pair", "warped_roots"), "fired": ("single", "crimson_roots"), "flimsy": ("narrow", ""),
    "grizly": ("cluster", "crimson_roots"), "large": ("tall", ""), "weeds": ("cluster", ""),
    "seeded": ("pair", "crimson_fungus"), "shroomy": ("single", "warped_fungus"),
    "tall_shroomy": ("tall", "warped_fungus"), "tubed": ("trio", ""),
    "warty": ("cluster", "warped_fungus"), "wide": ("wide", ""),
}


def _tuft(x, z, radius, height, slot):
    surfaces = []
    for dx, dz, sides in ((radius, 0, ("north", "south")), (0, radius, ("west", "east"))):
        quad = {"from": [x - dx, 0, z - dz], "to": [x + dx, height, z + dz], "shade": False,
                "rotation": {"origin": [x, 0, z], "axis": "y", "angle": 45, "rescale": True},
                "faces": {f: {"texture": "#" + slot, "uv": [0, 0, 16, 16]} for f in sides}}
        surfaces.append(quad)
    return surfaces


def _plant(material, stem):
    if material in ("brown_mushroom", "red_mushroom", "warped_fungus", "crimson_fungus"):
        options = PLANTS
    elif material in ("warped_roots", "crimson_roots"):
        options = ROOTS
    elif material == "nether_sprouts":
        options = SPROUTS
    else:
        return
    key = stem.replace(material, "").replace("__", "_").strip("_")
    if key not in options:
        return
    pattern, secondary = options[key]
    pieces = []
    textures = dict(primary=material, particle=material)
    plants = TUFTS[pattern]
    for i, plant in enumerate(plants):
        slot = "secondary" if secondary and i == 1 else "primary"
        pieces.extend(_tuft(*plant, slot))
    if secondary:
        textures["secondary"] = secondary
        if len(plants) == 1:
            pieces.extend(_tuft(12, 7, 4, 7, "secondary"))
    model = _model(textures, pieces)
    model["ambientocclusion"] = False
    model["display"] = {"gui": {"rotation": [12, 0, 0], "scale": [.92, .92, .92]}}
    return model


def _shaped(name, data, sprite):
    material, stem = sprite[14:].split("/", 1)
    parent = data.get("parent")
    if parent == "minecraft:block/cross" and name == BLOCK + stem + ".json":
        return _plant(material, stem)
    if material == "pointed_dripstone":
        rock, _, rest = stem.partition("_pointed_dripstone")
        if name.startswith(ITEM) and parent == "minecraft:item/generated" and not rest:
            return _spike(rock, "up", "")
        direction, _, stage = rest.lstrip("_").partition("_")
        if parent == "minecraft:block/pointed_dripstone" and direction in ("up", "down") and stage in SPIKES:
            return _spike(rock, direction, stage)
        return
    if not name.startswith(BLOCK):
        return
    if material in ("lantern", "soul_lantern", "special_lantern", "special_soul_lantern"):
        if name.endswith(("/" + stem + ".json", "/" + stem + "_hanging.json")):
            return _lamp(stem, name.endswith("_hanging.json"), data)
        return
    style = stem.removesuffix("_carving").removesuffix("_lantern").removesuffix("_" + material)
    if parent == "minecraft:block/carpet" and style == "knitted" and material.endswith("_wool"):
        model = _inlay(material, "white_wool", SPOTS["scaled"])
        for element in model["elements"]:
            element["faces"] = {k: v for k, v in element["faces"].items() if k in ("up", "down")}
            element["to"] = [element["to"][0], 1, element["to"][2]]
            if "up" in element["faces"]:
                element["faces"]["up"].pop("cullface")
        model["elements"] = [e for e in model["elements"] if e["faces"]]
        model["elements"].append(_box([0, 0, 0], [16, 1, 16], "base", SIDES))
        return model
    if parent == "minecraft:block/cube_all":
        if stem in ("glowing_lodestone_side", "sea_lodestone_side", "shroomlight_lodestone_side"):
            return _inlay(material, "lodestone", _frame(3))
        return _cube(material, style) or _organic(material, style)
    if parent in ("minecraft:block/cube", "minecraft:block/cube_bottom_top", "minecraft:block/dried_kelp_block"):
        return _fruit(material, stem)
    if parent in ("minecraft:block/cube_column", "minecraft:block/cube_column_horizontal"):
        return _column(material, style, parent.endswith("_horizontal"))


def generate(originals, covered, protected):
    """Only replace known Chipped models when all of their required materials are covered."""
    result = {}
    for name, data in originals.items():
        if not name.startswith(BASE) or name in protected or not isinstance(data, dict):
            continue
        if any(key in data for key in ("loader", "overrides", "render_type")):
            continue
        textures = data.get("textures", {})
        if not isinstance(textures, dict):
            continue
        sprite = next((textures[k] for k in ("side", "all", "cross", "east", "wool", "layer0", "lantern", "0", "1", "2")
                       if k in textures), None)
        if not isinstance(sprite, str) or not sprite.startswith("chipped:block/") or sprite.count("/") != 2:
            continue
        if _png(sprite) in covered or _png(sprite) in protected:
            continue
        changed = _shaped(name, data, sprite)
        if changed and all(_png(t) in covered for t in changed["textures"].values()):
            result[name] = changed
    for path, data in originals.items():
        if path in protected or not path.startswith(ITEM) or data.get("parent") != "minecraft:item/generated":
            continue
        if not isinstance(data.get("textures"), dict) or set(data) != {"parent", "textures"}:
            continue
        icon = data["textures"].get("layer0", "")
        if not isinstance(icon, str):
            continue
        if icon.startswith("chipped:block/"):
            block = path.replace("/models/item/", "/models/block/")
            if block in result and originals[block].get("textures", {}).get("cross") == icon:
                result[path] = {"parent": "chipped:block/" + icon.rsplit("/", 1)[1]}
            continue
        if not icon.startswith("chipped:item/") or not icon.endswith("_lantern"):
            continue
        if _png(icon) in protected or _png(icon) in covered:
            continue
        stem = icon.rsplit("/", 1)[1]
        part = "special_lantern/" + stem if icon.startswith("chipped:item/special_") else stem
        if BLOCK + part + ".json" in result:
            result[path] = {"parent": "chipped:block/" + part}
    return {path: json.dumps(data, separators=(",", ":")).encode("ascii") for path, data in result.items()}
