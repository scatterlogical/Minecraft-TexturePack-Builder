"""Match corresponding Athena tile roles instead of disabling the loader on panes and pillars."""
import json
from . import ModelAudit


GLASS = {
    "oak_bared_glass": "steelframe", "oak_diamond_bordered_glass": "shale",
    "oak_horizontal_lined_glass": "light", "oak_large_diamond_glass": "stone",
    "oak_line_bared_glass": "ornatesteel", "oak_woven_glass": "chrono",
}
STONE = {"blue_ice", "packed_ice", "ice", "dark_prismarine", "prismarine"}


def _pillar(particle, material, stem):
    root = f"chipped:block/{material}/"
    if stem.startswith("arched_") and stem.endswith("_pillar"):
        if material.endswith("_stained_glass"):
            cap = root + "ornate_" + material
            center = root + "vertical_stiped_" + material
        elif material == "glass":
            cap = root + "ornate_leaded_glass"
            center = root + "oak_line_bared_glass"
        else:
            return
    elif material.endswith("_concrete") and stem == material + "_pillar":
        center = "chisel:block/pillar/" + material
        cap = "chisel:block/pillar/" + material + "_top"
    elif material in STONE and stem.endswith(material + "_pillar"):
        if material.endswith("prismarine") and stem != f"fine_{material}_pillar":
            return
        if not stem.startswith(("curly_", "simple_", "ornate_", "fine_")):
            return
        center = particle
        cap = root + material + "_pillar_top"
    else:
        return
    return dict(particle=particle, self=particle, center=center, top=cap, bottom=cap)


def _connected(originals, particle, material, stem):
    if stem == "crafted_" + material and material.endswith("_wool"):
        group = "legacy/" + material
    elif material == "glass" and stem in GLASS:
        group = GLASS[stem] + "/glass"
    elif stem == "granite_prismarine":
        group = "mosaic/prismarine"
    elif stem == "bricked_mangrove_planks":
        group = "crude_horizontal/acacia_planks"
    else:
        return
    source = originals.get(f"assets/chisel/blockstates/{group}.json", {})
    if source.get("athena:loader") != "athena:ctm":
        return
    roles = source.get("ctm_textures")
    if isinstance(roles, dict):
        if stem in ("granite_prismarine", "bricked_mangrove_planks"):
            return roles
        return dict(roles, particle=particle)


def generate(originals, covered, protected):
    output = {}
    for name, state in originals.items():
        if not name.startswith("assets/chipped/blockstates/") or name in protected:
            continue
        key = name.replace("/blockstates/", "/athena/")
        if key in originals or key in protected:
            continue
        loader = state.get("athena:loader")
        slots = state.get("ctm_textures")
        if not isinstance(slots, dict) or not all(isinstance(value, str) for value in slots.values()):
            continue
        particle = slots.get("particle", "")
        if not particle.startswith("chipped:block/") or particle.count("/") != 2:
            continue
        _, material, stem = particle.split("/")
        pngs = {ModelAudit.resource(value) for value in slots.values()}
        if pngs <= covered or pngs & protected:
            continue
        if loader in ("athena:pillar", "athena:pane_pillar", "athena:limited_pillar"):
            if any(ModelAudit.resource(slots.get(role)) in covered for role in ("self", "top", "bottom")):
                continue
            donors = _pillar(particle, material, stem)
        elif loader in ("athena:ctm", "athena:pane_ctm", "athena:carpet_ctm"):
            donors = _connected(originals, particle, material, stem)
        else:
            continue
        if not donors or donors.keys() != slots.keys():
            continue
        if not all(ModelAudit.resource(value) in covered for value in donors.values()):
            continue
        if donors["particle"] != particle:
            model = name.replace("/blockstates/", "/models/block/")
            if model in protected or originals.get(model) != {
                    "parent": "minecraft:block/cube_all", "textures": {"all": particle}}:
                continue
            changed = {"parent": "minecraft:block/cube_all", "textures": {"all": donors["particle"]}}
            output[model] = json.dumps(changed, sort_keys=True).encode("ascii")
        output[key] = json.dumps(dict(state, ctm_textures=donors), sort_keys=True).encode("ascii")
    return output
