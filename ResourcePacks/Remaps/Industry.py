"""Name and slot matches for machine mods, their components and Create add-ons."""

from collections import defaultdict
import re


def _asset(namespace, path):
    return f"assets/{namespace}/textures/{path}.png"


def _spelling(name):
    """Match camelCase, snake_case and old all-lowercase filenames only within one directory."""
    return name.replace("_", "").lower()


def _old_names(sources):
    index = defaultdict(list)
    for source in sorted(sources):
        match = re.fullmatch(
            r"assets/(enderio|immersiveengineering|draconicevolution)/textures/(items|blocks)/([A-Za-z0-9_]+)\.png",
            source,
        )
        if match:
            namespace, folder, name = match.groups()
            index[namespace, folder, _spelling(name)].append(source)
    return index


# Distinct item types, upgrade numbers and active states must survive historical spelling changes.
_ENDER_ITEMS = {
    "basic_capacitor": "basic_capacitor_basic",
    "double_layer_capacitor": "basic_capacitor_activated",
    "octadic_capacitor": "basic_capacitor_ender",
    "coordinate_selector": "coord_selector",
    "conduit_binder_composite": "material_binder_composite",
    "dark_steel_upgrade_glider": "dark_steel_upgrade_glide",
    "ender_resonator": "material_skull_ender_resonator",
    "enderios": "ender_food_enderios",
    "existing_filter": "existing_item_filter",
    "glider": "material_glider_wings",
    "mod_filter": "mod_item_filter",
    "photovoltaic_plate": "material_plate_photovoltaic",
    "plant_matter_brown": "material_plantbrown",
    "plant_matter_green": "material_plantgreen",
    "power_filter": "power_item_filter",
    "prescient_crystal": "material_precient_crystal",
    "prescient_powder": "material_precient_powder",
    "skeletal_contractor": "material_skull_skeletal_contractor",
    "soul_powder": "material_powder_soul",
    "soul_vial": "soul_vial_empty",
    "soul_vial_filled": "soul_vial_full",
    "staff_of_travelling": "travel_staff",
    "withering_powder": "material_withering_dust",
    "z_logic_controller": "material_skull_zombie_controller",
    "zombie_electrode": "material_skull_zombie_electrode",
}

_ENDER_BLOCKS = {
    "creative_capacitor_bank": "capacitor_bank_creative",
    "dark_steel_door_bottom": "dark_steel_door_lower",
    "dark_steel_door_top": "dark_steel_door_upper",
    "powered_spawner_front": "powered_spawner",
    "powered_spawner_front_active": "powered_spawner_active",
    "reinforced_obsidian_block": "reinforced_obsidian",
    "sag_mill_front": "sagmill_front",
    "sag_mill_front_active": "sagmill_front_on",
    "slice_and_splice_front_active": "slice_and_splice_front_on",
    "stirling_generator_front": "stirling_gen_front_off",
    "wired_charger_front": "wired_charger",
    "wireless_charger_front": "wireless_charger_off",
    "wireless_charger_front_active": "wireless_charger_on",
}


def _ender_names(folder, name):
    yield folder + "_" + name
    if folder == "block":
        if name in _ENDER_BLOCKS:
            yield "block_" + _ENDER_BLOCKS[name]
        if name.endswith("_block"):
            yield "block_alloy_" + name.removesuffix("_block")
    if folder == "item":
        yield "item_material_" + name
        if name in _ENDER_ITEMS:
            yield "item_" + _ENDER_ITEMS[name]
        if name.startswith("powdered_"):
            powder = name.removeprefix("powdered_")
            yield "item_material_powder_" + ("ender" if powder == "ender_pearl" else powder)
        if name.endswith("_gear"):
            yield "item_material_gear_" + name.removesuffix("_gear")
        for form in ("ingot", "nugget", "grinding_ball"):
            if name.endswith("_" + form):
                kind = "ball" if form == "grinding_ball" else form
                yield "item_alloy_" + kind + "_" + name.removesuffix("_" + form)
        match = re.fullmatch(r"dark_steel_upgrade_(empowered|jump)_([1-4])", name)
        if match:
            upgrade = {"empowered": "energyupgrade", "jump": "jumpboost"}[match[1]]
            yield "item_dark_steel_upgrade_" + upgrade + match[2]
    yield name


