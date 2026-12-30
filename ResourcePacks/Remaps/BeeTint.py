"""Build an optional server data pack enabling Productive Bees' own GeckoLib tint layers.

BeeReloadListener tests conditions before folding the path to a species ID. Preserve each
definition in its original directory, including alternative definitions of one species.
BeeCreator and ConfigurableBee test for the presence of beeTexture, so remove just that
key. No new IDs, changes to colors, model swaps, world edits or extracted image files.
"""

import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
import zipfile


PRODUCTIVE_BEES = 5377508, "2a7ecbcebb8bb91eca141261addfcdbc112f0be160b618ed47960c3b20ff0bf4"
GECKOLIB = 634531, "20a1995e4074f387ff549e2c57ea79dd7d41ee83c6afb9dd6a6e840e592d1c47"
METALWORKS = 638209, "a8d3512f94cf4df1c2f5881dd59401b754f30d352e96b3c49772cebd527a2615"
PACK = "Scatternauts-Bee-Tint.zip"
METADATA = b'{"pack":{"pack_format":48,"description":"Scatternauts | Productive Bees 13.14.0 native tints"}}\n'
DATA = "data/productivebees/productivebees/"
GEOMETRY = "assets/productivebees/geo/entity/"
TEXTURES = "assets/productivebees/textures/entity/bee/"
STATES = ("bee.png", "bee_angry.png", "bee_nectar.png", "bee_angry_nectar.png")
COLORS = ("primaryColor", "secondaryColor", "tertiaryColor")

# The 64 explicit, four-state skins still in the v1.6 audit. Never replace an unrelated species.
SPECIES = """
adamant air_essence antimony arcane_crystal azure_silver beebee beryllium biosteel blazegold breeze butcher
celestigem chromium cloggrum crimson_iron depth_ingot dimensional_shard duratium earth_essence eclipsealloy
energite entro ether_gas fbi ferricore fire_essence flux fluxite forgotten froststeel graphite hellfire
imperial infused_iron lava lithium manganese monazite neptunium phil prometheum regalium ribbeet rune sculk
sheol_fire sky_bronze sky_ingot sky_osmium sky_steel sponge starry strange_matter sulfuric_acid super_experience
sussy tainted_gold time_crystal uranite_crystal uru_metal utheric villager wanna water_essence
""".split()
PRIOR = set("arcane_crystal breeze chromium depth_ingot ether_gas flux lava manganese neptunium tainted_gold".split())

# Both audited ATM10 inventories have identical file lengths and CRCs for these paths.
# Order: four states above, ColoredLayer primary and abdomen, then GlowingLayer if separate.
BASES = {
    "default": (
        (14539, "971b4a18"), (14379, "813426f5"), (16513, "a49427ee"), (16431, "f13c3daf"),
        (7657, "e5ef1fc9"), (8239, "e29ff92d"),
    ),
    "default_crystal": (
        (15820, "757ce575"), (15865, "ce9dd865"), (17809, "60f29fc2"), (17928, "3a989fbc"),
        (7210, "2a8ccbbd"), (8239, "41807359"), (8040, "1c867c09"),
    ),
    "default_shell": (
        (15805, "9f7259e5"), (15748, "0ac70315"), (17959, "c15e7f88"), (17801, "d50ea09d"),
        (7656, "34b335f7"), (8240, "bf9ae055"), (5817, "b93679ff"),
    ),
    "thicc": (
        (13037, "66b965e8"), (12927, "452b1e3e"), (13527, "100fb2f5"), (13389, "1564ca22"),
        (9063, "dc635370"), (13193, "753a2cdc"),
    ),
}


