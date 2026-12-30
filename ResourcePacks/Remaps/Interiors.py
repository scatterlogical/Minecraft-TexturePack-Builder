"""Optional whole-material furniture and furnishing substitutions. No image decoding or editing."""

import json
import zlib

from .Furnishings import DYES, EXTRA_DYES, WOODS


def _member(namespace, path):
    return f"assets/{namespace}/textures/{path}.png"


def _face(name):
    namespace, sep, stem = name.partition(":")
    if sep and stem.startswith("blocks/"):
        return _member(namespace, stem)
    return _member(namespace if sep else "minecraft", "block/" + (stem if sep else name))


def _icon(name):
    namespace, sep, stem = name.partition(":")
    if sep and stem.startswith("items/"):
        return _member(namespace, stem)
    return _member(namespace if sep else "minecraft", "item/" + (stem if sep else name))


def _timber(wood):
    suffix = {"bamboo": "block", "warped": "stem", "crimson": "stem"}.get(wood, "log")
    return f"stripped_{wood}_{suffix}"


def _cabinetry():
    for wood in WOODS:
        bare, plank = _timber(wood), wood + "_planks"
        door = f"farmersdelight:{wood}_cabinet_front"
        opened = door + "_open"
        cabinet_side = f"farmersdelight:{wood}_cabinet_side"
        cabinet_top = f"farmersdelight:{wood}_cabinet_top"
        one, two, four = (f"functionalstorage:{wood}_front_{count}" for count in (1, 2, 4))
        barrel = f"sophisticatedstorage:{wood}_barrel_top"
        crate = f"chisel:shipping_crate/{plank}"

        # Parts are still shaped by each mod's own model. Continuous grain avoids placing a handle
        # or border on an arbitrary surface of a small part carved out of a shared UV sheet.
        for piece, grain in (
            ("bench", "smooth"), ("chair", "crude_vertical"), ("couch", "smooth"),
            ("dining_bench", "large"), ("table/desk", "smooth"), ("table/nightstand", "crude_vertical"),
            ("table/side_table", "vertical"), ("table/table", "large"),
        ):
            name = piece.split("/")[-1]
            yield f"handcrafted:{piece}/{wood}_{name}", f"chisel:{grain}/{plank}", bare, plank
        for size in ("single", "double"):
            yield f"handcrafted:fancy_bed/{size}/{wood}_fancy_bed", bare, plank
        yield f"handcrafted:counter/top/{plank}", plank
        for number, material in enumerate((plank, f"chisel:vertical/{plank}", bare), 1):
            yield f"handcrafted:counter/{wood}_counter_{number}", material, cabinet_side, bare
        yield f"handcrafted:cupboard/{wood}/cupboard_1", door
        yield f"handcrafted:cupboard/{wood}/cupboard_2", f"chisel:encased/{plank}", cabinet_side
        for position in ("left", "middle", "right", "single"):
            # The JAR gives each drawer front a full 16x16 UV area and the 3 designs independent textures.
            for number, donor in enumerate((two, four, door), 1):
                yield f"handcrafted:drawer/{wood}/front_{number}/drawer_{position}", donor, barrel, cabinet_side
            # Books, bottles, pots and cobwebs are transparent separate overlays on top of the shelf.
            yield f"handcrafted:shelf/{wood}/shelf_{position}", opened, cabinet_side
        yield f"handcrafted:shelf/{wood}/shelf_top", cabinet_top, plank
        for role in ("side_left", "side_right", "back"):
            yield f"handcrafted:drawer/{wood}/drawer_{role}", cabinet_side
        yield f"handcrafted:drawer/{wood}/front_4/drawer", one, barrel

        # For open fronts preserve the open state. The donor's wood panel may simplify a glass pane or books.
        for variant, donors in (
            ("drawer", (two, barrel)),
            ("drawer_with_door", (one, cabinet_side)), ("single_door_cabinet", (door,)),
            ("drawer_with_books", (f"sophisticatedstorage:limited_{wood}_barrel_3_top", one)),
            ("bookshelf_with_door", (f"quark:{wood}_bookshelf", f"chisel:log_bordered/{plank}", cabinet_side)),
            ("cabinet_with_glass_doors", (f"chisel:encased/{plank}", door)),
        ):
            front = f"storagedelight:{wood}_{variant}_front"
            yield front, *donors
            yield front + "_open", opened
        yield f"storagedelight:small_{wood}_drawers_front", four, barrel
        yield f"storagedelight:small_{wood}_drawers_front_open", opened
        yield f"storagedelight:glass_{wood}_cabinet_front", f"chisel:encased_smooth/{plank}", door
        yield f"storagedelight:glass_{wood}_cabinet_front_open", opened
        yield f"sophisticatedstorage:break/{wood}_chest", plank
        yield f"mcwfurnitures:{wood}_handle", bare, plank
        yield f"mcwfurnitures:str_{wood}_handle", bare, plank
        yield f"mcwwindows:{wood}_shutter", f"chisel:vertical/{plank}", bare, plank
        yield f"mcwwindows:{wood}_louvered_shutter", f"chisel:crude_horizontal/{plank}", plank

        # Only wood-dominated models. Keep plumbing, fans, transparent jars, screens and appliances intact.
        for piece, grain in (
            ("chair", "crude_vertical"), ("desk", "smooth"), ("kitchen_cabinetry", "large"),
            ("kitchen_storage_cabinet", "vertical"), ("kitchen_drawer", "crude_horizontal"),
            ("storage_cabinet", "vertical"), ("drawer", "crude_horizontal"), ("mail_box", "large"),
            ("table", "smooth"), ("cutting_board", "large"),
        ):
            yield f"refurbished_furniture:{wood}_{piece}", f"chisel:{grain}/{plank}", bare, plank
        yield f"refurbished_furniture:{wood}_crate", crate, plank
        yield f"mcwtrpdoors:barrel/{wood}_barrel_trapdoor", barrel, crate
        yield f"mcwtrpdoors:blossom/{wood}_blossom_trapdoor", f"mcwtrpdoors:swamp/{wood}_swamp_trapdoor"
        yield f"mcwtrpdoors:whispering/{wood}_whispering_trapdoor", f"mcwtrpdoors:mystic/{wood}_mystic_trapdoor"
        for end, half in (("lower", "bottom"), ("upper", "top")):
            yield (f"mcwdoors:{wood}_whispering_door_{end}", f"mcwdoors:{wood}_mystic_door_{end}",
                   f"{wood}_door_{half}")

    for wood, analogue in (("cherry", "birch"), ("mangrove", "crimson")):
        for name in ("bamboo", "barn", "barred", "beach", "classic", "cottage", "four_panel", "glass", "mystic",
                     "paper", "swamp", "tropical"):
            yield f"mcwtrpdoors:{name}/{wood}_{name}_trapdoor", f"mcwtrpdoors:{name}/{analogue}_{name}_trapdoor"
    yield "storagedelight:oak_pantry_cabinet_front", "farmersdelight:oak_cabinet_front"
    yield "storagedelight:oak_pantry_cabinet_side", "farmersdelight:oak_cabinet_side"
    yield "mcwfurnitures:pale_oak_handle", "stripped_pale_oak_log", "stripped_birch_log"
    yield "mcwtrpdoors:metal_trapdoor", "iron_trapdoor"
    yield "mcwtrpdoors:metal_warning_trapdoor", "mcwdoors:metal_warning_door_lower"
    yield "mcwtrpdoors:blossom/mangrove_blossom_trapdoor", "mcwtrpdoors:swamp/crimson_swamp_trapdoor"
    yield "mcwtrpdoors:paper/cherry_paper_trapdoor", "mcwtrpdoors:paper/oak_paper_trapdoor"
    yield "mcwtrpdoors:whispering/cherry_whispering_trapdoor", "mcwtrpdoors:mystic/oak_mystic_trapdoor"
    yield "mcwtrpdoors:whispering/mangrove_whispering_trapdoor", "mcwtrpdoors:mystic/acacia_mystic_trapdoor"
    yield "mcwwindows:glass", "chisel:thin/glass"
    yield "mcwwindows:one_way_glass", "chisel:streak/glass"
    for prefix in ("blockcactus", "cactus_"):
        yield f"structurize:cactus/{prefix}door_upper", "biomesoplenty:willow_door_top"
        yield f"structurize:cactus/{prefix}door_lower", "biomesoplenty:willow_door_bottom"
        yield f"structurize:cactus/{prefix}trapdoor", "biomesoplenty:willow_trapdoor"
    yield "mcwtrpdoors:metal_full_trapdoor", "chisel:crate_light/iron_block"
    yield "sophisticatedstorage:break/shulker_box", "shulker_box"
    for role in ("bottom", "top", "side"):
        yield f"sophisticatedstorage:wood_barrel_{role}", f"barrel_{role}"


