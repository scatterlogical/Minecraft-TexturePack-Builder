"""Material-specific redirects for Rechiseled and pane edges for Connected Glass.

Fusion's sheet metadata is shared by ordinary and connecting blocks. Leave the sheet alone.
Only an explicit flat_models argument enables substitutions for connecting Rechiseled shapes.
"""

import json

from . import PlainModels


WOOD = {
    "beams": "vertically_railed_@", "brick_pattern": "boxed_@", "brick_paving": "brick_bond_@",
    "bricks": "hewn_@", "crate": "crated_@", "diagonal_stripes": "slanted_@", "diagonal_tiles": "diagonal_@",
    "dotted": "pegged_@", "flooring": "smooth_@", "large_tiles": "natural_@", "mosaic": "@_mosaic",
    "pattern": "framed_@", "rotated_bricks": "herringbone_@", "small_bricks": "bricky_@",
    "small_tiles": "tiled_@", "squares": "enclosed_@", "tiles": "@_panel", "wavy": "whirlwind_@",
    "woven": "basket_woven_@",
}
STONE = {
    "beams": "vertical_cut_@", "large_tiles": "flat_@_tiles", "tiles": "tiled_@", "small_tiles": "@_mini_tiles",
    "diagonal_tiles": "overlapping_@_tiles", "slanted_tiles": "checkered_@_tiles", "fabric": "stacked_@_bricks",
    "woven": "spiraled_@", "brick_pattern": "brick_bordered_@", "brick_paving": "layed_@_bricks",
    "large_bricks": "massive_@_bricks", "rotated_bricks": "vertical_disordered_@_bricks",
    "diagonal_bricks": "offset_@_bricks", "chiseled_squares": "tiled_bordered_@", "rocky": "cobbled_@",
    "worn_stripes": "tiny_layered_@_slabs", "stripes": "tiny_layered_@_bricks", "scales": "@_scales",
    "dented": "loded_@", "inverted_dented": "thick_inlayed_@", "squares": "checkered_@_tiles",
    "chiseled_border": "brick_bordered_@", "polished": "polished_@", "bordered_polished": "bordered_@",
    "patterned": "engraved_@", "chiseled_creeper": "creeper_@_carving", "organic_pattern": "prismal_@_remnants",
    "cut": "cut_blank_@", "edged": "bordered_@", "jewel": "inlayed_@", "shiny": "polished_@",
    "smooth": "sanded_@", "dark": "blank_@_carving", "cracked": "cracked_flat_@_tiles", "carved": "carved_@",
    "compacted": "stacked_@_bricks", "ovals": "smooth_ringed_@", "blobs": "cobbled_@", "clumps": "rough_@",
    "smooth_clumps": "rounded_@_bricks", "soil": "trodden_@", "compressed": "stacked_@_bricks",
    "chiseled_clovers": "runic_carved_@", "crushed": "eroded_@", "glossy": "polished_@",
    "inverted_tiles": "checkered_@_tiles", "mosaic": "tiled_@", "swirling": "spiraled_@",
}
METAL = {
    "beams": "layered_@", "bricks": "stacked_@", "decorated": "engraved_@", "diagonal_tiles": "plated_@",
    "indented": "pressed_@", "meteoric": "chipped_@", "small_tiles": "@_panels", "smooth": "polished_@",
    "lines": "shuttered_@", "striped": "layered_@", "jewel_block": "engraved_@", "processed": "sheet_@",
    "bordered_crosses": "reinforced_@", "clovers": "engraved_@", "crystal": "embossed_@", "waxed": "polished_@",
    "pipes": "shuttered_@", "pulverized": "chipped_@",
}
SPECIAL = {
    "bone_block_bordered": "chipped:block/bone_block/reinforced_bone_block",
    "bone_block_cracked": "chipped:block/bone_block/cracked_bone_block",
    "bone_block_decorated": "chipped:block/bone_block/inscribed_bone_block",
    "bone_block_decorated_bordered": "chipped:block/bone_block/reinforced_bone_block_top",
    "bone_block_inverted_tiles": "chipped:block/bone_block/tiled_bone_block_top",
    "bone_block_patterned": "chipped:block/bone_block/tiled_bone_block",
    "bone_block_smooth": "minecraft:block/bone_block_top",
    "bone_block_rib": "minecraft:block/bone_block_side",
    "bone_block_bundled": "chipped:block/bone_block/double_roped_bone_block_top",
    "basalt_chiseled_piglin": "minecraft:block/chiseled_polished_blackstone",
    "copper_block_smooth": "minecraft:block/copper_block",
    "copper_block_lines": "chipped:block/raw_copper_block/vertical_cut_raw_copper_block",
    "copper_block_shafts": "chipped:block/raw_copper_block/stacked_raw_copper_block_bricks",
    "copper_block_bars": "chipped:block/raw_copper_block/tiny_layered_raw_copper_block_bricks",
    "copper_block_gears": "chipped:block/raw_copper_block/spiraled_raw_copper_block",
    "glowstone_smooth": "minecraft:block/glowstone",
    "glowstone_rotated_bricks": "chisel:block/french/glowstone",
    "andesite_polished": "minecraft:block/polished_andesite",
    "diorite_polished": "minecraft:block/polished_diorite",
    "granite_polished": "minecraft:block/polished_granite",
    "stone_chiseled_bricks": "minecraft:block/chiseled_stone_bricks",
    "stone_smooth": "minecraft:block/smooth_stone",
    "bone_block_connecting_end": "minecraft:block/bone_block_top",
    "bone_block_connecting_side": "minecraft:block/bone_block_side",
    "diamond_block_connecting": "minecraft:block/diamond_block",
    "iron_block_connecting": "minecraft:block/iron_block",
    "quartz_block_connecting": "minecraft:block/quartz_block_side",
    "lapis_block_connecting": "minecraft:block/lapis_block",
    "bamboo_planks_dotted": "chipped:block/bamboo_planks/tied_bamboo_planks",
    "mangrove_planks_wavy": "chipped:block/mangrove_planks/fine_vertical_mangrove_planks",
    "amethyst_block_smooth": "minecraft:block/amethyst_block",
    "coal_block_carved": "chisel:block/twist/coal_block",
    "coal_block_ovals": "chisel:block/jellybean/coal_block",
    "diamond_block_diagonal_tiles": "chipped:block/diamond_block/pressed_diamond_block",
    "diamond_block_jewel_block": "chisel:block/gem/diamond_block",
    "dirt_clumps": "minecraft:block/coarse_dirt",
    "emerald_block_crystal": "chisel:block/prism/emerald_block",
    "iron_block_pipes": "chisel:block/smallingot/iron_block",
    "lapis_block_inverted_tiles": "chipped:block/lapis_block/inlayed_lapis_block",
    "obsidian_dark": "minecraft:block/obsidian",
    "prismarine_bricks_beams": "chipped:block/prismarine/fine_prismarine_pillar",
    "purpur_fabric": "chipped:block/purpur_block/curly_purpur_block_pillar",
    "purpur_diagonal_tiles": "chipped:block/purpur_block/offset_purpur_block_bricks",
    "purpur_slanted_tiles": "chipped:block/purpur_block/engraved_purpur_block",
    "red_nether_bricks_chiseled_squares": "chipped:block/red_nether_bricks/carved_red_nether_bricks",
    "red_nether_bricks_tiles": "chipped:block/red_nether_bricks/flat_red_nether_bricks_tiles",
    "stone_smooth_large_tiles": "chipped:block/smooth_stone/massive_smooth_stone_bricks",
    "stone_smooth_rotated_bricks": "chipped:block/smooth_stone/vertical_disordered_smooth_stone_bricks",
}
MATERIALS = (
    "amethyst_block", "basalt", "blackstone", "blue_ice", "coal_block", "cobbled_deepslate", "cobblestone",
    "dark_prismarine", "dirt", "end_stone", "lapis_block", "mossy_cobblestone", "obsidian", "prismarine_bricks",
    "purpur", "quartz_block", "red_nether_bricks", "redstone_block",
)
NAMES = {
    "cobbled_deepslate": "deepslate", "prismarine_bricks": "prismarine", "purpur": "purpur_block",
    "copper_block": "raw_copper_block",
}
METALS = ("diamond_block", "emerald_block", "gold_block", "iron_block", "netherite_block")
CONNECTING = {
    "_connecting": "minecraft:block/cube",
    "_slab_connecting_double": "minecraft:block/cube",
    "_slab_connecting_bottom": "minecraft:block/slab",
    "_slab_connecting_top": "minecraft:block/slab_top",
    "_stairs_connecting_bottom": "minecraft:block/stairs",
    "_stairs_connecting_inner_bottom": "minecraft:block/inner_stairs",
    "_stairs_connecting_outer_bottom": "minecraft:block/outer_stairs",
    "_stairs_connecting_top": "rechiseled:block/stairs_top",
    "_stairs_connecting_inner_top": "rechiseled:block/inner_stairs_top",
    "_stairs_connecting_outer_top": "rechiseled:block/outer_stairs_top",
}
WINDOW_GLASS = {
    "bars": "create:block/palettes/vertical_framed_glass",
    "covered": "create:block/palettes/horizontal_framed_glass",
    "diagonal": "chipped:block/glass/oak_diamond_bordered_glass",
    "large": "chipped:block/glass/clear_leaded_glass",
    "panes": "create:block/palettes/framed_glass",
    "rounded": "chipped:block/glass/circle_oak_glass",
    "slim": "chipped:block/glass/small_diamond_leaded_glass",
    "swirling": "chipped:block/glass/ornate_leaded_glass",
    "tiles": "create:block/palettes/tiled_glass",
}
COLORS = (
    "black", "blue", "brown", "cyan", "gray", "green", "light_blue", "light_gray", "lime", "magenta", "orange",
    "pink", "purple", "red", "white", "yellow",
)


