"""Decoration trials. All image references are to complete, existing sprites."""
import json
import zlib


_DYES = (
    "white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray",
    "cyan", "purple", "blue", "brown", "green", "red", "black",
)
_WOODS = (
    "acacia", "bamboo", "birch", "cherry", "crimson", "dark_oak", "jungle", "mangrove", "oak", "spruce", "warped",
)


def _supplementaries():
    # Trapped boxes use a separate front face. Use a distinct wrapping pattern to keep them identifiable.
    for dye in _DYES:
        yield f"presents/present_trapped_{dye}", f"chisel:braid/{dye}_concrete", f"{dye}_glazed_terracotta"
        # The wall, ceiling and free-hanging art must remain cutouts. A full block of fabric would fill the gap.
        yield f"buntings/wall_bunting_{dye}", f"farmersdelight:item/{dye}_hanging_canvas_sign"
        yield f"buntings/bunting_{dye}", f"farmersdelight:item/{dye}_hanging_canvas_sign"

    for name, donor in {
        "presents/present_bottom": "red_concrete", "presents/present_inside": "red_wool",
        "presents/present_side": "aether:miscellaneous/present_side",
        "presents/present_side_2": "chisel:blocks/present/red",
        "presents/present_top": "aether:miscellaneous/present_top",
        "presents/present_trapped": "chisel:braid/red_concrete",
        "awnings/awning": "create:sail/canvas_white", "awnings/awning_side": "white_wool",
        "awnings/awning_green2": "create:sail/canvas_green",
        "books/book_light_green": "lime_concrete", "books/book_red1": "red_terracotta",
        "books/book_and_quill": "brown_wool", "books/book_enchanted": "purple_glazed_terracotta",
        "books/book_gene": "cyan_terracotta", "books/book_tattered": "brown_terracotta",
        "books/book_tome": "chisel:ornate/blue_concrete", "books/book_written": "red_concrete",
        "bamboo_spikes_base_tipped": "stripped_bamboo_block",
        "brittlestone/brittlestone_brick": "chisel:small_bricks/stone",
        "brittlestone/brittlestone_side": "chisel:solid_bricks/stone",
        "brittlestone/brittlestone_top": "chisel:panel/stone",
        "brittlestone/brittlestone_side_break_0": "cracked_stone_bricks",
        "brittlestone/brittlestone_side_break_1": "chisel:cracked_bricks/stone",
        "brittlestone/brittlestone_side_break_2": "chisel:cracked/stone",
        "brittlestone/brittlestone_top_break_0": "chisel:dent/stone",
        "brittlestone/brittlestone_top_break_1": "chisel:cracked/stone",
        "brittlestone/brittlestone_top_break_2": "chisel:chaotic_small/stone",
        "stick": "stripped_oak_log", "stick_cross": "stripped_oak_log",
        "blaze_rod": "gold_block", "blaze_rod_cross": "gold_block",
        "breeze_rod": "light_blue_concrete", "breeze_rod_cross": "light_blue_concrete",
        "propelplant_cane": "bamboo_block", "propelplant_cane_cross": "bamboo_block",
        "cracked_bell_top": "create:brass_block", "cracked_bell_side": "chisel:rivets/gold_block",
        "cracked_bell_bottom": "chisel:coin_tails/gold_block_bottom",
        "warding_bell_top": "gold_block", "warding_bell_side": "chisel:star/gold_block",
        "warding_bell_side_on": "chisel:ornate/glowstone", "warding_bell_bottom": "chisel:coin_tails/gold_block_bottom",
        "sconce": "iron_block", "sconce_soul": "polished_blackstone", "sconce_glow": "gold_block",
        "sconce_ender": "purpur_block", "sconce_green": "oxidized_copper", "sconce_nether_brass": "create:brass_block",
        "display_back": "create:flap_display_inside", "display_side": "create:flap_display_side",
        "display_front": "black_concrete", "display_full": "redstone_lamp_on",
        "grouper/grouper_side": "create:andesite_casing", "grouper/grouper_top": "_bdc/observer_top_u",
        "grouper/grouper_front_off": "create:rose_quartz_lamp",
        "grouper/grouper_front_semi": "create:rose_quartz_lamp_dim",
        "grouper/grouper_front_on": "create:rose_quartz_lamp_powered",
        "grouper/grouper_back_off": "observer_back", "grouper/grouper_back_on": "observer_back_on",
        "grouper/grouper_back_semi": "create:rose_quartz_lamp_dim",
        "laser_side_off": "create:copper_redstone_plate", "laser_side_on": "create:copper_redstone_plate_powered",
        "laser_bottom": "piston_bottom", "laser_top_off": "observer_front",
        "pulley_side": "create:pulley_casing", "pulley_top": "create:pulley_top",
        "pulley_top_f": "create:gearbox_top", "pulley_side_chain": "create:elevator_pulley",
        "pulley_side_chain_f": "create:elevator_pulley_coil", "pulley_side_rope": "create:rope_pulley",
        "pulley_side_rope_f": "create:rope_pulley_coil",
        "relayer_side": "create:andesite_casing", "relayer_front": "observer_front",
        "relayer_back_off": "observer_back", "relayer_back_on": "observer_back_on",
        "speaker_bottom": "note_block", "spring_launcher_arm": "piston_side",
        "turn_table_bottom": "piston_bottom", "turn_table_top": "create:gearbox_top",
        "turn_table_side_left": "create:gantry_shaft", "turn_table_side_right": "create:gantry_shaft_flipped",
        "turn_table_side_left_on": "create:gantry_shaft_powered",
        "turn_table_side_right_on": "create:gantry_shaft_powered_flipped",
        "jar_bottom": "thaumcraft:blocks/jar_bottom", "jar_top": "thaumcraft:blocks/jar_top",
        "jar_side": "thaumcraft:blocks/jar_side", "planter_bottom_soul": "mud",
        "golden_urn_top": "chisel:coin_tails/gold_block_bottom", "urn_top": "terracotta",
        "gold_gate_bottom_old": "quark:gold_bars", "gold_gate_top_old": "quark:gold_bars",
        "wicker_fence_side_old": "bamboo_mosaic", "suspicious_gravel_bricks": "chisel:cracked_bricks/andesite",
        "pedestal_side_bottom": "quartz_block_bottom", "pedestal_side_top": "quartz_pillar_top",
        "plants/cantaloupe_block": "pumpkin_side", "plants/honeydew_block": "melon_side",
        "plants/squash_block": "pumpkin_top", "salt/salt_flower": "biomeswevegone:snowdrops",
        "salt/salt_flower_long_bottom": "lilac_bottom", "salt/salt_flower_long_top": "lilac_top",
        "flax_block": "thermal:flax_block_side", "flax_block_bottom": "thermal:flax_block_end",
        "flax_block_top": "thermal:flax_block_end", "flax_pot": "pamhc2crops:flax_stage_3",
        "wild_flax": "pamhc2crops:flax_stage_3",
        "pancake_bottom": "autumnity:pancake_bottom", "pancake_top": "autumnity:pancake_top",
        "pancake_side": "farmersdelight:pie_side",
        "pancake_side_chocolate": "thermal:chocolate_cake_side",
        "pancake_top_chocolate": "farmersdelight:chocolate_pie_top",
        "pancake_side_jam": "cake_side", "pancake_top_jam": "farmersdelight:sweet_berry_cheesecake_top",
        "pancake_side_honey": "thermal:carrot_cake_side", "pancake_top_honey": "farmersdelight:apple_pie_top",
        "pancake_side_syrup": "thermal:spice_cake_side", "pancake_top_syrup": "thermal:spice_cake_top",
    }.items():
        yield name, donor

    # Use one two-part crop family. The eighth growth stage repeats the last native stage.
    for stage in range(8):
        donor = "thermal:flax_" + str(min(6, stage))
        yield f"flax_bottom_{stage}", donor
        if stage >= 4:
            yield f"flax_top_{stage}", donor + "_top"

    for name, donor in {
        "berries": "quark:potted/berries", "berries_vine": "cave_vines_lit",
        "cave_vine": "quark:potted/cave_vines", "cave_vine_vine": "cave_vines",
        "grass": "quark:potted/grass", "large_fern": "fern", "lilac": "quark:potted/lilac",
        "peony": "quark:potted/peony", "peony_vine": "peony_top", "pitcher": "quark:potted/pitcher_plant",
        "rose_bush": "quark:potted/rose", "rose_bush_vine": "rose_bush_top",
        "sugar_cane": "quark:potted/sugar_cane", "sunflower": "quark:potted/sunflower",
        "tall_grass": "quark:potted/tall_grass", "twisting_vine": "twisting_vines",
        "twisting_vine_vine": "twisting_vines_plant", "vine": "vine", "vine_vine": "vine",
        "weeping_vine": "weeping_vines", "weeping_vine_vine": "weeping_vines_plant",
    }.items():
        yield "plants/simple/potted_" + name, donor

    # The display is an overlay with a separate opaque face behind it, unlike the illuminator cubes.
    for level in range(1, 16):
        yield f"display_{level}", f"buildcrafttransport:items/triggers/redstone_{level:02d}"


