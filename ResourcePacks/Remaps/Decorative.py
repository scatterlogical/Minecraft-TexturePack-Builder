"""Trial decorative palettes. Numbered Xtones styles get distinct designs within their material family."""
import json
import zipfile

from . import Expansion, Tiles, Connected


PALETTES = {
    "azur": "light_blue_concrete", "bitt": "black_concrete", "cray": "light_gray_concrete",
    "fort": "deepslate", "iszm": "diorite", "jelt": "yellow_concrete", "korp": "gray_concrete",
    "kryp": "lime_concrete", "lair": "andesite", "lave": "orange_concrete", "mint": "prismarine",
    "myst": "purple_concrete", "reds": "red_concrete", "reed": "green_concrete", "roen": "granite",
    "sols": "sandstone", "sync": "cyan_concrete", "tank": "cobblestone", "vect": "quartz",
    "vena": "purpur", "zane": "white_concrete", "zech": "brown_concrete", "zest": "red_sandstone",
    "zeta": "stone", "zion": "end_stone", "zkul": "coal_block", "zoea": "blue_concrete",
    "zome": "magenta_concrete", "zone": "redstone_block", "zorg": "pink_concrete", "zyth": "bricks",
}
FINISHES = (
    "panel", "array", "large_tile", "tiles_medium", "tiles_small", "dent", "braid", "weaver",
    "prism", "slant", "zag", "mosaic", "layer", "twist", "circular", "ornate",
)
PLATING = (
    "tyrian black black2 blueplating chaotic dent diagonal elaborate opening plate-raw platetiles "
    "platform routes rust shining softplate"
).split()
WINDOWS = (
    "terrain-glassnoborder terrain-glasslight terrain-glassbubble terrain-glass-ornatesteel "
    "terrain-glass-steelframe terrain-glassshale terrain-glassstone chrono terrain-glass-chinese "
    "terrain-glass-screen terrain-glass-thickgrid terrain-glass-thingrid terrain-glassdungeon "
    "japanese a1-glasswindow-ironfencemodern terrain-glass-ornatesteel-old"
).split()
PILLARS = {
    "curly_@_pillar": ("twisted-side", "braid"), "fine_@_pillar": ("prism", "tiles-medium"),
    "ornate_@_pillar": ("ornate", "panel"), "simple_@_pillar": ("pillar-side", "pillar-top"),
    "@_pillar": ("pillar-side", "pillar-top"), "@_column": ("twisted-side", "braid"),
    "carved_@_pillar": ("panel", "prism"), "fancy_@_pillar": ("braid", "ornate"),
}


def propose(targets, sources):
    root = "assets/xtonesreworked/textures/block/"
    for path in sorted(n for n in targets if n.startswith(root)):
        family, _, stem = path[len(root):-4].partition("/")
        donor = None
        if family == "agon":
            dye = stem.split("_", 3)[-1]
            if dye in Tiles.DYES:
                donor = f"assets/chisel/textures/block/panel/{dye}_concrete.png"
        elif stem.isdecimal() and int(stem) < 16:
            index = int(stem)
            if family in PALETTES:
                donor = f"assets/chisel/textures/block/{FINISHES[index]}/{PALETTES[family]}.png"
                if donor not in sources and family == "mint":
                    face = ("panel", "road", "tiles-large", "tiles-medium", "tiles-small", "dent", "braid",
                            "weaver", "bricks-soft", "french-1", "french-2", "mosaic", "layers", "twisted-side",
                            "circular", "ornate")[index]
                    substitute = {2: "bricks-solid", 5: "cracked", 7: "chaotic-medium", 11: "bricks-small"}
                    donor = Tiles.LEGACY + "prismarine/" + substitute.get(index, face) + ".png"
                if donor not in sources and family in ("zone", "zkul"):
                    face = {7: "solid_bricks", 10: "triple_bricks", 12: "soft_bricks"}.get(index)
                    donor = f"assets/chisel/textures/block/{face}/{PALETTES[family]}.png"
            elif family == "ztyl":
                donor = Tiles.LEGACY + "tyrian/" + PLATING[index] + ".png"
            elif family == "glaxx":
                donor = Tiles.LEGACY + "glass/" + WINDOWS[index] + ".png"
        elif family == "lamp_flat":
            face = {"lamp_down": "smooth_stone", "lamp_side": "iron_block", "lamp_up_off": "redstone_lamp",
                    "lamp_up_on": "redstone_lamp_on"}.get(stem)
            donor = f"assets/minecraft/textures/block/{face}.png"
        elif family == "xtone_tile":
            donor = Tiles.LEGACY + "laboratory/floortile.png"
        if donor in sources:
            yield path, donor, "Xtones replacement palette, substitute styles and hues", "trial"


