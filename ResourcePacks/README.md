# Builder v1.8.2

Remove the temporary Athena test overlay before using this build. Keep the existing Cache.
Close Minecraft and run `Build.cmd --install` for the Full max stack. With the same active stack,
`Build.cmd --refresh` updates the two generated packs only. Reload with F3+T after success.
Installation and refresh remain explicit. The optional bee world pack is generated separately.

The default profile is Full. Max defaults to flat fallback, model atlas sharing, all geometry,
all GUI routes and extended bee tint. Fusion flattening stays off. Use `--no-flat-connected`,
`--geometry off`, `--gui-atlas off` or `--bee-tint off` to opt out. Other remap modes retain
their earlier defaults. Skipping runtime routes also disables implicit geometry and bee generation.

Atlas sharing now follows Athena's blockstate fallback even when an upper pack supplies a plain state.
Redirected bindings get explicit Athena definitions. Existing definitions, including intentional empty
overrides, still take priority. Check Chisel and Chipped in the gallery, including adjacent blocks.

# Builder v1.8.1

Extract over v1.8, keeping Cache. Close Minecraft and repeat the previous build with --install.
Identical GUI model entries are accepted. If the GUI ZIP supplies different bytes for a verified
compatibility model, the builder adds Scatternauts-Vanilla-Model-Compat.zip after the GUI pack.
This extra pack contains only pack metadata and the conflicting verified vanilla models.
Keep it in the deployment capture when present. A later install deselects it when unnecessary.
The GUI ZIP remains unchanged. Refresh still requires the same active stack and hashes for
all packs outside the donor/remap pair. A changed stack requires --install.

# Scatternauts resource-pack builder v1.8

Minecraft Java 1.21.1 with NeoForge. Runs on Python 3.10 or newer using the standard library.
This dev archive contains code, source pins and reports. All artwork stays in the local cache or generated output.

## Dev test for v1.8: texture atlas sharing

The v1.7 Full launch failed with 83,375 sprite holders, 1,114,651,392 packed pixels.
ModernFix's faster stitcher spent over 18 minutes of CPU time packing that atlas. With the faster
stitcher disabled, vanilla reported that the atlas would not fit. The game then automatically cleared
its selected resource packs. Keep `mixin.perf.faster_texture_stitching=false` during the next test so
that a failed atlas produces a useful diagnostic rather than hanging.

Extract outside the instance. Keep the ResourcePacks folder intact and reuse your existing Cache.
With Minecraft closed, run the same max options used for the previous build. For example:

```bat
Build.cmd --profile full --remaps max --flat-connected --geometry all --gui-atlas all --bee-tint extended --install
```

Use `--install`, not `--refresh`, if Minecraft disabled the packs after the failed launch.
If you previously used a different geometry, flat-connected, flat-fusion or bee setting, keep that
setting. The sharing pass changes only the generated donor/remap pair and does not change the
upstream pack archives, mod JARs, config, or world data. Installation restores the selected pack
order in options.txt as before.

### Atlas sharing

Max mode enables `--atlas-sharing model` automatically for both profiles. Other modes retain the
v1.7 behavior unless sharing is explicitly requested:

| Mode | Behavior |
|---|---|
| model | Share identical donor source/crop via explicit vanilla model and Athena texture bindings, across eligible namespaces. |
| safe | Limit the sharing pass to selected declarative decor namespaces. |
| off | Keep all original sprite aliases, for diagnostic comparison. |

The builder examines effective model JSON, including inherited custom-loader models, existing pack
models, generated overrides and references in opaque fields. It retains aliases associated with
known dynamic-renderer namespaces, audited runtime lookups, literal runtime/data references,
highest-priority GUI models and unresolved uses. Model IDs, model parents, geometry, texture
coordinates, animation metadata, PNG bytes and other atlases are not changed. Identical crop
aliases are redirected to one retained name; unused former model-only alias names in the selected
decor families can also be retired. Minecraft 1.21.1 atlas filters prevent original raw PNGs under
those retired names from being restitched by older directory sources.

The runtime reference scan cannot prove the absence of dynamically constructed texture names.
Model mode is a dev trial, not a guarantee that every runtime lookup remains valid. If the gallery
shows missing textures, record them and try safe mode; off is the original, unoptimized behavior.
Do not attempt off with the Full failing stack unless its resolution or assets have changed.

