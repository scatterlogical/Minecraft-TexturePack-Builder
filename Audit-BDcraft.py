"""Export texture and model inventories without extracting or changing the instance."""
import argparse
import io
import json
import os
from pathlib import Path, PurePosixPath
import zipfile


def relevant_asset(name):
    parts = PurePosixPath(name).parts
    return (
        len(parts) >= 4
        and parts[0] == "assets"
        and parts[2] in ("textures", "models", "blockstates", "atlases")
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


def default_instance():
    prism = Path(os.environ.get("APPDATA", "")) / "PrismLauncher"
    return prism / "instances" / "Scatternauts - Development" / "minecraft"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", nargs="?", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent /
                        "Scatternauts-BDcraft-Inventory.zip")
    args = parser.parse_args()
    instance = args.instance or default_instance()
    if not (instance / "mods").is_dir():
        if args.instance is not None:
            parser.error(f"No mods directory found under {instance}")
        print("Enter the path to the instance's minecraft directory:")
        instance = Path(input("> ").strip().strip('"'))
        if not (instance / "mods").is_dir() and (instance / "minecraft" / "mods").is_dir():
            instance = instance / "minecraft"
    if not (instance / "mods").is_dir():
        parser.error("The selected minecraft directory has no mods directory.")
    if not (instance / "resourcepacks").is_dir():
        parser.error("The selected minecraft directory has no resourcepacks directory.")
    mods = {}
    packs = {}
    for path in sorted((instance / "mods").glob("*.jar")):
        print(f"Scanning mod: {path.name}", flush=True)
        mods[path.name] = collect(path, nested=True)
    for path in sorted((instance / "resourcepacks").iterdir()):
        if path.name.lower().endswith(".zip") or (path.is_dir() and (path / "pack.mcmeta").is_file()):
            print(f"Scanning pack: {path.name}", flush=True)
            packs[path.name] = collect(path)
    extra_assets = {}
    kubejs = instance / "kubejs"
    if (kubejs / "assets").is_dir():
        extra_assets["kubejs"] = directory_inventory(kubejs)
    report = {
        "schema": 1,
        "selected_packs": read_pack_selection(instance),
        "mods": mods,
        "resourcepacks": packs,
        "other_assets": extra_assets,
    }
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as out:
        out.writestr("inventory.json", json.dumps(report, separators=(",", ":"), ensure_ascii=True))
    print(f"Finished: {len(mods)} mod JARs and {len(packs)} packs.")
    print(f"Upload this ZIP: {args.output.resolve()}")


if __name__ == "__main__":
    main()
