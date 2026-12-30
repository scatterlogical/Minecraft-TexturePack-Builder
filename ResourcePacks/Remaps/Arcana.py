"""Fantasy donor families. Preserve source files, skip layered armour and unrecognised animation frames."""

DYES = ("white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue "
        "brown green red black").split()
SLOTS = ("helmet", "chestplate", "leggings", "boots")
TOOLS = ("pickaxe", "axe", "shovel", "hoe", "sword")
KITS = {
    "amethyst": "aether:armor/zanite", "black": "aether:armor/obsidian",
    "blue": "mekanismtools:lapis_lazuli/", "bronze": "mekanismtools:bronze/",
    "copper": "everythingcopper:copper", "electric": "mekanismtools:refined_glowstone/",
    "gray": "mekanismtools:steel/", "green": "mysticalagriculture:gear/imperium",
    "red": "mysticalagriculture:gear/supremium", "sapphire": "aquaculture:neptunium",
    "silver": "tools_complement:silver", "white": "aether:armor/valkyrie",
    "fire": "thermal_extra:signalum", "ice": "thermal_extra:enderium", "lightning": "thermal_extra:lumium",
}


def _path(namespace, category, leaf):
    return f"assets/{namespace}/textures/{category}/{leaf}.png"


def _donor(category, name):
    namespace, sep, leaf = name.partition(":")
    if not sep:
        namespace, leaf = "minecraft", name
    if namespace.endswith("+"):
        namespace, category = namespace[:-1], category + "s"
    return _path(namespace, category, leaf)


class _Book:
    def __init__(self, targets, sources):
        self.targets = targets
        self.sources = sources
        self.rows = {}
        self.namespace = ""

    def add(self, category, name, donor, rule="material or role"):
        target = _path(self.namespace, category, name)
        if target not in self.targets or target in self.rows:
            return
        for option in donor.split("|"):
            member = _donor(category.rstrip("s"), option)
            if member in self.sources and member != target:
                self.rows[target] = (target, member, f"{self.namespace} {rule} via {option}", "trial")
                return

    def pairs(self, category, descriptions, family=""):
        for pair in descriptions.split():
            name, _, donor = pair.partition("=")
            self.add(category, name, family + (donor or name))

    def items(self, descriptions, family=""):
        self.pairs("item", descriptions, family)

    def blocks(self, descriptions, family=""):
        self.pairs("block", descriptions, family)

    def equipment(self, prefix, kit, slots=SLOTS + TOOLS):
        parts = kit + ("" if kit.endswith("/") else "_")
        for slot in slots:
            self.add("item", prefix + "_" + slot, parts + slot, "equipment set")

    def wood(self, name, family):
        for category, roles in (("item", ("sign", "hanging_sign", "door", "boat", "chest_boat")),
                                ("block", ("log", "log_top", "planks", "leaves", "sapling",
                                           "trapdoor", "door_top", "door_bottom"))):
            for role in roles:
                self.add(category, f"{name}_{role}", f"{family}_{role}", "wood family")
        doors = {"oak": "maple", "spruce": "fir", "birch": "palm", "dark_oak": "umbran",
                 "jungle": "mahogany", "mangrove": "redwood", "cherry": "jacaranda", "acacia": "pine"}
        if family in doors:
            self.add("item", f"{name}_door", f"biomesoplenty:{doors[family]}_door", "door icon")
        for suffix in ("", "_top"):
            self.add("block", f"stripped_{name}_log{suffix}", f"stripped_{family}_log{suffix}", "wood family")

    def bow(self, name, replacement):
        frames = ["", "_pulling_0", "_pulling_1", "_pulling_2"]
        if all(_donor("item", replacement + frame) in self.sources for frame in frames):
            for frame in frames:
                self.add("item", name + frame, replacement + frame, "bow draw sequence")

    def discs(self, songs):
        artwork = "otherside mellohi strad pigstep ward 13 chirp blocks cat far mall stal wait 11".split()
        for key, source in zip(songs.split(), artwork):
            self.add("item", "music_disc_" + key, "music_disc_" + source, "disc icon")


def _neovitae(book):
    book.namespace = "neovitae"
    lookup = {}
    for source in sorted(book.sources):
        if source.startswith("assets/bloodmagic/textures/"):
            leaf = source.split("/textures/", 1)[1][:-4]
            lookup[leaf.replace("_", "")] = leaf.split("/", 1)[1]
    for target in sorted(book.targets):
        if not target.startswith("assets/neovitae/textures/"):
            continue
        path = target.split("/textures/", 1)[1][:-4]
        category, name = path.split("/", 1)
        if "outline" in name or "underlay" in name or "curios_empty" in name:
            continue
        candidate = path.removesuffix("_st") + "_s" if path.endswith("_st") else path
        candidate = lookup.get(candidate.replace("_", ""))
        if candidate:
            book.add(category, name, "bloodmagic:" + candidate, "Blood Magic member")
    book.blocks("""
        deus_ritual_stone=lightritualstone crystal_cluster=shardcluster crystal_cluster_brick=shardclusterbrick
        athanor_bottom=arc_bottom raw_spiritus_crystal=defaultcrystal hellfireforge=soul_forge
    """, "bloodmagic:")
    book.items("""
        activation_crystal_divinus=activationcrystalawakened arcane_scribe_tool=dawnscribetool
        base_sigil=blanksigil blood_lantern=bloodlamp deus_hydration_cell=hydration_cell
        deus_scribe_tool=dawnscribetool ritual_diviner_deus=ritualdivinerdawn ritual_diviner_tenebrae=ritualdivinerdusk
        sigil_blood_light=bloodlightsigil sigil_teleposition=telepositionsigil spiritus_gauge=demonwillgauge
        experience_tome=experiencebook guide_book=sanguinebook scriptura_vitae_guide_book=sanguine_scientiem_guide_book
        item_router_filter_mod=itemrouterfiltermoditems item_router_filter_tag=itemrouterfilteroredict
        ritual_designer=ritualtinkerer standard_key=standardkey base_spiritus_soul_raw=basemonstersoul
        tabula_rasa=blankslate tabula_robur=reinforcedslate tabula_animata=infusedslate tabula_aetherea=etherealslate
        tabula_spiritus=demonslate tabula_ampoule=slate_ampoule netherite_scrap_dust=sand_netherite
        hellforged_dust=sand_hellforged sigil_bound_treasures=sigilofholding
    """, "bloodmagic:")
    for rune, previous in {"acceleration": "acceleration", "capacity": "altarcapacity",
                           "capacity_augmented": "bettercapacity", "charging": "charging", "dislocation": "dislocation",
                           "efficiency": "efficiency", "orb": "orbcapacity", "sacrifice": "sacrifice",
                           "sacrifice_self": "selfsacrifice", "speed": "speed"}.items():
        for tier, suffix in (("", ""), ("2_", "2")):
            book.add("block", "rune_" + tier + rune, f"bloodmagic:{previous}rune{suffix}", "altar rune")
    for spirit, aspect in (("invictus", "steadfast"), ("nihilum", "corrosive"), ("raw", "raw"),
                           ("ruina", "destructive"), ("vindicta", "vengeful")):
        suffix = "" if aspect == "raw" else "_" + aspect
        abbrev = suffix[:2]
        for face in ("side", "front", "top"):
            for light in (("",) if face == "top" else ("", "_lit")):
                book.add("block", f"athanor_{face}_{spirit}{light}", f"bloodmagic:arc_{face}{abbrev}{light}")
        for size in ("petty", "lesser", "common", "greater", "grand"):
            book.add("item", f"spiritus_gem_{size}_{spirit}", f"bloodmagic:soulgem{size}{suffix}")
        for part in ("axe", "pickaxe", "scythe", "shovel", "sword"):
            blade = "_activated" if part == "sword" else ""
            book.add("item", f"sentient_{part}{suffix and '_' + spirit}", f"bloodmagic:soul{part}{suffix}{blade}")
        book.add("item", "base_spiritus_soul_" + spirit, "bloodmagic:basemonstersoul" + suffix)
        book.add("item", f"spiritus_{spirit}_catalyst", f"bloodmagic:{aspect}catalyst")
        book.add("item", f"spiritus_{spirit}_shard", f"bloodmagic:{aspect}crystal")
    for state in ("activated", "deactivated"):
        book.add("item", f"sentient_sword_{state}", f"bloodmagic:soulsword_{state}")
    book.blocks("""
        blood_stained_glass=red_stained_glass blood_stained_glass_pane_top=red_stained_glass_pane_top
        hellforged_block=thermal_extra:dragonsteel_block sanguine_deus_block=silentgems:ruby_block
        sands_of_vitae=red_sand pillar_base=chisel:block/stone pillar_mid=chisel:pillar/stone
    """)
    book.items("""
        animated_spiritus=nether_star blood_pearl=evilcraft:blood_pearl_of_teleportation
        frozen_marrow_shard=prismarine_shard
        boss_key=twilightforest+:towerKey demonite_trim_ingot=thermal_extra:dragonsteel_ingot
        ectoplasmic_residue=ghast_tear tainted_flesh=rotten_flesh permafrost_core=heart_of_the_sea
        raw_crystal_shard=amethyst_shard training_bracelet=aether:accessories/iron_ring
        blight_marrow=wither_rose blood_sweat_and_tears=bhc:red_heart
    """)