def _holidays():
    for name, donor in {
        "carved_screaming_pumpkin": "chisel:blocks/pumpkin/pumpkin_face_3_off",
        "carved_shocked_pumpkin": "chisel:blocks/pumpkin/pumpkin_face_4_off",
        "carved_smile_pumpkin": "chisel:blocks/pumpkin/pumpkin_face_5_off",
        "bell_side": "create:brass_block", "bell_top": "gold_block",
        "bell_wall_deco_1": "minecraft:item/bell", "bell_wall_deco_2": "thaumcraft:items/golem_bell",
        "present_wall_deco": "ars_nouveau:item/present", "star_wall_deco": "minecraft:items/nether_star",
        "witch_hat_wall_deco_1": "ars_nouveau:item/witch_hat", "witch_hat_wall_deco_2": "reliquary:item/witch_hat",
        "bat_wall_deco_1": "talismans:items/Bat",
        "pumpkin_wall_deco_1": "farmersdelight:item/stuffed_pumpkin",
        "pumpkin_wall_deco_2": "quark:potted/pumpkin",
        "silver_ornament": "chisel:moon/iron_block", "silver_ornaments": "iron_block",
        "golden_ornaments": "gold_block", "blue_ornaments": "lapis_block", "red_ornaments": "red_concrete",
        "candy_cane_balloon": "chisel:slant/red_concrete", "candy_cane_balloon_top": "red_glazed_terracotta",
        "skeleton_balloon_top": "bone_block_top", "shirt": "white_wool",
        "spruce_leaves": "biomesoplenty:fir_leaves", "pine_snow_covered": "biomesoplenty:snowblossom_leaves",
        "pine_snowy": "biomesoplenty:pine_leaves", "snowy_oak_leaves": "biomesoplenty:flowering_oak_leaves",
        "snowy_spruce_leaves": "biomesoplenty:snowblossom_leaves",
        "snowy_fern": "fern", "snowy_fern_bottom": "large_fern_bottom", "snowy_fern_top": "large_fern_top",
        "snowy_grass": "biomeswevegone:ether/grass", "snowy_grass_bottom": "biomeswevegone:tall_ether_grass_bottom",
        "snowy_grass_top": "biomeswevegone:tall_ether_grass_top", "pumpkin_greenies": "attached_pumpkin_stem",
        "hanging_cobweb": "biomesoplenty:hanging_cobweb", "spooky_cobweb": "biomesoplenty:stringy_cobweb",
        "half_cobweb": "biomesoplenty:hanging_cobweb", "cornered_cobweb": "biomesoplenty:stringy_cobweb",
        "outlined_cobweb": "cobweb", "triangle_cobweb": "biomesoplenty:hanging_cobweb",
        "cobweb_triangle": "biomesoplenty:stringy_cobweb",
    }.items():
        yield name, donor
    for dye in ("blue", "red", "yellow", "green"):
        yield dye + "_candy", f"chisel:slant/{dye}_concrete"
        yield dye + "_candy_slim", f"chisel:slant/{dye}_concrete"


