"""Directional masonry, matching trap states, and underground ores and lights."""
import json

from . import ChipModels as geo


SEA = "cataclysm:block/"
TWILIGHT = "twilightforest:block/"
DEEP = "undergarden:block/"


def _panels(base, trim, patterns):
    """Build one full block, preserving the distinct pattern on each of its six local faces."""
    boxes = []
    for direction in geo.ALL:
        panel = geo._inlay(base, trim, patterns.get(direction, []))
        for e in panel["elements"]:
            if direction in e["faces"]:
                boxes.append({"from": e["from"], "to": e["to"], "faces": {direction: e["faces"][direction]}})
    return geo._model(dict(base=base, trim=trim, particle=base), boxes)


def _hanging_sign(namespace, name):
    species = name.removeprefix("item/").removesuffix("_hanging_sign")
    timber = DEEP + species + "_planks" if namespace == "undergarden" else TWILIGHT + "stripped_" + species + "_log"
    parts = [geo._box([1, 2, 7], [15, 10, 9], "sign")]
    for x in (3, 12):
        parts += [geo._box([x, 10, 7], [x + 1, 12, 9], "chain"),
                  geo._box([x - .5, 12, 7.5], [x + 1.5, 14, 8.5], "chain"),
                  geo._box([x, 14, 7], [x + 1, 16, 9], "chain")]
    model = geo._model(dict(sign=timber, chain="polished_deepslate", particle=timber), parts)
    model["display"] = {"gui": {"rotation": [8, -12, 0], "scale": [.95, .95, .95]}}
    return model


def _fungus(name, model):
    kind, stem = name.split("/", 1)
    potted = stem.startswith("potted_")
    stem = stem.removeprefix("potted_")
    styles = {
        "blood_mushroom": (DEEP + "blood_mushroom_cap", DEEP + "blood_mushroom_stem", 4, 5),
        "puff_mushroom": (DEEP + "puff_mushroom_cap", DEEP + "puff_mushroom_stem", 5, 3),
        "indigo_mushroom": (DEEP + "indigo_mushroom_cap", "purple_terracotta", 3, 8),
        "veil_mushroom": ("light_blue_terracotta", "mushroom_stem", 5, 7),
        "ink_mushroom": ("black_concrete", "mushroom_stem", 3, 5),
    }
    if stem not in styles or kind not in ("block", "item"):
        return
    expected = "minecraft:block/flower_pot_cross" if potted else "minecraft:block/cross"
    if kind == "item":
        expected = "minecraft:item/generated"
    if model.get("parent") != expected:
        return
    cap, stalk, width, height = styles[stem]
    slots = dict(cap=cap, stalk=stalk, particle=cap)
    elements = []
    base = 0
    if potted:
        slots.update(soil="dirt", pot="terracotta")
        elements.extend([geo._box([5, 0, 5], [11, 5, 11], "pot"),
                         geo._box([6, 5, 6], [10, 5.25, 10], "soil")])
        base, width, height = 5.25, min(width, 3), min(height, 5)
    top = base + height
    elements.extend([geo._box([7, base, 7], [9, top, 9], "stalk"),
                     geo._box([8 - width, top, 8 - width], [8 + width, top + 2, 8 + width], "cap"),
                     geo._box([9 - width, top + 2, 9 - width], [7 + width, top + 4, 7 + width], "cap")])
    changed = geo._model(slots, elements)
    if kind == "item":
        changed["display"] = {"gui": {"rotation": [18, -25, 0], "translation": [0, 2, 0], "scale": [1, 1, 1]}}
    return changed


