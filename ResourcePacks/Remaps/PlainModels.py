"""Optional redirects for single-material, ordinary Rechiseled models sharing sprites with Fusion variants."""

import json
import zipfile


# Require the original parent and the original texture slots for every candidate. These are the only model names
# and shapes examined. The adjacent Fusion models and all their PNG, metadata and state resources are preserved.
SHAPES = {
    "": "cube",
    "_slab_double": "cube",
    "_slab_bottom": "slab",
    "_slab_top": "slab_top",
    "_stairs": "stairs",
    "_stairs_inner": "inner_stairs",
    "_stairs_outer": "outer_stairs",
}
CUBE = {"up", "down", "north", "south", "east", "west", "particle"}
PART = {"top", "bottom", "side"}

# Each named motif selects a distinct direct sprite. Prefer leaving unmatched decorations alone.
STONE = {
    "big_tiles": "large_tile", "large_tiles": "large_tile", "small_tiles": "tiles_small",
    "tiles": "tiles_medium", "squares": "array", "brick_pattern": "triple_bricks",
    "brick_paving": "soft_bricks", "bricks": "solid_bricks", "small_bricks": "small_bricks",
    "rotated_bricks": "chaotic_bricks", "paving": "road", "path": "road", "diagonal_bricks": "slant",
    "diagonal_tiles": "slant", "slanted_tiles": "slant", "stripes": "slant", "dented": "dent",
    "dotted": "jellybean", "wavy": "weaver", "waves": "weaver", "woven": "weaver",
    "spiral_pattern": "twist", "chiseled": "ornate", "chiseled_bricks": "encased_bricks",
    "bordered": "panel", "bordered_diagonal_tiles": "panel", "circles": "circular",
    "chiseled_circles": "circular", "pattern": "mosaic", "patterned": "mosaic",
    "crushed": "chaotic_small", "pulverized": "chaotic_small", "blobs": "chaotic_medium",
    "pillar": "pillar", "pillars": "pillar", "chiseled_pillar": "pillar", "rows": "layer",
    "smooth_brick_paving": "french", "smooth_tiles": "prism", "jagged_pattern": "zag",
    "crosses": "braid", "mesh": "braid", "polished": "cut", "beams": "pillar",
}
WOOD = {
    "beams": "crude_vertical", "crate": "shipping_crate", "flooring": "smooth",
    "large_tiles": "large", "squares": "encased", "tiles": "paneling", "woven": "braid",
    "brick_paving": "stacked", "pattern": "log_bordered", "small_tiles": "crude_paneling",
}

# Chisel uses slightly different IDs for these materials.
CHISEL_NAMES = {
    "quartz_block": "quartz", "nether_bricks": "nether_brick", "prismarine_bricks": "prismarine",
    "cobbled_deepslate": "deepslate",
}


def _choices():
    for material in (
        "andesite", "basalt", "blackstone", "coal_block", "cobbled_deepslate", "cobblestone", "diorite", "end_stone",
        "glowstone", "granite", "nether_bricks", "prismarine_bricks", "purpur", "quartz_block", "red_sandstone",
        "redstone_block", "sandstone", "stone",
    ):
        donor = CHISEL_NAMES.get(material, material)
        for pattern, motif in STONE.items():
            # These Chisel assets duplicate another motif in the inventoried ATM10 packs.
            if (donor, motif) in {("granite", "tiles_small"), ("coal_block", "chaotic_medium")}:
                continue
            if (donor, motif) == ("quartz", "array"):
                # Rechiseled's ordinary chiseled_squares sprite already uses the array motif.
                motif = "large_tile"
            yield "rechiseled", material + "_" + pattern, f"chisel:block/{motif}/{donor}"
    for wood in ("oak", "dark_oak", "spruce", "jungle", "birch", "acacia", "bamboo", "cherry", "mangrove",
                 "crimson", "warped"):
        for pattern, motif in WOOD.items():
            yield "rechiseled", f"{wood}_planks_{pattern}", f"chisel:block/{motif}/{wood}_planks"

    for material, motifs in (
        ("iron_block", {"gears": "gears", "framed": "crate_light", "bordered": "crate_dark", "lines": "vents",
                        "small_bricks": "brick"}),
        ("gold_block", {"small_bricks": "brick", "bordered": "crate_light", "tiles": "plates"}),
        ("lapis_block", {"bordered": "panel", "decorated": "ornate", "stripes": "ornatelayer"}),
        ("diamond_block", {"grid": "cells", "chiseled_cubes": "four", "chiseled": "fourornate"}),
        ("emerald_block", {"chiseled": "ornate", "patterned_squares": "four", "bordered_plating": "panelclassic"}),
        ("dirt", {"chunks": "chunky", "bricks": "bricks", "small_bricks": "bricks2", "squares": "panel"}),
    ):
        for pattern, motif in motifs.items():
            yield "rechiseled", material + "_" + pattern, f"chisel:block/{motif}/{material}"

    for target, donor in (
        ("blackstone_brick_pattern", "quark:block/blackstone_bricks"),
        ("blackstone_brick_paving", "minecraft:block/polished_blackstone_bricks"),
        ("copper_block_pattern", "minecraft:block/chiseled_copper"),
        ("copper_block_small_bricks", "minecraft:block/cut_copper"),
        ("mossy_cobblestone_paving", "quark:block/mossy_cobblestone_bricks"),
        ("basalt_bricks", "tfc:block/stonetypes/bricks/basalt"),
        ("dirt_tilled", "minecraft:block/farmland"),
        ("obsidian_bricks", "tconstruct:block/obsidian_bricks"),
        ("nether_bricks_chiseled_squares", "minecraft:block/chiseled_nether_bricks"),
    ):
        yield "rechiseled", target, donor
    yield "rechiseledcreate", "rose_quartz_bricks", "silentgems:block/rose_quartz_bricks"
    yield "rechiseledcreate", "rose_quartz_squares", "create:block/palettes/small_rose_quartz_tiles"
    yield "rechiseledcreate", "rose_quartz_polished_block", "create:block/palettes/rose_quartz_side"


