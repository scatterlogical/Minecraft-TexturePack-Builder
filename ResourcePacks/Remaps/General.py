"""General Minecraft 1.21.1 block-atlas alias rules and legacy donor selection."""
import collections
import hashlib
import json
import re
from pathlib import Path
import csv
import zipfile

RESOURCE = re.compile(r"^assets/([a-z0-9_.-]+)/textures/([a-z0-9_./-]+)\.png$")
DIRECTORIES = {"block", "item", "blocks", "items"}

# Donor precedence for narrowly related namespaces.
RELATED = {
    "apothic_enchanting": ["apotheosis"],
    "apothic_spawners": ["apotheosis"],
    "apothic_attributes": ["apotheosis"],
    "excessive_utilities": ["extrautils2", "extrautilities", "extrautils"],
    "xtonesreworked": ["xtones", "ztones"],
    "silentgear": ["silentgems", "alltheores", "tconstruct", "tinkersconstruct"],
    "sgearmetalworks": ["silentgear", "productivemetalworks", "tconstruct", "alltheores"],
    "refurbished_furniture": ["cfm", "mrcrayfishfurniture", "furniture"],
    "handcrafted": ["bibliocraft", "cfm", "refurbished_furniture", "mcwfurnitures"],
    "supplementaries": ["quark", "bibliocraft"],
    "productivetrees": ["forestry", "biomeswevegone", "biomesoplenty", "pamhc2trees", "minecraft"],
    "productivebees": ["forestry"],
    "modern_industrialization": ["gregtech", "gregtechtech", "alltheores", "thermalfoundation", "tfc"],
    "extended_industrialization": ["modern_industrialization", "gregtech", "alltheores"],
    "oritech": ["thermalexpansion", "thermalfoundation", "alltheores", "gregtech"],
    "mekmm": ["mekanism", "mekanismgenerators", "alltheores"],
    "expandedae": ["extendedae", "ae2", "advanced_ae"],
    "extendedae": ["ae2", "advanced_ae"],
    "advanced_ae": ["ae2"],
    "refinedtypes": ["refinedstorage"],
    "ars_elemancy": ["ars_nouveau"],
    "ars_technica": ["ars_nouveau"],
    "ars_additions": ["ars_nouveau"],
    "ars_arsenal": ["ars_nouveau"],
    "ars_ocultas": ["ars_nouveau"],
    "arseng": ["ars_nouveau", "ae2"],
    "mysticalautomation": ["mysticalagriculture"],
    "storagedelight": ["farmersdelight"],
    "herbsandharvest": ["farmersdelight", "pamhc2trees", "pamhc2crops", "croptopia"],
    "byg": ["biomeswevegone"],
    "natures_spirit": ["biomesoplenty", "biomeswevegone", "minecraft"],
    "dyenamicsandfriends": ["dyenamics"],
    "rechiseledcreate": ["create", "chisel"],
    "chipped": ["chisel", "quark", "minecraft"],
    "rechiseled": ["chisel", "quark", "minecraft"],
    "create_dd": ["create"],
    "railways": ["create"],
    "dndecor": ["create", "railways"],
    "aeronautics": ["create", "railways"],
    "simulated": ["create", "railways"],
    "aeroworks": ["create", "railways"],
    "createthrusters": ["create", "railways"],
    "createpropulsion": ["create", "railways", "alltheores"],
    "create_high_seas": ["create", "railways"],
    "create_submarine": ["create", "railways"],
    "create_abyss": ["create", "railways"],
    "create_aquatic_ambitions": ["create", "railways"],
    "simulatedcoasters": ["create", "railways"],
    "coasterfins": ["create", "railways"],
    "coastersengineered": ["create", "railways"],
    "bits_n_bobs": ["create", "railways"],
    "sable": ["create", "railways"],
}

