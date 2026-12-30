"""Optional approximations for industrial blocks and components. Never change textures or generate image data."""

import re


_DYES = ("white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black")
_DYES = set(_DYES.split())
# The shipping-container donor only has standard dyes. Keep the nearest hue on each of the four faces.
_ALT = {
    "amber": "yellow", "aqua": "light_blue", "beige": "white", "coral": "pink", "forest": "green",
    "ginger": "orange", "indigo": "purple", "maroon": "red", "mint": "lime", "navy": "blue",
    "olive": "green", "rose": "magenta", "slate": "gray", "tan": "brown", "teal": "cyan", "verdant": "lime",
}
_DYE_NAMES = _DYES.union(_ALT)
# The closest available shade of the corresponding metalwork in Create Deco.
_PLATE = {
    "aluminum": "zinc", "andesite": "andesite", "brass": "brass", "bronze": "copper",
    "cast_iron": "industrial_iron", "constantan": "brass", "copper": "copper", "electrum": "gold",
    "gold": "gold", "industrial": "industrial_iron", "invar": "iron", "iron": "iron", "lead": "netherite",
    "netherite": "netherite", "nickel": "brass", "platinum": "zinc", "silver": "iron", "steel": "industrial_iron",
    "tarnished_gold": "brass", "tin": "zinc", "tungsten": "netherite", "uranium": "andesite",
    "wrought_iron": "iron", "zinc": "zinc",
}
_GLAZE = {
    "aluminum": "white", "andesite": "gray", "brass": "yellow", "bronze": "brown", "cast_iron": "black",
    "constantan": "orange", "copper": "orange", "electrum": "yellow", "gold": "yellow", "industrial": "gray",
    "invar": "light_gray", "iron": "white", "lead": "purple", "netherite": "black", "nickel": "yellow",
    "platinum": "light_blue", "silver": "white", "steel": "gray", "tarnished_gold": "brown", "tin": "light_gray",
    "tungsten": "black", "uranium": "green", "wrought_iron": "light_gray", "zinc": "cyan",
}
_STONE = {
    "amethyst": "amethyst_block", "basalt": "polished_basalt", "blackstone": "polished_blackstone",
    "dolomite": "calcite", "gabbro": "polished_andesite", "netherrack": "nether_bricks",
    "packed_mud": "packed_mud", "stone": "stone", "weathered_limestone": "end_stone",
}
_HUE_STONE = {
    "amethyst": "purple_concrete", "basalt": "deepslate", "blackstone": "blackstone", "dolomite": "diorite",
    "gabbro": "andesite", "netherrack": "nether_brick", "packed_mud": "bricks", "stone": "stone",
    "weathered_limestone": "end_stone",
}
_PATTERNS = {
    "cut_basketweave": "weaver", "cut_bond": "solid_bricks", "cut_herring": "zag", "cut_indented": "dent",
    "cut_brick": "soft_bricks", "cut_cap": "pillar", "cut": "cut", "cut_layered": "layer", "cut_pillar": "pillar",
    "cut_polished": "prism", "cut_slab": "large_tile", "cut_small_brick": "small_bricks",
}


def _sprite(namespace, path):
    return f"assets/{namespace}/textures/{path}.png"


def _rail(color, face):
    return _sprite("railways", "block/palettes/" + _ALT.get(color, color) + "/" + face)


def _plate(metal, kind):
    return _sprite("createdeco", f"block/palettes/{kind}/{_PLATE[metal]}_{kind}")


def _design(name):
    """The Design n' Decor 2.2b container uses Create's item_vault parent and all 12 size/face slots."""
    container = re.fullmatch(r"containers/(normal|vault)/([a-z_]+)_(top|bottom|side|front)_(small|medium|large)", name)
    if container and container[2] in _DYE_NAMES:
        kind, color, face, size = container.groups()
        dye = _ALT.get(color, color)
        part = f"vault_{face}_{size}"
        # Keep the neutral mechanical end of a vault distinct from a cargo container.
        if kind == "vault" and face == "front":
            yield _sprite("create", "block/vault/" + part)
        yield _sprite("createdeco", f"block/palettes/shipping_containers/{dye}/{part}")
        return
    if name.startswith("container_"):
        yield _sprite("create", "block/vault/vault_" + name[10:])
        return
    belt = re.fullmatch(r"belt/([a-z]+)_(diagonal_scroll|scroll)", name)
    if belt and belt[1] in _ALT:
        yield _sprite("create", "block/belt/" + _ALT[belt[1]] + "_" + belt[2])
        return
    group, _, leaf = name.rpartition("/")
    palette = "palettes/stone_types/"
    if group.startswith(palette):
        for stone, base in _HUE_STONE.items():
            if leaf.startswith(stone + "_"):
                pattern = leaf[len(stone) + 1:]
                if pattern not in _PATTERNS:
                    continue
                suffix = "_top" if pattern == "cut_cap" else ""
                yield _sprite("chisel", f"block/{_PATTERNS[pattern]}/{base}{suffix}")
                if stone == "blackstone":
                    yield _sprite("chisel", f"block/{_PATTERNS[pattern]}/black_concrete{suffix}")
                variant = {"dolomite": "calcite", "gabbro": "andesite", "weathered_limestone": "limestone",
                           "basalt": "deepslate", "netherrack": "crimsite", "packed_mud": "granite"}.get(stone)
                if variant:
                    yield _sprite("create", f"block/{group}/{variant}_{pattern}")
        return
    if group.startswith("palettes/wood_types/"):
        wood = group.split("/")[-1]
        species = {"rose": "cherry", "rubber": "jungle", "spirit": "warped", "smoked": "dark_oak"}.get(wood)
        if species:
            mapped = leaf.replace(wood, species).replace("warped_log", "warped_stem")
            yield _sprite("minecraft", "block/" + mapped)
        return
    if group == "palettes" and "ornate_iron_glass" in leaf:
        yield _sprite("create", "block/palettes/" + leaf.replace("glass", "window"))
        return
    if group.startswith("crushing_wheels/") or group == "millstones":
        stone = group.split("/")[-1] if group.startswith("crushing_wheels/") else leaf
        # These parts are actual extruded models. Their exposed stone faces can carry a tiled material.
        form = "polished" if leaf == "insert" else "cut"
        pattern = "_cut_polished" if form == "polished" else "_cut"
        yield _sprite("create", f"block/palettes/stone_types/{form}/{stone}{pattern}")
        yield _sprite("minecraft", "block/" + _STONE.get(stone, stone))
        yield _sprite("minecraft", "block/" + _STONE.get(stone, stone) + "_side")
        return
    if group == "beam" and leaf.startswith("beam"):
        face = "riveted_pillar_top" if leaf.endswith(("up", "down")) else "riveted_pillar_side"
        yield _rail("gray", face)
    if group == "catwalks":
        metal, _, end = leaf.partition("_catwalk")
        if metal in _PLATE:
            if end == "_side":
                yield _plate(metal, "sheet_metal")
            yield _sprite("createdeco", f"block/palettes/catwalks/{_PLATE[metal]}_catwalk")
        return
    if group == "lamps":
        metal = leaf.removesuffix("_lit")
        if metal in _GLAZE:
            color = {"light_blue": "blue", "brown": "orange", "gray": "black", "cyan": "blue",
                     "purple": "violet", "light_gray": "white"}.get(_GLAZE[metal], _GLAZE[metal])
            suffix = "_on" if leaf.endswith("_lit") else ""
            yield _sprite("quark", f"block/{color}_crystal_lamp{suffix}")
            yield _sprite("minecraft", "block/redstone_lamp" + suffix)
        return
    if group in ("sheet_metals", "text_plates", "bolts", "boilers"):
        metal = re.sub(r"_(top|small|medium|large)$", "", leaf)
        if metal in _PLATE:
            if group == "boilers":
                # DnDecor boilers have projecting parts. Use a casing finish, never a flat generator control panel.
                finish = {"small": "boiler_side", "medium": "wrapped_boiler_side",
                          "large": "iron_wrapped_boiler_side"}.get(leaf.split("_")[-1])
                if finish:
                    yield _rail(_GLAZE[metal], finish)
            if group != "bolts":
                yield _sprite("immersiveengineering", "block/metal/sheetmetal_" + metal)
            yield _plate(metal, "plate_metal" if group == "bolts" or leaf.endswith("_top") else "sheet_metal")
            return
    color = leaf.removesuffix("_top")
    if color in _DYE_NAMES:
        dye = _ALT.get(color, color)
        if group == "small_deepslate_tiles":
            yield _sprite("chisel", f"block/tiles_small/{dye}_concrete")
        if group == "sheet_metals":
            if leaf.endswith("_top"):
                yield _rail(color, "riveted")
            yield _sprite("immersiveengineering", "block/metal/sheetmetal_" + dye)
        if group == "large_girders":
            yield _rail(color, "riveted_pillar_top" if leaf.endswith("_top") else "riveted_pillar_side")
        if group in ("girders/girder", "girders/girder_pole", "girders/girder_pole_side"):
            yield _rail(color, "riveted" if group.endswith("girder") else "riveted_pillar_side")
        # DnDecor's gear teeth, fan blades and wheel spokes are model elements rather than transparent silhouettes.
        face = {
            "stone_metal": "annexed_riveted", "dark_metal": "riveted", "dark_metal_cogwheel": "slashed",
            "large_dark_metal_cogwheel": "slashed", "industrial_cogwheel": "iron_wrapped_slashed",
            "large_industrial_cogwheel": "iron_wrapped_slashed", "flywheels": "wrapped_slashed",
            "fan_blades": "sheeting", "text_plates": "sheeting",
        }.get(group)
        if face:
            yield _rail(color, face)
        return
    if "/" not in name:
        if leaf.endswith("_floor"):
            metal = leaf[:-6]
            if metal in _PLATE:
                yield _plate(metal, "plate_metal")
        alias = {
            "breaker_switch": "analog_lever", "stepped_lever": "analog_lever", "diagonal_metal_support": "girder",
            "diagonal_metal_support_top": "girder_pole", "belt": "belt",
            "dark_metal_block_slab": "dark_metal_block", "dark_metal_block_stairs": "dark_metal_block",
            "dark_metal_cogwheel": "cogwheel", "industrial_cogwheel": "cogwheel",
            "large_dark_metal_cogwheel": "large_cogwheel", "large_industrial_cogwheel": "large_cogwheel",
            "flywheels": "flywheel", "industrial_plating_block": "industrial_iron_block_top",
            "industrial_plating_block_side": "industrial_iron_block", "large_girder": "girder",
            "large_girder_top": "girder_pole", "metal_support": "bracket_metal", "metal_support_side": "girder",
            "metal_support_top": "girder_pole", "diagonal_girder": "girder",
        }.get(name)
        if alias:
            yield _sprite("create", "block/" + alias)
        material = {
            "small_deepslate_tiles": "tiles_small/deepslate", "dark_metal_bricks": "brick/iron_block",
            "dark_metal_brick_stairs": "brick/iron_block", "dark_metal_plating": "plates/iron_block",
            "stone_metal": "panel/andesite", "zinc_bricks": "solid_bricks/light_gray_concrete",
            "zinc_checker_tiles": "tiles_medium/light_gray_concrete",
        }.get(name)
        if material:
            yield _sprite("chisel", "block/" + material)
        if name in ("lamp", "lamp_lit"):
            yield _sprite("minecraft", "block/redstone_lamp" + ("_on" if name.endswith("_lit") else ""))