def _engineering_names(folder, name):
    if folder == "item" and "/" not in name:
        if name == "white" or name.startswith(("shader", "fake_icon")) or name.endswith("_layer"):
            return
        yield name
        if name.startswith("material_"):
            yield name.replace("material_", "metal_", 1)
        if name.startswith("wirecoil_"):
            yield name.removeprefix("wire")
        if name == "material_stick_treated":
            yield "material_treatedStick"
    if folder == "block":
        if name.startswith("metal/"):
            yield name.removeprefix("metal/")
            if name.startswith("metal/sheetmetal_"):
                metal = name.removeprefix("metal/sheetmetal_")
                yield "metalDeco2_sheetMetal" + ("Alu" if metal == "aluminum" else metal)
        coil = re.fullmatch(r"metal_decoration/coil_(lv|mv|hv)_(side|top)", name)
        if coil:
            material = {"lv": "Copper", "mv": "Electrum", "hv": "HV"}[coil[1]]
            yield f"storage_Coil{material}_{coil[2]}"
        if name in {"metal_decoration/radiator", "metal_decoration/generator"}:
            yield "metalDeco_" + name.split("/")[-1]
        if name.startswith("wooden_device/barrel_"):
            yield "woodBarrel" + name.removeprefix("wooden_device/barrel").replace("_up_", "_top_").replace("_side", "")
        if name in {"wooden_device/crate", "wooden_device/workbench", "wooden_device/wallmount"}:
            yield {"wooden_device/crate": "woodenCrate", "wooden_device/workbench": "workbench",
                   "wooden_device/wallmount": "wood_wallmount"}[name]
        if name == "stone_decoration/coke":
            yield "stoneDecoration_coalCoke"
        if name.startswith(("metal_device/", "connector/")):
            label = name.split("/")[-1].replace("_down_", "_bottom_").replace("_up_", "_top_")
            if label.startswith("fluid_pump_"):
                yield "metal2_" + label.removeprefix("fluid_")
            if label.startswith("thermoelectric_gen_"):
                yield "metal_" + label.replace("thermoelectric_gen_", "thermogen_")
            if label == "barrel_side":
                yield "metal2_barrel"
            if label == "furnace_heater":
                yield "metal_furnaceHeater_inactive"
            for prefix in ("metal_", "metal2_", "metalDeco_"):
                yield prefix + label
        if name.startswith("stone_decoration/"):
            yield name.replace("stone_decoration/", "stoneDecoration_")


def _historical(namespace, folder, name, index):
    if namespace == "enderio" and "/" not in name:
        names = _ender_names(folder, name)
    elif namespace == "immersiveengineering":
        names = _engineering_names(folder, name)
    elif namespace == "draconicevolution":
        leaf = name.split("/")[-1]
        if name.startswith(("tools/", "components/", "energy_pylon/", "parts/")):
            names = [leaf, {"draconium_nugget": "nuggetDraconium",
                            "awakened_draconium_nugget": "nuggetAwakened",
                            "wyvern_sword": "sword_wyvern", "wyvern_bow": "wyvern_bow_standby",
                            "draconic_bow": "draconic_bow_standby"}.get(leaf, "")]
        elif name.startswith("disenchanter_"):
            names = [name.replace("disenchanter_", "dissEnchanter_")]
        else:
            return
    else:
        return
    for variant in names:
        candidates = index.get((namespace, folder + "s", _spelling(variant)), [])
        literal = _asset(namespace, folder + "s/" + variant)
        if literal in candidates:
            yield literal
        elif len(candidates) == 1:
            yield candidates[0]


# A fixed vocabulary prevents accidental cross-mod matches for named alloys, entity skins and tint masks.
_MATERIALS = set((
    "aluminum bronze brass carbon charcoal cinnabar coal constantan copper diamond electrum emerald enderium "
    "fluorite gold invar iridium iron lapis lead lumium netherite nickel obsidian osmium platinum quartz "
    "redstone ruby sapphire signalum silver steel sulfur tin uranium zinc"
).split())
_FORMS = (
    "dirty_dust", "double_ingot", "dense_plate", "ingot", "nugget", "gear", "clump", "crystal", "shard",
    "plate", "rod", "wire", "dust", "sheet", "hammer",
)


