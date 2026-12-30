"""Name and material rules for full furniture faces, paving, lamps, textiles and food icons."""

import re


WOODS = "oak dark_oak birch acacia spruce jungle mangrove cherry bamboo warped crimson".split()
DYES = "white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black".split()
EXTRA_DYES = (
    "amber aquamarine bubblegum cherenkov conifer fluorescent honey icy_blue lavender maroon "
    "mint navy peach persimmon rose spring_green ultramarine wine"
).split()


def _block(namespace, name):
    return f"assets/{namespace}/textures/block/{name}.png"


def _item(namespace, name):
    return f"assets/{namespace}/textures/item/{name}.png"


def _cabinetry():
    # Handcrafted 4.0.3 uses full 0..16 UVs on these faces. Exclude the packed UV sheets used by
    # counters, tables, chairs, cushions and trim. Keep shelf openings and multipart fronts intact.
    faces = {
        "cupboard": {"side": "side", "back": "side", "top": "top"},
        "drawer": {"top": "top", "bottom": "top", "back": "side", "side_left": "side", "side_right": "side"},
        "shelf": {"back": "side", "side_left": "side", "side_right": "side"},
    }
    counters = (
        "polished_andesite", "polished_blackstone", "polished_deepslate",
        "polished_diorite", "polished_tuff", "stone_bricks",
    )
    for wood in WOODS:
        for kind, roles in faces.items():
            for role, donor_role in roles.items():
                target = _block("handcrafted", f"{kind}/{wood}/{kind}_{role}")
                if kind == "drawer" and donor_role == "side":
                    source = _block("functionalstorage", f"{wood}_side")
                else:
                    source = _block("farmersdelight", f"{wood}_cabinet_{donor_role}")
                yield target, source, f"{wood} furniture, {kind} {role} panel", "standard"

        # This variant has one full face even for a multi-block run of drawers.
        yield (_block("handcrafted", f"drawer/{wood}/front_4/drawer"),
               _block("functionalstorage", f"{wood}_front_1"), "independent drawer front, same wood", "trial")

        # Storage Delight 26.09.17 leaves the stone top as a separate Minecraft face.
        # Trial only: the accent strip on the side is lost. Keep distinct open and closed doors.
        for counter in counters:
            for role in ("front", "front_open", "side"):
                target = _block("storagedelight", f"{wood}_cabinet_with_{counter}_countertop_{role}")
                source = _block("farmersdelight", f"{wood}_cabinet_{role}")
                yield target, source, f"cabinet {role}, {wood}, separate {counter} upper face", "trial"

        for design, grain in (("shutter", "vertical"), ("louvered_shutter", "crude_horizontal")):
            yield (_block("mcwwindows", f"{wood}_{design}"),
                   _block("chisel", f"{grain}/{wood}_planks"), "shutter wood and grain direction", "trial")

        yield (_block("refurbished_furniture", f"{wood}_particle"),
               _block("minecraft", f"{wood}_planks"), "wood break particles by species", "standard")
        yield (_block("supplementaries", f"way_signs/way_sign_{wood}"),
               _block("minecraft", f"{wood}_planks"), "directional sign board by species", "trial")


def _fabrics_and_lamps(sources):
    for dye in DYES:
        # The base Simply Light variant has no colour suffix. Other variants name their dye.
        label = "" if dye == "white" else dye + "_"
        donor = _block("actuallyadditions", f"lamp_{dye}")
        lit = _block("actuallyadditions", f"lamp_{dye}_on")
        if donor in sources and lit in sources:
            for suffix, source in (("", donor), ("_on", lit)):
                target = _block("simplylight", f"full_block/illuminant_{label}block{suffix}")
                yield target, source, "illuminant full cube by dye and lamp state", "standard"
                target = _block("excessive_utilities", f"colored/{dye}/redstone_lamp{suffix}")
                yield target, source, "redstone lamp by dye and lit state", "standard"

        # Keep the reinforcement visibly framed. Leave the coloured pane edges alone.
        yield (_block("securitycraft", f"reinforced_{dye}_stained_glass"),
               _block("quark", f"{dye}_framed_glass"), "reinforced glass, same dye with frame", "trial")

        # Chisel supplies different brick scales and masonry patterns for every concrete dye.
        for material, motif in (("bricks", "small_bricks"), ("stone_bricks", "solid_bricks"),
                                ("stone", "raw"), ("cobblestone", "chaotic_medium")):
            yield (_block("excessive_utilities", f"colored/{dye}/{material}"),
                   _block("chisel", f"{motif}/{dye}_concrete"), f"dyed {material} as {motif} concrete", "trial")

        yield (_block("supplementaries", f"salt/salt_lamp_{dye}"), lit, "salt lamp by dye, lit face", "trial")
        yield (_block("supplementaries", f"awnings/awning_{dye}"),
               _block("create", f"sail/canvas_{dye}"), "awning cloth by dye, shaped fringe retained", "trial")
        yield (_block("mcwwindows", f"{dye}_curtain"), _block("minecraft", f"{dye}_wool"),
               "closed curtain fabric by dye, pleated edge sprites retained", "trial")
        yield (_block("refurbished_furniture", f"{dye}_particle"),
               _block("minecraft", f"{dye}_concrete"), "painted furniture particles by dye", "trial")

    # These paths belong to optional integrations. A mapped sprite does not prove the mod is active.
    for dye in EXTRA_DYES:
        for kind, role in (("stool", "top"), ("stool", "side"), ("tall_stool", "top")):
            target = _block("dyenamicsandfriends", f"another_furniture/{kind}/{dye}_{role}")
            source = _block("dyenamicsandfriends", f"create/seat/{role}_{dye}")
            yield target, source, f"seat upholstery by Dyenamics colour and {role} face", "trial"
        yield (_item("dyenamicsandfriends", f"sleep_tight/hammocks/{dye}"),
               _item("dyenamicsandfriends", f"comforts/hammock/{dye}"), "hammock icon by dye", "standard")
        yield (_block("dyenamicsandfriends", f"ceramics/porcelain/{dye}"),
               _block("dyenamics", f"{dye}_terracotta"), "porcelain by Dyenamics colour", "trial")


