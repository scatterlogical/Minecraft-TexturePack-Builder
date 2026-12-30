"""Named static decorative sprites. Do not replace Fusion sheets, connected variants or indexed Xtones sets."""


def _texture(namespace, path):
    return f"assets/{namespace}/textures/{path}.png"


def _face(namespace, name, donor, variant, tier="standard"):
    target = _texture(namespace, "block/" + name)
    source = _texture(donor, variant)
    return target, source, f"{name} via {donor} {variant}", tier


def _rechiseled():
    # Rechiseled Create 1.1.1 reuses the same end cap per species on the cube's up/down faces.
    # Preserve the distinct window side sprites and their Fusion metadata. Plank grain is an approximation.
    unused = {
        "acacia": "bars", "birch": "covered", "crimson": "diagonal", "dark_oak": "large", "jungle": "slim",
        "mangrove": "rounded", "oak": "panes", "warped": "swirling",
    }
    for wood in (*unused, "spruce"):
        for style in ("bars", "covered", "diagonal", "large", "panes", "rounded", "slim", "swirling", "tiles"):
            if style == unused.get(wood):
                continue
            yield _face("rechiseledcreate", f"{wood}_window_{style}_end", "minecraft", f"block/{wood}_planks", "trial")

    # Most Rechiseled textures have custom metadata. These are an allowlist of ordinary sprite paths.
    for wood in ("acacia", "birch", "dark_oak", "jungle", "oak", "spruce"):
        parquet = "blocks/planks-" + wood.replace("_", "-") + "/parquet"
        yield _face("rechiseled", wood + "_planks_mosaic", "chisel", parquet)
    for name, motif in (
        ("cobblestone_large_squares", "large_tile/cobblestone"),
        ("iron_block_plated", "plates/iron_block"),
        ("iron_block_reinforced", "rivets/iron_block"),
        ("lapis_block_cobbled", "chunky/lapis_block"),
        ("redstone_block_brick_bordered", "encased_bricks/redstone_block"),
    ):
        yield _face("rechiseled", name, "chisel", "block/" + motif)
    for name, motif in (
        ("dirt_grooves", "horizontal/dirt"), ("emerald_block_plating", "panel/emerald_block"),
        ("emerald_block_crosses", "fourornate/emerald_block"), ("quartz_block_chiseled_squares", "array/quartz"),
        ("redstone_block_crushed", "chaotic_small/redstone_block"), ("coal_block_polished", "cut/coal_block"),
        ("cobblestone_sheared", "cut/cobblestone"), ("diamond_block_shiny", "gem/diamond_block"),
        ("diamond_block_smooth", "simple/diamond_block"), ("iron_block_smooth", "simple/iron_block"),
        ("gold_block_smooth", "simple/gold_block"),
    ):
        yield _face("rechiseled", name, "chisel", "block/" + motif, "trial")
    yield _face("rechiseled", "obsidian_large_tiles", "chisel", "blocks/obsidian/tiles")
    yield _face("rechiseled", "redstone_block_smooth", "chisel", "blocks/redstone/smooth")
    yield _face("rechiseled", "iron_block_sheets", "immersiveengineering", "block/metal/sheetmetal_iron")
    yield _face("rechiseled", "dirt_muddy", "minecraft", "block/mud", "trial")
    yield _face("rechiseled", "stone_cobbled", "minecraft", "block/cobblestone", "trial")


def _masonry():
    for shade in ("beige", "brown", "cream"):
        for style in ("bricks", "stone_bricks"):
            stem = shade + "_" + style
            yield _face("structurize", "bricks/" + stem, "domum_ornamentum", "block/brick/" + stem)
    for path in ("block/barrel_dec/barrel_bottom", "block/barrel_dec/barrel_side", "block/barrel_dec/barrel_top",
                 "item/barreldeco_onside", "item/barreldeco_standing"):
        yield (_texture("structurize", path), _texture("domum_ornamentum", path),
               "same decorative barrel role in Domum Ornamentum", "standard")

    for stone in ("blackstone", "stone", "end_stone"):
        for end in ("", "_top"):
            yield _face("cataclysm", stone + "_pillar" + end, "chisel", "block/pillar/" + stone + end)
    for end, side in (("", "side"), ("_top", "top")):
        yield _face("cataclysm", "obsidian_pillar" + end, "chisel", "blocks/obsidian/pillar-" + side)
        yield _face("cataclysm", "purpur_tile_pillar" + end, "chisel", "block/pillar/purpur" + end, "trial")
    yield _face("cataclysm", "obsidian_bricks", "tinker", "blocks/bricks/brick_obsidian")
    yield _face("cataclysm", "polished_obsidian", "tinker", "blocks/bricks/smooth_obsidian")
    yield _face("cataclysm", "polished_sandstone", "chisel", "blocks/sandstone/smooth")
    yield _face("cataclysm", "chiseled_obsidian_bricks", "tinker", "blocks/bricks/fancybrick_obsidian", "trial")
    yield _face("cataclysm", "chiseled_purpur_block", "chisel", "block/ornate/purpur", "trial")
    yield _face("cataclysm", "chiseled_end_stone_bricks", "tinker", "blocks/bricks/fancybrick_endstone", "trial")
    yield _face("cataclysm", "purpur_tiles", "chisel", "block/tiles_medium/purpur")
    for namespace in ("cataclysm", "supplementaries"):
        yield _face(namespace, "stone_tiles", "chisel", "block/tiles_medium/stone")
    yield _face("supplementaries", "blackstone_tiles", "quark", "block/blackstone_bricks", "trial")
    yield _face("mcwwindows", "polished_diorite", "minecraft", "block/polished_diorite")


