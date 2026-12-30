"""Version-specific geometry adapters for Ars Elemancy armor and Not Enough Glyphs spell binders."""

import json
from pathlib import Path
import zipfile

from . import ArsArmor


ELEMANCY = 792016, "502366f85dfde7bf13ceef571cc3c2ba9c7960d35fa54d5e2cdf6e8f407fc9cf"
GLYPHS = 637382, "efd90f8ed292fd1b6b08fc33330f4344b70ed1661ffbe3684a64b1b485856c12"
SCHOOLS = dict(cinder="red", elemental="purple", lava="orange", mire="green", silt="brown",
               tempest="cyan", vapor="white")
NOUVEAU = "assets/ars_nouveau/"
ITEM = NOUVEAU + "textures/item/"
ARMOR = "assets/ars_elemancy/"
BINDER = "assets/not_enough_glyphs/"


def _armor(original, donor):
    # The native armor renderer controls the biped. Keep the accessory nodes referenced by idlearmor
    # and discard their cubes because the base donor sheet has no artwork for those ornaments.
    model = json.loads(donor)
    geometry = model["minecraft:geometry"][0]
    base = json.loads(original)["minecraft:geometry"][0]
    geometry["description"]["identifier"] = base["description"]["identifier"]
    bones = geometry["bones"]
    names = {bone["name"] for bone in bones}
    for bone in base["bones"]:
        if bone["name"] not in names:
            bone.pop("cubes", None)
            bones.append(bone)
    return model


def _binder(original, donor, opened):
    # BinderThreadsLayer reads left_cover3 and left_cover_3 separately. Preserve the entire rig and
    # both cover transforms. Transfer the first spellbook tier's page, cover and spine face rectangles.
    model = json.loads(original)
    geometry = model["minecraft:geometry"][0]
    reference = json.loads(donor)["minecraft:geometry"][0]
    faces = {bone["name"]: bone["cubes"][0]["uv"] for bone in reference["bones"] if bone.get("cubes")}
    for key in ("texture_width", "texture_height"):
        geometry["description"][key] = reference["description"][key]
    parts = dict(binding="tier1", left_side="left_side3", right_side="right_side3",
                 left_cover_3="left_cover3", left_cover3="left_cover3", right_cover3="right_cover3")
    for bone in geometry["bones"]:
        name = bone["name"]
        if name == "binder":
            continue
        ring = name.startswith("ring")
        material = faces["tier1" if ring else parts[name]]
        # Open pages lie along X in the binder, along Z in the book.
        turn = {}
        if opened and name.startswith("left"):
            turn = dict(north="east", south="west", west="north", east="south")
        elif opened and name.startswith("right"):
            turn = dict(north="west", south="east", east="north", west="south")
        for cube in bone["cubes"]:
            cube["uv"] = {face: material[turn.get(face, face)] for face in cube["uv"]}
    return model


def _families():
    for tier in ("light", "medium", "heavy"):
        prefix = tier + "_armor"
        pairs = {ARMOR + f"textures/armor/{prefix}_{name}.png": ITEM + f"{prefix}/{prefix}_{dye}.png"
                 for name, dye in SCHOOLS.items()}
        geometry = {ARMOR + f"geo/{prefix}_e.geo.json": NOUVEAU + f"geo/{prefix}.geo.json"}
        yield ELEMANCY, pairs, geometry, f"Adapted Ars Nouveau {tier} armor with retained animation nodes"
    pairs = {BINDER + f"textures/item/spell_binder_{dye}.png": ITEM + f"spellbook_{dye}.png"
             for dye in ArsArmor.DYES}
    geometry = {BINDER + "geo/spell_binder.geo.json": NOUVEAU + "geo/spellbook_open.geo.json",
                BINDER + "geo/spell_binder_closed.geo.json": NOUVEAU + "geo/spellbook_closed.geo.json"}
    yield GLYPHS, pairs, geometry, "Original spell binder geometry with Ars Nouveau tier 1 spellbook UVs"


def generate(jars, originals, active, reserved, stack, libraries):
    """Accept only complete families on pinned renderer versions and original model sources."""
    jars, stack = list(jars), list(stack)
    patch = ArsArmor._verified(stack, ArsArmor.PATCH)
    source = ArsArmor._verified(jars, ArsArmor.NOUVEAU)
    if not patch or not source:
        return {}, {}, {}
    installed = {pin: ArsArmor._verified(jars, pin) for pin in (ELEMANCY, GLYPHS)}
    owners = {}
    for path in stack:
        if isinstance(path, (str, Path)) and Path(path).is_file():
            with zipfile.ZipFile(path) as archive:
                for name in archive.NameToInfo:
                    if name.endswith(".geo.json"):
                        owners[name] = Path(path)
    models, files, rows = {}, {}, {}
    protected = set(reserved) | set(active) | set(owners)
    with zipfile.ZipFile(patch) as pack, zipfile.ZipFile(source) as base:
        for pin, pairs, geometry, rule in _families():
            if not installed[pin] or protected.intersection(geometry):
                continue
            if any(p in protected or p + ".mcmeta" in protected or p + ".mcmeta" in originals for p in pairs):
                continue
            if any(not ArsArmor._matches(active, pack, p) or p + ".mcmeta" in active for p in pairs.values()):
                continue
            expected = patch if pin == ELEMANCY else None
            if any(owners.get(p) != expected for p in geometry.values()):
                continue
            with zipfile.ZipFile(installed[pin]) as mod:
                if any(not ArsArmor._matches(originals, mod, p) for p in pairs):
                    continue
                # Five dormant medium sheets exist alongside the seven registered schools.
                prefix = ARMOR + "textures/armor/medium_armor_"
                if pin == ELEMANCY and any(p.startswith(prefix) for p in pairs):
                    if any(p.startswith(prefix) for p in protected):
                        continue
                for target, reference in geometry.items():
                    if pin == ELEMANCY:
                        adapted = _armor(mod.read(target), pack.read(reference))
                    else:
                        adapted = _binder(mod.read(target), base.read(reference), "_open." in reference)
                    models[target] = json.dumps(adapted, separators=(",", ":")).encode("ascii")
                for target, member in pairs.items():
                    files[target] = pack.read(member)
                    rows[target] = dict(target=target, source=member, original_member=member, source_pack=patch.name,
                                        tier="max-geometry", atlas="loose", rule=rule)
    return models, files, rows