def _railcraft(folder, name):
    if folder == "item":
        track = re.fullmatch(
            r"(abandoned|electric|high_speed_electric|high_speed|iron|reinforced|strap_iron)_([a-z_]+_track)", name)
        if track:
            # Reuse Railcraft's icon for the same function. Rail materials still differ in tooltips and in world.
            yield _sprite("railcraft", "item/" + track[2] + "_kit")
        return
    match = re.fullmatch(r"([a-z_]+)_(iron|steel)_tank_(.+)", name)
    if match and match[1] in _DYES:
        color, metal, face = match.groups()
        if face.startswith("wall_"):
            if metal == "iron":
                yield _rail(color, "tank_side" if face == "wall_side" else "smokebox_tank_top")
            else:
                yield _rail(color, "annexed_riveted" if face == "wall_side" else "riveted_pillar_top")
        elif face == "valve_top":
            yield _rail(color, "riveted" if metal == "iron" else "slashed")
        elif face in {"gauge_side_bottom", "gauge_side_center", "gauge_side_top", "gauge_top", "valve_front"}:
            # Keep windows, valve and level cutouts exactly aligned with the corresponding neutral donor.
            yield _sprite("railcraft", f"block/white_{metal}_tank_{face}")
        return
    if name.endswith("_post") and name[:-5] in _DYES:
        yield _rail(name[:-5], "riveted_pillar_side")
    glass = re.fullmatch(r"([a-z_]+)_strengthened_glass_(side_bottom|side_center|side_top|top)", name)
    if glass and glass[1] in _DYES:
        yield _sprite("quark", "block/" + glass[1] + "_framed_glass")
        yield _sprite("minecraft", f"block/{glass[1]}_stained_glass")


def _immersive(folder, name):
    if folder == "block":
        # New IE splits the former single face into eight random selections.
        material = re.fullmatch(r"stone_decoration/([a-z_]+)/\1(?:_top|_wall)?[0-7]", name)
        if material:
            finish = {
                "clinker_brick": "blastbrick", "concrete": "concrete", "concrete_brick": "concrete_brick",
                "concrete_tile": "concrete_tile", "hempcrete": "hempcrete", "hempcrete_brick": "hempcrete_brick",
                "slag_brick": "cokebrick", "slag_gravel": "slag_gravel",
            }.get(material[1])
            if finish:
                yield _sprite("immersiveengineering", "block/stone_decoration/" + finish)
                if finish == "concrete":
                    yield _sprite("immersiveengineering", "blocks/stoneDecoration_concrete")
                if finish == "concrete_tile":
                    yield _sprite("immersiveengineering", "blocks/stoneDecoration_concreteTile")
            if material[1] == "grit_sand":
                yield _sprite("minecraft", "block/sand")
        if name.startswith("stone_decoration/clinker_brick/clinker_brick_sill"):
            yield _sprite("immersiveengineering", "block/stone_decoration/blastbrick")
        if name == "stone_decoration/concrete_leaded_wall_top":
            yield _sprite("immersiveengineering", "block/stone_decoration/concrete_leaded")
    if folder == "item":
        if name in {"material_component_electronic", "material_component_electronic_adv"}:
            yield _sprite("ic2", "items/itemPartCircuit" + ("Adv" if name.endswith("_adv") else ""))
        if name == "material_stick_netherite":
            yield _sprite("alltheores", "item/netherite_rod")


def _bits(name):
    if name.startswith("chair/chair_"):
        yield _sprite("create", "block/seat/side_" + name[12:])
    if name.startswith("palettes/stone_types/tiles"):
        material = name.rsplit("/", 1)[-1].split("_cut_")[0]
        motif = "small_brick" if name.endswith("_flipped") else "brick"
        yield _sprite("create", f"block/palettes/stone_types/{motif}/{material}_cut_{motif}")
    match = re.fullmatch(r"dyed_[a-z_]+/([a-z0-9_]+?)_(" + "|".join(sorted(_DYES)) + ")", name)
    if match:
        part, color = match.groups()
        # Never send a single-face donor to a connected texture grid.
        if part in {"fluid_tank_window", "fluid_tank_window_single", "glass_fluid_pipe", "boiler_gauge",
                    "valve_closed", "valve_open"}:
            yield _sprite("create", "block/" + part)
        shade = {
            "pipes": "riveted_pillar_side", "pump": "copper_wrapped_slashed", "engine": "wrapped_boiler_side",
            "smart_pipe_1": "iron_wrapped_slashed", "smart_pipe_2": "riveted", "fluid_valve": "annexed_slashed",
        }.get(part)
        if shade:
            yield _rail(color, shade)
        return
    headlight = re.fullmatch(r"headlight/headlight_(off|on)_([a-z_]+)", name)
    if headlight:
        power = "_on" if headlight[1] == "on" else ""
        yield _sprite("quark", f"block/{headlight[2]}_crystal_lamp{power}")
    if name.startswith("weathered_"):
        yield _sprite("create", "block/" + name.removeprefix("weathered_"))
    if name in ("brass_lamp", "brass_lamp_on", "lightbulb", "lightbulb_on"):
        yield _sprite("minecraft", "block/redstone_lamp" + ("_on" if name.endswith("_on") else ""))
    if name == "chain":
        yield _sprite("minecraft", "block/chain")
    key = {
        "bracket_plate_weathered_metal": "bracket_plate_metal", "bracket_weathered_metal": "bracket_metal",
        "chain_belt": "belt", "chain_cogwheel": "cogwheel", "chain_pulley": "rope_pulley",
        "chain_pulley_coil": "rope_pulley_coil", "chain_pulley_coil_scroll": "rope_pulley_coil_scroll",
        "chain_pulley_magnet": "pulley_magnet", "chain_pulley_rope": "pulley_rope", "chain_scroll": "belt_scroll",
        "chain_rope": "pulley_rope", "gigantic_cog": "large_cogwheel", "large_chain_cogwheel": "large_cogwheel",
        "large_dark_cogwheel": "large_cogwheel", "industrial_iron_gearbox": "gearbox",
        "industrial_iron_encased_cogwheel_side": "andesite_encased_cogwheel_side",
        "weathered_iron_encased_cogwheel_side": "andesite_encased_cogwheel_side", "weathered_iron_gearbox": "gearbox",
        "industrial_grating": "scaffold/andesite_scaffold", "industrial_truss": "girder",
    }.get(name)
    if key:
        yield _sprite("create", "block/" + key)


_CREATE_ADDONS = {
    "aeronautics", "aeroworks", "bits_n_bobs", "coasterfins", "coastersengineered", "create_enchantment_industry",
    "create_high_seas", "create_submarine", "createpropulsion", "createthrusters", "numismatics", "simulated",
    "simulatedcoasters", "create_aquatic_ambitions", "creategeoresonance", "createdeliveryrequired", "sable",
}
_CREATE_PARTS = {
    "throttle_lever": "analog_lever", "large_stone_gear": "large_cogwheel", "flywheel_bearing": "bearing_side",
    "girder_attachment": "girder_pole_side", "weathered_girder_attachment": "girder_pole_side",
    "gear": "cogwheel", "iron_gearbox": "gearbox", "transmission": "gearbox", "gearbox": "gearbox",
    "merging_glue": "super_glue", "auger": "drill", "fan_blades": "fan_blades", "strand": "super_glue",
    "winch": "rope_pulley", "winch_coil": "rope_pulley_coil", "winch_coil_scroll": "rope_pulley_coil_scroll",
    "winch_steel_coil": "hose_pulley_coil", "winch_steel_coil_scroll": "hose_pulley_coil_scroll",
    "anchor_shaft_casing_side": "andesite_casing", "track_anchorpoint_girder": "girder",
    "plunger_wheel": "roller_wheel", "omniwheel": "bogey/wheel", "mecanum_wheel": "roller_wheel",
    "bearing_base_side": "bearing_side", "bearing_base_top": "bearing_top", "bearing_base_bottom": "bearing_bottom",
    "propeller_bearing": "windmill_bearing_top", "propeller_bearing_side": "windmill_bearing_side",
    "gyroscopic_propeller_bearing": "mechanical_bearing_top",
    "gyroscopic_propeller_bearing_side": "mechanical_bearing_side", "rope_particle": "pulley_rope",
    "brass_casing_xshort": "brass_casing", "brass_casing_short": "brass_casing",
    "creative_casing_short": "creative_casing", "industrial_iron_short": "industrial_iron_block",
    "framed_glass_small": "palettes/framed_glass", "andesite_cut_polished": "palettes/stone_types/polished/"
    "andesite_cut_polished", "launched_rope": "pulley_rope", "flywheel": "flywheel", "fan_side": "fan_side",
    "fluid_container_window": "fluid_tank_window_single", "indicator_empty": "indicator/0",
    "anchor_top": "andesite_casing", "anchor_side": "railway_casing_side", "anchor_bottom": "railway_casing",
}
_CREATE_ITEMS = {
    "physics_goggles": "goggles", "aviators_goggles": "goggles", "pressure_goggles": "goggles",
    "pressure_goggles_model": "goggles_model", "shipping_manifest": "shopping_list", "shipping_schedule": "schedule",
    "incomplete_gyroscopic_mechanism": "incomplete_precision_mechanism", "gyroscopic_mechanism": "precision_mechanism",
    "contraption_diagram": "schematic", "honey_glue": "super_glue", "auto_glue": "super_glue",
    "oxidized_creative_blaze_cake": "creative_blaze_cake",
}


