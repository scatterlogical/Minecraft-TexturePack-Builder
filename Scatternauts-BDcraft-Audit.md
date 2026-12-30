# Scatternauts BDcraft texture coverage audit
**Snapshot:** 20 December 2026. Minecraft 1.21.1 / NeoForge. Source: user-supplied Scatternauts-BDcraft-Inventory.zip (generated from local active mod JARs and resource packs).

## Summary

| Metric | Full 128x | Lite 64x |
|---|---:|---:|
| Distinct mod texture paths (excluding minecraft namespace) | 76,275 | 76,275 |
| Matching installed resource-pack PNG paths | 14,835 (19.45%) | 11,424 (14.98%) |
| Missing exact texture paths | 61,440 | 64,851 |
| Identical size and CRC to original mod PNG | 315 | 242 |
| Namespaces fully matched | 26 | 23 |
| Namespaces partly matched | 74 | 56 |
| Namespaces with no direct matches | 268 | 289 |

495 active JARs, 343 with PNG assets (including nested JARs), 152 without PNG assets. The non-vanilla assets span 368 namespaces, not necessarily 368 standalone mods. Some namespace assets are compatibility textures from another mod, not evidence that the named mod is installed. A separate minecraft namespace row is included for completeness but excluded from metrics.

**Patch research:** 134 incomplete namespaces have a relevant download page or indexed forum lead; 23 have a separately identified release/archive source. 19 have a WIP forum topic (may overlap other sources). The remainder have no verified source located in this pass. The forum index was cached on 16 December; the live forum security challenge prevented inspecting topic versions in this session. A forum listing is not proof of an available or 1.21.1-compatible download.

## Installed stacks

The Full stack is derived from selected resourcePacks in options.txt. Lite is inferred by matching each Full pack to its 64x counterpart in the supplied inventory (as in the deployment profiles).

| Full | Lite |
|---|---|
| PureBDcraft 128x MC121.zip | PureBDcraft 64x MC121.zip |
| [128x] All The Mods 10-3.0 - PureBDCraft - 1.21.1.zip | [64x] All The Mods 10.244 - PureBDCraft - 1.21.1.zip |
| [128x] Biomes O Plenty BDCraft - 1.20-1.21.zip | [64x] Biomes O Plenty BDCraft - 1.20-1.21.zip |
| Create-6.0.10-BDcraft-GUI-Compat-128x.zip | Create-6.0.10-BDcraft-GUI-Compat-64x.zip |
| [128x] Quark BDCraft - 1.20.zip | [64x] Quark BDCraft - 1.20.zip |

## Priority 1: align ATM10 revisions

An exact set comparison shows 3,411 matching mod texture paths in the Full 3.0 ATM10 ZIP not matched by the Lite 10.244 stack; no exclusive Lite matches. Prefer a native 64x version at the same revision, if found. Otherwise evaluate resampling the missing 128x textures, preserving alpha, animation metadata and layout, without replacing the existing GUI fix. Matching revision availability was not verified.

| Namespace | Full matched | Lite matched | Difference |
|---|---:|---:|---:|
| immersiveengineering | 608 | 0 | 608 |
| ae2 | 553 | 0 | 553 |
| mcwdoors | 448 | 0 | 448 |
| stevescarts | 385 | 0 | 385 |
| actuallyadditions | 347 | 0 | 347 |
| dyenamicsandfriends | 234 | 0 | 234 |
| twilightforest | 135 | 0 | 135 |
| rftoolsutility | 135 | 0 | 135 |
| mcwtrpdoors | 108 | 0 | 108 |
| productivemetalworks | 90 | 0 | 90 |
| rftoolspower | 74 | 0 | 74 |
| cabletiers | 71 | 0 | 71 |
| xnet | 62 | 0 | 62 |
| rftoolsbuilder | 44 | 0 | 44 |
| compactmachines | 40 | 0 | 40 |
| extrastorage | 33 | 0 | 33 |
| rftoolsbase | 28 | 0 | 28 |
| extradisks | 7 | 0 | 7 |
| ae2wtlib | 5 | 0 | 5 |
| universalgrid | 2 | 0 | 2 |
| akashictome | 2 | 0 | 2 |

## Priority 2: actually inspected downloadable patch archives

These 128x files were retrieved during earlier Scatternauts work and are still locally available. The PNG path comparison was repeated against this current inventory; it is not an in-game test. Each row reports the incremental match against both profiles independently; overlapping archives must not be added together. The deduplicated union of the five original patches adds 1,237 exact matches to either installed stack.