def _path(sprite):
    return "assets/" + sprite.replace(":", "/textures/") + ".png"


def _encode(model):
    return json.dumps(model, sort_keys=True, separators=(",", ":")).encode("ascii")


def _donors():
    for material in MATERIALS + METALS:
        base = NAMES.get(material, material)
        for pattern, style in (METAL if material in METALS else STONE).items():
            yield material + "_" + pattern, f"chipped:block/{base}/" + style.replace("@", base)
    for wood in ("acacia", "bamboo", "birch", "cherry", "crimson", "dark_oak", "jungle", "mangrove", "oak",
                 "spruce", "warped"):
        base = wood + "_planks"
        for pattern, style in WOOD.items():
            yield base + "_" + pattern, f"chipped:block/{base}/" + style.replace("@", base)
    yield from SPECIAL.items()


def _window(model, source, glass):
    # One cap pair plus four strips and a patterned pane per side. Adjacent faces share coordinates
    # but never overlap. Use the existing wood end grain for the frame and keep the same axis and cull faces.
    expected = {slot: source + ("_end" if slot in ("up", "down") else "_side") for slot in PlainModels.CUBE}
    if model["textures"] != expected:
        return
    elements = [{"from": [0, 0, 0], "to": [16, 16, 16],
                 "faces": {side: {"texture": "#frame", "cullface": side} for side in ("up", "down")}}]
    border = 1 if source.endswith("_slim") else 2
    high = 16 - border
    panels = [
        (0, 0, 16, border, "#frame"), (0, high, 16, 16, "#frame"),
        (0, border, border, high, "#frame"), (high, border, 16, high, "#frame"),
        (border, border, high, high, "#glass"),
    ]
    for left, low, right, top, texture in panels:
        for x_axis, faces in ((True, ("north", "south")), (False, ("east", "west"))):
            lower = [left, low, 0] if x_axis else [0, low, left]
            upper = [right, top, 16] if x_axis else [16, top, right]
            uv = [0, 0, 16, 16] if texture == "#glass" else [left, 16 - top, right, 16 - low]
            elements.append({"from": lower, "to": upper, "faces": {
                side: {"texture": texture, "cullface": side, "uv": uv} for side in faces}})
    return {"parent": "minecraft:block/block", "elements": elements,
            "textures": {"frame": source + "_end", "glass": glass, "particle": "#frame"}}


