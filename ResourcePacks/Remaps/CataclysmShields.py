"""Optional static Thermal Foundation shield models for three Cataclysm items."""

import json
import zipfile

from .ArsArmor import _matches, _verified


CATACLYSM = 73375667, "371956d0c2e3b56729ee93b955e936875d210e372fe734cdb74326d89ef79875"
THERMAL = 85767537, "d509b1a6e7bd2519bcd8c54436cd4828dd334b925edfab4ab22cf8d4e6815930"
DONOR_MODEL = "assets/thermalfoundation/models/item/tool/shield.json"
DONOR_TEXTURE = "assets/thermalfoundation/textures/items/tool/shield_"
SPRITE = "scatternauts:item/thermal_shields/"
PRIVATE = "assets/scatternauts/textures/item/thermal_shields/"
SHIELDS = {"azure_sea_shield": "diamond", "black_steel_targe": "steel", "bulwark_of_the_flame": "copper"}


def _blocking_pose(display, idle, blocking):
    # Use the donor origin and scale. Preserve the original per-hand changes when blocking.
    for hand, transform in display.items():
        if not hand.endswith("hand"):
            continue
        for key in ("translation", "rotation"):
            normal = idle["display"][hand][key]
            raised = blocking["display"][hand][key]
            transform[key] = [round(value + end - start, 6)
                              for value, start, end in zip(transform[key], normal, raised, strict=True)]


def generate(jars, originals, active, reserved, stack, libraries):
    """Return complete ordinary and blocking models, private sprites and displaced texture records."""
    mod = _verified(jars, CATACLYSM)
    donor = _verified(libraries, THERMAL)
    if not mod or not donor:
        return {}, {}, {}

    models, textures, records = {}, {}, {}
    blocked = set(active) | set(reserved)
    with zipfile.ZipFile(mod) as archive, zipfile.ZipFile(donor) as pack:
        for shield, material in SHIELDS.items():
            target = f"assets/cataclysm/textures/item/{shield}.png"
            model = f"assets/cataclysm/models/item/{shield}.json"
            raised = f"assets/cataclysm/models/item/{shield}_blocking.json"
            payload = {PRIVATE + part + ".png": DONOR_TEXTURE + part + ".png" for part in ("inner", material)}
            guarded = {model, raised, target, *payload}
            if guarded & blocked or any(path + ".mcmeta" in blocked for path in (target, *payload)):
                continue
            if any(path in originals for path in payload):
                continue
            if not all(_matches(originals, archive, path) for path in (target, model, raised)):
                continue
            if any(path not in pack.NameToInfo or path + ".mcmeta" in pack.NameToInfo for path in payload.values()):
                continue

            idle = json.loads(archive.read(model))
            blocking = json.loads(archive.read(raised))
            for name in (model, raised):
                obj = json.loads(pack.read(DONOR_MODEL))
                obj["textures"] = {"inner": SPRITE + "inner", "all": SPRITE + material, "particle": SPRITE + material}
                obj["gui_light"] = "front"
                if name == model:
                    obj["overrides"] = idle["overrides"]
                else:
                    del obj["overrides"]
                    _blocking_pose(obj["display"], idle, blocking)
                models[name] = json.dumps(obj, sort_keys=True).encode("ascii")
            for path, member in payload.items():
                textures[path] = pack.read(member)
            source = PRIVATE + material + ".png"
            records[target] = dict(target=target, model=model, source=source, source_pack=donor.name,
                                   original_member=payload[source], tier="max-geometry", atlas="model",
                                   rule=f"Thermal Foundation {material} shield with Cataclysm blocking predicate")
    return models, textures, records
