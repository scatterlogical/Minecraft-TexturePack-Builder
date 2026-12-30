"""Additional Chipped trials for ordinary atlas sprites. Only references to complete donor faces are emitted."""

from collections import Counter
import json
import zipfile

ROOT = "assets/chipped/textures/"
WOODS = "oak spruce birch jungle acacia dark_oak crimson warped mangrove bamboo cherry".split()
DYES = "white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black".split()
PREFIXES = {
    "old": "minecraft/blocks", "extra": "biomesoplenty/blocks", "old_door": "malisisdoors/blocks",
    "tc": "tconstruct/blocks", "tcx": "tcomplement/blocks", "blue": "bluepower/blocks",
    "old_ladder": "openblocks/blocks", "ic": "ic2/blocks/crop", "bug": "erebus/blocks",
    "v": "minecraft/block", "c": "chisel/block", "o": "chisel/blocks", "q": "quark/block",
    "a": "create/block", "d": "createdeco/block/palettes", "b": "biomesoplenty/block",
    "g": "biomeswevegone/block", "s": "sophisticatedstorage/block", "t": "tinker/blocks/bricks",
    "f": "tfc/blocks/stonetypes", "m": "mcwdoors/block", "r": "mcwtrpdoors/block",
}


def _path(short):
    namespace, stem = short.split(":", 1)
    namespace, _, directory = PREFIXES.get(namespace, namespace + "/block").partition("/")
    return f"assets/{namespace}/textures/{directory}/{stem}.png"


# The three fields are Chisel materials in order of preference, cut Create stone and the nearest rock
# family in TerraFirmaCraft. Non-native materials are deliberate colour and surface approximations.
STONES = {
    "stone": ("stone andesite", "andesite", "dacite"),
    "smooth_stone": ("stone light_gray_concrete", "andesite", "gneiss"),
    "andesite": ("andesite stone", "andesite", "andesite"),
    "diorite": ("diorite quartz", "diorite", "diorite"),
    "granite": ("granite red_sandstone", "granite", "granite"),
    "bricks": ("bricks granite", "", ""),
    "borderless_bricks": ("bricks red_sandstone", "", ""),
    "deepslate": ("deepslate gray_concrete", "deepslate", "slate"),
    "dripstone_block": ("brown_concrete granite", "dripstone", "conglomerate"),
    "quartz_block": ("quartz white_concrete", "calcite", "quartzite"),
    "tuff": ("gray_concrete andesite", "tuff", "schist"),
    "calcite": ("diorite quartz", "calcite", "marble"),
    "coal_block": ("coal_block black_concrete", "", ""),
    "blackstone": ("blackstone coal_block", "scorchia", "gabbro"),
    "gilded_blackstone": ("black_concrete coal_block", "scorchia", "gabbro"),
    "basalt": ("deepslate gray_concrete", "scorchia", "basalt"),
    "cobblestone": ("cobblestone stone", "", ""),
    "mossy_cobblestone": ("cobblestone green_concrete", "", ""),
    "mossy_stone_bricks": ("stone cobblestone", "", ""),
    "nether_bricks": ("nether_brick brown_concrete redstone_block", "crimsite", ""),
    "red_nether_bricks": ("red_concrete nether_brick redstone_block", "crimsite", ""),
    "netherrack": ("red_concrete red_sandstone", "crimsite", "rhyolite"),
    "obsidian": ("black_concrete coal_block", "", ""),
    "crying_obsidian": ("purple_concrete black_concrete", "", ""),
    "redstone_block": ("redstone_block red_concrete", "crimsite", ""),
    "magma_block": ("orange_concrete redstone_block", "", ""),
    "red_sandstone": ("red_sandstone orange_concrete", "", ""),
    "sandstone": ("sandstone end_stone", "limestone", "limestone"),
    "end_stone": ("end_stone sandstone", "limestone", ""),
    "prismarine": ("prismarine cyan_concrete", "veridium", ""),
    "dark_prismarine": ("cyan_concrete prismarine", "veridium", ""),
    "lapis_block": ("lapis_block blue_concrete", "asurine", ""),
    "ice": ("ice light_blue_concrete", "", ""),
    "blue_ice": ("light_blue_concrete ice", "", ""),
    "packed_ice": ("ice light_blue_concrete", "", ""),
    "snow_block": ("white_concrete quartz", "", ""),
    "amethyst_block": ("purple_concrete purpur", "", ""),
    "purpur_block": ("purpur magenta_concrete", "", ""),
    "dirt": ("dirt brown_concrete", "dripstone", "claystone"),
    "mud": ("brown_concrete gray_concrete", "", "shale"),
    "mud_bricks": ("brown_concrete bricks", "", "claystone"),
    "packed_mud": ("brown_concrete granite", "", "claystone"),
    "clay": ("light_gray_concrete diorite", "", "claystone"),
    "ancient_debris": ("brown_concrete nether_brick gray_concrete", "", ""),
    "lodestone": ("light_gray_concrete stone", "andesite", ""),
    "raw_copper_block": ("orange_concrete granite", "", ""),
    "raw_gold_block": ("yellow_concrete gold_block sandstone", "ochrum", ""),
    "raw_iron_block": ("light_gray_concrete iron_block andesite", "limestone", ""),
}

