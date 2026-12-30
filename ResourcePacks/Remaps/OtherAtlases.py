"""Minecraft 1.21.1 uses different sprite prefixes for these four atlases."""

from collections import defaultdict
import json
import re
import zipfile

from . import Gardens, General


WOODS = {
    "aurum": "birch", "cherry": "cherry", "edelwood": "dark_oak", "fungyss": "crimson",
    "treated_wood": "spruce", "otherplanks": "warped", "canopy": "jungle", "dark": "dark_oak",
    "mangrove": "mangrove", "mining": "spruce", "sorting": "birch", "time": "acacia",
    "transformation": "warped", "twilight_oak": "oak", "ancient_root": "dark_oak", "grongle": "spruce",
    "smogstem": "crimson", "wigglewood": "warped",
}
SEQUENCES = {
    "shockwave": "sonic_boom", "sparkle": "spark", "shock_wave": "sonic_boom", "smoke/big_smoke": "big_smoke",
    "plume/plume": "big_smoke", "sandstorm": "big_smoke", "magic_glint": "glitter", "magic_hit": "spark",
    "cheese_bubble_pop": "bubble_pop", "splashdown_spray": "splash", "ignis_soul_swing": "sweep",
    "ignis_swing": "sweep", "scylla_swing": "sweep", "magic_explosion": "explosion", "custom_explosion": "explosion",
    "bomb_explosion": "explosion", "lightning_explosion": "explosion", "ignis_explode": "explosion",
    "ignis_abyss_explode": "explosion", "ignis_soul_explode": "explosion", "spell_explosion": "explosion",
}
SINGLES = {
    "siren_music": "note", "rcs_steam": "big_smoke_0", "magic_glint": "glint", "particle_glow": "glow",
    "rarity_glow": "glow", "spark": "spark_0", "sparkle": "glitter_0", "pixie_dust": "glitter_0",
    "magnetic_glow": "glow", "cheese_bubble": "bubble", "serpent_bubble": "bubble", "leaf": "leaf_0",
    "petal": "cherry_0", "blood_drip": "drip_fall",
}
EFFECTS = {
    "venom": "poison", "confusion": "nausea", "misfortune": "unluck", "soft_fall": "slow_falling",
    "spectral_sight": "night_vision", "spectral_vision": "night_vision", "ghost_form": "invisibility",
    "incognito": "invisibility", "vanishing": "invisibility", "double_jump": "jump_boost",
    "bounce": "jump_boost", "stuffed": "saturation", "darkened": "darkness", "suspended": "levitation",
    "fire_cloak": "fire_resistance", "hard_cloak": "resistance", "rage": "strength", "ripper_invis": "invisibility",
}


def _particles(originals, active, runtime):
    prefix = "assets/minecraft/textures/particle/"
    groups = defaultdict(list)
    for path in sorted(originals):
        if "/textures/particle/" not in path or not path.endswith(".png") or not General.split_resource(path):
            continue
        stem = path.split("/textures/particle/")[1][:-4]
        match = re.fullmatch(r"(.+?)_?([0-9]+)", stem)
        soul = runtime and path.startswith("assets/forbidden_arcanus/") and match and match[1] == "soul"
        if match and (match[1] in SEQUENCES or soul):
            groups[path.split("/")[1], match[1]].append((int(match[2]), path))
        else:
            yield path, prefix + SINGLES.get(stem, stem) + ".png"
    for (_, group), frames in groups.items():
        if any(path in active or path + ".mcmeta" in originals for _, path in frames):
            continue
        donor = prefix + SEQUENCES.get(group, group) + "_"
        seq = [donor + str(i) + ".png" for i in range(64) if donor + str(i) + ".png" in active]
        if len(seq) < 2 or any(name + ".mcmeta" in active for name in seq):
            continue
        for i, (_, path) in enumerate(sorted(frames)):
            yield path, seq[round(i * (len(seq) - 1) / max(1, len(frames) - 1))]