def _merrymaking():
    # The decorative light overlays, flat wires, dreidel letters, and cutout wreath retain their own art.
    for name, donor in {
        "cake/cake_inside": "amendments:double_cake_inner",
        "cake/pudding_top": "thermal:chocolate_cake_top", "cake/pudding_side": "thermal:chocolate_cake_side",
        "deco/cocoa": "tcomplement:blocks/dark_chocolate", "deco/eggnog": "sandstone_top",
        "deco/greenery": "biomesoplenty:fir_leaves", "deco/metal_ornaments": "iron_block",
        "deco/topper/bow": "red_wool", "deco/topper/christmas_star": "gold_block",
        "deco/water": "light_blue_stained_glass", "deco/ornaments_white": "white_glazed_terracotta",
        "deco/gingerbread": "brown_terracotta", "deco/gingerbread1": "chisel:small_bricks/brown_concrete",
        "deco/gingerbread2": "white_terracotta", "pie/sweet_potato_top": "harvestcraft:blocks/pampumpkincheesecake_top",
        "food/chicken_dinner": "farmersdelight:roast_chicken_body",
        "food/ham_tex": "farmersdelight:honey_glazed_ham_body",
        "food/sweet_potato_pie": "farmersdelight:apple_pie_top", "food/gingerbread_cookie": "thermal:spice_cake_inner",
        "food/christmas_cookie_mitten": "red_wool", "food/christmas_cookie_tree": "green_wool",
        "food/christmas_cookie_stocking": "red_glazed_terracotta", "food/wheat": "hay_block_side",
        "food/apple": "red_concrete", "food/carrot": "orange_concrete", "food/beetroot": "red_terracotta",
        "food/potato": "brown_mushroom_block", "food/sweet_potato": "orange_terracotta",
        "food/sweet_berries": "red_wool", "food/corn": "yellow_wool",
        "leaves/leaves_spruce": "biomesoplenty:fir_leaves", "leaves/leaves_spruce_full": "biomesoplenty:pine_leaves",
        "leaves/tree_leaves_snowy": "biomesoplenty:snowblossom_leaves",
        "leaves/leaves_snowy_spruce_full": "biomesoplenty:snowblossom_leaves",
        "leaves/leaves_spruce_holly": "chisel:blocks/leaves/red_roses",
        "leaves/spruce_log_snowy": "spruce_log",
        "fireplace/burning_log": "campfire_log", "fireplace/burning_log_inside": "dark_oak_log_top",
    }.items():
        yield name, donor
    for base in ("large_", ""):
        yield f"leaves/leaves_{base}multi_lights_spruce", "chisel:blocks/leaves/christmasBalls"
        yield f"leaves/leaves_{base}white_lights_spruce", "chisel:blocks/leaves/christmasLights"
    for suffix in ("spruce_full", "snowy_spruce_full"):
        yield "leaves/leaves_multi_lights_" + suffix, "chisel:blocks/leaves/christmasBalls_opaque"
        yield "leaves/leaves_white_lights_" + suffix, "chisel:blocks/leaves/christmasLights_opaque"