# Each source motif corresponds to a visible structural feature. A second choice keeps nearby variations
# separate where upstream packs offer multiple compatible faces. Missing styles are left to the mod.
MOTIFS = {
    "bricks": "solid_bricks brick masonry",
    "mini_tiles": "tiles_small mosaic",
    "scales": "jellybean weaver",
    "pillar": "pillar",
    "pillar_top": "pillar_top",
    "tiny_bricks": "small_bricks tiles_small",
    "small_bricks": "small_bricks bricks2",
    "edged_bricks": "encased_bricks triple_bricks",
    "etched_bricks": "ornate masonry",
    "massive_bricks": "solid_bricks large_tile",
    "stacked_bricks": "triple_bricks bricks3",
    "offset_bricks": "french soft_bricks",
    "rounded_bricks": "soft_bricks french",
    "layed_bricks": "masonry layer triple_bricks",
    "layerd_bricks": "layer masonry",
    "cracked_bricks": "cracked_bricks chaotic_bricks",
    "cracked_disordered_bricks": "chaotic_bricks cracked_bricks",
    "tiny_layered_bricks": "chaotic_small small_bricks",
    "tiny_layered_slabs": "layer small_bricks",
    "vertical_disordered_bricks": "chaotic_bricks slant",
    "pillar_bricks": "triple_bricks layer",
    "angled_bricks": "slant zag",
    "diamond_bricks": "mosaic braid",
    "double_bricks": "triple_bricks soft_bricks",
    "crunched_bricks": "chaotic_small cracked_bricks",
    "tiled_bricks": "small_bricks tiles_small",
    "carved_pillar": "ornate pillar",
    "fancy_pillar": "braid weaver",
    "symbolic_pillar": "twist ornate",
    "ornate_pillar": "ornate ornatelayer",
    "fine_pillar": "pillar slant",
    "simple_pillar": "pillar layer",
    "curly_pillar": "braid twist",
    "cut_column": "pillar cut",
    "smooth_column": "cut pillar",
    "tiled_column": "triple_bricks tiles_small",
    "vertical_cut": "slant vertical",
    "bordered": "panel panelclassic",
    "brick_bordered": "encased_bricks reinforced",
    "tiny_brick_bordered": "encased_bricks small_bricks",
    "tiled_bordered": "array panel",
    "rough_panelled": "dent cracked",
    "panelled": "panel array",
    "smooth_ringed": "circular panelclassic",
    "smooth_inlayed": "sunken panel",
    "smoothed_double_inlayed": "array circular",
    "thick_inlayed": "panelclassic panel",
    "inlayed": "array sunken",
    "spiraled": "twist circular",
    "spiral": "twist circular",
    "cracked_flat_tiles": "cracked dent",
    "flat_tiles": "tiles_medium tiles_small",
    "overlapping_tiles": "weaver braid",
    "checkered_tiles": "mosaic array",
    "tiled": "large_tile tiles_medium",
    "mini_tiled": "tiles_small array",
    "large_tiled": "large_tile tiles_medium",
    "trodden": "road cut",
    "loded": "jellybean dent",
    "eroded": "dent cracked",
    "polished": "smooth cut",
    "sanded": "cut smooth",
    "smooth": "smooth cut",
    "cut_blank": "large_tile cut",
    "prismal_remnants": "prism mosaic",
    "rough": "raw chunky",
    "cobbled": "chaotic_medium cobble",
    "weathered": "cracked chaotic_medium",
    "carved": "ornate largeornate",
    "inscribed": "ornatelayer zag",
    "engraved": "largeornate mosaic",
    "runic_carved": "zelda twist",
    "blank_carving": "panel large_tile",
    "creeper_carving": "creeper",
    "spider_carving": "poison",
    "arrow": "zag slant",
    "button": "dent jellybean",
    "centered": "circular sunken",
    "chiseled": "prism ornate",
    "eye": "circular",
    "fancy_chiseled": "ornate array",
    "fancy": "braid circular",
    "hard": "raw solid_bricks",
    "large_sigil": "largeornate twist",
    "leaning": "slant",
    "loreful": "ornate mosaic",
    "pancake": "layer",
    "placed": "road large_tile",
    "quad": "array tiles_medium",
    "rune": "zag twist",
    "scaly": "jellybean",
    "sigil": "twist ornate",
    "star": "prism mosaic",
    "symbol": "zag array",
    "ancient": "ornate cracked",
    "chunky": "chunky chaotic_medium",
    "reinforced": "reinforced encased_bricks",
    "blank_side": "large_tile",
    "diamond": "mosaic",
    "dot": "dent",
    "ring": "circular",
    "ring_side": "layer",
    "wider_ring": "circular array",
    "wider_diamond": "prism",
}
CREATE = {
    "bricks": "brick", "small_bricks": "small_brick", "polished": "polished",
    "pillar": "pillar", "pillar_top": "cap", "tiny_layered_slabs": "slab",
    "tiny_layered_bricks": "layered", "cut_blank": "cut", "layed_bricks": "layered",
    "vertical_disordered_bricks": "herring", "edged_bricks": "bond", "scales": "basketweave",
    "thick_inlayed": "indented", "offset_bricks": "bond", "overlapping_tiles": "basketweave",
    "fine_pillar": "pillar", "smooth_column": "polished",
}
DECO = {
    "bricks": "red", "borderless_bricks": "scarlet", "red_nether_bricks": "scarlet", "nether_bricks": "dusk",
    "mud": "umber", "packed_mud": "umber", "mud_bricks": "umber", "mossy_stone_bricks": "verdant",
    "mossy_cobblestone": "verdant", "snow_block": "pearl", "clay": "pearl", "lapis_block": "blue",
}
BRICKS = {
    "cracked_bricks": "cracked_", "weathered": "mossy_", "tiny_bricks": "short_",
    "massive_bricks": "long_", "flat_tiles": "tiled_", "bricks": "",
}
OLD = {
    "dirt": {"glad": "happy", "stacked_bricks": "bricks3", "edged_bricks": "reinforcedDirt",
             "layed_bricks": "horizontal", "small_bricks": "bricks2", "tiled": "plate"},
    "obsidian": {"engraved": "chiseled-side", "smooth_ringed": "greek-side", "inlayed": "panel-light",
                 "smooth_inlayed": "panel-shiny", "loded": "crystal", "tiled_column": "pillar-quartz-side"},
    "crying_obsidian": {"rough": "growth", "cobbled": "chunks", "inlayed": "panel-light",
                        "tiled": "tiles", "stacked_bricks": "blocks", "prismal_remnants": "crystal",
                        "pillar": "pillar-quartz-side", "pillar_top": "pillar-quartz-top"},
    "blackstone": {"bricks": "brick", "massive_bricks": "largebricks", "rough": "grimstone",
                   "flat_tiles": "tiles", "engraved": "chiseled-side", "cobbled": "chunks",
                   "tiled": "fancy-tiles", "polished": "smooth", "cut_blank": "plate"},
    "magma_block": {"creeper_carving": "creeper", "bordered": "panel", "carved": "panel-ornate",
                    "flat_tiles": "tiles", "cobbled": "cobble", "rough": "dark", "eroded": "chaotic"},
    "prismarine": {"creeper_carving": "creeper", "bordered": "panel", "carved": "panel-ornate",
                   "flat_tiles": "tiles", "cobbled": "cobble", "rough": "black", "eroded": "chaotic"},
    "stone": {"engraved": "ornatepanel", "tiled_bordered": "panel-hard", "weathered": "roughbricks",
              "edged_bricks": "fancy", "spider_carving": "poison"},
    "sandstone": {"cut_column": "column-side", "edged_bricks": "horizontal-tiles-side",
                  "sanded": "smooth", "tiled_column": "small-side", "massive_bricks": "blocks"},
    "ice": {"edged_bricks": "a1-stonecobble-icebrick", "massive_bricks": "a1-netherbrick-ice",
            "smooth_inlayed": "sunkentiles", "engraved": "zelda", "weathered": "bismuth",
            "tiny_bricks": "a1-stonecobble-icebricksmall", "flat_tiles": "tiles"},
    "netherrack": {"rough": "a1-netherrack-classic", "weathered": "a1-netherrack-classicspatter",
                   "cobbled": "a1-netherrack-bloodrock", "eroded": "a1-netherrack-bloodgravel"},
    "nether_bricks": {"bricks": "a1-netherbrick-red", "small_bricks": "a1-netherbrick-redsmall",
                      "rough": "a1-netherbrick-classicspatter", "weathered": "a1-netherbrick-brinstar"},
}
DIRS = {
    "crying_obsidian": "obsidian", "blackstone": "grimstone", "stone": "stonebrick",
    "prismarine": "waterstone", "magma_block": "lavastone", "nether_bricks": "netherbrick",
}
TEMPLE = {
    "bricks": "bricks", "rough": "temple-top", "massive_bricks": "bricks-large", "weathered": "bricks-weared",
    "vertical_disordered_bricks": "bricks-disarray", "cobbled": "cobble-v4", "polished": "plate",
    "pillar": "column-side", "pillar_top": "column-top", "carved": "ornate", "cracked_flat_tiles": "plate-cracked-v9",
    "mini_tiles": "smalltiles", "tiny_bricks": "smalltiles-light", "flat_tiles": "tiles", "tiled": "tiles-light",
    "creeper_carving": "stand-creeper-side", "checkered_tiles": "stand-mosaic-side",
}


