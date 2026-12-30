"""Layered equipment families and standalone parts. A partial family always falls back to the mod."""

def _path(key):
    owner, name = key.split(":")
    return f"assets/{owner}/textures/{name}.png"


def _families():
    # In the 1.12 kama and Tinkers' Complement sledge_hammer .tcon.json models both tools
    # use the pickaxe handle. Keep their head, handle, modifiers and broken states together.
    for gear, equipment in (("hoe", "tconstruct:items/kama"), ("mace", "tcomplement:items/sledge_hammer")):
        root = f"silentgear:item/{gear}"
        yield f"silentgear-{gear}-layers", {
            f"{root}/main_generic_hc": f"{equipment}/head_contrast",
            f"{root}/main_generic_lc": f"{equipment}/head",
            f"{root}/rod_generic_hc": "tconstruct:items/pickaxe/handle_contrast",
            f"{root}/rod_generic_lc": "tconstruct:items/pickaxe/handle",
            f"{root}/binding_generic": f"{equipment}/binding",
            f"{root}/broken/main_generic_hc": f"{equipment}/broken_head_contrast",
            f"{root}/broken/main_generic_lc": f"{equipment}/broken_head",
            f"{root}/_highlight": f"{equipment}/mod_fortified",
            f"{root}/grip_wool": f"{equipment}/mod_reinforced",
            f"{root}/tip_sharp": f"{equipment}/mod_sharpness",
        }

    # Only the flat inventory layers. The shield_base texture has its own 3D layout.
    yield "silentgear-shield-layers", {
        "silentgear:item/shield/main_generic_hc": "tconstruct:items/battlesign/head_contrast",
        "silentgear:item/shield/main_generic_lc": "tconstruct:items/battlesign/head",
        "silentgear:item/shield/_highlight": "tconstruct:items/battlesign/mod_sharpness",
        "silentgear:item/shield/rod_generic_lc": "tconstruct:items/battlesign/handle",
    }

    yield "silentgear-flax", {
        f"silentgear:block/flax_plant{stage}": f"actuallyadditions:block/flax_stage_{stage + 1}"
        for stage in range(4)
    }
    yield "silentgear-fluffy", {
        f"silentgear:block/fluffy_plant{stage}": f"harvestcraft:blocks/cottoncrop_{stage}"
        for stage in range(4)
    }
    yield "silentgear-paint", {
        "silentgear:item/paint": "forestry:items/liquids/bucket.contents",
        "silentgear:item/paint_bucket": "forestry:items/liquids/bucket.bottle",
    }
    # Same tier colours as the repair boxes, in the form of tool bags.
    yield "silentgear-repair-bags", {
        f"silentgear:item/{tier}_repair_kit": f"backpack:items/backpack_{colour}"
        for tier, colour in (
            ("very_crude", "black"), ("crude", "brown"), ("sturdy", "lightGray"),
            ("crimson", "red"), ("azure", "blue"),
        )
    }
    yield "silentgear-bowstrings", {
        f"silentgear:item/{material}_bowstring": f"tinker:items/parts/{source}_bowstring"
        for material, source in (("flax", "magicfabric"), ("plain", "string"), ("sinew", "flamestring"))
    }

    for tool in ("axe", "shovel", "pickaxe", "hammer", "sword", "hoe"):
        folder = "broadsword" if tool == "sword" else tool
        prefix = f"tinker:items/{folder}/_{tool}"
        head = f"{prefix}_blade" if tool == "sword" else f"{prefix}_head"
        handle = f"{prefix}_handle"
        if tool == "hoe":
            head, handle = "tconstruct:items/kama/head", "tconstruct:items/pickaxe/handle"
        yield f"titanium-{tool}-layers", {
            f"titanium:item/tool/base_{tool}": head,
            f"titanium:item/tool/handle_{tool}": handle,
        }

    for alloy, bow in {
        "ferricore": "mekanism:item/electric_bow",
        "blazegold": "aether:item/weapons/phoenix_bow",
        "celestigem": "aquaculture:item/neptunium_bow",
        "eclipsealloy": "mysticalagriculture:item/gear/tertium_bow",
    }.items():
        yield f"justdirethings-{alloy}-bow", {
            f"justdirethings:item/bows/bow_{alloy}{suffix}": bow + suffix
            for suffix in ("", "_pulling_0", "_pulling_1", "_pulling_2")
        }


