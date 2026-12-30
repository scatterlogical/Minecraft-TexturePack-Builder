"""Static, material-aware Chipped aliases. Chisel's separate CTM tiles need their own layout rules."""

WOOD = (
    "acacia", "bamboo", "birch", "cherry", "crimson", "dark_oak", "jungle", "mangrove", "oak", "spruce", "warped",
)
DYES = (
    "black", "blue", "brown", "cyan", "gray", "green", "light_blue", "light_gray", "lime", "magenta", "orange",
    "pink", "purple", "red", "white", "yellow",
)
CHISEL_STONE = (
    "andesite", "blackstone", "bricks", "coal_block", "cobblestone", "deepslate", "diorite", "end_stone",
    "granite", "ice", "lapis_block", "nether_bricks", "prismarine", "purpur_block", "quartz_block",
    "red_sandstone", "redstone_block", "sandstone", "stone",
)

# Each target pattern is an exact stem template. Using different donor motifs keeps the variants distinguishable.
STONE_MATCHES = {
    "{}_mini_tiles": "tiles_small",
    "{}_pillar_top": "pillar/{}_top",
    "{}_bricks": "solid_bricks",
    "brick_bordered_{}": "encased_bricks",
    "cracked_flat_{}_tiles": "cracked",
    "vertical_disordered_{}_bricks": "chaotic_bricks",
    "rounded_{}_bricks": "soft_bricks",
    "prismal_{}_remnants": "prism",
    "smooth_ringed_{}": "circular",
    "spiraled_{}": "twist",
    "creeper_{}_carving": "bevel_creeper",
    "inscribed_{}": "glyphs",
    "rough_{}": "raw",
    "tiny_layered_{}_slabs": "layer",
    "checkered_{}_tiles": "mosaic",
    "stacked_{}_bricks": "triple_bricks",
    "vertical_cut_{}": "cut",
    "bordered_{}": "panel",
}
STONE_APPROXIMATIONS = {
    "tiled_{}": "large_tile",
    "trodden_{}": "road",
    "eroded_{}": "dent",
    "inlayed_{}": "array",
    "offset_{}_bricks": "french",
    "overlapping_{}_tiles": "weaver",
    "curly_{}_pillar": "braid",
    "cobbled_{}": "chaotic_medium",
    "tiny_layered_{}_bricks": "chaotic_small",
    "sanded_{}": "smooth",
    "runic_carved_{}": "largeornate",
    "smooth_inlayed_{}": "sunken",
    "layed_{}_bricks": "masonry",
}
CONCRETE_MATCHES = {
    "{}_bricks": "solid_bricks",
    "striped_{}": "slant",
    "grid_{}": "array",
    "stacked_{}": "layer",
}
CONCRETE_APPROXIMATIONS = {
    "grill_{}": "tiles_small",
    "wired_{}": "weaver",
    "reinforced_{}": "encased_bricks",
    "smooth_{}": "raw",
    "railed_{}": "braid",
}
PLANK_MATCHES = {
    "{}_panel": "paneling",
    "stacked_{}": "stacked",
    "enclosed_{}": "encased",
    "framed_{}": "log_bordered",
    "cross_laced_{}": "braid",
    "hewn_{}": "crude_horizontal",
}
PLANK_APPROXIMATIONS = {
    "boxed_{}": "encased_large",
    "detailed_{}": "encased_smooth",
    "railed_{}": "crude_paneling",
    "vertically_railed_{}": "crude_vertical",
    "natural_{}": "large",
}
CHIPPED_BLOCK = "assets/chipped/textures/block/"
CHISEL = "assets/chisel/textures/block/"
# These Chisel entries duplicate the size and CRC of a different variant on both ATM10 profiles.
DUPLICATE_PATTERNS = {
    "crude_horizontal/acacia_planks", "chaotic_medium/coal_block", "tiles_small/granite",
    "large_tile/lapis_block", "largeornate/stone",
}


def _pattern_set(material, donor, patterns, confidence):
    for template, motif in patterns.items():
        target = CHIPPED_BLOCK + material + "/" + template.format(material) + ".png"
        texture = motif.format(donor) if "/" in motif else motif + "/" + donor
        if texture in DUPLICATE_PATTERNS:
            continue
        yield [(target, CHISEL + texture + ".png")], "Chisel material and pattern " + motif.split("/")[0], confidence


