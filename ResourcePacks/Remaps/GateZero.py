"""Rebind the two Gate Zero block models using the enamel tile order in art/workshop.py."""

import hashlib
import json
from pathlib import Path
import zipfile


JAR_SIZE = 693003
JAR_DIGEST = "c6d2925492e79dcc2601afcb279f44d2c99876222591755844101d736fc2ab89"
MODEL = "assets/gatezero/models/block/"
TEXTURE = "assets/gatezero/textures/block/"
DONOR = "assets/minecraft/textures/block/"
PARTICLES = {"air_mail": "red_concrete", "shipping_forecast": "blue_terracotta"}

# Each pair is the original enamel palette label and a whole block sprite with a matching finish.
# Palette indices run left to right over 8 columns, each 2 UV units wide.
TILES = (
    ("ink", "black_terracotta"), ("chocolate", "brown_terracotta"), ("wine", "red_terracotta"),
    ("crimson", "red_concrete"), ("red", "red_concrete_powder"), ("orange", "orange_concrete"),
    ("copper", "copper_block"), ("bronze", "terracotta"), ("gold", "gold_block"),
    ("sun", "yellow_concrete"), ("lemon", "yellow_concrete_powder"), ("cream", "sandstone_top"),
    ("feather", "quartz_block_side"), ("blue", "blue_concrete"), ("ice", "light_blue_concrete"),
    ("ocean", "cyan_concrete"), ("mint", "diamond_block"), ("teal", "oxidized_copper"),
    ("wood", "acacia_planks"), ("brass", "orange_terracotta"), ("indigo", "blue_terracotta"),
    ("lilac", "purple_terracotta"), ("merlot", "stripped_crimson_stem"), ("coral", "pink_terracotta"),
)


def generate(jars, originals, active, reserved, stack, libraries):
    """Return JSON replacements and evidence only. Count credit through the normal model audit."""
    blank = {}, {}, {}
    textures = {TEXTURE + name + ".png" for name in (*PARTICLES, "enamel")}
    models = {MODEL + name + ".json" for name in PARTICLES}
    blocked = set(active) | set(reserved)
    if not (models | textures) <= originals.keys() or (models | textures) & blocked:
        return blank
    if any(name + ".mcmeta" in blocked or name + ".mcmeta" in originals for name in textures):
        return blank
    source = next((p for p in map(Path, jars) if p.is_file() and p.stat().st_size == JAR_SIZE
                   and hashlib.sha256(p.read_bytes()).hexdigest() == JAR_DIGEST), None)
    if source is None:
        return blank
    edits = {}
    required = set()
    with zipfile.ZipFile(source) as archive:
        for name in models | textures:
            entry = archive.getinfo(name)
            if tuple(originals[name]) != (entry.file_size, f"{entry.CRC:08x}"):
                return blank
        for name, particle in PARTICLES.items():
            path = MODEL + name + ".json"
            doc = json.loads(archive.read(path))
            bindings = {"particle": "minecraft:block/" + particle}
            for element in doc["elements"]:
                for face in element["faces"].values():
                    x, y, right, bottom = face["uv"]
                    if face["texture"] != "#paint" or x % 2 or y % 2 or right != x + 2 or bottom != y + 2:
                        return blank
                    label, sprite = TILES[8 * (y // 2) + x // 2]
                    bindings[label] = "minecraft:block/" + sprite
                    face.update(texture="#" + label, uv=[0, 0, 16, 16])
            doc["textures"] = bindings
            required.update(DONOR + value.split("/")[-1] + ".png" for value in bindings.values())
            edits[path] = json.dumps(doc, separators=(",", ":")).encode("ascii")

    # Keep the original models if any material is missing, animated or shadowed by a conflicting pack.
    if not required <= active.keys() or any(name + ".mcmeta" in active for name in required):
        return blank
    for pack in reversed(stack):
        if not Path(pack).name.startswith("PureBDcraft "):
            continue
        with zipfile.ZipFile(pack) as archive:
            if not required <= archive.NameToInfo.keys():
                continue
            if any((archive.getinfo(name).file_size, f"{archive.getinfo(name).CRC:08x}") != tuple(active[name])
                   for name in required):
                continue
        records = {}
        for name in (*PARTICLES, "enamel"):
            target = TEXTURE + name + ".png"
            example = DONOR + PARTICLES.get(name, "gold_block") + ".png"
            role = "21 enamel finishes across both models" if name == "enamel" else "block particle"
            records[target] = dict(target=target, source_pack=Path(pack).name, source=example, original_member=example,
                                   tier="geometry", atlas="models", rule="Gate Zero " + role)
        return edits, {}, records
    return blank