def _trim():
    # Plain materials are intentional for these 64x64 sheets. Their geometry controls thickness.
    materials = {
        "bricks": "bricks", "andesite": "andesite", "blackstone": "blackstone", "calcite": "calcite",
        "deepslate": "deepslate", "diorite": "diorite", "dripstone": "dripstone_block", "granite": "granite",
        "quartz": "quartz_block_side", "red_sandstone": "red_sandstone", "sandstone": "sandstone", "stone": "stone",
    }
    for name in (*WOODS, *materials):
        primary = materials[name] if name in materials else _timber(name)
        if name in WOODS:
            alternate = name + "_planks"
        else:
            alternate = {
                "bricks": "chisel:small_bricks/bricks", "quartz": "quartz_pillar",
                "stone": "smooth_stone", "red_sandstone": "cut_red_sandstone", "sandstone": "cut_sandstone",
                "dripstone": "dripstone_block", "calcite": "calcite",
            }.get(name, "polished_" + name)
        for thickness in ("thin", "thicc"):
            for kind in ("corner", "pillar"):
                yield f"handcrafted:trim/{kind}/{name}_{kind}_trim_{thickness}", primary, alternate
            yield f"handcrafted:trim/pillar/{name}_pillar_trim_2_{thickness}", alternate, primary
        if name in materials:
            stem = {"dripstone": "dripstone_block", "quartz": "quartz_block"}.get(name, name)
            yield f"handcrafted:counter/top/{stem}", primary
    yield "handcrafted:counter/top/smooth_stone", "smooth_stone"
    for material, base in (("blue_glazed", "blue_glazed_terracotta"), ("white_glazed", "white_glazed_terracotta"),
                           ("golden", "gold_block"), ("terracotta", "terracotta")):
        for shape in ("medium", "thick", "thin", "wide"):
            yield f"handcrafted:pot/{material}_{shape}_pot", base
    for kind, material in (("blue", "blue_terracotta"), ("white", "white_concrete"),
                           ("yellow", "yellow_terracotta"), ("terracotta", "terracotta"), ("wood", "oak_planks")):
        for prefix in ("", "bowl/"):
            yield f"handcrafted:crockery/{prefix}{kind}_crockery", material
    for role in ("bottom", "side", "top", "front"):
        yield f"handcrafted:oven/oven_{role}", f"farmersdelight:stove_{role}"
    yield "handcrafted:oven/oven_front_on", "furnace_front_on"
    yield "handcrafted:oven/oven_top_on", "smoker_top", "blast_furnace_top"
    yield "handcrafted:bench/metal_particles", "iron_block"
    yield "handcrafted:bench/bench", "oak_planks"
    yield "handcrafted:bench/frozen_bench", "packed_ice"
    for pipe in ("kitchen_hood", "kitchen_hood_corner_pipe", "kitchen_hood_straight_pipe"):
        yield f"handcrafted:kitchen_hood/{pipe}", "create:industrial_iron_block", "iron_block"


def _dyes():
    for dye in DYES:
        concrete = dye + "_concrete"
        wool = dye + "_wool"
        lit = f"actuallyadditions:lamp_{dye}_on"
        unlit = f"actuallyadditions:lamp_{dye}"
        canvas = f"create:sail/canvas_{dye}"
        fabric = f"create:table_cloth/{dye}"
        ceramic = dye + "_glazed_terracotta"
        for piece in ("bench/", "chair/", "couch/", "fancy_bed/", ""):
            yield f"handcrafted:{piece}cushion/{dye}_cushion", wool
        yield f"handcrafted:table/sheet/{dye}_sheet", fabric, canvas, wool
        yield f"handcrafted:fancy_bed/sheets/{dye}_sheet", canvas, wool
        yield f"handcrafted:stackable_book/{dye}_book", f"{dye}_terracotta", concrete
        yield f"supplementaries:books/book_{dye}", concrete
        yield f"supplementaries:awnings/awning_{dye}_side", canvas, wool
        yield f"supplementaries:presents/present_bottom_{dye}", concrete
        yield f"supplementaries:presents/present_inside_{dye}", wool
        yield f"supplementaries:presents/present_side_{dye}", f"chisel:panel/{concrete}", concrete
        yield f"supplementaries:presents/present_top_{dye}", ceramic
        yield f"mcwwindows:{dye}_side", f"{dye}_stained_glass_pane_top", f"mcwwindows:{dye}_middle"
        # In Macaw's Windows 2.4.2 these two profiles are made from partial-width cuboids in
        # parent/curtain_left and parent/curtain_right. Match the central curtain fabric.
        for edge in ("left", "right"):
            yield f"mcwwindows:{dye}_curtain_{edge}", wool
        yield f"mcwlights:{dye}_paper_side", canvas, wool
        yield f"mcwlights:{dye}_paper_top", f"{dye}_terracotta", concrete
        yield f"mcwroofs:{dye}_gutter", f"immersiveengineering:metal/sheetmetal_{dye}", concrete
        yield f"mcwholidays:{dye}_present", f"chisel:braid/{concrete}", concrete
        yield f"mcwholidays:{dye}_present_top", ceramic
        yield f"mcwholidays:{dye}_balloon", concrete
        yield f"mcwholidays:{dye}_balloon_top", concrete
        yield f"mcwholidays:{dye}_ornament", ceramic
        yield f"mcwholidays:{dye}_ribbon", canvas, wool
        yield f"mcwholidays:{dye}_shirt", wool
        yield f"cloudglass:{dye}_cloud_glass", f"quark:{dye}_framed_glass", dye + "_stained_glass"
        yield f"cloudglass:transparent/{dye}_cloud_glass", dye + "_stained_glass"
        yield f"domum_ornamentum:extra/{dye}_brick_extra", f"chisel:small_bricks/{concrete}"
        yield f"domum_ornamentum:extra/{dye}_cobblestone_extra", f"chisel:chaotic_medium/{concrete}"
        for role in ("basin", "bath", "toilet"):
            yield f"refurbished_furniture:{dye}_{role}", concrete
        for role in ("kitchen_cabinetry", "kitchen_drawer", "kitchen_storage_cabinet"):
            yield f"refurbished_furniture:{dye}_{role}", f"immersiveengineering:metal/sheetmetal_{dye}", concrete
        for role in ("sofa", "stool"):
            yield f"refurbished_furniture:{dye}_{role}", wool
        yield f"refurbished_furniture:{dye}_lamp", canvas, wool
        yield f"simplylight:omni/omni_{dye}", lit
        yield f"simplylight:omni/omni2_{dye}", unlit
        yield f"simplylight:post/post_lightface_{dye}", lit
        for role, motif in (("coal_block", "jellybean"), ("lapis_block", "prism"), ("obsidian", "cracked"),
                            ("planks", "layer"), ("quartz", "cut"), ("redstone_block", "array")):
            yield f"excessive_utilities:colored/{dye}/{role}", f"chisel:{motif}/{concrete}"
        yield f"excessive_utilities:colored/{dye}/soul_sand", f"{dye}_concrete_powder"
        yield (f"excessive_utilities:colored/{dye}/glowstone", f"chisel:blocks/antiBlock/{dye}-antiBlock",
               f"chisel:circular/{concrete}")
        for number, material in enumerate((f"quark:{dye}_shingles", f"chisel:soft_bricks/{concrete}",
                                           f"chisel:triple_bricks/{concrete}"), 1):
            yield f"structurize:shingle/{dye}_clay_shingle_{number}", material, f"quark:{dye}_shingles"
    yield "simplylight:omni", "actuallyadditions:lamp_white_on"
    yield "simplylight:omni2", "actuallyadditions:lamp_white"
    yield "simplylight:post_lightface", "actuallyadditions:lamp_white_on"