def _block(material, stem, namespace, texture, confidence="standard", category="block"):
    target = CHIPPED_BLOCK + material + "/" + stem + ".png"
    donor = f"assets/{namespace}/textures/{category}/{texture}.png"
    return [(target, donor)], f"{material} via {namespace} {texture}", confidence


def _woodwork():
    for wood in WOOD:
        door = wood + "_door"
        # Commit both halves together or neither. The Macaw's items generally use custom models.
        for confidence, pairs in (
            ("standard", {"beach": "beach", "glass": "glass", "paper": "paper"}),
            ("trial", {
                "paneled": "four_panel", "supported": "barn", "overgrown": "swamp", "shack": "cottage",
                "sliding": "japanese", "tiled": "waffle", "gated": "stable", "windowed": "modern",
            }),
        ):
            for style, counterpart in pairs.items():
                folder = counterpart + "/" if counterpart in ("glass", "stable") else ""
                donor = f"assets/mcwdoors/textures/block/{folder}{wood}_{counterpart}_door"
                target = CHIPPED_BLOCK + door + "/" + style + "_" + door
                faces = [(target + "_bottom.png", donor + "_lower.png"), (target + "_top.png", donor + "_upper.png")]
                yield faces, f"Macaw's paired {wood} door {style} to {counterpart}", confidence

        trapdoor = wood + "_trapdoor"
        for style, counterpart in (
            ("barred", "barred"), ("windowed", "glass"), ("checkered", "four_panel"), ("fancy", "mystic"),
            ("heavy", "barn"), ("classic_windowed", "cottage"),
        ):
            path = f"{counterpart}/{wood}_{counterpart}_trapdoor"
            yield _block(trapdoor, style + "_" + trapdoor, "mcwtrpdoors", path,
                         "standard" if style == "barred" else "trial")

        barrel = wood + "_barrel_"
        faces = []
        for face in ("bottom", "side", "top", "top_open"):
            name = barrel + face + ".png"
            faces.append((CHIPPED_BLOCK + "barrel/" + name, "assets/sophisticatedstorage/textures/block/" + name))
        yield faces, "Sophisticated Storage complete wooden barrel faces", "standard"

        planks = wood + "_planks"
        yield from _pattern_set(planks, planks, PLANK_MATCHES, "standard")
        yield from _pattern_set(planks, planks, PLANK_APPROXIMATIONS, "trial")
        for style, counterpart, confidence in (
            ("nailed_{}", "panel-nails", "standard"), ("{}_mosaic", "parquet", "standard"),
            ("versailles_{}", "fancy", "trial"), ("thin_{}", "short", "trial"),
            ("shifted_{}", "chaotic-hor", "trial"), ("fine_vertical_{}", "vertical-uneven", "trial"),
            ("wickered_{}", "blinds", "trial"),
        ):
            path = "planks-" + wood.replace("_", "-") + "/" + counterpart
            yield _block(planks, style.format(planks), "chisel", path, confidence, "blocks")


def _dyed_blocks():
    for dye in DYES:
        material = dye + "_concrete"
        yield from _pattern_set(material, material, CONCRETE_MATCHES, "standard")
        yield from _pattern_set(material, material, CONCRETE_APPROXIMATIONS, "trial")

        glass = dye + "_stained_glass"
        old_dye = dye.replace("_", "")
        for pattern, counterpart, confidence in (
            ("circular", "glassdyed/{}-bubble", "standard"), ("fancy", "glassdyed/{}-panel-fancy", "standard"),
            ("square", "glassdyed/{}-panel", "standard"), ("tiled", "glasspanedyed/{}-quad-side", "trial"),
            ("ornate", "glasspanedyed/{}-quad-fancy-side", "trial"),
        ):
            yield _block(glass, pattern + "_" + glass, "chisel", counterpart.format(old_dye), confidence, "blocks")
        yield _block(glass, "square_" + glass, "quark", dye + "_framed_glass")

        wool = dye + "_wool"
        old_colour = {"blue": "darkblue", "gray": "darkgrey", "light_gray": "grey", "lime": "lightgreen",
                      "cyan": "teal"}.get(dye, old_dye)
        yield _block(wool, "knitted_" + wool, "chisel", "carpet/" + old_colour, "trial", "blocks")