def pillars(jars, targets, sources, active):
    """Resolve the isolated, capital, shaft and base sprites of each Chipped pillar as a set."""
    for file in jars:
        with zipfile.ZipFile(file) as archive:
            for path in sorted(archive.NameToInfo):
                if not path.startswith("assets/chipped/blockstates/") or not path.endswith(".json"):
                    continue
                override = path.replace("/blockstates/", "/athena/")
                if override in active or override in archive.NameToInfo:
                    continue
                if path in active and not Expansion.matches_member(archive, path, active):
                    continue
                data = json.loads(archive.read(path))
                if data.get("athena:loader") != "athena:pillar":
                    continue
                refs = data.get("ctm_textures", {})
                if set(refs) != {"particle", "self", "top", "center", "bottom"}:
                    continue
                sprite = refs["particle"]
                if not sprite.startswith("chipped:block/") or len(sprite.split("/")) != 3:
                    continue
                _, material, block = sprite.split("/")
                style = PILLARS.get(block.replace(material, "@"))
                if not style or material not in Connected.MATERIALS or not path.endswith("/" + block + ".json"):
                    continue
                self_face, cap = style
                prefix = Tiles.LEGACY + Connected.MATERIALS[material] + "/"
                roles = {"self": self_face, "top": cap, "bottom": cap, "center": "pillar-side"}
                choices = []
                for role, face in roles.items():
                    target = refs[role].replace("chipped:", "assets/chipped/textures/") + ".png"
                    donor = prefix + face + ".png"
                    if f"/block/{material}/ctm/" not in target or target not in targets or donor not in sources:
                        break
                    if target not in archive.NameToInfo or target + ".mcmeta" in archive.NameToInfo:
                        break
                    choices.append((target, donor, "Chipped pillar " + role + " in " + material))
                else:
                    yield from choices

WOOD_STYLES = {
    "cornered_@": "encased_large", "crated_@": "shipping_crate", "enclosed_@": "encased",
    "framed_@": "log_bordered", "natural_@": "smooth", "@_panel": "paneling", "pegged_@": "encased_smooth",
    "whirlwind_@": "braid",
}
WINDOW_STYLES = {
    "fancy_@": ("panel-fancy", "panel"), "ornate_@": ("forestry", "panel-fancy"),
    "raster_@": ("panel", "panel"), "small_@": ("bubble", "bubble"), "tiled_@": ("panel", "forestry"),
}


def _trim(material, style):
    if material.endswith("_planks") and style in WOOD_STYLES:
        wood = material[:-7]
        if wood in Tiles.WOODS:
            base = Tiles.LEGACY + "planks-" + wood.replace("_", "-") + "/"
            return [base + face + ".png" for face in Tiles.PLANK_ROLES[WOOD_STYLES[style]][1:]]
    if material.endswith("_stained_glass") and style in WINDOW_STYLES:
        dye = material.removesuffix("_stained_glass")
        if dye in Tiles.DYES:
            base = Tiles.LEGACY + "glassdyed/" + dye.replace("_", "") + "-"
            pattern, border = WINDOW_STYLES[style]
            return [base + face + ".png" for face in ("transparent", border, border, pattern)]


def trim(jars, targets, sheets, active):
    """Keep colours and grain orders. Substituted edge designs can show seams at inside corners."""
    claimed = {}
    for file in jars:
        with zipfile.ZipFile(file) as archive:
            for path in sorted(archive.NameToInfo):
                if not path.startswith("assets/chipped/blockstates/") or not path.endswith(".json"):
                    continue
                key = path.replace("/blockstates/", "/athena/")
                if key in active or key in archive.NameToInfo:
                    continue
                if path in active and not Expansion.matches_member(archive, path, active):
                    continue
                state = json.loads(archive.read(path))
                refs = state.get("ctm_textures", {})
                if state.get("athena:loader") != "athena:ctm" or set(refs) != {"particle", *Tiles.ROLES}:
                    continue
                parts = refs["particle"].split("/")
                if len(parts) != 3 or parts[0] != "chipped:block" or not path.endswith("/" + parts[2] + ".json"):
                    continue
                _, material, block = parts
                donors = _trim(material, block.replace(material, "@"))
                if not donors or any(n not in sheets for n in donors):
                    continue
                group = []
                for role, donor in zip(Tiles.ROLES, donors):
                    target = refs[role].replace("chipped:", "assets/chipped/textures/") + ".png"
                    if target not in targets or target not in archive.NameToInfo or target in active:
                        break
                    if f"/{material}/ctm/" not in target or target + ".mcmeta" in archive.NameToInfo:
                        break
                    if target in claimed and claimed[target] != donor:
                        break
                    group.append((target, donor, role))
                else:
                    for target, donor, role in group:
                        if target not in claimed:
                            claimed[target] = donor
                            yield target, donor, "Chipped trim trial " + role
