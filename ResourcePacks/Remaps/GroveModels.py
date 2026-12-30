"""Orchard, apiary and kitchen models. Build from the installed mesh and the resolved block atlas."""

import json
import re


_TREES = "assets/productivetrees/models/"
_HERBS = "assets/herbsandharvest/models/"
_BEES = "assets/productivebees/models/block/"
_BASE = "minecraft:block/"
_SIDES = ("north", "south", "west", "east", "up", "down")


def _path(sprite):
    return "assets/" + sprite.replace(":", "/textures/") + ".png"


def _box(start, end, texture, tint=None):
    face = {"texture": "#" + texture}
    if tint is not None:
        face["tintindex"] = tint
    return {"from": start, "to": end, "faces": {side: face for side in _SIDES}}


def _cross(bottom, top, radius, texture, v0=0, v1=16, tint=None):
    # Two double-sided planes. Mirror the reverse face so that cutout holes align.
    for axis, sides in ((0, ("north", "south")), (2, ("east", "west"))):
        start, end = [8, bottom, 8], [8, top, 8]
        start[axis], end[axis] = 8 - radius, 8 + radius
        faces = {}
        for side, left in zip(sides, (0, 16)):
            faces[side] = {"uv": [left, v0, 16 - left, v1], "texture": "#" + texture}
            if tint is not None:
                faces[side]["tintindex"] = tint
        yield {"from": start, "to": end, "faces": faces, "shade": False,
               "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45}}


def _cutout(textures, elements, **options):
    return {"ambientocclusion": False, "render_type": "minecraft:cutout",
            "textures": textures, "elements": elements, **options}


def _crops(originals, covered, protected):
    # DoubleTallCropBlock.growCrops pairs lower ages 3..7 with upper ages 0..4. The upper model IDs
    # begin at 8. Divide the same image at the same V in both halves, with ripe produce only at age 7.
    for species, relative in (("tomato", "tomato"), ("eggplant", "eggplant"), ("pea", "greenbean"), ("corn", "corn")):
        stem = species + "_crop_stage"
        files = [_HERBS + "block/" + stem + str(i) + ".json" for i in range(3, 13)]
        if any(_path(_HARVEST + stem + str(i)) in protected for i in range(3, 13)):
            continue
        if any(path in protected or originals.get(path) != {
            "parent": _BASE + "cross", "textures": {"cross": "herbsandharvest:block/" + stem + str(i)}
        } for i, path in enumerate(files, 3)):
            continue
        donors = ["croptopia:block/" + relative + "_crop_stage" + str(age) for age in (2, 2, 2, 2, 3)]
        if any(_path(donor) not in covered for donor in donors):
            continue
        for age, (height, donor) in enumerate(zip((4, 6, 8, 13, 16), donors)):
            split = round(16 * height / (16 + height), 5)
            textures = {"plant": donor, "particle": donor}
            radius = 7.5 + age * 0.6
            yield files[age], _cutout(textures, list(_cross(0, 16, radius, "plant", split, 16)))
            yield files[age + 5], _cutout(textures, list(_cross(0, height, radius, "plant", 0, split)))


def _saplings(originals, covered, protected):
    # Productive Trees uses tint slots 0 for leaves, 1 for bark and 2 for fruit. Reuse those slots
    # on separate pieces. A stock sapling PNG would paint all three parts with a single tint.
    pot = _TREES + "block/tinted_flower_pot_cross.json"
    for path, original in originals.items():
        if not path.startswith(_TREES) or path in protected:
            continue
        match = re.fullmatch(r"(block|item)/sapling/base_(fruiting_|potted_sapling_)?([a-z_]+)\.json",
                             path[len(_TREES):])
        if not match or set(original) != {"parent", "textures"}:
            continue
        group, mode, wood = match.groups()
        fruit = mode == "fruiting_"
        potted = mode == "potted_sapling_"
        item = group == "item"
        expected = ("layer0", "layer1", "layer2") if item else ("plant" if potted else "cross", "stem", "fruit")
        sprites = ["productivetrees:block/sapling/" + wood + "_" + role for role in ("top", "stem", "fruit")]
        if original["textures"] != dict(zip(expected, sprites[:3 if fruit else 2])):
            continue
        if any(_path(sprite) in covered for sprite in original["textures"].values()):
            continue
        foliage = {"bush": "azalea", "cherry": "oak"}.get(wood, wood)
        leaf = _BASE + foliage + "_leaves"
        bark = _BASE + "stripped_birch_log"
        textures = {"leaves": leaf, "stem": bark, "particle": leaf}
        if fruit:
            textures["fruit"] = _BASE + "white_concrete"
        if not all(_path(value) in covered for value in textures.values()):
            continue
        elements = []
        if potted:
            parent = originals.get(pot, {})
            if pot in protected or len(parent.get("elements", [])) != 9:
                continue
            if not all(_path(_BASE + material) in covered for material in ("dirt", "flower_pot")):
                continue
            elements.extend(parent["elements"][:5])
            textures.update(parent.get("textures", {}))
        bottom = 4 if potted else 0
        height = (16 - bottom) / 16
        radius = {"spruce": 4.4, "acacia": 7.8, "bush": 7.8, "dark_oak": 7.5}.get(wood, 6.1) * height
        crown = bottom + height * {"bush": 3, "acacia": 10, "spruce": 5}.get(wood, 7)
        top = bottom + height * (12 if wood == "bush" else 15)
        elements.append(_box([7.25, bottom, 7.25], [8.75, top - 1, 8.75], "stem", 1))
        elements.extend(_cross(crown, top - 1.5, radius, "leaves", tint=0))
        elements.extend(_cross(top - 1.5, top, radius * 0.62, "leaves", tint=0))
        if fruit:
            for dx, dz in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                x, z = 8 + dx * radius / 3, 8 + dz * radius / 3
                y = crown + (0.25 if dx == dz else 1.75)
                elements.append(_box([x - 0.8, y - 1, z - 0.8], [x + 0.8, y + 1, z + 0.8], "fruit", 2))
        options = {"parent": _BASE + "block", "gui_light": "front"} if item else {}
        yield path, _cutout(textures, elements, **options)


_FRUITS = {
    "banana": "banana", "red_banana": "red_banana", "plantain": "plantain",
    "baobab": "baobab_fruit", "breadfruit": "breadfruit", "cempedak": "cempedak",
    "coconut": "coconut", "copoazu": "copoazu", "jackfruit": "jackfruit", "pandanus": "hala_fruit",
}


def _fruit(originals, covered, protected):
    # Keep the fruit block's eight stages separate from the parent leaf block. Keep small clusters under
    # a leaf canopy until ripe. Keep Planet Peach's custom orbiting rings intact.
    for family, crop in _FRUITS.items():
        prefix = _TREES + "block/fruit/" + family + "/fruit_"
        files = [prefix + str(i) + ".json" for i in range(8)]
        if any(path in protected or not originals.get(path, {}).get("elements") for path in files):
            continue
        originals_used = [sprite for path in files for sprite in originals[path].get("textures", {}).values()
                          if isinstance(sprite, str) and not sprite.startswith("#")]
        if not originals_used or any(not sprite.startswith("productivetrees:block/fruit/" + family + "/")
                                     or _path(sprite) in covered for sprite in originals_used):
            continue
        stem = _BASE + "bamboo_block"
        blossom = _BASE + ("pink_tulip" if family in ("banana", "plantain", "red_banana") else "white_tulip")
        mature = "productivetrees:item/fruit/" + crop
        if any(_path(sprite) not in covered for sprite in (stem, blossom, mature)):
            continue
        for age, path in enumerate(files):
            radius = (1.0, 2.0, 2.3, 2.9, 3.5, 4.2, 4.9, 6.25)[age]
            end = 11 if family != "coconut" else 13
            textures = {"stem": stem, "particle": stem}
            elements = [_box([7.5, end - 2, 7.5], [8.5, 16, 8.5], "stem")]
            textures["cluster"] = blossom if age < 2 else mature
            textures["particle"] = textures["cluster"]
            elements.extend(_cross(end - radius * 1.65, end + 1.5, radius, "cluster",
                                   16 if age < 2 else 0, 0 if age < 2 else 16))
            if 2 <= age < 7 and _path(_BASE + "azalea_leaves") in covered:
                textures["husk"] = _BASE + "azalea_leaves"
                elements.append(_box([5, end, 5], [11, end + 1, 11], "husk"))
            yield path, _cutout(textures, elements)


def _hive_face(side, material, tint, trim, start, stop):
    # In-plane bands preserve the secondary tint without laying two opaque surfaces on top of one another.
    axis = {"north": 2, "south": 2, "west": 0, "east": 0, "up": 1, "down": 1}[side]
    a, b = [0, 0, 0], [16, 16, 16]
    a[axis] = b[axis] = 0 if side in ("north", "west", "down") else 16
    a[trim], b[trim] = start, stop
    face = {"cullface": side, "texture": "#" + material}
    if tint is not None:
        face["tintindex"] = tint
    return {"from": a, "to": b, "faces": {side: face}}


def _hives(originals, covered, protected):
    # Productive Bees overlays honey on a tinted wooden entrance. BDcraft supplies a complete
    # honey-filled entrance, so give it the north face in every honey variant. Keep side tints.
    filled = _BASE + "beehive_front_honey"
    trim = _BASE + "stripped_birch_log"
    if _path(filled) not in covered or _path(trim) not in covered:
        return
    for path, model in originals.items():
        if not path.startswith(_BEES) or path in protected:
            continue
        match = re.fullmatch(r"(tinted_hive|tinted_expansion_box)/([a-z_]+)/(small|up|down|left|right|back)"
                             r"(_honey)?\.json", path[len(_BEES):])
        if not match or set(model) != {"parent", "textures"}:
            continue
        kind, wood, form, suffix = match.groups()
        suffix = suffix or ""
        prefix = f"productivebees:block/{kind}/"
        base = prefix + "base" + suffix
        small = prefix + wood + "/small" + suffix
        template = _BEES + kind + "/base" + suffix + ".json"
        small_path = _BEES + kind + "/" + wood + "/small" + suffix + ".json"
        if model["parent"] != (base if form == "small" else small) or small_path in protected:
            continue
        if template not in originals or template in protected or originals.get(small_path, {}).get("parent") != base:
            continue
        if not all(isinstance(obj.get("textures"), dict) for obj in (originals[small_path], model)):
            continue
        slots = originals[small_path]["textures"] | model["textures"]
        if not all(isinstance(value, str) for value in slots.values()):
            continue
        overlays = [key for key in slots if key.endswith("_overlay")]
        if not suffix and not overlays:
            continue
        if any(_path(slots[key]) in covered for key in overlays + (["honey"] if suffix and "honey" in slots else [])):
            continue
        keys = ("front", "back", "east", "west", "top", "bottom")
        if any(key not in slots or _path(slots[key]) not in covered for key in keys):
            continue
        textures = {key: slots[key] for key in keys}
        textures["particle"] = "#back"
        if suffix:
            textures["front"] = filled
        if overlays:
            textures["trim"] = trim
        elements = []
        for side, key in zip(_SIDES, keys):
            tint = 1 if suffix and key == "front" else 0
            if key + "_overlay" not in overlays:
                elements.append(_hive_face(side, key, tint, 2 if side in ("up", "down") else 1, 0, 16))
                continue
            axis = 2 if side in ("up", "down") else 1
            overlay_tint = 1 if kind == "tinted_hive" else None
            elements.extend([_hive_face(side, "trim", overlay_tint, axis, 0, 1.5),
                             _hive_face(side, key, tint, axis, 1.5, 14.5),
                             _hive_face(side, "trim", overlay_tint, axis, 14.5, 16)])
        parent = originals[template].get("parent")
        if parent == base.rsplit("_honey", 1)[0]:
            parent = originals.get(_BEES + kind + "/base.json", {}).get("parent")
        if parent in ("productivebees:block/advanced_beehive_template", "productivebees:block/expansion_box_template"):
            yield path, {"parent": parent, "render_type": "cutout_mipped", "textures": textures, "elements": elements}


# The mod's pies, trays and plated meals use many individually sliced cuboids. Assign each
# part its own ingredient surface. Sample the middle of food blocks to keep crate rims,
# pie crusts and packed edge details off the diced pieces. Preserve the original bite shapes.
_FARM = "farmersdelight:block/"
_SUGAR = "supplementaries:block/pancake_"
_HARVEST = "herbsandharvest:block/"
_KITCHEN = {
    "cauldron/pan_bottom": _FARM + "cooking_pot_bottom",
    "service/plain_plate_bottom": _BASE + "quartz_block_bottom",
    "service/plain_plate": _BASE + "quartz_block_top",
    "service/plate_design": _BASE + "blue_glazed_terracotta",
    "service/holiday_plate": _BASE + "red_glazed_terracotta",
    "jars/jars": _BASE + "white_stained_glass",
    "cheese/caravane_scoop": _FARM + "sweet_berry_cheesecake_inner",
    "dessert/cake/vanilla_icing": _BASE + "snow",
    "dessert/cake/cream_cheese_icing": _FARM + "sweet_berry_cheesecake_inner",
    "dessert/cake/fruit": _FARM + "tomato_crate_top",
    "dessert/cake/black_forest": "createaddition:block/chocolate_cake/inner",
    "dessert/cake/carrot": _HARVEST + "dessert/cake/carrot_side",
    "dessert/cake/rose": _BASE + "pink_concrete_powder",
    "dessert/cake/strawberry": _SUGAR + "top_jam",
    "dessert/cake/strawberry_piping": _HARVEST + "dessert/cake/pink_drip_top",
    "dessert/cake/yellow": _HARVEST + "dessert/cake/yellow_side",
    "dessert/cinnamon_roll": _SUGAR + "top_syrup",
    "dessert/pie/apple": _FARM + "apple_pie_inner",
    "dessert/pie/blueberry": "ars_nouveau:block/sourceberry_sack_top",
    "dessert/pie/blueberry_cheesecake": _FARM + "sweet_berry_cheesecake_top",
    "dessert/pie/cheesecake": _FARM + "sweet_berry_cheesecake_inner",
    "dessert/pie/cherry": _SUGAR + "top_jam",
    "dessert/pie/chocolate": _FARM + "chocolate_pie_inner",
    "dessert/pie/cinn_sauce": _SUGAR + "top_syrup",
    "dessert/pie/lattice": _FARM + "pie_bottom",
    "dessert/pie/lemon": _SUGAR + "top_honey",
    "dessert/pie/lime": _BASE + "lime_concrete_powder",
    "dessert/pie/meringue": _BASE + "snow",
    "dessert/pie/peach": _FARM + "apple_pie_inner",
    "dessert/pie/pear": _FARM + "apple_pie_top",
    "dessert/pie/pineapple": _HARVEST + "dessert/cake/pineapple_top",
    "dessert/pie/raspberry": _SUGAR + "side_jam",
    "dessert/pie/raspberry_cheesecake": _FARM + "sweet_berry_cheesecake_inner",
    "dessert/pudding/pudding_icing": _BASE + "snow",
    "dessert/wrapper": _BASE + "white_wool",
    "dessert/pudding/holly_leaves": _BASE + "azalea_leaves",
    "dinner/caprese": _FARM + "tomato_crate_top",
    "dinner/pizza": _FARM + "shepherds_pie_top",
    "dinner/broccoli": _BASE + "green_concrete_powder",
    "dinner/carrot": _FARM + "carrot_crate_top",
    "dinner/ceasar": _FARM + "cabbage_crate_top",
    "dinner/chicken_breast": _FARM + "roast_chicken_body",
    "dinner/eggplant": _BASE + "purple_terracotta",
    "dinner/eggplant_side": _BASE + "purple_terracotta",
    "dinner/eggplant_top": _FARM + "tomato_crate_top",
    "dinner/green_bean": _BASE + "lime_terracotta",
    "dinner/hollandaise": _SUGAR + "top_honey",
    "dinner/lasagna": _FARM + "shepherds_pie_inner",
    "dinner/lasagna_side": _FARM + "shepherds_pie_inner",
    "dinner/lasagna_top": _FARM + "shepherds_pie_top",
    "dinner/lemon": _BASE + "yellow_concrete_powder",
    "dinner/mashed_potatoes": _FARM + "shepherds_pie_top",
    "dinner/meatloaf": _FARM + "honey_glazed_ham_body",
    "dinner/meatloaf_slice": _FARM + "honey_glazed_ham_body",
    "dinner/pot_roast_cut": _FARM + "honey_glazed_ham_body",
    "dinner/stuffing": _FARM + "shepherds_pie_inner",
    "dinner/veg_medley": _FARM + "carrot_crate_top",
    "dinner/wellington": _FARM + "shepherds_pie_side",
    "dinner/wellington_end": _FARM + "shepherds_pie_inner",
    "dinner/wellington_side": _FARM + "shepherds_pie_side",
    "dinner/yogurt": _BASE + "snow",
    "tray/pepperoni": _FARM + "honey_glazed_ham_body",
    "tray/salami": _FARM + "honey_glazed_ham_body",
}

# Broth and visible pieces on top. Keep the original number of servings and liquid height.
_SOUPS = {
    "beef_stew": ("brown", "honey_glazed_ham_body", "potato_crate_top"),
    "broccoli_cheddar": ("yellow", "cabbage_crate_top", "cabbage_crate_top"),
    "chicken_dumplings": ("white", "roast_chicken_body", "onion_crate_top"),
    "chicken_noodle": ("yellow", "roast_chicken_body", "carrot_crate_top"),
    "chicken_rice": ("white", "roast_chicken_body", "carrot_crate_top"),
    "corn_chowder": ("yellow", "potato_crate_top", "onion_crate_top"),
    "pea_ham_soup": ("lime", "honey_glazed_ham_body", "cabbage_crate_top"),
    "potato_soup": ("white", "potato_crate_top", "potato_crate_top"),
    "squash_soup": ("orange", "carrot_crate_top", "onion_crate_top"),
    "tomato_soup": ("red", "tomato_crate_top", "cabbage_crate_top"),
    "vegetable_soup": ("lime", "tomato_crate_top", "carrot_crate_top"),
}
_DRINKS = {"apple": "yellow", "berry": "magenta", "grape": "purple",
           "lemonade": "lime", "punch": "red", "orange": "orange", "water": "light_blue"}


def _garnish(soup, elements, textures, covered):
    _, first, second = _SOUPS[soup]
    height = max(e["to"][1] for e in elements)
    if any(e["from"][::2] != [3, 3] or e["to"][::2] != [13, 13] for e in elements):
        return
    for index, (x, z, part) in enumerate(((5, 5, first), (9, 8, first), (6, 10, second), (10, 4, second))):
        if _path(_FARM + part) in covered:
            key = f"piece_{index}"
            textures[key] = _FARM + part
            elements.append({"from": [x, height + 0.025, z], "to": [x + 1.5, height + 0.025, z + 1],
                             "faces": {"up": {"texture": "#" + key, "uv": [6, 6, 10, 9]}}})


def _food(originals, covered, protected):
    ingredients = dict(_KITCHEN)
    for soup, (base, _, _) in _SOUPS.items():
        ingredients["soup/" + soup] = _BASE + base + "_concrete_powder"
    for juice, shade in _DRINKS.items():
        ingredients["service/juices/" + juice] = _BASE + shade + "_stained_glass"
    ingredients = {_HARVEST + key: value for key, value in ingredients.items()
                   if _path(value) in covered and _path(_HARVEST + key) not in covered
                   and _path(_HARVEST + key) not in protected}
    for path, model in originals.items():
        if not path.startswith(_HERBS + "block/") or path in protected or "loader" in model:
            continue
        source = model.get("textures", {})
        if not model.get("elements") or not isinstance(source, dict):
            continue
        changed = {key: ingredients[value] for key, value in source.items()
                   if isinstance(value, str) and value in ingredients}
        if not changed:
            continue
        textures = source | changed
        parts = []
        for part in model["elements"]:
            name = part.get("name", "")
            faces = {}
            for side, face in part["faces"].items():
                key = face["texture"].lstrip("#")
                original = source.get(key)
                if key in changed:
                    override = None
                    if original == _HARVEST + "dessert/cake/fruit":
                        override = {"leaf": _FARM + "cabbage_crate_top", "carrot": _FARM + "carrot_crate_top"}.get(name)
                    elif original == _HARVEST + "dessert/pudding/holly_leaves" and name == "berry":
                        override = _FARM + "tomato_crate_top"
                    elif original == _HARVEST + "jars/jars" and name == "lid":
                        override = _BASE + "iron_block"
                    if override and _path(override) in covered:
                        textures["grove_" + name] = override
                        face = dict(face, texture="#grove_" + name)
                    if "uv" in face and original != _HARVEST + "service/plate_design":
                        # Preserve the UV handedness and use a central area away from texture borders.
                        face = dict(face, uv=[round(3 + value * 0.625, 4) for value in face["uv"]])
                faces[side] = face
            parts.append(dict(part, faces=faces))
        if path.startswith(_HERBS + "block/pot/"):
            for key in changed:
                if source[key].startswith(_HARVEST + "soup/"):
                    _garnish(source[key].split("/")[-1], parts, textures, covered)
                    break
        if (path.startswith(_HERBS + "block/dinner/pizza/pepperoni_") and "1" in changed and
                _path(_FARM + "honey_glazed_ham_body") in covered):
            _pepperoni(parts, textures)
        # Keep all render options, custom display transforms and the author's credit.
        output = {k: v for k, v in model.items() if k != "groups"}
        output.update(elements=parts, textures=textures)
        yield path, output


def _items(originals, covered, protected):
    for name, parent in [("cheese_cauldron", "cheese_cauldron/cheese_cauldron"),
                         ("pitcher", "pitcher/pitcher_empty"),
                         ("cinnamon_tree_top", "tree/cinnamon_top"),
                         ("cinnamon_tree_bottom", "tree/cinnamon_bottom")]:
        item = _HERBS + "item/" + name + ".json"
        target = "herbsandharvest:item/" + name
        block = _HERBS + "block/" + parent + ".json"
        if item in protected or block in protected or _path(target) in covered:
            continue
        if originals.get(item) != {"parent": "minecraft:item/generated", "textures": {"layer0": target}}:
            continue
        if not originals.get(block, {}).get("elements"):
            continue
        if name == "pitcher":
            if _path(_BASE + "white_stained_glass") not in covered:
                continue
        else:
            materials = originals[block].get("textures", {}).values()
            if not any(_path(v if ":" in v else "minecraft:" + v) in covered
                       for v in materials if isinstance(v, str) and not v.startswith("#")):
                continue
        # The source blocks have no display parent. Use standard in-hand transforms on the new icons.
        yield item, {"parent": _HARVEST + parent,
                     "display": {"gui": {"rotation": [30, 225, 0], "scale": [0.7, 0.7, 0.7]},
                                 "ground": {"scale": [0.25, 0.25, 0.25], "translation": [0, 3, 0]},
                                 "firstperson_righthand": {"rotation": [0, 45, 0], "scale": [0.43, 0.43, 0.43]},
                                 "thirdperson_righthand": {"rotation": [75, 45, 0], "scale": [0.375, 0.375, 0.375]}}}




def _thistle(originals, covered, protected):
    labels = ["thistle_bottom", "thistle_top"]
    donors = ["biomeswevegone:block/tall_allium_" + half for half in ("bottom", "top")]
    if not all(_path(donor) in covered for donor in donors):
        donors = [_BASE + "lilac_" + half for half in ("bottom", "top")]
    if not all(_path(donor) in covered for donor in donors):
        return
    if any(_path(_HARVEST + name) in covered for name in labels):
        return
    for folder in ("block/", "block/cheese/"):
        paths = [_HERBS + folder + name + ".json" for name in labels]
        if all(path not in protected and originals.get(path) == {
            "parent": _BASE + "cross", "textures": {"cross": _HARVEST + name}
        } for path, name in zip(paths, labels)):
            for path, donor in zip(paths, donors):
                yield path, {"parent": _BASE + "cross", "textures": {"cross": donor}}
    path = _HERBS + "item/thistle.json"
    if path not in protected and originals.get(path) == {
        "parent": "minecraft:item/generated", "textures": {"layer0": "herbsandharvest:item/thistle"}
    } and _path("herbsandharvest:item/thistle") not in covered:
        textures = {"lower": donors[0], "upper": donors[1], "particle": donors[1]}
        elements = list(_cross(0, 8, 5, "lower")) + list(_cross(8, 16, 5, "upper"))
        yield path, _cutout(textures, elements, parent=_BASE + "block", gui_light="front")


def _chamber(originals, covered, protected):
    path = _BEES + "cryo_stasis.json"
    model = originals.get(path, {})
    side = "productivebees:block/cryo_stasis/side"
    if path in protected or _path(side) in covered or model.get("textures", {}).get("side") != side:
        return
    if len(model.get("elements", [])) != 9 or model["elements"][0]["from"] != [0, 3, 0]:
        return
    textures = dict(model["textures"], side="productivebees:block/centrifuge/side", ice=_BASE + "packed_ice")
    if not all(_path(sprite) in covered for sprite in textures.values()):
        return
    parts = list(model["elements"])
    # Cold window between machine bands. Keep the original cutaway underneath and the eight feet.
    first = parts[0]
    parts[0] = dict(first, faces={key: first["faces"][key] for key in ("up", "down")})
    for face in _SIDES[:4]:
        parts.extend((_hive_face(face, "side", None, 1, 3, 6),
                      _hive_face(face, "ice", None, 1, 6, 13), _hive_face(face, "side", None, 1, 13, 16)))
    yield path, dict(model, textures=textures, elements=parts)


def _bee_icons(originals, covered, protected):
    # Build the iron bee and mixed bee advancement icons from the corresponding material blocks.
    for name, sprite, bees in (("adv_breed_bee", "iron_bee", [(8, 8, 1, "iron")]),
                               ("adv_breed_all_bees", "all_bees",
                                [(4.5, 4, 0.55, "gold"), (11.5, 4, 0.55, "iron"), (8, 11, 0.64, "copper")])):
        path = "assets/productivebees/models/item/" + name + ".json"
        target = "productivebees:item/" + sprite
        if path in protected or _path(target) in covered or originals.get(path) != {
            "parent": "item/generated", "textures": {"layer0": target}
        }:
            continue
        textures = {"stripe": _BASE + "black_concrete", "wing": _BASE + "snow", "particle": _BASE + "iron_block"}
        parts = []
        for x, y, scale, material in bees:
            textures[material] = _BASE + material + "_block"
            for role, a, b in (
                (material, [-5, -3, -3], [5, 3, 3]),
                ("stripe", [-4, -3.1, -3.1], [-2, 3.1, 3.1]),
                ("stripe", [0, -3.1, -3.1], [1.8, 3.1, 3.1]),
                ("stripe", [3, -1, 2.8], [4.5, 1, 3.2]),
                ("stripe", [3, -1, -3.2], [4.5, 1, -2.8]),
                ("wing", [-3, 3, -5], [-1, 5.5, -1]),
                ("wing", [-3, 3, 1], [-1, 5.5, 5]),
                ("stripe", [-6.5, -1, -0.5], [-5, 0, 0.5]),
            ):
                low = [x + a[0] * scale, y + a[1] * scale, 8 + a[2] * scale]
                high = [x + b[0] * scale, y + b[1] * scale, 8 + b[2] * scale]
                parts.append(_box(low, high, role))
        if all(_path(value) in covered for value in textures.values()):
            yield path, _cutout(textures, parts, parent=_BASE + "block", gui_light="front",
                                display={"gui": {"rotation": [18, -24, 0], "scale": [0.93, 0.93, 0.93]}})


def _pepperoni(parts, textures):
    # Select intact rows of the edible wedge. No topping can survive a removed slice.
    for index, part in enumerate(tuple(parts)):
        top = part.get("faces", {}).get("up", {})
        if top.get("texture") != "#1" or part["to"][1] != 1 or index % 3 != 1:
            continue
        x, _, z = part["from"]
        width, _, depth = (end - begin for begin, end in zip(part["from"], part["to"]))
        if width < 1 or depth < 1:
            continue
        x += (width - 1) * 0.5
        z += (depth - 1) * 0.5
        textures["pepperoni"] = _FARM + "honey_glazed_ham_body"
        parts.append(_box([x, 1, z], [x + 1, 1.12, z + 1], "pepperoni"))


def generate(originals, covered, protected):
    edits = {}
    relevant = {path: model for path, model in originals.items()
                if path.startswith((_TREES, _HERBS, "assets/productivebees/models/")) and isinstance(model, dict)}
    for generator in (_crops, _saplings, _fruit, _hives, _food, _items, _thistle, _chamber, _bee_icons):
        for path, model in generator(relevant, covered, protected):
            if path in edits or path in protected or path not in originals:
                raise ValueError(f"Invalid orchard model edit: {path}")
            edits[path] = json.dumps(model, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    return edits
