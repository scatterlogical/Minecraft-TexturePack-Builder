"""Optional model-based substitutions for the v1.5 unresolved runtime sample."""

from collections import Counter
import csv

from . import CataclysmShields, GateZero, MagicGeometry, Oritech


def generate(mode, jars, originals, active, reserved, stack, libraries, runtime):
    """Direct PNG destinations, private atlas inputs and displaced model paths have separate accounting."""
    blocked = set(reserved)
    blocked.update(k for k, row in runtime.items() if row["status"] not in {"unmapped", "no_verified_donor"})
    modules = [GateZero, MagicGeometry]
    if mode == "all":
        modules.extend([Oritech, CataclysmShields])
    models, files, records = {}, {}, {}
    for module in modules:
        replacements, images, rows = module.generate(jars, originals, active, blocked, stack, libraries)
        if not rows and (replacements or images):
            raise ValueError("Orphaned geometry output in " + module.__name__)
        output = set(replacements) | set(images) | set(rows)
        if output & (blocked | active.keys()) or not rows.keys() <= runtime.keys():
            raise ValueError("Unexpected geometry collision in " + module.__name__)
        for target, row in rows.items():
            kind = "geometry_copy" if target in images else "geometry_model"
            if kind == "geometry_copy" and not images[target].startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError("Invalid donor PNG at " + target)
            if kind == "geometry_model" and row["source"] not in images and row["source"] not in active:
                raise ValueError("Unresolved model material for " + target)
            row.update(method=kind, family=module.__name__.split(".")[-1])
        models.update(replacements)
        files.update(images)
        records.update(rows)
        blocked.update(output)
    return models, files, records


def audit(folder, mode, models, files, records, runtime):
    """Only report model substitutions that the final dependency scan actually credited."""
    with (folder / "ModelCoverage.csv").open(encoding="utf-8", newline="") as handle:
        covered = {row["path"] for row in csv.DictReader(handle) if row["status"] == "model_covered"}
    counts = Counter()
    fields = ["target", "family", "method", "model", "source_pack", "original_member", "source", "rule"]
    with (folder / "GeometryCoverage.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fields, extrasaction="ignore")
        writer.writeheader()
        for target, row in sorted(records.items()):
            method = row["method"]
            if method == "geometry_model" and target not in covered:
                method = "geometry_unconfirmed"
            else:
                counts[row["family"]] += 1
            runtime[target].update(status=method, rule=row["rule"], member=row["original_member"],
                                   source_pack=row["source_pack"])
            writer.writerow(dict(row, method=method))
    return dict(mode=mode, credited=sum(counts.values()), families=dict(counts), models=sorted(models),
                png_members=len(files), unconfirmed=len(records) - sum(counts.values()))