def _material_key(namespace, name):
    if namespace == "xycraft_machines":
        name = name.removeprefix("compat/mek/")
    if namespace == "titanium":
        name = name.replace("/", "_")
    if namespace == "immersiveengineering":
        name = name.removeprefix("metal_").removeprefix("material_")
    for form in _FORMS:
        material = None
        if name.endswith("_" + form):
            material = name.removesuffix("_" + form)
        elif name.startswith(form + "_"):
            material = name.removeprefix(form + "_")
        elif form == "dirty_dust" and name.startswith("dirty_") and name.endswith("_dust"):
            material = name[6:-5]
        if material in _MATERIALS:
            return material, form
    return None


def _material_donors(material, form):
    for donor in ("alltheores", "thermal", "railcraft", "createaddition", "create", "minecraft", "industrialforegoing"):
        yield _asset(donor, f"item/{material}_{form}")
    if form == "dirty_dust":
        yield _asset("alltheores", f"item/dirty_{material}_dust")
    yield _asset("mekanism", f"item/{form}_{material}")
    if material == "lapis":
        yield _asset("mekanism", f"item/{form}_lapis_lazuli")
    yield _asset("thermal_extra", f"item/{material}_{form}")
    for prefix in ("metal", "material"):
        yield _asset("immersiveengineering", f"item/{prefix}_{form}_{material}")
    yield _asset("tfc", f"items/metal/{form}/{material}")
    part = "".join(word.title() for word in form.split("_"))
    metal = material.title()
    yield _asset("thermalfoundation", f"items/material/{part}{metal}")
    yield _asset("ic2", f"items/resources/item{part}{metal}")
    yield _asset("mekanism", f"items/{metal}{part}")


def _ore_donors(namespace, name):
    if namespace == "immersiveengineering":
        match = re.fullmatch(r"metal/(deepslate_ore|ore|storage|raw)_([a-z]+)", name)
        if match and match[2] in _MATERIALS:
            template = {"deepslate_ore": "deepslate_{}_ore", "ore": "{}_ore", "storage": "{}_block",
                        "raw": "raw_{}_block"}[match[1]]
            name = template.format(match[2])
    match = re.fullmatch(r"(?:deepslate_|raw_|nether_|end_)?([a-z]+)_(ore|block)", name)
    if match and match[1] in _MATERIALS:
        for source in ("alltheores", "minecraft", "thermal", "railcraft", "mekanism"):
            yield _asset(source, "block/" + name)
        if name == "nether_sulfur_ore":
            yield _asset("thermal", "block/sulfur_ore_netherrack")


_CASTS = {
    "arrow_heads": "materials/cast_arrowhead", "axe_head": "materials/cast_axe",
    "bow_limbs": "patterns/cast_bowlimb", "crossbow_limbs": "patterns/cast_crossbowlimb",
    "excavator_head": "materials/cast_excavator", "hammer_head": "materials/cast_hammerhead",
    "knife_blade": "materials/cast_knifeblade", "pickaxe_head": "materials/cast_pickaxe",
    "shovel_head": "materials/cast_shovel", "sword_blade": "materials/cast_swordblade",
    "tool_rod": "materials/cast_rod",
}

_UTILITY_ITEMS = {
    "breadth_first_search_upgrade": "nodeUpgradeBreadth", "creative_upgrade": "nodeUpgradeCreative",
    "depth_first_search_upgrade": "nodeUpgradeDepth", "ender_receiver": "nodeUpgradeEnderReceiver",
    "ender_transmitter": "nodeUpgradeEnder", "portable_scanner": "scanner",
    "reinforced_watering_can": "watering_can_reinforced", "watering_can_broken": "watering_can_bust",
    "stack_upgrade": "nodeUpgradeStack", "world_interaction_upgrade": "nodeUpgradeMining",
}

_MACHINE_ITEMS = {
    "carbon_plate": "itemPartCarbonPlate", "electronic_circuit": "itemPartCircuit",
    "motor": "resources/itemPartEleMotor", "quantum_boots": "itemArmorQuantumBoots",
    "quantum_chestplate": "itemArmorQuantumChestplate", "quantum_helmet": "itemArmorQuantumHelmet",
    "quantum_leggings": "itemArmorQuantumLegs", "rubber_boots": "itemArmorRubBoots",
    "uranium_fuel_rod": "reactorUraniumSimple", "uranium_fuel_rod_depleted": "reactorUraniumSimpledepleted",
    "uranium_fuel_rod_double": "reactorUraniumDual", "uranium_fuel_rod_quad": "reactorUraniumQuad",
    "wrench": "itemToolWrench",
}


