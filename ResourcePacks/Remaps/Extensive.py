"""Isolate additional donors. Read only original ZIP members, never decode pixel data."""
from collections import defaultdict
from hashlib import sha256
import re
import zipfile

from . import Equipment, Arcana, Expansion, Gardens, General, Interiors, Machinery, Masonry, Rescue, Connected
from . import Decorative, Festive

RULES = (Equipment, Masonry, Gardens, Interiors, Machinery, Arcana, Decorative, Festive)


def index(archives, active, mods, origins=None):
    sources = {name for name in active if General.split_resource(name) and Expansion.static_path(name, active)
               and active[name] != mods.get(name)}
    sheets, external = {}, {}
    for path, entry in archives:
        prefix = entry.get("prefix", "")
        with zipfile.ZipFile(path) as archive:
            names = archive.NameToInfo
            for raw, info in names.items():
                if not raw.startswith(prefix + "assets/") or not raw.endswith(".png"):
                    continue
                name = raw[len(prefix):]
                if not Expansion.DONOR_MEMBER.fullmatch(name) or raw + ".mcmeta" in names:
                    continue
                if not 0 < info.file_size <= 16777216 or ".." in name.split("/"):
                    continue
                # These are multi-face sheets or irregular sprites, incompatible with single flat faces.
                if (name.startswith("assets/extrautils/textures/blocks/generator_")
                        or name.endswith(("/blockNuke.png", "/blockITNT.png", "/DamsonPlum.png"))):
                    continue
                if entry.get("local_only") and name not in mods:
                    continue
                if entry.get("sheet_pack") and name.startswith("assets/chisel/textures/blocks/"):
                    sheets[name] = (path, raw)
                # In Full, prefer original 64x editions for new high-volume references only.
                if entry.get("compact_base"):
                    if (name in sources and name not in external and origins.get(name) == entry["compact_base"]
                            and mods.get(name) != [info.file_size, f"{info.CRC:08x}"]):
                        external[name] = path, raw
                    continue
                if entry.get("compact"):
                    if name in sources and name not in external and name.startswith((
                            "assets/railways/", "assets/create/", "assets/farmersdelight/")):
                        external[name] = path, raw
                    continue
                if name in active or name in external or not Expansion.static_path(name, ()):
                    continue
                if [info.file_size, f"{info.CRC:08x}"] == mods.get(name):
                    continue
                if raw[:-4] + ".ctx" in names or raw.endswith(("-ctmv.png", "-ctmh.png")):
                    continue
                if entry.get("companion") and name not in mods and not name.startswith("assets/mcwdoors/"):
                    continue
                if re.search(r"/(?:optifine|mcpatcher|animated|particles|ctm_[^/]+)/", name, re.I):
                    continue
                external[name] = path, raw
    sources.update(external)
    return sources, external, sheets


def generate(mods, active, origins, archives, prior, jars):
    sources, external, sheets = index(archives, active, mods, origins)
    excluded = {row["target"] for row in prior}
    outstanding = {n for n in mods if n not in excluded and n not in active and General.atlas_resource(n)}
    targets = {n for n in outstanding if Expansion.static_path(n, mods)}
    rows = {}
    requested = defaultdict(dict)

    def add(target, donor, note, category, region=None, sheet=False, connected=False):
        if target in rows or target not in outstanding or (not sheet and not connected and target not in targets):
            return
        if donor not in (sheets if sheet else sources):
            return
        if sheet or donor in external:
            archive, member = (sheets if sheet else external)[donor]
            key = sha256((archive.name + "/" + member).encode("utf-8")).hexdigest()
            resource = Expansion.STAGED + key + ".png"
            requested[archive][member] = resource
            pack = archive.name
        else:
            resource = member = donor
            pack = origins[donor]
        rows[target] = dict(target=target, source=resource, original_member=member, tier=category,
                            rule=note, source_pack=pack)
        if region:
            rows[target]["region"] = region

    # Direct hits in additional packs take priority over visual substitutions.
    for target in sorted(targets.intersection(external)):
        if "/minecraft/" not in target and not General.special(target):
            add(target, target, "Donor supplies the exact resource name", "additional-direct")
    for target, donor, note in Rescue.renamed(targets - rows.keys(), sources, mods, active, prior):
        add(target, donor, note, "renamed")
    for module in RULES:
        for target, donor, note, tier in module.propose(targets - rows.keys(), sources):
            add(target, donor, note, "max-" + module.__name__.split(".")[-1].lower())
    for target, donor, note in Rescue.fallback(targets - rows.keys(), sources, mods, prior + list(rows.values())):
        add(target, donor, note, "max-analogue")

    crimson = {path for path in sources & active.keys() if path.startswith("assets/chisel/textures/block/")
               and path.endswith("/crimson_planks.png")}
    for target, donor, note, region in Connected.tiles(jars, outstanding, sheets.keys() | crimson, active):
        add(target, donor, note, "native-tiles", region, donor in sheets, connected=True)

    selected = outstanding - rows.keys()
    for target, donor, note in Decorative.pillars(jars, selected, sources, active):
        add(target, donor, note, "max-pillar", connected=True)

    for target, donor, note in Decorative.trim(jars, outstanding - rows.keys(), sheets, active):
        add(target, donor, note, "max-trim", sheet=True)

    staged = {}
    for path, entries in requested.items():
        with zipfile.ZipFile(path) as archive:
            for member, resource in entries.items():
                contents = archive.read(member)
                if not contents.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError(f"Not a PNG: {path.name}/{member}")
                staged[resource] = contents
    return list(rows.values()), staged