# These are aesthetic approximations, NOT exact texture equivalences.
# Never collapse every variation to a single base material.
MOTIFS = {
    "array": "array", "braid": "braid", "braided": "braid", "brick": "bricks",
    "bricks": "bricks", "brick_pattern": "bricks", "brick_paving": "bricks",
    "brick_bond": "bricks", "large_bricks": "large_bricks", "massive_bricks": "large_bricks",
    "small_bricks": "small_bricks", "tiny_bricks": "small_bricks",
    "cracked_bricks": "cracked_bricks", "cracked_disordered_bricks": "cracked_bricks",
    "disordered_bricks": "chaotic_bricks", "chaotic_bricks": "chaotic_bricks",
    "cobbled": "cobble", "cobble": "cobble", "cobbled_stone": "cobble",
    "crushed": "crushed", "cut": "cut", "circular": "circular",
    "mosaic": "mosaic", "panel": "panel", "paneling": "paneling",
    "pillar": "pillar", "simple_pillar": "pillar", "column": "pillar",
    "smooth_column": "pillar", "smooth": "smooth", "raw": "raw",
    "large_tiles": "large_tile", "big_tiles": "large_tile", "large_tile": "large_tile",
    "small_tiles": "tiles_small", "tiles": "tiles_medium", "flat_tiles": "tiles_medium",
    "ornate": "ornate", "ornate_pillar": "ornate", "layer": "layer",
    "slant": "slant", "diagonal_tiles": "slant", "diagonal_stripes": "slant",
    "sunken": "sunken", "vertical": "vertical", "horizontal": "horizontal",
    "reinforced": "reinforced", "road": "road", "prism": "prism",
    "wavy": "weaver", "woven": "weaver", "basket_woven": "weaver",
    "crated": "shipping_crate", "crate": "shipping_crate", "riveted": "rivets",
    "plates": "plates", "embossed": "embossed", "encased": "encased",
}
MATERIAL = re.compile(
    r"^(?:(?:deepslate_|raw_|nether_|end_)?[a-z0-9_]+)"
    r"_(?:ore|block|ingot|nugget|dust|plate|gear|rod|wire|sheet|gem|crystal|grit|chunk|chunks)$"
)
WOOD_TYPES = ("log", "log_top", "stripped_log", "stripped_log_top", "planks", "leaves",
              "sapling", "trapdoor", "door_bottom", "door_top")
COLORS = ("white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue "
          "brown green red black").split()

def split_resource(name):
    found = RESOURCE.fullmatch(name)
    if not found:
        return None
    namespace, path = found.groups()
    if any(part in (".", "..") for part in path.split("/")):
        return None
    return namespace, path

def path_key(path):
    first, _, rest = path.partition("/")
    return ({"blocks": "block", "items": "item"}.get(first, first) + "/" + rest)

def atlas_resource(name):
    parsed = split_resource(name)
    return bool(parsed and parsed[1].split("/")[0] in DIRECTORIES)

def sprite_name(name):
    ns, path = split_resource(name)
    return ns + ":" + path

def special(name):
    path = split_resource(name)[1]
    stem = path.rsplit("/", 1)[-1]
    return (any(x in path.split("/") for x in ("ctm", "palette", "palettes", ".new", "temp", "legacy"))
            or stem.endswith(("_n", "_s", "_e", "_r", "_h", "_normal", "_specular", "_height", "_roughness"))
            or bool(re.search(r"(?:^|_)(?:mask|overlay|highlight|generic|blank|placeholder|gradient|emissive)(?:_|$)",
                              stem))
            or stem.isdecimal()
            or any(p in path for p in ("/main_generic_", "/rod_generic_", "/binding_generic", "/tip_")))

def meaningful(path):
    leaf = path.rsplit("/", 1)[-1]
    return len(leaf) >= 5 and not leaf.isdecimal() and leaf not in {
        "bottom", "front", "back", "side", "top", "left", "right", "base", "texture", "default",
        "active", "inactive", "white", "black", "particle", "frame", "casing", "screen", "slot",
        "empty", "water", "lava", "overlay", "off", "on", "glass", "wood", "metal", "stone",
        "block", "item", "model", "panel", "cover", "body", "head", "handle", "blade", "rod"
    }