_GEAR_ITEMS = {
    "part/cord": "tconstruct:items/parts/bowstring",
    "part/fletching": "tconstruct:items/parts/fletching",
    "part/grip": "simplyjetpacks:item/leather_strap",
    "part/lining_cloth": "immersiveengineering:item/material_hemp_fabric",
    "part/bowstring": "tinker:items/parts/string_bowstring",
    "flax_string": "immersiveengineering:item/material_hemp_fiber",
    "flax_flowers": "biomesoplenty:blocks/flax_flowers",
    "fine_silk": "biomesoplenty:item/glowworm_silk",
    "dried_sinew": "ironjetpacks:item/strap",
    "sinew_fiber": "botania:item/mana_string",
    "stone_rod": "tconstruct:items/materials/stone_rod",
    "spoon_upgrade": "enderio:items/item_dark_steel_upgrade_spoon",
    "red_card_upgrade": "ae2:item/card_redstone",
    "road_maker_upgrade": "mininggadgets:item/olf_textures/upgrade_paver",
    "wide_plate_upgrade": "tconstruct:items/materials/expander_w",
    "upgrade_base": "mysticalagriculture:item/upgrade_base",
    "advanced_upgrade_base": "thermal:item/augments/creative_augment_base",
    "mod_kit": "immersiveengineering:item/maintenance_kit",
    "crude_tool_parts": "tconstruct:items/parts/sharpening_kit",
    "jeweler_tools": "immersiveengineering:item/toolbox",
    "starmetal_dust": "ae2:item/fluix_dust",
    "phantom_light": "ars_nouveau:item/light",
    "template": "tconstruct:items/pattern",
    "template_board": "tinker:items/materials/blank_pattern",
    "blueprint_package": "create:item/crafting_blueprint",
    "blueprint_bow": "tinker:items/patterns/pattern_bowlimb",
    "blueprint_crossbow": "tinker:items/patterns/pattern_crossbowbody",
    "blueprint_slingshot": "tinker:items/patterns/pattern_crossbowlimb",
    "blueprint_fishing_rod": "tinker:items/materials/pattern_bobber",
    "blueprint_hoe": "tconstruct:items/pattern_kama_head",
    "blueprint_mace": "tconstruct:items/pattern_hammer_head",
    "blueprint_katana": "tconstruct:items/pattern_large_sword_blade",
    "blueprint_mattock": "tconstruct:items/pattern_axe_head",
    "blueprint_paxel": "tconstruct:items/pattern_pick_head",
    **{f"blueprint_{piece}": f"tinker:items/materials/armorcast_{piece}"
       for piece in ("helmet", "boots", "chestplate", "leggings")},
}


_UPGRADES = {
    "elytra": "enderio:items/item_dark_steel_upgrade_elytra",
    "flight": "advanced_ae:item/upgrades/flight_card",
    "lavaimmunity": "advanced_ae:item/upgrades/lava_immunity_card",
    "jumpboost": "enderio:items/item_dark_steel_upgrade_jumpboost2",
    "swimspeed": "enderio:items/item_dark_steel_upgrade_swim",
    "stepheight": "enderio:items/item_dark_steel_upgrade_step_assist",
    "nightvision": "enderio:items/item_dark_steel_upgrade_nightvision",
    "walkspeed": "enderio:items/item_dark_steel_upgrade_speedboost1",
    "runspeed": "enderio:items/item_dark_steel_upgrade_speedboost3",
    "dropteleport": "enderio:items/item_dark_steel_upgrade_direct",
    "orexray": "enderio:items/item_dark_steel_upgrade_gogglesofrevealing",
    "hammer": "mininggadgets:item/upgrade_size_3",
    "instabreak": "mininggadgets:item/upgrade_efficiency_5",
    "blank": "mininggadgets:item/upgrade_empty",
    **{effect: f"ars_nouveau:item/{glyph}" for effect, glyph in {
        "cauterizewounds": "heal", "deathprotection": "thread_undying", "debuffremover": "dispel",
        "decoy": "summon_decoy", "earthquake": "raise_earth", "epicarrow": "amplify_arrow",
        "extinguish": "conjure_water", "glowing": "light", "groundstomp": "gravity",
        "homing": "projectile", "invulnerability": "shield", "lawnmower": "harvest",
        "leafbreaker": "cut", "lingering": "linger", "mindfog": "hex", "mobscanner": "scryer_scroll",
        "negatefalldamage": "slowfall", "noai": "snare", "oreminer": "extract", "orescanner": "sense_magic",
        "phase": "intangible", "polymorph_random": "randomize", "polymorph_target": "exchange",
        "potionarrow": "pierce_arrow", "skysweeper": "wind_shear", "smelter": "smelt",
        "smoker": "ignite", "splash": "burst", "stupefy": "decelerate", "time_protection": "rewind",
        "treefeller": "fell", "waterbreathing": "aquatic",
    }.items()},
}