def _item_candidates(namespace, name):
    if namespace == "sgearmetalworks" and name.startswith("silentgear/") and name.endswith("_cast"):
        part = name.removeprefix("silentgear/").removesuffix("_cast")
        if part in _CASTS:
            yield _asset("tinker", "items/" + _CASTS[part]), "Tinkers cast, same tool part", "trial"
    if namespace == "excessive_utilities" and name in _UTILITY_ITEMS:
        yield _asset("extrautils", "items/" + _UTILITY_ITEMS[name]), "Extra Utilities item", "trial"
    if namespace == "modern_industrialization":
        if name in _MACHINE_ITEMS:
            yield _asset("ic2", "items/" + _MACHINE_ITEMS[name]), "IndustrialCraft component", "trial"
        if name in {"biodiesel_bucket", "creosote_bucket", "ethanol_bucket", "plant_oil_bucket"}:
            liquid = name[:-7].replace("_", "")
            yield _asset("immersiveengineering", "item/fluid_containers_bucket_" + liquid), "Fluid bucket", "standard"
            path = "items/fluidContainers_bucket" + liquid.title()
            yield _asset("immersiveengineering", path), "Fluid bucket", "standard"
        if name in {"crude_oil_bucket", "creosote_bucket"}:
            yield _asset("thermal", "item/" + name), "Fluid bucket", "standard"
        if name in {"coke", "coke_dust"}:
            component = "coal_coke" if name == "coke" else "dust_coke"
            yield _asset("immersiveengineering", "item/material_" + component), "Coke item, same form", "standard"
            legacy = "material_coalCoke" if name == "coke" else "metal_dustCoke"
            yield _asset("immersiveengineering", "items/" + legacy), "Coke item, same form", "standard"
        if name == "heavy_water_bucket":
            yield _asset("mekanism", "items/HeavyWaterBucket"), "Fluid bucket", "standard"
    if namespace == "extradisks":
        match = re.fullmatch(r"(\d+k|infinite)_item_storage_(disk|part)", name)
        if match:
            path = f"item/{match[1]}_storage_{match[2]}"
            yield _asset(namespace, path), "Extra Disks, same capacity and item storage", "standard"
    if namespace == "megacells":
        for directory in ("standard", "portable"):
            yield _asset(namespace, f"item/cell/{directory}/{name}"), "MEGA Cells directory change", "standard"
    if namespace == "immersiveengineering" and name.startswith("armor_steel_"):
        slot = name.removeprefix("armor_steel_")
        yield _asset("mekanismtools", "item/steel/" + slot), "Steel armor, same slot", "trial"
        yield _asset("railcraft", "item/steel_" + slot), "Steel armor, same slot", "trial"
    if namespace in {"modern_industrialization", "excessive_utilities"}:
        match = re.fullmatch(r"(copper|diamond|iron|netherite|golden|steel|stone|wooden)_(sickle|hammer)", name)
        if match:
            material = {"golden": "gold", "wooden": "wood"}.get(match[1], match[1])
            yield _asset("tools_complement", f"item/{material}_{match[2]}"), "Same material and tool", "trial"
    if namespace in {"iceandfire", "excessive_utilities"}:
        tool = re.fullmatch(r"(copper|silver)_(axe|hoe|pickaxe|shovel|sword|sickle)", name)
        armor = re.fullmatch(r"armor_(copper|silver)_metal_(helmet|chestplate|leggings|boots)", name)
        if tool or armor:
            material, part = (tool or armor).groups()
            label = "Legs" if part == "leggings" else part.title()
            yield _asset("tools_complement", f"item/{material}_{part}"), "Metal equipment, same material", "trial"
            path = f"items/{'tool' if tool else 'armor'}/{material}/{material.title()}{label}"
            yield _asset("thermalfoundation", path), "Thermal metal equipment, same material", "trial"


