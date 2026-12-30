"""Compare actual mod model dependencies with the selected stack and generated overrides."""
from collections import Counter, defaultdict
import csv
import io
import json
import zipfile


def relevant(name):
    parts = name.split("/", 3)
    return (len(parts) == 4 and parts[0] == "assets" and parts[2] in {"models", "blockstates", "athena"}
            and name.endswith(".json"))


def read(paths, expected, nested=False, sidecars=None):
    """Select the same winning archive entries as the inventory, including nested mod JARs."""
    result = {}

    def accept(name, data):
        try:
            obj = json.loads(data)
        except (ValueError, UnicodeError, RecursionError):
            return
        if isinstance(obj, dict):
            result[name] = obj

    def visit(handle, depth):
        with zipfile.ZipFile(handle) as archive:
            for entry in archive.infolist():
                name = entry.filename
                if nested and depth < 4 and name.startswith("META-INF/") and name.endswith(".jar"):
                    visit(io.BytesIO(archive.read(entry)), depth + 1)
                elif (sidecars is not None and name.endswith(".png.mcmeta") and name in expected and
                      list(expected[name]) == [entry.file_size, f"{entry.CRC:08x}"]):
                    sidecars[name] = archive.read(entry)
                elif (relevant(name) and name in expected and
                      list(expected[name]) == [entry.file_size, f"{entry.CRC:08x}"]):
                    accept(name, archive.read(entry))

    for path in paths:
        if hasattr(path, "is_dir") and path.is_dir():
            for child in sorted((path / "assets").rglob("*.json")):
                name = child.relative_to(path).as_posix()
                if relevant(name) and name in expected:
                    accept(name, child.read_bytes())
        else:
            visit(path, 0)
    return result


def resource(value, kind="textures", suffix=".png"):
    if not isinstance(value, str) or not value or value.startswith("#"):
        return None
    namespace, separator, path = value.partition(":")
    if not separator:
        path, namespace = namespace, "minecraft"
    return f"assets/{namespace}/{kind}/{path}{suffix}"


def parent(model):
    return resource(model.get("parent"), "models", ".json")


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from strings(child)


def textures(model):
    slots = model.get("textures", {})
    return slots if isinstance(slots, dict) else {}


def references(model):
    """Include loader-specific bindings. A matching name in an opaque field conservatively retains the path."""
    for key, data in model.items():
        if key in ("parent", "display", "overrides", "credit", "groups", "gui_light", "render_type"):
            continue
        if key == "elements" and isinstance(data, list):
            for element in data:
                if isinstance(element, dict) and isinstance(element.get("faces"), dict):
                    for face in element["faces"].values():
                        if isinstance(face, dict):
                            yield face.get("texture")
        elif key not in ("variants", "multipart"):
            yield from strings(data)


def resolved(path, graph):
    """Follow parent chains and resolve named texture variables, preserving custom-loader declarations."""
    chain, seen = [], set()
    while path in graph and path not in seen and len(seen) < 64:
        seen.add(path)
        model = graph[path]
        chain.append(model)
        path = parent(model)
    slots = {}
    for model in reversed(chain):
        slots.update(textures(model))
    body = next((model for model in chain if model.get("elements")), None)
    if body and not any("loader" in model for model in chain):
        values = [*references({"elements": body["elements"]}), "#particle"]
    else:
        values = [value for model in chain for value in references(model)]
    result = set()
    for value in values:
        visited = set()
        while isinstance(value, str) and value.startswith("#") and value not in visited:
            visited.add(value)
            value = slots.get(value[1:])
        name = resource(value)
        if name:
            result.add(name)
    return result


def dependents(graph, changed):
    children = defaultdict(list)
    for path, data in graph.items():
        key = parent(data)
        if key:
            children[key].append(path)
    affected = set(changed)
    pending = list(changed)
    while pending:
        for child in children.get(pending.pop(), ()):
            if child not in affected:
                pending.append(child)
                affected.add(child)
    return affected