def _read_sources(jars):
    """Pin the renderer and definition owners. Look for conflicting data or geometry in other mods."""
    definitions = defaultdict(dict)
    fingerprints = {}
    conflicts = set()
    verified = set()
    for path in sorted(Path(p) for p in jars):
        size = path.stat().st_size
        pin = None
        if size in (PRODUCTIVE_BEES[0], GECKOLIB[0], METALWORKS[0]):
            pin = size, hashlib.sha256(path.read_bytes()).hexdigest()
            verified.add(pin)
        with zipfile.ZipFile(path) as archive:
            for name, member in archive.NameToInfo.items():
                if name.startswith(DATA) and name.endswith(".json"):
                    species = Path(name).stem
                    if species not in SPECIES:
                        continue
                    if pin == (METALWORKS if species == "uru_metal" else PRODUCTIVE_BEES):
                        definitions[species][name] = archive.read(member)
                    else:
                        conflicts.add(species)
                elif name.startswith(TEXTURES) and name.endswith((".png", ".png.mcmeta")):
                    if pin in (PRODUCTIVE_BEES, METALWORKS):
                        fingerprints[name] = member.file_size, f"{member.CRC:08x}"
                    else:
                        conflicts.add(name)
                elif name.startswith(GEOMETRY) and pin != PRODUCTIVE_BEES:
                    conflicts.add(name)
    if not {PRODUCTIVE_BEES, GECKOLIB}.issubset(verified):
        raise ValueError("Requires Productive Bees 13.14.0 and GeckoLib 4.9.3 with the reviewed JAR hashes")
    return definitions, fingerprints, conflicts


def _without_texture(source):
    # All reviewed JAR definitions put this field on its own line with a trailing comma.
    # Retain the rest byte for byte, including JSON number spellings and condition order.
    expected = json.loads(source)
    value = expected.pop("beeTexture")
    line = f'  "beeTexture": "{value}",\n'.encode("ascii")
    result = source.replace(line, b"", 1)
    if json.loads(result) != expected:
        raise ValueError("Unexpected Productive Bees definition layout")
    return result


def _local_conflicts(instance, stack, definitions):
    """Scan loose KubeJS resources, common pack loaders, world data packs and active geometry."""
    for path in stack:
        if Path(path).is_file():
            with zipfile.ZipFile(path) as archive:
                yield from (name for name in archive.NameToInfo if name.startswith(GEOMETRY))

    assets = instance / "kubejs" / "assets" / "productivebees"
    for path in assets.rglob("*"):
        if path.is_file():
            yield path.relative_to(instance / "kubejs").as_posix()

    # Detect literal KubeJS data-generation paths. Dynamic strings cannot be inferred reliably.
    literal = re.compile(r"(?:data/productivebees/|productivebees:)productivebees/(?:[a-z0-9_.-]+/)*([a-z0-9_-]+)")
    for path in (instance / "kubejs" / "server_scripts").rglob("*.js"):
        yield from literal.findall(path.read_text(encoding="utf-8", errors="replace"))

    folders = [
        instance / name for name in (
            "kubejs/data", "config/paxi/datapacks", "config/openloader/data", "config/global_packs",
            "global_packs", "datapacks", "world/datapacks",
        )
    ]
    folders.extend((instance / "saves").glob("*/datapacks"))
    for folder in folders:
        if not folder.is_dir():
            continue
        for path in folder.rglob("*"):
            if path.suffix == ".json" and f"/{DATA}" in path.as_posix():
                yield path.stem
            elif path.suffix.lower() == ".zip" and path.is_file():
                with zipfile.ZipFile(path) as archive:
                    for name in archive.NameToInfo:
                        if not name.startswith(DATA) or not name.endswith(".json"):
                            continue
                        species = Path(name).stem
                        source = definitions.get(species, {}).get(name)
                        # An unedited prior build in a save must not suppress the next build.
                        if source and path.name == PACK and archive.getinfo(name).file_size < len(source):
                            if archive.read(name) == _without_texture(source):
                                continue
                        yield species


def _validate_base(renderer, active, blocked):
    if renderer not in BASES:
        return "Unsupported tint layers"
    geometry = GEOMETRY + renderer + ".geo.json"
    if geometry in blocked or geometry in active:
        return "Custom geometry"
    names = STATES + ("primary.png", "abdomen.png", "crystals.png")
    for filename, expected in zip(names, BASES[renderer]):
        path = f"{TEXTURES}base/{renderer}/{filename}"
        if path in blocked or path + ".mcmeta" in blocked or path + ".mcmeta" in active:
            return "Conflicting base layer or texture metadata"
        if tuple(active.get(path, ())) != expected:
            return "Missing or changed ATM10 base or tint layer"
    return ""


