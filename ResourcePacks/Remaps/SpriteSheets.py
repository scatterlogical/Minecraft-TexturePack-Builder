"""Reuse original sheet regions using the built-in Minecraft 1.21.1 atlas sources."""

from collections import Counter, defaultdict
import csv
import hashlib
import json
import zipfile

from . import Expansion, General, RuntimeTextures


PREFIX = {
    "gui": ("gui/sprites/", ""),
    "banner_patterns": ("entity/banner/", "entity/banner/"),
    "shield_patterns": ("entity/shield/", "entity/shield/"),
    "particles": ("particle/", ""),
    "paintings": ("painting/", ""),
}
RECT = ("x", "y", "width", "height", "divisor_x", "divisor_y")
UNIT = (0, 0, 1, 1, 1, 1)


def sprite_for(name, atlas):
    namespace, path = General.split_resource(name)
    stem, prefix = PREFIX[atlas]
    if not path.startswith(stem):
        raise ValueError("Invalid " + atlas + " sprite path " + name)
    return namespace + ":" + prefix + path[len(stem):]


def rectangle(route):
    coords = tuple(int(route[key]) for key in RECT)
    x, y, w, h, cols, rows = coords
    if x < 0 or y < 0 or w <= 0 or h <= 0 or x + w > cols or y + h > rows:
        raise ValueError("Invalid source rectangle for " + route["target"])
    return coords


def dimensions_ok(layout, rect):
    # Only accept exact pixel boundaries, using the same floor operations as Unstitcher.RegionInstance.
    width, height, animated = layout
    if animated:
        return False
    x, y, w, h, cols, rows = rect
    for distance, scale, divisor in ((x, width, cols), (y, height, rows), (w, width, cols), (h, height, rows)):
        pixels, fraction = divmod(distance * scale, divisor)
        if fraction or pixels != int(distance * (scale / divisor)):
            return False
    return True


def plan(mode, originals, active, reserved, sidecars, runtime, candidates):
    groups, choices, audit = defaultdict(set), {}, {}
    for row in RuntimeTextures.read_table("SheetExtras"):
        target = row["target"]
        if target in runtime:
            raise ValueError("Duplicate supplemental path " + target)
        status = "unmapped"
        if target not in originals:
            status = "absent"
        elif (RuntimeTextures.signature(originals[target]) != row["png"] or
              RuntimeTextures.signature(originals.get(target + ".mcmeta")) != row["metadata"]):
            status = "version_changed"
        runtime[target] = dict(scope="supplemental", status=status, group="")
    for route in RuntimeTextures.read_table("SheetRoutes"):
        target, source, policy = route["target"], route["member"], route["policy"]
        group = route["group"]
        rect = rectangle(route)
        is_region = rect != UNIT
        if group:
            groups[group].add(target)
        info = audit.setdefault(target, dict(status="no_verified_source", group=group, atlas=route["atlas"]))
        if group != info["group"] or route["atlas"] != info["atlas"]:
            raise ValueError("Ambiguous sprite family " + target)
        if target in choices:
            continue
        if target in active or target in reserved or target + ".mcmeta" in active:
            info["status"] = "protected"
            continue
        state = runtime[target]["status"]
        if state not in ("unmapped", "no_verified_donor"):
            info["status"] = state
            continue
        if not is_region and mode == "regions":
            info["status"] = "whole_disabled"
            continue
        if policy == "keep" and target + ".mcmeta" not in sidecars:
            info["status"] = "missing_metadata"
            continue
        if policy == "plain" and target + ".mcmeta" in originals:
            info["status"] = "protected_metadata"
            continue
        if is_region and policy != "plain":
            raise ValueError("Atlas regions cannot inherit .mcmeta for " + target)
        for path, png, metadata, check, layout in candidates.get(source, ()):
            if (policy == "donor") != (metadata != "-"):
                continue
            if png in (RuntimeTextures.signature(originals.get(source)), RuntimeTextures.signature(originals[target])):
                continue
            if route["exact_width"] and (layout[0] != int(route["exact_width"]) or layout[:2] != rect[4:]):
                continue
            if not dimensions_ok(layout, rect):
                continue
            if check == "local" and layout[0] * int(route["sheet_h"]) != layout[1] * int(route["sheet_w"]):
                continue
            choices[target] = (path, route, rect)
            break
    for family in groups.values():
        if not family.issubset(choices):
            for target in family & choices.keys():
                del choices[target]
                audit[target]["status"] = "incomplete_set"
    return choices, audit