Inspect `Generated/full/AtlasSharing.csv` and the `atlas_sharing` section of BuildReport.json. Reports
distinguish the actual count of reduced aliases calculated on the local build from historical pixel
estimates. The historical Full snapshot in TestResults enumerates the entire rejected atlas; it is
not used to decide which sprites to remove. The possible repeated-alias reduction before reference
protection is at most 15,974 eligible entries / approximately 212 million packed pixels for model
mode, with additional potential from retired singleton aliases. Actual savings will be lower or
different. The full mod JARs and installed resource packs are needed to measure the final result.

If another atlas fails, preserve the observed inventory with:

```bat
python CaptureAtlas.py "path-to-latest.log" "ObservedAtlas.csv"
```

This makes an inventory and summary JSON for comparisons. No image processing is performed.

## Historical v1.7 documentation and options

## Dev test for v1.7

Extract outside the instance. Keep the Remaps folder intact and reuse your existing Cache.
From ResourcePacks, run this for an already active Full max stack with the v1.6 gallery settings.

```bat
Build.cmd --profile full --remaps max --flat-connected --geometry all --gui-atlas all --bee-tint extended --refresh
```

Keep the profile and flat options you used previously. Replace full with lite for 64x.
For a build only, omit --refresh. For a first install, close the game and replace --refresh with --install.
The two client ZIPs keep their existing names and load order. Use **F3+T** after refresh.

### Sprite sheets and controls

The max mode defaults to `--gui-atlas all`. It uses Minecraft's own atlas loader and existing donor files.
The builder reads dimensions and fingerprints and copies original files intact. It never decodes or rewrites pixels.
Old sheets with invalid resource names are stored under valid private paths. No extra downloads or mods are needed.

| Choice | Client changes | Trial additions from the 5,766 |
|---|---|---:|
| off | Keep the v1.6 selection with the same other options | 0 |
| regions | GUI and flag regions from existing sheets | 85 |
| all | Regions, whole sprite aliases and controls with matching scaling metadata | 238 |

Both active choices cover two more Aether paths outside the 5,766. Partial Aether uses remain in the backlog.
The regions mode includes Supplementaries flags and ParCool's separate atlas. All includes approximate icons
and button states. Rebuild with `--gui-atlas regions` to compare, or `--gui-atlas off` to undo the client changes.
Keep runtime remaps on for this comparison. In a local run the ATM10 ZIPs can supply more sheets.
Inspect AtlasCoverage.csv and RuntimeRemaining.csv in Generated/full or Generated/lite for that build.

### Productive Bees world datapack

Max defaults to extended bee tint. The builder only generates a pack when it finds matching definitions, renderers and
ATM10 base layers. Both --install and --refresh leave all saves and server files alone.

- `--bee-tint safe` accepts the three explicit colors. Up to 37 species use this route.
- `--bee-tint extended` also accepts the mod's own color defaults. Up to 57 species use this route.

The generated JSON omits only the explicit beeTexture line so Productive Bees chooses its own tinted layers.
It keeps all conditions, colors, models and gameplay settings in the source definitions. This can cost a species
its unique markings. The check requires the reviewed Productive Bees 13.14.0 and GeckoLib 4.9.3 JARs.
The uru_metal entry also needs the reviewed Silent Gear Metalworks JAR. An existing skin or conflicting definition
takes priority. BeeTint.csv lists chosen definitions, colors, conditions and skips. With no eligible species
the builder writes only the audit and reports the skip.

1. Use a dev world first. For Full, copy `Generated/full/datapacks/Scatternauts-Bee-Tint.zip` into
   `minecraft/saves/<world>/datapacks/`. For Lite use the same filename from Generated/lite.
   On a dedicated server use the world's datapacks directory. Install just one ZIP per world.
2. Check any server-only overrides first. The builder can check local files and literal KubeJS paths.
   Dynamically generated data and other server packs can still replace the same definitions.
   This affects everyone in that world, including clients using different resource packs.
3. Run `/reload` and check `/datapack list enabled`. If previously disabled, use
   `/datapack enable "file/Scatternauts-Bee-Tint.zip"`. Rejoin if existing bees still look unchanged.
4. Compare several species from BeeTint.csv in normal, angry, nectar and angry-with-nectar states.
   Check glow and crystal layers. A client resource reload alone cannot reload server bee data.
5. To undo, use `/datapack disable "file/Scatternauts-Bee-Tint.zip"`, remove the ZIP from that world and reload.
   Rebuilding with `--bee-tint off` leaves previously installed world packs in place.