def _edges(originals, covered, protected, output):
    # PureBDcraft uses the coloured glass itself for stained pane edges. Change only the narrow edge slot.
    # The Fusion pane sprite and all directional predicates are left intact.
    edges = {}
    for family in ("borderless_glass", "clear_glass", "scratched_glass"):
        base = f"connectedglass:{family}/{family}"
        edges[base + "_edge"] = "minecraft:block/glass_pane_top"
        for color in COLORS:
            edges[f"{base}_{color}_edge"] = f"minecraft:block/{color}_stained_glass"
    for path, model in originals.items():
        if not path.startswith("assets/connectedglass/models/") or path in protected:
            continue
        textures = model.get("textures", {})
        edge = textures.get("edge")
        if not isinstance(edge, str) or edge not in edges or _path(edge) in protected or _path(edge) in covered:
            continue
        if model.get("parent") == "connectedglass:pane_item_template":
            pane = textures.get("all")
        elif model.get("loader") == "fusion:model" and model.get("type") == "fusion:connecting":
            pane = textures.get("pane")
        else:
            continue
        if pane == edge[:-5] and _path(edges[edge]) in covered:
            output[path] = _encode({**model, "textures": {**textures, "edge": edges[edge]}})


def _material_map(covered):
    donors = {f"rechiseled:block/{name}": donor for name, donor in _donors()}
    for stone in MATERIALS + METALS + ("copper_block",):
        base = NAMES.get(stone, stone)
        prefix = f"chipped:block/{base}/"
        if stone in METALS:
            side, end = "shuttered_" + base, base + "_panels"
        else:
            side, end = base + "_pillar", base + "_pillar_top"
        donors[f"rechiseled:block/{stone}_pillar_side"] = prefix + side
        donors[f"rechiseled:block/{stone}_pillar_end"] = prefix + end
    donors.update({
        "rechiseled:block/bone_block_pillar_side": "minecraft:block/bone_block_side",
        "rechiseled:block/bone_block_pillar_end": "minecraft:block/bone_block_top",
        "rechiseled:block/stone_slated_end": "minecraft:block/smooth_stone",
        "rechiseled:block/stone_slated_side": "minecraft:block/smooth_stone_slab_side",
        "rechiseledcreate:block/rose_quartz_tiles": "create:block/palettes/rose_quartz_tiles",
        "rechiseledcreate:block/rose_quartz_chiseled": "create:block/palettes/rose_quartz_top",
        "rechiseledcreate:block/rose_quartz_crushed": "biomesoplenty:block/rose_quartz_block",
    })
    for stone in ("andesite", "asurine", "calcite", "crimsite", "deepslate", "diorite", "dripstone", "granite",
                  "limestone", "ochrum", "scorchia", "scoria", "tuff", "veridium"):
        for cut in ("small_brick", "polished"):
            stem = f"{stone}_cut_{cut}"
            donors["rechiseledcreate:block/" + stem] = f"create:block/palettes/stone_types/{cut}/{stem}"
    donors["rechiseled:block/iron_block_sheets"] = "chipped:block/iron_block/sheet_iron_block"
    donors["rechiseledcreate:block/rose_quartz_bricks"] = "create:block/palettes/small_rose_quartz_tiles"
    return {source: donor for source, donor in donors.items() if _path(donor) in covered}