def _create(namespace, folder, name):
    leaf = name.rsplit("/", 1)[-1]
    if folder == "item":
        if leaf in _CREATE_ITEMS:
            yield _sprite("create", "item/" + _CREATE_ITEMS[leaf])
        if namespace == "numismatics":
            card = re.fullmatch(r"card/([a-z_]+)_card", name)
            if card and card[1] in _DYES:
                yield _sprite("ae2", "item/memory_card_" + card[1])
            coins = {"spur": "zinc", "bevel": "copper", "sprocket": "iron", "cog": "brass",
                     "crown": "gold", "sun": "netherite"}
            if name.startswith("coin/") and not name.startswith("coin/outline/") and leaf in coins:
                yield _sprite("createdeco", f"item/{coins[leaf]}_coin")
        if name == "cookie_dough":
            yield _sprite("create", "item/dough")
        return
    if namespace == "bits_n_bobs":
        yield from _bits(name)
    if namespace == "simulated":
        if name.startswith("handle/") and leaf.endswith("_handle"):
            yield _sprite("create", "block/valve_handle/valve_handle_" + leaf[:-7])
        if name.startswith("nameplate/") and leaf.endswith("_nameplate"):
            yield _sprite("createdeco", "block/palettes/placard/" + leaf[:-10] + "_placard")
        if name.startswith(("portable_engine/", "custom_break_particles/portable_engine/")) and leaf in _DYES:
            yield _rail(leaf, "copper_wrapped_boiler_side")
    if namespace == "create_submarine":
        if leaf in {"light_redstone", "light_redstone_off", "iron_lamp"}:
            yield _sprite("createdeco", "block/palettes/cage_lamp/" + leaf)
        if leaf.startswith("float_"):
            yield _rail(leaf[6:], "tank_side")
    if namespace == "aeronautics":
        if leaf.startswith("envelope_"):
            yield _sprite("create", "block/sail/canvas_" + leaf[9:])
        if leaf.startswith("gearbox_"):
            yield _rail(leaf[8:].replace("light_green", "lime"), "riveted")
    if namespace == "aeroworks" and leaf in _DYES | {"copper"}:
        yield _sprite("create", "block/valve_handle/valve_handle_" + leaf)
    if namespace == "numismatics":
        if leaf.endswith("_drum"):
            yield _sprite("create", "block/flap_display_inside")
        if leaf.endswith("_drum_endcap"):
            yield _sprite("create", "block/flap_display_side")
    if leaf in _CREATE_PARTS:
        yield _sprite("create", "block/" + _CREATE_PARTS[leaf])
    if leaf in {"chain", "iron_chain"}:
        yield _sprite("minecraft", "block/chain")
    if len(leaf) > 8 and leaf not in {"base_plate", "frame_side", "frame_top", "indicator"}:
        yield _sprite("create", "block/" + leaf)


# A matching component shape always takes priority. Material synonyms below are a visual compromise only.
_ALLOYS = {
    "cadmium": "nickel", "annealed_copper": "copper",
    "antimony": "tin", "battery_alloy": "lead", "bauxite": "copper",
    "beryllium": "silver", "blastproof_alloy": "netherite", "chromium": "iron", "cupronickel": "constantan",
    "fire_clay": "clay", "kanthal": "bronze", "lignite_coal": "coal", "manganese": "osmium",
    "monazite": "cinnabar", "neodymium": "lead", "nuclear_alloy": "invar", "silicon": "osmium",
    "sodium": "tin", "soldering_alloy": "silver", "stainless_steel": "steel", "superconductor": "enderium",
    "titanium": "platinum", "tungsten": "netherite", "yttrium": "silver", "biosteel": "steel",
    "duratium": "enderium", "energite": "lumium", "adamant": "signalum", "prometheum": "platinum",
    "compressed_iron": "iron", "uranium_235": "uranium", "uranium_238": "uranium", "plutonium": "uranium",
}
_COMPONENTS = (
    "aluminum brass bronze charcoal coal constantan copper diamond electrum emerald enderium gold invar iridium iron "
    "lapis lead lumium manganese netherite nickel obsidian osmium platinum quartz redstone ruby salt sapphire silver "
    "steel sulfur tin uranium zinc"
).split()
_FORM = re.compile(
    r"([a-z0-9_]+?)_(curved_plate|large_plate|tiny_dust|crushed_dust|double_ingot|hot_ingot|fine_wire|ingot|nugget|"
    r"plate|wire|gear|crystal|rod|rod_magnetic|dust|clump|sheet|shard|gem|rotary_blade|drill_head|drill|ring|bolt)")
_METAL_MODS = {
    "modern_industrialization", "extended_industrialization", "oritech", "pneumaticcraft", "immersiveengineering",
    "xycraft_machines", "xycraft_world", "titanium", "mekmm", "mekanism", "enderio", "railcraft", "justdirethings",
    "excessive_utilities", "thermal", "thermal_extra", "alltheores", "adfinders", "adlods", "createaddition",
}


def _material(namespace, name):
    if namespace == "titanium":
        name = name.replace("/", "_")
    if name.startswith("small_"):
        name = name[6:].replace("_dust", "_tiny_dust")
    match = _FORM.fullmatch(name)
    if not match:
        return
    material, form = match.groups()
    if material not in _ALLOYS and material not in _COMPONENTS:
        return
    metal = _ALLOYS.get(material, material)
    label = {"lapis": "Lapi", "uranium": "Uran"}.get(metal, metal.title())
    if form == "tiny_dust":
        yield _sprite("ic2", f"items/resources/itemDust{label}Small")
        yield _sprite("alltheores", f"item/{metal}_shard")
        yield _sprite("mekanism", f"item/shard_{metal}")
        return
    if form == "crushed_dust":
        yield _sprite("ic2", f"items/resources/itemCrushed{label}Ore")
        yield _sprite("create", "item/crushed_raw_" + metal)
        yield _sprite("alltheores", f"item/dirty_{metal}_dust")
        yield _sprite("mekanism", f"item/dirty_dust_{metal}")
        return
    if form in ("curved_plate", "large_plate"):
        key = "Casing" if form == "curved_plate" else "DensePlate"
        yield _sprite("ic2", f"items/resources/item{key}{label}")
        index = "1" if form == "curved_plate" else "3"
        yield _sprite("thermal", f"item/{metal}_plate_{index}")
        yield _sprite("tfc", f"items/metal/{'sheet' if form == 'curved_plate' else 'double_sheet'}/{metal}")
        return
    if form == "double_ingot":
        yield _sprite("tfc", f"items/metal/double_ingot/{metal}")
        yield _sprite("ic2", f"items/resources/itemDensePlate{label}")
        yield _sprite("thermal", f"item/{metal}_plate_2")
        return
    if form == "fine_wire":
        yield _sprite("immersiveengineering", "item/wirecoil_" + metal)
        return
    if form == "wire":
        yield _sprite("createaddition", "item/" + metal + "_wire")
        yield _sprite("ic2", "items/item" + label + "Cable")
        yield _sprite("immersiveengineering", "item/wirecoil_" + metal)
        return
    if form in {"drill_head", "drill"}:
        if form == "drill_head":
            yield _sprite("immersiveengineering", "item/drillhead_" + metal)
            yield _sprite("immersiveengineering", "item/drill_head_" + metal)
        else:
            tool = {"iron": "Drill", "gold": "DDrill", "platinum": "IridiumDrill"}.get(metal)
            if tool:
                yield _sprite("ic2", "items/itemTool" + tool)
        return
    if form == "rod_magnetic":
        yield _sprite("thermal_extra", f"item/{metal}_rod")
        return
    if form == "ring":
        yield _sprite("aether", f"item/accessories/{metal}_ring")
        return
    if form == "bolt":
        yield _sprite("tfc", f"items/metal/rivet/{metal}")
        return
    if form == "gem":
        form = "crystal"
    if form == "hot_ingot":
        return
    for mod in ("alltheores", "thermal", "thermal_extra", "railcraft", "minecraft", "create", "silentgems"):
        yield _sprite(mod, f"item/{metal}_{form}")
    if form == "plate":
        yield _sprite("thermal", f"item/{metal}_plate_0")
    yield _sprite("mekanism", f"item/{form}_{metal}")
    yield _sprite("immersiveengineering", f"item/metal_{form}_{metal}")
    yield _sprite("ic2", f"items/resources/item{form.title()}{label}")