def _additional_paving():
    # These are different from the smooth deepslate paving and clean cobblestone in Furnishings.
    for style, pattern in (
        ("basket_weave_paving", "braid"), ("clover_paving", "mosaic"), ("crystal_floor", "large_tile"),
        ("diamond_paving", "zag"), ("dumble_paving", "chaotic_medium"), ("flagstone", "road"),
        ("honeycomb_paving", "chaotic_small"), ("running_bond", "solid_bricks"),
        ("square_paving", "tiles_small"), ("windmill_weave", "weaver"),
    ):
        yield _face("mcwpaths", "cobbled_deepslate_" + style, "chisel", "block/" + pattern + "/deepslate", "trial")
    yield _face("mcwpaths", "mossy_cobblestone_square_paving", "chisel",
                "blocks/cobblestonemossy/terrain-cobbsmalltile", "trial")
    yield _face("mcwpaths", "mossy_stone_running_bond", "minecraft", "block/mossy_stone_bricks", "trial")
    yield _face("mcwpaths", "mossy_stone_flagstone", "quark", "block/mossy_cobblestone_bricks", "trial")
    yield _face("mcwpaths", "blackstone_running_bond", "quark", "block/blackstone_bricks", "trial")
    yield _face("mcwpaths", "blackstone_flagstone", "minecraft", "block/cracked_polished_blackstone_bricks", "trial")
    yield _face("mcwpaths", "mud_brick_basket_weave_paving", "quark", "block/mud_brick_lattice", "trial")
    yield _face("mcwpaths", "mud_brick_running_bond", "minecraft", "block/mud_bricks", "trial")


def _cut_stones():
    # Create and add-ons use "palettes/stone_types" for ordinary cube faces. Never choose connected or cap sheets.
    base = "palettes/stone_types/"
    for stone in ("dolomite", "gabbro", "basalt"):
        for directory, suffix, role in (("brick", "_cut_brick", "bricks"), ("polished", "_cut_polished", "smooth")):
            target = base + directory + "/" + stone + suffix
            yield _face("dndecor", target, "tfc", f"blocks/stonetypes/{role}/{stone}")
        if stone != "basalt":
            yield _face("dndecor", base + stone, "tfc", "blocks/stonetypes/raw/" + stone)
    for name, motif in (
        ("alternatives/stone_cut_basketweave", "weaver"), ("alternatives/stone_cut_bond", "solid_bricks"),
        ("brick/stone_cut_brick", "triple_bricks"), ("cut/stone_cut", "cut"),
        ("small_brick/stone_cut_small_brick", "small_bricks"),
    ):
        yield _face("dndecor", base + name, "chisel", "block/" + motif + "/stone", "trial")
    yield _face("dndecor", base + "polished/stone_cut_polished", "minecraft", "block/smooth_stone")
    yield _face("dndecor", base + "polished/blackstone_cut_polished", "minecraft", "block/polished_blackstone")
    yield _face("dndecor", base + "brick/blackstone_cut_brick", "quark", "block/blackstone_bricks")
    yield _face("dndecor", base + "brick/packed_mud_cut_brick", "minecraft", "block/mud_bricks")
    yield _face("dndecor", base + "brick/netherrack_cut_brick", "tinker", "blocks/bricks/brick_netherrack")
    yield _face("dndecor", base + "polished/netherrack_cut_polished", "tinker", "blocks/bricks/refined_netherrack")
    for stone in ("andesite", "diorite", "granite", "deepslate"):
        yield _face("bits_n_bobs", f"{base}tiles/{stone}_cut_tiles", "chisel", f"block/tiles_medium/{stone}")
        yield _face("bits_n_bobs", f"{base}tiles_flipped/{stone}_cut_tiles_flipped",
                    "chisel", f"block/tiles_small/{stone}", "trial")


def propose(targets, sources):
    """Only the supplied static, unclaimed sprite paths are eligible."""
    for generator in (_rechiseled, _masonry, _additional_paving, _cut_stones):
        for target, source, reason, tier in generator():
            if target in targets and source in sources:
                yield target, source, reason, tier
