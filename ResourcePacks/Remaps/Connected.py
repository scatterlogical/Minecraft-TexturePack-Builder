"""Reuse complete Chisel sheet layouts on compatible Chipped cubes."""
import json
import zipfile

from . import ChiselStates, Expansion, General, Tiles


# Families without matching stone sheets use a related material or a coloured masonry substitute.
MATERIALS = {
    **Tiles.MATERIALS, "basalt": "basalt", "blackstone": "basalt", "blue_ice": "ice",
    "packed_ice": "ice", "borderless_bricks": "bricks", "calcite": "marble", "clay": "hardenedclay",
    "dark_prismarine": "prismarine", "dripstone_block": "hardenedclay", "gilded_blackstone": "basalt",
    "lodestone": "andesite", "magma_block": "magma", "mossy_cobblestone": "cobblestone",
    "mossy_stone_bricks": "stone", "netherrack": "concrete_red", "nether_bricks": "concrete_brown",
    "red_nether_bricks": "concrete_red", "obsidian": "concrete_black", "crying_obsidian": "concrete_purple",
    "purpur_block": "purpur", "quartz_block": "quartz", "smooth_stone": "stone", "snow_block": "concrete_white",
    "tuff": "andesite", "terracotta": "hardenedclay", "mud": "concrete_brown", "mud_bricks": "hardenedclay",
    "packed_mud": "hardenedclay", "amethyst_block": "concrete_purple", "lapis_block": "concrete_blue",
    "dirt": "concrete_brown", "ancient_debris": "concrete_brown", "raw_copper_block": "concrete_orange",
    "raw_iron_block": "concrete_lightgray", "raw_gold_block": "concrete_yellow",
    **{dye + "_terracotta": "concrete_" + dye.replace("_", "") for dye in Tiles.DYES},
}
# Avoid using the same connected pattern twice within one material family.
PATTERNS = {
    "bordered_@": "tiles-large", "brick_bordered_@": "bricks-encased", "overlapping_@_tiles": "mosaic",
    "cut_@_column": "dent", "smooth_@_column": "weaver", "tiled_@_column": "circular",
    "grill_@": "dent", "pegged_@": "circular", "striped_@": "weaver", "wired_@": "mosaic",
    "@_panel": "bricks-encased", "smooth_@": "tiles-large",
    "curled_@": "circular", "hexagonical_@": "mosaic", "small_@_tiles": "tiles-large",
}
GIANT = {
    "massive_@_bricks": "array", "massive_@_@": "array", "diamond_@_bricks": "slanted",
    "large_@_sigil": "jellybean", "loreful_@": "zag", "circular_@": "jellybean", "inscribed_@": "array",
    "starry_@": "zag",
}
GLASS = {
    "clear_leaded_glass": "light", "ornate_leaded_glass": "ornatesteel", "raster_leaded_glass": "steelframe",
    "small_diamond_leaded_glass": "bubble", "oak_bordered_glass": "shale", "square_oak_glass": "stone",
    "oak_ornate_bared_glass": "chrono",
}


def _sheet(material, block, giant):
    shape = block.replace(material, "@")
    if material == "glass" and block in GLASS:
        stem = "glass/" + Tiles.GLASS[GLASS[block]]
    elif material.endswith("_wool") and shape in ("cornered_@", "harsh_quilted_@"):
        style = "llama" if shape == "cornered_@" else "legacy"
        stem = "wool/" + style + "/" + material[:-5].replace("_", "")
    elif material in MATERIALS and shape in (GIANT if giant else PATTERNS):
        stem = MATERIALS[material] + "/" + (GIANT if giant else PATTERNS)[shape]
    else:
        return
    return Tiles.LEGACY + stem + (".png" if giant else "-ctm.png")