The ZIP is built from the local JARs each time to respect overrides and avoid shipping retrievable mod data.
Rebuild or remove that world pack before changing the source mods. Keep it outside the client sync group and Git.
The optional species stay in RuntimeRemaining.csv until their in-game use is established.

## Geometry trials from v1.6

Max defaults to all geometry. Use the same cache as before.
Neither trial adds a mod, a new download source or image processing. The existing max pack stack is required.
Run these commands from the extracted ResourcePacks folder. With the Full generated pair already active, use

```bat
Build.cmd --profile full --remaps max --flat-connected --geometry matched --refresh
```

For the wider test, including Oritech and the three new shield silhouettes, use

```bat
Build.cmd --profile full --remaps max --flat-connected --geometry all --refresh
```

Press F3+T after a successful refresh. Keep your existing connection flags and profile unchanged.
Change full to lite for the Lite stack. For first installation close Minecraft and replace --refresh with --install.
For a build in the output directory only, omit --refresh and --install.

| --geometry choice | What changes | Measured additions per profile |
|---|---|---:|
| off | No additional geometry | 0 |
| matched | Ars Elemancy, Not Enough Glyphs and Gate Zero | 40 |
| all (max default) | Matched plus Oritech and Cataclysm | 135 |

To return to v1.5, repeat your command with `--geometry off --gui-atlas off`. Keep runtime remaps enabled.
The older `--skip-runtime` switch also removes v1.5 runtime work and requires both geometry and bee tint off.
The interactive Windows launcher offers all three choices under max.
The two new modes only apply to checked versions and skip unavailable or conflicting families.

- Check Ars Elemancy armour, especially moving ornaments, and open and closed spell binders.
  The armour gives up some ornaments. The bindings and covers use the Ars Nouveau spellbook sheet.
- Check both Gate Zero blocks. All 116 original cuboids remain, with matching material sprites
  substituted for enamel cells. The particle choices also change.
- With all, check the Oritech deep drill, pump, generators and both doors in motion. Geometry and animations
  remain in place. The texture coordinates now point at original metal plate artwork. Some lettering,
  decals and camouflage disappear. Camo uses green metal.
- Also with all, check Cataclysm shields in inventory and in both hands while blocking.
  The shields share one Thermal Foundation shape with diamond, steel and copper finishes.

GeometryCoverage.csv records applied substitutions in the generated profile. Geometry copy rows change PNG
locations. Geometry model rows receive credit only through the model audit. The two types do not overlap.
The example TestResults folder uses the all setting. Local totals depend on the installed files.

## Test max with geometry off

Extract the archive anywhere outside the instance. Keep the Remaps folder with Build.cmd.
Keep the previous Cache folder if available. Run commands from ResourcePacks.

**If both previously generated ZIPs are already active in the same Full stack**, try

```bat
Build.cmd --profile full --remaps max --flat-connected --refresh
```

Wait for success before pressing **F3+T**. The two generated ZIPs are the only live files changed by refresh.
It checks the pack order, active source hashes and profile. If a ZIP is locked, retry with Minecraft closed.
If the installed stack differs, or this is the first installation, close Minecraft and run

```bat
Build.cmd --profile full --remaps max --flat-connected --install
```

Double-clicking Build.cmd also works. Choose full, max, Y for the first flat option, N for Rechiseled,
then choose geometry, sprite atlases and bee tint. For the wider trial choose all, all and extended respectively.
Choose build, install or refresh last.

For the most coverage, add `--flat-fusion` to the command above. This gives up connected edges on affected
Rechiseled and Rechiseled Create models. Leave that switch off to retain the Fusion variants. To preserve
original joins wherever there is no matching connected donor, use --no-flat-connected and omit --flat-fusion.
The default target is `%APPDATA%\PrismLauncher\instances\Scatternauts - Development\minecraft`.
Use `--instance "D:\Prism\instances\Scatternauts - Development\minecraft"` for another location.
The Prism instance parent is accepted. The launchers resolve relative paths from their own folder.

Use `--profile lite` for the 64x stack. Use `--profile both` to build both profiles without installing.
Omitting install and refresh writes only the local output and cache. Max is the default.
For Linux from this folder, run

```sh
sh Build.sh --instance /path/to/minecraft --profile both --remaps max --flat-connected
```

### Runtime textures inherited from v1.5