def _alternate_choices():
    # A second pass for ordinary cubes with no native Chisel equivalent.
    stones = {
        "blackstone": "deepslate", "basalt": "gray_concrete", "quartz_block": "white_concrete",
        "nether_bricks": "brown_concrete", "netherrack": "red_concrete", "red_nether_bricks": "red_concrete",
        "obsidian": "black_concrete", "amethyst_block": "purple_concrete", "copper_block": "orange_concrete",
        "lapis_block": "blue_concrete", "emerald_block": "lime_concrete", "prismarine_bricks": "cyan_concrete",
        "dark_prismarine": "green_concrete", "bone_block": "quartz", "blue_ice": "ice",
        "netherite_block": "deepslate", "diamond_block": "light_blue_concrete", "gold_block": "yellow_concrete",
        "iron_block": "light_gray_concrete", "mossy_cobblestone": "cobblestone",
    }
    extras = {
        "smooth": "raw", "large_bricks": "solid_bricks", "decorated": "ornate", "bundled": "braid",
        "decorated_bordered": "panel", "spots": "jellybean", "inverted_dented": "prism",
        "fabric": "weaver", "diagonal_stripes": "slant", "cracked": "cracked", "scales": "zag",
        "shiny_bordered": "panel", "rhombuses": "slant", "compacted": "prism",
    }
    for material, donor in stones.items():
        for pattern, motif in (STONE | extras).items():
            yield "rechiseled", material + "_" + pattern, f"chisel:block/{motif}/{donor}"
    for wood in ("oak", "dark_oak", "spruce", "jungle", "birch", "acacia", "crimson"):
        for pattern, motif in (("bricks", "crude_horizontal"), ("brick_pattern", "encased_large"),
                               ("small_bricks", "encased_smooth"), ("wavy", "vertical")):
            yield "rechiseled", f"{wood}_planks_{pattern}", f"chisel:block/{motif}/{wood}_planks"


def _path(sprite):
    namespace, name = sprite.split(":", 1)
    return f"assets/{namespace}/textures/{name}.png"


def redirect(archives, provided, available, extended=False):
    """Return model overrides only. No new blocks, atlas aliases, texture sheets, or blockstates."""
    overrides = {}
    for archive_path in archives:
        with zipfile.ZipFile(archive_path) as archive:
            members = archive.NameToInfo
            used = set()
            choices = list(_choices())
            if extended:
                choices.extend(_alternate_choices())
            for namespace, stem, donor in choices:
                if donor in used or _path(donor) not in available:
                    continue
                original = f"{namespace}:block/{stem}"
                path = _path(original)
                if path not in members or path in available or path in provided:
                    continue
                metadata = path + ".mcmeta"
                if metadata not in members or metadata in provided:
                    continue
                settings = json.loads(archive.read(metadata))
                if set(settings) != {"fusion"} or settings["fusion"].get("type") != "connecting":
                    continue
                for suffix, shape in SHAPES.items():
                    model = f"assets/{namespace}/models/block/{stem}{suffix}.json"
                    if model not in members:
                        continue
                    data = json.loads(archive.read(model))
                    if set(data) != {"parent", "textures"} or data["parent"] != "minecraft:block/" + shape:
                        continue
                    textures = data["textures"]
                    if set(textures) != (CUBE if shape == "cube" else PART):
                        continue
                    if not all(value == original for value in textures.values()):
                        continue
                    # Keep assignments stable if another pack provides one or more of the eligible shapes.
                    used.add(donor)
                    if model in provided or model in overrides:
                        continue
                    data["textures"] = {slot: donor for slot in textures}
                    overrides[model] = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("ascii")
    return overrides