def flatten(entry):
    assets = dict(entry["assets"])
    for child in entry.get("nested_jars", {}).values():
        assets.update(flatten(child))
    return assets

def archive_assets(archive):
    return {entry.filename: [entry.file_size, f"{entry.CRC:08x}"] for entry in archive.infolist()
            if entry.filename.startswith("assets/") and entry.filename.endswith((".png", ".png.mcmeta"))}

def mcmeta_compatible(target, source, target_data, source_data):
    # Metadata (including animation and CTM) cannot be merged through the alias.
    # Only use donors with identical metadata, or when both have none.
    return target_data.get(target + ".mcmeta") == source_data.get(source + ".mcmeta")

def source_index(data):
    by_path = collections.defaultdict(list)
    for name in sorted(data):
        if not atlas_resource(name):
            continue
        ns, path = split_resource(name)
        by_path[ns, path_key(path)].append(name)
    return by_path

def pick_unique(candidates, sources):
    if not candidates:
        return None
    # Duplicate paths with differing donor images must be explicitly resolved.
    if len({tuple(sources[x]) for x in candidates}) > 1:
        return None
    return sorted(candidates)[0]

def wood_key(path):
    # Productive Trees uses block/log/species, other packs use block/species_log
    # or block/species/log. Require exact species and face.
    direction, _, rest = path_key(path).partition("/")
    if direction != "block":
        return None
    for typ in sorted(WOOD_TYPES, key=len, reverse=True):
        if rest.startswith(typ + "/") and rest.count("/") == 1:
            return rest.split("/")[1], typ
        if rest.endswith("/" + typ) and rest.count("/") == 1:
            return rest.split("/")[0], typ
        if rest.endswith("_" + typ) and "/" not in rest:
            return rest[:-len(typ)-1], typ
    return None

def motif_key(ns, path, materials):
    if not path.startswith("block/"):
        return None
    rest = path[6:]
    if ns == "chipped":
        if rest.count("/") != 1:
            return None
        material, leaf = rest.split("/")
        if leaf.startswith(material + "_"):
            motif = leaf[len(material)+1:]
        elif leaf.endswith("_" + material):
            motif = leaf[:-len(material)-1]
        elif "_" + material + "_" in leaf:
            motif = leaf.replace("_" + material + "_", "_")
        else:
            return None
    elif ns == "rechiseled":
        if "/" in rest:
            return None
        material = next((m for m in materials if rest.startswith(m + "_")), None)
        if not material:
            return None
        motif = rest[len(material)+1:]
    else:
        return None
    return material, MOTIFS.get(motif)

