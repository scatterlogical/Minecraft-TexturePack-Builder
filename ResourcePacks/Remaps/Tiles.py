"""Atlas-only Chisel 1.12 to Chisel Reborn 2.0.1 tile redirects.

The pinned Garden of Glass 1.12.2 archive contains CTM descriptors alongside the original PNG sheets.
Athena 4.0.6 can address each tile through the vanilla atlas. No image is decoded or generated here.
"""

from collections import defaultdict
import re


ROOT = "assets/chisel/textures/block/ctm/"
LEGACY = "assets/chisel/textures/blocks/"
TILES = re.compile(r"([a-z_]+)/([a-z_]+)/([0-9]+)\.png")
DYES = (
    "white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray",
    "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black",
)

# Both colour families use the legacy lightblue / lightgray spelling.
MATERIALS = {
    "andesite": "andesite", "bricks": "bricks", "coal_block": "coal/coal",
    "cobblestone": "cobblestone", "deepslate": "basalt", "diorite": "diorite",
    "end_stone": "endstone", "glowstone": "glowstone", "granite": "granite",
    "ice": "ice", "prismarine": "prismarine", "purpur": "purpur", "quartz": "quartz",
    "red_sandstone": "sandstonered", "redstone_block": "redstone",
    "sandstone": "sandstoneyellow", "stone": "stone",
    **{dye + "_concrete": "concrete_" + dye.replace("_", "") for dye in DYES},
}
CONNECTED = {
    "encased_bricks": "bricks-encased", "large_tile": "tiles-large",
    "circular": "circular", "dent": "dent", "mosaic": "mosaic", "weaver": "weaver",
}
GLASS = {
    "chrono": "chrono", "bubble": "terrain-glassbubble", "noborder": "terrain-glassnoborder",
    "light": "terrain-glasslight", "ornatesteel": "terrain-glass-ornatesteel",
    "shale": "terrain-glassshale", "steelframe": "terrain-glass-steelframe", "stone": "terrain-glassstone",
}
SPECIAL_CONNECTED = {
    ("reinforced", "dirt"): "dirt/reinforceddirt",
    ("reinforcedcobble", "dirt"): "dirt/reinforcedcobbledirt",
    ("sunken", "stone"): "stone/extra/sunken",
    ("sunken", "deepslate"): "cobblestone/extra/indent",
    ("mosaic", "nether_brick"): "magma/mosaic",
}
GRID = {
    "array": ("array", 2), "jellybean": ("jellybean", 2), "slant": ("slanted", 2), "zag": ("zag", 2),
    "chaotic_bricks": ("bricks-chaotic", 3), "cut": ("cuts", 4),
}
SPECIAL_GRID = {
    ("cells", "diamond_block"): ("diamond/terrain-diamond-cells", 2),
    ("masonry", "coal_block"): ("coal/coal/masonry", 2),
    ("masonry", "emerald_block"): ("emerald/masonryemerald", 2),
    ("masonry", "lapis_block"): ("lapis/masonrylapis", 2),
    ("slant", "nether_brick"): ("magma/slanted", 2),
}
ARRAY_REPEATS = {"array/diorite", "array/granite"}
# Reborn's nine weighted models can use the old release's same-species, matching grain variants.
# The old translation file calls chaotic "Disarray Vertical" and chaotic-hor "Disarray Horizontal".
WOODS = {"acacia", "birch", "dark_oak", "jungle", "oak", "spruce"}
WOOD_FACES = {
    "crude_horizontal": ("chaotic-hor", "short"),
    "crude_vertical": ("chaotic", "vertical-uneven"),
    "vertical": ("vertical", "vertical-uneven"),
}
# Chisel 1.12 CTMLogic.fillSubmaps uses a 4-by-4 quarter-face table. The four
# half-width regions are full faces. Athena's material slots in Chisel Reborn are
# 0 = base/particle, 1 = empty, 2 = vertical, 3 = horizontal, 4 = center.
ROLES = ("empty", "vertical", "horizontal", "center")
ALL_ROLES = ("particle", *ROLES)
# The legacy planks have no authored connection sheets. Use the same species for each role.
# Isolated boards retain their motif, surrounded boards expose the field, edges follow the grain.
# These trials can show joins between quadrants, especially at inside corners.
PLANK_ROLES = {
    "braid": ("parquet", "parquet", "vertical-uneven", "short", "fancy"),
    "crude_horizontal": ("chaotic-hor", "short", "vertical-uneven", "chaotic-hor", "chaotic-hor"),
    "encased": ("fancy", "short", "vertical", "short", "fancy"),
    "encased_large": ("double-side", "large", "vertical", "double-side", "double-top"),
    "encased_smooth": ("crate-fancy", "clean", "vertical", "clean", "fancy"),
    "large": ("large", "large", "vertical", "short", "large"),
    "log_bordered": ("crateex", "short", "vertical", "short", "crateex"),
    "paneling": ("panel-nails", "double-side", "vertical", "double-side", "panel-nails"),
    "shipping_crate": ("crate", "short", "crateex", "short", "crate-fancy"),
    "smooth": ("clean", "clean", "vertical", "short", "clean"),
}
CRIMSON_FIELDS = {
    # Reborn's log_bordered/crimson_planks uses animated tiles, keep its ordinary pack fallback.
    "braid": "braid", "encased": "stacked", "encased_large": "large", "encased_smooth": "smooth",
    "large": "large", "paneling": "crude_paneling",
    "shipping_crate": "crude_paneling", "smooth": "smooth",
}
CRIMSON_ALTERNATES = {
    "crude_horizontal": "stacked", "crude_vertical": "vertical", "vertical": "crude_vertical",
}


