"""Build Scatternauts client resource packs from a live Prism instance. Python 3.10+."""
import argparse
import collections
import concurrent.futures
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
import urllib.request
import zipfile

from Remaps import ArsArmor, AtlasSharing, BeeTint, Geometry, ModelAudit, ModelRules, NativeModels
from Remaps import RuntimeTextures, SpriteSheets
from Remaps import Expansion as expansion
from Remaps import General as general
from Remaps import Inventory as inventory
from Remaps import PlainModels, Connected, Extensive, Gardens, Masonry, Interiors, Festive, OtherAtlases

ROOT = Path(__file__).resolve().parent
PACK_FORMAT = 34
DONOR_PREFIX = "Scatternauts-BDcraft-Donors-"
REMIX_PREFIX = "Scatternauts-BDcraft-Remap-"
SOURCES = json.loads((ROOT / "Sources.json").read_text(encoding="utf-8"))
PROFILES = json.loads((ROOT / "Profiles.json").read_text(encoding="utf-8"))
SILENT_GEAR = json.loads((ROOT / "Remaps" / "SilentGear.json").read_text(encoding="utf-8"))


def read_archive(path):
    with zipfile.ZipFile(path) as archive:
        metadata = json.loads(archive.read("pack.mcmeta").decode("utf-8-sig"))["pack"]
        assets = general.archive_assets(archive)
        for entry in archive.infolist():
            name = entry.filename
            if ModelAudit.relevant(name):
                assets[name] = [entry.file_size, f"{entry.CRC:08x}"]
        return assets, metadata


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def verified(path, source):
    return (path.is_file() and path.stat().st_size == source["size"]
            and digest(path) == source["sha256"])


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def default_instance():
    appdata = os.environ.get("APPDATA")
    if appdata:
        return Path(appdata) / "PrismLauncher" / "instances" / "Scatternauts - Development" / "minecraft"
    return None


def resolve_instance(path):
    if path is None:
        path = default_instance()
    if path and not (path / "mods").is_dir() and (path / "minecraft" / "mods").is_dir():
        path = path / "minecraft"
    if path is None or not (path / "mods").is_dir() or not (path / "resourcepacks").is_dir():
        raise ValueError("Give --instance the Prism minecraft directory containing mods and resourcepacks.")
    return path.resolve()


def select_patches(resolution):
    selected = []
    for name, variants in SOURCES["patches"].items():
        preferred_revision = max(item["release_priority"] for item in variants)
        variants = [item for item in variants if item["release_priority"] == preferred_revision]
        # Exactly one version per upstream patch. At most the requested resolution if possible.
        # A larger version is chosen only if no equal or smaller one exists.
        def rank(item):
            size = item["resolution"]
            if size == 0 or size == resolution:
                return (0, 0)
            if size < resolution:
                return (1, resolution - size)
            return (2, size - resolution)
        item = min(variants, key=rank).copy()
        item["group"] = name
        selected.append(item)
    return sorted(selected, key=lambda item: (not item["legacy"], item["group"].casefold()))


def select_donors(resolution, mode):
    if mode == "exact":
        return []
    selected = list(SOURCES["donors"])
    for group in SOURCES["additional_donors"].values():
        candidates = [entry for entry in group if resolution in entry["profiles"].get(mode, [])]
        if len(candidates) > 1:
            raise ValueError("More than one variant of an additional donor selected.")
        selected.extend(candidates)
    return selected


def locate_baseline(instance, profile):
    plans = []
    missing = []
    for name in profile["base"] + profile["overrides"] + [profile["gui"]]:
        candidates = [instance / "resourcepacks" / name, ROOT.parent / name, ROOT / name]
        found = next((candidate for candidate in candidates if candidate.is_file()), None)
        if found is None and "All The Mods 10" in name:
            resolution = profile["resolution"]
            pattern = re.compile(rf"\[{resolution}x\]\s*All The Mods 10.*?PureBDCraft.*?1\.21(?:\.1)?\.zip",
                                 re.IGNORECASE)
            matches = [candidate for candidate in (instance / "resourcepacks").iterdir()
                       if candidate.is_file() and pattern.fullmatch(candidate.name)]
            if len(matches) == 1:
                found = matches[0]
            elif len(matches) > 1:
                raise ValueError(f"Multiple matching {resolution}x ATM10 packs: {matches}")
        if found is None:
            missing.append(name)
        else:
            plans.append(found)
    if missing:
        raise FileNotFoundError("Missing local baseline packs (see README):\n  " + "\n  ".join(missing))
    return plans


def stage_source(source, cache, instance, bundle, offline):
    target = cache / source["id"] / source["filename"]
    target.parent.mkdir(parents=True, exist_ok=True)
    if verified(target, source):
        print(f"Cached: {source['filename']}", flush=True)
        return target
    candidates = [instance / "resourcepacks" / source["filename"],
                  ROOT / "Donors" / source["filename"],
                  ROOT.parent / "Donors" / source["filename"],
                  ROOT / source["filename"], ROOT.parent / source["filename"],
                  cache / source["filename"]]
    partial = target.with_suffix(target.suffix + ".partial")
    try:
        for candidate in candidates:
            if verified(candidate, source):
                shutil.copyfile(candidate, partial)
                if not verified(partial, source):
                    raise ValueError(f"Local source changed while copying: {candidate}")
                os.replace(partial, target)
                print(f"Reused: {source['filename']}", flush=True)
                return target
        if bundle and source.get("old_bundle_member"):
            with zipfile.ZipFile(bundle) as outer:
                member = source["old_bundle_member"]
                if member in outer.namelist():
                    with outer.open(member) as reader, partial.open("wb") as writer:
                        shutil.copyfileobj(reader, writer, 1024 * 1024)
                    if not verified(partial, source):
                        raise ValueError(f"Incorrect original bytes in {bundle}: {member}")
                    os.replace(partial, target)
                    print(f"Imported: {source['filename']}", flush=True)
                    return target
        if offline:
            raise FileNotFoundError(f"Offline cache missing {source['filename']} ({source['id']})")
        # Public CDN URLs only. A blocked or changed URL is an explicit failure, never a guessed update.
        request = urllib.request.Request(source["url"], headers={"User-Agent": "Scatternauts-ResourceBuilder/1.3"})
        print(f"Downloading: {source['filename']}", flush=True)
        last = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=90) as reader, partial.open("wb") as writer:
                    total = 0
                    while True:
                        chunk = reader.read(1024 * 1024)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > source["size"]:
                            raise ValueError("Download exceeded expected size.")
                        writer.write(chunk)
                if not verified(partial, source):
                    raise ValueError("Downloaded file does not match pinned size and SHA-256.")
                with zipfile.ZipFile(partial) as archive:
                    if not archive.namelist():
                        raise ValueError("Empty ZIP.")
                os.replace(partial, target)
                print(f"Verified: {source['filename']}", flush=True)
                return target
            except (OSError, ValueError, zipfile.BadZipFile) as error:
                last = error
                partial.unlink(missing_ok=True)
                if attempt < 2:
                    time.sleep(2 ** attempt)
        raise RuntimeError(f"Cannot retrieve {source['filename']}: {last}\n"
                           f"URL: {source['url']}\n"
                           f"Manually place the exact original file at {target} and retry.")
    finally:
        partial.unlink(missing_ok=True)