def _stonework():
    for stone in CHISEL_STONE:
        donor = {"nether_bricks": "nether_brick", "purpur_block": "purpur", "quartz_block": "quartz"}.get(stone, stone)
        yield from _pattern_set(stone, donor, STONE_MATCHES, "standard")
        yield from _pattern_set(stone, donor, STONE_APPROXIMATIONS, "trial")
        # The ordinary builder matches identical material names. Handle old Chisel spellings separately.
        if stone != donor:
            patterns = {
                "ornate_{}_pillar": "ornate", "cracked_{}_bricks": "cracked_bricks", "small_{}_bricks": "small_bricks",
                "flat_{}_tiles": "tiles_medium", "{}_pillar": "pillar",
            }
            yield from _pattern_set(stone, donor, patterns, "standard")

    for stone in (
        "andesite", "blackstone", "calcite", "cobblestone", "diorite", "dripstone_block", "granite", "mud",
        "mossy_cobblestone", "raw_copper_block", "raw_iron_block", "raw_gold_block", "red_sandstone", "sandstone",
        "tuff",
    ):
        donor = stone.removesuffix("_block")
        for target, source in (
            ("{}_bricks", "{}_bricks"), ("{}_pillar", "{}_pillar"), ("{}_pillar_top", "{}_pillar_top"),
            ("polished_{}", "polished_{}"), ("etched_{}_bricks", "chiseled_{}_bricks"),
        ):
            yield _block(stone, target.format(stone), "quark", source.format(donor))

    for stone in ("andesite", "basalt", "diorite", "granite"):
        for target, style in (("cobbled_{}", "cobble"), ("{}_bricks", "bricks"), ("polished_{}", "smooth")):
            yield _block(stone, target.format(stone), "tfc", "stonetypes/" + style + "/" + stone, "standard", "blocks")

    for stone in ("clay", "end_stone", "ice", "lapis_block", "netherrack", "obsidian", "redstone_block",
                  "sandstone", "snow_block", "stone"):
        donor = stone.removesuffix("_block").replace("_", "")
        for target, style in (("{}_bricks", "brick"), ("etched_{}_bricks", "fancybrick"),
                              ("small_{}_bricks", "smallbrick"),
                              ("polished_{}", "refined"), ("smooth_{}_column", "smooth")):
            yield _block(stone, target.format(stone), "tinker", "bricks/" + style + "_" + donor, "standard", "blocks")

    for stone, styles in (
        ("obsidian", {"{}_pillar": "pillar-side", "{}_pillar_top": "pillar-top", "flat_{}_tiles": "tiles",
                      "bordered_{}": "panel", "rough_{}": "chunks", "massive_{}_bricks": "blocks"}),
        ("mossy_cobblestone", {"small_{}_bricks": "terrain-cob-smallbrick", "{}_mini_tiles": "terrain-cobbsmalltile",
                               "creeper_{}_carving": "terrain-cobmoss-creepdungeon",
                               "stacked_{}_bricks": "terrain-cobb-brickaligned",
                               "etched_{}_bricks": "terrain-cob-detailedbrick"}),
        ("stone", {"massive_{}_bricks": "largebricks", "etched_{}_bricks": "ornate", "polished_{}": "fullsmooth"}),
        ("redstone_block", {"tiled_bordered_{}": "ornate-tiles", "polished_{}": "smooth"}),
        ("ice", {"cobbled_{}": "a1-stonecobble-icecobble"}),
    ):
        folder = {"mossy_cobblestone": "cobblestonemossy", "stone": "stonebrick", "redstone_block": "redstone"}
        for target, name in styles.items():
            path = folder.get(stone, stone) + "/" + name
            yield _block(stone, target.format(stone), "chisel", path, "standard", "blocks")


