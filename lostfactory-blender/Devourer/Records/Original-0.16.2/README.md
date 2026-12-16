# Devourer & Copperjaw

**RusMermaid · Factory tier 7B · VCMI 1.8 · Private fan build 0.16.2**

The Gantry assembles a low, four-legged machine with a hinged bite and a suspended lantern. Its pressure chamber is filled with yellow-green gel on the Devourer. Copperjaw drives the same mechanism with a working steam plant.

**Russian names**

Удильщик-пожиратель → Удильщик-медночелюст. The [Russian guide](Russian.md) covers both recruitment paths.

## Play

1. Use a VCMI 1.8 installation with your existing Heroes III data. The checked Linux revision is **4255aa3**. Earlier Lua interfaces differ.
2. Enable **Horn of the Abyss** and its **Factory** module. The tested port was 1.8.005 with Factory 1.1.6. The mod declares only `hota.factory` as a hard dependency. The optional HotA creature balance and Factory bonus-icon modules are supported in the loading order.
3. In the normal launcher, choose **Game → Import files** and select **Devourer.zip**. Leave the ZIP intact. The large creator archive is for editing and can stay outside the game.
4. Under **Mods**, check that the active preset shows Devourer enabled. Choose **Game → Play**. Start a Factory map, open the Gantry or Upgraded Gantry, or use **Multiplayer → Hotseat → Battle Mode** to try a bite.
5. To restore the original branch, disable Devourer in the launcher and start a fresh game. Keep the original mod set when continuing a save. In the Linux check VCMI temporarily disabled Devourer to load a game saved without it. Loading the separate Devourer game restored the new machines.

No test map, sample army, helper mod, retail data or executable is needed from this kit. Keep any other replacement for the same Factory branch or primary melee action disabled unless its interaction has been tested.

## In battle

| | Devourer | Copperjaw |
|---|---:|---:|
| Devour chance on a primary melee attack | **20%** | **30%** |
| Speed | **7** | **8** |
| Recruit cost | 2,100 gold + 1 crystal | 3,500 gold + 2 crystals |
| Attack / Defense | 18 / 19 | 21 / 22 |
| Health | 200 | 275 |
| Damage | 30–40 | 35–45 |
| AI value / fight value | 3,810 / 2,900 | 6,320 / 3,950 |

Both are grounded, two-hex Mechanical stacks with growth 1 and mine immunity. Attack, Defense, HP, damage and AI valuation remain provisional.

**Devour** rolls once for a deliberate primary attack against a living, eligible one-hex enemy. A miss resolves the normal attack. Success takes the entire stack out of play instead of inflicting a hit. While holding one enemy, the machine can bite in place and retaliate but cannot move or take another captive.

The same stack returns at the start of the holder's second normal turn or immediately if the holder dies. Its own Attack and Defense are reduced by 50% for the battle, then by a total of 75% after a second capture. The hero's contribution stays intact. HP, count, army slot and spent ammunition stay with the original stack. Normal timed effects keep aging. If the original relative position is occupied, the server draws among the nearest equally legal cells.

**One cost caveat.** VCMI excludes an absent captive from the current surrender quote. The surviving stack still came back with its hero after surrender in the test. See [Testing](Testing.md) before playing competitive scenarios.

## What changes on a map

The overlay keeps the existing creature keys `hota.factory:hotaDreadnought` and `hota.factory:hotaJuggernaut`. Maps that refer to those creature slots resolve to Devourer and Copperjaw while enabled. The existing `hota.factory:factoryLevel7-2` dwelling supplies the base form. The same town building slots recruit the pair. The existing origin, terrain eligibility, visit tile, flags and placement come from Factory. Map text written by a scenario author can still use the old names.

**Each town can build one of the two tier-seven lines.** The brass arrow between the cards in the Hall marks the choice. The first construction blocks the other branch locally. The original prerequisites, prices and upgrade of the chosen line remain. A second town can make a different choice. Both buildings survive if a scenario author has already placed both. The rule applies to player construction. It does not dismantle existing buildings or prevent external recruitment.

Couatl and Crimson Couatl keep their 7A slots. The Skeleton Transformer now gives ordinary Skeletons for either. The existing Flying and Mechanical graphics supplied with RusMermaid’s Glider project are inside **Devourer.zip** for the Couatls, Automatons and the two new machines. No separate icon pack is required for them. The standard King entry remains text-only when its graphic is absent from the active game. See [credits](References.md).

### The Factory puzzle

Press **P** as a Factory player to see Copperjaw behind the child in red. The lantern crane, the jaws and the rear mechanism are three interlocking pieces. The cut passes under the truss and around the hinge. The Glider and every pixel outside the central cut are unchanged.

The drawing has **50 pieces**. The game has **48 reveals**. The two extra seams are on Copperjaw. Its jaws clear at step 43, the crane at 45 and the back at 48. At 33 the upper and lower parts of the building behind the crane disappear together. At 42 the two adjoining shopfront sections clear together. The other factions keep their original puzzles.

## Find the artwork and source

| Item | Use |
|---|---|
| **Masters** | Open the four editable rigs and the individual emblem scene in Blender 4.3.2. Images used by the units are packed. No plug-in or trust prompt is required. |
| **Mod/devourer** | Inspect the exact install tree, Lua, configuration, translations, sprites and gameplay sound. |
| **Sheets** | Compare both forms frame by frame. See Group-index.csv for each group’s position, size and use in the game. |
| **Indexed** | Edit each DEF in a pixel editor, one indexed PNG per cel with palette and group index. |
| **Plates** | Regrade both units, the map art, the workshop, portraits and badges from pre-indexed layers. |
| **Film-sound** | Audition the supplementary action accents and stereo presentation masters. |
| **Records** | Find frame mappings, rig checks, measurements and sound timings. |
| **Tools** | Rebuild from the shipped layers, render an edited pose, construct the offline viewer or run the independent verification tools. |
| **Files.sha256** | Run `python -B audit.py` at the kit root to check the extracted files. |

The separate **Devourer-Pictures.zip** holds 28 PNGs and ten GIFs for a quick look, including both town escalators, both walking and biting cycles, the puzzle, the portraits and the sheets of game frames. Unzip it to view the pictures in any image viewer.

Four separate HTML files in the private collection work offline. Download each one before opening it in a browser that allows local HTML and JavaScript.

| Viewer | Contents |
|---|---|
| **Devourer-Start.html** | The game's actual sprites at native and integer sizes in either orientation, with the original sounds |
| **Devourer-Studio.html** | Paired turntables, a scrub control for the walk and bite, enlarged material details, the working escalator and sound mixes |
| **Copperjaw-Puzzle.html** | Inspect the revised seam, lift any of the 50 shapes individually or step through the 48 native reveals |
| **Devourer-Tests.html** | Launcher and battle captures, an interactive comparison of the 48 obelisk visits, selected commands and formation results |

**Copperjaw-Puzzle-Layers.zip** contains a layered OpenRaster drawing and 50 individual transparent pieces. Use **Hotseat-0.16.2.zip** for the original, full-screen battle sequence and the command log from the newest build.

[Workshop and rebuild guide](Workshop.md) · [Rules and tuning](Combat.md) · [Test record and limitations](Testing.md) · [Sources and credits](References.md) · [Русский текст](Russian.md)
