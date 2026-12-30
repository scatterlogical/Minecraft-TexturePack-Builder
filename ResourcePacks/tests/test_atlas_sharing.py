"""Focused validation of atlas-sharing semantics; no Minecraft or image decoding required."""
import json
from pathlib import Path
import re
import tempfile
import unittest
import zipfile

from Remaps import AtlasSharing


class AtlasSharingTests(unittest.TestCase):
    def test_redirects_retirement_regions_and_runtime_protection(self):
        def sprite(name):
            return "chipped:block/" + name

        names = ("a", "b", "runtime", "opaque", "highest", "retired", "other_region", "custom", "unique")
        aliases = {sprite(name): {"type": "minecraft:single", "resource": "donor:private/texture",
                                  "sprite": sprite(name)} for name in names}
        records = {key: {} for key in aliases}
        records[sprite("other_region")]["region"] = {"x": 1, "y": 0, "divisor_x": 2, "divisor_y": 2,
                                                    "width": 1, "height": 1}
        aliases[sprite("unique")]["resource"] = "donor:private/unique"

        def path(name):
            return "assets/chipped/models/block/" + name + ".json"

        originals = {path(name): {"parent": "minecraft:block/cube_all", "textures": {"all": sprite(name)}}
                     for name in names}
        originals[path("opaque")]["extra"] = {"target": sprite("opaque")}
        originals[path("custom")]["loader"] = "other:custom"
        originals["assets/chipped/blockstates/a.json"] = {
            "athena:loader": "athena:ctm", "ctm_textures": {"particle": sprite("a")},
            "variants": {"": {"model": sprite("a")}}}
        overrides = {path("retired"): json.dumps({"textures": {"all": sprite("a")}}).encode("ascii")}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = root / "fixture.jar"
            with zipfile.ZipFile(archive, "w") as output:
                output.writestr("example/Renderer.class", b"\x00chipped:block/runtime\x00")
            remaining, removed, rewritten, stats = AtlasSharing.share(
                "model", aliases, records, originals, {}, overrides, {path("highest")}, [archive],
                None, root, {sprite("a"): 16384})
            self.assertEqual(removed, {sprite("a"), sprite("b"), sprite("retired")})
            self.assertIn(sprite("other_region"), remaining)
            self.assertIn(sprite("runtime"), remaining)
            self.assertIn(sprite("opaque"), remaining)
            self.assertIn(sprite("custom"), remaining)
            self.assertIn(sprite("highest"), remaining)
            self.assertIn(sprite("unique"), remaining)
            replacement = records[sprite("a")]["shared_sprite"]
            self.assertIn(replacement, remaining)
            self.assertEqual(json.loads(rewritten[path("a")])["textures"]["all"], replacement)
            state = json.loads(rewritten["assets/chipped/blockstates/a.json"])
            self.assertEqual(state["ctm_textures"]["particle"], replacement)
            self.assertEqual(state["variants"][""]["model"], sprite("a"))
            self.assertEqual(stats["historical_estimated_pixels_saved"], 16384)
            self.assertEqual(stats["retired_aliases"], 1)
            self.assertEqual(originals[path("a")]["textures"]["all"], sprite("a"))
            for key in aliases:
                ns, name = key.split(":")
                matches = any(re.fullmatch(f["pattern"]["namespace"], ns) and
                              re.fullmatch(f["pattern"]["path"], name) for f in AtlasSharing.filters(removed))
                self.assertEqual(matches, key in removed)

    def test_distinct_source_and_sheet_regions_do_not_merge(self):
        a = {"resource": "donor:sheet"}
        left = {"region": {"divisor_x": 2, "divisor_y": 2, "x": 0, "y": 0, "width": 1, "height": 1}}
        right = {"region": dict(left["region"], x=1)}
        self.assertNotEqual(AtlasSharing.key_for(a, left), AtlasSharing.key_for(a, right))
        self.assertNotEqual(AtlasSharing.key_for(a, left), AtlasSharing.key_for(a, {}))

    def test_custom_parent_is_opaque(self):
        graph = {
            "assets/chipped/models/block/template.json": {"loader": "other:custom"},
            "assets/chipped/models/block/child.json": {
                "parent": "chipped:block/template", "textures": {"all": "chipped:block/child"}},
        }
        uses, opaque = AtlasSharing.inspect_graph(graph, {"chipped:block/child"})
        self.assertFalse(uses)
        self.assertIn("chipped:block/child", opaque)


if __name__ == "__main__":
    unittest.main()