def _compatibility():
    # Optional compatibility sprites are present in the JAR even on profiles without the associated mods.
    # Keep coloured cloth and ceramic variants separate, leaving transparent/open curtain silhouettes alone.
    for dye in EXTRA_DYES:
        def path(folder, role):
            return f"dyenamicsandfriends:{folder}/{dye}_{role}"

        top = f"dyenamicsandfriends:create/seat/top_{dye}"
        side = f"dyenamicsandfriends:create/seat/side_{dye}"
        canvas = f"dyenamicsandfriends:create/sail/canvas_{dye}"
        wool = f"dyenamics:{dye}_wool"
        solid = f"dyenamics:{dye}_concrete"
        clay = f"dyenamics:{dye}_terracotta"
        glazed = f"dyenamics:{dye}_glazed_terracotta"
        for role in ("back", "seat_back", "seat_back_1", "seat_back_2", "seat_corner", "seat_edge",
                     "seat_front", "seat_inner", "seat_middle", "seat_side", "seat_single"):
            source = top if role in ("seat_middle", "seat_single", "seat_inner", "seat_corner") else side
            yield path("another_furniture/sofa", role), source, wool
        for role in ("side", "top"):
            yield path("another_furniture/lamp", role), canvas if role == "side" else solid, wool
            yield path("furnish/paper", "paper_lamp_" + role), canvas if role == "side" else solid, wool
        for role in ("closed_bottom", "closed_top", "middle"):
            yield path("another_furniture/curtain", role), wool
        yield "another_furniture:curtain/" + dye, wool
        for role in ("closed", "closed_bottom"):
            yield path("furnish/curtain", "curtain_" + role), canvas, wool
        yield f"dyenamicsandfriends:bumblezone/super_candle/candle_{dye}", f"dyenamics:{dye}_candle"
        yield f"dyenamicsandfriends:bumblezone/super_candle/candle_lit_{dye}", f"dyenamics:{dye}_candle_lit"
        yield path("furnish/amphora", "amphora_front"), glazed
        yield path("furnish/amphora", "amphora_sides"), clay
        yield path("furnish/amphora", "amphora_top"), solid
        yield path("furnish/plate", "plate_top"), glazed
        yield path("handcrafted/cushion", "cushion"), wool
        yield path("regions_unexplored", "painted_planks"), f"dyenamicsandfriends:quark/shingles/{dye}", clay
        yield "dyenamicsandfriends:sleep_tight/hammocks/" + dye, canvas
        for role in ("centered_glazed_terracotta", "glazed_terracotta_pillar", "glazed_terracotta_pillar_side",
                     "glazed_terracotta_pillar_top"):
            yield path("glazedresymmetry", role), glazed
        yield path("oreganized", "crystal_glass"), f"dyenamics:{dye}_stained_glass"
        yield path("oreganized", "crystal_glass_pane_top"), f"dyenamics:{dye}_stained_glass_pane_top"
        for role, donor in (("bottom", clay), ("side", glazed), ("top", solid)):
            yield path("productivebees/petrified_honey", role), donor
        for role, donor in (("bottom", solid), ("inside", wool), ("side", canvas), ("top", glazed)):
            yield f"dyenamicsandfriends:supplementaries/presents/present_{role}_{dye}", donor
        for role, donor in (("bottom", wool), ("front", canvas), ("top", top), ("closed", side)):
            yield path("suppsquared/sacks", "sack_" + role), donor


def _architecture():
    for wood in WOODS:
        yield f"mcwfences:{wood}_leaves", f"mcwfences:{wood}_hedge", wood + "_leaves"
        yield f"structurize:paperwall/{wood}_edge", _timber(wood)
        yield f"structurize:paperwall/{wood}_pane", "quark:paper_wall"
        yield f"structurize:paperwall/paperwall_{wood}_top", _timber(wood)
        yield f"structurize:paperwall/paperwall_{wood}_white", "quark:paper_wall"
        # Each frame orientation gets a matching grain or joint pattern in a single species.
        for part, pattern in (
            ("doublecrossedside", "braid"), ("downgateside", "crude_paneling"), ("framedside", "encased"),
            ("gateframedside", "paneling"), ("horizontalnocapside", "crude_horizontal"), ("horizontalplain", "large"),
            ("onecrossedsidelr", "shipping_crate"), ("onecrossedsiderl", "shipping_crate"),
            ("plainframeside", "encased_smooth"), ("sideframedside", "encased_large"),
            ("timberframetop", "smooth"), ("timberframetopbottom", "log_bordered"),
        ):
            yield f"structurize:timberframe/{wood}/block{part}", f"chisel:{pattern}/{wood}_planks"

    for roof, materials in (
            ("blackstone", ("blackstone", "polished_blackstone_bricks", "polished_blackstone")),
            ("gilded_blackstone", ("gilded_blackstone", "cracked_polished_blackstone_bricks", "gilded_blackstone")),
            ("clay", ("quark:red_shingles", "quark:orange_shingles", "quark:brown_shingles")),
            ("slate", ("deepslate_tiles", "polished_deepslate", "deepslate_bricks")),
            ("moss_slate", ("mossy_stone_bricks", "mossy_cobblestone", "quark:green_shingles")),
            ("blue_slate", ("quark:blue_shingles", "chisel:layer/blue_concrete", "chisel:small_bricks/blue_concrete")),
            ("green_slate", ("quark:green_shingles", "chisel:layer/green_concrete",
                             "chisel:small_bricks/green_concrete")),
            ("purple_slate", ("quark:purple_shingles", "chisel:layer/purple_concrete",
                              "chisel:small_bricks/purple_concrete"))):
        for index, material in enumerate(materials, 1):
            yield f"structurize:shingle/{roof}_shingle_{index}", material
            if roof == "clay":
                yield f"structurize:shingle_slab/{roof}_shingle_{index}", material
    for stone in ("andesite", "diorite", "granite", "deepslate", "stone"):
        yield f"mcwwindows:{stone}_louvered_shutter", f"chisel:layer/{stone}", stone
        yield f"refurbished_furniture:{stone}_stepping_stones", f"chisel:large_tile/{stone}", stone

    # Preserve a different open-work motif across every multi-height metal fence design.
    for fence, material in (
        ("acorn", "create:bars/brass_bars"), ("bastion", "createdeco:palettes/metal_bars/netherite_bars"),
        ("cathedral", "chisel:ornatesteel/glass"), ("curved", "mcwfences:iron_bar"),
        ("double_curved", "chisel:ironfencemodern/glass"), ("expanded_mesh", "chisel:screen/glass"),
        ("fortress", "createdeco:palettes/metal_bars/industrial_iron_bars"), ("gothic", "chisel:dungeon/glass"),
        ("guardian", "create:bars/andesite_bars"), ("mesh", "mcwfences:wire_fence"),
        ("ornate", "chisel:ornatesteel_old/glass"), ("panelled", "chisel:steelframe/glass"),
        ("twilight", "createdeco:palettes/metal_bars/zinc_bars"), ("vintage", "create:bars/copper_bars"),
    ):
        for height in ("top", "middle", "bottom"):
            yield f"mcwfences:{fence}_fence_{height}", material
    for mod in ("mcwroofs", "mcwfences"):
        yield f"{mod}:grass_block_top", "grass_block_top"
        yield f"{mod}:grass", "short_grass"

    variants = {
        "mcwfences": {
            "iron_bar_bottom": "mcwfences:iron_bar", "iron_mesh": "mcwfences:wire_fence",
            "metal_mesh": "chisel:screen/glass", "railings_texture": "iron_bars",
            "bastion_gate_bottom": "createdeco:palettes/metal_bars/netherite_bars",
            "curved_metal_fence_gate": "mcwfences:iron_bar_gate", "mesh_metal_fence_gate": "mcwfences:wire_fence",
            "panelled_metal_fence_gate": "chisel:steelframe/glass",
            "majestic_metal_fence_gate_top": "chisel:ornatesteel/glass",
            "majestic_metal_fence_gate_bottom": "chisel:ornatesteel/glass",
        },
        "mcwwindows": {
            "glass": "glass", "glasstwo": "create:palettes/tiled_glass", "one_glass": "quark:framed_glass",
            "one_glass_pane_top": "quark:framed_glass_pane_top", "iron_shutter": "chisel:vents/iron_block",
        },
        "mcwlights": {
            "candle": "candle", "copper_chain_hanging": "copper_chain", "iron_chain_hanging": "chain",
            "golden_chain": "copper_chain", "golden_chain_hanging": "copper_chain",
            "metal": "quark:iron_plate",
        },
        "mcwroofs": {"gutter": "iron_block"},
        "structurize": {
            "cactus/cactus_planks": "domum_ornamentum:extra/cactus_extra",
            "paperwall/cactus_edge": "domum_ornamentum:extra/cactus_extra", "paperwall/cactus_pane": "quark:paper_wall",
        },
        "domum_ornamentum": {
            "extra/brick_extra": "bricks", "extra/cobblestone_extra": "cobblestone",
            "extra/mossy_cobblestone_extra": "mossy_cobblestone", "extra/white_paper_extra": "quark:paper_wall",
        },
        "refurbished_furniture": {
            "dark_particle": "black_concrete", "light_particle": "white_concrete",
            "plastic_particle": "quartz_block_side",
            "door_mat": "farmersdelight:canvas_rug", "plate": "white_terracotta",
            "apricity_plate": "orange_glazed_terracotta", "cerulean_plate": "light_blue_glazed_terracotta",
            "stardust_plate": "purple_glazed_terracotta", "tuscan_plate": "red_glazed_terracotta",
            "frying_pan": "farmersdelight:skillet_top", "post_box": "create:post_box/post_box_red",
        },
    }
    for namespace, entries in variants.items():
        for name, donor in entries.items():
            yield namespace + ":" + name, donor

    # Fill the remaining paver patterns using close materials, keeping the motifs distinct.
    for stone, base, patterns in (
        ("dark_prismarine", "cyan_concrete", ("dumble", "honeycomb", "square")),
        ("mud_brick", "brown_concrete", ("diamond", "dumble", "honeycomb", "square")),
        ("blackstone", "black_concrete", ("honeycomb",)),
    ):
        for pattern in patterns:
            motif = {"dumble": "chaotic_small", "honeycomb": "jellybean", "diamond": "slant", "square": "tiles_medium"}
            yield f"mcwpaths:{stone}_{pattern}_paving", f"chisel:{motif[pattern]}/{base}"
    for material, motifs in (
        ("dark_prismarine", {
            "basket_weave_paving": "chisel:twist/prismarine", "clover_paving": "chisel:twist/prismarine_top",
            "crystal_floor": "chisel:cut/prismarine", "diamond_paving": "chisel:slant/prismarine",
            "flagstone": "dark_prismarine", "running_bond": "prismarine_bricks",
            "windmill_weave": "chisel:zag/prismarine",
        }),
        ("blackstone", {
            "windmill_weave": "chisel:braid/black_concrete",
            "basket_weave_paving": "blackstone", "clover_paving": "chiseled_polished_blackstone",
            "crystal_floor": "gilded_blackstone", "diamond_paving": "chisel:pillar/blackstone_top",
            "dumble_paving": "cracked_polished_blackstone_bricks", "square_paving": "polished_blackstone",
        }),
        ("mossy_cobblestone", {
            "clover_paving": "mossy_stone_bricks", "dumble_paving": "mossy_cobblestone",
            "basket_weave_paving": "quark:mossy_cobblestone_bricks",
            "diamond_paving": "twilightforest:maze_stone_mossy",
            "honeycomb_paving": "aether:natural/mossy_holystone",
        }),
        ("mossy_stone", {
            "crystal_floor": "biomeswevegone:mossy_stone", "windmill_weave": "twilightforest:castle_brick_mossy",
        }),
        ("mud_brick", {
            "clover_paving": "quark:carved_mud_bricks", "flagstone": "packed_mud",
            "crystal_floor": "chisel:prism/brown_concrete", "windmill_weave": "quark:mud_brick_lattice",
        }),
    ):
        for pattern, donor in motifs.items():
            yield f"mcwpaths:{material}_{pattern}", donor


