"""Audited direct texture lookups. Preserve original archive bytes, including approved metadata."""

from collections import Counter, defaultdict
import csv
import json
import struct
from pathlib import Path
import zipfile

from . import General


def read_table(name):
    with Path(__file__).with_name(name + ".csv").open(encoding="ascii", newline="") as stream:
        yield from csv.DictReader(stream)


def signature(entry):
    if entry is None:
        return "-"
    return f"{entry[0]}:{entry[1]}"


def file_signature(archive, name):
    info = archive.NameToInfo.get(name)
    if info is None:
        return "-"
    return f"{info.file_size}:{info.CRC:08x}"


def check_layout(archive, name, metadata):
    # Only the PNG header and the JSON are needed to check previously inventory-only entries.
    with archive.open(name) as stream:
        header = stream.read(24)
    if len(header) != 24 or not header.startswith(b"\x89PNG\r\n\x1a\n"):
        return None
    width, height = struct.unpack(">II", header[16:])
    if not width or not height:
        return None
    if metadata == "-":
        return width, height, False
    try:
        document = json.loads(archive.read(name + ".mcmeta"))
        if set(document) - {"animation", "texture", "gui"}:
            return None
        if "animation" not in document:
            return width, height, False
        animation = document["animation"]
        frame_width = animation.get("width", width if "height" in animation else min(width, height))
        frame_height = animation.get("height", height if "width" in animation else min(width, height))
        if frame_width <= 0 or frame_height <= 0 or width % frame_width or height % frame_height:
            return None
        frames = width // frame_width * (height // frame_height)
        if animation.get("frametime", 1) <= 0:
            return None
        for frame in animation.get("frames", []):
            if isinstance(frame, dict):
                if frame.get("time", 1) <= 0:
                    return None
                frame = frame["index"]
            if not isinstance(frame, int) or not 0 <= frame < frames:
                return None
        return frame_width, frame_height, True
    except (ValueError, TypeError, KeyError, AttributeError):
        return None


def locate_members(stack, libraries, active, origins, table="RuntimeMembers"):
    """An active source must be the winning version. Inactive donors are read privately."""
    allowed = defaultdict(dict)
    for row in read_table(table):
        allowed[row["member"]][row["png"], row["metadata"]] = row["check"]
    candidates = defaultdict(list)
    live = set(stack)
    for path in dict.fromkeys([*reversed(stack), *libraries]):
        with zipfile.ZipFile(path) as archive:
            for name in allowed.keys() & archive.NameToInfo.keys():
                if path in live and origins.get(name) != path.name:
                    continue
                key = file_signature(archive, name), file_signature(archive, name + ".mcmeta")
                if key not in allowed[name]:
                    continue
                if path in live and signature(active.get(name)) != key[0]:
                    continue
                layout = check_layout(archive, name, key[1])
                if layout is not None:
                    candidates[name].append((path, *key, allowed[name][key], layout))
    return candidates


def select_routes(originals, active, reserved, candidates, sidecars):
    plans = {}
    statuses = {}
    groups = defaultdict(set)
    eligible = {}
    for row in read_table("RuntimeTargets"):
        target = row["target"]
        if not General.split_resource(target) or target in statuses:
            raise ValueError("Invalid runtime target: " + target)
        if row["group"]:
            groups[row["group"]].add(target)
        if target not in originals:
            status = "absent"
        elif target in active:
            status = "direct"
        elif target in reserved:
            status = "existing_remap"
        elif target + ".mcmeta" in active:
            status = "protected_metadata"
        elif (signature(originals[target]) != row["png"] or
              signature(originals.get(target + ".mcmeta")) != row["metadata"]):
            status = "version_changed"
        else:
            eligible[target] = int(row["width"]), int(row["height"])
            status = "unmapped"
        statuses[target] = dict(status=status, scope=row["scope"], group=row["group"])

    for route in read_table("RuntimeRoutes"):
        target, source = route["target"], route["member"]
        policy = route["metadata"]
        if target not in eligible or target in plans:
            continue
        statuses[target]["status"] = "no_verified_donor"
        has_metadata = target + ".mcmeta" in originals
        choices = candidates.get(source, ())
        # Full also stages the original 64x Rails and Create packs. Prefer those for large connected sheets.
        if "/textures/block/" in target and "_connected" in target:
            choices = sorted(choices, key=lambda item: not item[0].name.startswith("[64x] Create"))
        for path, png, metadata, check, layout in choices:
            width, height, animated = layout
            if check == "local":
                x, y = eligible[target]
                if (animated and width != height) or (not animated and width * y != height * x):
                    continue
            if animated != (policy == "animation"):
                continue
            if png in (signature(originals[target]), signature(originals.get(source))):
                continue
            if policy == "plain":
                if has_metadata or metadata != "-":
                    continue
            elif policy == "keep":
                if target + ".mcmeta" not in sidecars or metadata != "-":
                    continue
            elif policy in ("donor", "animation"):
                if metadata == "-":
                    continue
            else:
                raise ValueError("Unknown runtime metadata policy: " + policy)
            plans[target] = (path, source, route["rule"], policy)
            break

    for group in groups.values():
        if not group.issubset(plans):
            for target in group & plans.keys():
                del plans[target]
                statuses[target]["status"] = "incomplete_set"
    return plans, statuses