def _stone_sources(material, style):
    materials, create, rock = STONES[material]
    base = material.removesuffix("_block") if material in ("dripstone_block",) else material
    native = {
        "bricks": f"{material}_bricks", "polished": f"polished_{base}", "carved": f"chiseled_{base}",
        "rough": material, "pillar": f"{base}_pillar", "pillar_top": f"{base}_pillar_top",
        "cracked_bricks": f"cracked_{material}_bricks", "smooth": f"smooth_{base}",
    }
    if style in native:
        yield "v:" + native[style]
        yield "q:" + native[style]
    if material.startswith("raw_") and style in ("smooth_inlayed", "tiled_bordered", "edged_bricks"):
        metal = material[4:-6]
        kind = "plate" if style == "smooth_inlayed" else "sheet"
        yield f"d:{kind}_metal/{metal}_{kind}_metal"
    if style == "glad" and material == "dirt":
        yield "c:happy/dirt"
    if style == "creeper_carving":
        if material in ("mud", "mud_bricks", "packed_mud", "dirt", "dripstone_block", "clay", "granite", "bricks",
                        "borderless_bricks", "red_sandstone", "ancient_debris", "raw_copper_block", "raw_iron_block"):
            yield "tc:brownstone/creeper"
        if material in ("blackstone", "gilded_blackstone", "obsidian", "coal_block", "crying_obsidian",
                        "smooth_stone", "lodestone"):
            yield "tc:smeltery/seared_creeper"
        if material in ("netherrack", "nether_bricks", "red_nether_bricks", "redstone_block"):
            yield "tcx:high_oven/scorched_creeper"
        if material in ("ice", "blue_ice", "packed_ice"):
            yield "o:waterstone/creeper"
        if material in ("stone", "andesite", "cobblestone", "deepslate", "tuff", "basalt"):
            yield "o:cobblestone/terrain-pistonback-darkcreeper"
        if material in ("calcite", "sandstone", "diorite", "end_stone", "quartz_block", "snow_block"):
            yield "o:limestone/terrain-pistonback-lightcreeper"
    if material in ("mossy_cobblestone", "mossy_stone_bricks") and style in TEMPLE:
        yield "o:templemossy/" + TEMPLE[style]
    if material in ("sandstone", "end_stone", "calcite") and style in TEMPLE:
        yield "o:temple/" + TEMPLE[style]
    if material in ("obsidian", "crying_obsidian") and style == "runic_carved":
        yield "o:voidstone/rune"
    if material in ("gilded_blackstone", "ancient_debris") and style in ("carved", "engraved", "inscribed"):
        index = ("carved", "engraved", "inscribed").index(style) + 1
        yield f"o:fantasy/gold-decor-{index}-side"
    root = {"blue_ice": "ice", "packed_ice": "ice", "red_nether_bricks": "nether_bricks",
            "gilded_blackstone": "blackstone", "dark_prismarine": "prismarine"}.get(material, material)
    if style in OLD.get(root, {}):
        yield f"o:{DIRS.get(root, root)}/{OLD[root][style]}"
    if create and style in CREATE:
        kind = CREATE[style]
        directory = "alternatives" if kind in ("herring", "basketweave", "bond", "indented") else kind
        suffix = "" if kind == "cut" else "_" + kind
        yield f"a:palettes/stone_types/{directory}/{create}_cut{suffix}"
    if material in DECO and style in BRICKS:
        colour = DECO[material]
        yield f"d:bricks/{colour}/{BRICKS[style]}{colour}_bricks"
    if rock and style in ("bricks", "polished", "cobbled", "rough", "weathered"):
        kind = {"bricks": "bricks", "polished": "smooth", "cobbled": "cobble", "rough": "raw", "weathered": "raw"}
        yield f"f:{kind[style]}/{rock}"
    if material in ("granite", "diorite", "andesite"):
        variant = {"massive_bricks": "LBrick", "fine_pillar": "Pillar-side", "engraved": "Ornate",
                   "sanded": "Polished", "tiled_bordered": "Tiles", "smooth_inlayed": "Prism"}
        if style in variant:
            yield f"o:{material}/{material}{variant[style]}"
    for donor in materials.split():
        for motif in MOTIFS.get(style, "").split():
            if motif == "pillar_top":
                yield f"c:pillar/{donor}_top"
            else:
                yield f"c:{motif}/{donor}"


# For clay and fabric, preserve dye identity across the full set. Reuse Chisel motifs from that dye's
# concrete where the native family has no matching decoration. Exclude sheet textures and special top UVs.
DYED = {
    "terracotta": {
        "chiseled": "ornate", "circular": "circular", "crossed": "braid", "curled": "twist",
        "cut": "cut", "decorated": "glaze", "hexagonical": "jellybean", "inscribed": "array",
        "layered": "layer", "small_tiles": "tiles_small", "starry": "prism", "triangular": "slant",
        "bricks": "solid_bricks", "column": "pillar", "pillar": "triple_bricks",
        "tile": "large_tile", "tiles": "tiles_medium",
    },
    "glazed_terracotta": {
        "decorated": "glaze", "hexagonical": "jellybean", "minimized": "mosaic", "paved": "road",
        "shrunken": "tiles_small", "starry": "prism", "waved": "weaver", "pillar_sides": "pillar",
        "pillar_top": "cap", "smooth_tiles": "large_tile", "tiles": "tiles_medium",
    },
    "concrete": {
        "bolted": "dent", "framed": "panel", "framed_panel": "panel",
        "hazard": "slant", "pegged": "jellybean", "rusted": "cracked", "stop": "circular", "warning": "zag",
        "pillarbottom": "cap", "pillartop": "cap",
    },
    "wool": {
        "barky": "layer", "blocky": "large_tile", "bundled": "braid", "cornered": "panel",
        "crafted": "legacy", "cross_haired": "array", "cubed": "tiles_medium", "harsh_quilted": "mosaic",
        "patched": "chaotic_medium", "rectangle": "soft_bricks", "ribbled": "triple_bricks",
        "scaled": "jellybean", "soft": "wool", "stringed": "slant", "tiled": "tiles_small",
        "tripped": "zag", "wickered": "weaver", "windmill": "twist", "woved": "fabric",
    },
}


def _dyed_sources(family, style):
    for kind, patterns in DYED.items():
        if family != kind and not family.endswith("_" + kind):
            continue
        if kind == "terracotta" and "glazed" in family:
            continue
        dye = family.removesuffix(kind).rstrip("_") or "orange"
        motif = patterns.get(style)
        if not motif or dye not in DYES:
            return
        if style == "warning" and dye == "yellow":
            yield "o:warning/generic"
        if style == "hazard" and dye == "orange":
            yield "o:warning/underconstruction"
        if style == "stop" and dye == "red":
            yield "o:warning/noentry"
        if motif == "cap":
            yield f"c:pillar/{dye}_concrete_top"
        elif motif == "glaze":
            yield f"v:{dye}_glazed_terracotta"
        elif motif == "wool":
            yield f"v:{dye}_wool"
        elif motif == "legacy":
            yield f"c:legacy/{dye}_wool"
        elif motif == "fabric":
            yield "o:woolenClay/" + dye.replace("_", "")
        else:
            if kind == "terracotta" and style == "small_tiles":
                yield f"q:{dye}_shingles"
            yield f"c:{motif}/{dye}_concrete"
        return
    if family.endswith("_stained_glass"):
        dye = family.removesuffix("_stained_glass")
        old = dye.replace("_", "")
        if style == "arched_pillar":
            yield f"q:{dye}_framed_glass"
        if style == "raster":
            yield f"v:{dye}_stained_glass"
        variant = {
            "vertical_stiped": "panel-side", "large_diamond": "panel-fancy-side",
            "small": "bubble-side", "woven": "quad-fancy-side",
        }.get(style)
        if variant:
            yield f"o:glasspanedyed/{old}-{variant}"