_MACHINE_ITEMS = {
    "advanced_motor": "createaddition:item/electric_motor", "motor": "ic2:items/resources/itemPartEleMotor",
    "advanced_pump": "thermal:item/flux_pump_charged", "pump": "thermal:item/flux_pump",
    "analog_circuit": "mekanism:item/basic_control_circuit",
    "digital_circuit": "mekanism:item/advanced_control_circuit",
    "quantum_circuit": "mekanism:item/ultimate_control_circuit",
    "processing_unit": "mekanism:item/elite_control_circuit",
    "analog_circuit_board": "ae2:item/printed_logic_processor", "digital_circuit_board": "ae2:item/printed_silicon",
    "electronic_circuit_board": "ae2:item/printed_calculation_processor",
    "processing_unit_board": "ae2:item/printed_engineering_processor",
    "arithmetic_logic_unit": "ae2:item/logic_processor", "memory_management_unit": "ae2:item/calculation_processor",
    "random_access_memory": "ae2:item/engineering_processor", "quantum_circuit_board": "ic2:items/itemPartCircuitAdv",
    "chainsaw": "ic2:items/itemToolChainsaw", "electric_chainsaw": "ic2:items/itemToolChainsaw",
    "steam_chainsaw": "thermal:item/flux_saw", "diesel_chainsaw": "ic2:items/itemToolChainsaw",
    "diesel_mining_drill": "ic2:items/itemToolDrill", "steam_mining_drill": "thermal:item/flux_drill_charged",
    "hand_drill": "ic2:items/itemToolDrill", "electric_mining_drill": "ic2:items/itemToolDDrill",
    "ultimate_laser_drill": "ic2:items/itemToolIridiumDrill", "jetpack": "ic2:items/itemArmorJetpackElectric",
    "exo_jetpack": "ic2:items/itemArmorJetpack", "diesel_jetpack": "ic2:items/itemArmorJetpack",
    "gravichestplate": "ic2:items/itemArmorEnergypack", "quantum_sword": "ic2:items/itemNanoSaber.activeAlternate",
    "nano_saber": "ic2:items/itemNanoSaber.off", "nano_quantum_saber": "ic2:items/itemNanoSaber.activeAlternate",
    "basic_battery": "ic2:items/itemBatRE.4", "advanced_battery": "ic2:items/itemAdvBat.4",
    "redstone_battery": "ic2:items/itemBatRE.4", "silicon_battery": "ic2:items/itemAdvBat.4",
    "sodium_battery": "ic2:items/itemBatCrystal.4", "plutonium_battery": "ic2:items/itemBatLamaCrystal.4",
    "uranium_235_ingot": "ic2:items/itemUran235", "uranium_238_ingot": "ic2:items/itemUran238",
    "uranium_235_nugget": "ic2:items/itemUran235small", "uranium_238_nugget": "ic2:items/itemUran238Small",
    "plutonium_ingot": "ic2:items/itemPlutonium", "plutonium_nugget": "ic2:items/itemPlutoniumSmall",
    "uranium_pellet": "ic2:items/itemUranPellet", "plutonium_pellet": "ic2:items/itemPlutonium",
    "inductor": "thermal:item/rf_coil", "magnetic_coil": "ic2:items/resources/itemPartCoil",
    "insulated_wire": "ic2:items/itemIronCableI", "carbon_fibre_strands": "ic2:items/itemPartCarbonFibre",
    "reinforced_carbon_sheet": "ic2:items/itemPartCarbonPlate", "canned_food": "ic2:items/itemTinCanFilled",
    "tin_can": "ic2:items/itemTinCan", "diode": "thermal:item/laser_diode", "mulch": "forestry:items/mulch",
    "robot_arm": "create:item/brass_hand", "small_heat_exchanger": "ic2:items/reactorHeatSwitch",
    "large_heat_exchanger": "ic2:items/reactorHeatSwitchCore", "wood_pulp": "mekanism:item/sawdust",
    "silicon": "ae2:item/silicon", "raw_silicon": "enderio:items/item_material_silicon",
    "silicon_wafer": "ae2:item/printed_silicon", "silicon_ingot": "ae2:item/silicon",
    "monocrystalline_silicon": "ae2:item/silicon", "silicon_plate": "ae2:item/printed_silicon",
    "silicon_dust": "ic2:items/resources/itemDustsilicondioxide", "salt_dust": "mekanism:item/salt",
    "fire_clay_brick": "minecraft:item/brick", "wrench": "ic2:items/itemToolWrench",
    "banana": "croptopia:item/banana", "plastic_sheet": "industrialforegoing:item/plastic",
    "polymer_resin": "thermal:item/rosin", "fluxite": "ae2:item/fluix_crystal", "biomass": "mekanism:item/bio_fuel",
    "solid_biofuel": "ic2:items/itemFuelPlantCmpr",
    "redstone_gear": "thermal:item/signalum_gear",
    "raw_aluminum": "alltheores:item/raw_aluminum",
    "advanced_computing_engine": "ae2:item/engineering_processor",
    "ingot_iron_compressed": "ic2:items/resources/itemPlateIron", "wheat_flour": "create:item/wheat_flour",
    "tag_filter": "create:item/attribute_filter", "classify_filter": "create:item/filter",
    "solar_cell": "mekanismgenerators:item/solar_panel", "sourdough_bread": "minecraft:item/bread",
    "sourdough": "create:item/dough", "config_modifier": "ae2:item/memory_card",
}
_BUCKETS = {
    "diesel": "thermal_extra:diesel", "boosted_diesel": "thermal:refined_fuel", "crude_oil": "thermal:crude_oil",
    "heavy_fuel": "thermal:heavy_oil", "light_fuel": "thermal:light_oil", "fuel": "thermal:refined_fuel",
    "synthetic_oil": "thermal:tree_oil", "shale_oil": "thermal:crude_oil", "biodiesel": "industrialforegoing:biofuel",
    "molten_redstone": "thermal:redstone", "polyethylene": "thermal_extra:polyolefin", "rubber": "thermal:latex",
    "manure": "industrialforegoing:sewage", "composted_manure": "industrialforegoing:sludge",
    "sugar_solution": "thermal:syrup", "blazing_essence": "thermal:glowstone", "honey": "create:honey",
    "resin": "thermal:resin", "naphtha": "thermal:light_oil", "oil": "thermal:crude_oil",
    "diesel_fuel": "thermal_extra:diesel", "mineral_slurry": "industrialforegoing:sludge",
    "steam_cracked_light_fuel": "thermal:light_oil", "steam_cracked_heavy_fuel": "thermal:heavy_oil",
    "steam_cracked_naphtha": "thermal:refined_fuel", "sulfuric_crude_oil": "thermal:crude_oil",
    "sulfuric_light_fuel": "thermal:light_oil", "sulfuric_heavy_fuel": "thermal:heavy_oil",
    "sulfuric_naphtha": "thermal:refined_fuel", "synthetic_rubber": "thermal:latex", "lubricant": "thermal:tree_oil",
    "raw_biodiesel": "industrialforegoing:biofuel", "raw_synthetic_oil": "thermal:tree_oil",
    "acrylic_glue": "thermal:resin", "nylon": "thermal_extra:polyolefin",
    "polyvinyl_chloride": "thermal_extra:polyolefin",
    "styrene_butadiene_rubber": "thermal:latex", "sulfuric_acid": "mekanism:sulfuric_acid",
    "distilled_water": "minecraft:water",
}


def _known(path):
    namespace, member = path.split(":", 1)
    return _sprite(namespace, member)


def _machined_item(namespace, name):
    if name in _MACHINE_ITEMS:
        yield _known(_MACHINE_ITEMS[name])
    if name.endswith("_bucket"):
        fluid = name.removeprefix("still_").removesuffix("_bucket")
        if fluid in _BUCKETS:
            source, liquid = _BUCKETS[fluid].split(":")
            yield _sprite(source, f"item/{liquid}_bucket")
        for source in ("thermal_extra", "thermal", "industrialforegoing", "create", "minecraft", "mekanism"):
            yield _sprite(source, f"item/{fluid}_bucket")
            yield _sprite(source, "items/" + "".join(part.title() for part in fluid.split("_")) + "Bucket")
    armor = re.fullmatch(r"(nano|nano_quantum|exo|compressed_iron)_(helmet|chestplate|leggings|boots)", name)
    if armor:
        kind, slot = armor.groups()
        if kind == "compressed_iron":
            yield _sprite("minecraft", "item/iron_" + slot)
        else:
            tier = "Nano" if kind == "nano" else "Quantum"
            piece = "Legs" if slot == "leggings" else slot.title()
            yield _sprite("ic2", f"items/itemArmor{tier}{piece}")
    fuel = re.fullmatch(r"(?:le|he)_(mox|uranium)_fuel_rod(_double|_quad|_depleted)?", name)
    if fuel:
        kind = "MOX" if fuel[1] == "mox" else "Uranium"
        variant = {"_double": "Dual", "_quad": "Quad", "_depleted": "Simpledepleted"}.get(fuel[2], "Simple")
        yield _sprite("ic2", f"items/reactor{kind}{variant}")
    yield from _material(namespace, name)


# Match individual faces. Use a separate factory skin for each process and leave unknown animation states alone.
_FACTORIES = {
    "centrifuging": "elite/enriching", "crystallizing": "ultimate/enriching", "dissolving": "elite/injecting",
    "lathing": "advanced/sawing", "liquifying": "elite/smelting", "oxidizing": "advanced/infusing",
    "painting": "advanced/injecting", "pigment_extracting": "basic/crushing", "planting": "basic/sawing",
    "pressing": "basic/compressing", "pressurised_reacting": "ultimate/infusing", "recycling": "advanced/crushing",
    "replicating": "ultimate/combining", "rolling_mill": "advanced/compressing", "stamping": "elite/compressing",
    "washing": "basic/purifying",
}
_MACHINES = {
    "cnc_lathe": "precision_sawmill", "cnc_rolling_mill": "crusher", "cnc_stamper": "combiner",
    "planting_station": "purification_chamber", "presser": "osmium_compressor", "recycler": "enrichment_chamber",
    "replicator": "formulaic_assemblicator",
}
_MECHANICAL = {
    "scrap": "ic2:items/itemScrap", "scrap_box": "ic2:items/itemScrapbox", "reflector": "ic2:items/reactorReflector",
    "storage/silver": "alltheores:block/silver_block", "storage/raw_silver": "alltheores:block/raw_silver_block",
    "ambient_gas_collector_side": "mekanism:block/rotary_condensentrator/left",
    "ambient_gas_collector_top": "mekanism:block/rotary_condensentrator/top",
    "empty_crystal": "ae2:item/certus_quartz_crystal",
}