def _ordinary_donors(originals, flat_models, covered, donors):
    # Match an existing PlainModels assignment across cubes, slabs and stairs, even if a given shape is absent.
    for path, data in flat_models.items():
        if path not in originals or not path.startswith(("assets/rechiseled/models/",
                                                          "assets/rechiseledcreate/models/")):
            continue
        old = set(originals[path].get("textures", {}).values())
        new = set(json.loads(data)["textures"].values())
        if len(old) == len(new) == 1 and _path(next(iter(new))) in covered:
            donors[old.pop()] = new.pop()


# Use rectangular strips for the eyes, nose and teeth or the stepped taper. Keep the horizontal cut faces
# on the base material. Clip at stair and slab boundaries so neighboring pieces never have coplanar overlays.
INLAYS = {
    "bone_block_skull": ("bone_block_side", "blackstone"),
    "obsidian_chiseled_skeleton": ("obsidian", "bone_block_top"),
    "blue_ice_cone": ("blue_ice", "packed_ice"),
    "copper_block_cone": ("copper_block", "exposed_copper"),
}
SKULL = (
    (0, 2, ()), (2, 5, (4, 6, 7, 9, 10, 12)), (5, 6, ()), (6, 8, (7, 9)),
    (8, 12, (2, 6, 10, 14)), (12, 16, ()),
)
CONE = (
    (0, 2, ()), (2, 4, (2, 14)), (4, 7, (3, 13)), (7, 10, (5, 11)), (10, 13, (6, 10)),
    (13, 15, (7, 9)), (15, 16, ()),
)
BOTTOM = ((0, 0, 0), (16, 8, 16), ("north", "south", "east", "west", "up", "down"))
STEP = ((8, 8, 0), (16, 16, 16), ("north", "south", "east", "west", "up"))
VOLUMES = {
    "cube": [((0, 0, 0), (16, 16, 16), BOTTOM[2])],
    "slab": [BOTTOM],
    "slab_top": [((0, 8, 0), (16, 16, 16), BOTTOM[2])],
    "stairs": [BOTTOM, STEP],
    "inner_stairs": [BOTTOM, STEP, ((0, 8, 8), (8, 16, 16), ("north", "south", "west", "up"))],
    "outer_stairs": [BOTTOM, ((8, 8, 8), (16, 16, 16), STEP[2])],
}
AXES = (("west", "east"), ("down", "up"), ("north", "south"))