def acquire(sources, cache, instance, bundle, offline):
    if not sources:
        return []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as worker:
        jobs = [worker.submit(stage_source, source, cache, instance, bundle, offline) for source in sources]
        return [job.result() for job in jobs]


def load_vanilla_models(path, source):
    """Accept original model bytes from a local client JAR, even if other entries differ."""
    models = {}
    with zipfile.ZipFile(path) as archive:
        for member, record in source["models"].items():
            contents = archive.read(member)
            if hashlib.sha256(contents).hexdigest() != record["sha256"]:
                raise ValueError(f"Unexpected vanilla model bytes: {member} in {path}")
            models[member] = contents
    return models


def compatibility_models(instance, cache, offline, explicit_client):
    source = SOURCES["vanilla_client"]
    version = source["version"]
    if explicit_client is not None:
        models = load_vanilla_models(explicit_client, source)
        print(f"Verified vanilla compatibility models: {explicit_client}", flush=True)
        return models

    # Prism keeps version-specific client libraries in its shared launcher tree.
    # Look only in expected version-specific directories near the chosen instance.
    candidates = []
    for root in [instance, *list(instance.parents)[:4]]:
        candidates.append(root / "versions" / version / f"{version}.jar")
        candidates.append(root / "libraries" / "com" / "mojang" / "minecraft" / version / source["filename"])
        candidates.extend(sorted((root / "libraries" / "com" / "mojang" / "minecraft" / version).glob("*.jar")))
        candidates.extend(sorted((root / "libraries" / "net" / "minecraft" / "client" / version).glob("*.jar")))
    for path in dict.fromkeys(candidates):
        if not path.is_file():
            continue
        try:
            models = load_vanilla_models(path, source)
        except (OSError, KeyError, ValueError, zipfile.BadZipFile):
            continue
        print(f"Verified vanilla compatibility models from installed client: {path}", flush=True)
        return models

    # Keep the fallback client archive in the same private, verified download cache.
    try:
        path = stage_source(source, cache, instance, None, offline)
        return load_vanilla_models(path, source)
    except (OSError, RuntimeError, ValueError, KeyError, zipfile.BadZipFile) as error:
        raise RuntimeError("Cannot obtain the original Minecraft 1.21.1 compatibility model. "
                           "Specify --vanilla-client with the local client JAR. " + str(error)) from error


def scan_mods(instance):
    mod_assets = {}
    jars = sorted((instance / "mods").glob("*.jar"))
    if not jars:
        raise ValueError("No active mod JARs in the instance.")
    for path in jars:
        result = inventory.collect(path, nested=True)
        errors = result.get("errors", [])
        if errors:
            raise ValueError(f"Failed scanning {path.name}: {errors}")
        mod_assets.update(general.flatten(result))
    # KubeJS local assets are targets, not approved artwork donors.
    if (instance / "kubejs" / "assets").is_dir():
        mod_assets.update(inventory.directory_inventory(instance / "kubejs")["assets"])
    return {name: value for name, value in mod_assets.items() if not name.startswith("assets/minecraft/")}


def texture_path(resource):
    namespace, path = resource.split(":", 1)
    result = f"assets/{namespace}/textures/{path}.png"
    if not general.split_resource(result):
        raise ValueError(f"Invalid resource identifier: {resource}")
    return result


def convert_alias(row):
    return {"type": "minecraft:single", "resource": general.sprite_name(row["source"]),
            "sprite": general.sprite_name(row["target"])}


def write_member(archive, name, contents):
    # Stable timestamps make a repeated build a no-op for refresh and AutoModpack.
    archive.writestr(zipfile.ZipInfo(name), contents, compress_type=archive.compression)