def _mekmm(name):
    if name in _MECHANICAL:
        yield _known(_MECHANICAL[name])
    factory = re.fullmatch(r"factory/([a-z_]+)/\1_factory_([a-z0-9_]+)", name)
    if factory and factory[1] in _FACTORIES:
        machine, face = "factory/" + _FACTORIES[factory[1]], factory[2]
    else:
        process, _, face = name.partition("/")
        if process not in _MACHINES:
            return
        machine = _MACHINES[process]
        face = face.removeprefix(process + "_")
    aliases = {"west": "left", "east": "right", "side2": "right", "top_2": "top", "top2": "top", "front2": "front"}
    face = aliases.get(face, face)
    if face in ("bottom", "front", "back", "left", "right", "top", "side", "side_active", "front_active"):
        yield _sprite("mekanism", f"block/{machine}/{face}")
        if face.startswith("side"):
            yield _sprite("mekanism", f"block/{machine}/" + face.replace("side", "left"))
        if face == "bottom":
            yield _sprite("mekanism", "block/bottom")


_WINDINGS = {
    "aluminum": "hv", "annealed_copper": "lv", "copper": "lv", "cupronickel": "lv", "electrum": "mv",
    "kanthal": "mv", "superconductor": "hv",
}
_CASING = {
    "basic": "white", "advanced": "light_blue", "highly_advanced": "blue", "turbo": "purple",
    "bronze": "brown", "steel": "gray", "clean_stainless_steel": "light_gray", "heatproof": "orange",
    "frostproof": "cyan", "quantum": "magenta", "nuclear": "green", "plasma_handling_iridium": "pink",
    "solid_titanium": "black",
}
_BARRELS = {
    "aluminum": "light_gray", "bronze": "brown", "creative": "purple", "iron": "white", "quantum": "magenta",
    "stainless_steel": "cyan", "steel": "gray", "titanium": "black",
}
_STRUCTURE = {
    "itnt": "ic2:blocks/blockITNT", "nuke": "ic2:blocks/blockNuke", "low_yield_nuke": "ic2:blocks/blockITNT",
    "machine_frame": "thermal:block/machines/machine_frame_inner", "machine_frame_block":
    "thermal:block/machines/machine_frame_side", "machine_particle_texture": "thermal:block/machines/machine_frame_top",
    "machine_plating_block": "railways:block/palettes/light_gray/riveted",
    "iron_plating_block": "createdeco:block/palettes/sheet_metal/iron_sheet_metal",
    "nickel_plating_block": "railways:block/palettes/yellow/sheeting",
    "carbon_plating_block": "railways:block/palettes/black/sheeting", "metal_girder_block": "create:block/girder",
    "metal_beam_block": "create:block/industrial_iron_block", "metal_beam_block_inner": "create:block/andesite_casing",
    "fire_clay_bricks": "minecraft:block/bricks", "bronze_plated_bricks": "chisel:block/encased_bricks/brown_concrete",
    "blastproof_casing": "railways:block/palettes/black/annexed_riveted",
    "nuclear_casing": "railways:block/palettes/green/annexed_riveted",
    "fluxite_block": "ae2:block/fluix_block", "spawner_cage_block": "minecraft:block/spawner",
    "plastic_block_side": "mekanismadditions:block/plastic", "plastic_block_top": "mekanismadditions:block/plastic",
    "quartz_ore": "minecraft:block/nether_quartz_ore",
}


def _machined_block(namespace, name):
    if name in _STRUCTURE:
        yield _known(_STRUCTURE[name])
    winding = re.fullmatch(r"([a-z_]+)_(?:coil|tesla_winding)_(side|top|end)", name)
    if winding and winding[1] in _WINDINGS:
        side = "side" if winding[2] == "side" else "top"
        yield _sprite("immersiveengineering", f"block/metal_decoration/coil_{_WINDINGS[winding[1]]}_{side}")
    case = re.fullmatch(r"([a-z_]+)_machine_(casing|hull)", name)
    if case and case[1] in _CASING:
        yield _rail(_CASING[case[1]], "riveted" if case[2] == "casing" else "slashed")
    drum = re.fullmatch(r"([a-z_]+)_(barrel_side|barrel_top|tank)", name)
    if drum and drum[1] in _BARRELS:
        yield _rail(_BARRELS[drum[1]], drum[2].replace("barrel", "riveted_pillar").replace("tank", "tank_side"))
    core = re.fullmatch(r"machine_core_([1-7])", name)
    if core and namespace == "oritech":
        dye = ("gray", "light_gray", "orange", "yellow", "green", "light_blue", "purple")[int(core[1]) - 1]
        yield _rail(dye, "annexed_riveted")
    if name.startswith("resource_node_"):
        name = name[14:] + "_ore"
    match = re.fullmatch(r"(deepslate_|raw_)?([a-z0-9_]+)_(block|ore)", name)
    if not match:
        return
    prefix, material, kind = match.groups()
    if material not in _ALLOYS and material not in _COMPONENTS:
        return
    for metal in (material, _ALLOYS.get(material, material)):
        base = (prefix or "") + metal
        for mod in ("alltheores", "mekanism", "minecraft", "thermal", "thermal_extra", "railcraft", "create"):
            yield _sprite(mod, "block/" + base + "_" + kind)
        yield _sprite("mekanism", "block/" + kind + "_" + base)


# Legacy Extra Utilities names. These aliases deliberately distinguish off/on, front, top and side faces.
_EXTRA_BLOCKS = {
    "ender_collector/antenna_top_off": "enderCollectorTop2_disabled", "ender_collector/antenna_top_on":
    "enderCollectorTop2", "ender_collector/base_top": "enderCollectorTop1", "ender_collector/bottom":
    "enderCollectorBottom", "ender_collector/side_off": "enderCollectorSide_disabled",
    "ender_collector/side_on": "enderCollectorSide", "ender_quarry/side_finished": "enderQuarry_finished",
    "ender_quarry/side_on": "enderQuarry_active", "ender_quarry/top_on": "enderQuarry_top_active",
    "ender_quarry_upgrade/arm": "quarry_upgrades/quarryUpgradeArm",
    "ender_quarry_upgrade/base": "quarry_upgrades/quarryUpgrade0", "ender_marker": "endMarker",
    "ender_thermic_pump/bottom": "enderThermicPump", "filing_cabinet/advanced_back": "filingcabinet_back_diamond",
    "filing_cabinet/base_back": "filingcabinet_back", "qed/side_on": "enderConstructor_side_enabled",
    "qed/top_on": "enderConstructor_top_enabled", "transfer_node/back": "extractor_base",
    "transfer_node/energy": "extractor_energy", "transfer_node/fluid": "extractor_liquid",
    "transfer_node/item": "extractor_extract", "transfer_node/retrieval/item": "extractor_extract_remote",
    "transfer_node/retrieval/fluid": "extractor_liquid_remote", "transfer_node/retrieval/energy":
    "extractor_energy_hyper", "transfer_pipe/pipe": "pipes", "diamond_etched_computational_matrix": "diamondCore",
    "last_millennium_portal": "dark_portal", "redstone_clock/off": "timer",
}
_EXTRA_ITEMS = {
    "angel_ring/invisible": "angelRing", "creative_builders_wand/base": "creativebuilderswand",
    "advanced_item_filter": "filter2", "heating_coil/base": "heatingElement", "semi_unstable_nugget": "unstablenugget",
    "soul_fragment": "mini-soul", "paintbrush/base": "paintbrush_base", "paintbrush/brush": "paintbrush_brush",
    "unstable_tools/axe_base": "defoliageAxe", "unstable_tools/hoe_base": "temporalHoe",
    "unstable_tools/pickaxe_base": "destructionpickaxe", "unstable_tools/shears_base": "shears",
    "unstable_tools/shovel_base": "erosionShovel", "unstable_tools/sword_base": "ethericsword",
    "upgrade_base": "nodeUpgrade", "speed_upgrade": "nodeUpgradeBreadth", "speed_upgrade_magical": "nodeUpgradeDepth",
    "speed_upgrade_ultimate": "nodeUpgradeCreative", "pipe_wrench": "wrench",
}
_EXTRA_CTM = {
    "block_of_unstable_ingot": "uingot", "ethereal_glass": "etherealglass", "ineffable_glass": "etherealglass1",
    "dark_ineffable_glass": "etherealdarkglass", "reinforced_dark_glass": "obsidiandarkglass",
    "obsidian_glass": "darkglass", "frosted_stone": "icystone", "eminence_stone": "purplestone",
    "edged_stone_bricks": "singlestonebrick", "ender_infused_obsidian": "endsidian", "ender_sand_alloy": "endslab",
    "border_stone": "carved", "stoneburnt": "dark", "carved_glass": "glass1", "edged_glass": "glass2",
    "glass_bricks": "glass3", "golden_edged_glass": "glass4", "heart_glass": "glass5",
    "patterned_glass": "glass6", "square_glass": "glass7", "swirling_glass": "glass8", "thickened_glass": "glass9",
}
_GENERATORS = {
    "culinary": "food", "death": "insanity", "disenchantment": "ender", "ender": "ender", "explosive": "tnt",
    "frosty": "stone", "furnace": "stone", "halitosis": "ender", "heated_redstone": "redflux", "magmatic": "lava",
    "nether_star": "nether", "overclocked": "overclocked", "pink": "pink", "potion": "potion", "slimy": "food",
    "survival": "stone",
}
_COLORED = {
    "coal_block": "raw", "glowstone": "mosaic", "lapis_block": "large_tile", "obsidian": "cracked",
    "planks": "layer", "quartz": "cut", "redstone_block": "prism", "soul_sand": "chaotic_small",
}