def _block_candidates(namespace, name):
    if namespace == "modern_industrialization" and name == "coke_block":
        yield _asset("railcraft", "block/coal_coke_block"), "Coal coke block", "standard"
    folders = ("wireless_connector/", "extended_charger/", "extended_inscriber/")
    if namespace == "extendedae" and name.startswith(folders):
        leaf = name.split("/")[-1]
        if leaf.startswith(("ex_charger", "ex_inscriber", "wireless_connect_")):
            yield _asset(namespace, "block/" + leaf), "ExtendedAE directory change", "standard"
    if namespace == "xycraft_override" and "/" not in name:
        yield _asset("minecraft", "block/" + name), "XyCraft matching vanilla override", "trial"
    if namespace == "excessive_utilities":
        keys = {"block_of_bedrockium": "bedrockiumBlock", "cursed_earth/side": "cursedearthside",
                "cursed_earth/top": "cursedearthtop", "conveyor_belt/side": "conveyor_side",
                "conveyor_belt/top": "conveyor_top"}
        if name in keys:
            yield _asset("extrautils", "blocks/" + keys[name]), "Extra Utilities block face", "trial"
    if namespace == "dndecor":
        catwalk = re.fullmatch(r"catwalks/([a-z_]+)_catwalk", name)
        sheet = re.fullmatch(r"sheet_metals/([a-z_]+)", name)
        if catwalk:
            path = f"block/palettes/catwalks/{catwalk[1]}_catwalk"
            yield _asset("createdeco", path), "Create Deco catwalk, same metal", "trial"
        if sheet and not sheet[1].endswith(("_top", "_connected")):
            path = f"block/palettes/sheet_metal/{sheet[1]}_sheet_metal"
            yield _asset("createdeco", path), "Create Deco sheet, same metal", "trial"
            path = f"block/metal/sheetmetal_{sheet[1]}"
            yield _asset("immersiveengineering", path), "Immersive Engineering sheet, same material", "trial"
        floor = re.fullmatch(r"copper/((?:oxidized_|exposed_|weathered_)?copper)_floor", name)
        if floor:
            yield _asset("create", f"block/copper/{floor[1]}_tiles"), "Create copper tile, same oxidation", "trial"
    if namespace in {"create_high_seas", "simulated"}:
        sail = re.fullmatch(r"(?:sail|symmetric_sail)/side_([a-z_]+)", name)
        if sail:
            yield _asset("create", f"block/sail/canvas_{sail[1]}"), "Create sail, same dye", "trial"
    if namespace == "createthrusters":
        if re.fullmatch(r"smart_vault/vault_(top|side|bottom|front)_(large|medium|small)", name):
            yield _asset("create", "block/vault/" + name.split("/")[1]), "Create vault face and size", "trial"
        if name.startswith(("gantry/", "claw/", "smart_tank/")):
            leaf = name.split("/")[-1]
            if leaf.startswith(("fluid_tank", "axis", "gantry_shaft", "andesite_casing", "windmill_bearing_")):
                yield _asset("create", "block/" + leaf), "Create mechanical component", "trial"
            if leaf in {"gearbox", "pinion"}:
                yield _asset("create", "block/" + leaf), "Create gantry component", "trial"
    if namespace == "simulatedcoasters" and name in {"coaster_track/standard_track", "coaster_track/standard_track_mip",
                                                    "coaster_cart/bearing_top"}:
        yield _asset("create", "block/" + name.split("/")[1]), "Create coaster component", "trial"
    if namespace in {"tfc", "byg", "natures_spirit", "blue_skies"}:
        track = re.fullmatch(r"track/([a-z_]+)/(?:portal_track|standard_track)(?:_crossing|_mip)?_\1", name)
        if track:
            for donor in ("railways", "biomesoplenty", "quark", "twilightforest", "create_dd"):
                yield _asset(donor, "block/" + name), "Steam 'n' Rails, same species and track role", "standard"


def propose(targets, sources):
    """Resolve candidate names against real source paths. Only the first available choice wins."""
    index = _old_names(sources)
    for target in sorted(targets):
        match = re.fullmatch(r"assets/([a-z0-9_]+)/textures/(block|item)/([a-z0-9_/]+)\.png", target)
        if not match or target in sources:
            continue
        namespace, folder, name = match.groups()
        if any(term in name for term in ("connected", "overlay", "mask", "ctm", "tint", "glow", "emissive")):
            continue
        if namespace == "minecraft":
            continue
        source = next(_historical(namespace, folder, name, index), None)
        if source:
            yield target, source, "Same mod, historical sprite spelling or directory", "standard"
            continue
        candidates = _item_candidates if folder == "item" else _block_candidates
        row = next((row for row in candidates(namespace, name) if row[0] in sources), None)
        if row:
            yield target, *row
            continue
        if folder == "item":
            key = _material_key(namespace, name)
            if not key:
                continue
            donor_paths = _material_donors(*key)
        else:
            donor_paths = _ore_donors(namespace, name)
        source = next((path for path in donor_paths if path in sources), None)
        if source:
            yield target, source, "Same material and form, including ore host", "standard"