def acquire_extended(resolution, cache, instance, bundle, offline):
    entries = [item for item in SOURCES["extended_donors"] if resolution in item["profiles"]]
    available, omitted = [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as worker:
        jobs = [worker.submit(stage_source, entry, cache, instance, bundle, offline) for entry in entries]
        for job, entry in zip(jobs, entries):
            try:
                available.append((job.result(), entry))
            except (RuntimeError, OSError, ValueError, zipfile.BadZipFile) as error:
                omitted.append({"filename": entry["filename"], "error": str(error)})
                print(f"Skipped optional source {entry['filename']}: {error}", file=sys.stderr)
    return available, omitted


def atlas_entries(aliases, records):
    result, groups = [], collections.defaultdict(list)
    for sprite in sorted(aliases):
        entry = aliases[sprite]
        rect = records[sprite].get("region")
        if rect is None:
            result.append(entry)
            continue
        dx, dy = rect["divisor_x"], rect["divisor_y"]
        if not (0 <= rect["x"] < dx and 0 <= rect["y"] < dy and rect["width"] == rect["height"] == 1):
            raise ValueError(f"Invalid atlas rectangle: {rect}")
        groups[entry["resource"], dx, dy].append(dict(sprite=sprite, x=rect["x"], y=rect["y"], width=1, height=1))
    for (resource, dx, dy), regions in sorted(groups.items()):
        result.append(dict(type="minecraft:unstitch", resource=resource, divisor_x=dx, divisor_y=dy, regions=regions))
    return result


def compile_remaps(mod_assets, pack_assets, donor_paths, resolution, mode, scratch, destination,
                   vanilla_models, donor_destination, flat_archives=(), model_archives=(),
                   extended=(), use_flat=True, stack=(), originals=None, pack_models=None, flat_fusion=False,
                   sidecars=None, jars=(), use_runtime=True, geometry_mode="off", gui_mode="all",
                   atlas_sharing="off", instance=None):
    sources, origins = {}, {}
    for label, assets in pack_assets:
        sources.update(assets)
        origins.update({name: label for name in assets})
    candidates, direct, rejected = general.build_aliases(mod_assets, sources, origins)
    rows = [row for row in candidates if mode != "exact" or row["tier"] == "exact"]
    aliases = {general.sprite_name(row["target"]): convert_alias(row) for row in rows}
    records = {general.sprite_name(row["target"]): dict(row) for row in rows}
    staged = {}
    warnings = []
    if mode != "exact":
        legacy, _ = general.build_legacy_aliases(mod_assets, sources, rows, donor_paths[:2],
                                                  scratch, resolution, True)
        for row in legacy:
            mapping = convert_alias(row)
            aliases[mapping["sprite"]] = mapping
            records[mapping["sprite"]] = dict(row)
        legacy_pack = scratch / f"{REMIX_PREFIX}{resolution}x-Private-Donor-Assets.zip"
        with zipfile.ZipFile(legacy_pack) as archive:
            for name in archive.namelist():
                if name.endswith(".png"):
                    staged[name] = archive.read(name)
        # Do not add Silent Gear mappings to an instance where Silent Gear is absent.
        if any(name.startswith("assets/silentgear/") for name in mod_assets):
            donor = next(path for path in donor_paths if path.name == SILENT_GEAR["archive"])
            tiers = ["Core"]
            if mode in ("all", "max"):
                tiers += ["Binding-Trial", "Ranged-Trial", "Additional-Trial"]
            with zipfile.ZipFile(donor) as archive:
                for tier in tiers:
                    sets = collections.defaultdict(list)
                    for mapping in SILENT_GEAR["tiers"][tier]:
                        sets[mapping["sprite"].split("/")[1]].append(mapping)
                    complete = []
                    for tool, group in sets.items():
                        members = {texture_path(entry["sprite"]) for entry in group}
                        if members - mod_assets.keys() or members.intersection(sources):
                            warnings.append(f"Silent Gear {tool} has missing or overridden layers. Skipped set.")
                            continue
                        complete.extend(group)
                    for mapping in complete:
                        target = texture_path(mapping["sprite"])
                        source = mapping["resource"]
                        source_path = texture_path(source)
                        if source in SILENT_GEAR["sources"]:
                            info = SILENT_GEAR["sources"][source]
                            data = archive.read(info["member"])
                            if (len(data) != info["size"] or
                                    hashlib.sha256(data).hexdigest() != info["sha256"]):
                                raise ValueError(f"Donor member hash mismatch: {info['member']}")
                            staged[source_path] = data
                        elif source_path not in mod_assets and source_path not in sources:
                            raise ValueError(f"Missing Silent Gear fallback: {source}")
                        aliases[mapping["sprite"]] = dict(mapping)
                        records[mapping["sprite"]] = {"tier": f"silentgear-{tier.lower()}",
                            "rule": "coherent Tinkers donor set", "target": target, "source": source_path,
                            "source_pack": donor.name if source in SILENT_GEAR["sources"] else "Silent Gear JAR"}
        enhanced, extra_staged = expansion.expand(
            mod_assets, sources, origins, donor_paths[2:] + donor_paths[:2],
            {row["target"] for row in records.values()}, "all" if mode == "max" else mode)
        staged.update(extra_staged)
        for row in enhanced:
            mapping = convert_alias(row)
            aliases[mapping["sprite"]] = mapping
            records[mapping["sprite"]] = row

        if mode == "max":
            libraries = list(extended) + [(p, {}) for p in donor_paths[2:] + donor_paths[:2]]
            additions, historical_files = Extensive.generate(mod_assets, sources, origins, libraries,
                                                      list(records.values()), flat_archives)
            staged.update(historical_files)
            for row in additions:
                mapping = convert_alias(row)
                key = mapping["sprite"]
                if key in aliases or row["target"] in sources:
                    raise ValueError(f"Unexpected alias collision: {key}")
                aliases[key] = mapping
                records[key] = row

    # Keep only staged files referenced by the final aliases, including SG overrides.
    needed = {texture_path(mapping["resource"]) for mapping in aliases.values()}
    staged = {name: data for name, data in staged.items() if name in needed}
    for mapping in aliases.values():
        source = texture_path(mapping["resource"])
        target = texture_path(mapping["sprite"])
        if target not in mod_assets or source not in sources and source not in staged and source not in mod_assets:
            raise ValueError(f"Unresolved alias: {mapping}")
    # Historical art is only exposed through named aliases. Exclude it from automatic atlas directory scans.
    private = {}
    for sprite, mapping in aliases.items():
        old_path = texture_path(mapping["resource"])
        if old_path not in staged:
            continue
        contents = staged[old_path]
        new_path = expansion.STAGED + hashlib.sha256(contents).hexdigest() + ".png"
        private[new_path] = contents
        previous = mapping["resource"]
        mapping["resource"] = general.sprite_name(new_path)
        row = records[sprite]
        row["source"] = new_path
        if previous in SILENT_GEAR["sources"]:
            row["original_member"] = SILENT_GEAR["sources"][previous]["member"]
    other_rows, atlas_files, loose, runtime, geometry = {}, {}, {}, {}, {}
    if mode == "max":
        other_rows, atlas_files, loose = OtherAtlases.generate(
            mod_assets, sources, origins, stack, extended, use_runtime)
        private.update(loose)
    if mode == "max" and use_runtime:
        reserved = {entry["target"] for entry in records.values()} | set(other_rows) | set(private)
        additions, runtime_files, runtime = RuntimeTextures.generate(
            mod_assets, sources, origins, stack, [path for path, _ in libraries], reserved, sidecars or {})
        for target, row in other_rows.items():
            if target in runtime and target.startswith("assets/forbidden_arcanus/textures/particle/soul_"):
                runtime[target].update(status="new_alias", source_pack=row["source_pack"], member=row["source"],
                                       rule="Whole-frame alias in the normalized soul particle sequence")
        other_rows.update(additions)
        loose.update(runtime_files)
        geometry, armor, matches = ArsArmor.generate(
            jars, mod_assets, sources, reserved | set(additions), stack, libraries)
        loose.update(armor)
        other_rows.update(matches)
        for target, row in matches.items():
            if target in runtime:
                runtime[target].update(status="copied", source_pack=row["source_pack"], member=row["source"],
                                       metadata="plain", rule=row["rule"])
        private.update(loose)
    changes, new_files, adaptations = {}, {}, {}
    if geometry_mode != "off":
        if mode != "max" or not use_runtime:
            raise ValueError("Geometry requires max and runtime remaps.")
        blocked = reserved | set(other_rows) | set(private) | set(geometry)
        changes, new_files, adaptations = Geometry.generate(
            geometry_mode, jars, mod_assets, sources, blocked, stack, [p for p, _ in libraries], runtime)
        for target, row in adaptations.items():
            if row["method"] == "geometry_copy":
                other_rows[target] = row
                loose[target] = new_files[target]
        private.update(new_files)
        geometry.update({name: data for name, data in changes.items() if name.endswith(".geo.json")})
    sheet_audit = {}
    if mode == "max" and use_runtime and gui_mode != "off":
        blocked = reserved | set(other_rows) | set(private) | set(adaptations)
        allocated, sheet_files, sheet_audit = SpriteSheets.generate(
            gui_mode, mod_assets, sources, origins, stack, [p for p, _ in libraries],
            blocked, sidecars or {}, runtime, atlas_files)
        for name, data in sheet_files.items():
            if name in private and private[name] != data:
                raise ValueError("Conflicting sheet source " + name)
            if name.removesuffix(".mcmeta") in allocated:
                loose[name] = data
        private.update(sheet_files)
        other_rows.update(allocated)
    with zipfile.ZipFile(donor_destination, "w", zipfile.ZIP_STORED) as archive:
        write_member(archive, "pack.mcmeta", json.dumps({"pack": {"pack_format": PACK_FORMAT,
                         "description": f"Scatternauts private BDcraft donors ({resolution}x)"}}))
        for name, contents in sorted(private.items()):
            write_member(archive, name, contents)
    with zipfile.ZipFile(donor_destination) as archive:
        if archive.testzip() is not None or any(archive.read(name) != data for name, data in private.items()):
            raise ValueError("Donor pack verification failed.")
    # The output only references physical resources, never a second alias.
    for entry in aliases.values():
        member = texture_path(entry["resource"])
        if member not in sources and member not in private and member not in mod_assets:
            raise ValueError(f"Unresolved final resource: {member}")
    covered = set(aliases) | {general.sprite_name(path) for path in direct if sources[path] != mod_assets[path]}
    flat = expansion.flat_variants(flat_archives, sources, covered) if use_flat else {}
    random_states, native, doors, models, fixes_ctm = {}, set(), {}, {}, {}
    if mode == "max":
        matched_paths = {texture_path(sprite) for sprite in covered}
        random_states, native, fixes_ctm = Connected.restore(flat_archives, sources, matched_paths, records.values())
        for name in native:
            flat.pop(name, None)
        doors = Masonry.door_models(flat_archives, sources, matched_paths)
        for module in (Gardens, Interiors, Festive):
            models.update(module.redirect(mod_assets, sources, list(records.values())))
    plain = {}
    if mode in ("wide", "all", "max") and model_archives:
        available = {path for path in sources if sources[path] != mod_assets.get(path)
                     and expansion.static_path(path, sources)}
        plain = PlainModels.redirect(model_archives, set(sources), available, mode == "max")
    plain_donors = {next(iter(json.loads(content)["textures"].values())) for content in plain.values()}
    art = {path for path in sources if path.endswith(".png") and sources[path] != mod_assets.get(path)}
    art.update(texture_path(key) for key, row in records.items()
               if row["source"] != "assets/silentgear/textures/item/blank.png")
    originals = {} if originals is None else originals
    pack_models = {} if pack_models is None else pack_models
    native_changes = {}
    if mode == "max" and originals:
        native_changes = NativeModels.generate(originals, art, set(sources) | set(fixes_ctm) | set(random_states))
        for name in native_changes:
            if "/athena/" in name:
                native.add(name)
                flat.pop(name, None)
    overrides = native_changes | flat | plain | random_states | doors | models | fixes_ctm
    overrides = {name: data for name, data in overrides.items() if name not in sources or name in random_states}
    model_counts = {}
    if mode == "max" and originals:
        extra, model_counts = ModelRules.generate(originals, art, sources, overrides, plain, flat_fusion, mod_assets)
        overrides.update(extra)
    for name, contents in changes.items():
        if name in overrides or name in vanilla_models:
            raise ValueError("Conflicting generated models at " + name)
        if name not in geometry:
            overrides[name] = contents
    folder = destination.parent.parent
    highest = set()
    if stack and atlas_sharing != "off":
        with zipfile.ZipFile(stack[-1]) as archive:
            highest = set(archive.namelist())
            highest.update(name[name.index("/assets/") + 1:] for name in list(highest)
                           if "/assets/" in name)
            if "assets/minecraft/atlases/blocks.json" in highest:
                raise ValueError("The highest-priority GUI pack supplies a block atlas; "
                                 "use --atlas-sharing off or review that atlas before sharing.")
    historical = AtlasSharing.observed_pixels(
        ROOT.parent / "TestResults" / "Full-ObservedAtlas-v1.7.csv") if resolution == 128 else {}
    atlas_aliases, removed_sprites, overrides, sharing_report = AtlasSharing.share(
        atlas_sharing, aliases, records, originals, pack_models, overrides, highest,
        [*jars, *stack], instance, folder, historical)
    block_sources = AtlasSharing.filters(removed_sprites) + atlas_entries(atlas_aliases, records)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        write_member(archive, "pack.mcmeta", json.dumps({"pack": {"pack_format": PACK_FORMAT,
                         "description": f"Scatternauts consolidated BDcraft remaps ({resolution}x)"}}))
        write_member(archive, "assets/minecraft/atlases/blocks.json",
                         json.dumps({"sources": block_sources}, indent=2))
        for name, contents in sorted(overrides.items()):
            write_member(archive, name, contents)
        for name, contents in sorted(geometry.items()):
            write_member(archive, name, contents)
        for name, contents in sorted(atlas_files.items()):
            write_member(archive, name, contents)
        # Compatibility overrides are independent of the texture-remap mode.
        # Restore the exact native model without modifying any upstream ZIP.
        for name, contents in sorted(vanilla_models.items()):
            write_member(archive, name, contents)
    with zipfile.ZipFile(destination) as archive:
        if archive.testzip() is not None:
            raise ValueError("Generated resource pack failed ZIP integrity check.")
    final_rows = list(records.values()) + list(other_rows.values())
    counts = collections.Counter(row["tier"] for row in final_rows)
    fixes = [{"resource": name, "sha256": hashlib.sha256(contents).hexdigest(),
              "source": "Minecraft 1.21.1 client", "reason": SOURCES["vanilla_client"]["models"][name]["reason"]}
             for name, contents in sorted(vanilla_models.items())]
    folder = destination.parent.parent
    totals, by_namespace, missing = expansion.counts(mod_assets, sources, final_rows)
    if mode == "max" and use_runtime:
        art.update(name for name in runtime_files if name.endswith(".png"))
        art.update(armor)
    art.update(new_files)
    displaced = {k: v for k, v in adaptations.items() if v.get("family") == "CataclysmShields"}
    detail, scan = ModelAudit.audit(folder, originals, pack_models, overrides, mod_assets, sources, art, missing,
                                    displaced)
    ModelAudit.inventory(folder, overrides, vanilla_models)
    expansion.audit(folder, totals, by_namespace, missing, detail)
    report = {"direct_matches": len(direct), "alias_counts": dict(counts), "staged_original_pngs": len(private),
              "atlas_sharing": sharing_report,
              "coverage": totals, "flat_chipped_states": sum("/chipped/" in name for name in flat),
              "flat_chisel_states": sum("/chisel/" in name for name in flat),
              "plain_model_overrides": len(plain), "plain_model_donors": len(plain_donors),
              "native_sets": len(native), "adjusted_sets": len(fixes_ctm),
              "restored_weighted_states": sum("/blockstates/" in path for path in random_states),
              "sheet_regions": sum("region" in row for row in final_rows),
              "chipped_door_models": len(doors), "other_model_redirects": len(models),
              "compatibility_fixes": fixes,
              "warnings": warnings, "rejected_general": dict(rejected)}
    if geometry_mode != "off":
        report["geometry"] = Geometry.audit(folder, geometry_mode, changes, new_files, adaptations, runtime)
    if sheet_audit:
        report["gui_atlas"] = SpriteSheets.report(folder, gui_mode, sheet_audit)
    if runtime:
        report["runtime_textures"] = RuntimeTextures.audit(folder, runtime)
    metadata_count = sum(name.endswith(".png.mcmeta") for name in loose)
    report["staged_original_pngs"] -= metadata_count
    report["loose_overrides"] = len(loose) - metadata_count
    report["loose_metadata"] = metadata_count
    report["paired_geometry"] = sorted(geometry)
    report["connected_role_changes"] = len(native_changes)
    report.update(model_scan=scan, model_rules=model_counts, flat_fusion=flat_fusion,
                  model_overrides=sum("/models/" in name for name in overrides))
    return report, final_rows


def compatible(metadata):
    supported = metadata.get("supported_formats")
    if isinstance(supported, int):
        return supported == PACK_FORMAT
    if isinstance(supported, list) and len(supported) == 2:
        return supported[0] <= PACK_FORMAT <= supported[1]
    if isinstance(supported, dict) and "min_inclusive" in supported and "max_inclusive" in supported:
        return supported["min_inclusive"] <= PACK_FORMAT <= supported["max_inclusive"]
    return metadata.get("pack_format") == PACK_FORMAT


def compact_sources(instance, active):
    """Read local Lite counterparts. Use only static sprites supplied by the paired Full archive."""
    lite = PROFILES["lite"]
    result = []
    for index, name in enumerate(lite["base"] + lite["overrides"]):
        probe = dict(resolution=64, base=[], overrides=[], gui=name)
        try:
            path = locate_baseline(instance, probe)[0]
        except FileNotFoundError:
            continue
        if path == active[index]:
            continue
        result.append((path, dict(compact_base=active[index].name, filename=path.name, sha256=digest(path))))
    if not result:
        raise ValueError("--compact needs at least one matching local Lite pack. See Profiles.json.")
    return result


COMPATIBILITY_PACK = "Scatternauts-Vanilla-Model-Compat.zip"


def gui_model_overrides(gui, vanilla_models, directory):
    """Keep GUI priority intact and resolve only conflicting verified vanilla model paths."""
    conflicts = {}
    with zipfile.ZipFile(gui) as archive:
        for entry in archive.infolist():
            name = entry.filename
            if "/assets/" in name:
                name = name[name.index("/assets/") + 1:]
            if name in vanilla_models and archive.read(entry) != vanilla_models[name]:
                conflicts[name] = vanilla_models[name]
    if conflicts:
        target = directory / COMPATIBILITY_PACK
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            metadata = {"pack": {"pack_format": PACK_FORMAT, "description": "Scatternauts vanilla model fixes"}}
            write_member(archive, "pack.mcmeta", json.dumps(metadata))
            for name, contents in sorted(conflicts.items()):
                write_member(archive, name, contents)
        with zipfile.ZipFile(target) as archive:
            if any(archive.read(name) != data for name, data in conflicts.items()):
                raise ValueError("Model compatibility pack verification failed.")
        print("Restoring verified vanilla models above GUI pack: " + ", ".join(sorted(conflicts)))
    return sorted(conflicts)


def build_profile(instance, profile_name, profile, cache, output_root, bundle, offline, mode, mod_assets,
                  vanilla_models, flat_archives=(), model_archives=(), use_flat=True, full_atm=None, compact=False,
                  originals=None, flat_fusion=False, sidecars=None, use_runtime=True, geometry_mode="off",
                  gui_mode="all", bee_mode="off", atlas_sharing="off"):
    baseline = locate_baseline(instance, profile)
    resolution = profile["resolution"]
    patches = select_patches(resolution)
    patch_paths = acquire(patches, cache, instance, bundle, offline)
    donor_details = select_donors(resolution, mode)
    donors = acquire(donor_details, cache, instance, bundle, offline)
    extended, omitted = [], []
    if mode == "max":
        extended, omitted = acquire_extended(resolution, cache, instance, bundle, offline)
        custom = []
        for path in sorted((ROOT / "Donors" / "Forum").glob("*.zip")):
            with zipfile.ZipFile(path) as archive:
                if not any(name.startswith("assets/") for name in archive.NameToInfo):
                    omitted.append({"filename": path.name, "error": "No top-level assets folder"})
                    continue
            custom.append((path, dict(local_only=True, filename=path.name, sha256=digest(path))))
        extended = custom + extended
        if profile_name == "lite" and full_atm:
            extended.insert(0, (full_atm, dict(companion=True, filename=full_atm.name, sha256=digest(full_atm))))
        if profile_name == "full" and compact:
            extended = compact_sources(instance, baseline) + extended
    output_root.mkdir(parents=True, exist_ok=True)
    final = output_root / profile_name
    if final.exists() and not (final / "BuildReport.json").is_file():
        raise ValueError(f"Refusing to replace non-builder folder: {final}")
    work = Path(tempfile.mkdtemp(prefix=f".{profile_name}-", dir=output_root))
    try:
        pack_directory = work / "resourcepacks"
        pack_directory.mkdir()
        # Legacy patches below current patches, profile-specific overrides above both, GUI highest.
        stack = baseline[:len(profile["base"])] + patch_paths + baseline[len(profile["base"]):-1]
        gui = baseline[-1]
        pack_assets, pack_records = [], []
        seen = set()

        def copy_pack(path):
            if path.name.casefold() in seen:
                raise ValueError(f"Duplicate pack output filename: {path.name}")
            seen.add(path.name.casefold())
            assets, metadata = read_archive(path)
            pack_assets.append((path.name, assets))
            shutil.copy2(path, pack_directory / path.name)
            pack_records.append({"filename": path.name, "sha256": digest(path),
                                 "compatible": compatible(metadata)})

        for path in stack:
            copy_pack(path)
        # GUI sources are included in the alias analysis with GUI priority above the remaps.
        gui_assets, _ = read_archive(gui)
        pack_assets.append((gui.name, gui_assets))
        conflicts = gui_model_overrides(gui, vanilla_models, pack_directory)

        generated = pack_directory / f"{REMIX_PREFIX}{resolution}x.zip"
        private = pack_directory / f"{DONOR_PREFIX}{resolution}x.zip"
        pack_models_index = {k: v for _, members in pack_assets for k, v in members.items() if ModelAudit.relevant(k)}
        with tempfile.TemporaryDirectory() as tmp:
            statistics, records = compile_remaps(mod_assets, pack_assets, donors, resolution, mode,
                                                 Path(tmp), generated, vanilla_models, private,
                                                 flat_archives, model_archives, extended, use_flat, stack + [gui],
                                                 originals, ModelAudit.read(stack + [gui], pack_models_index),
                                                 flat_fusion,
                                                 sidecars, sorted((instance / "mods").glob("*.jar")),
                                                 use_runtime, geometry_mode, gui_mode, atlas_sharing, instance)
        if bee_mode != "off":
            active = {key: value for _, members in pack_assets for key, value in members.items()}
            statistics["bee_tint"] = BeeTint.generate(
                instance, sorted((instance / "mods").glob("*.jar")), mod_assets, active,
                stack + [gui], {row["target"] for row in records}, work, bee_mode)
        if "runtime_textures" in statistics:
            statistics["runtime_remainder"] = RuntimeTextures.remainder(work, statistics)
        pack_records.append({"filename": private.name, "sha256": digest(private), "compatible": True})
        pack_records.append({"filename": generated.name, "sha256": digest(generated), "compatible": True})
        copy_pack(gui)
        statistics["gui_model_conflicts"] = conflicts
        if conflicts:
            pack_records.append({"filename": COMPATIBILITY_PACK, "sha256": digest(pack_directory / COMPATIBILITY_PACK),
                                 "compatible": True})
        order = [item["filename"] for item in pack_records]
        write_json(work / "LoadOrder.json", {"profile": profile_name, "resolution": resolution,
                   "resourcePacks": order, "incompatibleResourcePacks": [item["filename"] for item in pack_records
                                                                        if not item["compatible"]]})
        report = {"builder": "Scatternauts ResourcePacks v1.8.2", "profile": profile_name, "resolution": resolution,
                  "donors": donor_details, "flat_connected": bool(flat_archives and use_flat),
                  "extended_donors": [entry for path, entry in extended], "skipped_donors": omitted,
                  "remaps": mode, "patches": [{key: item[key] for key in
                               ("group", "id", "filename", "resolution", "sha256", "legacy")} for item in patches],
                  "packs": pack_records, "statistics": statistics}
        write_json(work / "BuildReport.json", report)
        with (work / "Mappings.csv").open("w", newline="", encoding="utf-8") as file:
            fields = ["tier", "rule", "target", "source", "source_pack", "original_member", "region", "atlas",
                      "shared_sprite", "atlas_status"]
            writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            for row in sorted(records, key=lambda item: item["target"]):
                row.setdefault("original_member", row["source"])
                writer.writerow(dict(row, region=json.dumps(row["region"]) if "region" in row else ""))
        # Transactional directory replacement of previous generated profile only.
        previous = None
        if final.exists():
            previous = Path(tempfile.mkdtemp(prefix=f".{profile_name}-previous-", dir=output_root))
            previous.rmdir()
            os.replace(final, previous)
        try:
            os.replace(work, final)
        except Exception:
            if previous is not None:
                os.replace(previous, final)
            raise
        if previous is not None:
            shutil.rmtree(previous)
        print(f"{profile_name}: {len(order)} packs, {sum(statistics['alias_counts'].values())} aliases, "
              f"{statistics['staged_original_pngs']} unchanged donor PNGs. Output: {final}", flush=True)
        if "runtime_textures" in statistics:
            runtime = statistics["runtime_textures"]["runtime"]
            companions = statistics["runtime_textures"].get("companion", {})
            mapped = runtime.get("copied", 0) + runtime.get("new_alias", 0)
            print(f"Runtime remaps: {mapped:,} new, "
                  f"{companions.get('copied', 0):,} extra pieces in complete sets. See RuntimeCoverage.csv.")
        if "geometry" in statistics:
            result = statistics["geometry"]
            print(f"Additional geometry paths: {result['credited']:,} ({result['mode']}). See GeometryCoverage.csv.")
        if "gui_atlas" in statistics:
            data = statistics["gui_atlas"]
            print(f"Sprite substitutions: {data['credited']:,} complete. See AtlasCoverage.csv.")
        if "bee_tint" in statistics:
            result = statistics["bee_tint"]
            if result["status"] == "generated":
                print(f"Optional world datapack for {result['species']} bee species: {final / result['pack']}")
                print("Install separately in the world datapacks folder. See BeeTint.csv before use.")
            else:
                print("Bee tint skipped: " + result["reason"])
        if "runtime_remainder" in statistics:
            summary = statistics["runtime_remainder"]
            print(f"Runtime audit: {summary['remaining']:,} remaining of {summary['present']:,} tracked paths "
                  f"present. See RuntimeRemaining.csv.")
            if summary["optional_bee_paths"]:
                print(f"Includes {summary['optional_bee_paths']:,} potential bee paths pending an in-game check.")
        counts = statistics["coverage"]
        scan = statistics["model_scan"]
        print(f"Raw unmatched PNG paths: {counts['missing']:,} of {counts['total']:,}. "
              f"Covered by models: {counts['model_covered']:,}. Remaining: {counts['remaining']:,} "
              f"(includes {counts['partial']:,} partial). Model overrides: {statistics['model_overrides']:,}.")
        if scan["mod_json_unread"] or scan["pack_json_unread"]:
            print("Some JSON entries could not be read. See ModelScanGaps.csv.", file=sys.stderr)
        if omitted:
            print(f"{len(omitted)} optional archives skipped. See BuildReport.json.", file=sys.stderr)
        return final
    finally:
        if work.exists():
            shutil.rmtree(work)


def install(instance, built, cache):
    options = instance / "options.txt"
    if not options.is_file():
        raise FileNotFoundError(f"Cannot activate packs: {options} is missing.")
    order = json.loads((built / "LoadOrder.json").read_text(encoding="utf-8"))
    managed = {item["filename"] for variants in SOURCES["patches"].values() for item in variants}
    for profile in PROFILES.values():
        managed.update(profile["base"] + profile["overrides"] + [profile["gui"]])
    managed.add(COMPATIBILITY_PACK)
    managed.update(order["resourcePacks"])

    def is_managed(name):
        return (name in managed or name.startswith((REMIX_PREFIX, DONOR_PREFIX, "Scatternauts-SilentGear-Tinkers-"))
                or bool(re.match(r"\[(?:64|128)x\] All The Mods 10.*PureBDCraft.*\.zip$", name, re.I)))

    lines = options.read_text(encoding="utf-8-sig").splitlines()
    existing = inventory.read_pack_selection(instance)
    selected = existing.get("resourcePacks")
    if not isinstance(selected, list):
        raise ValueError("Invalid or missing resourcePacks in options.txt; refusing installation.")
    other = [item for item in selected if not item.startswith("file/") or not is_managed(item[5:])]
    # Keep NeoForge mod resources below the generated overrides, even on a new profile.
    if "mod_resources" not in other:
        other.append("mod_resources")
    new_selection = other + ["file/" + name for name in order["resourcePacks"]]
    incompatible = existing.get("incompatibleResourcePacks", [])
    if not isinstance(incompatible, list):
        raise ValueError("Invalid incompatibleResourcePacks in options.txt.")
    new_incompatible = [item for item in incompatible if not item.startswith("file/") or not is_managed(item[5:])]
    new_incompatible += ["file/" + name for name in order["incompatibleResourcePacks"]]
    values = {"resourcePacks": new_selection, "incompatibleResourcePacks": new_incompatible}
    replaced = set()
    new_lines = []
    for line in lines:
        key = line.partition(":")[0]
        if key in values:
            if key not in replaced:
                new_lines.append(key + ":" + json.dumps(values[key], separators=(",", ":"), ensure_ascii=True))
                replaced.add(key)
        else:
            new_lines.append(line)
    for key in values.keys() - replaced:
        new_lines.append(key + ":" + json.dumps(values[key], separators=(",", ":"), ensure_ascii=True))
    backups = cache / "Backups"
    backups.mkdir(parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix=time.strftime("%Y%m%d-%H%M%S-"), dir=backups))
    shutil.copy2(options, backup / "options.txt")
    for name in order["resourcePacks"]:
        src, dst = built / "resourcepacks" / name, instance / "resourcepacks" / name
        if dst.is_file():
            if digest(src) == digest(dst):
                continue
            (backup / "resourcepacks").mkdir(exist_ok=True)
            shutil.copy2(dst, backup / "resourcepacks" / name)
        partial = dst.with_suffix(dst.suffix + ".partial")
        try:
            shutil.copy2(src, partial)
            os.replace(partial, dst)
        finally:
            partial.unlink(missing_ok=True)
    partial = options.with_suffix(".scatternauts-partial")
    try:
        partial.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        os.replace(partial, options)
    finally:
        partial.unlink(missing_ok=True)
    print(f"Installed {built.name} into {instance}. Previous options/overwritten files: {backup}")