def _cataclysm(name, model):
    parent = model.get("parent")
    if name == "item/pointed_icicle" and parent == "minecraft:item/generated":
        return geo._spike("packed_ice", "up", "")
    if name.startswith("block/pointed_icicle_") and parent == SEA + "pointed_icicle":
        direction, _, stage = name.removeprefix("block/pointed_icicle_").partition("_")
        if direction in ("up", "down") and stage in geo.SPIKES:
            return geo._spike("packed_ice", direction, stage)
    pillar = "block/chiseled_azure_seastone_pillar"
    if name.startswith(pillar):
        segment = name[len(pillar):]
        wall = model["textures"].get("wall")
        if segment.startswith("_wall") and wall == SEA + "chiseled_azure_seastone_pillar_mid":
            return dict(model, textures={"wall": SEA + "azure_seastone_pillar"})
        if parent == "minecraft:block/cube_column" and segment in ("", "_top", "_reverse"):
            trim = {"": geo._posts(3, 11, size=2), "_top": geo._bands(0, 4, size=2),
                    "_reverse": geo._bands(10, 14, size=2)}
            return geo._inlay(SEA + "azure_seastone_pillar", SEA + "chiseled_azure_seastone", trim[segment],
                              SEA + "azure_seastone_pillar_top")
    if parent == "minecraft:block/cube_all":
        if name.startswith("block/melting_netherrack_") and name[-1:] in ("0", "1", "2", "3"):
            heat = int(name[-1]) + 1
            return geo._inlay("netherrack", "magma_block", geo._bands(3, 10, size=heat) + geo._posts(6, size=heat))
        traps = {
            "block/end_stone_teleport_trap_bricks": ("end_stone_bricks", "end_stone", "purpur_block", geo._frame(2, 3)),
            "block/obsidian_explosion_trap_bricks": ("obsidian", "blackstone", "magma_block", geo._frame(2, 2)),
            "block/purpur_void_rune_trap_block": ("purpur_block", "purpur_pillar", "obsidian", geo.MOTIFS["sign"]),
        }
        kind, _, state = name.rpartition("_")
        if kind in traps and state in ("on", "off"):
            base, idle, active, cuts = traps[kind]
            return geo._inlay(base, active if state == "on" else idle, cuts)
    if parent != "block/block" or not name.startswith("block/sandstone_"):
        return
    surface = SEA + "polished_sandstone"
    if name == "block/sandstone_falling_trap":
        return _panels(surface, "sandstone", {"up": geo._frame(1, 1)})
    if name in ("block/sandstone_ignite_trap_on", "block/sandstone_ignite_trap_off"):
        grate = [(3, y, 13, y + 1) for y in (4, 7, 10)]
        return _panels(surface, "magma_block" if name.endswith("_on") else "sandstone", dict(up=grate, down=grate))
    if name in ("block/sandstone_poison_dart_trap_on", "block/sandstone_poison_dart_trap_off"):
        band = geo._bands(5, 10)
        return _panels(surface, "lime_terracotta" if name.endswith("_on") else "brown_terracotta",
                       dict(east=band, west=band, north=geo._frame(1, 3) + [(6, 6, 10, 10)]))


def _turn(pattern, turns):
    for _ in range(turns):
        pattern = [(16 - b, x, 16 - a, right) for x, a, right, b in pattern]
    return pattern


def _terrorcotta(model, originals):
    parent = model.get("parent")
    textures = model["textures"]
    if parent == "minecraft:block/cube":
        roles = {face: textures.get(face) for face in geo.ALL}
    elif parent == "minecraft:block/cube_column":
        roles = {face: textures["side" if face in geo.SIDES else "end"] for face in geo.ALL}
    elif parent in (TWILIGHT + "util/cube_column_rotationally_special_x",
                    TWILIGHT + "util/cube_column_rotationally_special_z"):
        path = "assets/twilightforest/models/" + parent.split(":")[1] + ".json"
        elements = originals.get(path, {}).get("elements", [])
        if len(elements) != 1:
            return
        roles = {face: textures.get(spec["texture"][1:]) for face, spec in elements[0]["faces"].items()}
    else:
        return
    corner = [(7, 0, 9, 9), (9, 7, 16, 9)]
    motifs = {"curves_" + suffix: _turn(corner, i) for i, suffix in enumerate("abcd")}
    motifs.update(lines_a=geo._posts(7, size=2), lines_b=geo._bands(7, size=2), arcs_end=geo._frame(2, 2),
                  arcs_side_a=geo._posts(2, 12, size=2), arcs_side_b=geo._bands(2, 12, size=2))
    patterns = {face: motifs.get(value.removeprefix(TWILIGHT + "terrorcotta_"))
                for face, value in roles.items() if isinstance(value, str)}
    if len(patterns) == 6 and all(patterns.values()):
        return _panels("terracotta", "yellow_terracotta", patterns)