def _inlay(shape, stem, covered):
    base, detail = ("minecraft:block/" + name for name in INLAYS[stem])
    if _path(base) not in covered or _path(detail) not in covered:
        return
    bands = CONE if stem.endswith("_cone") else SKULL
    elements = []
    for lower, upper, directions in VOLUMES[shape]:
        def faces(axis, sprite):
            result = {}
            for side, coordinate, edge in zip(AXES[axis], (lower[axis], upper[axis]), (0, 16)):
                if side in directions:
                    result[side] = {"texture": sprite}
                    if coordinate == edge:
                        result[side]["cullface"] = side
            return result

        elements.append({"from": lower, "to": upper, "faces": faces(1, "#material")})
        for bottom, top, breaks in bands:
            low, high = max(lower[1], bottom), min(upper[1], top)
            if high <= low:
                continue
            for index, (left, right) in enumerate(zip((0, *breaks), (*breaks, 16))):
                for horizontal in (0, 2):
                    start, end = list(lower), list(upper)
                    start[1], end[1] = low, high
                    start[horizontal] = max(lower[horizontal], left)
                    end[horizontal] = min(upper[horizontal], right)
                    if end[horizontal] > start[horizontal]:
                        sides = faces(2 - horizontal, "#detail" if index % 2 else "#material")
                        elements.append({"from": start, "to": end, "faces": sides})
    return {"parent": "minecraft:block/block", "elements": elements,
            "textures": {"material": base, "detail": detail, "particle": "#material"}}