def _propose(originals, active, runtime):
    for path, source in Gardens.signs(originals, active):
        yield path, source, "signs" if "/entity/" in path else "loose"
    for path in sorted(originals):
        if not path.endswith(".png") or not General.split_resource(path):
            continue
        namespace, relative = General.split_resource(path)
        if relative.startswith("entity/signs/") and namespace != "productivetrees":
            name = relative.split("/")[-1]
            if name in WOODS:
                folder = relative.rpartition("/")[0]
                yield path, f"assets/minecraft/textures/{folder}/{WOODS[name]}.png", "signs"
        elif relative.startswith("entity/chest/") and namespace == "twilightforest":
            wood, _, face = relative[13:].partition("/")
            if wood not in WOODS or face not in ("single", "left", "right", "trapped", "trapped_left", "trapped_right"):
                continue
            if face.startswith("trapped"):
                yield path, "assets/minecraft/textures/entity/chest/" + face + ".png", "chests"
            else:
                role = "" if face == "single" else face + "_"
                yield path, "assets/sophisticatedstorage/textures/entity/chest/" + role + WOODS[wood] + ".png", "chests"
        elif relative.startswith("mob_effect/"):
            name = relative[11:]
            yield path, "assets/minecraft/textures/mob_effect/" + EFFECTS.get(name, name) + ".png", "mob_effects"
    for path, source in _particles(originals, active, runtime):
        yield path, source, "particles"


# Only standalone icons or audited equipment parts. Skip composite screen layouts from other game versions.
ICONS = (
    "assets/structurize/textures/gui/buildtool/", "assets/evilcraft/textures/broom_part/",
    "assets/evilcraft/textures/particle/", "assets/dyenamicsandfriends/textures/entity/",
)


def generate(originals, active, origins, stack, extended, runtime=False):
    rows, loose = {}, {}
    atlases = defaultdict(list)
    paths = {p.name: p for p in stack}
    grouped = defaultdict(list)
    for target, source, atlas in _propose(originals, active, runtime):
        if target in active or source not in active or active[source] == originals[target] or target in rows:
            continue
        if target + ".mcmeta" in originals or source + ".mcmeta" in active:
            continue
        pack = origins[source]
        row = dict(target=target, source=source, source_pack=pack, original_member=source,
                   tier="max-" + atlas, rule="Matching role in " + atlas, atlas=atlas)
        if atlas == "loose":
            if pack in paths:
                grouped[paths[pack]].append(row)
            continue
        sprite = General.sprite_name(target)
        if atlas in ("particles", "mob_effects"):
            sprite = sprite.replace(":particle/", ":").replace(":mob_effect/", ":")
        atlases[atlas].append(dict(type="minecraft:single", resource=General.sprite_name(source), sprite=sprite))
        rows[target] = row
    for path, items in grouped.items():
        with zipfile.ZipFile(path) as archive:
            for row in items:
                data = archive.read(row["source"])
                if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError("Invalid hanging sign source in " + path.name)
                loose[row["target"]] = data
                rows[row["target"]] = row
    for path, entry in extended:
        if not entry.get("id", "").startswith("forum-"):
            continue
        with zipfile.ZipFile(path) as archive:
            for name, info in archive.NameToInfo.items():
                if not name.startswith(ICONS) or not General.split_resource(name):
                    continue
                if name not in originals or name in active or name in rows:
                    continue
                if name + ".mcmeta" in originals or name + ".mcmeta" in archive.NameToInfo:
                    continue
                if originals[name] == [info.file_size, f"{info.CRC:08x}"]:
                    continue
                loose[name] = archive.read(name)
                rows[name] = dict(target=name, source=name, source_pack=path.name, original_member=name,
                                  tier="max-loose", rule="Same resource path in forum patch", atlas="loose")
    files = {"assets/minecraft/atlases/" + key + ".json": json.dumps({"sources": items}, sort_keys=True)
             for key, items in atlases.items()}
    return rows, files, loose
