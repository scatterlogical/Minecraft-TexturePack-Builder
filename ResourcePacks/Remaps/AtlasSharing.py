"""Share identical block-atlas sources through data-driven model references, never PNG edits."""
from collections import Counter, defaultdict
import csv
import io
import json
from pathlib import Path
import re
import zipfile

from . import General, ModelAudit, RuntimeTextures


# Only these decor namespaces may retire a sprite whose former declarative uses all disappeared.
# Other mods must have at least one live, rewritable use. Dynamic lookups are never eliminated deliberately.
DECOR = {
    "chipped", "chisel", "dyenamicsandfriends", "dyenamics", "handcrafted", "xtonesreworked",
    "storagedelight", "refurbished_furniture", "mcwpaths", "mcwwindows", "mcwholidays", "mcwfences",
    "mcwdoors", "mcwtrpdoors", "mcwroofs", "mcwbridges", "mcwlights", "mcwfurnitures",
    "mcwstairs", "mcwpaintings",
}
DYNAMIC = {
    "minecraft", "neoforge", "silentgear", "silentgear_metalworks", "tconstruct", "productivetrees",
    "productivebees", "modularbees", "railways", "create", "mekanism", "mekmm", "ae2", "ae2things",
    "copycats", "sable", "aeronautics", "simulated", "aeroworks", "immersiveengineering",
    "tacz", "geckolib", "oculus", "iris", "sodium", "allthemodium",
}
MODEL_NON_TEXTURE = {"parent", "display", "overrides", "credit", "groups", "gui_light", "render_type",
                     "ambientocclusion", "texture_size"}
STATE_NON_TEXTURE = {"variants", "multipart", "athena:loader", "width", "height"}
TEXT_TYPES = (".json", ".mcmeta", ".properties", ".obj", ".mtl", ".jem", ".jpm", ".js", ".toml",
              ".yaml", ".yml", ".cfg", ".txt", ".csv", ".vsh", ".fsh", ".glsl")
TOKEN = re.compile(rb"(?:[a-z0-9_.-]+:)?(?:textures/)?(?:block|item|blocks|items)/[a-z0-9_./-]+")


def eligible(sprite, mode):
    namespace, _, path = sprite.partition(":")
    if not path.startswith(("block/", "item/")) or namespace in DYNAMIC:
        return False
    if namespace.startswith(("create", "mekanism", "silentgear", "tconstruct", "ae2", "railways")):
        return False
    return mode == "model" or namespace in DECOR


def key_for(entry, row):
    """Same physical resource and identical crop; separate crops never share a sprite."""
    return entry["resource"], tuple(sorted(row.get("region", {}).items()))


def model_slots(name, doc):
    """Yield only string-valued slots we know how to rewrite without altering model semantics."""
    if "/models/" in name and not doc.get("loader"):
        # Vanilla-style geometry (including inherited slots) and literal face textures.
        textures = doc.get("textures")
        if isinstance(textures, dict):
            for key, value in textures.items():
                if isinstance(value, str):
                    yield textures, key, value
        for element in doc.get("elements", []) if isinstance(doc.get("elements"), list) else []:
            if not isinstance(element, dict) or not isinstance(element.get("faces"), dict):
                continue
            for face in element["faces"].values():
                if isinstance(face, dict) and isinstance(face.get("texture"), str):
                    yield face, "texture", face["texture"]
    elif "/athena/" in name or "/blockstates/" in name:
        if isinstance(doc.get("athena:loader"), str) and doc["athena:loader"].startswith("athena:"):
            textures = doc.get("ctm_textures")
            if isinstance(textures, dict):
                for key, value in textures.items():
                    if isinstance(value, str):
                        yield textures, key, value


def resource_name(value):
    if not isinstance(value, str) or value.startswith("#"):
        return None
    return value if ":" in value else "minecraft:" + value


def opaque_name(value):
    """Recognize literal texture file paths in opaque fields without rewriting them."""
    if not isinstance(value, str) or value.startswith("#"):
        return None
    if value.startswith("assets/"):
        if General.split_resource(value):
            return General.sprite_name(value)
        return None
    namespace, sep, path = value.partition(":")
    if not sep:
        path, namespace = namespace, "minecraft"
    return namespace + ":" + path.removeprefix("textures/").removesuffix(".png")