_SUPPLEMENTARY_ITEMS = {
    "candy": "pamhc2foodextended:peppermintitem",
    "cannonball": "minecraft:items/fireball", "cracked_bell": "thaumcraft:items/golem_bell",
    "crossbow_rope_arrow": "crossbow_arrow", "confetti_popper": "firework_rocket",
    "goblet": "ic2:items/itemMugEmpty", "goblet_silver": "actuallyadditions:empty_cup",
    "hat_stand": "armor_stand", "lumisene_bottle": "autumnity:sap_bottle",
    "lumisene_bucket": "createaddition:seed_oil_bucket", "lunch_basket_cloth": "farmersdelight:canvas",
    "music_disc_heave_ho": "music_disc_wait", "rope_arrow": "arrow",
    "slice_map": "map", "soap": "thaumcraft:items/soap",
}

_MERRY_ITEMS = {
    "berry_string": "botania:items/red_string", "bottle_of_mint": "botania:slime_bottle",
    "bow": "stevescarts:red_gift_ribbon_icon", "gift_bow": "stevescarts:red_gift_ribbon_icon",
    "gift_bow_yellow": "stevescarts:yellow_gift_ribbon_icon", "bowl_of_icing": "croptopia:whipping_cream",
    "christmas_cookie_mitten": "farmersdelight:sweet_berry_cookie",
    "christmas_cookie_stocking": "pamhc2foodextended:sugarcookieitem",
    "christmas_cookie_tree": "farmersdelight:honey_cookie", "christmas_music_disc_1": "music_disc_chirp",
    "christmas_music_disc_2": "music_disc_mellohi", "christmas_tree": "minecraft:block/spruce_sapling",
    "christmas_tree_white": "biomesoplenty:block/snowblossom_sapling",
    "tiny_spruce": "biomesoplenty:block/fir_sapling", "holly": "biomeswevegone:block/holly/grower_item",
    "green_wires": "buildcrafttransport:items/wire/green", "white_wires": "buildcrafttransport:items/wire/white",
    "dried_sweet_berries": "sweet_berries", "glass_mug": "ic2:items/itemMugEmpty",
    "latke": "autumnity:pancake", "mint_leaf": "croptopia:basil", "mint_seeds": "croptopia:basil_seed",
    "potato_carrots": "farmersdelight:mixed_salad", "rugelach": "croptopia:cinnamon_roll",
    "star": "minecraft:items/nether_star", "multi_bulbs": "createaddition:festive_spool",
    "white_bulbs": "immersiveengineering:material_light_bulb",
}