def generate(mode, originals, active, origins, stack, libraries, reserved, sidecars, runtime, atlas_files):
    candidates = RuntimeTextures.locate_members(stack, libraries, active, origins, "SheetMembers")
    selected, audit = plan(mode, originals, active, reserved, sidecars, runtime, candidates)
    by_pack, region_sets = defaultdict(list), defaultdict(list)
    files, rows, atlas_entries = {}, {}, defaultdict(list)
    seen = set()
    for target, (path, route, rect) in sorted(selected.items()):
        by_pack[path].append((target, route, rect))
    for path, items in by_pack.items():
        with zipfile.ZipFile(path) as archive:
            saved = {}
            for target, route, rect in items:
                atlas, member = route["atlas"], route["member"]
                policy, variant = route["policy"], route["variant"]
                source = member
                live = path in stack and origins.get(member) == path.name and General.split_resource(member)
                if member + ".mcmeta" in active:
                    live = False
                if policy != "plain":
                    # A complete file and its sprite metadata must be in the same physical pack.
                    files[target] = archive.read(member)
                    if policy == "keep":
                        files[target + ".mcmeta"] = sidecars[target + ".mcmeta"]
                    else:
                        files[target + ".mcmeta"] = archive.read(member + ".mcmeta")
                elif not live:
                    if member not in saved:
                        data = archive.read(member)
                        name = Expansion.STAGED + hashlib.sha256(data).hexdigest() + ".png"
                        saved[member] = name
                        files[name] = data
                    source = saved[member]
                sprite = sprite_for(target, atlas)
                sprites = [sprite]
                if variant == "typo":
                    if sprite != "aether:hud/heart/shard_half_blinking":
                        raise ValueError("Unexpected GUI alias for " + target)
                    sprites.append(sprite[:-1])
                if rect == UNIT and policy == "plain":
                    for output in sprites:
                        atlas_entries[atlas].append(dict(type="minecraft:single",
                                                         resource=General.sprite_name(source), sprite=output))
                elif rect != UNIT:
                    x, y, w, h, cols, count = rect
                    for output in sprites:
                        region_sets[atlas, source, cols, count].append(
                            dict(sprite=output, x=x, y=y, width=w, height=h))
                for output in sprites:
                    if (atlas, output) in seen:
                        raise ValueError("Duplicate atlas entry " + output)
                    seen.add((atlas, output))
                status = "atlas_region" if rect != UNIT else "atlas_single" if policy == "plain" else "gui_copy"
                if variant == "partial":
                    status = "atlas_partial"
                audit[target].update(status=status, source_pack=path.name, member=member, rule=route["rule"],
                                     sprite=" ".join(sprites), metadata=policy, **dict(zip(RECT, rect)))
                runtime[target].update(status=status, source_pack=path.name, member=member, rule=route["rule"],
                                       metadata=policy, group=route["group"])
                if status != "atlas_partial":
                    rows[target] = dict(target=target, source=source, source_pack=path.name, original_member=member,
                                        tier="max-" + status, rule=route["rule"], atlas=atlas)
                    if rect != UNIT:
                        rows[target]["region"] = dict(zip(RECT, rect))
    for (atlas, path, cols, count), regions in sorted(region_sets.items()):
        atlas_entries[atlas].append(dict(type="minecraft:unstitch", resource=General.sprite_name(path),
                                         divisor_x=cols, divisor_y=count, regions=regions))
    destinations = {"assets/minecraft/atlases/" + name + ".json": values
                    for name, values in atlas_entries.items()}
    # ParCool also stitches its gui/sprites directory through a separate texture manager.
    custom = []
    for entry in atlas_entries.get("gui", []):
        if entry.get("sprite", "").startswith("parcool:"):
            custom.append(entry)
        elif "regions" in entry:
            regions = [r for r in entry["regions"] if r["sprite"].startswith("parcool:")]
            if regions:
                custom.append(dict(entry, regions=regions))
    if custom:
        destinations["assets/parcool/atlases/gui_sprites.json"] = custom
    for filename, entries in destinations.items():
        existing = json.loads(atlas_files.get(filename, '{"sources":[]}'))
        new_ids = {value["sprite"] for entry in entries for value in entry.get("regions", [entry])}
        old_ids = {value.get("sprite") for entry in existing["sources"] for value in entry.get("regions", [entry])}
        if new_ids & old_ids:
            raise ValueError("Atlas conflicts with existing mapping " + filename)
        existing["sources"].extend(entries)
        atlas_files[filename] = json.dumps(existing, sort_keys=True)
    return rows, files, audit


def report(folder, mode, audit):
    fields = ["target", "status", "atlas", "sprite", "source_pack", "member", *RECT, "metadata", "group", "rule"]
    counts = Counter()
    with (folder / "AtlasCoverage.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for key, row in sorted(audit.items()):
            counts[row["status"]] += 1
            writer.writerow(dict(target=key, **row))
    return dict(mode=mode, counts=dict(counts),
                credited=sum(counts[k] for k in ("atlas_region", "atlas_single", "gui_copy")))