def _extra_utilities(folder, name):
    if folder == "item":
        if name in {"advanced_item_filter", "fluid_filter"}:
            yield _sprite("enderio", "items/" + name)
        if name in _EXTRA_ITEMS:
            yield _sprite("extrautils", "items/" + _EXTRA_ITEMS[name])
        if name == "manual":
            yield _sprite("minecraft", "item/book")
        if name in {"compound_bow/base", "compound_bow/pull_0", "compound_bow/pull_1", "compound_bow/pull_2"}:
            state = name.split("/")[1]
            yield _sprite("minecraft", "item/bow" + ("" if state == "base" else "_pulling_" + state[-1]))
        return
    if name in _EXTRA_BLOCKS:
        yield _sprite("extrautils", "blocks/" + _EXTRA_BLOCKS[name])
    base, _, face = name.partition("/")
    if base == "slightly_larger_chest" and face in {"top", "side", "front"}:
        yield _sprite("extrautils", "blocks/fullblockchest_" + face)
    if base in {"machine_base", "machine_block"} and face in {"top", "side", "bottom"}:
        donor = {"machine_base": "machines/machine_frame_", "machine_block": "machines/machine_"}[base]
        yield _sprite("thermal", "block/" + donor + face)
    if base in _EXTRA_CTM and face in {"horizontal", "vertical", "particle", "center"}:
        suffix = "_" + face if face in {"horizontal", "vertical"} else ""
        yield _sprite("extrautils", "blocks/ConnectedTextures/" + _EXTRA_CTM[base] + suffix)
    if "/" not in face:
        return
    variant, _, side = face.partition("/")
    if base == "colored" and variant in _DYES and side in _COLORED:
        yield _sprite("chisel", f"block/{_COLORED[side]}/{variant}_concrete")
    if base == "generator" and variant in _GENERATORS and side in {"front", "side", "bottom", "top"}:
        # Newer variants do not have unique legacy fronts. Keep those native to preserve identity.
        if side != "front":
            yield _sprite("extrautils", "blocks/generator_base")
        elif variant not in {"disenchantment", "frosty", "halitosis", "slimy", "survival"}:
            yield _sprite("extrautils", "blocks/generator_" + _GENERATORS[variant])
    if base == "spike" and side in {"base", "side"}:
        suffix = {"iron": "", "golden": "_gold", "wooden": "_wood", "diamond": "_diamond"}.get(variant)
        if suffix is not None:
            yield _sprite("extrautils", "blocks/spike_" + side + suffix)
    if base == "trash_can" and side in {"bottom", "top", "side"} and variant in {"item", "fluid", "energy"}:
        suffix = {"item": "", "fluid": "1", "energy": "2"}[variant] + ("" if side == "side" else "_" + side)
        yield _sprite("extrautils", "blocks/trashcan" + suffix)
    if base == "drum" and side in {"center", "top"} and variant in {"iron", "reinforced"}:
        suffix = ("side" if side == "center" else "top") + ("2" if variant == "reinforced" else "")
        yield _sprite("extrautils", "blocks/drum_" + suffix)


_AE_BLOCKS = {
    "extended_charger/base": "charger", "extended_inscriber/base": "inscriber", "oversize_interface": "interface",
    "entro_budding_fully": "flawless_budding_quartz", "entro_budding_mostly": "flawed_budding_quartz",
    "entro_budding_half": "chipped_budding_quartz", "entro_budding_hardly": "damaged_budding_quartz",
    "entro_block": "quartz_block", "entro_cluster": "quartz_cluster", "small_entro_bud": "small_quartz_bud",
    "medium_entro_bud": "medium_quartz_bud", "large_entro_bud": "large_quartz_bud", "drive/void_cell":
    "drive/cells/default_cell", "crafting/exp_crafting_unit": "crafting/unit",
    "assembler_matrix/crafter_core": "molecular_assembler", "assembler_matrix/pattern_core": "pattern_provider",
    "assembler_matrix/speed_core": "crafting/accelerator", "assembler_matrix/frame_block_off": "controller",
    "assembler_matrix/frame_block_on": "controller_powered", "assembler_matrix/frame_column_off": "controller_column",
    "assembler_matrix/frame_column_on": "controller_column_powered", "assembler_matrix/wall_block": "sky_stone_block",
}
_AE_ITEMS = {
    "concurrent_processor": "engineering_processor", "concurrent_processor_press": "engineering_processor_press",
    "concurrent_processor_print": "printed_engineering_processor", "config_modifier": "memory_card",
    "entro_crystal": "certus_quartz_crystal", "entro_dust": "certus_quartz_dust", "entro_seed": "certus_quartz_seed",
    "quartz_blend": "fluix_dust", "advanced_blocking_card": "card_inverter", "auto_complete_card": "card_crafting",
    "greater_accel_card": "card_speed", "pattern_refiller_card": "card_capacity", "sticky_card": "card_fuzzy",
    "wireless_exp_encoding_terminal": "wireless_crafting_terminal", "wireless_connector_upgrade": "wireless_booster",
    "artificial_universe_cell_housing": "item_cell_housing", "artificial_universe_component": "cell_component_256k",
    "void_cell": "view_cell", "infinity_cell_cobble": "creative_item_cell",
    "infinity_cell_water": "creative_fluid_cell",
}


def _ae(folder, name):
    if folder == "item":
        if name in _AE_ITEMS:
            yield _sprite("ae2", "item/" + _AE_ITEMS[name])
        return
    if name in _AE_BLOCKS:
        yield _sprite("ae2", "block/" + _AE_BLOCKS[name])
    if name.startswith("wireless_hub/wireless_hub_"):
        yield _sprite("extendedae", "block/wireless_connect_" + name.removeprefix("wireless_hub/wireless_hub_"))
    if name.startswith("extended_drive/ex_drive_"):
        yield _sprite("extendedae", "block/" + name.replace("/ex_drive_", "/drive_"))
    if name.startswith("exp_pattern_provider"):
        yield _sprite("extendedae", "block/ex_" + name[4:])
        yield _sprite("ae2", "block/" + name[4:])
    if name.startswith(("ex_io_port_", "exp_io_port_")):
        yield _sprite("ae2", "block/" + name.split("_", 1)[1])
    if name.startswith("assembler_matrix/glass/face_"):
        yield _sprite("ae2", "block/glass/quartz_glass_" + name[-1])
    if name == "machine_frame":
        yield _sprite("thermal", "block/machines/machine_frame_side")
    # These use AE's crafting face and status-light UVs. Keep the two layers on the same donor tier.
    accelerator = re.fullmatch(r"crafting/exp_crafting_accelerator_([0-9]+k?)(_light)?", name)
    if accelerator:
        tier, state = accelerator[1], accelerator[2] or ""
        if tier in {"1k", "4k", "16k", "64k", "256k"}:
            yield _sprite("ae2", f"block/crafting/{tier}_storage{state}")
        if tier == "2":
            yield _sprite("ae2", "block/crafting/accelerator" + state)


_DISKS = {"extradisks", "extrastorage", "refinedstorage_mekanism_integration", "refinedtypes"}


def _storage(namespace, folder, name):
    if namespace == "refinedstorage":
        casing, _, face = name.partition("/")
        monitors = {"autocrafting_monitor": "autocrafter_manager", "pattern_grid": "security_manager",
                    "storage_monitor": "autocrafter_manager", "grid": "security_manager",
                    "crafting_grid": "autocrafter_manager", "disk_interface": "disk_drive"}
        if casing in monitors and face in {"back", "left", "right", "top"}:
            yield _sprite("refinedstorage", "block/" + monitors[casing] + "/" + face)
            if face == "top":
                yield _sprite("refinedstorage", "block/autocrafter/top")
        if casing == "autocrafting_monitor" and face == "front":
            yield _sprite("refinedstorage", "block/autocrafter_manager/front")
        if name in {"disk_drive/top", "machine_casing/end"}:
            yield _sprite("refinedstorage", "block/autocrafter/top")
        return
    if namespace == "extrastorage":
        yield _sprite("extrastorage", folder + "/" + name.replace("b_fluid", "k_fluid"))
    if name.startswith("disk/"):
        if name in {"disk/chemical_disk", "disk/source_disk", "disk/fluid_disk"}:
            yield _sprite("refinedstorage", "block/disk/fluid_disk")
        if name in {"disk/item_disk", "disk/soul_disk", "disk/energy_disk"}:
            yield _sprite("refinedstorage", "block/disk/disk")
    storage = re.fullmatch(
        r"([0-9]+[kb]|creative|infinite)_(chemical|fluid|source|energy|soul|item)_storage_(block|part|disk)",
        name.rsplit("/", 1)[-1])
    if storage:
        amount, medium, kind = storage.groups()
        label = "fluid_storage" if medium in {"chemical", "fluid", "source"} else "storage"
        directory = f"block/{label}_block/" if kind == "block" else "item/"
        yield _sprite("refinedstorage", f"{directory}{amount}_{label}_{kind}")
        legacy = amount.removesuffix("b") + "k" if amount.endswith("b") else amount
        if folder == "block":
            yield _sprite("extrastorage", f"block/storage/{legacy}_{label}_block")
        else:
            yield _sprite("extradisks", f"item/{legacy}_{label}_{kind}")


_DRACONIC = {
    "tools/wyvern_axe": "wyvern_hatchet", "tools/wyvern_capacitor": "draconiumFluxCapacitor0",
    "tools/draconic_capacitor": "draconiumFluxCapacitor1", "components/wyvern_energy_core": "wyvernCore",
    "components/draconic_energy_core": "draconicCore", "components/chaotic_energy_core": "chaoticCore",
    "components/awakened_draconium_dust": "draconiumBlend", "bound_dislocator": "teleporterMKII",
    "un_bound_dislocator": "teleporterMKI",
}


def _draconic(name):
    if name in _DRACONIC:
        yield _sprite("draconicevolution", "items/" + _DRACONIC[name])
    bow = re.fullmatch(r"tools/(draconic|wyvern)_bow0([1-3])", name)
    if bow:
        yield _sprite("draconicevolution", f"items/{bow[1]}_bow_pulling_{int(bow[2]) - 1}")