def build_aliases(mod_assets, sources, source_origins):
    by_path = source_index(sources)
    target_pngs = {n for n in mod_assets if split_resource(n)}
    exact_covered = target_pngs & sources.keys()
    # Fingerprints of the original mod PNG, not of the reskinned donor.
    fingerprints = collections.defaultdict(list)
    for name in exact_covered:
        if (atlas_resource(name) and not special(name) and meaningful(split_resource(name)[1])
                and sources[name] != mod_assets[name]):
            fingerprint = mod_assets[name]
            if fingerprint[1] and fingerprint[0] > 100:
                fingerprints[tuple(fingerprint)].append(name)
    wood = collections.defaultdict(list)
    chisel_materials = set()
    for name in sources:
        if not atlas_resource(name):
            continue
        ns, path = split_resource(name)
        key = wood_key(path)
        if key:
            wood[ns, key].append(name)
        if ns == "chisel" and path.count("/") == 2:
            chisel_materials.add(path.split("/")[2])
    chisel_materials = sorted(chisel_materials, key=lambda s: (-len(s), s))
    results = []
    rejected = collections.Counter()
    for target in sorted(target_pngs - exact_covered):
        ns, path = split_resource(target)
        if ns == "minecraft" or not atlas_resource(target):
            rejected["outside standard block/item atlas"] += 1
            continue
        if special(target):
            rejected["special layout, tint layer, CTM or effect"] += 1
            continue

        def eligible(source):
            return (source != target and not special(source) and sources[source] != mod_assets.get(source)
                    and mcmeta_compatible(
                target, source, mod_assets, sources))

        # Identical original PNG + compatible metadata; additionally reject
        # ambiguous identical originals mapped to different donor artwork.
        candidates = [n for n in fingerprints.get(tuple(mod_assets[target]), [])
                      if eligible(n) and path_key(split_resource(n)[1]).split("/")[0] ==
                      path_key(path).split("/")[0]]
        source = pick_unique(candidates, sources)
        tier, rule = "exact", "same original PNG (size and CRC32)"
        if source is None and candidates:
            # A shared name gives a deterministic, meaningful tie-break only
            # when the competing artwork is identical at that name.
            source = pick_unique([n for n in candidates if path_key(split_resource(n)[1]) ==
                                  path_key(path)], sources)

        if source is None:
            # Intentionally keep names-only matching in a separate trial pack.
            tier, rule = "trial", "related namespace, same full texture path"
            if meaningful(path):
                domains = RELATED.get(ns, [])
                for donor in domains:
                    candidates = [n for n in by_path.get((donor, path_key(path)), []) if eligible(n)]
                    source = pick_unique(candidates, sources)
                    if source:
                        break

        if source is None:
            # Exact material identifier, never substitute another metal/ore/colour.
            key = path_key(path)
            if key.count("/") == 1 and MATERIAL.fullmatch(key.split("/")[1]):
                for donor in ("alltheores", "minecraft", "silentgems", "mekanism", "create", "immersiveengineering"):
                    candidates = [n for n in by_path.get((donor, key), []) if eligible(n)]
                    source = pick_unique(candidates, sources)
                    if source:
                        tier, rule = "trial", "same material and form"
                        break

        if source is None and ns in ("productivetrees", "natures_spirit"):
            key = wood_key(path)
            if key:
                for donor in RELATED[ns]:
                    source = pick_unique([n for n in wood.get((donor, key), []) if eligible(n)], sources)
                    if source:
                        tier, rule = "trial", "same wood species and face"
                        break

        if source is None and ns == "silentgear":
            # Wool-like fluffy blocks: preserve the exact dye colour.
            match = re.fullmatch(r"block/([a-z_]+)_fluffy_block", path)
            if match and match[1] in COLORS:
                candidates = by_path.get(("minecraft", "block/" + match[1] + "_wool"), [])
                source = pick_unique([n for n in candidates if eligible(n)], sources)
                if source:
                    tier, rule = "trial", "same dye colour, wool-like block"

        if source is None and ns in ("chipped", "rechiseled"):
            key = motif_key(ns, path, chisel_materials)
            if key and key[1]:
                material, motif = key
                candidates = by_path.get(("chisel", "block/" + motif + "/" + material), [])
                source = pick_unique([n for n in candidates if eligible(n)], sources)
                if source:
                    tier, rule = "trial", "same material, corresponding decorative motif"
        if source:
            results.append({"target": target, "source": source, "tier": tier,
                            "rule": rule, "source_pack": source_origins[source]})
        else:
            rejected["no unambiguous candidate"] += 1
    return results, exact_covered, rejected

# Legacy packs must NOT be enabled directly in 1.21.1. Their legacy models,
# blockstates and resource names can break modern content. Map only selected
# original PNGs into a private, isolated local donor namespace.
LEGACY_RESOURCE = re.compile(r"^assets/([a-z0-9_.-]+)/textures/(blocks?|items?)/(.+)\.png$")
LEGACY_ALLOWED = {
    "tinker", "tconstruct", "tinkersconstruct", "extrautils", "extrautils2", "extrautilities",
    "forestry", "bibliocraft", "cfm", "mrcrayfishfurniture", "furniture", "thermalfoundation",
    "thermalexpansion", "tfc", "gregtech", "chisel", "xtones", "ztones", "apotheosis",
    "harvestcraft", "ic2",
}

