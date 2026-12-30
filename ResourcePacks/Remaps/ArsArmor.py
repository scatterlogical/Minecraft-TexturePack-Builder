"""Keep Ars Nouveau armor geometry and textures together for compatible, version-checked renderers."""

import hashlib
from pathlib import Path
import zipfile


# These exact releases use the Ars Nouveau armor renderer and its empty animation.
# Unknown versions need their renderer, skeleton and dye path conventions reviewed again.
NOUVEAU = 19841105, "45c1b6022d8e63464177c1f822bda22c3d6fb66970857fd7677e4e3ccffd259f"
TECHNICA = 3691171, "64b70f39f8c8ca38262c69e2b84a6494a8a11c8ef7e570d8136b1818d5d3159d"
ELEMENTAL = 2273778, "9ba4393c98228bb1647e3786c71c30c7eb97574b9e65baba14f34c92f7b86eb9"
PATCH = 5196782, "319463f8a57dc9ad7ec5dbb9b9b7411c521fb0fc9e437f4f54ca7a78ef34de1a"
DYES = "black blue brown cyan gray green light_blue light_gray lime magenta orange pink purple red white yellow".split()


def _verified(paths, expected):
    size, digest = expected
    for path in paths:
        if not isinstance(path, (str, Path)):
            continue
        path = Path(path)
        if path.is_file() and path.stat().st_size == size and hashlib.sha256(path.read_bytes()).hexdigest() == digest:
            return path
    return None


def _families():
    for tier, prefix, model in (
        ("light", "artificer_light", "artificer_armor"),
        ("medium", "technomancer_medium", "technomancer_medium_armor"),
        ("heavy", "machinaguard_heavy", "machinaguard_heavy_armor"),
    ):
        # This Artificer release ships 15 dye files. It does not supply the white variant.
        colors = {f"{prefix}_armor_{dye}": dye for dye in DYES if tier != "light" or dye != "white"}
        yield TECHNICA, "ars_technica", tier, [model], colors

    # ElementalArmor and LightArmorE use medium_armor_e. HeavyArmorE also chooses that
    # model in production. Preserve the shared skeleton and keep tiers distinct by shade.
    palettes = {
        "light": ("white", "lime", "orange", "light_blue"),
        "medium": ("light_gray", "green", "red", "blue"),
        "heavy": ("gray", "brown", "magenta", "cyan"),
    }
    schools = ("air", "earth", "fire", "water")
    colors = {f"{tier}_armor_{school}": dye
              for tier, shades in palettes.items() for school, dye in zip(schools, shades)}
    models = ["medium_armor_e"] + ["heavy_armor_" + school for school in schools]
    yield ELEMENTAL, "ars_elemental", "medium", models, colors


def _matches(metadata, archive, name):
    member = archive.NameToInfo.get(name)
    return (member is not None and name in metadata and
            tuple(metadata[name]) == (member.file_size, f"{member.CRC:08x}"))


def generate(jars, originals, active, reserved, stack, libraries):
    """Use only the active paired patch. Suppress a whole family when any part is unavailable or overridden."""
    jars = list(jars)
    stack = list(stack)
    patch = _verified(stack, PATCH)
    if not patch or not _verified(jars, NOUVEAU):
        return {}, {}, {}

    # The regular model inventory does not index geo/. Scan the physical pack stack for overrides.
    geometry_owners = {}
    for path in stack:
        if not isinstance(path, (str, Path)) or not Path(path).is_file():
            continue
        with zipfile.ZipFile(path) as archive:
            for member in archive.NameToInfo:
                if member.endswith(".geo.json"):
                    geometry_owners[member] = Path(path)

    models, textures, records = {}, {}, {}
    blocked = set(active) | set(reserved) | set(geometry_owners)
    installed = {pin: _verified(jars, pin) for pin in (TECHNICA, ELEMENTAL)}
    with zipfile.ZipFile(patch) as archive:
        for pin, namespace, tier, model_names, dyes in _families():
            if not installed[pin]:
                continue
            geometry = f"assets/ars_nouveau/geo/{tier}_armor.geo.json"
            if geometry_owners.get(geometry) != patch:
                continue
            targets = [f"assets/{namespace}/geo/{name}.geo.json" for name in model_names]
            if any(target in blocked for target in targets):
                continue
            prefix = f"assets/ars_nouveau/textures/item/{tier}_armor/{tier}_armor_"
            routes = {f"assets/{namespace}/textures/armor/{item}.png": prefix + dye + ".png"
                      for item, dye in dyes.items()}
            if any(target in blocked or target + ".mcmeta" in blocked or target + ".mcmeta" in originals
                   for target in routes):
                continue
            if any(not _matches(active, archive, source) or source + ".mcmeta" in active for source in routes.values()):
                continue
            with zipfile.ZipFile(installed[pin]) as original:
                if any(target not in original.NameToInfo for target in targets):
                    continue
                if any(not _matches(originals, original, target) for target in routes):
                    continue
            model = archive.read(geometry)
            for name in targets:
                models[name] = model
            for target, source in routes.items():
                textures[target] = archive.read(source)
                records[target] = dict(target=target, source=source, source_pack=patch.name, original_member=source,
                                       tier="max-runtime", atlas="loose",
                                       rule=f"Ars Nouveau {tier} armor with matching GeckoLib model and dye family")
    return models, textures, records