def _legacy_sets(targets, sources):
    # Excessive Utilities uses Athena's five independent CTM sprites. Athena uses particle with no
    # neighbours, empty inside a filled wall, center for an inside corner. Preserve directional edges.
    # The nine numbered legacy glass designs are visual trials. Never install only part of a set.
    motifs = {
        "carved_glass": "glass1", "edged_glass": "glass2", "glass_bricks": "glass3", "glowing_glass": "glass4",
        "golden_edged_glass": "glass5", "heart_glass": "glass6", "patterned_glass": "glass7",
        "swirling_glass": "glass8", "thickened_glass": "glass9", "obsidian_glass": "obsidiandarkglass",
        "dark_ineffable_glass": "etherealdarkglass", "reinforced_dark_glass": "darkglass",
        "ethereal_glass": "etherealglass", "inverted_ethereal_glass": "etherealglass1",
        "frosted_stone": "icystone", "ender_infused_obsidian": "endsidian", "ender_sand_alloy": "endslab",
        "gravel_bricks": "gravel_brick", "gravel_road": "gravel_road", "block_of_unstable_ingot": "uingot",
        "stoneburnt": "dark", "edged_stone_bricks": "singlestonebrick", "eminence_stone": "purplestone",
        "crossed_stone": "carved",
    }
    slots = (("particle", "_corners"), ("empty", ""), ("center", "_anticorners"),
             ("horizontal", "_horizontal"), ("vertical", "_vertical"))
    for family, legacy in motifs.items():
        pair = [(_face(f"excessive_utilities:{family}/{role}"),
                 _face(f"extrautils:blocks/ConnectedTextures/{legacy}{suffix}")) for role, suffix in slots]
        if all(target in targets and source in sources for target, source in pair):
            for target, source in pair:
                yield target, source, f"XU connected {family} via complete {legacy} tile set", "trial"


def _old_utilities():
    entries = {
        "ender_collector/antenna_top_off": "enderCollectorTop2_disabled",
        "ender_collector/antenna_top_on": "enderCollectorTop2", "ender_collector/base_top": "enderCollectorTop1",
        "ender_collector/bottom": "enderCollectorBottom", "ender_collector/side_off": "enderCollectorSide_disabled",
        "ender_collector/side_on": "enderCollectorSide", "ender_marker": "endMarker", "ender_quarry/side_on":
        "enderQuarry_active", "ender_quarry/side_finished": "enderQuarry_finished",
        "ender_quarry/top_on": "enderQuarry_top_active", "ender_quarry_upgrade/arm": "quarry_upgrades/quarryUpgradeArm",
        "ender_thermic_pump/bottom": "enderThermicPump", "filing_cabinet/advanced_back": "filingcabinet_back_diamond",
        "filing_cabinet/base_back": "filingcabinet_back", "qed/side_on": "enderConstructor_side_enabled",
        "qed/top_on": "enderConstructor_top_enabled", "last_millennium_portal": "dark_portal",
        "magical_wood": "ConnectedTextures/magic_wood_corners", "drum/iron/center": "drum_side",
        "drum/iron/top": "drum_top", "drum/reinforced/center": "drum_side2", "drum/reinforced/top": "drum_top2",
        "transfer_pipe/pipe": "pipes", "transfer_node/back": "extractor_base",
        "transfer_node/energy": "extractor_energy",
        "transfer_node/item": "extractor_extract", "transfer_node/fluid": "extractor_liquid",
        "transfer_node/retrieval/item": "extractor_extract_remote",
        "transfer_node/retrieval/fluid": "extractor_liquid_remote", "redstone_clock/off": "timer",
        "square_glass": "glassQuadrants", "diamond_etched_computational_matrix": "diamondCore",
    }
    for member, donor in entries.items():
        yield f"excessive_utilities:{member}", "extrautils:blocks/" + donor

    for metal, suffix in (("wooden", "_wood"), ("iron", ""), ("golden", "_gold"), ("diamond", "_diamond")):
        for role in ("base", "side"):
            yield f"excessive_utilities:spike/{metal}/{role}", f"extrautils:blocks/spike_{role}{suffix}"
    for metal, base in (("copper", "copper_block"), ("netherite", "netherite_block"), ("stone", "stone")):
        for role in ("base", "side"):
            yield f"excessive_utilities:spike/{metal}/{role}", base
    for kind, old in (("slightly_larger_chest", "fullblockchest"), ("player_chest", "minichest")):
        for face in ("side", "top", "front"):
            yield f"excessive_utilities:{kind}/{face}", f"extrautils:blocks/{old}_{face}"
    for kind, old in (("item", "trashcan"), ("fluid", "trashcan1"), ("energy", "trashcan2")):
        for role, suffix in (("side", ""), ("bottom", "_bottom"), ("top", "_top")):
            yield f"excessive_utilities:trash_can/{kind}/{role}", f"extrautils:blocks/{old}{suffix}"
    # The old Extra Utilities generators are multi-face sheets. Industrial Foregoing has
    # separate faces, including the matching niche variants, which can be mapped directly.
    for generator in (
        "culinary", "death", "disenchantment", "ender", "explosive", "frosty", "furnace", "halitosis",
        "heated_redstone", "magmatic", "nether_star", "overclocked", "pink", "potion", "slimy", "survival",
    ):
        root = f"excessive_utilities:generator/{generator}/"
        donor = {
            "nether_star": "netherstar", "slimy": "slimey", "survival": "furnace",
            "heated_redstone": "crimed", "overclocked": "rocket",
        }.get(generator, generator)
        faces = "industrialforegoing:generators/generator_"
        if generator == "survival":
            yield root + "front", "actuallyadditions:coal_generator_front"
        yield root + "front", faces + "front_" + donor
        yield root + "side", faces + "side_" + donor, faces + "side"
        for face in ("bottom", "top"):
            yield root + face, "industrialforegoing:base/" + face