def _ice_and_fire(book):
    book.namespace = "iceandfire"
    for colour, kind in KITS.items():
        if colour not in ("fire", "ice", "lightning"):
            book.equipment("armor_" + colour, kind, SLOTS)
        else:
            book.equipment("dragonsteel_" + colour, kind)
            book.add("item", f"dragonsteel_{colour}_ingot", "thermal:" + kind.split(":")[1] + "_ingot")
            book.add("block", f"dragonsteel_{colour}_block", "alltheores:" + kind.split(":")[1] + "_block")
            for weapon in ("sword", "axe"):
                book.add("item", f"dragonsteel_{colour}_{weapon}_icon", kind + "_" + weapon)
    for colour, kit in {"blue": "aether:armor/neptune", "bronze": "tools_complement:bronze",
                        "purple": "mekanismtools:refined_obsidian/", "red": "thermal_extra:signalum",
                        "green": "everythingcopper:weathered_copper", "deepblue": "mekanismtools:lapis_lazuli/",
                        "teal": "thermal_extra:enderium"}.items():
        book.equipment("tide_" + colour, kit, SLOTS)
    for prefix, kit in (("deathworm_red", "aether:armor/phoenix"), ("deathworm_white", "tools_complement:tin"),
                        ("deathworm_yellow", "allthemodium:allthemodium"),
                        ("forest_troll_leather", "mysticalagriculture:gear/prudentium"),
                        ("mountain_troll_leather", "tools_complement:invar"),
                        ("frost_troll_leather", "mekanismtools:osmium/"), ("sheep", "aether:armor/valkyrie")):
        book.equipment(prefix, kit, SLOTS)
    book.equipment("dragon", "thermal_extra:dragonsteel", TOOLS)
    book.bow("dragonbone_bow", "mysticalagriculture:gear/awakened_supremium_bow")
    for colour, gem in zip("amethyst black blue bronze copper electric gray green red sapphire silver white".split(),
                           "iolite black_diamond kyanite citrine carnelian heliodor alexandrite moldavite ruby "
                           "sapphire silver white_diamond".split()):
        book.add("block", "dragonscale_" + colour, f"silentgems:{gem}_block")
        book.add("item", "scales_" + colour, "silentgems:" + ("silver_nugget" if gem == "silver" else gem))
    for colour, gem in zip("blue bronze deepblue green purple red teal".split(),
                           "sapphire topaz kyanite peridot ammolite ruby turquoise".split()):
        book.add("block", "serpentscale_" + colour, f"silentgems:{gem}_block")
        book.add("item", "sea_serpent_scales_" + colour, f"silentgems:{gem}")
    for element, colour, power, tile in (("fire", "red", "inferno", "red_nether_bricks"),
                                         ("ice", "blue", "lunar", "prismarine_bricks"),
                                         ("lightning", "yellow", "lightning", "end_stone_bricks")):
        book.add("item", f"{element}_dragon_heart", f"bhc:{colour}_heart")
        book.add("item", f"summon_crystal_{element}", f"apotheosis+:gems/{power}")
        book.add("block", f"dragonforge_{element}_brick", tile)
    book.wood("dreadwood", "dark_oak")
    book.blocks("dreadwood_leaves=biomesoplenty:umbran_leaves")
    book.blocks("""
        ash=basalt_side burnt_torch=torch chared_cobblestone=blackstone chared_dirt=soul_soil
        chared_gravel=gravel chared_stone=polished_blackstone crackled_cobblestone=cobbled_deepslate
        crackled_stone=cracked_stone_bricks crackled_log=dark_oak_log crackled_dirt=coarse_dirt
        frozen_cobblestone=blue_ice frozen_stone=packed_ice frozen_grass_side=grass_block_snow
        frozen_grass_top=snow frozen_sand=white_concrete_powder frozen_dirt=powder_snow frozen_gravel=calcite
        dragon_bone_block=bone_block_top dragon_bone_block_side=bone_block_side dragon_ice=ice
        dread_spawner=spawner dread_stone=deepslate dread_stone_blank=polished_deepslate
        dread_stone_bricks=deepslate_bricks dread_stone_bricks_chiseled=chiseled_deepslate
        dread_stone_bricks_cracked=cracked_deepslate_bricks dread_stone_bricks_mossy=mossy_stone_bricks
        dread_stone_face=chisel:bevel_creeper/deepslate dread_stone_tile=deepslate_tiles dread_torch=soul_torch
        fire_lily=biomeswevegone:red_orchid frost_lily=biomeswevegone:cyan_tulip
        lightning_lily=biomeswevegone:yellow_tulip graveyard_soil=soul_sand
        lectern=lectern_base lectern_side lectern_top copper_pile=copper_block goldpile=gold_block
        silverpile=silentgems:silver_block lightning_stone=glowstone nest=hay_block_top
    """)
    book.items("""
        dragon_sword_icon=thermal_extra:dragonsteel_sword dragon_sword_fire=aether:weapons/flaming_sword
        dragon_sword_fire_icon=aether:weapons/flaming_sword dragon_sword_ice=ae2:certus_quartz_sword
        dragon_sword_ice_icon=ae2:certus_quartz_sword dragon_sword_lightning=aether:weapons/lightning_sword
        dragon_sword_lightning_icon=aether:weapons/lightning_sword raw_silver=silentgems:raw_silver
        sapphire=silentgems:sapphire amythest_gem=amethyst_shard dragonbone=bone dragonbone_arrow=arrow
        dragon_debug_stick=debug_stick dragon_stick=stick dragon_stick_ice=breeze_rod dragon_stick_fire=blaze_rod
        dragon_stick_lightning=ars_nouveau:wand dragon_horn=goat_horn dragon_flute=goat_horn
        diamond_hippogryph_armor=diamond_horse_armor iron_hippogryph_armor=iron_horse_armor
        gold_hippogryph_armor=golden_horse_armor netherite_hippogryph_armor=netherite_horse_armor
        bestiary=ars_nouveau:worn_notebook chain=iron_chain chain_link=iron_nugget
        cockatrice_eye=spider_eye cyclops_eye=ender_eye dread_key=twilightforest+:towerKey
        dread_knight_sword=twilightforest+:knightlySword dread_queen_sword=allthemodium:unobtainium_sword
        dread_queen_staff=mysticalagriculture:gear/awakened_supremium_staff
        dread_queen_staff_icon=mysticalagriculture:gear/awakened_supremium_staff
        dread_sword=mekanismtools:refined_obsidian/sword dread_shard=echo_shard
        ectoplasm=ghast_tear ghost_cream=magma_cream ghost_ingot=tools_complement:silver_ingot|silentgems:silver_ingot
        ghost_sword=aether:weapons/holy_sword hippogryph_egg=egg hippogryph_sword=aether:weapons/gravitite_sword
        hydra_heart=bhc:green_heart hydra_venom=fermented_spider_eye ice_stew=silentgems:fishy_stew
        fire_stew=silentgems:meaty_stew frost_stew=rabbit_stew lightning_stew=suspicious_stew
        fire_dragon_meat=beef ice_dragon_meat=cod lightning_dragon_meat=porkchop
        fire_dragon_blood=dragon_breath ice_dragon_blood=honey_bottle lightning_dragon_blood=experience_bottle
        jar=glass_bottle leather lich_staff=twilightforest+:scepterTwilight manuscript=paper
        pixie_dust=glowstone_dust pixie_wand=ars_nouveau:dominion_wand pixie_wings=ars_nouveau:wilden_wing
        siren_tear=ghast_tear stymphalian_bird_feather=feather amphithere_feather=aether:accessories/golden_feather
        dragon_meal=bone_meal rotten_egg=brown_egg tide_trident=trident troll_tusk=ars_nouveau:wilden_horn
        sea_serpent_tooth=ars_nouveau:wilden_spike wither_shard=nether_star witherbone=bone
        shiny_scales=prismarine_crystals troll_leather_mountain=rabbit_hide
        troll_leather_frost=twilightforest+:alphaFur deathworm_egg=turtle_egg deathworm_egg_giant=sniffer_egg
    """)