def _asset(source, kind):
    namespace, separator, path = source.partition(":")
    if not separator:
        namespace, path = "minecraft", source
    if not path.startswith(("item/", "items/", "block/", "blocks/")):
        path = kind + "/" + path
    return f"assets/{namespace}/textures/{path}.png"


def propose(targets, sources):
    available = set(targets)
    for namespace, kind, rows in (
        ("supplementaries", "block", _supplementaries()), ("mcwholidays", "block", _holidays()),
        ("merrymaking", "block", _merrymaking()), ("supplementaries", "item", _SUPPLEMENTARY_ITEMS.items()),
        ("merrymaking", "item", _MERRY_ITEMS.items()),
    ):
        for name, *choices in rows:
            target = _asset(namespace + ":" + name, kind)
            if target not in available:
                continue
            for choice in choices:
                source = _asset(choice, kind)
                if source in sources and source != target:
                    available.remove(target)
                    yield target, source, f"Seasonal and household {kind} approximation, {name} via {choice}", "trial"
                    break


def _wreath_door(species, lights):
    from . import Masonry

    base = "minecraft:block/" + species + "_door_"
    model = json.loads(Masonry._door_model(base + "bottom", base + "top"))
    # Keep the mod's own two-sided, transparent wreath and light masks on the matching BDcraft door.
    decorations = [("wreath", "wreath")]
    if lights:
        decorations.append(("lights", "overlay/" + lights))
    for index, (slot, name) in enumerate(decorations, 1):
        model["textures"][slot] = "merrymaking:block/wreath/" + name
        for face, depth in (("north", 7.5 - 0.1 * index), ("south", 8.5 + 0.1 * index)):
            model["elements"].append({
                "from": [4, 8, depth], "to": [12, 16, depth], "shade": False,
                "faces": {face: {"uv": [0, 0, 16, 16], "texture": "#" + slot}},
            })
    return model


def _box(name, start, end):
    faces = {side: {"texture": "#" + name} for side in ("up", "down", "north", "south", "east", "west")}
    return {"from": start, "to": end, "faces": faces}


def _mantel(material):
    return {
        "parent": "minecraft:block/block", "ambientocclusion": False,
        "textures": {"wood": material, "particle": "#wood"},
        "elements": [
            _box("wood", [0, 12, 5], [16, 14, 11]), _box("wood", [1, 10, 6], [15, 12, 10]),
            _box("wood", [1, 2, 6], [4, 10, 10]), _box("wood", [12, 2, 6], [15, 10, 10]),
            _box("wood", [0.5, 1, 5.5], [4.5, 3, 10.5]), _box("wood", [11.5, 1, 5.5], [15.5, 3, 10.5]),
        ],
    }


