"""Read texture and model inventories without changing the instance."""
import io
import json
from pathlib import Path, PurePosixPath
import zipfile


def relevant_asset(name):
    parts = PurePosixPath(name).parts
    return (
        len(parts) >= 4
        and parts[0] == "assets"
        and parts[2] in ("textures", "models", "blockstates", "athena", "atlases")
        and name.endswith((".png", ".png.mcmeta", ".json"))
    )


def archive_inventory(archive, nested=False, depth=0):
    result = {"assets": {}, "nested_jars": {}, "errors": []}
    for entry in archive.infolist():
        name = entry.filename
        if relevant_asset(name):
            result["assets"][name] = [entry.file_size, f"{entry.CRC:08x}"]
        elif nested and depth < 4 and name.startswith("META-INF/") and name.endswith(".jar"):
            try:
                with zipfile.ZipFile(io.BytesIO(archive.read(entry))) as child:
                    result["nested_jars"][name] = archive_inventory(child, nested=True, depth=depth + 1)
            except (OSError, RuntimeError, zipfile.BadZipFile) as error:
                result["errors"].append(f"{name}: {error}")
    if "pack.mcmeta" in archive.namelist():
        try:
            result["pack_metadata"] = json.loads(archive.read("pack.mcmeta"))
        except (UnicodeError, ValueError, RuntimeError) as error:
            result["errors"].append(f"pack.mcmeta: {error}")
    return result


def directory_inventory(directory):
    result = {"assets": {}, "nested_jars": {}, "errors": []}
    for path in (directory / "assets").rglob("*"):
        if path.is_file():
            relative = path.relative_to(directory).as_posix()
            if relevant_asset(relative):
                result["assets"][relative] = [path.stat().st_size, None]
    metadata = directory / "pack.mcmeta"
    if metadata.is_file():
        try:
            result["pack_metadata"] = json.loads(metadata.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, ValueError) as error:
            result["errors"].append(f"pack.mcmeta: {error}")
    return result


def collect(source, nested=False):
    if source.is_dir():
        return directory_inventory(source)
    try:
        with zipfile.ZipFile(source) as archive:
            return archive_inventory(archive, nested=nested)
    except (OSError, RuntimeError, zipfile.BadZipFile) as error:
        return {"assets": {}, "nested_jars": {}, "errors": [str(error)]}


def read_pack_selection(instance):
    selected = {}
    options = instance / "options.txt"
    if options.is_file():
        for line in options.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            key, _, value = line.partition(":")
            if key in ("resourcePacks", "incompatibleResourcePacks"):
                try:
                    selected[key] = json.loads(value)
                except ValueError:
                    selected[key] = value
    return selected