# A secret door borrows a plank face on both halves. All other doors use the matching pair of donor faces.
DOORS = {
    "cut": "waffle", "reinforced": "barn", "gated": "stable", "glass": "glass", "sliding": "japanese",
    "barred": "nether", "boarded": "bamboo", "dual_paneled": "classic four_panel vanilla",
    "fortified": "mystic", "heavy": "vanilla", "pressed": "four_panel classic",
    "screen": "shoji japanese", "secret": "planks", "tile_windowed": "tropical",
    "modern": "modern vanilla", "tiled": "waffle classic", "paneled": "classic vanilla",
    "supported": "barn vanilla", "windowed": "modern vanilla", "overgrown": "swamp vanilla",
    "beach": "beach vanilla", "paper": "paper vanilla", "shack": "cottage vanilla",
}
TRAPS = {
    "barred": "barred", "classic_windowed": "cottage", "heavy": "barn", "fancy": "mystic",
    "airy": "tropical", "checkered": "four_panel cottage", "classic": "classic vanilla", "cobweb": "paper",
    "distorted": "barn", "golden_barred": "barred", "iron_barred": "iron", "leafy": "swamp",
    "meshed": "bamboo", "overgrown": "swamp", "pointless": "vanilla", "screened": "paper",
    "slotted": "beach", "solid": "classic vanilla", "suspicious": "mystic", "twisted": "cottage",
    "vined": "tropical", "warted": "nether vanilla", "woven": "bamboo", "windowed": "glass vanilla",
}
PLANKS = {
    "basket_woven": "braid", "brick_bond": "stacked", "bricky": "short", "cornered": "encased",
    "crossed": "crate", "diagonal": "chaotic", "diamond": "crate-fancy", "double_herringbone": "parquet",
    "fine": "clean", "herringbone": "fancy", "laced": "paneling", "shavings": "crude_horizontal",
    "pegged": "panel-nails", "polished": "smooth", "slanted": "chaotic-hor", "tiled": "double-top",
    "whirlwind": "crateex", "boxed": "encased_large", "crated": "shipping_crate",
    "cross_laced": "braid", "detailed": "encased_smooth", "enclosed": "encased",
    "fine_vertical": "vertical-uneven", "framed": "log_bordered", "hewn": "crude_horizontal",
    "nailed": "panel-nails", "natural": "large", "railed": "crude_paneling", "shifted": "chaotic-hor",
    "smooth": "clean", "stacked": "stacked", "thin": "short", "versailles": "fancy", "vertical": "vertical",
    "vertically_railed": "crude_vertical", "mosaic": "parquet", "fine_mosaic": "fancy", "wickered": "blinds",
    "panel": "paneling", "tied": "crate", "reinforced": "shipping_crate",
}
WOOD_RELATIVES = {
    "oak": ("maple", "fir", "oak"),
    "birch": ("palm", "aspen", "birch"),
    "dark_oak": ("umbran", "ebony", "dark_oak"),
    "jungle": ("mahogany", "baobab", "jungle"),
    "spruce": ("fir", "pine", "spruce"),
    "acacia": ("redwood", "redwood", "acacia"),
    "bamboo": ("palm", "palm", "birch"),
    "cherry": ("jacaranda", "cherry", "jungle"),
    "mangrove": ("mahogany", "mahogany", "acacia"),
    "crimson": ("hellbark", "lament", "dark_oak"),
    "warped": ("magic", "blue_enchanted", "spruce"),
}


def _plank_sources(wood, motif):
    bop, byg, cousin = WOOD_RELATIVES[wood]
    if wood in ("cherry", "mangrove", "bamboo", "warped", "crimson"):
        if motif == "smooth":
            yield f"v:{wood}_planks"
        if motif == "clean":
            yield f"b:{bop}_planks"
        if motif == "large":
            yield f"g:{byg}/planks"
        if motif == "parquet" and wood == "bamboo":
            yield "v:bamboo_mosaic"
    for species in dict.fromkeys((wood, cousin)):
        yield f"c:{motif}/{species}_planks"
        yield f"o:planks-{species.replace('_', '-')}/{motif}"


def _wood_pairs(wood):
    base = wood + ("_stem" if wood in ("crimson", "warped") else "_log")
    bop, byg, cousin = WOOD_RELATIVES[wood]
    door = wood + "_door"
    # Some 64x baselines omit Macaw. Keep door pairs together and substitute a related timber or door style.
    alternate = {
        "cut": "v:acacia", "reinforced": "v:dark_oak", "gated": "v:spruce", "glass": "a:glass",
        "sliding": "v:birch", "barred": "v:iron", "boarded": f"b:{bop}", "dual_paneled": "v:dark_oak",
        "fortified": "q:ancient", "pressed": f"b:{bop}", "screen": "v:bamboo", "tile_windowed": "v:cherry",
        "modern": "v:birch", "tiled": "v:cherry", "paneled": "v:dark_oak", "supported": "v:spruce",
        "windowed": "v:oak", "overgrown": "q:azalea", "beach": "b:palm", "paper": "v:birch", "shack": "b:fir",
    }
    for style, variants in DOORS.items():
        target = f"{door}/{style}_{door}"
        options = []
        for variant in variants.split():
            if variant == "vanilla":
                if style == "heavy":
                    options.append(("v:" + door + "_bottom", "v:" + door + "_top"))
            elif variant == "shoji":
                options.append((f"m:japanese_{wood}_lower", f"m:japanese_{wood}_upper"))
            elif variant == "planks":
                options.append((f"v:{wood}_planks",) * 2)
            else:
                directory = variant + "/" if variant in ("glass", "stable") else ""
                root = f"m:{directory}{wood}_{variant}_door_"
                options.append((root + "lower", root + "upper"))
        legacy = {"sliding": "sliding_door_wood", "screen": "shoji_door", "barred": "jail_door",
                  "fortified": "factory_door", "modern": "laboratory_door"}.get(style)
        if legacy:
            options.append((f"old_door:{legacy}_lower", f"old_door:{legacy}_upper"))
        if style == "boarded":
            options.append((f"old:door_{wood}_lower", f"old:door_{wood}_upper"))
        if style == "tile_windowed":
            options.append((f"extra:door_{bop}_lower", f"extra:door_{bop}_upper"))
        if style in alternate:
            timber = alternate[style]
            options.append((f"{timber}_door_bottom", f"{timber}_door_top"))
        yield [target + "_bottom", target + "_top"], options, "paired door faces"
    # Substitute coherent sides and ends as a pair. Preserve lettered and expression carvings lacking donors.
    for stripped, choices in (
        ("", {"bundled": "vanilla", "damaged": "bop", "center_cut": "stripped", "edge_cut": "byg_cut",
              "firewood": "byg", "mixed": "bop_cut", "nailed": "panel-nails", "planked": "vertical",
              "reinforced": "crate-fancy", "overgrown": "byg", "flowering": "bop", "rotten": "bop",
              "rotted": "bop", "smooth": "stripped", "shrooming": "byg"}),
        ("stripped_", {"vertical_layered": "crude_vertical", "chiseled": "crate", "carved": "paneling",
                       "chipped": "bop_cut", "edged": "encased",
                       "knotted": "byg_cut", "layered": "stacked", "lumpy": "stripped",
                       "reinforced": "crate-fancy"}),
    ):
        family = stripped + base
        for style, choice in choices.items():
            target = f"{family}/{style}_{family}"
            logs = {
                "vanilla": f"v:{base}", "stripped": f"v:stripped_{base}",
                "bop": f"b:{bop}_log", "bop_cut": f"b:stripped_{bop}_log",
                "byg": f"g:{byg}/log", "byg_cut": f"g:{byg}/stripped_log",
            }
            if choice in logs:
                side = logs[choice]
                options = [(side, side + "_top")]
                if choice.startswith("byg"):
                    sibling = "stripped_" if choice == "byg_cut" else ""
                    alt = f"regions_unexplored:{sibling}{byg}_log"
                    options.append((alt, alt + "_top"))
            else:
                options = [(side, f"v:stripped_{base}_top") for side in _plank_sources(wood, choice)]
            yield [target, target + "_top"], options, "paired timber sides and ends"
    for prefix, motif in (("", "shipping_crate"), ("reinforced_", "crate-fancy")):
        target = f"barrel/{prefix}{wood}_crate"
        options = [(side, side) for side in _plank_sources(wood, motif)]
        yield [target + "_side", target + "_top"], options, "crate panels"