def _validate_skin(species, docs, fingerprints, originals, active, blocked):
    if species in blocked:
        return "Competing bee definition"
    if not docs:
        return "Missing verified source JAR"
    if any("model" in doc for doc in docs.values()):
        return "Custom model with different UVs or extra parts"
    for doc in docs.values():
        if doc.get("beeTexture") != f"productivebees:textures/entity/bee/{species}/bee":
            return "Unexpected texture reference"
    for state in STATES:
        target = f"{TEXTURES}{species}/{state}"
        if target in active or target in blocked or target + ".mcmeta" in active or target + ".mcmeta" in blocked:
            return "Existing skin or resource override"
        if tuple(originals.get(target, ())) != fingerprints.get(target):
            return "Original skin missing or changed"
    return ""


def _write_pack(path, changes):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        for name, data in [("pack.mcmeta", METADATA), *sorted(changes.items())]:
            member = zipfile.ZipInfo(name)
            member.create_system = 0
            archive.writestr(member, data)
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None or any(archive.read(name) != data for name, data in changes.items()):
            raise ValueError("Generated Productive Bees data pack failed validation")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate(instance, jars, originals, active, stack, reserved, output, mode):
    """Generate a profile-independent world/server ZIP and a per-skin CSV, without installing it."""
    if mode not in ("safe", "extended"):
        raise ValueError("Unknown Productive Bees tint mode")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    pack = output / "datapacks" / PACK
    audit = output / "BeeTint.csv"
    changes = {}
    rows = []
    failure = ""
    try:
        definitions, fingerprints, blocked = _read_sources(jars)
        blocked.update(_local_conflicts(Path(instance), stack, definitions))
        blocked.update(reserved)
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as error:
        definitions = {}
        failure = str(error)

    species_count = partial_count = prior_count = conditional_count = 0
    for species in SPECIES:
        sources = definitions.get(species, {})
        docs = {name: json.loads(data) for name, data in sorted(sources.items())}
        renderers = {doc.get("renderer", "default") for doc in docs.values()}
        renderer = next(iter(renderers)) if len(renderers) == 1 else ""
        reason = failure or _validate_skin(species, docs, fingerprints, originals, active, blocked)
        reason = reason or _validate_base(renderer, active, blocked)
        selected = {}
        if not reason:
            # Leave all other conditional paths in the source JAR intact. Extended lets BeeCreator
            # supply missing colors from primaryColor, exactly as it does for built-in definitions.
            selected = {name: doc for name, doc in docs.items()
                        if "primaryColor" in doc and (mode == "extended" or all(key in doc for key in COLORS))}
            if not selected:
                reason = "Extended only, incomplete palette"

        partial = bool(selected) and len(selected) < len(docs)
        if selected:
            changes.update({name: _without_texture(sources[name]) for name in selected})
            species_count += 1
            partial_count += partial
            prior_count += species in PRIOR
            conditional_count += all(doc.get("conditions") for doc in selected.values())

        for state in STATES:
            rows.append({
                "target": f"{TEXTURES}{species}/{state}",
                "status": "candidate" if selected else "skipped",
                "reason": reason,
                "species": species,
                "renderer": renderer,
                "source": f"{TEXTURES}base/{renderer}/{state}" if selected else "",
                "prior_candidate": species in PRIOR,
                "partial": partial,
                "selected": "|".join(selected),
                "definitions": "|".join(docs),
                "conditions": json.dumps([doc.get("conditions", []) for doc in docs.values()]),
                "colors": json.dumps([[doc.get(key) for key in COLORS] for doc in docs.values()]),
            })

    with audit.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    if not changes:
        failure = failure or "No compatible bee definitions"
        pack.unlink(missing_ok=True)
    return {
        "mode": mode,
        "status": "generated" if changes else "skipped",
        "reason": failure,
        "pack": pack.relative_to(output).as_posix() if changes else None,
        "sha256": _write_pack(pack, changes) if changes else None,
        "audit": audit.name,
        "definitions": len(changes),
        "species": species_count,
        "paths": species_count * len(STATES),
        "prior_candidates": prior_count * len(STATES),
        "additional_paths": (species_count - prior_count) * len(STATES),
        "conditional_species": conditional_count,
        "partial_species": partial_count,
    }