def _twilight(book):
    book.namespace = "twilightforest"
    woods = {"canopy": "jungle", "dark": "dark_oak", "mining": "acacia", "sorting": "spruce",
             "transformation": "cherry", "time": "birch", "twilight_oak": "oak", "mangrove": "mangrove"}
    for species, donor in woods.items():
        stems = {"dark": "darkwood", "mining": "mine", "sorting": "sort", "transformation": "trans"}
        stem = stems.get(species, species)
        book.wood(species, donor)
        book.add("block", f"wood/trapdoor/{stem}_trapdoor", f"{donor}_trapdoor")
        book.add("block", f"wood/door/{stem}_lower", f"{donor}_door_bottom")
        book.add("block", f"wood/door/{stem}_upper", f"{donor}_door_top")
        for index, pattern in enumerate(("smooth", "large", "paneling", "crude_paneling")):
            book.add("block", f"wood/planks_{stem}_{index}", f"chisel:{pattern}/{donor}_planks|{donor}_planks")
    for level in range(1, 4):
        for device in ("antibuilder", "antibuilt", "builder", "builder_timeout", "firejet", "ghasttrap",
                       "ghasttraplid", "lock", "reactor", "reappearing", "smoker", "vanish"):
            for power in ("_off", "_on", ""):
                for variant in (1, 2):
                    name = f"towerdev_{device}{power}"
                    original = name + "_off" if not power and device in ("firejet", "smoker") else name
                    book.add("block", f"tower_device_level_{level}/{name}_{variant}", "twilightforest+:" + original,
                             "classic tower device")
    book.blocks("""
        jar_side=fireflyjar_side firefly_jar_cork=fireflyjar_cork cicada_jar_cork=fireflyjar_cork jar_top=fireflyjar_top
        nagastone_tip_up=nagastone_top_tip nagastone_tip_down=nagastone_bottom_tip
        nagastone_pillar_end=nagastone_cross_section nagastone_pillar_side=nagastone_long_side
        cracked_towerwood=towerwood_cracked towerwood=towerwood_planks cracked_towerwood_alt=towerwood_alt
        encased_towerwood=towerwood_encased infested_towerwood=towerwood_infested mossy_towerwood=towerwood_mossy
        weathered_deadrock=deadrock_surface mushgloom_head=mushgloom pedestal/top=pedestal_top
    """, "twilightforest+:")
    book.blocks("""
        huge_lily_pad=huge_lilypad huge_water_lily=huge_waterlily
    """, "twilightforest:")
    for i in range(4):
        book.add("block", f"huge_lily_pad_{i}", f"twilightforest:huge_lilypad_{i}")
        book.add("block", "wood/bookshelf_canopy" + (f"_{i}" if i else ""), "quark:jungle_bookshelf")
    for role in ("empty", "occupied", "top", "side"):
        book.add("block", "wood/chiseled_canopy_bookshelf_" + role, "chiseled_bookshelf_" + role)
    for colour in ("orange", "pink", "green", "blue", "violet"):
        book.add("block", colour + "_force_field", ("purple" if colour == "violet" else colour) + "_stained_glass")
    for name, donor in (("cracked", "cracked_stone_bricks"), ("mossy", "mossy_stone_bricks"),
                        ("worn", "stone_bricks"), ("thick", "chisel:solid_bricks/stone")):
        for suffix in ("", "_stairs"):
            book.add("block", f"{name}_castle_brick{suffix}", donor)
    for name, donor in (("iron", "iron"), ("gold", "gold"), ("copper", "copper")):
        book.add("item", f"{name}_berry", f"tinker+:oreberries/oreberry_{donor}")
        for suffix in ("", "_ripe"):
            book.add("block", f"{name}_oreberry{suffix}", f"tinker+:crops/berry_{donor}{suffix}_fancy")
    for colour, fruit in (("blue", "blueberry"), ("black", "blackberry"), ("rasp", "raspberry"),
                          ("malo", "cranberry"), ("dusk", "elderberry"), ("sky", "blueberry"),
                          ("blight", "blackberry"), ("sting", "raspberry")):
        book.add("item", colour + "berry", "croptopia:" + fruit)
        for stage, suffix in ((2, ""), (3, "_ripe")):
            book.add("block", f"{colour}berry_bush{suffix}", f"croptopia:{fruit}_crop_stage{stage}")
    book.blocks("""
        stone_tiles=_bdc/stone_tiles stone_tiles_mossy=mossy_stone_bricks stone_tiles_weathered=cracked_stone_bricks
        stone_pillar_side=chisel:pillar/stone stone_pillar_end=chisel:pillar/stone_top
        nagastone_bare=stone nagastone_bare_mossy=mossy_cobblestone nagastone_bare_weathered=andesite
        bold_castle_brick_tile=chisel:tiles_medium/stone bold_castle_brick_pillar_end=quartz_pillar_top
        bold_castle_brick_pillar_side=quartz_pillar encased_castle_brick_pillar_end=chisel:pillar/diorite_top
        encased_castle_brick_pillar_side=chisel:pillar/diorite castle_brick_stairs=stone_bricks
        castle_roof_tile=deepslate_tiles mazestone_large_brick=chisel:solid_bricks/andesite
        twisted_stone_side=chisel:twist/stone twisted_stone_end=chisel:twist/andesite
        carminite_block=silentgems:ruby_block steeleaf_block=silentgems:peridot_block
        fiery_block=thermal_extra:dragonsteel_block ironwood_block=mekanism:block_steel
        arctic_fur_block=white_wool boss_spawner=apotheosis+:boss_spawner sinister_spawner=spawner
        mangrove_root=mangrove_roots snow_overhang=snow moss_overhang=moss_block
        cinder_log=dark_oak_log cinder_log_top=dark_oak_log_top maze_slime_block=slime_block
        experiment115/experiment115_bottom=cake_bottom experiment115/experiment115_inner=minecraft+:cake_inner
        experiment115/experiment115_side=cake_side experiment115/experiment115_top=cake_top
        rope=farmersdelight:rope uberous_soil=farmland_moist wrought_iron=iron_block
        ladder_iron=immersiveengineering:metal_decoration/metal_ladder hedge_rose=rose_bush_top
        fluffy_cloud=aether:natural/cold_aercloud rainy_cloud=aether:natural/blue_aercloud snowy_cloud=powder_snow
    """)
    book.items("""
        hydra_trophy lich_trophy naga_trophy ur_ghast_trophy borer_essence ore_meter knightmetal_ring
        gold_minotaur_axe=minotaurAxe ender_bow=enderbow_standby
    """, "twilightforest+:")
    for i in range(3):
        book.add("item", f"ender_bow_pulling_{i}", f"twilightforest+:enderbow_pulling_{i}")
    book.bow("triple_bow", "mysticalagriculture:gear/tertium_bow")
    book.bow("seeker_bow", "mysticalagriculture:gear/imperium_bow")
    book.items("""
        diamond_minotaur_axe=diamond_axe red_thread=ars_nouveau:thread_immolation
        monster_jerky=tinker+:food/jerky_monster meef_jerky=croptopia:pork_jerky venison_jerky=croptopia:beef_jerky
        cod_jerky=thermal_extra:cod_jerky salmon_jerky=thermal_extra:salmon_jerky
        tanned_leather=leather treated_leather=rabbit_hide moss_soup=mushroom_stew
        magic_beans=croptopia:greenbean map_display=map tf_banner_pattern=globe_banner_pattern
        maze_slime_ball=slime_ball gelatinous_slime_drop=tinker+:materials/slimecrystal_blue
        gelatinous_maze_slime_drop=magma_cream
        exanimate_powder=blaze_powder exanimate_flames=fire_charge emperors_cloth=silentgems:fluffy_fabric
        wrought_iron_bar=tfc+:metal/ingot/wrought_iron travellers_goggles=create:goggles
        travellers_wings=elytra travellers_wings_broken=broken_elytra
    """)
    book.discs("findings home maker motion radiance steps superstitious thread wayfarer")


def _gear(book):
    book.namespace = "silentgear"
    for role, pattern in {"axe": "axe", "arrow": "arrowhead", "binding": "binding", "excavator": "excavator",
                          "dagger": "knifeblade", "sword": "swordblade", "hammer": "hammerhead",
                          "rod": "rod", "fletching": "fletching", "pickaxe": "pickaxe",
                          "shovel": "shovel", "sickle": "scythe", "machete": "largeblade",
                          "shield": "sign", "prospector_hammer": "hammerhead", "tip": "spike",
                          "grip": "largerod", "cord": "bowstring"}.items():
        book.add("item", "blueprint_" + role, "tinker+:materials/pattern_" + pattern, "tool pattern")
    for metal, donor in (("azure_electrum", "thermal:enderium"), ("azure_silver", "thermal:tin"),
                         ("crimson_iron", "thermal:signalum"), ("crimson_steel", "thermal_extra:dragonsteel"),
                         ("blaze_gold", "thermal:lumium"), ("tyrian_steel", "thermal_extra:abyssal")):
        for role in ("ingot", "dust", "nugget", "block"):
            book.add("block" if role == "block" else "item", f"{metal}_{role}", f"{donor}_{role}")
        if donor.startswith("thermal:"):
            book.add("block", f"{metal}_block", donor.replace("thermal:", "alltheores:") + "_block")
    book.blocks("""
        alloy_forge_bottom=furnace_top alloy_forge_front=blast_furnace_front alloy_forge_side=blast_furnace_side
        alloy_forge_top=blast_furnace_top glass_small=glass gear_smithing_table_bottom=smithing_table_bottom
        gear_smithing_table_side=smithing_table_side gear_smithing_table_front=smithing_table_front
        gear_smithing_table_top=smithing_table_top bort_block=silentgems:black_diamond_block
        bort_ore=coal_ore deepslate_bort_ore=deepslate_coal_ore raw_azure_silver_block=alltheores:raw_silver_block
        raw_crimson_iron_block=raw_iron_block stone_torch=torch netherwood_charcoal_block=coal_block
        salvager_side=apotheosis+:salvaging_table_side salvager_top=apotheosis+:salvaging_table_top
    """)
    book.items("""
        netherwood_charcoal=charcoal netherwood_stick=stick bort=silentgems:black_diamond
        crude_knife=tfc+:metal/knife/copper crude_hammer=tfc+:metal/hammer/copper
        blueprint=tinker+:materials/blank_pattern blueprint_paper=paper blueprint_book_pages=book
        crushed_shulker_shell=shulker_shell diamond_shard=prismarine_crystals emerald_shard=silentgems:peridot
        nether_banana=croptopia:banana golden_nether_banana=pamhc2foodextended:goldenbananaitem
        fluffy_string=string fluffy_feather=feather fluffy_seeds=silentgems:fluffy_puff_seeds
        flax_seeds=actuallyadditions+:itemFlaxSeed flax_fiber=ars_nouveau:magebloom_fiber
        fine_silk_cloth=silentgems:fluffy_fabric leather_scrap=rabbit_hide sinew=botania+:manaString
        blazing_dust=blaze_powder glowing_dust=glowstone_dust glittery_dust=apotheosis+:gem_dust
        magnetic_upgrade=draconicevolution+:magnetWyvern guide_book=apotheosis+:book material_book=book
        pebble=flint raw_azure_silver=silentgems:raw_silver raw_crimson_iron=raw_iron
        azure_silver_chunks=alltheores:raw_silver crimson_iron_chunks=raw_iron
        coating_smithing_template=netherite_upgrade_smithing_template rough_rod=stick
        mixed_fabric=immersiveengineering:material_hemp_fabric nether_star_fragment=apotheosis+:luminous_crystal_shard
    """)
    book.namespace = "sgearmetalworks"
    for name, part in (("boot_plates", "boots"), ("helmet_plates", "helmet"), ("leggings_plates", "leggings"),
                       ("chestplate_plates", "chestplate")):
        book.add("item", f"silentgear/{name}_cast", f"tinker+:materials/armorcast_{part}")
    for name, part in (("dagger_blade", "knifeblade"), ("katana_blade", "swordblade"), ("mace_core", "hammerhead"),
                       ("machete_blade", "largeblade"), ("prospector_hammer_head", "hammerhead"),
                       ("shield_plate", "largeplate"), ("sickle_blade", "scythe"), ("spear_tip", "arrowhead"),
                       ("tip", "chisel"), ("paxel_head", "broadaxe")):
        book.add("item", f"silentgear/{name}_cast", f"tinker+:materials/cast_{part}")
    book.items("uru_metal_ingot=thermal_extra:shellite_ingot uru_metal_nugget=thermal_extra:shellite_nugget")