_XY = {
    "aluminum_ore_stone": "alltheores:block/aluminum_ore", "aluminum_ore_deepslate":
    "alltheores:block/deepslate_aluminum_ore", "aluminum_ore_kivi": "alltheores:block/deepslate_aluminum_ore",
    "kivi": "minecraft:block/polished_blackstone", "compressed_cobblestone": "chisel:block/raw/cobblestone",
    "basic_machine": "thermal:block/machines/machine_frame_side", "aluminum_sheet":
    "immersiveengineering:item/metal_plate_aluminum", "aluminum_wrench": "ic2:items/itemToolWrench",
    "sulfur": "mekanism:item/dust_sulfur", "foil": "thermal:item/tin_plate_0",
    "incomplete_processor": "ae2:item/printed_calculation_processor", "resin_ball": "thermal:item/rosin",
    "flare_rod": "minecraft:item/blaze_rod", "armor/hover_pack": "ic2:items/itemArmorJetpackElectric",
    "creative_cell": "ae2:item/creative_storage_cell", "durable_cell": "ic2:items/itemAdvBat.4",
    "engineering_table_bottom": "minecraft:block/oak_planks", "engineering_table_side":
    "minecraft:block/crafting_table_side", "engineering_table_top": "minecraft:block/crafting_table_top",
    "buffer_top": "thermal:block/machines/machine_frame_top", "buffer_bottom":
    "thermal:block/machines/machine_frame_bottom", "tablet": "ae2:item/wireless_terminal",
}


def _xycraft(name):
    if name in _XY:
        yield _known(_XY[name])
    color = r"(blue|dark|green|light|red)"
    material = re.fullmatch(r"matte_xychorium_(bricks|bricks_shiny|layers_shiny)_" + color, name)
    if material:
        style = {"bricks": "cracked_bricks", "bricks_shiny": "solid_bricks", "layers_shiny": "layer"}[material[1]]
        hue = {"dark": "black", "light": "white"}.get(material[2], material[2])
        yield _sprite("chisel", f"block/{style}/{hue}_concrete")
    gem = re.fullmatch(r"xychorium_gem_" + color, name)
    if gem:
        gems = {"blue": "sapphire", "red": "ruby", "green": "peridot",
                "dark": "black_diamond", "light": "white_diamond"}
        yield _sprite("silentgems", "item/" + gems[gem[1]])
    finish = re.fullmatch(r"(aluminum|kivi)_(bricks|tiles|pillar|pillar_top)", name)
    if finish:
        base = "light_gray_concrete" if finish[1] == "aluminum" else "blackstone"
        style = {"bricks": "solid_bricks", "tiles": "tiles_medium"}.get(finish[2], "pillar")
        yield _sprite("chisel", f"block/{style}/{base}" + ("_top" if name.endswith("_top") else ""))
    if name.startswith("bucket_"):
        yield from _machined_item("xycraft_machines", name[7:] + "_bucket")


def _titanium(name):
    variant = re.fullmatch(r"(iron|gold)/(casing|grindings|purified|reinforced_plate)", name)
    if variant:
        kind = {"casing": "Casing", "grindings": "Crushed", "purified": "PurifiedCrushed",
                "reinforced_plate": "DensePlate"}[variant[2]]
        suffix = "Ore" if kind.endswith("Crushed") else ""
        yield _sprite("ic2", f"items/resources/item{kind}{variant[1].title()}{suffix}")


# Legacy names for EIO's former conductive and pulsating iron alloys, filters and solar panels.
_ENDER_ITEMS = {
    "basic_fluid_filter": "fluid_filter", "basic_chemical_filter": "filterUpgradeBasic",
    "big_filter": "big_item_filter",
    "existing_filter": "existing_item_filter", "basic_soul_filter": "item_soul_filter_big",
    "dark_bimetal_gear": "item_material_gear_darksteel", "dark_steel_upgrade_blank": "item_dark_steel_upgrade",
    "micro_anvil_upgrade": "item_dark_steel_upgrade_anvil", "mini_anvil_upgrade": "item_dark_steel_upgrade_anvil1",
    "pocket_anvil_upgrade": "item_dark_steel_upgrade_anvil2", "jump_upgrade_3": "item_dark_steel_upgrade_jumpboost3",
    "extraction_speed_upgrade_1": "extract_speed_upgrade",
    "empowered_5_upgrade": "item_dark_steel_upgrade_energyupgrade4",
    "void_vial": "item_soul_vial_empty", "void_vial_filled": "item_soul_vial_full",
}
_ENDER_BLOCKS = {
    "basic_capacitor_bank": "capacitor_bank_simple", "advanced_capacitor_bank": "capacitor_bank",
    "creative_power": "block_capacitor_bank_creative",
    "fluid_tank": "block_tank", "pressurized_fluid_tank": "block_tank_advanced", "crafter_front": "crafter",
    "impulse_hopper_front": "block_impulse_hopper", "painting_machine_front": "block_painter_front_off",
    "conductive_alloy_block": "block_alloy_conductive_iron", "pulsating_alloy_block": "block_alloy_pulsating_iron",
    "copper_alloy_block": "block_alloy_energetic_alloy",
}


def _enderio(folder, name):
    if folder == "item":
        if name in _ENDER_ITEMS:
            yield _sprite("enderio", "items/" + _ENDER_ITEMS[name])
        alloy = re.fullmatch(r"(conductive|pulsating|copper)_alloy_(ingot|nugget|grinding_ball)", name)
        if alloy:
            metal = "energetic_alloy" if alloy[1] == "copper" else alloy[1] + "_iron"
            kind = alloy[2].removeprefix("grinding_")
            yield _sprite("enderio", f"items/item_alloy_{kind}_{metal}")
    else:
        if name in _ENDER_BLOCKS:
            yield _sprite("enderio", "blocks/" + _ENDER_BLOCKS[name])
        panel = re.fullmatch(r"(energetic|pulsating|vibrant)_(side|top)", name)
        if panel:
            grade = {"energetic": "advanced", "pulsating": "simple", "vibrant": "vibrant"}[panel[1]]
            yield _sprite("enderio", f"blocks/solar_panel_{grade}_{panel[2]}")
        if name in {"dark_steel_bars", "end_steel_bars"}:
            yield _sprite("minecraft", "block/iron_bars")
        if name == "soul_chain":
            yield _sprite("minecraft", "block/chain")


_SECURITY = {
    "reinforced_door_lower": "iron_door_bottom", "reinforced_door_upper": "iron_door_top",
    "keypad_barrel_bottom": "barrel_bottom", "keypad_barrel_side": "barrel_side", "keypad_barrel_top": "barrel_top",
    "keypad_barrel_top_open": "barrel_top_open", "keypad_barrel_side_open": "barrel_side",
    "keypad_furnace_side": "furnace_side", "keypad_furnace_bottom": "furnace_top",
    "keypad_furnace_top_inactive": "furnace_top", "motion_activated_light": "redstone_lamp",
    "motion_activated_light_on": "redstone_lamp_on", "electrified_iron_fence_particle": "iron_bars",
    "secret_sign_item": "oak_sign", "block_change_detector": "observer_back",
    "block_change_detector_active": "observer_back_on",
}


def _securitycraft(folder, name):
    if name in _SECURITY:
        yield _sprite("minecraft", folder + "/" + _SECURITY[name])
    if folder == "item":
        sign = re.fullmatch(r"secret_([a-z_]+)_(hanging_sign|sign_item)", name)
        if sign:
            label = sign[2].removesuffix("_item")
            yield _sprite("minecraft", f"item/{sign[1]}_{label}")
        if name.endswith("_security_sea_boat"):
            yield _sprite("minecraft", "item/" + name.replace("_security_sea_boat", "_boat"))
        card = re.fullmatch(r"keycard_lv([1-5])", name)
        if card:
            dye = ("white", "green", "blue", "purple", "red")[int(card[1]) - 1]
            yield _sprite("ae2", "item/memory_card_" + dye)
        if name == "wire_cutters":
            yield _sprite("immersiveengineering", "item/wirecutter")
        if name == "sc_manual":
            yield _sprite("minecraft", "item/book")
    elif name.startswith("reinforced_"):
        yield _sprite("minecraft", "block/" + name[11:])
        if name.endswith("_stained_glass_pane_top"):
            dye = name[11:].removesuffix("_stained_glass_pane_top")
            yield _sprite("minecraft", f"block/{dye}_stained_glass")


_DIRE_MATERIALS = {
    "ferricore": "steel", "blazegold": "refined_glowstone", "celestigem": "osmium", "eclipsealloy": "refined_obsidian",
}
_DIRE_TIME = {
    "time_crystal_block": "amethyst_block", "time_crystal_budding_block": "budding_amethyst",
    "time_crystal_cluster": "amethyst_cluster", "time_crystal_cluster_large": "large_amethyst_bud",
    "time_crystal_cluster_medium": "medium_amethyst_bud", "time_crystal_cluster_small": "small_amethyst_bud",
    "time_crystal_shard": "amethyst_shard",
}
_DIRE_DEVICES = {
    "blockbreaker": "block_breaker", "blockplacer": "block_placer", "fluidcollector": "fluid_collector",
    "fluidplacer": "fluid_placer",
}


def _justdirethings(folder, name):
    if name in _DIRE_TIME:
        yield _sprite("minecraft", folder + "/" + _DIRE_TIME[name])
    if name == "ferricore_wrench":
        yield _sprite("ic2", "items/itemToolWrench")
    if name == "machine_settings_copier":
        yield _sprite("ae2", "item/memory_card")
    if name == "celestigem":
        yield _sprite("silentgems", "item/kyanite")
    if name == "totem_of_death_recall":
        yield _sprite("minecraft", "item/totem_of_undying")
    kind, _, component = name.partition("_")
    if kind in _DIRE_MATERIALS:
        material = _DIRE_MATERIALS[kind]
        if component in {"ingot", "block"}:
            yield _sprite("mekanism", f"{folder}/{component}_{material}")
        if component in {"axe", "pickaxe", "sword", "shovel", "hoe", "helmet", "chestplate", "leggings", "boots",
                         "paxel"}:
            yield _sprite("mekanismtools", f"item/{material}/{component}")
    device = re.fullmatch(r"([a-z]+)t([12])_(side|top|bottom)", name)
    if device and device[1] in _DIRE_DEVICES:
        role, tier, face = device.groups()
        donor = _DIRE_DEVICES[role]
        if tier == "1":
            yield _sprite("actuallyadditions", "block/" + donor + "_" + face)
        else:
            machine = donor.replace("block_breaker", "block_destroyer")
            yield _sprite("industrialforegoing", "block/" + machine + "_" + face)
            yield _sprite("industrialforegoing", "block/base/" + machine + "_" + face)
        if face in {"bottom", "top"}:
            frame = "machine_frame_" if tier == "1" else "machine_"
            yield _sprite("thermal", "block/machines/" + frame + face)
    if device and device[1] in {"generator", "generatorfluid"} and device[3] == "side":
        generator = "stirling" if device[1] == "generator" else "compression"
        yield _sprite("thermal", "block/dynamos/dynamo_" + generator + "_side")