def _equipment():
    # No inserts in the 1.7-era donor for these later machines. Keep the different front panels
    # and materials, using a single related machine family for its sides and top if available.
    for face in ("bottom", "side", "top"):
        yield f"excessive_utilities:machine_base/{face}", f"thermal:machines/machine_frame_{face}"
        yield f"excessive_utilities:machine_block/{face}", f"thermal:machines/machine_{face}"
        yield f"excessive_utilities:wireless_fe_transmitter/{face}", f"thermal:cells/energy_cell_{face}"
        yield f"excessive_utilities:quantum_quarry_actuator/{face}", f"rftoolsbase:base/machine{face}"
    alternatives = {
        "block_of_demon_metal": "alltheores:signalum_block", "block_of_enchanted_metal": "alltheores:electrum_block",
        "creative_energy_source": "ae2:creative_energy_cell", "creative_mill/side": "create:creative_casing",
        "creative_mill/top": "powah:energy_cell_creative", "creative_harvest": "actuallyadditions:farmer_front",
        "crusher/off": "actuallyadditions:crusher_front", "enchanter/face_off": "enchanting_table_side",
        "enchanter/side": "enchanting_table_bottom", "enchanter/top": "enchanting_table_top",
        "ender_flux_crystal/bottom": "end_stone", "ender_flux_crystal/top": "ae2:dense_energy_cell_0",
        "ender_flux_crystal/top_on": "ae2:dense_energy_cell_4", "ender_flux_crystal/side": "quark:ender_watcher",
        "ender_flux_crystal/side_on": "quark:ender_watcher_on", "indexer/side": "quark:iron_plate",
        "indexer/front": "rftoolsutility:logic/machineinvchecker", "lapis_caelestis": "chisel:large_tile/lapis_block",
        "mechanical/back": "piston_bottom", "mechanical/miner": "actuallyadditions:block_breaker_front",
        "mechanical/user": "actuallyadditions:block_placer_front",
        "mechanical/scanner": "rftoolsutility:logic/machinesensor",
        "mechanical/side": "create:andesite_casing", "mill/base": "create:machine_base_top",
        "mill/manual/side": "create:andesite_casing", "mill/manual/top": "create:millstone",
        "mill/panel/lunar": "daylight_detector_inverted_top", "mill/panel/solar": "powah:solar_panel_top",
        "mill/panel/side": "daylight_detector_side", "mill/wind": "create:windmill_bearing_side",
        "mill/fire": "powah:thermo_generator_heater", "mill/lava": "powah:thermo_generator_blazing_top",
        "mill/dragon_egg/side": "obsidian", "mill/dragon_egg/top": "quark:duskbound_block",
        "mini_chest": "extrautils:blocks/minichest_front", "player_chest/bottom": "extrautils:blocks/minichest_top",
        "quantum_quarry": "rftoolsbuilder:machinebuilder", "resturbed_mob_spawner": "spawner",
        "resonator/bottom": "thermal:machines/machine_bottom", "resonator/side": "actuallyadditions:empowerer_side",
        "resonator/top": "actuallyadditions:empowerer_top", "spike/creative/base": "create:creative_casing",
        "spike/creative/side": "create:refined_radiance_block", "terraformer/base": "thermal:machines/machine_bottom",
        "terraformer/controller": "rftoolsutility:machineenvironmentalcontroller",
        "terraformer/heater": "mekanism:fuelwood_heater/front",
        "terraformer/cooler": "thermal:machines/machine_chiller",
        "terraformer/humidifier": "actuallyadditions:fluid_placer_front", "terraformer/dehumidifier":
        "actuallyadditions:fluid_collector_front", "terraformer/magic_absorption": "ae2:energy_cell_0",
        "terraformer/magic_infuser": "ae2:energy_cell_4", "terraformer/top": "thermal:machines/machine_top",
        "trash_can/chest/bottom": "extrautils:blocks/trashcan_bottom", "trash_can/chest/side": "quark:iron_plate",
        "trash_can/chest/top": "extrautils:blocks/trashcan_top", "trash_can/chest/front": "extrautils:blocks/trashcan",
        "wireless_fe_battery/side": "actuallyadditions:battery_box_side",
        "wireless_fe_battery/top": "actuallyadditions:battery_box_top",
    }
    for target, source in alternatives.items():
        yield f"excessive_utilities:{target}", source