def _other_pairs():
    faces = ("side", "top", "top_open", "bottom")
    for style, species in (
        ("coal", "dark_oak"), ("fish", "spruce"), ("fruit", "oak"), ("mangrove_brick", "mangrove"),
        ("mangrove_tile", "mangrove"), ("varnished", "birch"), ("mushroom", "crimson"),
        ("iron", "spruce"), ("metal", "dark_oak"), ("gold", "birch"), ("gilded", "oak"), ("copper", "acacia"),
    ):
        target = [f"barrel/{style}_barrel_{face}" for face in faces]
        options = [[f"s:{species}_barrel_{face}" for face in faces]]
        if style in ("iron", "metal", "gold", "gilded", "copper"):
            metal = {"metal": "iron", "gilded": "gold"}.get(style, style)
            options = [[f"c:crate_dark/{metal}_block", "v:barrel_top", "v:barrel_top_open", "v:barrel_bottom"],
                       [f"d:plate_metal/{metal}_plate_metal", "v:barrel_top", "v:barrel_top_open", "v:barrel_bottom"]]
        yield target, options, "barrel set including open lid"
    yield ["barrel/netherite_safe_" + part for part in faces], [
        ("d:plate_metal/netherite_plate_metal", "v:barrel_top", "v:barrel_top_open", "v:netherite_block")
    ], "netherite safe and open lid"
    yield ["redstone_torch/blue_redstone_torch", "redstone_torch/blue_redstone_torch_on"], [
        ("blue:bluestone_torch_off", "blue:bluestone_torch_on")
    ], "blue unlit and lit redstone torch"
    for kind, donor in (
        ("autumnkin", "o:pumpkin/pumpkin"), ("goldkin", "v:pumpkin"), ("lumpkin", "old:pumpkin"),
        ("dirty_goldkin", "farmersdelight:stuffed_pumpkin"), ("overgrown_pumpkin", "thermal:stuffed_pumpkin"),
        ("kabotchkin", "g:jack_o_melon"),
    ):
        suffixes = ("_side", "_top", "_bottom")
        target = ["pumpkin/" + kind + suffix for suffix in suffixes]
        options = [[donor + suffix for suffix in suffixes], [donor + "_side", donor + "_top", donor + "_top"]]
        yield target, options, "gourd sides and end grain"
    for kind, donor in (("bright", "v:melon"), ("dark", "g:jack_o_melon"), ("rustic", "old:melon"),
                        ("sticky", "thermal:frost_melon")):
        yield [f"melon/{kind}_melon{side}" for side in ("", "_top", "_bottom")], [
            (donor + "_side", donor + "_top", donor + "_top")
        ], "melon sides and end grain"
    lamp_types = ("edged", "fancy", "hived", "inlayed", "nice", "ornate", "reinforced", "smooth", "thick_inlayed")
    for index, kind in enumerate(lamp_types):
        warm = ("q:orange_crystal_lamp", "q:yellow_crystal_lamp", "q:red_crystal_lamp",
                "actuallyadditions:lamp_orange", "actuallyadditions:lamp_yellow", "actuallyadditions:lamp_red",
                "everythingcopper:copper_lamp/unaffected", "v:redstone_lamp", "everythingcopper:copper_lamp/exposed")
        white = ("q:white_crystal_lamp", "actuallyadditions:lamp_white", "actuallyadditions:lamp_light_gray",
                 "actuallyadditions:lamp_light_blue", "actuallyadditions:lamp_white", "q:white_crystal_lamp",
                 "actuallyadditions:lamp_light_gray", "q:white_crystal_lamp", "actuallyadditions:lamp_white")
        for tone, donor in (("", warm[index]), ("white_", white[index])):
            target = f"redstone_lamp/{kind}_{tone}redstone_lamp"
            if kind == "thick_inlayed" and tone:
                target = "redstone_lamp/thick_white_inlayed_redstone_lamp"
            pairs = [(donor, donor + "_on")]
            if tone and kind == "inlayed":
                pairs.insert(0, ("o:redstoneLamp/square-off", "o:redstoneLamp/square-on"))
            yield [target, target + "_on"], pairs, "paired unlit and lit lamp"
    # Chisel numbers its expressions. Preserve the expression across the lit/unlit pair.
    expressions = ("traditional anguished bad_time boo creepy devious horrified kitty_faced overjoyed owo silly "
                   "slight_smile smiling spooky squished_cute suspicious tiny_smug upside_down wide_eyed")
    for index, expression in enumerate(expressions.split()):
        stem = "o:pumpkin/pumpkin_face_" + (str(index) + "_" if index else "")
        target = [f"{kind}/{expression}_{kind}" for kind in ("carved_pumpkin", "jack_o_lantern")]
        yield target, [(stem + "off", stem + "on")], "paired jack-o-lantern and pumpkin faces"


# In 1.12 the same sets use a different path order. Never select extra CTM members or animated folders.
LEGACY_MOTIF = {
    "solid_bricks": "bricks-solid", "encased_bricks": "bricks-encased", "chaotic_bricks": "bricks-chaotic",
    "triple_bricks": "bricks-triple", "cracked_bricks": "bricks-cracked", "small_bricks": "bricks-small",
    "soft_bricks": "bricks-soft", "chaotic_medium": "chaotic-medium", "chaotic_small": "chaotic-small",
    "flat_tiles": "tiles-medium", "tiles_medium": "tiles-medium", "tiles_small": "tiles-small",
    "large_tile": "tiles-large", "layer": "layers", "slant": "slanted", "pillar": "pillar-side",
    "pillar_top": "pillar-top", "twist": "twisted-side", "cut": "cuts", "french": "french-1",
}
OLD_FAMILIES = {
    "basalt": "basalt", "blackstone": "basalt", "gilded_blackstone": "basalt",
    "magma_block": "magma", "prismarine": "prismarine", "dark_prismarine": "prismarine",
    "clay": "hardenedclay", "terracotta": "hardenedclay", "mud_bricks": "hardenedclay",
    "packed_mud": "hardenedclay", "calcite": "marble", "sandstone": "sandstoneyellow",
    "red_sandstone": "sandstonered", "end_stone": "endstone", "purpur_block": "purpur",
    "redstone_block": "redstone", "quartz_block": "quartz", "coal_block": "coal",
}
STEEL = {
    "ancient": "coin_heads zelda", "chipped": "crushed chunky raw", "embossed": "embossed gears ornate",
    "engraved": "fourornate ornate coin_tails", "panels": "panel cells plates",
    "layered": "ornatelayer largeingot", "plated": "plates four panelclassic", "polished": "smooth simple gem",
    "pressed": "largeingot four", "reinforced": "rivets goldborder crate_dark", "sheet": "simple prism",
    "shuttered": "vents cells", "stacked": "smallingot masonry four",
}
METALLIC = {
    "iron_block": "light_gray", "gold_block": "yellow", "diamond_block": "light_blue",
    "emerald_block": "lime", "netherite_block": "black", "waxed_copper_block": "orange",
    "waxed_weathered_copper": "cyan", "waxed_exposed_copper": "brown", "waxed_oxidized_copper": "cyan",
}
COPPER = {
    "ancient": "chiseled_copper", "chipped": "copper_bulb", "embossed": "chiseled_copper",
    "reinforced": "copper_bulb_powered", "pressed": "cut_copper", "sheet": "copper",
}
METAL_STYLES = {
    "ancient": "ornate", "chipped": "cracked", "embossed": "dent", "engraved": "prism", "panels": "panel",
    "layered": "layer", "plated": "large_tile", "polished": "cut", "pressed": "array", "reinforced": "encased_bricks",
    "sheet": "raw", "shuttered": "slant", "stacked": "triple_bricks",
}


