"""Match moved items and material families using path and archive metadata."""
from collections import defaultdict
import re

from . import General

# The same name in these roles frequently denotes only part of an icon or a UV-mapped model.
SKIP = re.compile(r"/(?:bucket_content|armor|overlays?|masks?|fluids?|liquid|multipart|entity|gui|particles?|"
                  r"banner|palette|unused|templates?|font|generated|models?|equipment_layers|special)/")
CROSS = {
    "allthearcanistgear": ("allthemodium",),
    "appmek": ("ae2",),
    "twilightforest": ("minecraft", "thermal_extra"),
    "chipped": ("minecraft", "biomesoplenty"),
    "ars_nouveau": ("ars_nouveau",),
    "neovitae": ("bloodmagic",),
    "sgearmetalworks": ("tconstruct", "tinker", "productivemetalworks"),
    "easy_villagers": ("minecraft",),
    "dndecor": ("create", "createdeco"),
    "stevescarts": ("stevescarts2",),
}


def identity(path):
    parts = path.split("/")
    return parts[1].lower(), parts[3].rstrip("s"), re.sub("[_-]", "", parts[-1][:-4].lower())


def useful(name):
    return (not SKIP.search(name) and not re.search(r"/(main_generic|rod_generic|blank|broken|_highlight)", name)
            and not name.startswith("assets/silentgear/textures/item/") and not name.endswith("_overlay.png"))


def renamed(targets, sources, mods, active, prior):
    names = defaultdict(list)
    for donor in sorted(sources):
        if useful(donor):
            names[identity(donor)].append(donor)
    for target in sorted(targets):
        if not useful(target) or General.special(target):
            continue
        namespace, kind, leaf = identity(target)
        if len(leaf) < 5 or leaf in {"button", "front", "back", "bottom", "light", "normal", "inactive", "active"}:
            continue
        for candidate in (namespace,) + CROSS.get(namespace, ()):
            options = names.get((candidate, kind, leaf), ())
            if len(options) == 1:
                yield target, options[0], "Normalised filename and role in a related mod or older release"
                break


def fallback(targets, sources, mods, rows):
    # A matched original may itself have moved. Point straight to the physical donor, never to another alias.
    by_original = defaultdict(set)
    for row in rows:
        target = row["target"]
        donor = row.get("original_member", row["source"])
        if useful(target) and donor in sources and not row.get("region") and mods[target][1]:
            by_original[identity(target)[:2], tuple(mods[target])].add(donor)
    for target in sorted(targets):
        if not useful(target) or General.special(target) or not mods[target][1] or mods[target][0] <= 100:
            continue
        options = by_original.get((identity(target)[:2], tuple(mods[target])), ())
        if len(options) == 1:
            yield target, next(iter(options)), "Identical original size and CRC in the same mod and role"