def _decor():
    for index, dye in enumerate(DYES):
        yield f"bibliocraft:bookcase/book_{index}", dye + "_terracotta"
        yield f"bibliocraft:bookcase/rainbow/book_{index}", dye + "_concrete"
        yield f"merrymaking:present/present_{index + 1}", f"chisel:braid/{dye}_concrete", dye + "_glazed_terracotta"
    for index, dye in enumerate(("red", "green", "yellow", "blue"), 17):
        yield f"merrymaking:present/present_{index}", f"chisel:panel/{dye}_concrete"
    for dye in ("orange", "red", "yellow"):
        yield f"mcwholidays:{dye}_oak_leaves", f"autumnity:{dye}_maple_leaves", f"biomesoplenty:{dye}_maple_leaves"
    for part in ("bottom", "top", "side"):
        yield f"merrymaking:cake/fruitcake_{part}", "cake_" + part
        yield f"supplementaries:lunch_basket_{part}", "farmersdelight:basket_" + part
    for part in ("top", "bottom"):
        yield f"supplementaries:gold_door_{part}", f"createdeco:palettes/doors/brass_door_{part}"
        yield f"supplementaries:netherite_door_{part}", f"createdeco:palettes/doors/locked_industrial_iron_door_{part}"
        yield f"supplementaries:iron_gate_{part}", "iron_bars"
        yield f"supplementaries:gold_gate_{part}", "quark:gold_bars"
    for species, material in (
        ("forbidden_arcanus/way_sign_arcane_edelwood", "biomesoplenty:umbran_planks"),
        ("forbidden_arcanus/way_sign_cherrywood", "cherry_planks"),
        ("forbidden_arcanus/way_sign_edelwood", "dark_oak_planks"),
        ("forbidden_arcanus/way_sign_fungyss", "warped_planks"),
        ("forbidden_arcanus/way_sign_mysterywood", "crimson_planks"),
        ("iceandfire/way_sign_dreadwood", "stripped_dark_oak_log"),
        ("mowziesmobs/way_sign_painted_acacia", "acacia_planks"), ("pokecube/way_sign_enigma", "purple_terracotta"),
    ):
        yield f"supplementaries:way_signs/{species}", material

    decorations = {
        "bibliocraft": {
            "typewriter_paper": "domum_ornamentum:extra/paper_extra", "clipboard_front": "quark:paper_wall",
            "clipboard_back": "stripped_oak_log", "cookie_jar_side": "chisel:thin/glass",
            "cookie_jar_bottom": "chisel:thin/glass",
            "display_case_glass": "quark:framed_glass", "fancy_crafter_glass": "create:palettes/tiled_glass",
            "fancy_lantern_glass": "chisel:light/glass", "fancy_sign": "stripped_spruce_log",
            "gold_chain": "copper_chain",
            "sword_pedestal_base": "polished_blackstone", "sword_pedestal_side": "chisel:pillar/blackstone",
            "printing_table_bottom": "stripped_oak_log", "printing_table_side": "crafting_table_side",
            "printing_table_front": "crafting_table_front", "iron_printing_table_side": "quark:iron_plate",
            "iron_printing_table_front": "chisel:vents/iron_block", "disc_rack": "dark_oak_planks",
            "fancy_crafter_left": "crafting_table_side", "fancy_crafter_right": "crafting_table_side",
            "fancy_crafter_back": "crafting_table_front", "iron_fancy_armor_stand": "iron_block",
        },
        "merrymaking": {
            "present/stocking_present_1": "aether:miscellaneous/present_side", "roof/roof": "quark:red_shingles",
            "roof/snow": "snow", "fireplace/fireplace_log": "spruce_log",
            "fireplace/fireplace_log_inside": "spruce_log_top", "fireplace/burned_log": "basalt_side",
            "deco/torch": "torch", "deco/metal": "iron_block", "deco/white": "white_concrete",
            "deco/greenery": "spruce_leaves", "deco/mug": "white_terracotta", "dreidel/dreidel_blue": "blue_concrete",
            "leaves/leaves_spruce": "spruce_leaves", "leaves/leaves_spruce_full": "spruce_leaves",
            "leaves/tree_leaves": "biomesoplenty:fir_leaves", "leaves/leaves_spruce_holly": "azalea_leaves",
            "pie/pie_bottom": "farmersdelight:pie_bottom", "pie/pie_side": "farmersdelight:pie_side",
            "pie/pumpkin_top": "farmersdelight:apple_pie_top", "tray/quartz_platter": "quartz_block_top",
            "sapling/holly_sapling": "biomeswevegone:holly/grower_item", "sapling/tiny_spruce": "spruce_sapling",
            "stripped_bamboo_alt": "stripped_bamboo_block", "lamp_post/lamp_post": "redstone_lamp",
            "lamp_post/lamp_post_on": "redstone_lamp_on", "mkeka/mkeka": "quark:bamboo_mat",
        },
        "mcwholidays": {
            "dark_blue_present": "chisel:panel/blue_concrete", "dark_blue_present_top": "blue_glazed_terracotta",
            "golden_balloon_top": "gold_block", "golden_balloon": "gold_block", "pumpkin_balloon": "pumpkin_side",
            "pumpkin_balloon_top": "pumpkin_top", "pine": "biomesoplenty:fir_leaves", "spruce_leaves": "spruce_leaves",
            "christmas_tree": "spruce_sapling", "stone_plain_gravestone": "smooth_stone",
            "stone_outlined_gravestone": "chiseled_stone_bricks", "chaotic_cobweb": "cobweb",
            "mixed_oak_leaves": "biomesoplenty:flowering_oak_leaves", "brown_oak_leaves": "autumnity:maple_leaves",
            "lit_evil_pumpkin": "autumnity:redstone_jack_o_lantern_on", "lit_friendly_pumpkin": "jack_o_lantern",
            "lit_screaming_pumpkin": "autumnity:ender_jack_o_lantern", "lit_shocked_pumpkin":
            "autumnity:soul_jack_o_lantern", "lit_smile_pumpkin": "autumnity:cupric_jack_o_lantern",
            "carved_evil_pumpkin": "autumnity:redstone_jack_o_lantern", "carved_friendly_pumpkin": "carved_pumpkin",
        },
        "supplementaries": {
            "ash": "biomeswevegone:volcanic_ash_block", "ash_bricks": "chisel:small_bricks/gray_concrete",
            "ashen_basalt": "basalt_side", "bamboo_spikes_base": "bamboo_block", "blackboard": "black_concrete",
            "blackboard_back": "oak_planks", "blackboard_side": "stripped_oak_log", "blackboard_black": "black_wool",
            "blackboard_white": "white_concrete", "blackboard_grid": "chisel:panel/black_concrete",
            "blackstone_lamp": "quark:black_crystal_lamp_on", "blackstone_lamp_top": "polished_blackstone",
            "deepslate_lamp": "redstone_lamp_on", "deepslate_lamp_top": "polished_deepslate",
            "stone_lamp": "quark:white_crystal_lamp_on", "stone_lamp_top": "smooth_stone",
            "cabin_siding_end": "spruce_log_top", "cabin_siding_side": "chisel:crude_horizontal/spruce_planks",
            "cage_base": "quark:iron_plate", "cage_side": "iron_bars", "cage_top": "iron_trapdoor",
            "cannon_particle": "iron_block", "cannonball": "polished_blackstone", "clock_side": "spruce_planks",
            "clock_side_2": "stripped_spruce_log", "crank_base": "quark:iron_plate", "crank_handle": "stripped_oak_log",
            "daub": "white_terracotta", "dirt_moist": "mud", "doormat": "farmersdelight:canvas_rug",
            "feather_block": "white_wool", "fire_pit_bottom": "campfire_log", "fire_pit_side": "campfire_log",
            "flint_block": "chisel:cracked/coal_block", "flag_post": "stripped_oak_log",
            "flower_box_sides": "chisel:shipping_crate/oak_planks", "flower_box_top": "dirt",
            "fodder": "farmersdelight:straw_bale_side", "globe_stand": "stripped_dark_oak_log",
            "gold_trapdoor": "createdeco:palettes/doors/brass_trapdoor", "golden_urn": "gold_block",
            "golden_urn_top": "chisel:panel/gold_block",
            "gravel_bricks": "extrautils:blocks/ConnectedTextures/gravel_brick",
            "item_shelf": "spruce_planks", "jar_side": "glass", "jar_bottom": "glass", "jar_top": "glass",
            "jar_cork": "stripped_oak_log_top", "lapis_bricks": "chisel:panel/lapis_block",
            "lapis_bricks_2": "chisel:panelclassic/lapis_block", "lapis_bricks_top": "chisel:large_tile/lapis_block",
            "lunch_basket_cloth": "create:table_cloth/red", "netherite_trapdoor":
            "createdeco:palettes/doors/industrial_iron_trapdoor", "notice_board_front": "stripped_oak_log",
            "notice_board_front_full": "cartography_table_top", "notice_board_side": "oak_planks",
            "notice_board_top": "stripped_oak_log_top", "pedestal_bottom": "smooth_stone",
            "pedestal_side": "quartz_pillar", "pedestal_top": "quartz_pillar_top", "pedestal_full": "quartz_block_side",
            "planter_side": "terracotta", "planter_bottom": "red_terracotta", "planter_bottom_soul": "soul_soil",
            "planter_side_soul": "brown_terracotta", "raked_gravel": "extrautils:blocks/ConnectedTextures/gravel_road",
            "rope": "farmersdelight:rope", "sack_bottom": "quark:berry_sack_bottom",
            "sack_bottom2": "quark:cocoa_beans_sack_bottom", "sack_front": "quark:cocoa_beans_sack",
            "sack_top": "quark:cocoa_beans_sack_top", "safe_side": "quark:iron_plate",
            "safe_bottom": "chisel:brick/iron_block", "salt/halite": "alltheores:salt_block",
            "salt/halite_top": "alltheores:salt_block", "salt/salt_bricks": "chisel:small_bricks/white_concrete",
            "soap_block": "light_blue_concrete", "speaker_side": "note_block", "speaker_bottom": "jukebox_side",
            "speaker_front": "chisel:vents/iron_block", "spring_launcher_bottom": "piston_bottom",
            "spring_launcher_side": "piston_side", "spring_launcher_inner": "piston_inner",
            "spring_launcher_top": "piston_top", "statue_base": "smooth_stone", "sugar": "white_concrete_powder",
            "urn_side": "terracotta", "urn_top": "decorated_pot_top", "wicker_fence_side": "quark:bamboo_mat_side",
            "wicker_fence_top": "quark:bamboo_mat",
        },
    }
    for namespace, entries in decorations.items():
        for name, donor in entries.items():
            yield namespace + ":" + name, donor