Max checks the paths identified in the Scatternauts JAR usage audit. Standard and all lower modes retain
their previous selection. To compare with v1.4 in the same instance, add `--skip-runtime` to the same max command.
With an existing Full stack, the comparison command is

```bat
Build.cmd --profile full --remaps max --flat-connected --skip-runtime --refresh
```

Use F3+T after a successful refresh. Leave the other options identical when comparing. Rebuild without
`--skip-runtime` to switch the new rules back on. A new archive of the builder needs the old Cache folder
or the pinned packages will download again.

- Most new targets use the original donor file at the exact path the mod asks for. This also works when the
  renderer bypasses Minecraft's standard sprite atlases. The only PNG operations are checking signatures,
  reading header dimensions and copying the complete archive member. No external imaging tools are required.
- ResourcePacks/Remaps/RuntimeTargets.csv lists the original 9,073 paths and 10 extra equipment pieces.
  RuntimeRoutes.csv records ranked choices. RuntimeMembers.csv records donor fingerprints. All three files
  are required. Keep the Remaps folder intact. Length and CRC here detect version drift. The normal download
  checks still verify pinned archives with SHA-256.
- Existing direct files and v1.4 remaps have priority. A changed, absent or protected target is skipped.
  Named groups, including the Silent Gear tool sets and multi-frame sequences, need every planned member.
  The Forbidden Arcanus soul sequence instead uses 16 atlas names spread over the existing vanilla donor frames.
- The builder copies approved animation and scaling metadata unchanged. Where a GUI needs its original
  nine-slice border, the matching metadata comes from the installed mod. The builder reads animation frame
  bounds. It rejects inventory-only donors if their local files fail the signature or layout checks.
- Ars Technica and Ars Elemental can use matching Ars Nouveau GeckoLib model and texture pairs. This changes
  some silhouettes and sacrifices distinctive details. Each matched family requires the audited mod JARs,
  the same installed Ars Nouveau patch, and no conflicting higher-priority model or texture.
- Inspect RuntimeCoverage.csv in the generated profile for your local result. Its scope column separates the
  audit sample from extra companion items. Copied and new_alias are additions. Existing_remap and direct
  were already handled. Unmapped means there is no selected rule. No_verified_donor and incomplete_set
  indicate candidates that could not be applied. Missing or updated mods can change the result.
- These rules include visual approximations. Check Silent Gear draw stages and overlays, Twilight Forest
  creatures, Ars armour, Just Dire Things buttons, JEI tooltips, connected panels and animated fluids first.
  The TestResults folder describes the sprite trials and measured archive coverage.

### Memory and fallback

The block atlas can be large. Sharing donor bytes still allocates a sprite for each alias. Full retains the
installed 128x base and main patch stack. Max uses native 64x downloads for high-volume Chisel, Create Deco,
Create, Rails and Farmer's Delight substitutions when available. Some original releases only offer other sizes.
For large connected sheets the builder prefers original 64x Create and Rails members when available.
Close other high-memory applications for the first reload. A reload can require more memory than a cold start.

When local 64x copies of PureBDcraft, ATM10, BOP or Quark are available, add `--compact` to the Full max
command to use their corresponding static sprites for repeated new aliases. The builder checks the Lite names in
Profiles.json in the same places as the Full baselines. One matching Lite ZIP is enough. The normal 128x stack
stays active. The option only affects substitutions and never resizes images.

If Minecraft reports a stitching error, disables packs or runs out of memory, close it and restore the smaller
mapping set with `Build.cmd --profile full --remaps wide --flat-connected --install`. Select Lite for a smaller
texture stack if its five local packs are available. A successful build checks references and bytes. It cannot
guarantee enough GPU memory or certify every model in the client.

## Required local packs

Each profile needs these five existing ZIPs in the chosen instance's resourcepacks directory, beside Build.py
or in its parent folder. See Profiles.json for exact filenames. A single matching ATM10 release in the instance
can substitute for its expected filename. The audit used the listed releases. Different versions can alter results.