def _ars(book):
    book.namespace = "ars_nouveau"
    for colour in DYES:
        book.add("item", "sbn/spellbook_" + colour, "ars_nouveau:spellbook_" + colour, "spellbook colour")
    book.items("""
        aerial=glide aquatic_f=aquatic arc_projectile=projectile blank_book_thread=blank_thread bubble_shield=shield
        carian_phalanx=pierce cauterize=heal chaining=split charm=wixie_charm conflagrate=ignite
        contingency_blink=blink contingency_death=thread_undying contingency_fall=slowfall
        contingency_fire=flare contingency_heal=thread_life_drain contingency_health=thread_warding
        contingency_time=rewind discharge=lightning end_fiber=magebloom_fiber envenom=hex feed=harvest
        fiery=fire_essence filter_allow=allow_scroll filter_deny=deny_scroll homing_projectile=pierce_arrow
        lay_on_hands=mendosteen_pod life_link=thread_life_drain missile=amplify_arrow mist=evaporate
        nullify=dispel overhead=orbit phantom_grasp=phantom_block pickup_fluid=pickup place_fluid=conjure_water
        plow=raise_earth poison_spores=snare propagator_arc=burst propagator_homing=sensitive rage=strength
        ray=light reverse_direction=rotate ride=interact ritual_archwood_forest=ritual_forestation
        ritual_archwood_island=ritual_conjure_island_plains ritual_attraction=ritual_gravity
        ritual_detection=ritual_scrying ritual_pollination=ritual_flowering ritual_repulsion=ritual_challenge
        ritual_squirrels=ritual_animal_summon ritual_tesla=ritual_moonfall scroll_runes=scroll_inscribed
        shuffle=randomize slip_feet=underfoot spark=firework summon=summon_decoy
        teleport=blink thread_air_focus=thread_feather
        thread_earth_focus=thread_depths thread_fire_focus=thread_immolation thread_knockback=thread_gliding
        thread_scritchance=thread_high_step thread_scritdamage=thread_spellpower thread_shaper_focus=thread_repairing
        thread_summon_focus=thread_wixie thread_water_focus=thread_chilling thread_wild_magic=thread_magic_capacity
        trail=linger undead=summon_undead water_jet=splash_flask_cannon
    """, "ars_nouveau:")
    book.blocks("""
        advanced_prism=spell_prism_target alteration_apparatus=alteration_table fluid_jar=potion_jar
        fluid_sourcelink=alchemical_sourcelink mana_relay=source_relay mana_splitter=source_splitter
        source_condenser=source_jar runes/rune_necromancy=runes/rune_conjuration
    """, "ars_nouveau:")
    book.blocks("log_oak_top=oak_log_top")
    # Assign the light, medium and heavy silhouettes separately. Preserve the donor's complete four-piece icon set.
    schools = {
        "air": ("white", "tools_complement:tin", "aether:armor/valkyrie", "mekanismtools:osmium/"),
        "aqua": ("blue", "mekanismtools:lapis_lazuli/", "aether:armor/neptune", "aquaculture:neptunium"),
        "earth": ("green", "mysticalagriculture:gear/prudentium", "mysticalagriculture:gear/imperium",
                  "everythingcopper:oxidized_copper"),
        "fire": ("red", "mysticalagriculture:gear/supremium", "aether:armor/phoenix", "thermal_extra:signalum"),
        "cinder": ("gray", "tools_complement:lead", "aether:armor/obsidian", "mekanismtools:steel/"),
        "elemancer": ("purple", "aether:armor/zanite", "allthemodium:unobtainium", "thermal_extra:abyssal"),
        "lava": ("orange", "mysticalagriculture:gear/tertium", "everythingcopper:copper",
                 "mysticalagriculture:gear/awakened_supremium"),
        "mire": ("lime", "mysticalagriculture:gear/inferium", "everythingcopper:weathered_copper",
                 "allthemodium:vibranium"),
        "silt": ("brown", "tools_complement:bronze", "mekanismtools:bronze/", "tools_complement:constantan"),
        "tempest": ("cyan", "thermal_extra:enderium", "diamond", "thermal_extra:soul_infused"),
        "vapor": ("light_blue", "tools_complement:silver", "tools_complement:nickel", "tools_complement:invar"),
    }
    for i, (family, (colour, light, medium, heavy)) in enumerate(schools.items()):
        book.namespace = "ars_elemental" if family in ("air", "aqua", "earth", "fire") else "ars_elemancy"
        for kit, names in ((light, ("hood", "tunic", "pants", "shoes")),
                           (medium, ("hat", "robes", "leggings", "boots")),
                           (heavy, ("helmet", "chestplate", "leggings_heavy", "boots_heavy"))):
            for role, slot in zip(names, SLOTS):
                source = kit + ("" if kit.endswith("/") else "_") + slot
                book.add("item", f"{family}_{role}", source, "elemental equipment icon")
        element = "water" if family == "aqua" else family
        book.add("item", element + "_caster_tome", "ars_nouveau:spellbook_" + colour)
        book.add("item", element + "_focus", f"botania+:rune{i}")
        book.add("item", element + "_essence", f"ars_nouveau:{element}_essence")
        book.add("item", "lesser_" + element + "_focus", "ars_nouveau:" + element + "_essence")
        ring = ("auraRing", "waterRing", "miningRing", "thorRing", "lokiRing", "manaRing", "odinRing", "pixieRing",
                "magnetRing", "aesirRing", "reachRing")[i]
        book.add("item", element + "_bangle", "botania+:" + ring)
    book.items("""
        cinder_essence=mysticalagriculture:essence/coal_essence lava_essence=mysticalagriculture:essence/fire_essence
        elemancer_essence=ars_nouveau:manipulation_essence mire_essence=mysticalagriculture:essence/nature_essence
        silt_essence=mysticalagriculture:essence/dirt_essence tempest_essence=mysticalagriculture:essence/air_essence
        vapor_essence=mysticalagriculture:essence/water_essence ritual_aquatic_summon=ars_nouveau:ritual_wilden_summon
    """)
    book.namespace = "ars_elemental"
    book.items("""
        anima_caster_tome=spellbook_magenta manipulation_caster_tome=spellbook_purple blank_thread
        thread_shock=thread_heights thread_spore=thread_whirlisprig thread_summon=thread_starbuncle
        flashpine_pod=blazing_archfruit_pod firenando_charm=alakarkinos_charm flashjack_charm=starbuncle_charm
        siren_charm=whirlisprig_charm mark_of_mastery=annotated_codex necrotic_focus=summon_focus
    """, "ars_nouveau:")
    book.items("""
        caster_bag=silentgems:gem_bag curio_bag=botania+:flowerBag spell_horn=goat_horn anima_bangle=botania+:manaRing
        base_bangle=actuallyadditions:ring summon_bangle=botania+:auraRingGreater
    """)
    book.blocks("""
        archwood_log_top stripped_archwood_log_top
        acc_prism=spell_prism arc_prism=spell_prism_target dec_prism=void_prism rainbow_prism=spell_prism
        spell_prism_base=arcane_core spell_mirror=mirrorweave
    """, "ars_nouveau:")
    for i in range(4):
        suffix = "" if i == 0 else "_" + str(i)
        book.add("block", "stripped_yellow_archwood_log" + suffix, "biomesoplenty:stripped_palm_log")
        book.add("block", f"archfruit/flashing_archfruit_pod_{i}", f"ars_nouveau:archfruit/blazing_archfruit_pod_{i}")
    book.namespace = "ars_additions"
    book.items("""
        advanced_dominion_wand=dominion_wand ancient_codex_entry=annotated_codex codex_entry=blank_parchment
        fall_prevention_charm=thread_feather glyph_mark=name glyph_recall=blink glyph_retaliate=harm
        imbued_spell_parchment=scroll_inscribed lost_codex_entry=tattered_tome ritual_locate_structure=ritual_scrying
        thread_reach=thread_high_step warp_index=worn_notebook wither_protection_charm=thread_undying
    """, "ars_nouveau:")
    book.items("""
        archwood_lantern=lantern golden_lantern=lantern soul_magelight_lantern=soul_lantern
        handy_haversack=botania+:flowerBag handy_haversack_filled=silentgems:gem_bag
    """)
    book.blocks("""
        archwood_chain=iron_chain source_spawner=spawner warp_nexus=ars_nouveau:source_warp
        polished_sourcestone_door_top=iron_door_top polished_sourcestone_door_bottom=iron_door_bottom
        polished_sourcestone_trapdoor=iron_trapdoor magebloom_carpet=purple_wool
    """)
    for name in ("sourcestone", "polished_sourcestone"):
        material = "stone" if name == "sourcestone" else "diorite"
        for role, pattern in (("", "cracked"), ("_large_bricks", "cracked_bricks"),
                              ("_small_bricks", "chaotic_bricks")):
            book.add("block", "cracked_" + name + role, f"chisel:{pattern}/{material}")
    book.namespace = "allthearcanistgear"
    for metal, colour in (("allthemodium", "yellow"), ("unobtainium", "purple"), ("vibranium", "green")):
        for suffix, slot in zip(("hat", "robes", "leggings", "boots"), SLOTS):
            book.add("item", metal + "_" + suffix, "allthemodium:" + metal + "_" + slot)
        book.add("item", metal + "_spell_book", "ars_nouveau:spellbook_" + colour)
    book.items("""
        creative_spell_book=spellbook_magenta thread_flight=thread_gliding thread_spectral_sight=thread_heights
        thread_truesight=thread_depths thread_vitality=thread_undying
    """, "ars_nouveau:")
    book.namespace = "ars_technica"
    book.items("""
        calibrated_precision_mechanism=create:precision_mechanism giant_experience_gem=ars_nouveau:experience_gem
        gargantuan_experience_gem=ars_nouveau:greater_experience_gem glyph_apply=ars_nouveau:interact
        glyph_carve=ars_nouveau:cut glyph_insert=ars_nouveau:place_block glyph_superheat=ars_nouveau:smelt
        glyph_telefeast=ars_nouveau:harvest runic_spanner=create:wrench spy_monocle=create:goggles
        thread_pressure=ars_nouveau:thread_high_step transmutation_focus=ars_nouveau:shapers_focus
    """)
    book.blocks("arcane_axis=create:axis ars_nouveau_axis=create:axis precise_relay=ars_nouveau:source_relay")
    book.namespace = "starbunclemania"
    book.items("""
        blank_parchment drygmy=familiar_drygmy fluid_scroll=scroll_inscribed
        fluid_scroll_allow=allow_scroll fluid_scroll_deny=deny_scroll glass_shades=starbuncle_shades
        starbuncle=familiar_starbuncle whirlisprig=familiar_whirlisprig
    """, "ars_nouveau:")
    book.blocks("stonecutter_side stonecutter_top wixie_cutting_board=farmersdelight:cutting_board")