def _icons():
    for wood in WOODS:
        yield f"supplementaries:way_signs/way_sign_{wood}", wood + "_sign"
    for dye in DYES:
        yield f"patchouli:book_{dye}", f"patchouli:items/book_{dye}"
        yield f"handcrafted:sheet/{dye}_sheet", f"comforts:hammock_{dye}"
        yield f"handcrafted:cushion/{dye}_cushion", f"comforts:sleeping_bag_{dye}"
        yield f"supplementaries:buntings/bunting_{dye}", f"farmersdelight:{dye}_hanging_canvas_sign"
    for dye in EXTRA_DYES:
        yield (f"dyenamicsandfriends:handcrafted/cushion/{dye}_cushion",
               f"dyenamicsandfriends:comforts/sleeping_bag/{dye}")
        yield f"dyenamicsandfriends:handcrafted/sheet/{dye}_sheet", f"dyenamicsandfriends:comforts/hammock/{dye}"
        yield f"dyenamicsandfriends:quark/rune/{dye}", f"dyenamicsandfriends:quark/shard/{dye}"

    for style, metal in (
        ("bell", "brass"), ("chain", "wrought_iron"), ("covered", "black_steel"), ("cross", "steel"),
        ("festive", "rose_gold"), ("striped", "bronze"), ("tavern", "copper"),
    ):
        yield f"mcwlights:{style}_lantern", f"tfc:items/metal/lamp/{metal}"

    icons = {
        "bibliocraft": {
            "gold_lantern": "tfc:items/metal/lamp/gold", "gold_soul_lantern": "tfc:items/metal/lamp/blue_steel",
            "stockroom_catalog": "bibliocraft:items/checklist", "typewriter_page": "paper",
            "gold_chain": "copper_chain",
        },
        "mcwlights": {"golden_chain": "copper_chain"},
        "mcwholidays": {"candy_cane": "aether:food/candy_cane"},
        "handcrafted": {
            "hammer": "quark:hammer", "fancy_painting": "painting", "stackable_book": "book",
            "crockery/wood_bowl": "bowl", "crockery/white_plate": "bibliocraft:items/plate",
            "crockery/white_cup": "actuallyadditions:empty_cup",
        },
        "supplementaries": {
            "daggers/dagger_stone": "aquaculture:stone_fillet_knife", "daggers/dagger_copper":
            "tfc:items/metal/knife/copper", "daggers/dagger_wood": "aquaculture:wooden_fillet_knife",
            "rope": "farmersdelight:rope", "key": "mcwwindows:key", "quiver_full": "tfc:items/quiver",
            "antique_map": "twilightforest:items/emptyMagicMap", "cartographers_quill": "feather",
            "antique_ink": "ink_sac", "candy_christmas": "aether:food/candy_cane", "candy_halloween":
            "croptopia:candy_corn", "wrench": "thermal:wrench", "dragon_banner_pattern": "creeper_banner_pattern",
            "mining_lantern": "tfc:items/metal/lamp/wrought_iron", "tattered_book": "book",
            "crank": "appliedenergistics2:items/ItemMaterial.WoodenCrank", "ash": "biomesoplenty:items/ash",
            "ash_brick": "nether_brick", "gold_door": "createdeco:brass_door",
            "netherite_door": "createdeco:locked_industrial_iron_door",
            "warding_bell": "bell", "cured_flesh": "farmersdelight:bacon",
        },
        "refurbished_furniture": {
            "wrench": "pipez:wrench", "bread_slice": "croptopia:toast", "cheese_sandwich": "croptopia:grilled_cheese",
            "cooked_meatlovers_pizza": "croptopia:supreme_pizza", "cooked_vegetable_pizza": "croptopia:pizza",
            "package": "buildcraftsilicon:items/package",
        },
        "merrymaking": {
            "candy_cane": "aether:food/candy_cane", "gingerbread_cookie": "aether:food/gingerbread_man",
            "star": "nether_star", "mint_cocoa": "farmersdelight:hot_cocoa", "merrymanual": "patchouli:items/book_red",
            "peppermint_extract": "harvestcraft:items/peppermintItem", "apple": "apple",
            "present": "ars_nouveau:present",
            "cooked_ham": "farmersdelight:smoked_ham", "cookie_dough": "actuallyadditions:dough",
            "gingerbread_dough": "create:dough", "fudge": "harvestcraft:items/chocolatecaramelfudgeItem",
            "green_beer": "croptopia:beer", "mug": "actuallyadditions:empty_cup", "ground_ginger": "croptopia:ginger",
            "iron_upgrade_smithing_template": "apotheosis:items/iron_upgrade_smithing_template",
            "diamond_upgrade_smithing_template": "apotheosis:items/diamond_upgrade_smithing_template",
        },
        "excessive_utilities": {
            "pipe_wrench": "pipez:wrench", "wrench": "bigreactors:wrench", "trowel": "quark:trowel",
            "magical_apple": "golden_apple", "manual": "patchouli:items/book_gray", "contract": "paper",
            "enchanted_book_skeleton": "enchanted_book", "red_orchid": "poppy",
        },
    }
    for namespace, entries in icons.items():
        for name, donor in entries.items():
            yield namespace + ":" + name, donor
    yield "structurize:blockcactusdoor", "biomesoplenty:willow_door"
    yield "structurize:buildtoolplusplus", "extrautils:items/builderswand"
    yield "structurize:shapetool", "chisel:chisel"
    yield "mcwtrpdoors:print_swamp", "mcwtrpdoors:print_tropical"
    yield "mcwtrpdoors:print_blossom", "mcwtrpdoors:print_bamboo"
    yield "mcwtrpdoors:print_whispering", "mcwtrpdoors:print_mystic"
    yield "handcrafted:hammer", "mcwwindows:hammer", "apotheosis:items/hammer"
    yield "supplementaries:wrench", "forestry:items/wrench"
    yield "bibliocraft:gold_chain", "everythingcopper:copper_chain"
    yield "mcwlights:golden_chain", "everythingcopper:copper_chain"

    for suffix in ("ingot", "nugget"):
        yield f"excessive_utilities:demon_{suffix}", f"alltheores:signalum_{suffix}"
        yield f"excessive_utilities:enchanted_{suffix}", f"alltheores:electrum_{suffix}"
        yield f"excessive_utilities:evil_infused_iron_{suffix}", f"tfc:items/metal/{suffix}/black_steel"
    for level, suffix in (("", ""), ("_magical", "_ii"), ("_ultimate", "_iii")):
        yield f"excessive_utilities:speed_upgrade{level}", f"actuallyadditions:drill_upgrade_speed{suffix}"
    for role, donor in (
        ("angel_ring/demon", "evilcraft:vengeance_ring"), ("angel_ring/squid", "aether:accessories/ice_ring"),
        ("angel_ring/bat", "aether:accessories/iron_ring"), ("angel_ring/feather", "ars_nouveau:jump_ring"),
        ("angel_ring/butterfly", "aether:accessories/zanite_ring"), ("red_coal", "evilcraft:blood_waxed_coal"),
    ):
        yield f"excessive_utilities:{role}", donor

    legacy = {
        "advanced_item_filter": "filter2", "angel_ring/gold": "angelRing", "soul_fragment": "mini-soul",
        "creative_builders_wand/base": "creativebuilderswand",
        "creative_builders_wand/outline": "creativebuilderswand1",
        "heating_coil/base": "heatingElement",
        "paintbrush/base": "paintbrush_base", "paintbrush/brush": "paintbrush_brush",
        "unstable_tools/axe_base": "defoliageAxe", "unstable_tools/hoe_base": "temporalHoe",
        "unstable_tools/pickaxe_base": "destructionpickaxe", "unstable_tools/shears_base": "shears",
        "unstable_tools/shovel_base": "erosionShovel", "unstable_tools/sword_base": "ethericsword",
    }
    for name, old in legacy.items():
        yield f"excessive_utilities:{name}", f"extrautils:items/{old}"


# For installations without the original Macaw's Doors sheets. Each lower panel follows the
# wood, while window designs on the upper half borrow the corresponding vanilla door style.
# Where Chisel lacks the species, try the same timber in a different panel before an analogue.
_DOOR_DESIGNS = {
    "bamboo": ("crude_vertical", "bamboo"), "barn": ("shipping_crate", None),
    "beach": ("crude_horizontal", "jungle"), "classic": ("encased", "oak"),
    "cottage": ("crude_paneling", "spruce"), "four_panel": ("paneling", "dark_oak"),
    "modern": ("encased_smooth", "biomesoplenty:fir"), "mystic": ("braid", "warped"),
    "nether": ("log_bordered", "crimson"), "paper": ("smooth", "birch"), "swamp": ("vertical", "mangrove"),
    "tropical": ("large", "acacia"), "waffle": ("stacked", "cherry"),
}

_TRAPDOOR_DESIGNS = {
    "bamboo": "crude_vertical", "barn": "shipping_crate", "barred": "crude_horizontal", "beach": "large",
    "blossom": "ornate", "classic": "encased", "cottage": "crude_paneling", "four_panel": "paneling",
    "glass": "encased_smooth", "mystic": "braid", "paper": "smooth", "swamp": "vertical",
    "tropical": "stacked", "whispering": "log_bordered",
}