def _holder(material):
    parts = [
        _box("metal", [2, 1, 2], [12, 2, 12]), _box("metal", [3, 2, 3], [11, 3, 11]),
        _box("metal", [4, 3, 4], [10, 5, 10]), _box("metal", [11, 2, 6], [14, 3, 8]),
        _box("metal", [13, 3, 6], [14, 7, 8]), _box("metal", [10, 6, 6], [13, 7, 8]),
    ]
    textures = {"metal": "minecraft:block/gold_block", "particle": "#metal"}
    if material:
        textures.update(wax=material, wick="minecraft:block/black_concrete")
        parts.extend([_box("wax", [5, 5, 5], [9, 13, 9]), _box("wick", [6.5, 13, 6.5], [7.5, 15, 7.5])])
    return {"parent": "minecraft:block/block", "textures": textures, "elements": parts, "ambientocclusion": False}


def redirect(originals, active, records):
    """Only replace the simple generated icons verified in Merrymaking 17 and Supplementaries 4.0.2."""
    assigned = {row["target"] for row in records}
    changed = {}

    def add(namespace, name, model, layer=None):
        target = f"assets/{namespace}/models/item/{name}.json"
        sprite = f"{namespace}:item/{layer or name}"
        icon = _asset(sprite, "item")
        if target in active or icon in active or icon in assigned or icon not in originals:
            return
        if layer:
            expected = {"credit": "Made with Blockbench", "parent": "item/generated"}
        else:
            expected = {"parent": "minecraft:item/generated"}
        expected["textures"] = {"layer0": sprite}
        data = json.dumps(expected, indent="\t" if layer else 2).encode("ascii")
        if originals.get(target) != [len(data), f"{zlib.crc32(data):08x}"]:
            return
        for resource in model["textures"].values():
            if resource.startswith("#"):
                continue
            path = _asset(resource, "block")
            if path not in active and not (resource.startswith("merrymaking:") and path in originals):
                return
        changed[target] = json.dumps(model, sort_keys=True, separators=(",", ":")).encode("ascii")

    for wood in (*_WOODS, "iron"):
        for lights in ("", "multi", "white"):
            suffix = "_lights_" + lights if lights else ""
            add("merrymaking", f"{wood}_wreath{suffix}_door", _wreath_door(wood, lights))
    for wood in _WOODS:
        end = "stem" if wood in ("warped", "crimson") else "block" if wood == "bamboo" else "log"
        add("merrymaking", wood + "_mantel", _mantel(f"minecraft:block/stripped_{wood}_{end}"))
    add("supplementaries", "candle_holder", _holder(None), "candle_holders/base")
    for dye in _DYES:
        add("supplementaries", "candle_holder_" + dye, _holder(f"minecraft:block/{dye}_concrete"),
            "candle_holders/" + dye)
    # Keep the linked block geometry and animated fire instead of using a UV sheet as a flat icon.
    for variant in ("sconce", "sconce_soul", "sconce_green", "sconce_ender", "sconce_glow", "sconce_nether_brass",
                    "fire_pit", "flower_box"):
        model = variant + "_model" if variant == "flower_box" else variant
        block = f"assets/supplementaries/models/block/{model}.json"
        if block not in originals or block in active:
            continue
        if variant.startswith("sconce"):
            required = [variant]
        elif variant == "fire_pit":
            required = ["fire_pit_bottom", "fire_pit_side"]
        else:
            required = ["flower_box_sides", "flower_box_top"]
        if not all(_asset("supplementaries:" + stem, "block") in assigned for stem in required):
            continue
        icon = _asset("supplementaries:" + variant, "item")
        target = f"assets/supplementaries/models/item/{variant}.json"
        if target in active or icon in active or icon in assigned or icon not in originals:
            continue
        expected = {"parent": "item/generated", "textures": {"layer0": "supplementaries:item/" + variant}}
        body = json.dumps(expected, indent="\t" if variant.startswith("sconce") else 2)
        data = (("\n" if variant == "fire_pit" else "") + body).encode("ascii")
        if originals.get(target) != [len(data), f"{zlib.crc32(data):08x}"]:
            continue
        display = {"gui": {"rotation": [30, 225, 0], "scale": [0.75] * 3}}
        changed[target] = json.dumps({"parent": f"supplementaries:block/{model}", "display": display}).encode("ascii")
    return changed