def _compasses(book):
    # Only complete 32-frame item sequences. Keep static bases and uncommon frame layouts as supplied.
    for namespace, stem in (("explorerscompass", "explorerscompass"), ("ars_additions", "wayfinder/wayfinder"),
                            ("occultism", "vitality_compass/compass"), ("deeperdarker", "ancient_compass")):
        book.namespace = namespace
        frames = [(f"{stem}_{i:02d}", f"naturescompass:naturescompass_{i:02d}") for i in range(32)]
        if all(_path(namespace, "item", name) in book.targets and _donor("item", art) in book.sources
               for name, art in frames):
            for name, art in frames:
                book.add("item", name, art, "compass needle sequence")


def _apothic(book):
    book.namespace = "apothic_enchanting"
    shelves = {
        "basic_bookshelf": "bookshelf", "beeshelf": "quark:birch_bookshelf", "hellshelf": "quark:crimson_bookshelf",
        "seashelf": "quark:warped_bookshelf", "endshelf": "quark:ancient_bookshelf",
        "deepshelf": "quark:dark_oak_bookshelf", "geode_shelf": "quark:blossom_bookshelf",
        "glowing_hellshelf": "quark:acacia_bookshelf", "heart_seashelf": "quark:mangrove_bookshelf",
        "crystal_seashelf": "quark:azalea_bookshelf", "melonshelf": "quark:jungle_bookshelf",
        "draconic_endshelf": "quark:spruce_bookshelf", "pearl_endshelf": "quark:cherry_bookshelf",
    }
    for shelf, donor in shelves.items():
        for suffix in ("", "_2", "_3"):
            book.add("blocks", shelf + suffix, donor, "bookshelf finish")
    for side in ("empty", "occupied", "side", "top"):
        book.add("blocks", "filtering_shelf/" + side, "chiseled_bookshelf_" + side)
    for prefix, wood in (("library", "spruce"), ("ender_library", "warped")):
        for pos in ("side", "side2", "bottom", "top"):
            book.add("blocks", f"{prefix}/{pos}", wood + "_planks")
        book.add("blocks", f"{prefix}/books", "quark:" + wood + "_bookshelf")
    book.pairs("blocks", """
        tables/bottom=enchanting_table_bottom tables/apothic_side=enchanting_table_side
        tables/apothic_top=enchanting_table_top tables/raven_side=apotheosis+:reforging/table_side
        tables/raven_top=apotheosis+:reforging/table_top
    """)
    book.pairs("items", """
        tome=apotheosis+:book ender_lead=lead inert_trident=trident prismatic_web=string
        disks/arcana=apotheosis+:disks/flash disks/eterna=apotheosis+:disks/glimmer
        disks/quanta=apotheosis+:disks/shimmer
    """)
    tome_names = ("archers boots chestplates extraction fishers helmets improved_scrapping leggings "
                  "miners others scrapping weaponry").split()
    for name, colour in zip(tome_names, "lime gray blue magenta cyan yellow pink black brown white green red".split()):
        book.add("items", f"tomes/{name}", "ars_nouveau:spellbook_" + colour, "enchanted tome")


def _forbidden(book):
    book.namespace = "forbidden_arcanus"
    for wood, donor in (("aurum", "birch"), ("edelwood", "dark_oak"), ("arcane_edelwood", "warped"),
                        ("fungyss", "crimson"), ("deorum", "iron")):
        book.wood(wood, donor)
    book.blocks("""
        arcane_crystal_block=ars_nouveau:source_gem_block arcane_polished_darkstone=chisel:ornate/deepslate
        arcane_polished_darkstone_pillar=chisel:pillar/blackstone
        arcane_polished_darkstone_pillar_side=chisel:pillar/deepslate
        arcane_polished_darkstone_pillar_top=chisel:pillar/deepslate_top
        arcane_polished_darkstone_rod_side=polished_basalt_side arcane_polished_darkstone_rod_top=polished_basalt_top
        aurum_leaves=biomesoplenty:yellow_maple_leaves nuggety_aurum_leaves=biomesoplenty:orange_maple_leaves
        chiseled_arcane_polished_darkstone=chiseled_deepslate chiseled_polished_darkstone=chiseled_polished_blackstone
        cracked_polished_darkstone_bricks=cracked_polished_blackstone_bricks cut_soulless_sandstone_side=cut_sandstone
        cut_soulless_sandstone_top=sandstone_top dark_rune_block=ars_nouveau:runes/rune_manipulation
        dark_runic_glass=black_stained_glass darkstone=blackstone deorum_block=gold_block deorum_chain=golden_chain
        deorum_glass=yellow_stained_glass edelwood_ladder=ladder edelwood_log/edelwood_log=dark_oak_log
        edelwood_log/edelwood_log_top=dark_oak_log_top edelwood_log/edelwood_log_inside=stripped_dark_oak_log
        edelwood_log/edelwood_log_leaves=biomesoplenty:dead_leaves fungyss_block=warped_wart_block
        fungyss_block_inside=mushroom_block_inside fungyss_stem=warped_stem fungyss_stem_top=warped_stem_top
        gilded_chiseled_polished_darkstone=chisel:ornate/stone gilded_darkstone=gilded_blackstone
        growing_edelwood=biomesoplenty:dead_sapling magical_dirt=coarse_dirt magical_farmland=farmland
        magical_farmland_moist=farmland_moist obsidiansteel_block=mekanism:block_refined_obsidian
        polished_darkstone=polished_blackstone polished_darkstone_bricks=polished_blackstone_bricks
        polished_soulless_sandstone=smooth_sandstone rune_block=ars_nouveau:runes/rune
        runic_glass=purple_stained_glass soulless_sand=sand soulless_sandstone=sandstone
        stellarite_block=silentgems:heliodor_block tiled_polished_darkstone_bricks=deepslate_tiles
        yellow_orchid=biomesoplenty:goldenrod clibano/clibano_center_front_off=blast_furnace_front
        clibano/clibano_center_side=blast_furnace_side clibano/clibano_center_top=blast_furnace_top
        pedestal/pedestal_bottom=deepslate_top pedestal/darkstone_pedestal=polished_blackstone
        pedestal/darkstone_pedestal_top=chiseled_polished_blackstone
    """)
    for stage in range(7):
        book.add("block", f"golden_orchid_stage{stage}", f"wheat_stage{stage + int(stage == 6)}")
    for i in range(1, 6):
        base = f"hephaestus_forge/tier_{i}/"
        book.add("block", base + "bottom", "enchanting_table_bottom")
        book.add("block", base + "cloth_side", ("red", "purple", "green", "blue", "yellow")[i - 1] + "_wool")
    for stem, donor in (("deepslate_arcane_crystal_ore", "deepslate_diamond_ore"),
                        ("arcane_crystal_ore", "diamond_ore")):
        book.add("block", "arcane_crystal_ore/" + stem, donor)
    book.items("""
        apply_modifier_smithing_template=netherite_upgrade_smithing_template aquatic_dragon_scale=prismarine_shard
        arcane_crystal=ars_nouveau:source_gem arcane_dragon_egg=sniffer_egg aureal_bottle=honey_bottle
        bat_soup=mushroom_stew bat_wing=phantom_membrane blacksmith_gavel_head=tfc+:metal/hammer_head/steel
        boom_arrow=spectral_arrow cooked_tentacle=cooked_cod corrupti_dust=thermal_extra:abyssal_dust
        dark_rune=botania+:rune9 deorum_ingot=gold_ingot deorum_nugget=gold_nugget
        draco_arcanus_arrow=draconicevolution+:ender_arrow dragon_scale=prismarine_crystals
        edelwood_bucket=bucket edelwood_lava_bucket=lava_bucket edelwood_milk_bucket=milk_bucket
        edelwood_powder_snow_bucket=powder_snow_bucket edelwood_stick=stick edelwood_water_bucket=water_bucket
        ender_pearl_fragment=thermal:ender_pearl_dust golden_dragon_scale=gold_nugget golden_orchid_seeds=wheat_seeds
        lens_of_veritatis=ender_eye obsidiansteel_ingot=mekanism:ingot_refined_obsidian
        omega_arcoin=createdeco:gold_coin
        rune=ars_nouveau:rune silver_dragon_scale=silentgems:silver_nugget spawner_scrap=iron_bars
        stellarite_piece=silentgems:heliodor test_tube=bloodmagic:alchemic_vial wax=honeycomb
        wand/wooden_magic_wand=ars_nouveau:wand enhancer/crimson_stone=silentgems:ruby
        enhancer/soul_crimson_stone=silentgems:carnelian enhancer/elementarium=silentgems:ammolite
    """)
    for family, donor in (("draco_arcanus", "thermal_extra:dragonsteel"), ("mortem", "thermal_extra:abyssal"),
                          ("tyr", "aether:armor/valkyrie")):
        book.equipment("armor/" + family, donor, SLOTS)
    book.equipment("tool/draco_arcanus", "thermal_extra:dragonsteel", TOOLS)
    book.equipment("tool/reinforced_deorum", "allthemodium:allthemodium", TOOLS)
    for material, donor in (("iron", "iron"), ("golden", "bronze"), ("diamond", "platinum"),
                            ("reinforced_deorum", "invar"), ("wooden", "copper")):
        book.add("item", f"tool/{material}_blacksmith_gavel", f"alltheores:{donor}_ore_hammer")