def _planks(motif, species):
    if species == "crimson":
        # Garden predates crimson. Only use the physical, already active BDcraft crimson plank sprites.
        if motif in CRIMSON_FIELDS:
            names = (motif, CRIMSON_FIELDS[motif], "vertical", "stacked", motif)
            roles = ["Trial crimson plank " + role for role in ALL_ROLES]
        elif motif in CRIMSON_ALTERNATES:
            names = (motif,) * 7 + (CRIMSON_ALTERNATES[motif],) * 2
            roles = ["Weighted crimson plank variants (7:2)"] * len(names)
        else:
            return
        for name, role in zip(names, roles):
            yield "assets/chisel/textures/block/" + name + "/crimson_planks.png", role, None
        return
    if species not in WOODS:
        return
    prefix = LEGACY + "planks-" + species.replace("_", "-") + "/"
    if motif in WOOD_FACES and (motif, species) != ("crude_horizontal", "acacia"):
        primary, alternate = WOOD_FACES[motif]
        for name in (primary,) * 7 + (alternate,) * 2:
            yield prefix + name + ".png", "Weighted plank variants (7:2)", None
    elif motif in PLANK_ROLES:
        for name, role in zip(PLANK_ROLES[motif], ALL_ROLES):
            yield prefix + name + ".png", "Trial same-species plank " + role, None


def _connected_stem(motif, material):
    if motif in CONNECTED and material in MATERIALS:
        return MATERIALS[material] + "/" + CONNECTED[motif]
    if material == "glass" and motif in GLASS:
        return "glass/" + GLASS[motif]
    if motif in ("legacy", "llama") and material.endswith("_wool"):
        dye = material[:-5]
        if dye in DYES:
            return "wool/" + motif + "/" + dye.replace("_", "")
    return SPECIAL_CONNECTED.get((motif, material))


def _region(number, divisor):
    return dict(x=number % divisor, y=number // divisor, width=1, height=1, divisor_x=divisor, divisor_y=divisor)


def _choices(motif, material):
    stem = _connected_stem(motif, material)
    if stem:
        base = LEGACY + stem
        yield base + ".png", "Athena particle", None
        for index, role in enumerate(ROLES):
            yield base + "-ctm.png", "Athena connected " + role, _region(index, 2)
        return
    if motif == "french" and material in MATERIALS:
        stems = ("french-1", "french-2")
        if material == "coal_block":
            stems += ("french", "french-alt")
        if material == "deepslate":
            stems = ("french-1",)
        for name in stems:
            yield LEGACY + MATERIALS[material] + "/" + name + ".png", "French brick variant", None
        return
    if motif == "tiles_medium" and material == "coal_block":
        for name in ("tiles-med", "tiles-medium"):
            yield LEGACY + "coal/coal/" + name + ".png", "Coal tile variant", None
        return
    if material.endswith("_planks"):
        yield from _planks(motif, material[:-7])
        return
    if motif == "braid" and material == "coal_block":
        for name in ("coal",) * 7 + ("charcoal", "coalcoke"):
            yield LEGACY + "coal/" + name + "/braid.png", "Weighted coal braid variants (7:1:1)", None
        return
    if motif == "cobble" and material == "dirt":
        for name, role in zip(("cobble", "chunky", "cobble", "horizontal", "bricks"), ALL_ROLES):
            yield LEGACY + "dirt/" + name + ".png", "Trial cobbled dirt " + role, None
        return
    if motif == "cut" and material == "prismarine":
        # The matching cuts sheet is animated. Keep a weighted set of static, cut prismarine variants.
        faces = ("chaotic-medium", "chaotic-small", "bricks-small", "bricks-soft")
        for name in faces * 4:
            yield LEGACY + "prismarine/" + name + ".png", "Trial cut prismarine variants (1:1:1:1)", None
        return
    if motif + "/" + material in ARRAY_REPEATS:
        # ChiselStates installs a 2x2 Athena giant definition for these otherwise five-role CTM states.
        yield LEGACY + material + "/array.png", "Whole array for breaking particles", None
    if motif in GRID and material in MATERIALS:
        face, size = GRID[motif]
        stem = MATERIALS[material] + "/" + face
    elif (motif, material) in SPECIAL_GRID:
        stem, size = SPECIAL_GRID[motif, material]
    else:
        return
    method = "Athena giant" if size == 2 else "Random cube"
    # Chisel 1.12 AlterR varies by position parity (sheet column) then randomly picks the row.
    # Reborn repeats a 2x2 grid, so preserve the checkerboard parity with fixed rows.
    indices = (0, 1, 3, 2) if motif == "zag" else range(size * size)
    for index in indices:
        yield LEGACY + stem + ".png", f"{method} grid {size}x{size}", _region(index, size)


def propose(targets, sources):
    """Return complete sets only. Leave unused original sheet paths out of the alias count."""
    families = defaultdict(dict)
    for path in targets:
        if path.startswith(ROOT):
            match = TILES.fullmatch(path[len(ROOT):])
            if match:
                families[match[1], match[2]][int(match[3])] = path
    for (motif, material), targets_by_index in sorted(families.items()):
        plan = list(_choices(motif, material))
        # Some 2x2 arrays have a fifth, unused file in the JAR. Athena only addresses indices 0-3.
        if motif in ("array", "zag") and len(plan) == 4:
            targets_by_index.pop(4, None)
        if not plan or set(targets_by_index) != set(range(len(plan))):
            continue
        if any(source not in sources for source, _, _ in plan):
            continue
        for index, (source, kind, region) in enumerate(plan):
            qualifier = ""
            if material == "deepslate":
                qualifier = " using indented cobblestone" if motif == "sunken" else " using basalt for deepslate"
            elif material == "nether_brick":
                qualifier = " using magma for nether brick"
            yield targets_by_index[index], source, kind + qualifier, region