| Archive/source | PNG paths in archive | Matches to current mod assets | Additional matched paths (Full / Lite) |
|---|---:|---:|---:|
| Previously assembled Extras 128x v2 | 836 | 836 | 836 / 836 |
| [Steam 'n' Rails](https://bdcraft.net/community/viewtopic.php?t=9859) | 1,038 | 968 | 968 / 968 |
| [Create 6](https://www.curseforge.com/minecraft/texture-packs/create-bdcraft/files/all) | 1,286 | 1,265 | 232 / 232 |
| [Interiors](https://bdcraft.net/community/viewtopic.php?t=9521) | 23 | 23 | 23 / 23 |
| [Copycats+](https://www.curseforge.com/minecraft/texture-packs/create-copycats-bdcraft/files/all) | 7 | 7 | 7 / 7 |
| [Slice & Dice](https://bdcraft.net/community/viewtopic.php?t=9456) | 7 | 7 | 7 / 7 |

The Steam 'n' Rails archive matches 843 railways textures plus 50 Biomes O' Plenty, 40 Twilight Forest, 20 Create: Dreams & Desires and 15 Quark compatibility textures. The previously compiled extras v2 pack contains a conservative subset of these files: 801 railways, 23 interiors, 7 copycats and 5 sliceanddice. The v2 pack is not selected in either supplied stack. The previously compiled v2 archive plus standalone Create 6 would add 1,068 exact matches, before any further checks. Do not assume all compat overrides are valid for the current models. Preserve the Create-6.0.10-BDcraft-GUI-Compat pack at highest priority when adding the Create 6 archive. Prefer verified native 64x releases for Lite; the checked archives themselves are 128x.

## Priority 3: separately published download candidates

The following are confirmed release/project pages, distinct from the forum index. Except for the archive-checked patches above, installed-version PNG path coverage is not yet measured and a current Minecraft version label does not guarantee matching mod-version assets.

| Namespace | Missing Full | Missing Lite | Evidence and source |
|---|---:|---:|---|
| railways | 984 | 984 | [Archive checked: 843/984 direct railways PNG paths, plus 125 compat paths](https://bdcraft.net/community/viewtopic.php?t=9859) |
| ars_nouveau | 851 | 851 | [Published 1.21.1](https://www.curseforge.com/minecraft/texture-packs/ars-nouveau-bdcraft/files/all) |
| refinedstorage | 684 | 684 | [Published 1.21.1](https://www.curseforge.com/minecraft/texture-packs/refined-storage-bdcraft/files/all) |
| ae2 | 114 | 667 | [Published 1.21.1](https://www.curseforge.com/minecraft/texture-packs/applied-energistics-2-bdcraft/files/all) |
| aether | 579 | 579 | [Legacy 1.20 series only; path/format validation needed](https://www.curseforge.com/minecraft/texture-packs/the-aether-bdcraft/files/all) |
| actuallyadditions | 39 | 386 | [Published 1.21.1](https://www.curseforge.com/minecraft/texture-packs/actually-additions-bdcraft/files/all) |
| create | 276 | 276 | [Create 6, 1.21.1; archive checked: 1,265 matching PNG paths, 232 new](https://www.curseforge.com/minecraft/texture-packs/create-bdcraft/files/all) |
| apotheosis | 150 | 150 | [Published 1.21.1; Apotheosis 8.9 release](https://www.curseforge.com/minecraft/texture-packs/apotheosis-bdcraft/files/all) |
| advanced_ae | 129 | 129 | [Published 1.21.1](https://www.curseforge.com/minecraft/texture-packs/advancedae-bdcraft/files/all) |
| createaddition | 127 | 127 | [Published Create 6 / 1.21.1](https://www.curseforge.com/minecraft/texture-packs/create-crafts-additions-bdcraft/files/all) |
| laserio | 96 | 96 | [Published 1.21 series; confirm chosen resolution/version](https://www.curseforge.com/minecraft/texture-packs/laserio-bdcraft/files/all) |
| mininggadgets | 79 | 79 | [Published 1.21.1](https://www.curseforge.com/minecraft/texture-packs/mining-gadgets-bdcraft/files/all) |
| waystones | 75 | 75 | [Published 1.21 series; confirm chosen resolution/version](https://www.curseforge.com/minecraft/texture-packs/waystones-bdcraft/files/all) |
| powah | 65 | 65 | [Published resource pack; confirm chosen 1.21.1 file](https://www.curseforge.com/minecraft/texture-packs/powah-rearchitected-bdcraft/files/all) |
| farmersdelight | 57 | 57 | [Published 1.21.1](https://www.curseforge.com/minecraft/texture-packs/farmers-delight-bdcraft/files/all) |
| create_enchantment_industry | 57 | 57 | [Legacy 1.20 series only; path/format validation needed](https://www.curseforge.com/minecraft/texture-packs/create-enchantment-industry-bdcraft/files/all) |
| bellsandwhistles | 54 | 54 | [Published 1.21.1](https://www.curseforge.com/minecraft/texture-packs/create-bells-whistles-bdcraft/files/all) |
| interiors | 23 | 23 | [Archive checked: 23/23](https://bdcraft.net/community/viewtopic.php?t=9521) |
| copycats | 9 | 9 | [Archive checked: 7/9](https://www.curseforge.com/minecraft/texture-packs/create-copycats-bdcraft/files/all) |
| sliceanddice | 8 | 8 | [Archive checked: 7 matching PNG paths](https://bdcraft.net/community/viewtopic.php?t=9456) |
| cloth-config2 | 3 | 3 | [Published GUI patch for 1.20/1.21 series](https://www.curseforge.com/minecraft/texture-packs/cloth-config-api-bdcraft/files/all) |
| entangled | 3 | 3 | [Published 1.21 series; confirm chosen resolution/version](https://www.curseforge.com/minecraft/texture-packs/entangled-bdcraft/files/all) |
| refinedstorage_quartz_arsenal | 2 | 2 | [Published 1.21.1](https://www.curseforge.com/minecraft/texture-packs/refinedstorage-quartz-arsenal-bdcraft/files/all) |

## Priority 4: largest remaining gaps

Large path counts often come from procedural block variants. Missing path count is a triage aid, not a ranking of visual importance. In particular, Chipped and Chisel have thousands of block textures. New Aeronautics and other Create addon mods may have no usable upstream patch yet.

| Namespace | Missing Full | Missing Lite | Candidate/source |
|---|---:|---:|---|
| chipped | 12,311 | 12,311 | [Chipped](https://bdcraft.net/community/viewtopic.php?t=10132) (WIP topic) |
| chisel | 3,635 | 3,635 | [Chisel 1 & 2 / Reborn](https://bdcraft.net/community/viewtopic.php?t=1681) (mod patch topic); related/legacy series only |
| productivetrees | 3,392 | 3,392 | No source located |
| dndecor | 2,497 | 2,497 | No source located |
| productivebees | 1,453 | 1,453 | [Productive Bees](https://bdcraft.net/community/viewtopic.php?t=8781) (mod patch topic) |
| dyenamicsandfriends | 1,305 | 1,539 | [Dyenamics and Friends](https://bdcraft.net/community/viewtopic.php?t=9642) (WIP topic) |
| iceandfire | 1,230 | 1,230 | [Ice and Fire](https://bdcraft.net/community/viewtopic.php?t=6483) (WIP topic) |
| supplementaries | 1,190 | 1,190 | [Supplementaries](https://bdcraft.net/community/viewtopic.php?t=9945) (WIP topic) |
| twilightforest | 1,105 | 1,240 | [The Twilight Forest](https://bdcraft.net/community/viewtopic.php?t=443) (mod patch topic) |
| modern_industrialization | 1,096 | 1,096 | No source located |
| handcrafted | 1,009 | 1,009 | No source located |
| herbsandharvest | 991 | 991 | No source located |
| silentgear | 950 | 950 | No source located |
| excessive_utilities | 926 | 926 | No source located |
| neovitae | 925 | 925 | No source located |
| cataclysm | 789 | 789 | No source located |
| rechiseled | 682 | 682 | No source located |
| oritech | 638 | 638 | No source located |
| enderio | 589 | 589 | [EnderIO](https://bdcraft.net/community/viewtopic.php?t=1486) (mod patch topic) |
| forbidden_arcanus | 574 | 574 | No source located |
| immersiveengineering | 551 | 1,159 | [Immersive Engineering](https://bdcraft.net/community/viewtopic.php?t=4750) (WIP topic) |
| xtonesreworked | 549 | 549 | No source located |
| refurbished_furniture | 545 | 545 | [MrCrayFish's Furniture Mod (Legacy Continued) + Nosiphus Furniture Mod](https://bdcraft.net/community/viewtopic.php?t=9849) (WIP topic); related/legacy series only<br>[Mr Crayfish's Furniture](https://bdcraft.net/community/viewtopic.php?t=5765) (mod patch topic); related/legacy series only |
| relics | 490 | 490 | No source located |
| undergarden | 482 | 482 | No source located |
| justdirethings | 468 | 468 | No source located |
| railcraft | 447 | 447 | [Railcraft](https://bdcraft.net/community/viewtopic.php?t=190) (mod patch topic); related/legacy series only |
| occultism | 446 | 446 | [Occultism](https://bdcraft.net/community/viewtopic.php?t=10131) (WIP topic) |
| pneumaticcraft | 414 | 414 | [PneumaticCraft](https://bdcraft.net/community/viewtopic.php?t=2750) (mod patch topic) |
| bits_n_bobs | 405 | 405 | No source located |
| storagedelight | 398 | 398 | No source located |
| draconicevolution | 386 | 386 | [Draconic Evolution](https://bdcraft.net/community/viewtopic.php?t=3988) (WIP topic) |
| merrymaking | 384 | 384 | No source located |
| integrateddynamics | 354 | 354 | [Integrated Dynamics](https://bdcraft.net/community/viewtopic.php?t=8788) (WIP topic) |
| securitycraft | 354 | 354 | No source located |
| createthrusters | 353 | 353 | No source located |

## Entire namespace inventory

All 369 namespace rows, ordered by total number of PNG paths. Counts use exact relative paths under assets/<namespace>/textures; duplicate paths across JARs and packs are deduplicated. The primary JAR column shows one lexicographically first provider, with additional provider count, and is not always the actual mod owning the namespace.

Sources are either inspected release/archive pages or indexed forum topic leads. Legacy/related topics are explicitly not assumed to work. "No source located" means not found in this audit, not proof that no patches exist. A dash indicates no further source sought (complete coverage or vanilla namespace).

| Namespace | PNG paths | Full matched | Lite matched | Full missing | Lite missing | Example asset provider | Patch/source lead |
|---|---:|---:|---:|---:|---:|---|---|
| chipped | 12,311 | 0 (0.0%) | 0 (0.0%) | 12,311 | 12,311 | chipped-neoforge-1.21.1-4.0.2.jar | [Chipped](https://bdcraft.net/community/viewtopic.php?t=10132) (WIP topic) |
| chisel | 5,054 | 1,419 (28.1%) | 1,419 (28.1%) | 3,635 | 3,635 | chisel-neoforge-2.0.1+mc1.21.1.jar | [Chisel 1 & 2 / Reborn](https://bdcraft.net/community/viewtopic.php?t=1681) (mod patch topic); related/legacy series only |
| productivetrees | 3,392 | 0 (0.0%) | 0 (0.0%) | 3,392 | 3,392 | productivetrees-1.21.1-1.1.1.jar | No source located |
| dndecor | 2,497 | 0 (0.0%) | 0 (0.0%) | 2,497 | 2,497 | Design-n-Decor-1.21.1-2.2b.jar | No source located |
| productivebees | 1,854 | 401 (21.6%) | 401 (21.6%) | 1,453 | 1,453 | productivebees-1.21.1-13.14.0.jar (+1 others) | [Productive Bees](https://bdcraft.net/community/viewtopic.php?t=8781) (mod patch topic) |
| dyenamicsandfriends | 1,539 | 234 (15.2%) | 0 (0.0%) | 1,305 | 1,539 | dyenamicsandfriends-1.21.1-2.2.2.jar | [Dyenamics and Friends](https://bdcraft.net/community/viewtopic.php?t=9642) (WIP topic) |
| create | 1,309 | 1,033 (78.9%) | 1,033 (78.9%) | 276 | 276 | Design-n-Decor-1.21.1-2.2b.jar (+1 others) | [Download/source](https://www.curseforge.com/minecraft/texture-packs/create-bdcraft/files/all) — Create 6, 1.21.1; archive checked: 1,265 matching PNG paths, 232 new; [Create](https://bdcraft.net/community/viewtopic.php?t=9357) (mod patch topic) |
| twilightforest | 1,240 | 135 (10.9%) | 0 (0.0%) | 1,105 | 1,240 | railways-0.2.1+neoforge-mc1.21.1.jar (+1 others) | [The Twilight Forest](https://bdcraft.net/community/viewtopic.php?t=443) (mod patch topic) |
| iceandfire | 1,230 | 0 (0.0%) | 0 (0.0%) | 1,230 | 1,230 | iceandfire-2.1.3.jar | [Ice and Fire](https://bdcraft.net/community/viewtopic.php?t=6483) (WIP topic) |
| supplementaries | 1,190 | 0 (0.0%) | 0 (0.0%) | 1,190 | 1,190 | supplementaries-1.21.1-4.0.2-neoforge.jar | [Supplementaries](https://bdcraft.net/community/viewtopic.php?t=9945) (WIP topic) |
| immersiveengineering | 1,159 | 608 (52.5%) | 0 (0.0%) | 551 | 1,159 | ImmersiveEngineering-1.21.1-12.4.2-194.jar | [Immersive Engineering](https://bdcraft.net/community/viewtopic.php?t=4750) (WIP topic) |
| quark | 1,134 | 886 (78.1%) | 886 (78.1%) | 248 | 248 | Quark-4.1-490.jar (+2 others) | [Quark](https://bdcraft.net/community/viewtopic.php?t=5946) (mod patch topic) |
| modern_industrialization | 1,096 | 0 (0.0%) | 0 (0.0%) | 1,096 | 1,096 | Modern-Industrialization-2.5.11.jar (+1 others) | No source located |
| railcraft | 1,087 | 640 (58.9%) | 640 (58.9%) | 447 | 447 | railcraft-reborn-1.21.1-1.2.16.jar | [Railcraft](https://bdcraft.net/community/viewtopic.php?t=190) (mod patch topic); related/legacy series only |
| ars_nouveau | 1,022 | 171 (16.7%) | 171 (16.7%) | 851 | 851 | ars_elemancy-1.21.1-1.18.3.jar (+5 others) | [Download/source](https://www.curseforge.com/minecraft/texture-packs/ars-nouveau-bdcraft/files/all) — Published 1.21.1; [Ars Nouveau](https://bdcraft.net/community/viewtopic.php?t=8511) (mod patch topic) |
| handcrafted | 1,009 | 0 (0.0%) | 0 (0.0%) | 1,009 | 1,009 | handcrafted-neoforge-1.21.1-4.0.3.jar | No source located |
| herbsandharvest | 991 | 0 (0.0%) | 0 (0.0%) | 991 | 991 | herbsandharvest-1.21.1-24.jar | No source located |
| railways | 984 | 0 (0.0%) | 0 (0.0%) | 984 | 984 | railways-0.2.1+neoforge-mc1.21.1.jar | [Download/source](https://bdcraft.net/community/viewtopic.php?t=9859) — Archive checked: 843/984 direct railways PNG paths, plus 125 compat paths; [Create: Steam 'n' Rails](https://bdcraft.net/community/viewtopic.php?t=9859) (mod patch topic) |
| silentgear | 950 | 0 (0.0%) | 0 (0.0%) | 950 | 950 | silent-gear-1.21.1-neoforge-4.2.1.1.jar | No source located |
| excessive_utilities | 926 | 0 (0.0%) | 0 (0.0%) | 926 | 926 | excessive-utilities-1.21.1-1.11.0-build.69.jar | No source located |
| neovitae | 925 | 0 (0.0%) | 0 (0.0%) | 925 | 925 | neovitae-1.21.1-1.1.48.jar | No source located |
| mekanism | 840 | 840 (100.0%) | 840 (100.0%) | 0 | 0 | Mekanism-1.21.1-10.7.19.85.jar | — |
| cataclysm | 789 | 0 (0.0%) | 0 (0.0%) | 789 | 789 | L_Ender's Cataclysm 1.21.1-3.33.jar | No source located |
| mysticalagriculture | 774 | 757 (97.8%) | 757 (97.8%) | 17 | 17 | MysticalAgriculture-1.21.1-8.0.29.jar | [Mystical Agriculture](https://bdcraft.net/community/viewtopic.php?t=6339) (mod patch topic) |
| mcwdoors | 702 | 448 (63.8%) | 0 (0.0%) | 254 | 702 | mcw-doors-1.1.5-mc1.21.1neoforge.jar | [Macaw's Doors](https://bdcraft.net/community/viewtopic.php?t=9797) (mod patch topic) |
| refinedstorage | 684 | 0 (0.0%) | 0 (0.0%) | 684 | 684 | refinedstorage-neoforge-2.0.9.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/refined-storage-bdcraft/files/all) — Published 1.21.1; [Refined Storage](https://bdcraft.net/community/viewtopic.php?t=5972) (mod patch topic) |
| rechiseled | 682 | 0 (0.0%) | 0 (0.0%) | 682 | 682 | rechiseled-1.2.6-neoforge-mc1.21.jar | No source located |
| biomesoplenty | 670 | 521 (77.8%) | 521 (77.8%) | 149 | 149 | BiomesOPlenty-neoforge-1.21.1-21.1.0.14.jar (+1 others) | [Biomes O' Plenty](https://bdcraft.net/community/viewtopic.php?t=1098) (mod patch topic) |
| ae2 | 667 | 553 (82.9%) | 0 (0.0%) | 114 | 667 | AE2NetworkAnalyzer-1.21-2.1.5-neoforge.jar (+7 others) | [Download/source](https://www.curseforge.com/minecraft/texture-packs/applied-energistics-2-bdcraft/files/all) — Published 1.21.1; [Applied Energistics 1 & 2](https://bdcraft.net/community/viewtopic.php?t=308) (mod patch topic) |
| oritech | 638 | 0 (0.0%) | 0 (0.0%) | 638 | 638 | oritech-neoforge-1.21.1-1.2.13.jar | No source located |
| enderio | 630 | 41 (6.5%) | 41 (6.5%) | 589 | 589 | enderio-8.2.12-beta.jar | [EnderIO](https://bdcraft.net/community/viewtopic.php?t=1486) (mod patch topic) |
| aether | 579 | 0 (0.0%) | 0 (0.0%) | 579 | 579 | aether-1.21.1-1.5.10-neoforge.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/the-aether-bdcraft/files/all) — Legacy 1.20 series only; path/format validation needed; [The Aether](https://bdcraft.net/community/viewtopic.php?t=307) (mod patch topic) |
| forbidden_arcanus | 574 | 0 (0.0%) | 0 (0.0%) | 574 | 574 | forbidden_arcanus-1.21.1-2.6.2.jar | No source located |
| xtonesreworked | 549 | 0 (0.0%) | 0 (0.0%) | 549 | 549 | xtonesreworked-1.1.1-1.21.1.jar | No source located |
| refurbished_furniture | 548 | 3 (0.5%) | 3 (0.5%) | 545 | 545 | refurbished_furniture-neoforge-1.21.1-1.0.22.jar | [MrCrayFish's Furniture Mod (Legacy Continued) + Nosiphus Furniture Mod](https://bdcraft.net/community/viewtopic.php?t=9849) (WIP topic); related/legacy series only; [Mr Crayfish's Furniture](https://bdcraft.net/community/viewtopic.php?t=5765) (mod patch topic); related/legacy series only |
| pneumaticcraft | 531 | 117 (22.0%) | 117 (22.0%) | 414 | 414 | pneumaticcraft-repressurized-8.2.23+mc1.21.1.jar | [PneumaticCraft](https://bdcraft.net/community/viewtopic.php?t=2750) (mod patch topic) |
| relics | 490 | 0 (0.0%) | 0 (0.0%) | 490 | 490 | relics-1.21.1-0.12.11.jar (+1 others) | No source located |
| undergarden | 482 | 0 (0.0%) | 0 (0.0%) | 482 | 482 | The_Undergarden-1.21.1-0.9.6.jar | No source located |
| justdirethings | 468 | 0 (0.0%) | 0 (0.0%) | 468 | 468 | justdirethings-1.5.7.jar | No source located |
| occultism | 446 | 0 (0.0%) | 0 (0.0%) | 446 | 446 | occultism-1.21.1-neoforge-1.224.6.jar | [Occultism](https://bdcraft.net/community/viewtopic.php?t=10131) (WIP topic) |
| farmersdelight | 428 | 371 (86.7%) | 371 (86.7%) | 57 | 57 | FarmersDelight-1.21.1-1.3.4.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/farmers-delight-bdcraft/files/all) — Published 1.21.1; [Farmer's Delight](https://bdcraft.net/community/viewtopic.php?t=9268) (mod patch topic) |
| stevescarts | 420 | 385 (91.7%) | 0 (0.0%) | 35 | 420 | stevescarts-1.21-1.2.18-neoforge.jar | [CreeperHost Presents Steve's Carts](https://bdcraft.net/community/viewtopic.php?t=9742) (mod patch topic); [Steve's Carts](https://bdcraft.net/community/viewtopic.php?t=300) (mod patch topic) |
| bits_n_bobs | 405 | 0 (0.0%) | 0 (0.0%) | 405 | 405 | bits_n_bobs-2.3.5.jar | No source located |
| storagedelight | 398 | 0 (0.0%) | 0 (0.0%) | 398 | 398 | storagedelight-26.09.17-1.21-neoforge.jar | No source located |
| actuallyadditions | 386 | 347 (89.9%) | 0 (0.0%) | 39 | 386 | actuallyadditions-1.3.26+mc1.21.1.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/actually-additions-bdcraft/files/all) — Published 1.21.1; [Actually Additions](https://bdcraft.net/community/viewtopic.php?t=6136) (mod patch topic) |
| draconicevolution | 386 | 0 (0.0%) | 0 (0.0%) | 386 | 386 | Draconic-Evolution-1.21.1-3.1.4.633.jar | [Draconic Evolution](https://bdcraft.net/community/viewtopic.php?t=3988) (WIP topic) |
| merrymaking | 384 | 0 (0.0%) | 0 (0.0%) | 384 | 384 | merrymaking-1.21.1-17.jar | No source located |
| integrateddynamics | 369 | 15 (4.1%) | 15 (4.1%) | 354 | 354 | integrateddynamics-1.21.1-neoforge-1.38.1.jar | [Integrated Dynamics](https://bdcraft.net/community/viewtopic.php?t=8788) (WIP topic) |
| industrialforegoing | 365 | 356 (97.5%) | 356 (97.5%) | 9 | 9 | industrialforegoing-1.21-3.6.39.jar | [Industrial Foregoing](https://bdcraft.net/community/viewtopic.php?t=6364) (mod patch topic) |
| securitycraft | 354 | 0 (0.0%) | 0 (0.0%) | 354 | 354 | [1.21.1] SecurityCraft v1.10.2.1.jar | No source located |
| createthrusters | 353 | 0 (0.0%) | 0 (0.0%) | 353 | 353 | gadgets-and-gizmos-bundled-2.0-pre-release-4.jar | No source located |
| sophisticatedstorage | 343 | 275 (80.2%) | 275 (80.2%) | 68 | 68 | sophisticatedstorage-1.21.1-1.6.10.2206.jar | [Sophisticated Storage](https://bdcraft.net/community/viewtopic.php?t=9296) (mod patch topic) |
| alltheores | 341 | 306 (89.7%) | 306 (89.7%) | 35 | 35 | alltheores-3.2.0_neoforge_1.21.1.jar | [ATO - All the Ores](https://bdcraft.net/community/viewtopic.php?t=8011) (mod patch topic) |
| minecraft | 331 | 22 (6.6%) | 22 (6.6%) | 309 | 309 | The_Undergarden-1.21.1-0.9.6.jar (+11 others) | — |
| bigreactors | 317 | 311 (98.1%) | 311 (98.1%) | 6 | 6 | ExtremeReactors2-1.21.1-2.4.28.jar | [Extreme Reactors](https://bdcraft.net/community/viewtopic.php?t=6159) (mod patch topic); [Big Reactors](https://bdcraft.net/community/viewtopic.php?t=1550) (mod patch topic) |
| byg | 308 | 0 (0.0%) | 0 (0.0%) | 308 | 308 | railways-0.2.1+neoforge-mc1.21.1.jar | No source located |
| structurize | 287 | 0 (0.0%) | 0 (0.0%) | 287 | 287 | structurize-1.0.832-1.21.1.jar | [Structurize](https://bdcraft.net/community/viewtopic.php?t=8421) (mod patch topic) |
| dyenamics | 270 | 252 (93.3%) | 252 (93.3%) | 18 | 18 | dyenamics-1.21.1-3.5.0.jar | [Dyenamics](https://bdcraft.net/community/viewtopic.php?t=9290) (mod patch topic) |
| allthemodium | 269 | 236 (87.7%) | 236 (87.7%) | 33 | 33 | allthemodium-3.2.1_mc_1.21.1.jar (+1 others) | [Allthemodium](https://bdcraft.net/community/viewtopic.php?t=8877) (mod patch topic) |
| deeperdarker | 268 | 0 (0.0%) | 0 (0.0%) | 268 | 268 | deeperdarker-neoforge-1.21.1-1.4.1.jar | No source located |
| xycraft_machines | 251 | 0 (0.0%) | 0 (0.0%) | 251 | 251 | xycraft_machines-0.7.53.jar | No source located |
| little_big_redstone | 249 | 0 (0.0%) | 0 (0.0%) | 249 | 249 | little-big-redstone-1.9.13-1.21.1.jar | No source located |
| ftblibrary | 243 | 0 (0.0%) | 0 (0.0%) | 243 | 243 | ftb-library-neoforge-2101.1.37.jar | [FTB Library](https://bdcraft.net/community/viewtopic.php?t=8752) (mod patch topic) |
| mekmm | 232 | 0 (0.0%) | 0 (0.0%) | 232 | 232 | mekmm-1.21.1-1.4.1.jar | No source located |
| ars_elemental | 229 | 0 (0.0%) | 0 (0.0%) | 229 | 229 | ars_elemental-1.21.1-0.7.10.4.jar | [Ars Elemental](https://bdcraft.net/community/viewtopic.php?t=9838) (WIP topic) |
| apothic_enchanting | 228 | 0 (0.0%) | 0 (0.0%) | 228 | 228 | ApothicEnchanting-1.21.1-1.6.4.jar | No source located |
| simulated | 226 | 0 (0.0%) | 0 (0.0%) | 226 | 226 | create-aeronautics-bundled-1.21.1-1.3.2.jar | No source located |
| evilcraft | 225 | 187 (83.1%) | 187 (83.1%) | 38 | 38 | evilcraft-1.21.1-neoforge-1.2.99.jar | [EvilCraft](https://bdcraft.net/community/viewtopic.php?t=2035) (mod patch topic) |
| powah | 223 | 158 (70.9%) | 158 (70.9%) | 65 | 65 | Powah-6.2.10.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/powah-rearchitected-bdcraft/files/all) — Published resource pack; confirm chosen 1.21.1 file; [Powah! (Rearchitected)](https://bdcraft.net/community/viewtopic.php?t=9825) (mod patch topic) |
| shiny | 222 | 0 (0.0%) | 0 (0.0%) | 222 | 222 | shiny-1.21.1-1.3.0.jar | No source located |
| tfc | 220 | 0 (0.0%) | 0 (0.0%) | 220 | 220 | railways-0.2.1+neoforge-mc1.21.1.jar | No source located |
| naturesaura | 219 | 0 (0.0%) | 0 (0.0%) | 219 | 219 | NaturesAura-41.10.jar | No source located |
| exposure | 212 | 0 (0.0%) | 0 (0.0%) | 212 | 212 | exposure-neoforge-1.21.1-1.9.21.jar | No source located |
| mcwholidays | 204 | 0 (0.0%) | 0 (0.0%) | 204 | 204 | mcw-holidays-1.1.2-mc1.21.1neoforge.jar | No source located |
| theurgy | 204 | 0 (0.0%) | 0 (0.0%) | 204 | 204 | theurgy-1.21.1-neoforge-1.78.0.jar | No source located |
| cookingforblockheads | 202 | 201 (99.5%) | 201 (99.5%) | 1 | 1 | cookingforblockheads-neoforge-1.21.1-21.1.24.jar | [Cooking for Blockheads](https://bdcraft.net/community/viewtopic.php?t=5742) (mod patch topic) |
| rechiseledcreate | 200 | 0 (0.0%) | 0 (0.0%) | 200 | 200 | rechiseledcreate-1.1.1-neoforge-mc1.21.jar | No source located |
| aquaculture | 195 | 118 (60.5%) | 118 (60.5%) | 77 | 77 | Aquaculture-1.21.1-2.7.22.jar | [Aquaculture 1 & 2](https://bdcraft.net/community/viewtopic.php?t=2783) (mod patch topic) |
| extended_industrialization | 195 | 0 (0.0%) | 0 (0.0%) | 195 | 195 | extended-industrialization-1.16.4-1.21.1.jar | No source located |
| everythingcopper | 182 | 162 (89.0%) | 162 (89.0%) | 20 | 20 | everythingcopper-1.21.1-2.4.5.jar | No source located |
| mahoutsukai | 180 | 0 (0.0%) | 0 (0.0%) | 180 | 180 | mahoutsukai-1.21.1-v1.36.29.jar | No source located |
| sgearmetalworks | 179 | 0 (0.0%) | 0 (0.0%) | 179 | 179 | sgearmetalworks-1.21.1-1.5.0.jar | No source located |
| crittersandcompanions | 174 | 0 (0.0%) | 0 (0.0%) | 174 | 174 | crittersandcompanions-neoforge-1.21.1-2.7.1.jar | No source located |
| mcwtrpdoors | 169 | 108 (63.9%) | 0 (0.0%) | 61 | 169 | mcw-trapdoors-1.1.5-mc1.21.1neoforge.jar | [Macaw's Trapdoors](https://bdcraft.net/community/viewtopic.php?t=9805) (WIP topic) |
| ironfurnaces | 168 | 168 (100.0%) | 168 (100.0%) | 0 | 0 | ironfurnaces-neoforge-1.21.1-4.3.2.jar | — |
| extendedae | 166 | 31 (18.7%) | 31 (18.7%) | 135 | 135 | ExtendedAE-1.21-2.2.35-neoforge.jar | [ExtendedAE](https://bdcraft.net/community/viewtopic.php?t=9251) (mod patch topic) |
| mcwwindows | 164 | 69 (42.1%) | 69 (42.1%) | 95 | 95 | mcw-mcwwindows-2.4.2-mc1.21.1neoforge.jar | [Macaw's Windows](https://bdcraft.net/community/viewtopic.php?t=8830) (mod patch topic) |
| reliquary | 163 | 157 (96.3%) | 157 (96.3%) | 6 | 6 | reliquary-1.21.1-2.0.81.1579.jar | [Reliquary / Reincarnations](https://bdcraft.net/community/viewtopic.php?t=431) (mod patch topic) |
| natures_spirit | 155 | 0 (0.0%) | 0 (0.0%) | 155 | 155 | railways-0.2.1+neoforge-mc1.21.1.jar | No source located |
| connectedglass | 152 | 0 (0.0%) | 0 (0.0%) | 152 | 152 | connectedglass-1.1.14-neoforge-mc1.21.jar | No source located |
| simplylight | 152 | 0 (0.0%) | 0 (0.0%) | 152 | 152 | simplylight-1.5.3+1.21.1-b4.jar | No source located |
| apotheosis | 150 | 0 (0.0%) | 0 (0.0%) | 150 | 150 | Apotheosis-1.21.1-8.9.0.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/apotheosis-bdcraft/files/all) — Published 1.21.1; Apotheosis 8.9 release; [Apotheosis](https://bdcraft.net/community/viewtopic.php?t=10051) (mod patch topic) |
| mcwpaths | 146 | 0 (0.0%) | 0 (0.0%) | 146 | 146 | mcw-mcwpaths-1.1.1-mc1.21.1neoforge.jar | No source located |
| tempad | 144 | 0 (0.0%) | 0 (0.0%) | 144 | 144 | tempad-1.21.1-3.0.4-all.jar | [Tempad](https://bdcraft.net/community/viewtopic.php?t=9250) (mod patch topic) |
| ars_elemancy | 142 | 0 (0.0%) | 0 (0.0%) | 142 | 142 | ars_elemancy-1.21.1-1.18.3.jar | No source located |
| buildinggadgets2 | 142 | 87 (61.3%) | 87 (61.3%) | 55 | 55 | buildinggadgets2-1.3.9.jar | [Building Gadgets](https://bdcraft.net/community/viewtopic.php?t=6670) (mod patch topic); related/legacy series only |
| rftoolsutility | 139 | 135 (97.1%) | 0 (0.0%) | 4 | 139 | rftoolsutility-1.21-7.0.12.jar | [RFTools](https://bdcraft.net/community/viewtopic.php?t=4985) (mod patch topic); related/legacy series only |
| advanced_ae | 129 | 0 (0.0%) | 0 (0.0%) | 129 | 129 | AdvancedAE-1.6.12-1.21.1.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/advancedae-bdcraft/files/all) — Published 1.21.1; [AdvancedAE](https://bdcraft.net/community/viewtopic.php?t=10129) (mod patch topic) |
| createaddition | 127 | 0 (0.0%) | 0 (0.0%) | 127 | 127 | createaddition-1.7.2.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/create-crafts-additions-bdcraft/files/all) — Published Create 6 / 1.21.1; [Create Crafts & Additions](https://bdcraft.net/community/viewtopic.php?t=9813) (mod patch topic) |
| brandonscore | 125 | 0 (0.0%) | 0 (0.0%) | 125 | 125 | BrandonsCore-1.21.1-3.2.1.309.jar | No source located |
| ldlib2 | 125 | 0 (0.0%) | 0 (0.0%) | 125 | 125 | ldlib2-neoforge-1.21.1-2.2.44-all.jar | No source located |
| numismatics | 119 | 0 (0.0%) | 0 (0.0%) | 119 | 119 | CreateNumismatics-1.1.0+neoforge-mc1.21.1.jar | No source located |
| bibliocraft | 118 | 0 (0.0%) | 0 (0.0%) | 118 | 118 | bibliocraft-1.21.1-1.6.6.jar | [BiblioCraft](https://bdcraft.net/community/viewtopic.php?t=1242) (mod patch topic) |
| ars_technica | 117 | 0 (0.0%) | 0 (0.0%) | 117 | 117 | ars_technica-1.21.1-2.7.6.jar | No source located |
| sushigocrafting | 116 | 0 (0.0%) | 0 (0.0%) | 116 | 116 | sushigocrafting-1.21-0.6.7.jar | No source located |
| xycraft_world | 116 | 0 (0.0%) | 0 (0.0%) | 116 | 116 | xycraft_world-0.7.53.jar | No source located |
| ars_additions | 115 | 0 (0.0%) | 0 (0.0%) | 115 | 115 | ars_additions-1.21.1-21.3.0.jar | No source located |
| artifacts | 115 | 0 (0.0%) | 0 (0.0%) | 115 | 115 | artifacts-neoforge-13.2.5.jar | [Artifacts](https://bdcraft.net/community/viewtopic.php?t=9695) (WIP topic); [Artifacts](https://bdcraft.net/community/viewtopic.php?t=9159) (WIP topic) |
| productivemetalworks | 112 | 90 (80.4%) | 0 (0.0%) | 22 | 112 | productivemetalworks-1.21.1-1.15.1.jar | [Productive Metalworks](https://bdcraft.net/community/viewtopic.php?t=9856) (WIP topic) |
| createpropulsion | 111 | 0 (0.0%) | 0 (0.0%) | 111 | 111 | createpropulsion-1.1.5.jar | No source located |
| colorfulhearts | 110 | 110 (100.0%) | 110 (100.0%) | 0 | 0 | colorfulhearts-neoforge-1.21.1-10.5.9.jar | — |
| olympus | 103 | 0 (0.0%) | 0 (0.0%) | 103 | 103 | tempad-1.21.1-3.0.4-all.jar | No source located |
| integratedtunnels | 97 | 0 (0.0%) | 0 (0.0%) | 97 | 97 | integratedtunnels-1.21.1-neoforge-1.13.0.jar | [Integrated Dynamics](https://bdcraft.net/community/viewtopic.php?t=8788) (WIP topic); related/legacy series only |
| refinedtypes | 97 | 0 (0.0%) | 0 (0.0%) | 97 | 97 | refined-types-1.21.1-0.3.2.jar | No source located |
| laserio | 96 | 0 (0.0%) | 0 (0.0%) | 96 | 96 | laserio-1.9.11.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/laserio-bdcraft/files/all) — Published 1.21 series; confirm chosen resolution/version; [LaserIO](https://bdcraft.net/community/viewtopic.php?t=9477) (mod patch topic) |
| mob_grinding_utils | 94 | 0 (0.0%) | 0 (0.0%) | 94 | 94 | mob_grinding_utils-1.1.10+mc1.21.1.jar | No source located |
| parcool | 93 | 0 (0.0%) | 0 (0.0%) | 93 | 93 | ParCool-1.21.1-4.0.2.0.jar | No source located |
| sophisticatedbackpacks | 93 | 70 (75.3%) | 70 (75.3%) | 23 | 23 | sophisticatedbackpacks-1.21.1-3.26.17.2232.jar | [Sophisticated Backpacks](https://bdcraft.net/community/viewtopic.php?t=8834) (mod patch topic) |
| cabletiers | 90 | 71 (78.9%) | 0 (0.0%) | 19 | 90 | cabletiers-neoforge-1.21.1-0.6.15.jar | [Cable Tiers](https://bdcraft.net/community/viewtopic.php?t=8715) (mod patch topic) |
| create_submarine | 90 | 0 (0.0%) | 0 (0.0%) | 90 | 90 | create_submarine-3.4.8.jar | No source located |
| journeymap | 90 | 0 (0.0%) | 0 (0.0%) | 90 | 90 | journeymap-neoforge-1.21.1-6.0.9.jar | No source located |
| megacells | 90 | 57 (63.3%) | 57 (63.3%) | 33 | 33 | megacells-4.11.0.jar | [MEGA Cells](https://bdcraft.net/community/viewtopic.php?t=8716) (mod patch topic) |
| aeronautics | 89 | 0 (0.0%) | 0 (0.0%) | 89 | 89 | create-aeronautics-bundled-1.21.1-1.3.2.jar | No source located |
| functionalstorage | 89 | 79 (88.8%) | 79 (88.8%) | 10 | 10 | functionalstorage-1.21.1-1.5.8.jar | [Functional Storage](https://bdcraft.net/community/viewtopic.php?t=8917) (mod patch topic) |
| rootsclassic | 89 | 0 (0.0%) | 0 (0.0%) | 89 | 89 | RootsClassic-1.21.1-1.5.10.jar | No source located |
| waystones | 88 | 13 (14.8%) | 13 (14.8%) | 75 | 75 | waystones-neoforge-1.21.1-21.1.46.jar (+1 others) | [Download/source](https://www.curseforge.com/minecraft/texture-packs/waystones-bdcraft/files/all) — Published 1.21 series; confirm chosen resolution/version; [Waystones](https://bdcraft.net/community/viewtopic.php?t=6469) (mod patch topic) |
| ftbquests | 86 | 50 (58.1%) | 50 (58.1%) | 36 | 36 | ftb-quests-neoforge-2101.1.30.jar | [FTB Quests](https://bdcraft.net/community/viewtopic.php?t=6696) (mod patch topic) |
| mekanismtools | 85 | 85 (100.0%) | 85 (100.0%) | 0 | 0 | MekanismTools-1.21.1-10.7.19.85.jar | — |
| modularrouters | 85 | 0 (0.0%) | 0 (0.0%) | 85 | 85 | modular-routers-13.2.7+mc1.21.1.jar | No source located |
| expandedae | 84 | 0 (0.0%) | 0 (0.0%) | 84 | 84 | expandedae-2.1.1.jar | No source located |
| xycraft_override | 84 | 0 (0.0%) | 0 (0.0%) | 84 | 84 | xycraft_override-0.7.53.jar | No source located |
| morered | 83 | 0 (0.0%) | 0 (0.0%) | 83 | 83 | morered-1.21.1-6.0.0.3.jar | No source located |
| accessories | 81 | 0 (0.0%) | 0 (0.0%) | 81 | 81 | aether-1.21.1-1.5.10-neoforge.jar | No source located |
| mffs | 81 | 0 (0.0%) | 0 (0.0%) | 81 | 81 | mffs-5.4.44.jar | No source located |
| mininggadgets | 79 | 0 (0.0%) | 0 (0.0%) | 79 | 79 | mininggadgets-1.18.8.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/mining-gadgets-bdcraft/files/all) — Published 1.21.1; [Mining Gadgets](https://bdcraft.net/community/viewtopic.php?t=10055) (mod patch topic) |
| rftoolspower | 75 | 74 (98.7%) | 0 (0.0%) | 1 | 75 | rftoolspower-1.21-7.0.6.jar | [RFTools](https://bdcraft.net/community/viewtopic.php?t=4985) (mod patch topic); related/legacy series only |
| potionsmaster | 74 | 0 (0.0%) | 0 (0.0%) | 74 | 74 | potionsmaster-21.1.113-1.0.1.jar | No source located |
| aeroworks | 72 | 0 (0.0%) | 0 (0.0%) | 72 | 72 | aeroworks-1.5.0.jar | No source located |
| comforts | 67 | 67 (100.0%) | 67 (100.0%) | 0 | 0 | comforts-neoforge-9.0.5+1.21.1.jar | — |
| titanium | 67 | 0 (0.0%) | 0 (0.0%) | 67 | 67 | titanium-1.21-4.0.51.jar | No source located |
| blue_skies | 66 | 0 (0.0%) | 0 (0.0%) | 66 | 66 | railways-0.2.1+neoforge-mc1.21.1.jar | No source located |
| mcwlights | 66 | 0 (0.0%) | 0 (0.0%) | 66 | 66 | mcw-lights-1.1.5-mc1.21.1neoforge.jar | No source located |
| botanypots | 65 | 0 (0.0%) | 0 (0.0%) | 65 | 65 | botanypots-neoforge-1.21.1-21.1.44.jar | [Botany Pots](https://bdcraft.net/community/viewtopic.php?t=9352) (mod patch topic) |
| framedblocks | 64 | 48 (75.0%) | 48 (75.0%) | 16 | 16 | FramedBlocks-10.6.3.jar | [FramedBlocks](https://bdcraft.net/community/viewtopic.php?t=8730) (mod patch topic) |
| moonlight | 63 | 0 (0.0%) | 0 (0.0%) | 63 | 63 | moonlight-1.21.1-3.7.2-neoforge.jar | [Moonlight Lib](https://bdcraft.net/community/viewtopic.php?t=8833) (mod patch topic) |
| extradisks | 62 | 7 (11.3%) | 0 (0.0%) | 55 | 62 | ExtraDisks-1.21.1-4.0.15.jar | [Extra Disks](https://bdcraft.net/community/viewtopic.php?t=8714) (mod patch topic) |
| livingthings | 62 | 0 (0.0%) | 0 (0.0%) | 62 | 62 | livingthings-neoforge-1.21.1-2.3.2.jar | No source located |
| mysticalagradditions | 62 | 62 (100.0%) | 62 (100.0%) | 0 | 0 | MysticalAgradditions-1.21.1-8.0.15.jar | — |
| rftoolsbuilder | 62 | 44 (71.0%) | 0 (0.0%) | 18 | 62 | rftoolsbuilder-1.21-7.0.8.jar | [RFTools](https://bdcraft.net/community/viewtopic.php?t=4985) (mod patch topic); related/legacy series only |
| xnet | 62 | 62 (100.0%) | 0 (0.0%) | 0 | 62 | xnet-1.21-7.0.7.jar | [XNet](https://bdcraft.net/community/viewtopic.php?t=6144) (mod patch topic) |
| mcwfences | 59 | 3 (5.1%) | 3 (5.1%) | 56 | 56 | mcw-mcwfences-1.2.1-mc1.21.1neoforge.jar | [Macaw's Fences and Walls](https://bdcraft.net/community/viewtopic.php?t=8828) (mod patch topic) |
| mekanismgenerators | 59 | 59 (100.0%) | 59 (100.0%) | 0 | 0 | MekanismGenerators-1.21.1-10.7.19.85.jar | — |
| create_enchantment_industry | 57 | 0 (0.0%) | 0 (0.0%) | 57 | 57 | create-enchantment-industry-2.5.4b.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/create-enchantment-industry-bdcraft/files/all) — Legacy 1.20 series only; path/format validation needed; [Create Enchantment Industry](https://bdcraft.net/community/viewtopic.php?t=9639) (mod patch topic) |
| domum_ornamentum | 57 | 19 (33.3%) | 19 (33.3%) | 38 | 38 | domum-ornamentum-1.0.236-snapshot-main.jar | [Domum Ornamentum](https://bdcraft.net/community/viewtopic.php?t=9177) (WIP topic) |
| enderstorage | 57 | 57 (100.0%) | 57 (100.0%) | 0 | 0 | EnderStorage-1.21.1-2.13.0.191.jar | — |
| bellsandwhistles | 54 | 0 (0.0%) | 0 (0.0%) | 54 | 54 | bellsandwhistles-0.4.7-1.21.1.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/create-bells-whistles-bdcraft/files/all) — Published 1.21.1; [Create: Bells & Whistles](https://bdcraft.net/community/viewtopic.php?t=9713) (mod patch topic) |
| modularbees | 54 | 0 (0.0%) | 0 (0.0%) | 54 | 54 | ModularBees-1.21.1-3.4-neoforge.jar | No source located |
| gatezero | 53 | 0 (0.0%) | 0 (0.0%) | 53 | 53 | gatezero-1.1.0-mc1.21.1-neoforge.jar | No source located |
| simulatedcoasters | 53 | 0 (0.0%) | 0 (0.0%) | 53 | 53 | simulatedcoasters-0.1.6.jar | No source located |
| jei | 51 | 0 (0.0%) | 0 (0.0%) | 51 | 51 | toomanyrecipeviewers-0.9.4-mc.21.1.jar | [Just Enough Items (JEI)](https://bdcraft.net/community/viewtopic.php?t=5122) (mod patch topic) |
| nochatreports | 49 | 0 (0.0%) | 0 (0.0%) | 49 | 49 | NoChatReports-NEOFORGE-1.21.1-v2.9.1.jar | No source located |
| allthetweaks | 48 | 18 (37.5%) | 18 (37.5%) | 30 | 30 | allthetweaks-1.21.1-2.12.1.jar | [All The Tweaks](https://bdcraft.net/community/viewtopic.php?t=9258) (mod patch topic) |
| trender | 47 | 0 (0.0%) | 0 (0.0%) | 47 | 47 | entityculling-neoforge-1.12.3-mc1.21.1.jar (+1 others) | No source located |
| coasterfins | 46 | 0 (0.0%) | 0 (0.0%) | 46 | 46 | Create-Coasters-Simulated-Additions-0.2.5.jar | No source located |
| moderndynamics | 46 | 0 (0.0%) | 0 (0.0%) | 46 | 46 | Modern-Dynamics-0.9.6.jar | No source located |
| extrastorage | 45 | 33 (73.3%) | 0 (0.0%) | 12 | 45 | ExtraStorage-1.21.1-5.1.0.jar | [ExtraStorage](https://bdcraft.net/community/viewtopic.php?t=8713) (mod patch topic) |
| create_dd | 44 | 0 (0.0%) | 0 (0.0%) | 44 | 44 | railways-0.2.1+neoforge-mc1.21.1.jar | No source located |
| starbunclemania | 43 | 0 (0.0%) | 0 (0.0%) | 43 | 43 | starbunclemania-1.21.1-1.5.9.jar | No source located |
| compactmachines | 42 | 40 (95.2%) | 0 (0.0%) | 2 | 42 | compactmachines-neoforge-7.0.81.jar | [Compact Machines](https://bdcraft.net/community/viewtopic.php?t=3435) (mod patch topic) |
| fluxnetworks | 41 | 41 (100.0%) | 41 (100.0%) | 0 | 0 | FluxNetworks-1.21.1-8.0.0.jar | — |
| bhc | 40 | 31 (77.5%) | 31 (77.5%) | 9 | 9 | baubley-heart-canisters-1.21.1-1.5.0.jar | [Baubley Heart Canisters](https://bdcraft.net/community/viewtopic.php?t=8720) (mod patch topic) |
| create_high_seas | 39 | 0 (0.0%) | 0 (0.0%) | 39 | 39 | create_submarine-3.4.8.jar | No source located |
| hostilenetworks | 39 | 23 (59.0%) | 23 (59.0%) | 16 | 16 | HostileNeuralNetworks-1.21.1-6.5.1.jar | [Hostile Neural Networks](https://bdcraft.net/community/viewtopic.php?t=8856) (mod patch topic) |
| lootr | 39 | 13 (33.3%) | 13 (33.3%) | 26 | 26 | lootr-neoforge-1.21.1-1.11.38.127.jar | [Lootr](https://bdcraft.net/community/viewtopic.php?t=9148) (WIP topic) |
| solargeneration | 39 | 0 (0.0%) | 0 (0.0%) | 39 | 39 | SolarGeneration-1.21.1-7.0.3.jar | [SolarGeneration](https://bdcraft.net/community/viewtopic.php?t=9593) (mod patch topic) |
| energymeter | 37 | 0 (0.0%) | 0 (0.0%) | 37 | 37 | energymeter-neoforge-1.21.1-0.5.3.jar | No source located |
| polylib | 37 | 0 (0.0%) | 0 (0.0%) | 37 | 37 | polylib-2100.1.0-build.183-neoforge.jar | [PolyLib](https://bdcraft.net/community/viewtopic.php?t=8837) (mod patch topic) |
| logisticsnetworks | 35 | 0 (0.0%) | 0 (0.0%) | 35 | 35 | logisticsnetworks-1.21.1-1.17.2.jar | No source located |
| redstonepen | 33 | 0 (0.0%) | 0 (0.0%) | 33 | 33 | redstonepen-1.21-neoforge-1.11.42.jar | No source located |
| cloudglass | 32 | 0 (0.0%) | 0 (0.0%) | 32 | 32 | CloudGlass-1.21.1-1.1.0.jar | No source located |
| explorerscompass | 32 | 0 (0.0%) | 0 (0.0%) | 32 | 32 | ExplorersCompass-1.21.1-3.4.0-neoforge.jar | [Explorer's Compass](https://bdcraft.net/community/viewtopic.php?t=9872) (mod patch topic) |
| mcwroofs | 32 | 9 (28.1%) | 9 (28.1%) | 23 | 23 | mcw-roofs-2.3.2-mc1.21.1neoforge.jar | [Macaw's Roofs](https://bdcraft.net/community/viewtopic.php?t=8829) (mod patch topic) |
| naturescompass | 32 | 32 (100.0%) | 32 (100.0%) | 0 | 0 | NaturesCompass-1.21.1-3.4.0-neoforge.jar | — |
| coastersengineered | 31 | 0 (0.0%) | 0 (0.0%) | 31 | 31 | coastersengineered-1.21.1-1.1.1.jar | No source located |
| modonomicon | 31 | 0 (0.0%) | 0 (0.0%) | 31 | 31 | modonomicon-1.21.1-neoforge-1.121.0.jar | [Modonomicon](https://bdcraft.net/community/viewtopic.php?t=9586) (mod patch topic) |
| sfm | 31 | 0 (0.0%) | 0 (0.0%) | 31 | 31 | Super Factory Manager (SFM)-MC1.21.1-4.34.0.jar | No source located |
| xycraft_core | 31 | 0 (0.0%) | 0 (0.0%) | 31 | 31 | xycraft_core-0.7.53-all.jar | No source located |
| rftoolsstorage | 30 | 0 (0.0%) | 0 (0.0%) | 30 | 30 | rftoolsstorage-1.21-6.0.5.jar | [RFTools](https://bdcraft.net/community/viewtopic.php?t=4985) (mod patch topic); related/legacy series only |
| rftoolsbase | 29 | 28 (96.6%) | 0 (0.0%) | 1 | 29 | rftoolsbase-1.21-6.0.11.jar | [RFTools](https://bdcraft.net/community/viewtopic.php?t=4985) (mod patch topic); related/legacy series only |
| utilitarian | 28 | 10 (35.7%) | 10 (35.7%) | 18 | 18 | utilitarian-1.21.1-0.19.2.jar | [Utilitarian](https://bdcraft.net/community/viewtopic.php?t=9620) (mod patch topic) |
| createdeliveryrequired | 27 | 0 (0.0%) | 0 (0.0%) | 27 | 27 | createdeliveryrequired-1.0.2.jar | No source located |
| creategeoresonance | 26 | 0 (0.0%) | 0 (0.0%) | 26 | 26 | creategeoresonance-neoforge-1.21.1-1.2.0.jar | No source located |
| curios | 26 | 23 (88.5%) | 23 (88.5%) | 3 | 3 | ars_elemental-1.21.1-0.7.10.4.jar (+2 others) | [Curios](https://bdcraft.net/community/viewtopic.php?t=8690) (mod patch topic) |
| ftbchunks | 26 | 0 (0.0%) | 0 (0.0%) | 26 | 26 | ftb-chunks-neoforge-2101.1.22.jar | No source located |
| resourcefulconfig | 26 | 0 (0.0%) | 0 (0.0%) | 26 | 26 | resourcefulconfig-neoforge-1.21-3.0.11.jar | No source located |
| crystalix | 25 | 0 (0.0%) | 0 (0.0%) | 25 | 25 | crystalix-3.0.3.jar | No source located |
| lollipop | 25 | 1 (4.0%) | 1 (4.0%) | 24 | 24 | Powah-6.2.10.jar | No source located |
| betteradvancedtooltips | 24 | 0 (0.0%) | 0 (0.0%) | 24 | 24 | kubejs-neoforge-2101.7.2-build.368.jar | No source located |
| allthearcanistgear | 23 | 0 (0.0%) | 0 (0.0%) | 23 | 23 | allthearcanistgear-1.21.1-21.3.2.jar | No source located |
| cobblegengalore | 23 | 0 (0.0%) | 0 (0.0%) | 23 | 23 | cobblegengalore-1.21.1-0.2.9.jar | [Cobblegen Galore](https://bdcraft.net/community/viewtopic.php?t=10018) (mod patch topic) |
| interiors | 23 | 0 (0.0%) | 0 (0.0%) | 23 | 23 | interiors-0.6.1 v3.jar | [Download/source](https://bdcraft.net/community/viewtopic.php?t=9521) — Archive checked: 23/23; [Create: Interiors](https://bdcraft.net/community/viewtopic.php?t=9521) (mod patch topic) |
| create_abyss | 22 | 0 (0.0%) | 0 (0.0%) | 22 | 22 | create_submarine-3.4.8.jar | No source located |
| integratedcrafting | 22 | 0 (0.0%) | 0 (0.0%) | 22 | 22 | integratedcrafting-1.21.1-neoforge-1.8.0.jar | [Integrated Dynamics](https://bdcraft.net/community/viewtopic.php?t=8788) (WIP topic); related/legacy series only |
| mifa | 22 | 0 (0.0%) | 0 (0.0%) | 22 | 22 | mifa-neoforge-1.21.x-2.1.0.jar | No source located |
| mysticalautomation | 22 | 0 (0.0%) | 0 (0.0%) | 22 | 22 | MysticalAutomation-1.21.1-1.0.8.jar | No source located |
| not_enough_glyphs | 22 | 0 (0.0%) | 0 (0.0%) | 22 | 22 | not_enough_glyphs-1.21.1-4.6.2.jar | No source located |
| codechickenlib | 21 | 0 (0.0%) | 0 (0.0%) | 21 | 21 | CodeChickenLib-1.21.1-4.6.1.529.jar | No source located |
| mcwfurnitures | 20 | 0 (0.0%) | 0 (0.0%) | 20 | 20 | mcw-furniture-3.4.1-mc1.21.1neoforge.jar | No source located |
| kubejs | 19 | 0 (0.0%) | 0 (0.0%) | 19 | 19 | kubejs-neoforge-2101.7.2-build.368.jar | No source located |
| another_furniture | 18 | 0 (0.0%) | 0 (0.0%) | 18 | 18 | dyenamicsandfriends-1.21.1-2.2.2.jar | No source located |
| ars_arsenal | 18 | 0 (0.0%) | 0 (0.0%) | 18 | 18 | ars_elemental-1.21.1-0.7.10.4.jar | No source located |
| coasterssimulatedextratypes | 18 | 0 (0.0%) | 0 (0.0%) | 18 | 18 | coasterssimulatedextratypes-1.2.0.jar | No source located |
| elevatorid | 18 | 18 (100.0%) | 18 (100.0%) | 0 | 0 | elevatorid-neoforge-1.21.1-1.11.4.jar | — |
| farmingforblockheads | 18 | 0 (0.0%) | 0 (0.0%) | 18 | 18 | farmingforblockheads-neoforge-1.21.1-21.1.14.jar | [Farming For Blockheads](https://bdcraft.net/community/viewtopic.php?t=8673) (mod patch topic) |
| interdimensionalwirelesstransmitter | 18 | 0 (0.0%) | 0 (0.0%) | 18 | 18 | interdimensionalwirelesstransmitter-neoforge-1.21.1-0.1.5.jar | No source located |
| sophisticatedcore | 18 | 15 (83.3%) | 15 (83.3%) | 3 | 3 | sophisticatedcore-1.21.1-1.5.19.2434.jar | [Sophisticated Core](https://bdcraft.net/community/viewtopic.php?t=8835) (mod patch topic) |
| patchouli | 17 | 10 (58.8%) | 10 (58.8%) | 7 | 7 | Patchouli-1.21.1-93-NEOFORGE.jar | [Patchouli](https://bdcraft.net/community/viewtopic.php?t=8068) (mod patch topic) |
| placebo | 17 | 0 (0.0%) | 0 (0.0%) | 17 | 17 | Placebo-1.21.1-9.9.4.jar | No source located |
| productivelib | 17 | 0 (0.0%) | 0 (0.0%) | 17 | 17 | productivebees-1.21.1-13.14.0.jar (+2 others) | No source located |
| sawmill | 17 | 0 (0.0%) | 0 (0.0%) | 17 | 17 | sawmill-1.21-1.8.1-neoforge.jar | No source located |
| create_central_kitchen | 16 | 0 (0.0%) | 0 (0.0%) | 16 | 16 | create-central-kitchen-2.6.2b.jar | No source located |
| create_dragons_plus | 16 | 0 (0.0%) | 0 (0.0%) | 16 | 16 | CreateDragonsPlus-1.11.9.jar | No source located |
| luminax | 16 | 0 (0.0%) | 0 (0.0%) | 16 | 16 | luminax-1.3.1_neoforge_1.21.1.jar | No source located |
| refinedstorage_mekanism_integration | 16 | 0 (0.0%) | 0 (0.0%) | 16 | 16 | refinedstorage-mekanism-integration-1.2.0.jar | No source located |
| sauce | 16 | 0 (0.0%) | 0 (0.0%) | 16 | 16 | ars_elemancy-1.21.1-1.18.3.jar (+4 others) | No source located |
| simplemagnets | 16 | 0 (0.0%) | 0 (0.0%) | 16 | 16 | simplemagnets-1.1.12c-neoforge-mc1.21.jar | [Simple Magnets](https://bdcraft.net/community/viewtopic.php?t=8918) (mod patch topic) |
| ae2importexportcard | 15 | 0 (0.0%) | 0 (0.0%) | 15 | 15 | ae2importexportcard-1.21.1-1.9.1.jar | [AE2 Import Export Card](https://bdcraft.net/community/viewtopic.php?t=9411) (mod patch topic) |
| pipez | 15 | 15 (100.0%) | 15 (100.0%) | 0 | 0 | pipez-neoforge-1.21.1-1.2.31.jar | — |
| allthecompressed | 14 | 10 (71.4%) | 10 (71.4%) | 4 | 4 | allthecompressed-1.21.1-4.4.0.jar | [AllTheCompressed](https://bdcraft.net/community/viewtopic.php?t=9259) (mod patch topic) |
| appmek | 14 | 0 (0.0%) | 0 (0.0%) | 14 | 14 | Applied-Mekanistics-1.6.3.jar | [Applied Mekanistics](https://bdcraft.net/community/viewtopic.php?t=8701) (mod patch topic) |
| guideme | 14 | 0 (0.0%) | 0 (0.0%) | 14 | 14 | guideme-21.1.19.jar | No source located |
| constructionstick | 13 | 0 (0.0%) | 0 (0.0%) | 13 | 13 | ConstructionSticks-1.21.1-1.5.0.jar | [Construction Sticks](https://bdcraft.net/community/viewtopic.php?t=10011) (mod patch topic) |
| ironjetpacks | 13 | 13 (100.0%) | 13 (100.0%) | 0 | 0 | IronJetpacks-1.21.1-8.0.11.jar | — |
| neo_auth | 13 | 0 (0.0%) | 0 (0.0%) | 13 | 13 | NeoAuth-1.21.1-1.0.1.jar | No source located |
| apothic_attributes | 12 | 12 (100.0%) | 12 (100.0%) | 0 | 0 | ApothicAttributes-1.21.1-2.11.0.jar | — |
| arseng | 12 | 0 (0.0%) | 0 (0.0%) | 12 | 12 | arseng-2.1.1-beta.jar | No source located |
| integratedscripting | 12 | 0 (0.0%) | 0 (0.0%) | 12 | 12 | integratedscripting-1.21.1-neoforge-1.0.27.jar | [Integrated Dynamics](https://bdcraft.net/community/viewtopic.php?t=8788) (WIP topic); related/legacy series only |
| integratedterminals | 12 | 0 (0.0%) | 0 (0.0%) | 12 | 12 | integratedterminals-1.21.1-neoforge-1.11.1.jar | [Integrated Dynamics](https://bdcraft.net/community/viewtopic.php?t=8788) (WIP topic); related/legacy series only |
| offroad | 12 | 0 (0.0%) | 0 (0.0%) | 12 | 12 | create-aeronautics-bundled-1.21.1-1.3.2.jar | No source located |
| oracle_index | 12 | 0 (0.0%) | 0 (0.0%) | 12 | 12 | oracle_index-neoforge-1.4.0.jar | No source located |
| oritechthings | 12 | 0 (0.0%) | 0 (0.0%) | 12 | 12 | oritechthings-0.0.48.jar | No source located |
| trashcans | 12 | 0 (0.0%) | 0 (0.0%) | 12 | 12 | trashcans-1.1.2-neoforge-mc1.21.jar | [Trash Cans](https://bdcraft.net/community/viewtopic.php?t=8836) (mod patch topic) |
| create_aquatic_ambitions | 11 | 0 (0.0%) | 0 (0.0%) | 11 | 11 | create_aquatic_ambitions-1.21.1-2.0.4.jar | No source located |
| hexcasting | 11 | 0 (0.0%) | 0 (0.0%) | 11 | 11 | railways-0.2.1+neoforge-mc1.21.1.jar | No source located |
| merequester | 11 | 0 (0.0%) | 0 (0.0%) | 11 | 11 | merequester-neoforge-1.21.1-1.5.0.jar | [ME Requester](https://bdcraft.net/community/viewtopic.php?t=9143) (mod patch topic) |
| owo | 11 | 0 (0.0%) | 0 (0.0%) | 11 | 11 | owo-lib-neoforge-0.12.15.6-beta.1+1.21.jar | No source located |
| treetap | 11 | 0 (0.0%) | 0 (0.0%) | 11 | 11 | treetap-1.21.1-0.4.6.jar | No source located |
| crafting_on_a_stick | 10 | 9 (90.0%) | 9 (90.0%) | 1 | 1 | crafting_on_a_stick-1.21.0.6.jar | [Crafting on a Stick](https://bdcraft.net/community/viewtopic.php?t=8704) (mod patch topic) |
| dummmmmmy | 10 | 0 (0.0%) | 0 (0.0%) | 10 | 10 | dummmmmmy-1.21-2.1.2-neoforge.jar | No source located |
| dysoncubeproject | 10 | 0 (0.0%) | 0 (0.0%) | 10 | 10 | dysoncubeproject-1.0.5.jar | No source located |
| industrialization_overdrive | 10 | 0 (0.0%) | 0 (0.0%) | 10 | 10 | industrialization_overdrive-1.14.0+1.21.1.jar | No source located |
| mcwbridges | 10 | 7 (70.0%) | 7 (70.0%) | 3 | 3 | mcw-bridges-3.1.2-mc1.21.1neoforge.jar | [Macaw's Bridges](https://bdcraft.net/community/viewtopic.php?t=8826) (mod patch topic) |
| toolbelt | 10 | 9 (90.0%) | 9 (90.0%) | 1 | 1 | ToolBelt-1.21.1-2.2.10.jar | [Tool Belt](https://bdcraft.net/community/viewtopic.php?t=9354) (mod patch topic) |
| copycats | 9 | 0 (0.0%) | 0 (0.0%) | 9 | 9 | copycats-3.0.11-mc.1.21.1-neoforge.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/create-copycats-bdcraft/files/all) — Archive checked: 7/9; [Create: Copycats+](https://bdcraft.net/community/viewtopic.php?t=9912) (mod patch topic) |
| sussysniffers | 9 | 0 (0.0%) | 0 (0.0%) | 9 | 9 | sussysniffers-1.21.1-0.1.3.jar | No source located |
| wirelesschargers | 9 | 9 (100.0%) | 9 (100.0%) | 0 | 0 | wirelesschargers-1.0.9a-neoforge-mc1.21.jar | — |
| addon_gancho | 8 | 0 (0.0%) | 0 (0.0%) | 8 | 8 | create_grappling_hooks-1.3.0.jar | No source located |
| easy_villagers | 8 | 0 (0.0%) | 0 (0.0%) | 8 | 8 | easy-villagers-neoforge-1.21.1-1.1.49.jar | [Easy Villagers](https://bdcraft.net/community/viewtopic.php?t=9286) (mod patch topic) |
| emi | 8 | 7 (87.5%) | 7 (87.5%) | 1 | 1 | emi-1.1.24+1.21.1+neoforge.jar | [EMI](https://bdcraft.net/community/viewtopic.php?t=9193) (mod patch topic) |
| ichunutil | 8 | 0 (0.0%) | 0 (0.0%) | 8 | 8 | iChunUtil-1.21-NeoForge-1.0.3.jar | No source located |
| restrictions | 8 | 0 (0.0%) | 0 (0.0%) | 8 | 8 | restrictions-1.21-7.0.3.jar | No source located |
| sliceanddice | 8 | 0 (0.0%) | 0 (0.0%) | 8 | 8 | sliceanddice-4.3.4-neoforge.jar | [Download/source](https://bdcraft.net/community/viewtopic.php?t=9456) — Archive checked: 7 matching PNG paths; [Create Slice & Dice](https://bdcraft.net/community/viewtopic.php?t=9456) (mod patch topic) |
| veil | 8 | 0 (0.0%) | 0 (0.0%) | 8 | 8 | sable-neoforge-1.21.1-2.0.6.jar | No source located |
| additional_lights | 7 | 0 (0.0%) | 0 (0.0%) | 7 | 7 | additional_lights-neoforge-1.21-2.1.10.jar | No source located |
| bridgingmod | 7 | 0 (0.0%) | 0 (0.0%) | 7 | 7 | BridgingMod-2.6.2+1.21.1.neoforge-release.jar | No source located |
| create_aeronautics_toolgun | 7 | 0 (0.0%) | 0 (0.0%) | 7 | 7 | create_aeronautics_toolgun-0.4.0.jar | No source located |
| createtransmission | 7 | 0 (0.0%) | 0 (0.0%) | 7 | 7 | createtransmission-1.2.2+neoforge-create6-1.21.1.jar | No source located |
| ftbteams | 7 | 0 (0.0%) | 0 (0.0%) | 7 | 7 | ftb-teams-neoforge-2101.1.11.jar | No source located |
| itemcollectors | 7 | 0 (0.0%) | 0 (0.0%) | 7 | 7 | itemcollectors-1.1.10-neoforge-mc1.21.jar | No source located |
| pylons | 7 | 0 (0.0%) | 0 (0.0%) | 7 | 7 | pylons-1.21.1-5.4.2.jar | No source located |
| ars_ocultas | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | ars_ocultas-1.21.1-2.6.2.jar | No source located |
| ars_polymorphia | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | ars_polymorphia-1.0.3.jar | No source located |
| blockui | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | blockui-1.0.212-1.21.1-snapshot.jar | No source located |
| charginggadgets | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | charginggadgets-1.14.1.jar | [Charging Gadgets](https://bdcraft.net/community/viewtopic.php?t=8913) (mod patch topic) |
| crashutilities | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | crashutilities-9.0.4.jar | [Crash Utilities](https://bdcraft.net/community/viewtopic.php?t=8916) (mod patch topic) |
| ezactions | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | ezactions-neoforge-1.21.1-2.0.3.5.jar | No source located |
| laserbridges | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | laserbridges-1.21.1-neoforge-6.2.jar | No source located |
| polyeng | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | polyeng-0.4.1.jar | No source located |
| polymorph | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | polymorph-neoforge-1.1.0+1.21.1.jar | [Polymorph](https://bdcraft.net/community/viewtopic.php?t=8831) (mod patch topic) |
| sabletrees | 6 | 0 (0.0%) | 0 (0.0%) | 6 | 6 | sabletrees-neoforge-1.21.1-0.8.2.jar | No source located |
| ae2wtlib | 5 | 5 (100.0%) | 0 (0.0%) | 0 | 5 | ae2wtlib-19.5.1.jar | [Applied Energistics 2 Wireless Terminals](https://bdcraft.net/community/viewtopic.php?t=8839) (mod patch topic) |
| createplenty | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | createplenty-1.0.3.jar | No source located |
| cyclopscore | 5 | 3 (60.0%) | 3 (60.0%) | 2 | 2 | cyclopscore-1.21.1-neoforge-1.30.0.jar | [Cyclops Core](https://bdcraft.net/community/viewtopic.php?t=9560) (mod patch topic) |
| distanthorizons | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | DistantHorizons-3.4.1-1.21.1-fabric-neoforge.jar | No source located |
| evilcraftcompat | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | evilcraft-1.21.1-neoforge-1.2.99.jar | No source located |
| forgeendertech | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | ForgeEndertech-1.21.1-12.1.6.1-NeoForge-build.1501.jar | No source located |
| ftbfiltersystem | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | ftb-filter-system-neoforge-21.1.4.jar | No source located |
| gateways | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | GatewaysToEternity-1.21.1-5.1.0.jar | No source located |
| supermartijn642corelib | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | supermartijn642corelib-1.1.26-neoforge-mc1.21.jar | No source located |
| toastcontrol | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | ToastControl-1.21.1-9.0.1.jar | [Toast Control](https://bdcraft.net/community/viewtopic.php?t=8741) (mod patch topic) |
| torchmaster | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | torchmaster-neoforge-1.21.1-21.1.13.jar | [Torchmaster](https://bdcraft.net/community/viewtopic.php?t=6297) (mod patch topic) |
| universalgrid | 5 | 2 (40.0%) | 0 (0.0%) | 3 | 5 | universalgrid-neoforge-1.21.1-0.3.2.jar | [Universal Grid](https://bdcraft.net/community/viewtopic.php?t=8712) (mod patch topic) |
| utilityvest | 5 | 0 (0.0%) | 0 (0.0%) | 5 | 5 | utilityvest-1.3.1.jar | No source located |
| ae2addonlib | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | AdvancedAE-1.6.12-1.21.1.jar | No source located |
| amendments | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | create-aeronautics-bundled-1.21.1-1.3.2.jar (+1 others) | [Amendments](https://bdcraft.net/community/viewtopic.php?t=10133) (mod patch topic) |
| enderrf | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | enderrf-1.21.1-1.1.3.jar | No source located |
| fireproofboats | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | fireproofboats-1.21.1-1.0.4.jar | No source located |
| framework | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | framework-neoforge-1.21.1-0.13.11.jar | No source located |
| idas | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | idas-1.14.0+1.21.1-neoforge.jar | No source located |
| iris | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | iris-neoforge-1.8.14-beta.1+mc1.21.1.jar | No source located |
| mekanisticrouters | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | mekanisticrouters-1.2.0.jar | No source located |
| moogs_structures | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | MoogsStructureLib-neoforge-1.21.1-3.4.2.jar | No source located |
| pocketstorage | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | pocketstorage-1.2.5+1.21.1-b3.jar | No source located |
| ponder | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | create-1.21.1-6.0.10.jar (+3 others) | No source located |
| sodium | 4 | 0 (0.0%) | 0 (0.0%) | 4 | 4 | sodium-neoforge-0.8.13+mc1.21.1.jar | No source located |
| ae2netanalyser | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | AE2NetworkAnalyzer-1.21-2.1.5-neoforge.jar | No source located |
| betteradvancements | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | BetterAdvancements-NeoForge-1.21.1-0.4.3.21.jar | [Better Advancements](https://bdcraft.net/community/viewtopic.php?t=8724) (mod patch topic) |
| cloth-config2 | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | cloth-config-15.0.140-neoforge.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/cloth-config-api-bdcraft/files/all) — Published GUI patch for 1.20/1.21 series; [Cloth Config API](https://bdcraft.net/community/viewtopic.php?t=8914) (mod patch topic) |
| createoplenty | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | CreateOPlenty-NeoForge-Create+6.0.7-3.0.jar | No source located |
| disenchanting_table | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | disenchanting_table-merged-1.21.1-5.0.2.jar | [Dis-Enchanting Table](https://bdcraft.net/community/viewtopic.php?t=9602) (mod patch topic) |
| entangled | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | entangled-1.3.21-neoforge-mc1.21.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/entangled-bdcraft/files/all) — Published 1.21 series; confirm chosen resolution/version; [Entangled](https://bdcraft.net/community/viewtopic.php?t=6744) (mod patch topic) |
| gadgetsngizmos | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | gadgets-and-gizmos-bundled-2.0-pre-release-4.jar | No source located |
| integrateddynamicscompat | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | integrateddynamics-1.21.1-neoforge-1.38.1.jar | No source located |
| jade | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | Jade-1.21.1-NeoForge-15.10.6.jar | [Jade 🔍](https://bdcraft.net/community/viewtopic.php?t=9481) (mod patch topic) |
| rangedpumps | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | rangedpumps-1.3.0.jar | [Ranged Pumps](https://bdcraft.net/community/viewtopic.php?t=8863) (mod patch topic) |
| shrink | 3 | 2 (66.7%) | 2 (66.7%) | 1 | 1 | shrink-2.0.1.47-neoforge.jar | [Shrink.](https://bdcraft.net/community/viewtopic.php?t=8771) (mod patch topic) |
| sophisticateditemactions | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | sophisticateditemactions-1.21.1-0.5.18.441.jar | No source located |
| yet_another_config_lib_v3 | 3 | 0 (0.0%) | 0 (0.0%) | 3 | 3 | yet_another_config_lib_v3-3.8.2+1.21.1-neoforge.jar | No source located |
| zerocore | 3 | 2 (66.7%) | 2 (66.7%) | 1 | 1 | ZeroCore2-1.21.1-2.4.21.jar | No source located |
| aeinfinitybooster | 2 | 2 (100.0%) | 2 (100.0%) | 0 | 0 | aeinfinitybooster-neoforge-1.21.1-1.0.0.58.jar | — |
| akashictome | 2 | 2 (100.0%) | 0 (0.0%) | 0 | 2 | AkashicTome-1.8-30.jar | [Akashic Tome](https://bdcraft.net/community/viewtopic.php?t=8574) (mod patch topic) |
| apothic_spawners | 2 | 1 (50.0%) | 1 (50.0%) | 1 | 1 | ApothicSpawners-1.21.1-1.4.0.jar | [Apothic Spawners](https://bdcraft.net/community/viewtopic.php?t=9600) (mod patch topic) |
| appleskin | 2 | 2 (100.0%) | 2 (100.0%) | 0 | 0 | appleskin-neoforge-mc1.21-3.0.9.jar | — |
| azimuth | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | azimuth-1.4.10.jar | No source located |
| create_sky_village | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | create_sky_village-0.0.38 NeoForge 1.21.1.jar | No source located |
| cucumber | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | Cucumber-1.21.1-8.0.16.jar | No source located |
| emi_ores | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | emi_ores-1.3+1.21.1+neoforge.jar | No source located |
| extremesoundmuffler | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | ExtremeSoundMuffler-3.57_NeoForge-1.21.jar | No source located |
| fusion | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | create_submarine-3.4.8.jar (+1 others) | No source located |
| jearchaeology | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | jearchaeology-1.21.1-1.2.0.jar | No source located |
| jei_mekanism_multiblocks | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | JustEnoughMekanismMultiblocks-1.21.1-7.23.jar | No source located |
| measurements | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | Measurements-neoforge-1.21.1-3.0.3.jar | [Measurements](https://bdcraft.net/community/viewtopic.php?t=8882) (mod patch topic) |
| mekanismcovers | 2 | 2 (100.0%) | 2 (100.0%) | 0 | 0 | mekanismcovers-1.3-BETA+1.21.jar | — |
| musicnotification | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | create-aeronautics-bundled-1.21.1-1.3.2.jar | No source located |
| refinedstorage_quartz_arsenal | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | refinedstorage-quartz-arsenal-neoforge-1.0.8.jar | [Download/source](https://www.curseforge.com/minecraft/texture-packs/refinedstorage-quartz-arsenal-bdcraft/files/all) — Published 1.21.1; [Refined Storage - Quartz Arsenal](https://bdcraft.net/community/viewtopic.php?t=10050) (mod patch topic) |
| renderscale | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | renderscale-2.0.0-beta.1-neoforge+1.21.1.jar | No source located |
| sodium-extra | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | sodium-extra-neoforge-0.9.5+mc1.21.1.jar | No source located |
| solcarrot | 2 | 0 (0.0%) | 0 (0.0%) | 2 | 2 | solcarrot-1.21.1-1.16.6.jar | No source located |
| trashslot | 2 | 2 (100.0%) | 2 (100.0%) | 0 | 0 | trashslot-neoforge-1.21.1-21.1.11.jar | — |
| wstweaks | 2 | 1 (50.0%) | 1 (50.0%) | 1 | 1 | WitherSkeletonTweaks-1.21.1-10.1.1.jar | No source located |
| almostunified | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | almostunified-neoforge-1.21.1-1.4.2.jar | No source located |
| apollib | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | lithostitched-1.8.1-neoforge-21.1.jar (+1 others) | No source located |
| ars_creo | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | ars_creo-1.21.1-5.4.0.jar | [Ars Creo](https://bdcraft.net/community/viewtopic.php?t=9979) (mod patch topic) |
| atmosphere | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | sliceanddice-4.3.4-neoforge.jar | No source located |
| bcc | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | better-compatability-checker-neoforge-21.1.8.jar | No source located |
| camol | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | camol-1.21.1-0.4.0.jar | No source located |
| cosmeticarmorreworked | 1 | 1 (100.0%) | 1 (100.0%) | 0 | 0 | cosmeticarmorreworked-1.21.1-v1-neoforge.jar | — |
| create_aeronautics_ftb_chunks | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | create_aeronautics_ftb_chunks-1.21.1-NeoForge-1.2.1.jar | No source located |
| createstockbridge | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | createstockbridge-1.21.1-0.2.0.jar | No source located |
| cumulus_menus | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | aether-1.21.1-1.5.10-neoforge.jar | No source located |
| endercore | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | enderio-8.2.12-beta.jar | No source located |
| fabric | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | DistantHorizons-3.4.1-1.21.1-fabric-neoforge.jar | [Fabric](https://bdcraft.net/community/viewtopic.php?t=9518) (mod patch topic) |
| flywheel | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | create-1.21.1-6.0.10.jar (+3 others) | No source located |
| gmut | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | GravitationalModulatingAdditionalUnit-1.21.1-6.4.jar | No source located |
| immersivelanterns | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | immersivelanterns-1.0.7.jar | No source located |
| invtweaks | 1 | 1 (100.0%) | 1 (100.0%) | 0 | 0 | invtweaks-1.21.1-1.3.2.jar | — |
| irisflw | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | iris-flywheel-compat-NeoForge-2.4.0.jar | No source located |
| mcjtylib | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | mcjtylib-1.21-9.0.22.jar | No source located |
| moreoverlays | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | moreoverlays-1.24.2-mc1.21.1-neoforge.jar | No source located |
| netherportalfix | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | netherportalfix-neoforge-1.21.1-21.1.1.jar | No source located |
| redstone_computer | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | redstone_computer-0.1.0.jar | No source located |
| refinedstorage_curios_integration | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | refinedstorage-curios-integration-1.0.0.jar | No source located |
| reliquified_artifacts | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | reliquified_artifacts-1.21.1-1.0.9.jar | No source located |
| sable_kardanwelle | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | create_cardan_shafts-0.1.6.jar | No source located |
| simple_weather | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | simple_weather-1.0.13-hotfix.jar | No source located |
| tesseract_api | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | tesseract-api-neoforge-1.12.19-1.21.1.jar | No source located |
| tiab | 1 | 1 (100.0%) | 1 (100.0%) | 0 | 0 | tiab-neoforge-6.5.4.jar | — |
| trophymanager | 1 | 0 (0.0%) | 0 (0.0%) | 1 | 1 | trophymanager-1.21.1-3.0.0.jar | No source located |
| zeta | 1 | 1 (100.0%) | 1 (100.0%) | 0 | 0 | Quark-4.1-490.jar (+1 others) | — |

## Validation and planned integration

- Download missing candidates individually at native 128x and 64x (and 32x if a separate profile is later wanted). Compare their actual ZIP asset paths against this inventory to measure net coverage and check mod version compatibility.
- Check matching names for correct pixel dimensions, texture animation metadata, GUI atlas and model compatibility; preserve necessary non-PNG assets and metadata. A PNG match alone does not guarantee compatible or redrawn artwork. File size and CRC matching is a useful indicator of byte-identical textures, not visual quality.
- Preserve existing BOP, Quark, and Create GUI compatibility pack precedence; place new standalone mod patches above ATM10 but below targeted fixes as appropriate. Do not overwrite working GUI or compatibility assets blindly.
- For WIP and legacy patches, verify specific files and licenses before integration. No repository, client files or deployment kit were modified in this audit.
- Source index: [BDcraft mod patch list](https://bdcraft.net/community/). Search links in the tables reference actual indexed topic IDs (cached 16 December 2026) and published CurseForge pages; only archives explicitly marked checked were compared to actual PNG paths.