def _twilight(name, model, originals):
    textures = model["textures"]
    parent = model.get("parent")
    if name in ("block/slider", "block/slider_horiz") and parent == "block/block":
        slots = dict(side=TWILIGHT + "nagastone_pillar_side", end=TWILIGHT + "nagastone_pillar_end", particle="#side")
        return dict(model, textures=slots)
    if name.startswith("block/terrorcotta_"):
        return _terrorcotta(model, originals)
    if "nagastone" in name and ("etched_" in name or "stairs_" in name):
        # Keep the original cuts, rotations and mossy/weathered ends, including bisected stairs.
        changed = dict(textures)
        for key, value in textures.items():
            if value.startswith(TWILIGHT + "etched_nagastone_"):
                direction = value.removeprefix(TWILIGHT + "etched_nagastone_").split("_")[0]
                if direction in ("up", "down", "left", "right"):
                    changed[key] = TWILIGHT + "nagastone_tip_" + direction
        if changed != textures:
            return dict(model, textures=changed)
    if "nagastone_pillar" in name and parent == "minecraft:block/cube_column":
        finish = "_weathered" if "cracked" in name else "_mossy" if "mossy" in name else ""
        pattern = geo._bands(0, 3, size=2) if name.endswith("_reversed") else geo._bands(11, 14, size=2)
        end = TWILIGHT + ("stone_tiles" + finish if finish else "nagastone_pillar_end")
        return geo._inlay(TWILIGHT + "nagastone_pillar_side", TWILIGHT + "nagastone_bare" + finish, pattern, end)
    if textures.get("side") == TWILIGHT + "nagastone_long_vertical" and parent == "block/cube_column":
        side = TWILIGHT + "nagastone_long_side"
        end = TWILIGHT + "nagastone_cross_section"
        result = geo._model(dict(side=side, end=end, particle=side), [geo._box([0, 0, 0], [16, 16, 16], "side")])
        for face, spec in result["elements"][0]["faces"].items():
            spec["cullface"] = face
            if face in geo.SIDES:
                spec["rotation"] = 90
            else:
                spec["texture"] = "#end"
        return result


