"""Enable only complete Chisel Reborn tile sets referenced by the installed models."""

from collections import defaultdict
import json
import zipfile
import zlib

from . import Tiles


def _matches(archive, name, active):
    entry = archive.NameToInfo.get(name)
    return entry is not None and (name not in active or active[name] == [entry.file_size, f"{entry.CRC:08x}"])


def _cube(archive, active, block, textures):
    path = "assets/chisel/models/block/" + block + ".json"
    if not _matches(archive, path, active):
        return False
    model = json.loads(archive.read(path))
    return model == {"parent": "block/cube_all", "textures": textures}


def _validated(archive, active, block, paths):
    state_path = "assets/chisel/blockstates/" + block + ".json"
    athena_path = "assets/chisel/athena/" + block + ".json"
    if athena_path in active or athena_path in archive.NameToInfo or state_path not in archive.NameToInfo:
        return
    sprite = "chisel:block/" + block
    base = "assets/chisel/textures/block/" + block + ".png"
    if base not in archive.NameToInfo or not _cube(archive, active, block, {"all": sprite}):
        return
    # ATM10 replaces the native states with this exact cube. Never replace a different pack's custom state.
    flattened = not _matches(archive, state_path, active)
    if flattened:
        simple = ('{\n  "variants": {\n    "": { "model": "' + sprite + '" }\n  }\n}').encode("ascii")
        if active[state_path] != [len(simple), f"{zlib.crc32(simple):08x}"]:
            return
    for path in paths:
        if path not in archive.NameToInfo or path in active:
            return
        if path + ".mcmeta" in archive.NameToInfo or path + ".mcmeta" in active:
            return
    data = archive.read(state_path)
    state = json.loads(data)
    if not isinstance(state, dict):
        return
    refs = ["chisel:block/ctm/" + block + "/" + str(index) for index in range(len(paths))]
    loader = state.get("athena:loader")
    if loader is not None:
        expected = {"variants": {"": {"model": sprite}}, "athena:loader": loader}
        if loader == "athena:ctm" and len(refs) == 5:
            expected["ctm_textures"] = dict(zip(("particle", *Tiles.ROLES), refs))
        elif loader == "athena:giant" and len(refs) == 4:
            expected["ctm_textures"] = dict(zip(("1", "2", "3", "4"), refs), particle=sprite)
            expected.update(width=2, height=2)
        else:
            return
        if state == expected:
            if block in Tiles.ARRAY_REPEATS:
                if loader != "athena:ctm":
                    return
                # Corresponding Garden arrays are position-based 2x2 sheets, unlike Reborn's CTM.
                # Keep slot 0 as the particle and bind slots 1 through 4 to the native repeat positions.
                expected["athena:loader"] = "athena:giant"
                expected["ctm_textures"] = dict(zip(("particle", "1", "2", "3", "4"), refs))
                expected.update(width=2, height=2)
                return athena_path, json.dumps(expected, sort_keys=True).encode("ascii")
            # Athena consults the underlying blockstate stack unless an explicit athena/ file intercepts it.
            return athena_path, None
        return
    variants = [{"model": sprite + "_" + str(index), "weight": 1} for index in range(len(refs))]
    if state != {"variants": {"": variants}}:
        return
    for index, ref in enumerate(refs):
        if not _cube(archive, active, block + "_" + str(index), {"all": ref, "particle": sprite}):
            return
    return state_path, data if flattened else None


def _complete(jars, active, candidates):
    groups = defaultdict(set)
    for path in candidates:
        if not path.startswith(Tiles.ROOT):
            continue
        match = Tiles.TILES.fullmatch(path[len(Tiles.ROOT):])
        if match:
            groups[match[1] + "/" + match[2]].add(path)
    if not groups:
        return
    for file in jars:
        with zipfile.ZipFile(file) as archive:
            if not any(path.startswith("assets/chisel/blockstates/") for path in archive.NameToInfo):
                continue
            for block in sorted(groups):
                paths = [Tiles.ROOT + block + "/" + str(i) + ".png" for i in range(len(groups[block]))]
                if set(paths) != groups[block]:
                    continue
                try:
                    result = _validated(archive, active, block, paths)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    continue
                if result:
                    yield paths, result


def tiles(jars, outstanding, sheets, active):
    """Yield approved atlas rules only when the installed Chisel state uses the expected roles."""
    proposals = {row[0]: row for row in Tiles.propose(outstanding, sheets)}
    for paths, _ in _complete(jars, active, proposals):
        for path in paths:
            yield proposals[path]


def restore(jars, active, covered):
    """Return weighted or giant overrides and flat mode exclusions. Coverage uses full PNG paths."""
    states, connected = {}, set()
    for _, (path, data) in _complete(jars, active, covered):
        if path.startswith("assets/chisel/athena/"):
            connected.add(path)
        if data is not None:
            states[path] = data
    return states, connected