def _occult(book):
    book.namespace = "occultism"
    book.wood("otherworld", "warped")
    book.blocks("""
        chiseled_otherrock_bricks=chiseled_deepslate chiseled_otherstone_bricks=chiseled_stone_bricks
        cracked_otherrock_bricks=cracked_deepslate_bricks cracked_otherstone_bricks=cracked_stone_bricks
        iesnium_anvil_base=anvil iesnium_anvil_top=anvil_top iesnium_block=silentgems:kyanite_block
        iesnium_ore=silentgems:kyanite_ore lamp=redstone_lamp lamp_red=redstone_lamp_on
        large_candle=candle large_candle_white=white_candle othercobblestone=cobblestone
        othercobblerock=cobbled_deepslate otherglass=purple_stained_glass otherplanks=warped_planks
        otherplanks_door_bottom=warped_door_bottom otherplanks_door_top=warped_door_top
        otherplanks_trapdoor=warped_trapdoor otherrock=deepslate otherrock_bricks=deepslate_bricks
        otherstone=stone otherstone_bricks=stone_bricks otherstone_16x16_seamless=andesite
        otherworld_leaves=biomesoplenty:magic_leaves otherworld_log=biomesoplenty:magic_log
        otherworld_log_top=biomesoplenty:magic_log_top otherworld_sapling=biomesoplenty:magic_sapling
        polished_otherrock=polished_deepslate polished_otherstone=polished_andesite
        raw_iesnium_block=alltheores:raw_osmium_block silver_ore_deepslate=silentgems:deepslate_silver_ore
        spirit_grindstone_sides=grindstone_side spirit_grindstone_faces=grindstone_round spirit_torch=soul_torch
        tallow_block=white_wool pedestal_base=ars_nouveau:arcane_pedestal
    """)
    for group, prefix in (("otherrock", "deepslate_"), ("otherstone", "")):
        for metal in ("copper", "gold", "platinum", "silver"):
            donor = f"{prefix}{metal}_ore"
            book.add("block", group + "_" + metal, f"{donor}|alltheores:{donor}|silentgems:{donor}")
    for slot, colour in (("binding_afrit", "red"), ("binding_djinni", "cyan"), ("binding_empty", "white"),
                         ("binding_foliot", "green"), ("binding_marid", "blue"), ("calling_cleaner", "yellow"),
                         ("calling_farmer", "lime"), ("calling_lumberjack", "brown"),
                         ("calling_manage_machine", "gray"),
                         ("calling_transport_items", "orange")):
        book.add("item", "book_of_" + slot, "ars_nouveau:spellbook_" + colour)
    book.items("""
        afrit_essence=mysticalagriculture:essence/blaze_essence amethyst_dust=apotheosis+:gem_dust
        brush burnt_otherrock=charcoal burnt_otherstone=coal butcher_knife=farmersdelight:iron_knife
        chalk_base=quartz chalk_base_impure=flint chalk_rainbow=ars_nouveau:runic_chalk
        chalk_void=echo_shard crushed_blackstone=alltheores:netherite_dust
        crushed_calcite=thermal:quartz_dust crushed_end_stone=thermal:niter_dust
        cursed_honey=honey_bottle datura_seeds=beetroot_seeds debug_wand=ars_nouveau:wand
        demonic_meat=rotten_flesh dictionary_of_debug=book dictionary_of_spirits=akashictome:tome
        echo_dust=thermal:ender_pearl_dust ender_satchel=botania+:flowerBag familiar_ring=botania+:pixieRing
        flame_of_automation=fire_charge gray_paste=gray_dye iesnium_butcher_knife=farmersdelight:diamond_knife
        iesnium_dust=alltheores:osmium_dust iesnium_nugget=mekanism:nugget_osmium
        iesnium_pickaxe=mekanismtools:osmium/pickaxe infused_pickaxe=ae2:fluix_pickaxe
        nature_paste=green_dye netherite_scrap_dust=alltheores:netherite_dust
        otherplanks_door=biomesoplenty:magic_door otherplanks_sign=biomesoplenty:magic_sign
        otherworld_ashes=bloodmagic:arcaneashes otherworld_essence=mysticalagriculture:essence/end_essence
        purified_ink=ink_sac raw_iesnium=alltheores:raw_osmium raw_silver=silentgems:raw_silver
        research_fragment_dust=glowstone_dust satchel=silentgems:gem_bag soul_shard=prismarine_shard
        soul_shattered=prismarine_crystals spirit_attuned_gem=amethyst_shard taboo_book=ars_nouveau:tattered_tome
        tallow=honeycomb witherite_dust=alltheores:netherite_dust armor/otherworld_goggles=create:goggles
    """)


def _nether_realms(book):
    book.namespace = "deeperdarker"
    book.wood("echo", "warped")
    book.wood("bloom", "crimson")
    for material, base, cut, chiseled, polished, cobbled, brick, tile in (
            ("gloomslate", "deepslate", "chisel:cut/deepslate", "chiseled_deepslate", "polished_deepslate",
             "cobbled_deepslate", "deepslate_bricks", "deepslate_tiles"),
            ("sculk_stone", "blackstone", "chisel:cut/prismarine", "chiseled_polished_blackstone",
             "polished_blackstone", "chisel:chaotic_medium/deepslate", "polished_blackstone_bricks",
             "chisel:tiles_medium/deepslate")):
        for name, donor in (("{}", base), ("cut_{}", cut), ("chiseled_{}", chiseled), ("polished_{}", polished),
                            ("cobbled_{}", cobbled), ("{}_bricks", brick), ("{}_tiles", tile)):
            book.add("block", name.format(material), donor)
        for ore in ("lapis", "diamond", "gold", "iron", "coal", "emerald"):
            book.add("block", f"{material}_{ore}_ore", f"deepslate_{ore}_ore")
    book.blocks("""
        blooming_stem=crimson_stem stripped_blooming_stem=stripped_crimson_stem echo_log=warped_stem
        echo_log_top=warped_stem_top stripped_echo_log=stripped_warped_stem echo_sapling=biomesoplenty:magic_sapling
        blooming_moss_block=moss_block blooming_sculk_stone=sculk_catalyst_side
        blooming_sculk_stone_top=sculk_catalyst_top
        echo_soil=warped_nylium enriched_gloomslate_bricks=cracked_deepslate_bricks gleam_gel_block=slime_block
        glooming_sculk=biomeswevegone:end_sculk glooming_sculk_top=biomeswevegone:end_sculk_top
        gloomy_cactus_side=cactus_side gloomy_cactus_top=cactus_top glowing_vines=cave_vines
        glowing_vines_plant=cave_vines_plant glowing_vines_plant_berries=cave_vines_plant_lit
        sculk_grime=mud sculk_grime_bricks=mud_bricks sculk_vines=twisting_vines sculk_vines_plant=twisting_vines_plant
        smooth_gloomslate=polished_basalt_side smooth_sculk_stone=polished_blackstone
    """)
    book.items("""
        angler_fish=tropical_fish bloom_berries=glow_berries cooked_angler_fish=cooked_cod gleam_gel=slime_ball
        grime_ball=clay_ball grime_brick=brick reinforced_echo_shard=echo_shard
        resonarium=thermal:enderium_ingot resonarium_plate=thermal:enderium_plate sculk_bone=bone
        soul_crystal=silentgems:kyanite soul_dust=thermal_extra:soul_infused_dust soul_elytra=elytra
        soul_elytra_broken=broken_elytra warden_carapace=armadillo_scute sonorous_staff=evilcraft:necromancer_staff
        sonorous_staff_charged=mysticalagriculture:gear/awakened_supremium_staff
    """)
    book.equipment("resonarium", "thermal_extra:enderium")
    book.equipment("warden", "thermal_extra:soul_infused")
    for fragment, pattern in zip(("angler", "dark_heart", "brittle", "heart", "listener", "snapper", "temple",
                                  "transmission", "ward", "wayfinder"),
                                 ("angler", "heartbreak", "danger", "heart", "howl", "snort", "shelter", "flow",
                                  "arms_up", "friend")):
        book.add("item", fragment + "_gloomsherd", pattern + "_pottery_sherd")
    book.namespace = "undergarden"
    for species, wood in (("grongle", "mangrove"), ("smogstem", "dark_oak"), ("wigglewood", "cherry"),
                          ("ancient_root", "spruce")):
        book.wood(species, wood)
        for part, suffix in (("side", ""), ("end", "_top")):
            for pre in ("", "stripped_"):
                book.add("block", f"{pre}{species}_log_{part}", f"{pre}{wood}_log{suffix}")
            book.add("block", f"{species}_{part}", f"{wood}_log{suffix}")
    for name, material, brick, carved, cracked in (
            ("depthrock", "deepslate", "deepslate_bricks", "chiseled_deepslate", "cracked_deepslate_bricks"),
            ("shiverstone", "calcite", "quark:calcite_bricks", "chiseled_quartz_block", "cracked_stone_bricks"),
            ("tremblecrust", "bloodmagic:dungeon/dungeon_stone_d", "red_nether_bricks", "chiseled_nether_bricks",
             "cracked_nether_bricks"), ("dreadrock", "blackstone", "polished_blackstone_bricks",
             "chiseled_polished_blackstone", "cracked_polished_blackstone_bricks")):
        book.add("block", name, material)
        book.add("block", name + "_bricks", brick)
        book.add("block", f"chiseled_{name}_bricks", carved)
        book.add("block", f"cracked_{name}_bricks", cracked)
        prefix = "" if name == "shiverstone" else "deepslate_"
        for ore, form in (("coal", "coal"), ("iron", "iron"), ("cloggrum", "copper"), ("regalium", "gold"),
                          ("froststeel", "diamond"), ("utherium", "ruby"), ("rogdorium", "peridot")):
            key = f"{prefix}{form}_ore"
            book.add("block", f"{name}_{ore}_ore", f"{key}|silentgems:{key}")
    for stem, kit in (("cloggrum", "tools_complement:bronze"), ("froststeel", "mekanismtools:osmium/"),
                      ("utherium", "thermal_extra:signalum"), ("forgotten", "thermal_extra:abyssal")):
        book.equipment(stem, kit)
    book.equipment("ancient", "aether:armor/obsidian")
    book.discs("gloomper_anthem gloomper_secret limax_maximus mammoth relict")
    book.blocks("""
        deepsoil=mud deepsoil_farmland=farmland deepsoil_farmland_moist=farmland_moist coarse_deepsoil=coarse_dirt
        depthrock_tiles=deepslate_tiles polished_depthrock=polished_deepslate shiverstone_tiles=quartz_bricks
        frozen_deepturf_block_top=snow frozen_deepturf_block_side=grass_block_snow
        deepturf_block_side=grass_block_side deepturf_block_top=grass_block_top
        ashen_deepturf_block_top=mycelium_top ashen_deepturf_block_side=mycelium_side
        blood_mushroom=red_mushroom blood_mushroom_cap=red_mushroom_block blood_mushroom_stem=mushroom_stem
        indigo_mushroom=warped_fungus indigo_mushroom_cap=warped_wart_block indigo_mushroom_stem=warped_stem
        puff_mushroom=brown_mushroom puff_mushroom_cap=brown_mushroom_block puff_mushroom_stem=mushroom_stem
        cloggrum_bars=iron_bars cloggrum_block=thermal:bronze_block cloggrum_tiles=chisel:plates/gold_block
        carved_gloomgourd=carved_pumpkin gloomgourd_side=pumpkin_side gloomgourd_top=pumpkin_top
        gloom_o_lantern=jack_o_lantern boomgourd_side=melon_side boomgourd_top=melon_top
        forgotten_block=thermal_extra:abyssal_block froststeel_block=mekanism:block_osmium
        goo_block_top=slime_block goo_block_side=slime_block goo_block_bottom=slime_block
        grongle_leaves=biomesoplenty:mahogany_leaves smogstem_leaves=biomesoplenty:umbran_leaves
        wigglewood_leaves=biomesoplenty:snowblossom_leaves
        infuser_inactive=evilcraft:blood_infuser_north_off infuser_infusing_utherium=evilcraft:blood_infuser_north_on
        mogmoss_rug=moss_block raw_cloggrum_block=raw_copper_block raw_froststeel_block=alltheores:raw_osmium_block
        regalium_block_side=gold_block regalium_block_top=gold_block rogdorium_block=silentgems:peridot_block
        sediment=sand sediment_glass=gray_stained_glass shard_torch=soul_torch utherium_block=silentgems:ruby_block
    """)
    for i in range(4):
        book.add("block", f"blisterberry_bush_{i}", f"sweet_berry_bush_stage{i}")
        book.add("block", f"underbean_bush_{i}", f"croptopia:greenbean_crop_stage{i}")
    book.items("""
        blisterberry=sweet_berries blisterbomb=fire_charge blood_globule=evilcraft:hardened_blood_shard
        bloody_stew=beetroot_soup brute_tusk=ars_nouveau:wilden_horn catalyst=mysticalagriculture:infusion_crystal
        cloggrum_ingot=thermal:bronze_ingot cloggrum_nugget=thermal:bronze_nugget cloggrum_bucket=bucket
        cooked_gwibling=cooked_cod depthrock_pebble=flint droopvine_item=vine dweller_steak=cooked_beef
        forgotten_ingot=thermal_extra:abyssal_ingot forgotten_nugget=thermal_extra:abyssal_nugget
        froststeel_ingot=mekanism:ingot_osmium froststeel_nugget=mekanism:nugget_osmium
        gloomgourd_pie=pumpkin_pie gloomgourd_seeds=pumpkin_seeds goo_ball=slime_ball gwibling_bucket=cod_bucket
        indigo_stew=suspicious_stew inky_stew=mushroom_stew raw_cloggrum=raw_copper raw_dweller_meat=beef
        raw_froststeel=alltheores:raw_osmium raw_gloomper_leg=chicken raw_gwibling=cod
        regalium_crystal=silentgems:heliodor rogdorium=silentgems:peridot
        rotten_blisterberry=poisonous_potato slop_bowl=rabbit_stew spear=tfc+:metal/javelin/steel
        spear_inventory=tfc+:metal/javelin/steel twistytwig=stick underbeans=croptopia:greenbean
        utherium_crystal=silentgems:ruby utheric_shard=silentgems:carnelian veiled_stew=silentgems:meaty_stew
    """)


