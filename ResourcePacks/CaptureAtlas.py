"""Capture the actual sprite-holder inventory from a Minecraft Stitcher failure log."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re


HOLDER = re.compile(r"Holder\[entry=SpriteContents\{name=([^,]+), frameCount=(\d+), "
                    r"height=(\d+), width=(\d+)\}, width=(\d+), height=(\d+)\]")


def capture(source, destination):
    rows = {}
    snapshot = None
    latest = None
    digest = hashlib.sha256()
    with source.open("rb") as stream:
        for raw in stream:
            digest.update(raw)
            line = raw.decode("utf-8", errors="replace")
            if " Unable to fit:" in line or "]: Unable to fit:" in line:
                if rows:
                    latest = snapshot, rows
                snapshot = line.rstrip()
                rows = {}
            if match := HOLDER.search(line):
                rows[match[1]] = tuple(map(int, match.groups()[1:]))
    if rows:
        latest = snapshot, rows
    if latest is None:
        raise ValueError("No Stitcher holder inventory was found in the log.")
    snapshot, rows = latest
    destination.parent.mkdir(parents=True, exist_ok=True)
    counts, pixels = Counter(), Counter()
    with destination.open("w", newline="", encoding="ascii") as stream:
        writer = csv.writer(stream)
        writer.writerow(["sprite", "frames", "sprite_height", "sprite_width", "packed_width",
                         "packed_height", "packed_pixels"])
        for name, (frames, height, width, packed_width, packed_height) in sorted(rows.items()):
            area = packed_width * packed_height
            writer.writerow([name, frames, height, width, packed_width, packed_height, area])
            namespace = name.split(":", 1)[0]
            counts[namespace] += 1
            pixels[namespace] += area
    summary = {
        "source_log": source.name, "source_sha256": digest.hexdigest(), "failure": snapshot,
        "sprite_count": len(rows), "packed_pixels": sum(pixels.values()),
        "namespace_counts": dict(counts), "namespace_pixels": dict(pixels),
        "note": "Measured holder allocation from a failed atlas, not PNG dimensions or a successful atlas. "
                "Historical reference only; never used to remove assets automatically.",
    }
    destination.with_suffix(".json").write_text(json.dumps(summary, indent=2) + "\n", encoding="ascii")
    print(f"{len(rows):,} sprites, {sum(pixels.values()):,} packed pixels: {destination}")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".csv":
        parser.error("Output must be a .csv path.")
    capture(args.log, args.output)


if __name__ == "__main__":
    main()