_PNEUMATIC_ITEMS = {
    "raw_salmon_tempura": "minecraft:item/salmon",
    "salmon_tempura": "minecraft:item/cooked_salmon",
    "manual": "minecraft:item/book", "memory_stick": "ae2:item/memory_card", "logistics_core":
    "ae2:item/logic_processor", "module_expansion_card": "ae2:item/card_capacity",
    "drill_bit_iron": "immersiveengineering:item/drillhead_iron",
    "drill_bit_compressed_iron": "immersiveengineering:item/drillhead_steel", "drill_bit": "thermal:item/drill_head",
    "solar_wafer": "mekanismgenerators:item/solar_panel",
}


def _pneumatic(folder, name):
    if folder == "item":
        if name in _PNEUMATIC_ITEMS:
            yield _known(_PNEUMATIC_ITEMS[name])
        if name in {"pneumatic_boots", "pneumatic_leggings", "pneumatic_chestplate", "pneumatic_helmet"}:
            yield _sprite("thermal", "item/" + name.replace("pneumatic_", "diving_"))
        return
    if name == "empty_spawner":
        yield _sprite("minecraft", "block/spawner")
    masonry = re.fullmatch(
        r"(compressed|reinforced)_(brick_pillar|brick_tile|bricks|stone)(_slab_side|_slab_top|_top)?",
        name)
    if masonry:
        motif = {"brick_pillar": "pillar", "brick_tile": "tiles_medium", "bricks": "solid_bricks", "stone": "cut"}
        base = "gray_concrete" if masonry[1] == "compressed" else "light_gray_concrete"
        suffix = "_top" if masonry[2] == "brick_pillar" and masonry[3] == "_top" else ""
        yield _sprite("chisel", f"block/{motif[masonry[2]]}/{base}{suffix}")


_COMPONENT_ITEMS = {
    "advanced_motor": "railcraft:item/charge_motor", "large_advanced_motor": "railcraft:item/charge_motor",
    "large_motor": "ic2:items/resources/itemPartEleMotor", "large_advanced_pump": "thermal:item/flux_pump_charged",
    "large_pump": "thermal:item/flux_pump", "basic_upgrade": "thermal:item/augments/upgrade_augment_1",
    "advanced_upgrade": "thermal:item/augments/upgrade_augment_2", "highly_advanced_upgrade":
    "thermal:item/augments/upgrade_augment_3", "turbo_upgrade": "thermal_extra:item/upgrade_augment",
    "quantum_upgrade": "thermal_extra:item/abyssal_upgrade_augment", "steel_upgrade":
    "ic2:items/upgrade/transformerUpgrade", "overdrive_module": "ic2:items/upgrade/overclockerUpgrade",
    "capacitor": "pneumaticcraft:item/capacitor", "transistor": "pneumaticcraft:item/transistor",
    "carbon_dust": "mekanism:item/dust_coal", "carbon_large_plate": "ic2:items/itemPartCarbonPlate",
    "carbon_tiny_dust": "ic2:items/resources/itemDustObsidianSmall", "config_card": "ae2:item/memory_card",
    "cooling_cell": "ic2:items/reactorCoolantSimple", "raw_antimony": "alltheores:item/raw_tin",
    "raw_titanium": "alltheores:item/raw_platinum", "raw_tungsten": "alltheores:item/raw_lead",
    "raw_tungsten_block": "alltheores:block/raw_lead_block", "tungsten_ore": "alltheores:block/lead_ore",
    "deepslate_tungsten_ore": "alltheores:block/deepslate_lead_ore", "deepslate_salt_ore":
    "alltheores:block/deepslate_silver_ore", "guidebook": "minecraft:item/book",
    "lignite_coal": "minecraft:item/coal", "rubber_sheet": "industrialforegoing:item/rubber",
    "cupronickel_wire": "immersiveengineering:item/material_wire_copper", "cupronickel_wire_magnetic":
    "immersiveengineering:item/wirecoil_copper_ins", "kanthal_wire": "immersiveengineering:item/material_wire_electrum",
    "platinum_fine_wire": "immersiveengineering:item/wirecoil_steel", "platinum_wire":
    "immersiveengineering:item/material_wire_steel", "silver_wire": "immersiveengineering:item/material_wire_aluminum",
    "superconductor_wire": "immersiveengineering:item/wirecoil_steel", "stainless_steel_rod_magnetic":
    "immersiveengineering:item/metal_rod_steel", "invar_rotary_blade": "immersiveengineering:item/sawblade",
    "uncooked_steel_dust": "thermal:item/steel_dust", "cadmium_battery": "ic2:items/itemBatChargeAdv",
    "mixed_ingot_blastproof": "ic2:items/resources/itemIngotAlloy", "mixed_ingot_iridium":
    "ic2:items/resources/itemIngotAdvIron", "mixed_plate_nuclear": "ic2:items/reactorPlating",
    "he_mox_ingot": "ic2:items/itemMOX", "le_mox_ingot": "ic2:items/itemMOXPellet",
    "he_uranium_ingot": "ic2:items/itemUran235", "le_uranium_ingot": "ic2:items/itemUran238",
    "he_uranium_nugget": "ic2:items/itemUran235small", "le_uranium_nugget": "ic2:items/itemUran238Small",
    "and_gate": "enderio:items/item_redstone_and_filter", "or_gate": "enderio:items/item_redstone_or_filter",
    "not_gate": "enderio:items/item_redstone_not_filter", "qubit": "ae2:item/fluix_pearl",
    "redstone_control_module_high": "ae2:item/card_redstone", "redstone_control_module_low": "ae2:item/card_inverter",
    "rubber_helmet": "thermal:item/hazmat_helmet", "wax": "minecraft:item/honeycomb",
    "op_amp": "create:item/integrated_circuit", "silicon_n_doped_plate": "ae2:item/printed_calculation_processor",
    "silicon_p_doped_plate": "ae2:item/printed_logic_processor", "brick_dust": "thermal:item/cinnabar_dust",
    "steam_mining_drill_handler": "thermal:item/flux_drill_empty",
}


def _modern(name):
    if name in _COMPONENT_ITEMS:
        yield _known(_COMPONENT_ITEMS[name])
    form = re.fullmatch(
        r"(aluminum|bronze|copper|gold|stainless_steel|steel|tin|titanium)_(rotor|blade|drill|drill_head)",
        name)
    if form:
        raw, part = form.groups()
        material = {"stainless_steel": "steel", "titanium": "carbon", "aluminum": "iron", "tin": "iron"}.get(raw, raw)
        if part == "rotor":
            grade = "wcarbon" if material == "carbon" else material
            yield _sprite("ic2", f"items/rotors/item{grade}rotor")
            yield _sprite("railcraft", "item/turbine_rotor")
        if part == "blade":
            yield _sprite("ic2", f"items/resources/item{material}rotorblade")
            yield _sprite("railcraft", "item/turbine_blade")
        if part == "drill_head":
            yield _sprite("immersiveengineering", "item/drillhead_" + material)
            yield _sprite("thermal", "item/drill_head")
        if part == "drill":
            drill = {"steel": "immersiveengineering:item/drill_iron", "iron": "ic2:items/itemToolDrill",
                     "bronze": "immersiveengineering:item/drill_diesel", "copper": "thermal:item/flux_drill"}
            if material in drill:
                yield _known(drill[material])
    if name.startswith("aluminum_"):
        suffix = name.split("_", 1)[1]
        if suffix in {"double_ingot", "large_plate", "curved_plate"}:
            yield from _material("modern_industrialization", "silver_" + suffix)


def _candidates(namespace, folder, name):
    if namespace == "dndecor" and folder == "block":
        yield from _design(name)
    if namespace in _CREATE_ADDONS:
        yield from _create(namespace, folder, name)
    if namespace == "railcraft":
        yield from _railcraft(folder, name)
    if namespace == "immersiveengineering":
        yield from _immersive(folder, name)
    if namespace == "excessive_utilities":
        yield from _extra_utilities(folder, name)
    if namespace in {"extendedae", "expandedae"}:
        yield from _ae(folder, name)
    if namespace == "refinedstorage" or namespace in _DISKS:
        yield from _storage(namespace, folder, name)
    if namespace == "draconicevolution" and folder == "item":
        yield from _draconic(name)
    if namespace in {"xycraft_world", "xycraft_machines"}:
        yield from _xycraft(name)
    if namespace == "titanium" and folder == "item":
        yield from _titanium(name)
    if namespace == "enderio":
        yield from _enderio(folder, name)
    if namespace == "securitycraft":
        yield from _securitycraft(folder, name)
    if namespace == "justdirethings":
        yield from _justdirethings(folder, name)
    if namespace == "pneumaticcraft":
        yield from _pneumatic(folder, name)
    if namespace in {"modern_industrialization", "extended_industrialization"}:
        yield from _modern(name)
    if namespace == "mekmm":
        yield from _mekmm(name)
    if namespace in _METAL_MODS:
        if folder == "item":
            yield from _machined_item(namespace, name)
        else:
            yield from _machined_block(namespace, name)


def propose(targets, sources):
    """Offer one static reference per uncovered sprite, with the preferred donor first."""
    for target in sorted(targets):
        match = re.fullmatch(r"assets/([a-z0-9_]+)/textures/(block|item)/([a-z0-9_/]+)\.png", target)
        if not match or target in sources:
            continue
        namespace, folder, name = match.groups()
        if any(token in name for token in ("overlay", "mask", "connected", "emissive", "template", "/ctm/")):
            continue
        for source in _candidates(namespace, folder, name):
            if source in sources:
                donor = source.split("/")[1]
                yield target, source, f"{namespace} {folder} via {donor}, similar role or material", "trial"
                break