def _cataclysm(book):
    book.namespace = "cataclysm"
    book.equipment("cursium", "thermal_extra:abyssal", SLOTS + ("ingot",))
    book.equipment("ignitium", "thermal_extra:dragonsteel", SLOTS + ("ingot",))
    for part in TOOLS + ("ingot", "nugget"):
        tool = "pick" if part == "pickaxe" else part
        book.add("item", "black_steel_" + part, f"tfc+:metal/{tool}/black_steel")
    book.discs("ancient_remnant ender_guardian ignis netherite_monstrosity scylla the_cataclysmfarer "
               "the_harbinger the_leviathan")
    book.blocks("""
        ancient_metal_block=thermal:bronze_block azure_seastone=chisel:slant/prismarine
        azure_seastone_bricks=prismarine_bricks azure_seastone_pillar=chisel:twist/prismarine
        azure_seastone_pillar_top=chisel:twist/prismarine_top azure_seastone_tiles=dark_prismarine
        black_steel_block=tfc+:metal/black_steel chiseled_azure_seastone=chisel:zag/prismarine
        chiseled_stone_brick_pillar=chisel:pillar/stone chiseled_stone_brick_pillar_top=chiseled_stone_bricks
        chorus_planks=crimson_planks chorus_stem=stripped_crimson_stem chorus_trapdoor=crimson_trapdoor
        cursium_block=thermal_extra:abyssal_block enderite_block=alltheores:enderium_block
        frosted_stone_bricks=chisel:soft_bricks/ice frosted_stone_bricks_top=chisel:solid_bricks/ice
        ignitium_block=thermal_extra:dragonsteel_block polished_azure_seastone=chisel:cut/prismarine
        polished_end_stone=chisel:cut/end_stone void_infused_end_stone_bricks=chisel:solid_bricks/purpur
        void_infused_end_stone_bricks_top=chisel:soft_bricks/purpur void_purpur_tiles=chisel:tiles_medium/purpur
        void_stone=blackstone witherite_block=netherite_block
    """)
    book.items("""
        amethyst_crab_meat=croptopia:crab ancient_metal_ingot=thermal:bronze_ingot
        ancient_metal_nugget=thermal:bronze_nugget ancient_spear=tfc+:metal/javelin/bronze
        astrape=aether:weapons/lightning_sword athame=mysticalagriculture:soulium_dagger
        belt_of_beginner=ars_nouveau:mundane_belt belt_of_monstrosity=reliquary:mob_charm_belt
        berserker_soul_amulet=evilcraft:invigorating_pendant blazing_bone=blaze_rod
        blood_clot=evilcraft:condensed_blood
        bone_reptile_helmet=aether:armor/valkyrie_helmet bone_reptile_chestplate=aether:armor/valkyrie_chestplate
        chain_of_soul_binding=iron_chain chitin_claw=reliquary:infernal_claw coral_spear=tfc+:metal/javelin/red_steel
        crystallized_coral=prismarine_crystals crystallized_coral_fragments=prismarine_shard
        cursed_bow=mysticalagriculture:gear/tertium_bow desert_eye=ender_eye enderite_ingot=thermal:enderium_ingot
        final_fractal=aether:weapons/holy_sword khopesh=aether:weapons/vampire_blade koboleton_bone=bone
        lacrima=ghast_tear lionfish=tropical_fish lionfish_spike=ars_nouveau:wilden_spike
        urchin_spike=reliquary:guardian_spike
        monstrous_helm=aether:armor/obsidian_helmet monstrous_horn=ars_nouveau:wilden_horn
        necklace_of_the_desert=aether:accessories/golden_pendant necklace_of_tide=aether:accessories/ice_pendant
        overgrown_geode=silentgems:peridot tidal_claws=evilcraft:spikey_claws ring_of_grudged=botania+:lokiRing
        soul_render=tfc+:metal/scythe/black_steel sticky_gloves=aether:accessories/zanite_gloves
        sturdy_boots=mekanismtools:steel/boots the_incinerator=aether:weapons/flaming_sword
        void_scatter_arrow=draconicevolution+:ender_arrow
        void_shard=silentgems:black_diamond witherite_ingot=netherite_ingot zweiender=thermal_extra:enderium_sword
    """)


