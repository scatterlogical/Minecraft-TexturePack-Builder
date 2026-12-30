"""Selected 1.7.10 BDcraft sprites for related modern mods.

Tables map a modern stem to its original, case-sensitive ZIP member stem.
Only ordinary block faces and inventory sprites are considered. In particular,
do not substitute custom armor layers, entity sheets, or status overlays.
"""


def _twilight_items():
    items = {
        "alpha_yeti_fur": "alphaFur",
        "arctic_fur": "arcticFur",
        "armor_shard": "armorShards",
        "armor_shard_cluster": "shardCluster",
        "carminite": "carminite",
        "cooked_meef": "meefSteak",
        "cooked_venison": "venisonCooked",
        "crumble_horn": "crumbleHorn",
        "experiment_115": "experiment115",
        "fiery_blood": "fieryBlood",
        "fiery_ingot": "fieryIngot",
        "fiery_tears": "fieryTears",
        "hydra_chop": "hydraChop",
        "ice_bomb": "iceBomb",
        "ironwood_ingot": "ironwoodIngot",
        "knightmetal_ingot": "knightMetal",
        "lamp_of_cinders": "lampOfCinders",
        "lifedrain_scepter": "scepterLifeDrain",
        "liveroot": "liveRoot",
        "magic_map_focus": "magicMapFocus",
        "maze_map_focus": "mazeMapFocus",
        "maze_wafer": "mazeWafer",
        "mazebreaker_pickaxe": "mazebreakerPick",
        "meef_stroganoff": "meefStroganoff",
        "moonworm_queen": "moonwormQueen",
        "moonworm_queen_alt": "moonwormQueenAlt",
        "naga_chestplate": "plateNaga",
        "naga_leggings": "legsNaga",
        "naga_scale": "nagaScale",
        "ore_magnet": "oreMagnet",
        "ore_magnet_pulling_1": "oreMagnet1",
        "ore_magnet_pulling_2": "oreMagnet2",
        "peacock_feather_fan": "peacockFan",
        "raven_feather": "tfFeather",
        "raw_ironwood": "ironwoodRaw",
        "raw_meef": "meefRaw",
        "raw_venison": "venisonRaw",
        "steeleaf_ingot": "steeleafIngot",
        "torchberries": "torchberries",
        "tower_key": "towerKey",
        "transformation_powder": "transformPowder",
        "twilight_scepter": "scepterTwilight",
        "zombie_scepter": "scepterZombie",
    }
    for kind in ("magic", "maze", "ore"):
        items[f"{kind}_map"] = f"empty{kind.title()}Map"
        items[f"filled_{kind}_map"] = f"{kind}Map"
    for kind, count in (("keeping", 3), ("life", 2)):
        for level in range(1, count + 1):
            items[f"charm_of_{kind}_{level}"] = f"charmOf{kind.title()}{level}"
    # Arctic equipment has separate dyed layers. Only its fur icon is eligible.
    slots = {
        "helmet": "Helm", "chestplate": "Plate", "leggings": "Legs", "boots": "Boots",
        "pickaxe": "Pick", "sword": "Sword", "axe": "Axe", "hoe": "Hoe", "shovel": "Shovel",
    }
    for material in ("knightmetal", "fiery", "ironwood", "steeleaf", "yeti", "phantom"):
        donor = "knightly" if material == "knightmetal" else material
        for slot, suffix in slots.items():
            items[f"{material}_{slot}"] = donor + suffix
    return items