def _undergarden(name, model):
    parent = model.get("parent")
    if name.endswith("_mushroom"):
        return _fungus(name, model)
    if name in ("block/denizen_totem", "block/denizen_totem_active") and parent == "minecraft:block/cube_bottom_top":
        trim = "sea_lantern" if name.endswith("_active") else "blackstone"
        return geo._inlay(DEEP + "ancient_root_side", trim, geo.MOTIFS["stern"], DEEP + "ancient_root_end")
    if name in ("block/rogdoric_ancient_root", "block/rogdoric_ancient_root_horizontal"):
        return geo._inlay(DEEP + "ancient_root_side", DEEP + "rogdorium_block", geo._posts(3, 12),
                          DEEP + "ancient_root_end", name.endswith("horizontal"))
    edge = model["textures"].get("edge")
    if name.startswith("block/sediment_glass_pane_") and edge == DEEP + "sediment_glass_pane_top":
        return dict(model, textures=dict(model["textures"], edge="minecraft:block/glass_pane_top"))
    if name == "block/smog_vent" and parent == "block/block":
        grate = [(2, y, 14, y + 2) for y in (3, 7, 11)]
        return _panels(DEEP + "depthrock", "coal_block", dict(up=grate, down=grate))
    if name.startswith("block/cloggrum_lantern_") and not parent:
        parts = []
        for element in model.get("elements", []):
            if "rotation" in element and element["rotation"].get("angle"):
                return
            a, b = element["from"], element["to"]
            if a[1] == 3 and b[1] == 13:
                for start, end, slot in ((3, 4, "frame"), (4, 12, "lit"), (12, 13, "frame")):
                    parts.append(geo._box([a[0], start, a[2]], [b[0], end, b[2]], slot))
            else:
                parts.append(geo._box(a, b, "frame"))
        if parts:
            return geo._model(dict(frame=DEEP + "cloggrum_block", lit="sea_lantern", particle=DEEP + "cloggrum_block"),
                              parts)
    if name in ("block/depthrock_pebble", "block/depthrock_pebbles") and not parent:
        parts = [geo._box(e["from"], e["to"], "rock") for e in model.get("elements", [])]
        if parts:
            return geo._model(dict(rock=DEEP + "depthrock", particle=DEEP + "depthrock"), parts)
    if parent != "minecraft:block/cube_all":
        return
    if name in ("block/depthrock_diamond_ore", "block/shiverstone_diamond_ore", "block/depthrock_gold_ore"):
        stone, metal, _ = name[6:].split("_")
        return geo._inlay(DEEP + stone, metal + "_block", geo.SPOTS["freckled"])
    if name in ("block/veil_mushroom_cap", "block/ink_mushroom_cap"):
        shade = "black_concrete" if "ink_" in name else "light_blue_terracotta"
        return geo._inlay("brown_mushroom_block", shade, geo.SPOTS["spotted"])
    if name in ("block/veil_mushroom_stem", "block/indigo_mushroom_stem"):
        shade = "purple_terracotta" if "indigo_" in name else "light_blue_terracotta"
        return geo._inlay("mushroom_stem", shade, geo._posts(2, 13))
    if name.startswith("block/engorged_blood_mushroom_cap"):
        pattern = {"2": "dotted", "3": "spotted"}.get(name[-1], "freckled")
        return geo._inlay(DEEP + "blood_mushroom_cap", "red_terracotta", geo.SPOTS[pattern])


def generate(originals, covered, protected):
    result = {}
    namespaces = ("assets/cataclysm/", "assets/twilightforest/", "assets/undergarden/")
    for path, model in originals.items():
        if path in protected or not path.startswith(namespaces):
            continue
        if "/models/" not in path or "loader" in model or "overrides" in model:
            continue
        textures = model.get("textures")
        if not isinstance(textures, dict) or not all(isinstance(t, str) for t in textures.values()):
            continue
        ns = path.split("/")[1]
        original = {geo._png(s) for s in textures.values() if s.startswith(ns + ":")}
        if not original - covered - protected:
            continue
        name = path.split("/models/")[1][:-5]
        if (name.startswith("item/") and name.endswith("_hanging_sign") and ns in ("twilightforest", "undergarden")
                and model.get("parent") == "minecraft:item/generated" and set(textures) == {"layer0"}):
            replacement = _hanging_sign(ns, name)
        elif ns == "cataclysm":
            replacement = _cataclysm(name, model)
        elif ns == "twilightforest":
            replacement = _twilight(name, model, originals)
        else:
            replacement = _undergarden(name, model)
        if not replacement:
            continue
        if "render_type" in model:
            replacement["render_type"] = model["render_type"]
        targets = [s for s in replacement["textures"].values() if not s.startswith("#")]
        if targets and all(":" in s and geo._png(s) in covered for s in targets):
            result[path] = json.dumps(replacement, sort_keys=True, separators=(",", ":")).encode("ascii")
    return result