def snake(text):
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", text)
    return re.sub(r"[^a-z0-9_/]+", "_", text.lower()).strip("_")

def legacy_keys(ns, category, rest):
    category = {"blocks": "block", "items": "item"}.get(category, category)
    normal = snake(rest)
    if not normal:
        return []
    keys = [category + "/" + normal]
    # Explicit old Forestry species naming convention: bark, heart, planks, sapling.
    if ns == "forestry" and category == "block":
        match = re.fullmatch(r"wood/(bark|heart|planks)\.([a-z_]+)", rest, flags=re.I)
        if match:
            form = {"bark": "log", "heart": "log_top", "planks": "planks"}[match[1].lower()]
            keys.append("block/" + form + "/" + match[2].lower())
        match = re.fullmatch(r"germlings/sapling\.tree([A-Za-z]+)", rest)
        if match:
            keys.append("block/sapling/" + snake(match[1]))
    if ns == "tfc":
        match = re.fullmatch(r"wood/(log|log_top|planks|leaves|sapling|trapdoor)/([a-z_]+)", normal)
        if match:
            keys.append("block/" + match[1] + "/" + match[2])
        match = re.fullmatch(r"wood/door/(lower|upper)/([a-z_]+)", normal)
        if match:
            keys.append("block/door/" + match[2] + ("_bottom" if match[1] == "lower" else "_top"))
    if ns == "thermalfoundation":
        match = re.fullmatch(r"(?:material|ore|storage)/(dust|ingot|nugget|gear|plate|ore|block|"
                             r"crystal|gem|rod)_([a-z0-9_]+)",
                             normal)
        if match:
            keys.append(category + "/" + match[2] + "_" + match[1])
    if ns in ("tinker", "tconstruct", "tinkersconstruct"):
        if rest in ("parts/_binding", "parts/_rod"):
            keys.append("item/part/" + rest.split("/_")[1])
        match = re.fullmatch(r"materials/material_([a-z]+?)(?:_)?(ingot|dust|nugget|gem|crystal)", normal)
        if match:
            keys.append("item/" + match[1] + "_" + match[2])
    # Exact legacy names with underscores/camel case normalised, no broad basename matching.
    if ns in ("extrautils", "extrautils2", "extrautilities"):
        # Old connected sheets and models have incompatible layouts, so only use
        # standalone sprites, never a connected-texture fragment or sheet.
        if "/" not in normal and meaningful(normal):
            keys.append(category + "/" + normal.replace("_", ""))
    return keys