def refresh(instance, built, cache):
    """Replace only the active generated pair. Refuse a baseline or load-order change."""
    report = json.loads((built / "BuildReport.json").read_text(encoding="utf-8"))
    active = inventory.read_pack_selection(instance).get("resourcePacks", [])
    expected = ["file/" + entry["filename"] for entry in report["packs"]]
    if (not isinstance(active, list) or "mod_resources" not in active or active[-len(expected):] != expected
            or len(set(active)) != len(active)):
        raise ValueError("This exact pack stack is not active. Use --install with Minecraft closed first.")
    directory = instance / "resourcepacks"
    pairs = []
    for entry in report["packs"]:
        name = entry["filename"]
        path = directory / name
        if not path.is_file():
            raise ValueError(f"Missing active pack: {name}")
        if digest(path) == entry["sha256"]:
            continue
        if not name.startswith((REMIX_PREFIX, DONOR_PREFIX)):
            raise ValueError(f"Active pack changed: {name}. Use a normal install instead.")
        pairs.append((built / "resourcepacks" / name, path))
    if not pairs:
        print("No changes to active donor or remap packs.")
        return
    backups = cache / "Backups"
    backups.mkdir(parents=True, exist_ok=True)
    backup = Path(tempfile.mkdtemp(prefix="refresh-", dir=backups))
    for _, target in pairs:
        shutil.copy2(target, backup / target.name)
    replaced = []
    with tempfile.TemporaryDirectory(dir=directory, prefix=".refresh-") as temp:
        pending = Path(temp)
        for source, target in pairs:
            shutil.copy2(source, pending / target.name)
        try:
            for _, target in pairs:
                os.replace(pending / target.name, target)
                replaced.append(target)
        except OSError as error:
            for target in reversed(replaced):
                shutil.copy2(backup / target.name, pending / target.name)
                os.replace(pending / target.name, target)
            raise RuntimeError(f"Refresh failed. Close Minecraft and retry. Backups: {backup}") from error
    print(f"Updated the active generated pack pair. Reload with F3+T. Backups: {backup}")