def _nature(book):
    book.namespace = "naturesaura"
    for family, kit in (("sky", "thermal_extra:lumium"), ("infused_iron", "mysticalagriculture:gear/imperium"),
                        ("depth", "thermal_extra:abyssal")):
        book.equipment(family, kit, TOOLS)
        for suffix, slot in zip(("helmet", "chest", "pants", "shoes"), SLOTS):
            book.add("item", family + "_" + suffix, kit + "_" + slot)
    for index, emotion in enumerate("anger euphoria fear grief joy rage sorrow terror".split(), 8):
        book.add("item", "token_" + emotion, f"botania+:rune{index}", "emotion rune")
    book.blocks("""
        ancient_bark=dark_oak_log ancient_bark_top=dark_oak_log_top aura_bloom=biomeswevegone:cyan_tulip
        aura_cactus=cactus_side aura_mushroom=biomesoplenty:glowshroom
        decayed_leaves=biomesoplenty:dead_leaves depth_ingot_block=thermal_extra:abyssal_block
        end_flower=mysticalagriculture:flower/enderman_flower
        gold_brick=chisel:brick/gold_block gold_nether_brick=chisel:smallingot/gold_block
        golden_leaves=biomesoplenty:yellow_maple_leaves infused_brick=mossy_stone_bricks
        infused_iron_block=alltheores:enderium_block infused_stone=chisel:raw/prismarine
        nether_grass=crimson_nylium_side nether_grass_top=crimson_nylium
        sky_ingot_block=alltheores:lumium_block stripped_oak_log stripped_oak_log_top
        tainted_gold_block=thermal:electrum_block
        warped_aura_mushroom=biomeswevegone:green_mushroom
    """)
    book.items("""
        ancient_stick=stick book=ars_nouveau:spellbook_green aura_bottle=experience_bottle
        cave_finder=botania+:diviningRod crimson_meal=bone_meal death_ring=botania+:odinRing
        depth_ingot=thermal_extra:abyssal_ingot effect_powder=thermal:blizz_powder ender_access=ender_pearl
        eye=spider_eye eye_improved=ender_eye gold_fiber=botania+:manaString gold_leaf=alltheores:gold_plate
        gold_powder=thermal:gold_dust infused_iron=thermal:enderium_ingot light_staff=aether:miscellaneous/cloud_staff
        mover_cart=minecart sky_ingot=thermal:lumium_ingot tainted_gold=thermal:electrum_ingot
        vacuum_bottle=glass_bottle
    """)
    book.namespace = "rootsclassic"
    book.equipment("living", "mysticalagriculture:gear/prudentium", TOOLS)
    for family, kit, roles in (("sylvan", "mysticalagriculture:gear/imperium", ("hood", "tunic", "robe", "boots")),
                               ("wildwood", "mysticalagriculture:gear/prudentium",
                                ("helmet", "plate", "leggings", "boots"))):
        for role, slot in zip(roles, SLOTS):
            book.add("item", f"{family}_{role}", f"{kit}_{slot}")
    book.blocks("""
        flare_orchid=biomeswevegone:red_orchid midnight_bloom=biomeswevegone:purple_tulip
        radiant_daisy=biomeswevegone:orange_daisy
        mundane_standing_stone=stone attuned_standing_stone_bottom=chiseled_stone_bricks
        attuned_standing_stone_top=chisel:ornate/stone
    """)
    book.items("""
        bark_knife=tfc+:metal/knife/bronze oak_bark=farmersdelight:tree_bark blackcurrant=croptopia:blackberry
        redcurrant=croptopia:currant druidchalice=reliquary:emperor_chalice dragons_eye=ender_eye
        engraved_blade=aether:weapons/holy_sword growth_powder=bone_meal mortar=tfc+:mortar
        mutating_powder=twilightforest+:transformation_powder old_root=twilightforest+:liveroot
        rooty_stew=suspicious_stew runic_tablet=draconicevolution+:stone_tablet spell_powder=ae2:fluix_dust
        verdant_sprig=ars_nouveau:magebloom_fiber
    """)


def _alchemy(book):
    book.namespace = "potionsmaster"
    ores = ("allthemodium aluminium bismuth coal copper diamond emerald gold iron lapis lead netherite nickel "
            "osmium platinum quartz silver tin unobtainium uranium vibranium zinc")
    for ore in ores.split():
        material = "aluminum" if ore == "aluminium" else ore
        clean = (f"alltheores:{material}_dust", f"allthemodium:{material}_dust", f"thermal:{material}_dust",
                 f"tfc+:metal/dust/{material}", f"railcraft:{material}_dust")
        processed = (f"thermal:{material}_dust", f"mekanism:dust_{material}",
                     f"immersiveengineering:metal_dust_{material}",
                     f"alltheores:dirty_{material}_dust", f"allthemodium:dirty_{material}_dust")
        selected = next((option for option in clean if _donor("item", option) in book.sources), None)
        if selected:
            book.add("item", ore + "_powder", selected, "mineral powder")
            alternatives = "|".join(option for option in processed if option != selected)
            book.add("item", f"calcinated{ore}_powder", alternatives, "distinct calcined mineral")
    book.items("""
        activated_charcoal=charcoal base_powder=thermal:niter_dust calcinated_base=railcraft:saltpeter_dust
        calcinatedlapis_powder=mekanism:dust_lapis_lazuli charcoal_powder=railcraft:charcoal_dust
        ender_powder=ae2:ender_dust redstone_powder=redstone calcinatedredstone_powder=appflux:charged_redstone
        gallbladder=evilcraft:poison_sac
    """)
    book.namespace = "theurgy"
    book.items("""
        alchemical_salt=thermal:niter_dust crystallized_lava=silentgems:carnelian
        crystallized_water=silentgems:kyanite empty_jar=biomesoplenty+:jarempty
        empty_jar_iron_band=thermal:jar jar_label=name_tag mercurial_wand=advthaum+:wand_quicksilver
        mercury_crystal=silentgems:white_diamond mercury_shard=quark:light_gray_shard
        purified_gold=gold_ingot sal_ammoniac_crystal=aether:materials/ambrosium_shard
        sulfur_ingot=thermal:lumium_ingot the_hermetica=reliquary:alkahest_tome
    """)
    book.blocks("""
        deepslate_sal_ammoniac_ore=alltheores:deepslate_tin_ore sal_ammoniac_ore=alltheores:tin_ore
        fermentation_vat_bottom=barrel_bottom fermentation_vat_top=barrel_top
        fermentation_vat_side=barrel_side fermentation_vat_top_open=barrel_top_open
    """)
    book.namespace = "mahoutsukai"
    book.items("""
        attuned_diamond=silentgems:kyanite attuned_emerald=silentgems:moldavite caliburn=aether:weapons/holy_sword
        clarent=aether:weapons/flaming_sword dagger=mysticalagriculture:soulium_dagger
        fae_essence=ars_nouveau:air_essence faecake=thermal:potion_cake funbook=ars_nouveau:spellbook_pink
        hammer=aether:weapons/hammer_of_jeb morgan=aether:weapons/vampire_blade
        mortar_and_pestle=croptopia:mortar_and_pestle mtguidebook=ars_nouveau:spellbook_black
        mystic_staff=reliquary:glacial_staff powdered_diamond=thermal:diamond_dust
        powdered_emerald=thermal:emerald_dust powdered_ender=thermal:ender_pearl_dust
        powdered_gold=thermal:gold_dust powdered_iron=thermal:iron_dust powdered_quartz=thermal:quartz_dust
        rhongomyniad=aether:weapons/valkyrie_lance rule_breaker=aether:weapons/lightning_knife
        spatial_staff=appliedenergistics2+:ToolChargedStaff spell_scroll=ars_nouveau:scroll_inscribed
        spell_scroll2=ars_nouveau:scryer_scroll staff_emrys=reliquary:pyromancer_staff
        treasury_projection_gauntlet=aether:accessories/golden_gloves
    """)
    for suffix in ("_standby", "_pulling_0", "_pulling_1", "_pulling_2"):
        frame = suffix.replace("_standby", "")
        book.add("item", f"weapon_projectile_bow{suffix}", f"mysticalagriculture:gear/supremium_bow{frame}")


def _dungeons(book):
    book.namespace = "draconicevolution"
    book.blocks("""
        awakened_draconium_block=draconic_block awakened_draconium_block_side=draconic_block_blank
        draconium_block=draconium_block_0 energy_core=energy_storage_core parts/machine_top=machine_top_0
        rain_sensor_active=weather_controller/weatherController_rain_active
        rain_sensor_inactive=weather_controller/weather_controller_rain
    """, "draconicevolution+:")
    book.items("""
        tools/wyvern_axe=wyvern_hatchet tools/draconic_capacitor=draconiumFluxCapacitor1
        tools/wyvern_capacitor=draconiumFluxCapacitor0 components/draconic_energy_core=draconiumEnergyCore1
        components/wyvern_energy_core=draconiumEnergyCore0
    """, "draconicevolution+:")
    book.equipment("armor/draconic", "thermal_extra:dragonsteel", SLOTS)
    book.equipment("armor/wyvern", "mekanismtools:refined_obsidian/", SLOTS)
    book.equipment("tools/chaotic", "thermal_extra:abyssal", TOOLS)
    book.bow("tools/chaotic_bow", "mysticalagriculture:gear/awakened_supremium_bow")
    book.items("""
        chaos_crystal=silentgems:black_diamond components/awakened_draconium_dust=thermal_extra:dragonsteel_dust
        tools/chaotic_staff=evilcraft:necromancer_staff tools/draconic_hoe=thermal_extra:dragonsteel_hoe
        tools/draconic_staff=reliquary:pyromancer_staff tools/wyvern_hoe=mekanismtools:refined_obsidian/hoe
    """)
    book.namespace = "artifacts"
    book.items("""
        aqua_dashers=aether:armor/neptune_boots cloud_in_a_bottle=chisel+:cloudinabottle-x
        cross_necklace=aether:accessories/golden_pendant crystal_heart=bhc:soul_heart_crystal
        digging_claws=evilcraft:spikey_claws eternal_steak=cooked_beef everlasting_beef=beef
        feral_claws=reliquary:infernal_claw fire_gauntlet=aether:accessories/phoenix_gloves
        flame_pendant=botania+:lavaPendant flippers=biomesoplenty+:flippers golden_hook=aquaculture:gold_hook
        night_vision_goggles=actuallyadditions:engineers_goggles_advanced panic_necklace=evilcraft:primed_pendant
        power_glove=aether:accessories/iron_gloves rooted_boots=mysticalagriculture:gear/prudentium_boots
        shock_pendant=createaddition:electrum_amulet snowshoes=aether:armor/valkyrie_boots
        steadfast_spikes=ars_nouveau:wilden_spike strider_shoes=aether:armor/phoenix_boots
        thorn_pendant=evilcraft:invigorating_pendant universal_attractor=draconicevolution+:magnetDraconic
        vampiric_glove=aether:accessories/obsidian_gloves
    """)
    book.namespace = "relics"
    book.items("pet_bone=bone relic_experience_bottle=experience_bottle")


def propose(targets, sources):
    """Generate at most one static alias per uncovered texture in the selected profile."""
    book = _Book(targets, sources)
    for group in (_neovitae, _ice_and_fire, _twilight, _gear, _ars, _compasses, _apothic,
                  _forbidden, _occult, _nether_realms, _cataclysm, _nature, _alchemy, _dungeons):
        group(book)
    yield from book.rows.values()