_METAL_DOORS = {
    "jail": "iron", "metal": "createdeco:palettes/doors/industrial_iron",
    "metal_windowed": "createdeco:palettes/doors/andesite", "metal_hospital": "createdeco:palettes/doors/zinc",
    "metal_reinforced": "createdeco:palettes/doors/locked_industrial_iron",
    "metal_warning": "createdeco:palettes/doors/locked_brass", "sliding_glass": "create:glass",
    "store": "create:train",
}


def _doors():
    for wood in WOODS:
        plank = wood + "_planks"
        alternate = {"cherry": "birch", "mangrove": "crimson", "bamboo": "oak"}.get(wood, wood)
        panel = f"farmersdelight:{wood}_cabinet_side"
        lower = f"{wood}_door_bottom"
        upper = f"{wood}_door_top"

        for design, (grain, window) in _DOOR_DESIGNS.items():
            base = f"mcwdoors:{wood}_{design}_door_"
            yield base + "lower", f"chisel:{grain}/{plank}", lower, panel, plank
            if window:
                yield base + "upper", window + "_door_top", upper
            else:
                yield base + "upper", f"chisel:{grain}/{plank}", panel, upper
        yield f"mcwdoors:{wood}_barn_glass_door_upper", upper
        for end, half in (("lower", "bottom"), ("upper", "top")):
            yield f"mcwdoors:glass/{wood}_glass_door_{end}", f"create:glass_door_{half}"
            yield f"mcwdoors:japanese_{wood}_{end}", "chisel:japanese/glass", "quark:paper_wall"
            yield f"mcwdoors:{wood}_japanese_door_{end}", "chisel:japanese2/glass", "quark:paper_wall_sakura"
            yield f"mcwdoors:stable/{wood}_stable_door_{end}", f"chisel:encased_large/{plank}", panel, plank
            yield f"mcwdoors:western/{wood}_western_door_{end}", f"chisel:crude_horizontal/{plank}", _timber(wood)
        yield f"mcwdoors:stable_head/{wood}_stable_head_door_lower", f"chisel:vertical/{plank}", _timber(wood)
        for design, grain in _TRAPDOOR_DESIGNS.items():
            base = f"mcwtrpdoors:{design}/{wood}_{design}_trapdoor"
            if design == "glass":
                yield base, wood + "_trapdoor", "chisel:steelframe/glass"
            elif design == "blossom":
                yield base, "quark:blossom_trapdoor", "cherry_trapdoor"
            elif design == "barred":
                yield base, f"chisel:{grain}/{plank}", "iron_trapdoor"
            else:
                yield base, f"chisel:{grain}/{plank}", f"chisel:{grain}/{alternate}_planks", wood + "_trapdoor"

    for design, material in _METAL_DOORS.items():
        for end, half in (("lower", "bottom"), ("upper", "top")):
            yield f"mcwdoors:{design}_door_{end}", f"{material}_door_{half}"
    yield "mcwtrpdoors:metal_warning_trapdoor", "createdeco:palettes/doors/brass_trapdoor"
    yield "mcwdoors:glass", "chisel:thin/glass"
    yield "mcwdoors:bamboo_log", "bamboo_block"
    for half in ("top", "bottom"):
        for color in ("white", "black", "gray", "silver"):
            tone = "light_gray" if color == "silver" else color
            yield f"mcwdoors:garage_{color}_door_{half}", f"chisel:layer/{tone}_concrete"
        yield f"mcwdoors:iron_portcullis_door_{half}", "iron_bars"
        yield f"mcwdoors:wooden_portcullis_door_{half}", "quark:bamboo_ladder"


def _world_sprites():
    # Names from the installed Macaw's Doors models. A barn window shares a panel with the solid barn door.
    # The stable head uses the stable's lower panel, with its own "_lower" sheet on the upper half.
    for wood in WOODS:
        for design in (*_DOOR_DESIGNS, "whispering"):
            name = f"{wood}_{design}_door"
            yield name, name + "_lower", name + "_upper"
        for design in ("glass", "stable", "western"):
            name = f"{wood}_{design}_door"
            yield name, f"{design}/{name}_lower", f"{design}/{name}_upper"
        yield f"{wood}_barn_glass_door", f"{wood}_barn_door_lower", f"{wood}_barn_glass_door_upper"
        yield (f"{wood}_stable_head_door", f"stable/{wood}_stable_door_lower",
               f"stable_head/{wood}_stable_head_door_lower")
        yield f"{wood}_japanese_door", f"japanese_{wood}_lower", f"japanese_{wood}_upper"
        yield f"{wood}_japanese2_door", f"{wood}_japanese_door_lower", f"{wood}_japanese_door_upper"
    for design in _METAL_DOORS:
        yield f"{design}_door", f"{design}_door_lower", f"{design}_door_upper"


def _glass_frame(model):
    # Bark doors have no pair of flat sprites. Their real-world model has two one-eighth width
    # side rails around an inset pane. Keep the same log and glass resources for these icons.
    data = json.loads(model)
    pieces = []
    for x1, y1, x2, y2 in ((4, 0, 5, 16), (11, 0, 12, 16), (5, 0, 11, 1), (5, 15, 11, 16)):
        faces = {side: {"texture": "#bottom"} for side in ("north", "south", "east", "west", "up", "down")}
        pieces.append({"from": [x1, y1, 7.5], "to": [x2, y2, 8.5], "faces": faces})
    glass = {side: {"texture": "#top", "uv": [0, 0, 16, 16]} for side in ("north", "south")}
    pieces.append({"from": [5, 1, 8], "to": [11, 15, 8], "faces": glass})
    data["elements"] = pieces
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("ascii")


def _inventory_materials():
    for name, lower, upper in _world_sprites():
        yield name, "mcwdoors:block/" + lower, "mcwdoors:block/" + upper, False
    for wood in WOODS:
        kind = "stem" if wood in ("warped", "crimson") else "bark"
        log = wood + ("_stem" if kind == "stem" else "_log")
        namespace = "mcwdoors" if wood == "bamboo" else "minecraft"
        yield f"{wood}_{kind}_glass_door", f"{namespace}:block/{log}", "minecraft:block/glass", True


def redirect(originals, active, records):
    """Use the two covered world sprites for generated inventory doors. Retain custom models and icons."""
    from .Masonry import _door_model

    mapped = {row["target"] for row in (records.values() if isinstance(records, dict) else records)}
    result = {}
    for name, lower, upper, framed in _inventory_materials():
        model = f"assets/mcwdoors/models/item/{name}.json"
        icon = _icon("mcwdoors:" + name)
        if model in active or icon in active or icon in mapped or model not in originals or icon not in originals:
            continue
        # Inventory metadata carries the size and CRC of the original JSON. Match only the audited layout
        # before replacing a generated model. This also avoids replacing custom overrides on a future version.
        item = {"parent": "item/generated", "textures": {"layer0": "mcwdoors:item/" + name}}
        data = (json.dumps(item, indent=4) + "\n").encode("ascii")
        if tuple(originals[model]) != (len(data), f"{zlib.crc32(data):08x}"):
            continue
        faces = [_member(*sprite.split(":")) for sprite in (lower, upper)]
        if all(f in mapped or (f in active and active[f] != originals.get(f)) for f in faces):
            door = _door_model(lower, upper)
            result[model] = _glass_frame(door) if framed else door
    return result


def propose(targets, sources):
    emitted = set()
    for target, source, reason, tier in _legacy_sets(targets, sources):
        emitted.add(target)
        yield target, source, reason, tier

    groups = (
        (_cabinetry, _face, "Timber and cupboard faces"),
        (_doors, _face, "Macaw door and hatch panels"),
        (_trim, _face, "Mouldings and ceramics"),
        (_dyes, _face, "Dyed furniture and building materials"),
        (_compatibility, _face, "Extended dye compatibility"),
        (_architecture, _face, "Architecture and decorative materials"),
        (_old_utilities, _face, "Extra Utilities predecessor and related blocks"),
        (_decor, _face, "Seasonal and household materials"),
        (_equipment, _face, "Machine housings and components"),
        (_icons, _icon, "Furnishing and accessory icons"),
    )
    for candidates, member, label in groups:
        for name, *choices in candidates():
            target = member(name)
            if target not in targets or target in emitted:
                continue
            for choice in choices:
                source = member(choice)
                if source in sources and source != target:
                    emitted.add(target)
                    yield target, source, f"{label}, {name} via {choice}", "trial"
                    break