def _metal_sources(family, style):
    if style == "sheet":
        yield f"d:sheet_metal/{family.removesuffix('_block')}_sheet_metal"
    if style == "plated":
        yield f"d:plate_metal/{family.removesuffix('_block')}_plate_metal"
    if family.startswith("waxed_"):
        prefix = family.removeprefix("waxed_").removesuffix("_block").removesuffix("copper")
        if style in COPPER:
            yield "v:" + prefix + COPPER[style]
        if style == "sheet":
            yield f"a:copper/{prefix}copper_roof_top"
        if style == "shuttered":
            yield f"a:copper/{prefix}copper_shingles"
    for motif in STEEL.get(style, "").split():
        yield f"c:{motif}/{family}"
    if style in METAL_STYLES:
        yield f"c:{METAL_STYLES[style]}/{METALLIC[family]}_concrete"


SINGLES = {
    "iron_bars": {
        "barbed": "o:ironpane/barbedwire-side", "bolted": "o:ironpane/bars-side",
        "chained": "d:chain_link_fence/iron_chain_link", "crossbolted": "o:ironpane/cage-side",
        "crossed": "o:ironpane/terrain-glass-thickgrid", "floral": "o:ironpane/terrain-glass-ornatesteel-side",
        "harp": "o:ironpane/fenceIron-side", "top": "o:ironpane/bars-top",
        "linked": "o:ironpane/terrain-glass-thingrid-side",
        "loose": "v:iron_bars", "piked": "o:ironpane/spikes-side", "railed": "a:bars/andesite_bars",
        "sighthole": "o:ironpane/cage-side", "stepped": "o:ironpane/fenceIronTop-side",
        "sturdy": "d:metal_bars/industrial_iron_bars", "supported": "d:metal_bars/iron_bars",
        "thorned": "o:ironpane/barbedwire-side", "victorian_pikes": "o:ironpane/fenceIronTop-side",
        "woven": "d:chain_link_fence/industrial_iron_chain_link", "zippered": "o:ironpane/terrain-glass-thingrid-side",
    },
    "glass": {
        "arched_leaded_pillar": "c:chinese2/glass", "circle_oak": "c:bubble/glass",
        "fancy_leaded": "c:ornatesteel_old/glass", "large_diamond_leaded": "c:japanese/glass",
        "lead_woven": "c:dungeon/glass", "oak_bared": "a:palettes/oak_window",
        "oak_bordered": "a:palettes/framed_glass", "oak_diamond_bordered": "c:japanese2/glass",
        "oak_horizontal_lined": "a:palettes/horizontal_framed_glass", "oak_large_diamond": "c:chinese/glass",
        "oak_line_bared": "c:ironfencemodern/glass", "oak_ornate_bared": "a:palettes/ornate_iron_window",
        "oak_snowflake": "c:chrono/glass", "oak_woven": "a:palettes/tiled_glass",
        "square_oak": "q:framed_glass", "vertical_leaded": "a:palettes/vertical_framed_glass",
    },
    "glass_pane": {
        "circle_oak_top": "o:glasspane/terrain-glassbubble-top", "oak_bared_top": "o:glasspane/chinese-top",
        "oak_bordered_top": "a:palettes/framed_glass_pane_top", "oak_diamond_bordered_top": "o:glasspane/japanese2-top",
        "oak_horizontal_lined_top": "o:glasspane/terrain-glassstreak-top",
        "oak_large_diamond_top": "o:glasspane/japanese-top",
        "oak_line_bared_top": "a:palettes/industrial_iron_window_pane_top",
        "oak_ornate_bared_top": "a:palettes/ornate_iron_window_pane_top",
        "oak_snowflake_top": "o:glasspane/chinese2-top", "oak_woven_top": "o:glasspane/chinese-top",
        "square_oak_top": "a:palettes/framed_glass_pane_top",
    },
    "cobweb": {"broken": "b:hanging_cobweb_broken", "arch": "b:hanging_cobweb_single",
               "floor": "b:webbing", "dense": "v:cobweb", "hanging_broken": "b:hanging_cobweb_strand_broken",
               "hanging": "b:hanging_cobweb", "scattered": "b:stringy_cobweb_alt",
               "stretched": "b:hanging_cobweb_strand",
               "stringy": "b:stringy_cobweb", "thick_floor": "v:cobweb"},
    "nether_wart_block": {
        "dried": "o:netherrack/a1-netherrack-meatrock", "rough": "o:netherrack/a1-netherrack-meatred",
        "bubbling": "o:netherrack/a1-netherrack-guts", "scabbed": "o:netherrack/a1-netherrack-gutsdark",
        "speckled": "v:nether_wart_block", "crumbled": "o:netherrack/a1-netherrack-bloodgravel",
    },
    "warped_wart_block": {"dried": "g:shulkren_wart_block_nodots", "speckled": "v:warped_wart_block"},
    "mushroom_stem": {"old": "g:brown_mushroom_stem", "smooth": "g:white_mushroom_stem",
                      "broken": "v:mushroom_block_inside", "warm": "v:mushroom_stem"},
    "nether_sprouts": {"corny": "g:embur_sprouts", "corrupted": "g:lament_sprouts", "high": "g:embur_roots",
                       "sprouts_weeds": "g:weeping_roots", "thin": "v:warped_roots", "short": "b:sprout"},
    "crimson_roots": {"budding": "v:crimson_roots", "flowered": "g:embur_roots", "sprouting": "g:weeping_roots"},
    "warped_roots": {"bloomed": "v:warped_roots", "sprouting": "g:embur_sprouts"},
    "red_mushroom_block": {"spotted": "v:red_mushroom_block", "freckled": "old:mushroom_block_skin_red",
                           "light_smooth": "g:milkcap_mushroom_block", "dark_smooth": "g:blewit_mushroom_block"},
    "brown_mushroom_block": {"spotted": "v:brown_mushroom_block", "freckled": "old:mushroom_block_skin_brown",
                             "light_smooth": "g:milkcap_mushroom_block", "dark_smooth": "g:death_cap_mushroom_block",
                             "white_dusted": "v:mushroom_block_inside"},
    "gravel": {"andesite": "f:gravel/andesite", "dirty": "f:gravel/shale", "dusty": "f:gravel/chalk",
               "orange": "f:gravel/rhyolite", "rought": "f:gravel/gabbro", "sandy": "f:gravel/limestone",
               "sifted": "f:gravel/diorite"},
    "sand": {"ash": "b:black_sand", "coarse": "f:sand/conglomerate", "desert": "f:sand/limestone",
             "kelp": "f:sand/schist", "lush_red": "g:red_cracked_sand", "overgrown": "b:mossy_black_sand",
             "pearl": "g:white_sand", "soft": "f:sand/chalk", "tar": "g:black_sand",
             "wet_red": "f:sand/granite", "wet": "f:sand/claystone"},
    "soul_sand": {"faded": "f:sand/gneiss", "fine": "f:sand/shale", "graveled": "f:gravel/shale",
                  "hardened": "q:soul_sandstone", "sifted": "f:sand/slate", "smoothed": "q:cut_soul_sandstone",
                  "trampled": "q:soul_sandstone_bottom"},
    "ladder": {"crooked": "q:acacia_ladder", "crooked_plank": "q:jungle_ladder", "crooked_ropeplank": "q:bamboo_ladder",
               "metal": "q:iron_ladder", "mossy": "q:azalea_ladder", "plank": "v:ladder", "railed": "q:dark_oak_ladder",
               "rope_planked": "q:spruce_ladder", "roped": "q:birch_ladder", "strong": "d:ladders/ladder_iron"},
    "leaves": {"apple": "extra:leaves_apple", "cherry": "o:leaves/roses", "dead": "o:leaves/dead",
               "frosted": "b:snowblossom_leaves", "frosted_top": "b:snowblossom_leaves",
               "golden_apple": "aether:natural/golden_oak_leaves", "golden_cherry": "autumnity:yellow_maple_leaves",
               "golden": "b:yellow_maple_leaves", "magenta_flower": "o:leaves/pinkpetal",
               "orange": "b:orange_maple_leaves", "red": "b:red_maple_leaves",
               "white_flower": "b:flowering_oak_leaves"},
    "vine": {"flowery": "extra:flowervine", "lush": "g:skyris_vine_flowering", "long": "b:spanish_moss_plant",
             "thin": "b:spanish_moss", "poisonous": "g:lament_vine_plant", "thicc": "v:cave_vines_plant",
             "droopy": "b:willow_vine", "ivy": "v:vine", "leafy": "q:cut_vine", "nether": "g:lament_vine",
             "warped": "g:shulkren_vine"},
    "lily_pad": {"dark_large": "extra:lilypadteal", "light_leaf": "extra:lilypadyellow",
                 "leaf": "extra:lilypadgreen", "large": "g:plant_lilypad", "smol": "extra:tinylily",
                 "dark_smol": "extra:smalllily", "rough": "extra:mediumlily", "big_flower": "extra:lilyflower",
                 "flowering": "reliquary:fertile_lily_pad", "micro_pads": "g:tiny_lily_pads",
                 "smooth": "v:lily_pad"},
    "sponge": {"giant": "old:sponge", "soft": "v:sponge", "old": "v:wet_sponge"},
    "moss_block": {"blobby": "extra:moss", "crunchy": "g:mossy_stone", "smooth": "v:moss_block",
                   "old": "v:pale_moss_block", "sprinkled": "b:glowing_moss_block"},
    "mangrove_roots": {"muddy": "v:muddy_mangrove_roots_side", "muddy_top": "v:muddy_mangrove_roots_top",
                       "thin": "v:mangrove_roots_side", "thin_top": "v:mangrove_roots_top"},
    "dried_kelp_block": {"compact": "v:dried_kelp_side", "compact_top": "v:dried_kelp_top",
                         "bamboo": "v:bamboo_block", "bamboo_top": "v:bamboo_block_top",
                         "mossy": "v:moss_block", "mossy_top": "v:moss_block",
                         "netherwart": "v:nether_wart_block", "netherwart_top": "v:nether_wart_block",
                         "wart": "v:warped_wart_block", "wart_top": "v:warped_wart_block"},
    "bone_block": {"cracked": "v:bone_block_side", "cracked_top": "v:bone_block_top",
                   "inscribed": "q:calcite_pillar", "inscribed_top": "q:calcite_pillar_top",
                   "tiled": "t:brick_bone", "tiled_top": "t:brick_bone",
                   "reinforced": "t:fancybrick_bone", "reinforced_top": "t:fancybrick_bone"},
    "hay_block": {"bundled": "v:hay_block_side", "bundled_top": "v:hay_block_top",
                  "jungle": "q:bamboo_mat_side", "jungle_top": "q:bamboo_mat_full"},
}

