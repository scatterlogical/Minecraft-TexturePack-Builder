"""Opt-in solid metal reskins for audited Oritech machines. Preserve their rig and change face UVs only."""

import hashlib
import json
from pathlib import Path
import zipfile


ORITECH = 11000860, "32600bf5b08fcf6d4a49e557f90ee45b238098170777872c8919d9fdb0a1b828"
GECKOLIB = 634531, "20a1995e4074f387ff549e2c57ea79dd7d41ee83c6afb9dd6a6e840e592d1c47"
RAILS = (
    (23034773, "86bfc138177f3314606bd5d1a50e260149b38ac9dd7dfdd894803d65b106f6b2"),
    (15255074, "b45533c6ba9c91e02747dbc73963ef5cd144c287c5a4f0eb532113aaddd89559"),
)

# Solid mechanical parts. Skip glass, emissive overlays, depicted liquids, projected effects and specialised tools.
FINISHES = {
    "atomic_forge_block": "iron_wrapped_slashed",
    "bio_generator_block": "tank_side",
    "deep_drill_block": "riveted",
    "drone_port_block": "sheeting",
    "fuel_generator_block": "riveted_pillar_side",
    "hangar_door": "annexed_riveted",
    "lava_generator_block": "copper_wrapped_slashed",
    "pump_block": "wrapped_slashed",
    "steam_engine_block": "copper_wrapped_slashed",
    "tech_door": "slashed",
    "augment_application_block": "riveted",
    "pipe_booster_block": "riveted_pillar_side",
}
FIXED = {"augment_application_block", "pipe_booster_block"}
# Distinct close colours. Surface emblems, lettering and the original camo pattern are lost.
COLORS = {
    "camo": "green", "diamond": "cyan", "fluxite": "purple", "industrial": "gray",
    "netherite": "netherite", "redstone": "red", "sculk": "blue", "white": "white",
}
ROOT = "assets/oritech/"
PLATES = "assets/railways/textures/block/palettes/"


def _find(paths, pins):
    sizes = {size for size, _ in pins}
    for path in paths:
        if not isinstance(path, (str, Path)):
            continue
        path = Path(path)
        if path.is_file() and (size := path.stat().st_size) in sizes:
            if (size, hashlib.sha256(path.read_bytes()).hexdigest()) in pins:
                return path
    return None


def _faces(cube, trim):
    # GeckoLib 4.9.3 uses a vertically reversed down face for non-mirrored box UVs.
    x, y, z = cube["size"]
    extents = {"east": (z, y), "west": (z, y), "north": (x, y), "south": (x, y),
               "up": (x, z), "down": (x, z)}
    box = isinstance(cube["uv"], list)
    faces = {}
    for side, (w, h) in extents.items():
        if not box and side not in cube["uv"]:
            continue
        # Broad panels use the centre of the plate. Narrow support members use its reinforced outer edges.
        # Uniform scaling in both axes preserves the aspect ratio even on the long support frames.
        scale = 16 / max(16, w, h)
        u, v = round(w * scale, 6), round(h * scale, 6)
        left = 0 if trim and u <= v else (16 - u) / 2
        top = 0 if trim and v < u else (16 - v) / 2
        if box:
            sign_x, sign_y = 1, -1 if side == "down" else 1
        else:
            sign_x, sign_y = cube["uv"][side]["uv_size"]
        if sign_x < 0:
            left, u = left + u, -u
        if sign_y < 0:
            top, v = top + v, -v
        faces[side] = {"uv": [left, top], "uv_size": [u, v]}
    return faces


def _surface(raw):
    model = json.loads(raw)
    geometry, = model["minecraft:geometry"]
    description = geometry["description"]
    description.update(texture_width=16, texture_height=16)
    for bone in geometry["bones"]:
        trim = any(part in bone["name"].lower() for part in (
            "shaft", "pipe", "piston", "support", "frame", "rod", "ring", "pillar",
            "rail", "screw", "clip", "connector", "stator", "arm", "edge", "antenna",
        ))
        for cube in bone.get("cubes", ()):
            cube["uv"] = _faces(cube, trim)
    return json.dumps(model, separators=(",", ":")).encode("ascii")


def _matches(index, archive, name):
    info = archive.NameToInfo.get(name)
    return info is not None and tuple(index.get(name, ())) == (info.file_size, f"{info.CRC:08x}")


def generate(jars, originals, active, reserved, stack, libraries):
    """Use the profile's active Rails pack. Reject altered or partially covered machine families."""
    jars, stack = list(jars), list(stack)
    oritech = _find(jars, [ORITECH])
    rails = _find(stack, RAILS)
    if not oritech or not rails or not _find(jars, [GECKOLIB]):
        return {}, {}, {}
    blocked = set(active) | set(reserved)
    for pack in stack:
        with zipfile.ZipFile(pack) as archive:
            blocked.update(n for n in archive.NameToInfo if n.startswith(ROOT) and n.endswith(".json"))

    models, textures, records = {}, {}, {}
    with zipfile.ZipFile(oritech) as source, zipfile.ZipFile(rails) as donor:
        for machine, material in FINISHES.items():
            geo = ROOT + "geo/block/models/" + machine + ".geo.json"
            animation = ROOT + "animations/block/models/" + machine + ".animation.json"
            if geo in blocked or animation in blocked:
                continue
            base = ROOT + "textures/block/models/"
            members = {base + machine + ".png": "orange"}
            if machine not in FIXED:
                members.update({f"{base}colored/{machine}_{name}.png": color for name, color in COLORS.items()})
            routes = {target: f"{PLATES}{color}/{material}.png" for target, color in members.items()}
            if any(t in blocked or t + ".mcmeta" in blocked or t + ".mcmeta" in originals
                   or not _matches(originals, source, t) for t in routes):
                continue
            if any(not _matches(active, donor, s) or s + ".mcmeta" in active for s in routes.values()):
                continue
            models[geo] = _surface(source.read(geo))
            for target, member in routes.items():
                textures[target] = donor.read(member)
                records[target] = dict(target=target, source=member, original_member=member, source_pack=rails.name,
                                       tier="max-uv", atlas="loose",
                                       rule=f"Oritech original rig with Rails {material} plate and remapped face UVs")
    return models, textures, records