def _twilight_blocks():
    blocks = {
        "cracked_deadrock": "deadrock_cracked",
        "cracked_mazestone": "mazestone_cracked",
        "cracked_underbrick": "knightbrick_cracked",
        "cut_mazestone": "mazestone_pillar",
        "decorative_mazestone": "mazestone_decorative",
        "liveroot_block": "oreroots",
        "mazestone": "mazestone_plain",
        "mazestone_border": "mazestone_border",
        "mazestone_brick": "mazestone_brick",
        "mazestone_mosaic": "mazestone_mosaic",
        "mossy_mazestone": "mazestone_mossy",
        "mossy_underbrick": "knightbrick_mossy",
        "patch/clover": "cloverpatch",
        "patch/moss": "mosspatch",
        "rainbow_oak_sapling": "sapling_rainboak",
        "underbrick": "knightbrick",
        "underbrick_floor": "knightbrick_floor",
    }
    for species, prefix, emblem in (("mining", "mine", "gem"), ("time", "time", "clock"), ("sorting", "sort", "eye")):
        blocks[f"{species}_log"] = f"{prefix}_side"
        blocks[f"{species}_log_top"] = f"{prefix}_section"
        blocks[f"{species}_log_core"] = f"{prefix}_{emblem}_off"
        blocks[f"{species}_log_core_on"] = f"{prefix}_{emblem}"
    return blocks


def _extra_blocks():
    blocks = {
        "block_of_bedrockium": "bedrockiumBlock",
        "cursed_earth/side": "cursedearthside",
        "cursed_earth/top": "cursedearthtop",
        "ender_core": "endCore",
        "ender_quarry/side": "enderQuarry",
        "ender_quarry/top": "enderQuarry_top",
        "ender_quarry/bottom": "enderQuarry_bottom",
        "ender_thermic_pump/side": "enderThermicPump_side",
        "ender_thermic_pump/top": "enderThermicPump_top",
        "filing_cabinet/base_front": "filingcabinet",
        "filing_cabinet/base_side": "filingcabinet_side",
        "filing_cabinet/advanced_front": "filingcabinet_diamond",
        "filing_cabinet/advanced_side": "filingcabinet_side_diamond",
        "qed/side": "enderConstructor_side",
        "qed/top": "enderConstructor_top",
        "sandy_glass": "sandedGlass",
        "trading_post/side": "trading_post_side",
        "trading_post/top": "trading_post_top",
    }
    for stage in range(8):
        blocks[f"ender_lily/{stage}"] = f"plant/ender_lilly_stage_{stage}"
    return blocks