LIGHTS = {
    "broken": "chaotic_small", "bulbed": "jellybean", "cracked": "cracked", "double_inlayed": "array",
    "edged_lantern": "encased_bricks", "fancy": "weaver", "fancy_lantern": "weaver",
    "framed": "panel", "hived": "mosaic", "inlayed": "circular", "lantern": "tiles_medium",
    "ornate": "ornate", "ornate_lantern": "ornate", "polished": "cut", "reinforced": "triple_bricks",
    "shimmering": "prism", "smooth": "large_tile", "special": "twist", "thick_inlayed": "panel",
    "tiled_pillar": "pillar", "wither_engraved": "zag", "nether_engraved": "braid",
}


def _style(stem, material):
    if stem.startswith(material + "_"):
        return stem[len(material) + 1:]
    if stem.endswith("_" + material):
        return stem[:-len(material) - 1]
    return stem.replace("_" + material + "_", "_", 1)


def _single_sources(family, stem):
    style = _style(stem, family)
    if family in STONES:
        for motif in MOTIFS.get(style, "").split():
            if family in OLD_FAMILIES and family in ("magma_block", "prismarine", "dark_prismarine", "basalt", "clay"):
                yield f"o:{OLD_FAMILIES[family]}/{LEGACY_MOTIF.get(motif, motif)}"
        yield from _stone_sources(family, style)
        for motif in MOTIFS.get(style, "").split():
            yield f"o:{OLD_FAMILIES.get(family, family)}/{LEGACY_MOTIF.get(motif, motif)}"
        return
    if family in METALLIC:
        yield from _metal_sources(family, style)
        return
    if family.endswith("_leaves"):
        family = "leaves"
    if family in ("red_mushroom", "brown_mushroom"):
        stage = {"micro": 0, "double": 1, "trio": 2, "clustered": 3}.get(style)
        if stage is not None:
            yield f"farmersdelight:{family}_colony_stage{stage}"
        stage = {"mini": 1, "cluster": 2, "bushel": 3}.get(style)
        if stage:
            yield f"ic:{family.split('_')[0]}Mushroom.{stage}"
        if style == "hooded":
            yield "old:mushroom_" + family.split("_")[0]
        if style == "button":
            yield "v:" + family
        if style == "umbrella":
            yield "extra:flatmushroom"
        if style == "bulbed":
            yield "bug:bulbCappedShroom"
    if family == "crimson_fungus":
        choice = {"hooded": "v:crimson_fungus", "double": "thermal:redstone_mushroom_2",
                  "clustered": "thermal:redstone_mushroom_3", "umbrella": "thermal:redstone_mushroom_4",
                  "button": "thermal:redstone_mushroom_1"}
        if style in choice:
            yield choice[style]
    if family == "warped_fungus":
        choice = {"hooded": "v:warped_fungus", "bulbed": "g:blue_glowshroom", "umbrella": "g:shulkren_fungus",
                  "mini": "q:glow_shroom_small", "franken": "g:soul_shroom", "button": "b:glowshroom"}
        if style in choice:
            yield choice[style]
    if family == "ladder" and style == "roped":
        yield "old_ladder:rope_ladder"
    if family in SINGLES:
        if style in SINGLES[family]:
            yield SINGLES[family][style]
        return
    if family == "terracotta" and style in DYED["terracotta"]:
        motif = DYED["terracotta"][style]
        yield "o:hardenedclay/" + LEGACY_MOTIF.get(motif, motif)
    if family.endswith("_stained_glass"):
        dye = family.removesuffix("_stained_glass").replace("_", "").replace("lightgray", "silver")
        pattern = {"vertical_stiped": "streaks", "woven": "brick", "small": "rough", "large_diamond": "panel"}
        if style in pattern:
            yield f"o:glass_stained/{dye}/{pattern[style]}"
    yield from _dyed_sources(family, style)
    if family.endswith("_planks") and style in PLANKS:
        yield from _plank_sources(family.removesuffix("_planks"), PLANKS[style])
    if family.endswith("_trapdoor") and style in TRAPS:
        wood = family.removesuffix("_trapdoor")
        for kind in TRAPS[style].split():
            if kind in ("vanilla", "iron"):
                yield f"v:{wood if kind == 'vanilla' else 'iron'}_trapdoor"
            else:
                yield f"r:{kind}/{wood}_{kind}_trapdoor"
                if wood == kind:
                    yield f"r:{kind}/{kind}_trapdoor"
                related = WOOD_RELATIVES[wood][2]
                yield f"r:{kind}/{related}_{kind}_trapdoor"
        alternate = {
            "airy": "b:palm", "checkered": "v:birch", "classic": "v:oak", "cobweb": "v:bamboo",
            "distorted": "b:dead", "golden_barred": "v:copper", "leafy": "q:azalea", "meshed": "v:bamboo",
            "overgrown": "b:willow", "screened": "v:birch", "slotted": "v:acacia", "suspicious": "q:ancient",
            "twisted": "b:umbran", "vined": "b:willow", "warted": "v:crimson", "woven": "v:jungle",
            "barred": "v:iron", "classic_windowed": "v:oak", "heavy": "v:dark_oak", "fancy": "q:blossom",
            "windowed": "v:cherry",
        }
        if style in alternate:
            yield alternate[style] + "_trapdoor"
    if family in ("glowstone", "sea_lantern", "shroomlight") and style in LIGHTS:
        motif = LIGHTS[style]
        if family == "sea_lantern":
            yield f"o:prismarine/{LEGACY_MOTIF.get(motif, motif)}"
            yield f"c:{motif}/light_blue_concrete"
        else:
            yield f"c:{motif}/glowstone"
            yield f"o:glowstone/{LEGACY_MOTIF.get(motif, motif)}"
    if family == "torch":
        torch = ("acacia", "birch", "crimson", "dark_oak", "glow", "iron", "jungle", "spruce", "warped")
        if style in torch:
            yield f"o:torch/torch{torch.index(style) + 1}"
    if family == "bookshelf":
        extra = {
            "ancient_vertical_oak": "allthemodium:ancient_bookshelf",
            "ancient_cubed_oak": "allthemodium:soul_bookshelf",
            "ancient_oak_large": "allthemodium:demonic_bookshelf",
            "botanical_oak_cubed": "q:blossom_bookshelf", "vertical_botanical_oak": "q:cherry_bookshelf",
            "vertical_mixed_oak": "q:crimson_bookshelf", "mixed_oak_large": "q:warped_bookshelf",
            "vertical_oak_webbed": "q:mangrove_bookshelf", "cubed_oak_webbed": "q:ancient_bookshelf",
            "mixed_cubed_oak": "autumnity:maple_bookshelf",
            "cubed_oak_empty": "autumnity:chiseled_maple_bookshelf_empty",
            "oak_large": "q:spruce_bookshelf",
        }
        if style in extra:
            yield extra[style]
        if "empty" in style:
            yield "v:chiseled_bookshelf_empty"
        elif "botanical" in style:
            yield "q:azalea_bookshelf"
        elif "ancient" in style:
            yield "q:ancient_bookshelf"
        elif "lighted" in style:
            yield "q:birch_bookshelf"
        elif "webbed" in style or style == "dusty":
            yield "q:dark_oak_bookshelf"
        elif "historical" in style:
            yield "q:spruce_bookshelf"
        elif "mixed" in style:
            yield "q:jungle_bookshelf"
        elif "spaced" in style:
            yield "q:bamboo_bookshelf"
        elif "cubed" in style:
            yield "q:acacia_bookshelf"
        elif "vertical" in style:
            yield "q:mangrove_bookshelf"
        else:
            yield "v:bookshelf"