def _paving():
    # Assign a different motif to each paving pattern. No nearest-colour stone substitutions.
    patterns = {
        "basket_weave_paving": "weaver", "clover_paving": "ornate", "crystal_floor": "prism",
        "diamond_paving": "slant", "dumble_paving": "chaotic_small", "flagstone": "chaotic_medium",
        "honeycomb_paving": "jellybean", "running_bond": "small_bricks",
        "square_paving": "tiles_medium", "windmill_weave": "braid",
    }
    for stone in ("andesite", "brick", "cobblestone", "deepslate", "diorite", "granite",
                  "red_sandstone", "sandstone", "stone"):
        material = "bricks" if stone == "brick" else stone
        for pattern, motif in patterns.items():
            target = _block("mcwpaths", f"{stone}_{pattern}")
            source = _block("chisel", f"{motif}/{material}")
            yield target, source, f"paving in {stone}, {pattern} to {motif}", "trial"
    for wood in WOODS:
        yield (_block("mcwpaths", f"{wood}_planks_path"),
               _block("minecraft", f"{wood}_planks"), "boardwalk, same planks", "standard")
    for material in ("dirt", "gravel", "podzol", "red_sand", "sand"):
        top = {"dirt": "dirt_path_top", "podzol": "podzol_top"}.get(material, material)
        yield _block("mcwpaths", f"{material}_path"), _block("minecraft", top), "same path material", "standard"


def _accessories():
    for path in ("wool/red_wool", "wool/white_wool", "deco/cobblestone", "deco/white_concrete"):
        yield (_block("merrymaking", path), _block("minecraft", path.split("/")[-1]),
               "seasonal decoration, same material", "standard")
    for category in (_item, _block):
        yield (category("mcwlights", "copper_chain"), category("everythingcopper", "copper_chain"),
               "same copper chain", "standard")
    yield (_item("refurbished_furniture", "knife"), _item("croptopia", "knife"), "kitchen knife", "standard")
    yield (_block("mcwwindows", "polished_diorite"), _block("minecraft", "polished_diorite"),
           "same polished stone", "standard")
    yield (_block("supplementaries", "stone_tiles"), _block("chisel", "tiles_medium/stone"),
           "medium stone tiles", "trial")
    yield (_block("supplementaries", "blackstone_tiles"), _block("minecraft", "polished_blackstone_bricks"),
           "blackstone tiles to matching brickwork", "trial")
    for metal, variant in (("iron", "iron"), ("diamond", "diamond"), ("gold", "golden"), ("netherite", "netherite")):
        yield (_item("supplementaries", f"daggers/dagger_{metal}"), _item("farmersdelight", f"{variant}_knife"),
               "short blade, same metal", "trial")