_EXTRAS = {
    "silentgear:block/azure_silver_ore": "alltheores:block/end_silver_ore",
    "silentgear:block/crimson_iron_ore": "metallurgy:blocks/Nether/SanguiniteOre",
    "silentgear:block/blackstone_crimson_iron_ore": "alltheores:block/deepslate_ruby_ore",
    "sgearmetalworks:item/silentgear/fishing_reel_and_hook_cast": "tinker:items/materials/cast_bobber",
    "sgearmetalworks:item/silentgear/hoe_head_cast": "tconstruct:items/cast_kama_head",
    "sgearmetalworks:item/silentgear/mattock_head_cast": "tconstruct:items/cast_axe_head",
    "sgearmetalworks:item/silentgear/slingshot_limbs_cast": "tconstruct:items/cast_bow_limb",
    "forbidden_arcanus:item/tool/stone_blacksmith_gavel": "tools_complement:item/stone_hammer",
    "forbidden_arcanus:item/tool/netherite_blacksmith_gavel": "tools_complement:item/netherite_hammer",
    "iceandfire:item/fishing_spear": "minecraft:item/iron_spear",
    "iceandfire:item/stymphalian_bird_dagger": "bloodmagic:item/throwing_dagger",
    "twilightforest:item/travellers_boots": "thaumcraft:items/traveller_boots",
    "undergarden:item/forgotten_battleaxe": "biomeswevegone:item/pendorite_battleaxe",
    "immersiveengineering:item/glider": "openblocks:items/hang_glider",
    "excessive_utilities:item/creative_destruction_wand": "extrautils:items/creativebuilderswand",
    "excessive_utilities:item/destruction_wand": "extrautils:items/builderswand",
    "mob_grinding_utils:item/null_sword": "enderio:items/item_dark_steel_sword",
    "additional_lights:item/soul_wand": "evilcraft:item/necromancer_staff",
    "justdirethings:item/blazejet_wand": "reliquary:item/pyromancer_staff",
    "justdirethings:item/eclipsegate_wand": "enderio:items/item_travel_staff",
    "justdirethings:item/voidshift_wand": "actuallyadditions:item/teleport_staff",
    "justdirethings:item/polymorphic_wand": "ars_nouveau:item/wand",
    "justdirethings:item/polymorphic_wand_v2": "ars_nouveau:item/dominion_wand",
    "justdirethings:item/time_wand": "aether:item/miscellaneous/cloud_staff",
    "oritech:item/electric_mace": "createaddition:item/overcharged_hammer",
    **{f"silentgear:item/{item}": donor for item, donor in _GEAR_ITEMS.items()},
    **{f"justdirethings:item/abilityupgrades/{item}": donor for item, donor in _UPGRADES.items()},
}


_ALTERNATIVES = {
    "silentgear:item/part/lining_cloth": "forestry:items/wovenSilk",
    "silentgear:item/flax_string": "immersiveengineering:items/material_hempFiber",
    "silentgear:item/mod_kit": "artifice:items/upgrade/sharpeningkit",
    "silentgear:item/jeweler_tools": "ic2:items/itemToolbox",
}


def propose(targets, sources):
    for note, family in _families():
        pairs = [(_path(target), _path(donor)) for target, donor in family.items()]
        if all(target in targets and donor in sources for target, donor in pairs):
            for target, donor in pairs:
                yield target, donor, note, "trial"
    for key, texture in _EXTRAS.items():
        target, donor = _path(key), _path(texture)
        if donor not in sources and key in _ALTERNATIVES:
            donor = _path(_ALTERNATIVES[key])
        if target in targets and donor in sources:
            yield target, donor, "equipment-icon", "trial"