def generate(originals, active, origins, stack, libraries, reserved, sidecars):
    candidates = locate_members(stack, libraries, active, origins)
    plans, statuses = select_routes(originals, active, reserved, candidates, sidecars)
    grouped = defaultdict(list)
    for target, (path, member, rule, policy) in plans.items():
        grouped[path].append((target, member, rule, policy))
    files, records = {}, {}
    for path, selections in grouped.items():
        with zipfile.ZipFile(path) as archive:
            for target, member, rule, policy in selections:
                data = archive.read(member)
                if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("Invalid PNG member: " + member)
                files[target] = data
                if policy in ("donor", "animation"):
                    files[target + ".mcmeta"] = archive.read(member + ".mcmeta")
                elif policy == "keep":
                    files[target + ".mcmeta"] = sidecars[target + ".mcmeta"]
                scope = statuses[target]["scope"]
                statuses[target].update(status="copied", source_pack=path.name, member=member, metadata=policy,
                                        rule=rule)
                records[target] = dict(target=target, source=member, source_pack=path.name, original_member=member,
                                       tier="max-" + scope, rule=rule, atlas="loose")
    return records, files, statuses


def audit(folder, statuses):
    fields = ["target", "scope", "status", "source_pack", "member", "metadata", "rule", "group"]
    counts = defaultdict(Counter)
    with (folder / "RuntimeCoverage.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for target, details in sorted(statuses.items()):
            counts[details["scope"]][details["status"]] += 1
            writer.writerow(dict(target=target, **details))
    return dict(counts)


def remainder(folder, statistics):
    """Intersect the historical runtime cohort with this build's final, model-aware remainder."""
    def read_csv(name):
        with (folder / (name + ".csv")).open(encoding="utf-8-sig", newline="") as stream:
            return {row["target"]: row for row in csv.DictReader(stream)}

    outstanding = set((folder / "Remaining.txt").read_text(encoding="utf-8-sig").splitlines())
    tracked = {key: row for key, row in read_csv("RuntimeCoverage").items() if row["scope"] == "runtime"}
    present = {key for key, row in tracked.items() if row["status"] != "absent"}
    remaining = present & outstanding
    atlas = read_csv("AtlasCoverage") if "gui_atlas" in statistics else {}
    proposals = {}
    if statistics.get("bee_tint", {}).get("status") == "generated":
        proposals = {k: r for k, r in read_csv("BeeTint").items() if k in remaining and r["status"] == "candidate"}
    with (folder / "RuntimeRemaining.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["target", "namespace", "status", "atlas_status", "optional_bee_species"])
        for key in sorted(remaining):
            writer.writerow([key, key.split("/")[1], tracked[key]["status"], atlas.get(key, {}).get("status", ""),
                             proposals.get(key, {}).get("species", "")])
    return dict(tracked=len(tracked), present=len(present), absent=len(tracked) - len(present),
                remaining=len(remaining), optional_bee_paths=len(proposals),
                remaining_if_all_bee_routes_apply=len(remaining) - len(proposals))