def trace(originals, packs, overrides, missing, art, unknown):
    """Credit a PNG once, only when all observed uses disappear and a replacement has donor evidence."""
    changes = {name: doc for name, doc in (packs | overrides).items() if originals.get(name) != doc}
    final = originals | changes
    affected = dependents(originals, changes)
    affected.update(dependents(final, changes))
    kept, removed, uncertain, evidence = (defaultdict(set) for _ in range(4))
    for path, doc in final.items():
        if "/athena/" in path:
            # Athena definitions replace CTM bindings from the matching blockstate.
            if path.replace("/athena/", "/blockstates/") in final:
                continue
        state = "/blockstates/" in path
        athena = path.replace("/blockstates/", "/athena/") if state else ""
        old = originals.get(path, {})
        if state and athena in originals:
            old = originals[athena]
        before = {resource(value) for value in references(old)} & missing
        if state and athena in final:
            doc = final[athena]
        elif state and old.get("athena:loader") and not doc.get("athena:loader"):
            doc = old
        if path not in affected and athena not in changes:
            for target in before:
                kept[target].add(path)
            continue
        if state:
            after = {resource(value) for value in references(doc)}
            if not doc and athena in overrides:
                cube = path.replace("/blockstates/", "/models/block/")
                after.update(resolved(cube, final))
        else:
            after = resolved(path, final)
            if path in originals:
                # A changed template can retire a child slot without altering its original JSON.
                before.update(resolved(path, originals) & missing)
                if path not in changes:
                    before.intersection_update(resolved(path, originals))
        for target in after & missing:
            kept[target].add(path)
        for target in before - after:
            donors = after & art
            if donors and path not in unknown:
                removed[target].add(path)
                evidence[target].add(min(donors))
            else:
                uncertain[target].add(path)
    return kept, removed, uncertain, evidence


def audit(folder, originals, packs, overrides, mod_assets, sources, art, missing, displaced=None):
    parsed = {name: json.loads(data) for name, data in overrides.items() if relevant(name)}
    unknown = {name for name in sources if relevant(name) and name not in packs}
    kept, removed, uncertain, evidence = trace(originals, packs, parsed, missing, art, unknown)
    # These renderer paths are used by the pinned mod's custom item renderer, outside the model JSON.
    # Require both normal and blocking poses to replace builtin/entity and use the new physical material.
    for target, row in (displaced or {}).items():
        normal = row["model"]
        pair = (normal, normal[:-5] + "_blocking.json")
        original_parent = originals.get(normal, {}).get("parent", "")
        replacement = row["source"]
        if target not in missing or replacement not in art or not original_parent.endswith("builtin/entity"):
            continue
        if all(parsed.get(key, {}).get("elements") and replacement in
               {resource(v) for v in textures(parsed[key]).values()} for key in pair):
            removed[target].update(pair)
            evidence[target].add(replacement)
    unscanned = {name for name in mod_assets if relevant(name) and name not in originals}
    counts = defaultdict(Counter)
    remaining = set()
    with (folder / "ModelCoverage.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["path", "status", "removed_uses", "retained_uses", "unverified_uses",
                         "example_removed", "example_retained", "example_donor", "runtime_risk"])
        for target in sorted(missing):
            left, gone, unclear = kept[target], removed[target], uncertain[target]
            dynamic = target.startswith("assets/silentgear/textures/item/") and target.count("/") > 4
            if gone:
                status = "partial" if left or unclear or dynamic else "model_covered"
            elif left:
                status = "referenced"
            elif unclear:
                status = "unverified"
            else:
                status = "no_model_evidence"
            if status != "model_covered":
                remaining.add(target)
            counts[target.split("/")[1]][status] += 1
            writer.writerow([target, status, len(gone), len(left), len(unclear), min(gone, default=""),
                             min(left, default=""), min(evidence[target], default=""),
                             "dynamic gear" if dynamic else ""])
    with (folder / "ModelScanGaps.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["layer", "unread_json"])
        for label, paths in (("mod", unscanned), ("pack", unknown)):
            writer.writerows((label, path) for path in sorted(paths))
    with (folder / "Remaining.txt").open("w", encoding="utf-8") as file:
        file.writelines(path + "\n" for path in sorted(remaining))
    details = dict(mod_json=len(originals), pack_json=len(packs), mod_json_unread=len(unscanned),
                   pack_json_unread=len(unknown))
    return counts, details


def inventory(folder, overrides, vanilla_models):
    with (folder / "ModelChanges.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["resource", "kind", "parent", "local_bindings"])
        for name, contents in sorted((overrides | vanilla_models).items()):
            data = json.loads(contents)
            kind = "model"
            if name in vanilla_models:
                kind = "bed repair"
            elif "/athena/" in name:
                kind = "connected roles" if data else "flat fallback"
            elif "/blockstates/" in name:
                kind = "blockstate"
            bindings = data.get("ctm_textures", textures(data))
            writer.writerow([name, kind, data.get("parent", ""), json.dumps(bindings, sort_keys=True)])