def _redirect(model, source, covered, protected, donors):
    slots = model.get("textures", {})
    if set(slots) not in (PlainModels.CUBE, PlainModels.PART, PlainModels.CUBE | {"side"}):
        return
    if not all(isinstance(tex, str) for tex in slots.values()):
        return
    refs = set(slots.values()) - {"#side"}
    if not refs or refs not in ({source}, {source + "_side", source + "_end"}):
        return
    missing = {ref for ref in refs if _path(ref) not in covered}
    if not missing or any(_path(ref) in protected for ref in missing):
        return
    if source.startswith("rechiseledcreate:block/") and "_window_" in source:
        glass = WINDOW_GLASS.get(source.split("_window_")[-1])
        if glass and _path(glass) in covered and missing == {source + "_side"}:
            return _window(model, source, glass)
        return
    stem = source.rsplit("/", 1)[-1]
    shape = model["parent"].split("/")[-1]
    if stem in INLAYS and shape in VOLUMES and "loader" not in model and missing == {source}:
        return _inlay(shape, stem, covered)
    if not missing.issubset(donors):
        return
    mapped = {slot: donors[value] if value in missing else value for slot, value in slots.items()}
    if source in {"rechiseled:block/bone_block_cracked", "rechiseled:block/bone_block_bundled",
                  "rechiseled:block/bone_block_inverted_tiles", "rechiseled:block/bone_block_decorated_bordered"}:
        # These donor families share some artwork. Use the corresponding top or cross-section as a cap.
        caps = {
            "bone_block_cracked": "chipped:block/bone_block/inscribed_bone_block_top",
            "bone_block_bundled": "minecraft:block/bone_block_side",
            "bone_block_inverted_tiles": "chipped:block/bone_block/reinforced_bone_block_top",
            "bone_block_decorated_bordered": "chipped:block/bone_block/inscribed_bone_block_top",
        }
        cap = caps[source.split("/")[-1]]
        if _path(cap) in covered:
            for slot in ("top", "bottom", "up", "down"):
                if slot in mapped:
                    mapped[slot] = cap
    return {"parent": model["parent"], "textures": mapped}


def generate(originals, covered, protected, flat_models=None):
    """Keep Fusion joins unless passed the existing ordinary model overrides for explicit flat mode."""
    output = {}
    _edges(originals, covered, protected, output)
    donors = _material_map(covered)
    if flat_models is not None:
        _ordinary_donors(originals, flat_models, covered, donors)
    for path, model in originals.items():
        if path in protected or not path.startswith(("assets/rechiseled/models/block/",
                                                     "assets/rechiseledcreate/models/block/")):
            continue
        if not path.endswith(".json"):
            continue
        stem = path.rsplit("/", 1)[-1][:-5]
        connecting = model.get("loader") == "fusion:model"
        if connecting:
            if flat_models is None or model.get("type") != "fusion:connecting":
                continue
            if set(model) != {"parent", "type", "textures", "loader", "connections"}:
                continue
            shapes = CONNECTING
        elif set(model) == {"parent", "textures"}:
            shapes = {key: "minecraft:block/" + parent for key, parent in PlainModels.SHAPES.items()}
        else:
            continue
        suffix = next((key for key in sorted(shapes, key=len, reverse=True) if stem.endswith(key)), None)
        if suffix is None or model["parent"] != shapes[suffix]:
            continue
        source = path.split("/")[1] + ":block/" + stem.removesuffix(suffix)
        replacement = _redirect(model, source, covered, protected, donors)
        if replacement:
            output[path] = _encode(replacement)
    if flat_models is not None:
        # Rotated pillars and windows have a second connection-only child. Convert together with its parent.
        for path in list(output):
            if not path.endswith("_connecting.json"):
                continue
            rotated = path[:-5] + "_horizontal.json"
            if rotated not in originals:
                continue
            target = path.split("/")[1] + ":block/" + path.rsplit("/", 1)[-1][:-5]
            child = originals[rotated]
            if (rotated in protected or set(child) != {"parent", "type", "loader", "connections"}
                    or child.get("parent") != target or child.get("loader") != "fusion:model"
                    or child.get("type") != "fusion:connecting"):
                del output[path]
            else:
                output[rotated] = _encode({"parent": target})
    return output
