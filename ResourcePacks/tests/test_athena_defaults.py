import json
from pathlib import Path
import tempfile
import unittest

import Build
from Remaps import AtlasSharing


class AthenaTests(unittest.TestCase):
    def test_deduplication_uses_athena_lookup_order(self):
        for namespace in ("chisel", "chipped", "oritech", "excessive_utilities"):
            with self.subTest(namespace=namespace), tempfile.TemporaryDirectory() as directory:
                state = f"assets/{namespace}/blockstates/group/example.json"
                explicit = state.replace("/blockstates/", "/athena/")
                old = namespace + ":block/z"
                keep = namespace + ":block/a"
                aliases = {s: {"resource": "donor:test", "sprite": s} for s in (old, keep)}
                base = {"athena:loader": "athena:ctm", "ctm_textures": {"empty": old}}
                flat = {"variants": {"": {"model": namespace + ":block/example"}}}
                for packs in ({state: flat}, {}):
                    remaining, removed, generated, _ = AtlasSharing.share(
                        "model", aliases, {s: {} for s in aliases}, {state: base}, packs, {}, set(),
                        [], None, Path(directory))
                    self.assertIn(old, removed)
                    self.assertIn(keep, remaining)
                    self.assertEqual(json.loads(generated[explicit])["ctm_textures"]["empty"], keep)
                    self.assertEqual(base["ctm_textures"]["empty"], old)
                    if packs:
                        self.assertNotIn(state, generated)
                for data in (b"{}", b'{"athena:loader":"athena:giant","width":2}'):
                    _, _, generated, _ = AtlasSharing.share(
                        "model", aliases, {s: {} for s in aliases}, {state: base}, {}, {explicit: data},
                        set(), [], None, Path(directory))
                    self.assertEqual(generated[explicit], data)


class DefaultTests(unittest.TestCase):
    def test_max(self):
        args = Build.parse_arguments([])
        self.assertEqual((args.profile, args.remaps, args.flat_connected, args.geometry, args.gui_atlas,
                          args.bee_tint, args.atlas_sharing), ("full", "max", True, "all", "all", "extended", "model"))
        self.assertFalse(args.flat_fusion or args.install or args.refresh)

    def test_other_modes(self):
        for mode in ("exact", "standard", "wide", "all"):
            args = Build.parse_arguments(["--remaps", mode])
            self.assertEqual((args.geometry, args.bee_tint, args.flat_connected), ("off", "off", False))
        args = Build.parse_arguments(["--skip-runtime"])
        self.assertEqual((args.geometry, args.bee_tint), ("off", "off"))

    def test_overrides(self):
        args = Build.parse_arguments(["--no-flat-connected", "--geometry", "off", "--bee-tint", "off",
                                      "--gui-atlas", "regions", "--refresh"])
        self.assertEqual((args.geometry, args.bee_tint, args.flat_connected, args.gui_atlas),
                         ("off", "off", False, "regions"))
        self.assertTrue(args.refresh)