def walk_keys(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from walk_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_keys(child)


def walk_values(value, parent=None, key=None):
    if isinstance(value, str):
        yield parent, key, value
    elif isinstance(value, dict):
        for child_key, child in value.items():
            yield from walk_values(child, value, child_key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from walk_values(child, value, index)


def inspect_graph(graph, candidates, highest=()):
    uses, opaque = defaultdict(set), defaultdict(set)
    highest = set(highest)
    custom_models = {name for name, doc in graph.items() if "/models/" in name and
                     ("loader" in doc or str(doc.get("parent", "")).endswith("builtin/entity"))}
    custom_models = ModelAudit.dependents(graph, custom_models)
    for name, doc in graph.items():
        slots = ({(id(container), key) for container, key, _ in model_slots(name, doc)}
                 if name not in custom_models else set())
        # Parent and blockstate model identifiers are not sprite references. For opaque
        # custom-loader documents, reserve every potential texture binding.
        skip = MODEL_NON_TEXTURE if "/models/" in name else STATE_NON_TEXTURE
        for field, value in doc.items():
            if field in skip:
                continue
            for key in walk_keys(value):
                sprite = opaque_name(key)
                if sprite in candidates:
                    opaque[sprite].add(name)
            for parent, key, literal in walk_values(value, doc, field):
                sprite = resource_name(literal)
                if sprite in candidates and (id(parent), key) in slots and name not in highest:
                    uses[sprite].add(name)
                    continue
                sprite = opaque_name(literal)
                if sprite in candidates:
                    opaque[sprite].add(name)
    return uses, opaque


def literal_protection(candidates, archives, graph, instance=None):
    """Protect literal references outside the effective parsed model graph.
    This detects explicit class and data strings, not arbitrary procedural sprite construction.
    """
    path_index = defaultdict(set)
    for sprite in candidates:
        path_index[sprite.split(":", 1)[1]].add(sprite)
    protected = {}

    def scan(data, origin):
        if not any(marker in data for marker in (b"block/", b"item/", b"blocks/", b"items/")):
            return
        for match in TOKEN.finditer(data):
            literal = match.group().decode("ascii")
            namespace, sep, path = literal.partition(":")
            if not sep:
                path = namespace
            path = path.removeprefix("textures/").removesuffix(".png")
            if sep:
                sprite = namespace + ":" + path
                if sprite in candidates:
                    protected.setdefault(sprite, origin)
            else:
                for sprite in path_index.get(path, ()):
                    protected.setdefault(sprite, origin)

    def visit(handle, depth=0):
        with zipfile.ZipFile(handle) as archive:
            for info in archive.infolist():
                name = info.filename
                if depth < 4 and name.startswith("META-INF/") and name.endswith(".jar"):
                    visit(io.BytesIO(archive.read(info)), depth + 1)
                elif name.endswith(".class"):
                    scan(archive.read(info), name)
                elif name.endswith(TEXT_TYPES) and ("/assets/" in name or name.startswith(("assets/", "data/"))):
                    # Already examined the winning, parsed JSON at its live path. Non-model
                    # data, malformed JSON and overlay/built-in-pack documents remain opaque.
                    if name in graph and ModelAudit.relevant(name):
                        continue
                    scan(archive.read(info), name)

    for path in dict.fromkeys(archives):
        visit(path)
    if instance:
        for directory in (instance / "kubejs", instance / "config"):
            if not directory.is_dir():
                continue
            for path in directory.rglob("*"):
                if not path.is_file() or not path.name.endswith(TEXT_TYPES):
                    continue
                relative = path.relative_to(directory).as_posix()
                if directory.name == "kubejs" and relative in graph and ModelAudit.relevant(relative):
                    continue
                scan(path.read_bytes(), str(path.relative_to(instance)))
    return protected


def filters(sprites):
    """Minecraft 1.21.1 SourceFilter codec takes a nested ResourceLocationPattern."""
    grouped = defaultdict(list)
    for sprite in sorted(sprites):
        namespace, path = sprite.split(":", 1)
        grouped[namespace].append(re.escape(path))
    result = []
    for namespace, paths in sorted(grouped.items()):
        # Keep each regex short, to avoid Java regex recursion on enormous alternations.
        for start in range(0, len(paths), 80):
            part = paths[start:start + 80]
            result.append({"type": "minecraft:filter", "pattern": {
                "namespace": "^" + re.escape(namespace) + "$", "path": "^(?:" + "|".join(part) + ")$"}})
    return result


def share(mode, aliases, records, originals, pack_models, overrides, highest, archives, instance, folder,
          observed=None, literal_scan=literal_protection):
    """Return reduced alias table, blocked sprite names, modified models and audit.
    Keep the source resources and all non-block atlas registrations intact.
    """
    if mode == "off" or not aliases:
        return aliases, set(), overrides, {"mode": mode, "removed_aliases": 0}
    groups = defaultdict(list)
    for sprite, entry in aliases.items():
        groups[key_for(entry, records[sprite])].append(sprite)
    repeated = {sprite for group in groups.values() if len(group) > 1 for sprite in group}
    candidates = {sprite for sprite in aliases if eligible(sprite, mode)
                  and (sprite in repeated or sprite.split(":", 1)[0] in DECOR)}
    parsed = {name: json.loads(data) for name, data in overrides.items() if ModelAudit.relevant(name)}
    graph = originals | pack_models | parsed
    # Athena scans the blockstate stack from below unless a dedicated definition exists.
    # Model that lookup separately. Only materialize the definition if sharing redirects a slot.
    # An explicit empty definition is intentional and suppresses the lookup.
    for name in list(graph):
        if "/blockstates/" not in name:
            continue
        definition = name.replace("/blockstates/", "/athena/")
        if definition in graph or definition in highest:
            continue
        for layer in (originals, pack_models, parsed):
            candidate = layer.get(name, {})
            if str(candidate.get("athena:loader", "")).startswith("athena:"):
                graph[definition] = candidate
                break
    uses, opaque = inspect_graph(graph, candidates, highest)
    former, _ = inspect_graph(originals, candidates)
    runtime = {General.sprite_name(row["target"]) for row in RuntimeTextures.read_table("RuntimeTargets")
               if General.split_resource(row["target"])}
    proposals = {}
    reasons = {}
    for sprite in sorted(candidates):
        if sprite in runtime:
            reasons[sprite] = "audited runtime lookup"
        elif sprite in opaque:
            reasons[sprite] = "opaque or highest-priority reference"
        elif sprite not in uses and not (sprite.split(":", 1)[0] in DECOR and sprite in former):
            reasons[sprite] = "no proven declarative use"
        elif sprite in repeated or sprite not in uses:
            proposals[sprite] = None
        else:
            reasons[sprite] = "unique source still used"
    if proposals:
        print(f"Atlas sharing: checking {len(proposals):,} candidate sprites for literal runtime/data uses...",
              flush=True)
        literal = literal_scan(set(proposals), archives, graph, instance)
        for sprite, evidence in literal.items():
            reasons[sprite] = "literal runtime/data reference: " + evidence
            proposals.pop(sprite, None)
    retired = {sprite for sprite in proposals if sprite not in uses}
    redirects = {}
    for group in groups.values():
        possible = sorted((set(group) & proposals.keys()) - retired)
        if not possible:
            continue
        retained = sorted(set(group) - set(possible) - retired)
        canonical = retained[0] if retained else possible.pop(0)
        for sprite in possible:
            redirects[sprite] = canonical
    removed = set(redirects) | retired
    updated = dict(overrides)
    affected = set().union(*(uses[sprite] for sprite in redirects)) if redirects else set()
    count = 0
    for name in sorted(affected):
        # Do not mutate originals or pack_models, used later by the coverage audit.
        document = json.loads(json.dumps(graph[name]))
        for container, key, value in model_slots(name, document):
            sprite = resource_name(value)
            if sprite in redirects:
                container[key] = redirects[sprite]
                count += 1
        updated[name] = json.dumps(document, ensure_ascii=True, sort_keys=True).encode("ascii")
    # Verify there are no remaining recognized or opaque references in the effective graph.
    changed = {name: json.loads(updated[name]) for name in affected}
    still_used, still_opaque = inspect_graph(graph | changed, removed, highest)
    if still_used or still_opaque:
        raise ValueError("Atlas sharing has unresolved references: " + str(sorted(still_used.keys() | still_opaque.keys())[:8]))
    remaining = {sprite: entry for sprite, entry in aliases.items() if sprite not in removed}
    if not set(redirects.values()) <= remaining.keys():
        raise ValueError("Atlas sharing selected a removed canonical sprite.")
    observed_pixels = 0
    observed_count = 0
    observed = observed or {}
    for sprite in removed:
        if sprite in redirects:
            records[sprite]["shared_sprite"] = redirects[sprite]
            records[sprite]["atlas_status"] = "shared"
        else:
            records[sprite]["atlas_status"] = "retired_model_use"
        if sprite in observed:
            observed_pixels += observed[sprite]
            observed_count += 1
    with (folder / "AtlasSharing.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["sprite", "status", "canonical_sprite", "model_references", "observed_pixels", "reason"])
        for sprite in sorted(candidates):
            replacement = redirects.get(sprite, "")
            status = "shared" if replacement else "retired_model_use" if sprite in retired else "retained"
            writer.writerow([sprite, status, replacement, len(uses.get(sprite, ())),
                             observed.get(sprite, ""), "" if sprite in removed else
                             reasons.get(sprite, "canonical or retained")])
    result = {
        "mode": mode, "original_aliases": len(aliases), "retained_aliases": len(remaining),
        "removed_aliases": len(removed), "shared_aliases": len(redirects), "retired_aliases": len(retired),
        "rewritten_models": len(affected), "rewritten_bindings": count,
        "historical_observed_sprites": observed_count, "historical_estimated_pixels_saved": observed_pixels,
        "protected_candidates": dict(Counter(reason.split(":")[0] for reason in reasons.values())),
        "removed_by_namespace": dict(Counter(sprite.split(":")[0] for sprite in removed)),
    }
    print(f"Atlas sharing: {len(removed):,} aliases eliminated ({len(retired):,} retired), "
          f"{len(affected):,} JSON files redirected.", flush=True)
    return remaining, removed, updated, result


def observed_pixels(path):
    """Historical failure snapshot, used only to estimate potential savings on the old stack."""
    if not path.is_file():
        return {}
    with path.open(encoding="ascii", newline="") as stream:
        return {row["sprite"]: int(row["packed_pixels"]) for row in csv.DictReader(stream)}