def _blocks(jars, active):
    for file in jars:
        with zipfile.ZipFile(file) as archive:
            members = archive.NameToInfo
            for name in sorted(members):
                if not name.startswith("assets/chipped/blockstates/") or not name.endswith(".json"):
                    continue
                override = name.replace("/blockstates/", "/athena/")
                if override in active or override in members:
                    continue
                if name in active and not Expansion.matches_member(archive, name, active):
                    continue
                data = json.loads(archive.read(name))
                kind = data.get("athena:loader")
                if kind not in ("athena:ctm", "athena:giant"):
                    continue
                giant = kind == "athena:giant"
                if giant and (data.get("width"), data.get("height")) != (2, 2):
                    continue
                refs = data.get("ctm_textures", {})
                roles = ("1", "2", "3", "4") if giant else Tiles.ROLES
                if set(refs) != {"particle", *roles}:
                    continue
                block = name.rsplit("/", 1)[1][:-5]
                particle = refs["particle"]
                if not particle.startswith("chipped:block/") or not particle.endswith("/" + block):
                    continue
                material = particle.split("/")[1]
                sheet = _sheet(material, block, giant)
                if not sheet or data.get("variants") != {"": {"model": "chipped:block/" + block}}:
                    continue
                model = name.replace("blockstates/", "models/block/")
                if model not in members or model in active and not Expansion.matches_member(archive, model, active):
                    continue
                if json.loads(archive.read(model)) != {"parent": "minecraft:block/cube_all",
                                                       "textures": {"all": particle}}:
                    continue
                if not all(refs[role].startswith(f"chipped:block/{material}/ctm/") for role in roles):
                    continue
                paths = [f"assets/chipped/textures/{refs[role][8:]}.png" for role in roles]
                if any(p not in members or p in active or p + ".mcmeta" in members for p in paths):
                    continue
                indices = (0, 1, 3, 2) if sheet.endswith("/zag.png") else range(4)
                yield override, data, sheet, list(zip(roles, paths, indices))


def tiles(jars, outstanding, sheets, active):
    registered, slots = {}, {}
    for path, sheet, rule, region in ChiselStates.tiles(jars, outstanding, sheets, active):
        if region and region["divisor_x"] == 2:
            registered[sheet, region["x"] + 2 * region["y"]] = path
        yield path, sheet, rule, region
    for override, data, sheet, roles in _blocks(jars, active):
        if sheet not in sheets or any(path not in outstanding for _, path, _ in roles):
            continue
        # Chipped sometimes shares its empty tile. A different motif needs an existing sprite of its own.
        if any(path in slots and slots[path] != (sheet, i) and (sheet, i) not in registered for _, path, i in roles):
            continue
        for role, path, index in roles:
            if path not in slots:
                slots[path] = (sheet, index)
                registered.setdefault((sheet, index), path)
                yield path, sheet, "Chipped " + data["athena:loader"] + " " + role, Tiles._region(index, 2)


def restore(jars, active, covered, records):
    states, connected = ChiselStates.restore(jars, active, covered)
    indexed, references, overrides = {}, {}, {}
    for row in records:
        region = row.get("region")
        if region and region["divisor_x"] == 2:
            key = row["original_member"], region["x"] + 2 * region["y"]
            indexed.setdefault(key, row["target"])
            references[row["target"]] = key
    for path, data, sheet, roles in _blocks(jars, active):
        if not all(p in references and (sheet, i) in indexed for _, p, i in roles):
            continue
        changed = False
        for role, target, index in roles:
            if references[target] != (sheet, index):
                data["ctm_textures"][role] = General.sprite_name(indexed[sheet, index])
                changed = True
        if changed:
            overrides[path] = json.dumps(data, sort_keys=True).encode("ascii")
        connected.add(path)
    trim = {row["target"] for row in records if row["tier"] == "max-trim"}
    if trim:
        for file in jars:
            with zipfile.ZipFile(file) as archive:
                for name in archive.NameToInfo:
                    if not name.startswith("assets/chipped/blockstates/") or not name.endswith(".json"):
                        continue
                    state = json.loads(archive.read(name))
                    refs = state.get("ctm_textures", {})
                    if state.get("athena:loader") != "athena:ctm" or set(refs) != {"particle", *Tiles.ROLES}:
                        continue
                    prefix = "assets/chipped/textures/"
                    if all(refs[r].replace("chipped:", prefix) + ".png" in trim for r in Tiles.ROLES):
                        connected.add(name.replace("/blockstates/", "/athena/"))
    return states, connected, overrides