| Source | Full | Lite |
|---|---|---|
| [PureBDcraft](https://bdcraft.net/downloads/purebdcraft-minecraft/) | 128x MC121 | 64x MC121 |
| [ATM10 patch](https://bdcraft.net/community/viewtopic.php?t=9657) | 128x 3.0 | 64x 2.44 |
| [Biomes O' Plenty](https://www.curseforge.com/minecraft/texture-packs/biomes-o-plenty-bdcraft/files/all) | 128x | 64x |
| [Quark](https://www.curseforge.com/minecraft/texture-packs/quark-bdcraft/files/all) | 128x | 64x |
| Scatternauts Create 6.0.10 GUI fix from the deployment kit | 128x | 64x |

All modes restore the vanilla bed item model. The builder checks Prism's installed Minecraft 1.21.1 client
or the JAR supplied through --vanilla-client. If needed it downloads the pinned original client from Mojang.
The model bytes are hash-verified. Original packs and mods are never edited.

## Sources and reproducibility

Sources.json pins filenames, source IDs, URLs, sizes and SHA-256 hashes. The normal stack uses one original ZIP
from each of 23 patch families. It prefers the newest audited release and the nearest resolution at or below the
requested size when available. The two generated resource packs have stable filenames across modes.

Max adds 25 optional source archives for Full or 24 for Lite, around 265 MiB or 217 MiB before cache reuse.
The extra sources come from CurseForge, published GitHub archives and forum authors' public Google Drive links.
The private donor pack takes selected original members and approved sidecar metadata only.
It never activates historical donor packs or their code.
The builder checks local sources first. If an optional archive changes or cannot be fetched, it reports the
omission on the console and in BuildReport.json. Check skipped_donors before comparing results. Missing required
sources stop the build. Some less common blocks use different material families when a source is unavailable.

- Keep Cache when upgrading. Use --offline with a populated cache and local Minecraft client.
- For a manual copy of a pinned archive, put the exact ZIP in Donors beside this script or its parent folder.
- The earlier Scatternauts-BDcraft-Patches.zip is optional. Keep it beside Build.py, in the parent directory
  or point --import-bundle at it. Each nested ZIP is checked against its expected hash.
- Optional unpinned local forum patches can go in ResourcePacks/Donors/Forum. Only use trusted ZIPs with
  assets at their root. Max records their hashes and considers matching block and item paths in the mod inventory.
  It leaves active art and the earlier mappings in place. Remove those local files to reproduce the default audit.
- Lite max also accepts --full-atm "D:\path\to\full-atm.zip" for access to extra local donor art. This leaves
  the Full pack inactive. Only use the matching Full ATM10 release. Its higher-resolution sprites cost more memory.

## Choosing the remaps

| Mode | Included |
|---|---|
| exact | Original size and CRC32 matches with compatible metadata, plus the bed fix |
| standard | General and legacy matches, eight Silent Gear sets and the narrower additions |
| wide | Standard plus broader visual approximations and ordinary Rechiseled model edits |
| all | Wide plus nine experimental Silent Gear sets |
| max | All plus historical donors, matched tiles, extra models, atlases and runtime textures |

Wide groups similar woods, decorative motifs, furniture parts and other materials based on resource names and
model roles. Expect some similar-looking variants. Some fruit stages share a donor and some trim colours can
differ. Animated sprites and connected sheets are excluded from the new static matching rules. For Rechiseled
and Rechiseled Create, the builder can change the texture reference of an ordinary cube, stair or slab model
while preserving the corresponding Fusion connecting variant. These redirects are counted separately.

Silent Gear core covers pickaxe, axe, shovel, hammer, mattock, sword, knife and arrow. All adds dagger, excavator,
spear, sickle, bow, crossbow, paxel, katana and machete. The last three reuse pickmattock, longsword and cleaver
parts. Old Tinkers' tool silhouettes can leave gaps without bindings or overlap optional parts. Compare a complete
tool with its broken form, and test the draw stages of bows. Some incompatible layers use Silent Gear's own
transparent sprite. Silent Gear supplies any material tinting at runtime. The builder skips a tool set when
required paths are absent or already directly overridden. It never draws, recolours or resizes a PNG.

### Max trials

- Chisel and Chipped use the vanilla atlas unstitch source for matching regions of original tile sheets.
  Minecraft reads the regions when loading resources. The builder never decodes, resizes, recolours or writes pixels.
  Max restores weighted Chisel variants and keeps complete supported Athena sets connected. The optional
  --flat-connected flag disables Athena only for eligible remaining Chipped and Chisel cubes with a covered face.
  Some wood and glass connections use several related faces and can show joins.
- Xtones Reworked uses replacement palettes. Its numbered designs and shades can differ substantially.
  Rechiseled edits affect ordinary models by default. Only --flat-fusion opts into changing connecting variants.
- New JSON rules assign existing donor sprites to individual parts and faces. They include Chipped workbenches,
  inlaid blocks, plants, bars, lanterns, doors, decorative furniture, crops, hives, machines and flight hardware.
  The Chipped workbench rules check the original model structure before assigning materials. Complete matching
  Athena sets take priority over the flat fallback. Check connected surfaces, corners and neighbouring variants.
- For Silent Gear, inspect repair kits, parts and the shield as well as complete tools. An inventory model cannot
  establish how a custom renderer will draw the equipped state. The audit flags dynamic gear paths separately.
- Silent Gear adds experimental hoe, mace and shield inventory layers. Check handles, breakage, tips and
  colour at the same time. Some older mappings use the mod's own blank to hide an incompatible overlay.
- Other trials include machinery, storage, decorative trim, doors, foliage, bee hives, track items, signs,
  crops, chests, particles and status icons. Several related items can share one design.
- The donor ZIP includes direct-path PNGs and approved .png.mcmeta files.
  The remap ZIP includes only metadata and JSON for atlases, models, geometry, weighted blockstates and Athena.

## Output and recovery

Generated/full and Generated/lite each contain a flat resourcepacks directory. The order from lowest to highest
is PureBDcraft, ATM10, legacy patches, current patches, BOP, Quark, the donor pack, the remap pack and the GUI fix.

- Scatternauts-BDcraft-Donors-{size}x.zip contains pack metadata, deduplicated original sprites and direct-path copies.
- Scatternauts-BDcraft-Remap-{size}x.zip contains pack metadata, atlas aliases, models, blockstates and Athena JSON.
- LoadOrder.json records filenames in load order and any incompatible-format acknowledgements.
- BuildReport.json records sources, checksums, skipped sets, model edits and coverage.
- Mappings.csv records each alias or direct copy and its donor archive, member, atlas and tile region.
- RuntimeCoverage.csv in max tracks runtime overrides, set membership and fallback decisions.
- AtlasCoverage.csv records source rectangles, donor members, chosen states and partial or missing routes.
- BeeTint.csv lists conditional world candidates and skipped definitions when bee generation was requested.
- RuntimeRemaining.csv intersects the original runtime list with Remaining.txt and marks optional bee routes.
- Coverage.csv groups all mod PNG paths by namespace. Unmatched.txt lists raw unmatched PNG paths.
- Remaining.txt lists the subset still unresolved after tracing the models in the active build.
- ModelCoverage.csv shows the status of each raw unmatched path, counts and examples of retained and replaced
  references, an example replacement sprite and any Silent Gear runtime warning.
- ModelChanges.csv lists generated models, blockstates, connection rules and the vanilla bed repair.
- ModelScanGaps.csv lists unread model, blockstate and Athena JSONs. Review these when comparing installations.

### Reading coverage

Use `remaining` for the working backlog. `missing` preserves the original path-only count.
The audit follows parent models, texture slots, face bindings and Athena overrides. It counts a path in
`model_covered` once when every observed use has been replaced and the replacement has a known donor.
An override can affect many textures and one texture can be used by hundreds of models.

Partial replacements, references still in the models, unverified changes and paths with no model evidence
all stay in `remaining`. The last group can include unused files, interfaces, entities and resources loaded
from code. These are static coverage estimates. Check the gallery for visual fit, material tinting and seams.

The original historical packs are kept out of the active stack. An install deactivates known older Scatternauts
remaps, keeps other selected packs below the new stack, and leaves inactive ZIPs on disk. Cache/Backups stores
previous options and changed files. To roll back, close Minecraft, restore backed-up ZIPs to resourcepacks and
restore options.txt if present. A refresh backup holds only the replaced ZIPs. A build replaces its previous
Generated profile directory, so keep your own files elsewhere.

## Deployment kit

This is a standalone dev build. No capture script or deployment script has changed. The intended staging command is

```bat
python ResourcePacks\Build.py --instance "D:\Prism\instances\Scatternauts - Development" --profile both --remaps max
```

Use --no-flat-connected to disable flat fallback. Use --output to change the staging root. A future
deployment integration can consume each generated resourcepacks folder and its LoadOrder.json in the respective
Full or Lite client group. Keep the groups exclusive and keep the generated visual files out of server mods.
Commit the ResourcePacks source folder only after dev verification. Cache, Donors and Generated are ignored here.
The ignore file does not affect a separate capture from the Prism instance. Check any capture for managed ZIPs
before committing. Keep the sibling TestResults snapshot out of the deployment source. Observe each original
pack's distribution terms when distributing a client.