def _tables():
    yield "twilightforest", "twilightforest", "item", "standard", _twilight_items()
    yield "twilightforest", "twilightforest", "block", "standard", _twilight_blocks()
    yield "twilightforest", "twilightforest", "block", "trial", {
        "pedestal/hydra": "pedestal_hydra_active",
        "pedestal/hydra_latent": "pedestal_hydra",
        "pedestal/lich": "pedestal_lich_active",
        "pedestal/lich_latent": "pedestal_lich",
        "pedestal/naga": "pedestal_naga_active",
        "pedestal/naga_latent": "pedestal_naga",
        "pedestal/ur-ghast": "pedestal_urghast_active",
        "pedestal/ur-ghast_latent": "pedestal_urghast",
    }
    yield "excessive_utilities", "extrautils", "block", "standard", _extra_blocks()
    yield "excessive_utilities", "extrautils", "item", "standard", {
        "bag_of_holding": "golden_bag",
        "breadth_first_search_upgrade": "nodeUpgradeBreadth",
        "creative_upgrade": "nodeUpgradeCreative",
        "depth_first_search_upgrade": "nodeUpgradeDepth",
        "ender_lily": "ender_lilly_seed",
        "ender_receiver": "nodeUpgradeEnderReceiver",
        "ender_transmitter": "nodeUpgradeEnder",
        "portable_scanner": "scanner",
        "reinforced_watering_can": "watering_can_reinforced",
        "stack_upgrade": "nodeUpgradeStack",
        "watering_can_broken": "watering_can_bust",
        "world_interaction_upgrade": "nodeUpgradeMining",
    }
    yield "excessive_utilities", "extrautils", "block", "trial", {
        "blackout_curtain": "curtains",
        "magnum_torch/bottom": "magnumTorchBase",
        "magnum_torch/side": "magnumTorch",
        "magnum_torch/top": "magnumTorchTop",
        "peaceful_table/bottom": "peaceful_table_bottom",
        "peaceful_table/side": "peaceful_table_side",
        "peaceful_table/top": "peaceful_table_top",
    }
    yield "excessive_utilities", "extrautils", "item", "trial", {
        "item_filter": "filter",
        "lasso/golden": "golden_lasso",
    }
    yield "neovitae", "alchemicalwizardry", "block", "standard", {
        "air_ritual_stone": "AirRitualStone",
        "earth_ritual_stone": "EarthRitualStone",
        "fire_ritual_stone": "FireRitualStone",
        "water_ritual_stone": "WaterRitualStone",
        "master_ritual_stone": "MasterStone",
        "ritual_stone": "RitualStone",
        "rune_blank": "BlankRune",
        "teleposer_side": "Teleposer_Side",
        "teleposer_top": "Teleposer_Top",
    }
    yield "neovitae", "alchemicalwizardry", "item", "standard", {
        "activation_crystal_awakened": "activationCrystalAwakened",
        "activation_crystal_weak": "activationCrystalWeak",
        "air_scribe_tool": "AirScribeTool",
        "earth_scribe_tool": "EarthScribeTool",
        "fire_scribe_tool": "FireScribeTool",
        "water_scribe_tool": "WaterScribeTool",
        "sigil_air": "AirSigil",
        "sigil_divination": "DivinationSigil",
        "sigil_holding": "SigilOfHolding",
        "sigil_lava": "LavaSigil",
        "sigil_seer": "SeerSigil",
        "sigil_void": "VoidSigil",
        "sigil_water": "WaterSigil",
    }
    # The old sigils had distinct on/off images. Only the unlit appearance is used here.
    yield "neovitae", "alchemicalwizardry", "item", "trial", {
        "sigil_fast_miner": "MiningSigil_deactivated",
        "sigil_frost": "IceSigil_deactivated",
        "sigil_green_grove": "GrowthSigil_deactivated",
        "sigil_magnetism": "SigilOfMagnetism_deactivated",
        "sigil_phantom_bridge": "BridgeSigil_deactivated",
        "sigil_suppression": "SigilOfSupression_deactivated",
        "tenebrae_scribe_tool": "DuskScribeTool",
    }
    yield "neovitae", "alchemicalwizardry", "block", "trial", {
        "bloodstone": "LargeBloodStoneBrick",
        "bloodstone_brick": "BloodStoneBrick",
        "tenebrae_ritual_stone": "DuskRitualStone",
    }
    yield "bibliocraft", "bibliocraft", "item", "standard", {
        "big_book": "bigbook",
        "tape_measure": "tapemeasure",
        "tape_reel": "tape",
    }
    yield "bibliocraft", "bibliocraft", "item", "trial", {"lock_and_key": "lock"}
    yield "draconicevolution", "draconicevolution", "item", "standard", {
        "components/awakened_core": "awakenedCore",
        "components/awakened_draconium_ingot": "draconicIngot",
        "components/awakened_draconium_nugget": "nuggetAwakened",
        "components/chaotic_core": "chaoticCore",
        "components/draconium_core": "draconicCore",
        "components/draconium_dust": "draconiumDust",
        "components/draconium_ingot": "draconiumIngot",
        "components/draconium_nugget": "nuggetDraconium",
        "components/wyvern_core": "wyvernCore",
        "advanced_magnet": "magnetDraconic",
        "magnet": "magnetWyvern",
    }
    yield "draconicevolution", "draconicevolution", "block", "standard", {
        "energy_pylon/energy_pylon_input": "energy_pylon_input",
        "energy_pylon/energy_pylon_output": "energy_pylon_output",
        "energy_pylon/energy_pylon_active_face": "energy_pylon_active_face",
    }
    yield "draconicevolution", "draconicevolution", "item", "trial", {
        "dislocator": "teleporterMKI",
        "advanced_dislocator": "teleporterMKII",
        "info_tablet": "stone_tablet",
    }


def propose(targets, sources):
    """Match explicit names in the active profile to existing members of the historical donor."""
    for namespace, donor, category, confidence, mapping in _tables():
        for stem, old_stem in sorted(mapping.items()):
            target = f"assets/{namespace}/textures/{category}/{stem}.png"
            source = f"assets/{donor}/textures/{category}s/{old_stem}.png"
            if target in targets and source in sources:
                rule = f"{donor} legacy {category} equivalent"
                yield target, source, rule, confidence
