"""Curated rules for static sprites. Input PNGs are opaque files throughout this process."""
from collections import Counter, defaultdict
from hashlib import sha256
import csv
import json
import re
import zipfile
import zlib

from . import General
from . import Chipped, Flora, Furnishings, Heritage, Industry, Rechiseled

RULES = (Chipped, Flora, Furnishings, Heritage, Industry, Rechiseled)
DONOR_MEMBER = re.compile(r"assets/[a-z0-9_.-]+/textures/(?:blocks?|items?)/[^\\]+\.png")
STAGED = "assets/scatternauts_donor/textures/sources/"


def static_path(path, entries):
    if not DONOR_MEMBER.fullmatch(path) or path + ".mcmeta" in entries:
        return False
    parts = path.lower().split("/")
    if any(part in ("", ".", "..", "ctm", "temp", ".new", "connected", "palette") for part in parts):
        return False
    stem = parts[-1][:-4]
    return not (stem.endswith(("_n", "_s", "_e", "_r", "_h", "_connected", "-ctm"))
                or re.search(r"(?:^|_)(?:mask|overlay|emissive|placeholder|specular|normal|roughness)(?:_|$)", stem))


def catalogue(archives, active, originals):
    paths = {}
    for archive_path in archives:
        with zipfile.ZipFile(archive_path) as archive:
            entries = General.archive_assets(archive)
        for name, value in entries.items():
            if name in active or name in paths or value == originals.get(name):
                continue
            if static_path(name, entries):
                paths[name] = archive_path
    return paths


def expand(originals, active, origins, archives, covered, mode):
    """Return new aliases and a map of staged names to unchanged bytes. Never overwrite the existing stack."""
    external = catalogue(archives, active, originals)
    sources = {name for name in active if General.split_resource(name) and static_path(name, active)
               and active[name] != originals.get(name)}
    sources.update(external)
    targets = {path for path in originals if path not in covered and path not in active
               and General.atlas_resource(path) and static_path(path, originals)}
    rows = {}
    selected = defaultdict(dict)

    def record(target, source, rule, confidence):
        if target not in targets or source not in sources or target in rows:
            return
        if confidence == "trial" and mode not in ("wide", "all"):
            return
        if confidence not in ("standard", "trial"):
            raise ValueError("Unrecognized confidence: " + confidence)
        if source in external:
            archive_path = external[source]
            key = sha256((archive_path.name + "/" + source).encode("utf-8")).hexdigest()[:32]
            staged = STAGED + key + ".png"
            selected[archive_path][source] = staged
            pack = archive_path.name
        else:
            pack = origins[source]
            staged = source
        rows[target] = dict(target=target, source=staged, rule=rule, tier="expanded-" + confidence,
                            source_pack=pack, original_member=source)

    for path in sorted(targets.intersection(external)):
        record(path, path, "Same namespace and path in an isolated donor", "standard")
    candidates = [row for module in RULES for row in module.propose(targets - rows.keys(), sources)]
    for row in sorted(candidates, key=lambda item: item[3] != "standard"):
        record(*row)
    staged_files = {}
    for file, selections in selected.items():
        with zipfile.ZipFile(file) as archive:
            for original, staged in sorted(selections.items()):
                data = archive.read(original)
                if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError(f"Invalid donor member in {file.name}: {original}")
                if staged in staged_files:
                    raise ValueError("Duplicate private donor member: " + staged)
                staged_files[staged] = data
    return list(rows.values()), staged_files


def counts(originals, active, records):
    targets = {path for path in originals if path.startswith("assets/") and "/textures/" in path
               and path.endswith(".png") and not path.startswith("assets/minecraft/")}
    direct = targets.intersection(active)
    aliases = {row["target"] for row in records if row["target"] in targets} - direct
    missing = targets - direct - aliases
    unchanged = {path for path in direct if active[path] == originals[path]}
    hidden = {row["target"] for row in records if row["source"] == "assets/silentgear/textures/item/blank.png"}
    by_namespace = defaultdict(Counter)
    for name, items in (("total", targets), ("direct", direct), ("same_fingerprint", unchanged),
                        ("aliases", aliases), ("transparent", hidden), ("missing", missing)):
        for item in items:
            by_namespace[item.split("/")[1]][name] += 1
    result = dict(total=len(targets), direct=len(direct), same_fingerprint=len(unchanged), aliases=len(aliases),
                  transparent=len(hidden), missing=len(missing))
    return result, by_namespace, missing


def audit(folder, totals, by_namespace, missing, detail):
    for key in ("model_covered", "partial", "referenced", "unverified", "no_model_evidence"):
        for name, values in by_namespace.items():
            values[key] = detail[name][key]
        totals[key] = sum(values[key] for values in by_namespace.values())
    totals["remaining"] = totals["missing"] - totals["model_covered"]
    for values in by_namespace.values():
        values["remaining"] = values["missing"] - values["model_covered"]
    with (folder / "Coverage.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["namespace", *totals])
        for namespace in sorted(by_namespace, key=lambda key: (-by_namespace[key]["remaining"], key)):
            writer.writerow([namespace, *(by_namespace[namespace][key] for key in totals)])
    with (folder / "Unmatched.txt").open("w", encoding="utf-8") as handle:
        for name in sorted(missing):
            handle.write(name + "\n")
    return totals


def matches_member(archive, path, provided):
    entry = archive.getinfo(path)
    return provided.get(path) == [entry.file_size, f"{entry.CRC:08x}"]


def flat_variants(mod_archives, provided, covered):
    """Disable Athena only for known cube_all variants with a replacement for their ordinary face."""
    result = {}
    prefixes = ("assets/chipped/blockstates/", "assets/chisel/blockstates/")
    for file in mod_archives:
        with zipfile.ZipFile(file) as archive:
            for name in archive.namelist():
                if not name.startswith(prefixes) or not name.endswith(".json"):
                    continue
                namespace = name.split("/")[1]
                override = name.replace("/blockstates/", "/athena/")
                if override in provided or override in archive.NameToInfo:
                    continue
                state = json.loads(archive.read(name))
                if state.get("athena:loader") not in {"athena:ctm", "athena:giant"}:
                    continue
                variants = state.get("variants", {})
                if set(variants) != {""} or "multipart" in state or not isinstance(variants[""], dict):
                    continue
                model = variants[""].get("model", "")
                if not model.startswith(namespace + ":block/") or ".." in model:
                    continue
                if name in provided and not matches_member(archive, name, provided):
                    # ATM10 supplies plain blockstates. Athena can still find the underlying mod's CTM.
                    simple = ('{\n  "variants": {\n    "": { "model": "' + model + '" }\n  }\n}').encode("ascii")
                    if namespace != "chisel" or provided[name] != [len(simple), f"{zlib.crc32(simple):08x}"]:
                        continue
                path = f"assets/{namespace}/models/" + model.split(":")[1] + ".json"
                if path not in archive.NameToInfo or path in provided and not matches_member(archive, path, provided):
                    continue
                description = json.loads(archive.read(path))
                if description.get("parent") not in {"block/cube_all", "minecraft:block/cube_all"}:
                    continue
                sprite = description.get("textures", {}).get("all")
                refs = state.get("ctm_textures", {})
                if sprite not in covered or namespace == "chipped" and sprite != refs.get("particle"):
                    continue
                if any(("assets/" + ref.replace(":", "/textures/", 1) + ".png") in provided
                       for ref in refs.values() if isinstance(ref, str) and ref != sprite):
                    continue
                # An explicit empty Athena definition suppresses the fallback search in lower-priority packs.
                result[override] = b"{}"
    return result
