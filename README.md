# Minecraft TexturePack Builder

Recovered Scatternauts builder v1.8.1 (Minecraft 1.21.1 / NeoForge).

Start with [the original builder README](ResourcePacks/README.md), which documents the commands, profiles, remapping passes, source pins, installation and refresh semantics. Python 3.10+; Windows entry point `ResourcePacks/Build.cmd`. Keep local Cache and generated resource packs outside Git. Close Minecraft before installation.

## Continuation

- `ResourcePacks/` is the canonical recovered source, including donor manifests, runtime routes, Silent Gear mapping, atlas sharing and tests.
- `TestResults/` contains the original v1.8.1 reports and observed v1.7 atlas inventory.
- `Archives/` contains supplementary original audit, remap and gallery artifacts. These are historical evidence, not replacements for the canonical builder.
- The v1.8.1 GUI model compatibility fix is documented in the original README. The user reported successful full-stack loading. The 32K block atlas is still large; do not confuse texture deduplication with Tessera's separate GPU compression work.
- Tessera experiments are tracked separately at https://github.com/scatterlogical/Tessera/tree/fix/tiled-atlas-compression. The Fiery test pack removes seven incompatible sprite registrations for compression testing; it is not a general production fix.
- Preserve donor remapping and geometry substitution rather than introducing image processing. Re-audit against the actual current mod JARs and resource pack stack before extending mappings. Do not redistribute third-party artwork without permission.

This is a recovered source snapshot, not a fresh build or runtime validation. Historical report counts are not current coverage guarantees.
