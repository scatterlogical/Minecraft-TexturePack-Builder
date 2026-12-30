# v1.8 atlas diagnosis

The Full-ObservedAtlas-v1.7 CSV and JSON are the actual failed Full stack measured on
2026-12-22. They record 83,375 holders and 1,114,651,392 allocated sprite pixels.
All other reports below and in this folder are historical v1.7 reports. The v1.8
builder requires the live dev instance to calculate its optimized atlas report.

# Scatternauts v1.7 trial results

With max remaps, flat connected blocks, all geometry and all sprite routes, **5,528 of the 5,766
previously unresolved runtime paths remain**. Both profiles gained the same 238 paths in that list.
The trials also cover two previously missed Aether paths. All counts are distinct original PNG paths.
This is a structural check of the installed resources and the proposed overrides. No game was launched.

| Runtime list | Full 128x | Lite 64x |
|---|---:|---:|
| Original JAR usage list | 9,073 | 9,073 |
| Remaining after v1.6 all geometry | 5,766 | 5,766 |
| Newly covered by sheet regions | 85 | 85 |
| Newly covered by whole sprite aliases | 98 | 98 |
| Newly covered by whole files with GUI metadata | 55 | 55 |
| **Remaining after client changes** | **5,528** | **5,528** |
| If all 57 optional bee species work | 5,300 | 5,300 |
| If all bee and all new and prior local candidates work | 5,217 | 5,260 |

The last two rows are projections. Two more Aether uses are partial and stay in the 5,528. The 238 complete
runtime substitutions span 31 namespaces. AtlasByMod.csv shows exactly which ones. AtlasAudit.csv tracks all
5,766 incoming paths with usage evidence and the new results.

## Whole inventory

| Inventory measure | Full | Lite |
|---|---:|---:|
| Original mod textures | 76,275 | 76,275 |
| Remaining with v1.6 all geometry | 16,278 | 17,964 |
| Remaining with regions only | 16,191 | 17,877 |
| **Remaining with all sprite routes** | **16,038** | **17,724** |
| Already credited through models | 6,888 | 7,220 |

The whole inventory includes conditional, unused and unresolved files outside the runtime list. The two extra
Aether sprites are jumps_background and shard_half_blinking. Aether also requests the latter as
shard_half_blinkin. The atlas serves both IDs for a single path credit. Changing the two Aether progress
sprites only helps atlas consumers. Direct PNG loads in JEI remain unchanged.

## What the machine checked

- The same recorded 495-JAR inventory, 488 available physical JARs and pack inventories as the v1.6 trial.
  Each profile had 27 physical stack packs plus the ATM10 inventory, with private donor archives separately.
  The original ATM10 ZIPs were unavailable for this run. The test used their recorded member sizes and CRCs.
- Each client profile contains 240 additional complete substitutions. All old generated pack entries retained
  their original size and CRC. New donor members were compared byte for byte with their selected sources.
  All sprite identifiers, physical paths, rectangle bounds and target metadata were checked. The original
  Minecraft 1.21.1 atlas codec parsed the new atlas definitions. Its GUI metadata reader accepted all 131
  GUI sidecars per profile including the 55 new ones. The builder never loads or converts pixel data.
- An isolated, reduced mod selection and placeholder ATM archive exercised the offline CLI, installation,
  hot refresh, repeat builds and rollback. Options stayed unchanged during refresh. Disabling sprite
  substitutions restored the previous ZIP hashes. The absent bee bases correctly prevented generation.
- The Full and Lite trials with the recorded ATM inventories generated identical bee ZIPs within each mode.
  All included definitions were compared to their source JAR JSON. Only beeTexture was removed.
- No live rendering, world reload or multiplayer test was performed. An ID resolving to an original donor
  does not establish that its appearance, position or meaning will be ideal.

## Conditional coverage

The new local sheet candidates comprise 14 Ender IO controls in both profiles and 40 Immersive Engineering
controls in Full. LocalSheetCandidates.csv assumes the old logical sheet layout and known member fingerprints.
The builder checks the actual local signatures, aspect ratios, integral coordinates and complete groups.
The existing Full or Lite local candidate columns in AtlasAudit.csv refer to the earlier 65 or 62 paths.

Safe bee tint covers up to 38 definitions for 37 species, with 148 state paths. Two species keep a second
incomplete-palette definition untouched. Extended covers up to 61 definitions for 57 species and 228 paths.
Each species has normal, angry, nectar and angry-with-nectar variants. In extended mode eight species have
unconditional support, 44 have a matching mod manifest and five require runtime tag resolution. See
BeeConditions.csv. Seven explicit skins were excluded due to custom geometry or incompatible layers.

Of the 228 extended bee paths, 36 also have earlier local fallback candidates. The two methods can add
at most 192 bee paths beyond the earlier local list. The corresponding safe figures are 16 overlaps and
132 additional paths. The builder skips a whole species when a skin is already supplied. Review BeeTint.csv
on the actual machine. None of the optional world paths reduce the measured client remainder.

## First visual checks

- Aether life shards, blinking and poison variants, Moa jumps and incubation. The old renderer did not
  exercise every blinking cell. Undergarden Virulence uses different Mantle heart tiers for flashing.
- Immersive Engineering gauges and machine progress, Ender IO XP controls, SAG Mill and damage filters.
  Several machines share a tank window. The SAG Mill uses the center of the older progress region.
- Chipped row, column and grid modes, Exposure camera controls, Olympus panels, Tempad icons, JEI tabs and
  Roots Classic mana stages. These use existing artwork as functional approximations.
- ParCool's selected tabs and experience fill. Its own atlas receives two 66x14 areas from the center of
  728x20 experience bars. The game also receives both entries on the normal GUI atlas.
- Supplementaries flag dye, halves, corners and stripes in hand, placed and in the loom. The loom samples
  a fixed 24x16 area. Both profiles keep its 32x16 sheet layout. The two central stripes are 8px wide
  in place of the original 6px. Supplementaries' vanilla banner fallback can bypass these sprites.
- Test a few bee species that appear in your generated BeeTint.csv. Check markings, glow and nectar.
  The builder README explains how to install and undo the optional world pack.