def build_legacy_aliases(mod_assets, active_sources, prior, donor_paths, output, resolution, stage):
    records = {}
    key_index = collections.defaultdict(list)
    wood_index = collections.defaultdict(list)
    donor_order = sorted(donor_paths, key=lambda p: p.name)
    for file in donor_order:
        digest = hashlib.sha256()
        with file.open("rb") as reader:
            for chunk in iter(lambda: reader.read(1024 * 1024), b""):
                digest.update(chunk)
        file_id = digest.hexdigest()[:12]
        with zipfile.ZipFile(file) as archive:
            members = set(archive.namelist())
            for entry in archive.infolist():
                match = LEGACY_RESOURCE.fullmatch(entry.filename)
                if not match or entry.filename + ".mcmeta" in members:
                    continue
                ns, category, rest = match.groups()
                if ns not in LEGACY_ALLOWED or ".." in rest.split("/"):
                    continue
                if any(k in rest.lower() for k in ("connectedtexture", "-ctm", "/ctm/", "overlay", "mask", "palette")):
                    continue
                if not rest or entry.file_size <= 100:
                    continue
                for key in legacy_keys(ns, category, rest):
                    # Use a safe, collision-resistant sprite identifier. This is
                    # a reference to an original file, not a generated texture.
                    entry_token = hashlib.sha256(entry.filename.encode()).hexdigest()[:20]
                    staged = f"assets/scatternauts_legacy/textures/block/{file_id}/{ns}/{entry_token}.png"
                    row = {"source": staged, "archive": file.name, "archive_path": str(file),
                           "member": entry.filename, "crc32": f"{entry.CRC:08x}",
                           "size": entry.file_size, "archive_sha256": digest.hexdigest()}
                    records[staged] = row
                    key_index[ns, key].append(staged)
                    w = wood_key(key)
                    if w:
                        wood_index[ns, w].append(staged)
    def unique(values):
        distinct = set(values)
        if len({(records[x]["crc32"], records[x]["size"]) for x in distinct}) != 1:
            return None
        return sorted(distinct)[0] if distinct else None
    covered = set(active_sources) | {row["target"] for row in prior}
    legacy = []
    for target in sorted(mod_assets):
        if target in covered or not atlas_resource(target) or special(target):
            continue
        if target + ".mcmeta" in mod_assets:
            continue
        ns, path = split_resource(target)
        key = path_key(path)
        source = None
        route = "legacy donor, related namespace and normalised path"
        domains = list(dict.fromkeys([ns] + RELATED.get(ns, [])))
        if ns == "silentgear":
            domains += ["tinker", "thermalfoundation"]
        if ns in ("productivetrees", "natures_spirit"):
            domains += ["tfc", "forestry"]
        if ns in ("modern_industrialization", "extended_industrialization", "oritech"):
            domains += ["thermalfoundation", "thermalexpansion", "ic2"]
        if meaningful(key) or (ns == "silentgear" and key in ("item/part/rod", "item/part/binding")):
            for donor in domains:
                source = unique(key_index.get((donor, key), []))
                if not source and donor in ("extrautils", "extrautils2", "extrautilities") and key.count("/") == 1:
                    source = unique(key_index.get((donor, key.replace("_", "")), []))
                if source:
                    break
        if source is None and ns in ("productivetrees", "natures_spirit"):
            w = wood_key(key)
            if w:
                for donor in ("forestry", "tfc"):
                    source = unique(wood_index.get((donor, w), []))
                    if source:
                        route = "legacy donor, exact wood species and face"
                        break
        if source:
            details = records[source]
            legacy.append({"target": target, "source": source, "tier": "legacy-trial",
                           "rule": route, "source_pack": details["archive"],
                           "original_member": details["member"]})
    used = sorted({row["source"] for row in legacy})
    plan = [{k: v for k, v in records[n].items() if k != "archive_path"} for n in used]
    stem = f"Scatternauts-BDcraft-Remap-{resolution}x"
    (output / f"Legacy-Donor-Plan-{resolution}x.json").write_text(json.dumps(plan, indent=2))
    with (output / f"Legacy-Mappings-{resolution}x.csv").open("w", newline="", encoding="utf-8") as f:
        fields = ["tier", "rule", "target", "source", "source_pack", "original_member"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(legacy)
    if stage:
        # Only the end user's own copy of the selected original bytes is staged.
        # No conversion, recolouring, resampling, compositing or new images.
        pack = output / f"{stem}-Private-Donor-Assets.zip"
        with zipfile.ZipFile(pack, "w", compression=zipfile.ZIP_STORED) as out:
            out.writestr("pack.mcmeta", json.dumps({"pack": {"pack_format": 34,
                                                            "description": "Local original donor PNGs"}}))
            grouped = collections.defaultdict(list)
            for name in used:
                grouped[records[name]["archive_path"]].append(name)
            for filename, names in grouped.items():
                with zipfile.ZipFile(filename) as donor:
                    for name in names:
                        row = records[name]
                        original = donor.read(row["member"])
                        assert original.startswith(b"\x89PNG\r\n\x1a\n"), row["member"]
                        out.writestr(name, original)
        with zipfile.ZipFile(pack) as out:
            assert out.testzip() is None
            for name in used:
                assert f"{out.getinfo(name).CRC:08x}" == records[name]["crc32"]
                assert out.getinfo(name).file_size == records[name]["size"]
    return legacy, len(used)