def _details():
    for material in ("iron_block", "gold_block", "diamond_block", "emerald_block"):
        yield from _pattern_set(material, material, {
            "plated_{}": "plates", "polished_{}": "smooth", "{}_panels": "panel", "chipped_{}": "crushed",
        }, "standard")
        yield from _pattern_set(material, material, {
            "reinforced_{}": "rivets", "stacked_{}": "smallingot", "pressed_{}": "largeingot",
            "layered_{}": "ornatelayer", "engraved_{}": "fourornate",
        }, "trial")
    for metal in ("copper", "iron", "gold"):
        material = "waxed_copper_block" if metal == "copper" else metal + "_block"
        yield _block(material, "sheet_" + material, "immersiveengineering", "metal/sheetmetal_" + metal)
    for prefix in ("", "exposed_", "weathered_", "oxidized_"):
        material = "waxed_" + prefix + "copper" + ("" if prefix else "_block")
        yield _block(material, "engraved_" + material, "minecraft", prefix + "chiseled_copper")
        yield _block(material, "plated_" + material, "create", "copper/" + prefix + "copper_tiles", "trial")
        yield _block(material, "layered_" + material, "create", "copper/" + prefix + "copper_shingles", "trial")
        yield _block(material, "stacked_" + material, "minecraft", prefix + "cut_copper", "trial")

    yield from _pattern_set("glowstone", "glowstone", {
        "cracked_{}": "cracked", "ornate_{}_lantern": "ornate", "tiled_{}_pillar": "pillar",
    }, "standard")
    yield from _pattern_set("glowstone", "glowstone", {
        "patterned_{}": "mosaic", "shimmering_{}": "prism", "framed_{}_lantern": "panel",
        "hived_{}": "array", "broken_{}": "chaotic_small",
    }, "trial")
    yield from _pattern_set("dirt", "dirt", {
        "glad_{}": "happy", "rough_{}": "chunky", "bordered_{}": "panel", "vertical_cut_{}": "vertical",
    }, "standard")
    yield from _pattern_set("glass", "glass", {
        "clear_leaded_{}": "noborder", "ornate_leaded_{}": "ornatesteel", "raster_leaded_{}": "screen",
        "square_leaded_{}": "thick", "small_diamond_leaded_{}": "thin",
    }, "trial")
    yield _block("sand", "white_sand", "biomesoplenty", "white_sand")
    yield _block("sand", "white_sand", "biomeswevegone", "white_sand")
    yield _block("blackstone", "smooth_blackstone_bricks", "minecraft", "polished_blackstone_bricks")
    yield _block("blackstone", "carved_blackstone", "minecraft", "chiseled_polished_blackstone")
    yield _block("tuff", "carved_tuff", "minecraft", "chiseled_tuff")
    yield _block("mud_bricks", "carved_mud_bricks", "quark", "carved_mud_bricks")
    yield _block("mud", "mud_bricks", "minecraft", "mud_bricks")
    yield _block("nether_bricks", "cracked_nether_bricks_bricks", "minecraft", "cracked_nether_bricks")
    yield _block("nether_bricks", "carved_nether_bricks", "minecraft", "chiseled_nether_bricks")
    yield _block("stone", "carved_stone", "minecraft", "chiseled_stone_bricks")
    yield _block("stone", "cobbled_stone", "minecraft", "cobblestone")
    yield _block("quartz_block", "quartz_block_bricks", "minecraft", "quartz_bricks")
    for item, namespace in (("multimeter", "createaddition"), ("watering_can", "mysticalagriculture")):
        source = f"assets/{namespace}/textures/item/{item}.png"
        yield [(f"assets/chipped/textures/item/{item}.png", source)], item, "standard"


def propose(targets, sources):
    """Use only complete static matches, with one target per source path among these new aliases."""
    assigned = set()
    used = set()
    generators = (_woodwork, _dyed_blocks, _stonework, _details)
    for tier in ("standard", "trial"):
        for faces, reason, confidence in (row for generator in generators for row in generator() if row[2] == tier):
            if any(target not in targets or target in assigned or source not in sources or source in used
                   for target, source in faces):
                continue
            for target, source in faces:
                assigned.add(target)
                used.add(source)
                yield target, source, reason, confidence