def propose(targets, sources):
    """Offer only available ordinary resources. The caller handles priority against earlier trials."""
    relevant = {name for name in targets if name.startswith(ROOT + "block/")}
    used = Counter()
    for generator in [*(_wood_pairs(wood) for wood in WOODS), _other_pairs()]:
        for group, choices, reason in generator:
            paths = [ROOT + "block/" + name + ".png" for name in group]
            if not relevant.issuperset(paths):
                continue
            for options in choices:
                selected = [_path(path) for path in options]
                if len(selected) != len(paths) or not all(name in sources for name in selected):
                    continue
                for target, source in zip(paths, selected):
                    relevant.remove(target)
                    yield target, source, "Chipped " + reason, "trial"
                break

    for target in sorted(relevant):
        parts = target[len(ROOT):].split("/")
        if len(parts) != 3:
            continue
        family, stem = parts[1], parts[2][:-4]
        if stem.endswith("_ctm"):
            continue
        options = (_path(path) for path in _single_sources(family, stem))
        valid = list(dict.fromkeys(path for path in options if path in sources))
        if valid:
            source = min(valid, key=lambda path: used[family, path])
            used[family, source] += 1
            yield target, source, "Chipped approximate " + family + " decoration", "trial"


def _door_piece(slot, low, high):
    # The two 8x8 faces meet at y=8. Mirror the reverse face and close the outer edge for in-hand views.
    texture = "#" + slot
    faces = {
        "north": {"uv": [16, 0, 0, 16], "texture": texture},
        "south": {"uv": [0, 0, 16, 16], "texture": texture},
        "east": {"uv": [14, 0, 16, 16], "texture": texture},
        "west": {"uv": [0, 0, 2, 16], "texture": texture},
    }
    if low == 0:
        faces["down"] = {"uv": [0, 14, 16, 16], "texture": texture}
    if high == 16:
        faces["up"] = {"uv": [0, 0, 16, 2], "texture": texture}
    return {"from": [4, low, 7.5], "to": [12, high, 8.5], "faces": faces}


def _door_model(bottom, top):
    # Explicit geometry cannot inherit the builtin/generated item parent.
    display = {
        "ground": {"translation": [0, 2, 0], "scale": [0.5] * 3},
        "head": {"rotation": [0, 180, 0], "translation": [0, 13, 7]},
        "thirdperson_righthand": {"translation": [0, 3, 1], "scale": [0.55] * 3},
        "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.13, 3.2, 1.13], "scale": [0.68] * 3},
        "fixed": {"rotation": [0, 180, 0]},
    }
    model = {
        "ambientocclusion": False, "gui_light": "front", "display": display,
        "textures": {"particle": "#bottom", "bottom": bottom, "top": top},
        "elements": [_door_piece("bottom", 0, 8), _door_piece("top", 8, 16)],
    }
    return json.dumps(model, sort_keys=True, separators=(",", ":")).encode("ascii")


def door_models(archives, provided, covered):
    """Use the two remapped world sprites directly for matching generated Chipped door items."""
    result = {}
    prefix = "assets/chipped/models/item/"
    for file in archives:
        with zipfile.ZipFile(file) as archive:
            members = archive.NameToInfo
            for path in members:
                if not path.startswith(prefix) or not path.endswith("_door.json") or path in provided:
                    continue
                stem = path[len(prefix):-5]
                if not any(stem.endswith("_" + wood + "_door") for wood in WOODS):
                    continue
                item = json.loads(archive.read(path))
                layer = item.get("textures", {}).get("layer0", "")
                if not isinstance(layer, str):
                    continue
                if not layer.startswith("chipped:item/") or not layer.endswith("/" + stem):
                    continue
                if item != {"parent": "minecraft:item/generated", "textures": {"layer0": layer}}:
                    continue
                original = ROOT + layer.split(":")[1] + ".png"
                if original in provided or original in covered:
                    continue
                model = "assets/chipped/models/block/" + stem + "_bottom_left.json"
                other = model.replace("_bottom_left.json", "_top_left.json")
                if any(face not in members or face in provided for face in (model, other)):
                    continue
                base = layer.replace(":item/", ":block/")
                bottom, top = base + "_bottom", base + "_top"
                expected = {"bottom": bottom, "top": top}
                world = {"parent": "minecraft:block/door_bottom_left", "textures": expected}
                if json.loads(archive.read(model)) != world:
                    continue
                world["parent"] = "minecraft:block/door_top_left"
                if json.loads(archive.read(other)) != world:
                    continue
                faces = [ROOT + sprite.split(":")[1] + ".png" for sprite in (bottom, top)]
                if all(face in covered for face in faces):
                    result[path] = _door_model(bottom, top)
    return result