def parse_arguments(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance", type=Path, help="Prism instance folder or its minecraft directory.")
    parser.add_argument("--profile", choices=["full", "lite", "both"], default="full")
    parser.add_argument("--remaps", choices=["exact", "standard", "wide", "all", "max"], default="max",
                        help="Max (default) adds experimental remaps and optional downloads to all.")
    parser.add_argument("--atlas-sharing", choices=("off", "safe", "model"), default=None,
                        help="Share repeated block/item sprites through model JSON (default: model for max). "
                             "Safe restricts sharing to decor families; off preserves previous aliases.")
    parser.add_argument("--geometry", choices=("off", "matched", "all"), default=None,
                        help="With max (default all), adapt armor, books and Gate Zero. All adds Oritech and Cataclysm trials.")
    parser.add_argument("--gui-atlas", choices=("off", "regions", "all"), default="all",
                        help="Max only. Use built-in sprite regions and optional whole controls.")
    parser.add_argument("--bee-tint", choices=("off", "safe", "extended"), default=None,
                        help="Generate a separate bee pack (max default extended). Never auto-installed.")
    parser.add_argument("--skip-runtime", action="store_true",
                        help="Skip runtime remaps including sprite atlases and paired armor in max mode.")
    parser.add_argument("--flat-connected", action=argparse.BooleanOptionalAction, default=None,
                        help="Use flat fallback faces for eligible cubes (on in max).")
    parser.add_argument("--flat-fusion", action="store_true",
                        help="With max, also replace matched Rechiseled connected faces. Disables their joins.")
    parser.add_argument("--refresh", action="store_true",
                        help="Replace the two already active generated packs only, without changing options.txt.")
    parser.add_argument("--cache", type=Path, default=ROOT / "Cache")
    parser.add_argument("--output", type=Path, default=ROOT / "Generated")
    parser.add_argument("--import-bundle", type=Path, help="Optional existing Scatternauts-BDcraft-Patches.zip.")
    parser.add_argument("--vanilla-client", type=Path,
                        help="Optional local Minecraft 1.21.1 client JAR for the verified bed model override.")
    parser.add_argument("--compact", action="store_true",
                        help="Use available 64x Lite baseline art for repeated Full max substitutions.")
    parser.add_argument("--full-atm", type=Path,
                        help="Optional local Full ATM10 pack to supply missing donor sprites in Lite max.")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--install", action="store_true", help="Activate the selected profile in the closed dev game.")
    args = parser.parse_args(arguments)
    maximum = args.remaps == "max"
    if args.flat_connected is None:
        args.flat_connected = maximum
    if args.geometry is None:
        args.geometry = "all" if maximum and not args.skip_runtime else "off"
    if args.bee_tint is None:
        args.bee_tint = "extended" if maximum and not args.skip_runtime else "off"
    if args.atlas_sharing is None:
        args.atlas_sharing = "model" if args.remaps == "max" else "off"
    if args.bee_tint != "off" and (args.remaps != "max" or args.skip_runtime):
        parser.error("--bee-tint requires --remaps max with runtime remaps enabled.")
    if args.geometry != "off" and (args.remaps != "max" or args.skip_runtime):
        parser.error("--geometry requires --remaps max with runtime remaps enabled.")
    if (args.install or args.refresh) and args.profile == "both":
        parser.error("Installation and refresh require exactly one profile.")
    if args.install and args.refresh:
        parser.error("Use either --install or --refresh.")
    if args.flat_fusion and args.remaps != "max":
        parser.error("--flat-fusion requires --remaps max.")
    if args.flat_connected and args.remaps == "exact":
        parser.error("--flat-connected requires standard, wide, all or max.")
    if args.compact and (args.profile == "lite" or args.remaps != "max"):
        parser.error("--compact applies to Full max only, optionally as part of both.")
    if args.full_atm and (not args.full_atm.is_file() or args.profile == "full" or args.remaps != "max"):
        parser.error("--full-atm requires a local ZIP file and Lite or both, with --remaps max.")
    return args


def main():
    args = parse_arguments()
    instance = resolve_instance(args.instance)
    cache, output = args.cache.resolve(), args.output.resolve()
    bundle = args.import_bundle
    if bundle is None:
        bundle = next((path for path in [ROOT / "Scatternauts-BDcraft-Patches.zip",
                       ROOT.parent / "Scatternauts-BDcraft-Patches.zip"] if path.is_file()), None)
    elif not bundle.is_file():
        parser.error(f"Import bundle not found: {bundle}")
    names = ["full", "lite"] if args.profile == "both" else [args.profile]
    # Preflight both profiles before any downloads.
    for name in names:
        locate_baseline(instance, PROFILES[name])
    vanilla_models = compatibility_models(instance, cache, args.offline, args.vanilla_client)
    print(f"Scanning active mod JARs: {instance}", flush=True)
    mod_assets = scan_mods(instance)
    print(f"Found {len(mod_assets)} mod asset paths. Building {', '.join(names)}.", flush=True)
    flat_archives, model_archives = [], []
    if args.flat_connected or args.remaps in ("wide", "all", "max"):
        for path in sorted((instance / "mods").glob("*.jar")):
            with zipfile.ZipFile(path) as archive:
                members = archive.NameToInfo
                states = ("assets/chipped/blockstates/", "assets/chisel/blockstates/")
                models = ("assets/rechiseled/models/block/", "assets/rechiseledcreate/models/block/")
                if (args.flat_connected or args.remaps == "max") and any(name.startswith(states) for name in members):
                    flat_archives.append(path)
                if args.remaps in ("wide", "all", "max") and any(name.startswith(models) for name in members):
                    model_archives.append(path)
    paths = sorted((instance / "mods").glob("*.jar"))
    if (instance / "kubejs" / "assets").is_dir():
        paths.append(instance / "kubejs")
    print("Reading original models and blockstates...", flush=True)
    sidecars = {} if args.remaps == "max" and not args.skip_runtime else None
    originals = ModelAudit.read(paths, mod_assets, nested=True, sidecars=sidecars)
    built = [build_profile(instance, name, PROFILES[name], cache, output, bundle, args.offline,
                           args.remaps, mod_assets, vanilla_models, flat_archives, model_archives,
                           args.flat_connected, args.full_atm, args.compact, originals, args.flat_fusion,
                           sidecars, not args.skip_runtime, args.geometry, args.gui_atlas, args.bee_tint, args.atlas_sharing)
             for name in names]
    if args.install:
        install(instance, built[0], cache)
    elif args.refresh:
        refresh(instance, built[0], cache)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, zipfile.BadZipFile, KeyError) as error:
        print(f"Build failed: {error}", file=sys.stderr)
        sys.exit(1)