# Translate product names, never infer a whole dish from just the final ingredient.
FOOD_ALIASES = {
    "green_bean_seeds": "greenbean_seed", "cheese_toastie": "grilled_cheese", "cherries": "cherry",
    "chicken_rice": "chicken_and_rice",
    "corn_kernels": "corn_seed", "egg_fried": "fried_egg", "eggplant_cooked": "grilled_eggplant",
    "fresh_basil": "basil", "garlic_bulb": "garlic", "ginger_root": "ginger", "grapes": "grape",
    "lemon_meringue_pie": "lemon_meringue", "mayo": "mayonaise", "oatmeal_raisin_cookie": "oatmeal_raisin_cookies",
    "pancake": "pancakes", "peanut_butter_cookie": "peanut_butter_cookies", "peanuts": "peanut",
    "peanut_butter_jelly": "peanut_butter_and_jam", "raw_tuna": "tuna", "salmon_fillet": "salmon_slice",
    "soy_seeds": "soybean_seed", "spaghetti": "spaghetti_dinner", "sweet_berry_jam": "sweet_berry_jelly",
    "glow_berry_jam": "glow_berry_jelly", "glow_berry_jam_toast": "glow_berry_jelly_toast",
    "sweet_berry_jam_toast": "sweet_berry_jelly_toast", "turmeric_root": "turmeric",
}
FOOD_MODS = {
    "herbsandharvest", "sushigocrafting", "merrymaking", "farmersdelight", "refurbished_furniture",
}
FOOD_ITEMS = {
    "supplementaries": {"pancake", "salt", "flax", "flax_seeds"},
    "twilightforest": {"blueberry", "raspberry", "blackberry", "cooked_venison",
                       "beef_jerky", "chicken_jerky", "mutton_jerky", "pork_jerky", "rabbit_jerky"},
    "rootsclassic": {"elderberry", "fruit_salad"}, "livingthings": {"banana", "crab"},
    "crittersandcompanions": {"acorn", "clam"}, "createaddition": {"chocolate_cake"},
}
FOOD_DONORS = (
    "farmersdelight", "croptopia", "pamhc2crops", "pamhc2trees", "pamhc2foodcore", "pamhc2foodextended",
)


def _item_options(leaf):
    yield leaf
    if leaf.endswith("_seeds"):
        yield leaf[:-1]
    if leaf in FOOD_ALIASES:
        yield FOOD_ALIASES[leaf]


def _food_icons(targets, sources):
    for target in sorted(targets):
        match = re.fullmatch(r"assets/([a-z0-9_]+)/textures/item/([a-z0-9_/]+)\.png", target)
        if not match:
            continue
        namespace, path = match.groups()
        if namespace not in FOOD_MODS and path not in FOOD_ITEMS.get(namespace, ()):
            continue
        if "/" in path and (namespace != "sushigocrafting" or not path.startswith(("plant/", "ingredient/"))):
            continue
        leaf = path.split("/")[-1]
        if leaf.endswith(("sapling", "_top", "_pan", "_pot")) or leaf in {"knife", "pan", "cup", "book"}:
            continue
        for name in _item_options(leaf):
            compact = name.replace("_", "")
            choices = []
            if name in ("cooked_mutton", "cooked_porkchop"):
                choices.append(_item("minecraft", name))
            if name == "wheat_flour":
                choices.append(_item("create", name))
            for donor in FOOD_DONORS:
                if donor.startswith("pamhc2"):
                    choices.append(_item(donor, compact + "item"))
                else:
                    choices.extend((_item(donor, name), _item(donor, compact)))
            choices.append(f"assets/harvestcraft/textures/items/{compact}Item.png")
            source = next((option for option in choices if option in sources and option != target), None)
            if source:
                tier = "standard" if name == leaf or leaf == name + "s" else "trial"
                yield target, source, f"food icon, {leaf} to {name}", tier
                break


def _crop_sets(targets, sources):
    # Use only confirmed four-frame growth sequences. A plant with split stems or extra stages
    # must not inherit a four-frame set just because its early stages have the same name.
    for plant, donor in (("basil_herb", "basil"), ("green_bean_crop", "greenbean"), ("oats_crop", "oat"),
                         ("rye_crop", "rye"), ("sweet_potato_crop", "sweetpotato")):
        group = [_block("herbsandharvest", f"{plant}_stage{index}") for index in range(4)]
        if not all(path in targets for path in group):
            continue
        choices = [
            [_block("croptopia", f"{donor}_crop_stage{index}") for index in range(4)],
            [_block("pamhc2crops", f"{donor}_stage_{index}") for index in range(4)],
            [f"assets/harvestcraft/textures/blocks/{donor}crop_{index}.png" for index in range(4)],
        ]
        for sequence in choices:
            if all(path in sources for path in sequence):
                for target, source in zip(group, sequence):
                    yield target, source, "same plant and complete four-stage growth sequence", "trial"
                break


def propose(targets, sources):
    """Propose references only to available asset paths. Input sets are never modified."""
    for group in (_cabinetry(), _fabrics_and_lamps(sources), _paving(),
                  _accessories(), _food_icons(targets, sources), _crop_sets(targets, sources)):
        for target, source, rule, tier in group:
            if target in targets and source in sources and target != source:
                yield target, source, rule, tier
