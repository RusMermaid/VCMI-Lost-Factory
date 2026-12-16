# Sources, credits and use

**Devourer and Copperjaw** · RusMermaid · private Factory 7B fan project

The pair, the two stages of the workshop, the moving carriers and the revised emblems were built for this project from the owner's brief. The owner specified the distinctive jaw, lantern, four-way shell treatment, one-sided gel chamber, upgraded steam mechanism, stepped transport, gameplay and successive art corrections. The procedural modeling, animation, sprite conversion, original sound synthesis, Lua and tests were developed with OpenAI Codex. The project has no affiliation with or endorsement from HotA Crew, VCMI, Ubisoft or the original game team.

## How the references were used

| Reference | Scope |
|---|---|
| Owner's image(20261215-095449).png · 155,576 bytes | Early Factory reference. The open jaws, squat walking silhouette and suspended light informed proportions. Neither the identity nor the artist of the original machine is established. |
| Owner's image(20261215-095451).png · 2,446,324 bytes | Full early and released comparison. The far-right machine informed the outline. The early worm informed the wet yellow-green gel and highlights. |
| Owner's later Wasteland close-up and annotated overhead image | Silhouette at play size, placement of blackened metal and crossed copper and gold panels. The overlay colours indicated material families. |
| RusMermaid-VCMI.md and RusMermaid-VCMI-Sources.zip | Owner's Glider production guide and development kit. Used for working methods, palette comparison, format checks and a starting point for the independent native checker. No Glider mod, assets or installation is required. |
| [HotA documentation](https://h3hota.com/en/documentation#factory) and [released Factory gallery](https://heroes3towns.com/?page=arts&town=factory&ver=2) | Factory, HotA Crew. Checked the scale, steam, mechanical joints, feet and material response of Automaton, Sentinel Automaton, Dreadnought and Juggernaut. The gallery credits the x2 Dreadnought model animation to Дима Гравченко. Steel Golem from Heroes III was the cool-steel comparison. |
| [Farriery](https://vcmi.eu/Mod%20Repository/Town/Farriery/) | The VCMI entry credits the Polish modders team and Zeryss. Mechanical Dragon and Hydraulic Dragon provided a small comparison for hydraulic joints and silhouette. |
| [Factory first concept](https://heroes3towns.com/?page=arts&town=factory&ver=1) and [smithy studies](https://heroes3towns.com/towns/factory/1/img_1.jpg) | The gallery credits Лентяй. The upper-left smithy study suggested an open works with a hot process visible under the roof. It is identified as a smithy. |
| [Don_ko's Forge gallery](https://heroes3towns.com/?page=arts&town=forge&ver=2), [tier-seven study](https://heroes3towns.com/towns/forge/2/concept_047.jpg), [pressure chamber](https://heroes3towns.com/towns/forge/2/concept_012.png) and [town view](https://heroes3towns.com/towns/forge/2/town_03.png) | Don_ko (Лентяй). The tier-seven attribution belongs to Forge. The comparison informed the roof rhythm, the emphasis on pressure and the use of an overhang. |
| [GDS Prague 2025](https://2025.gdsprague.cz/index.php?action=speakers), [HotA talk at 23m15s](https://www.youtube.com/watch?v=8DJbSpONFPg&t=1395s) and [Russian video](https://www.youtube.com/watch?v=T_d84ovmaRs) and [HotA Crew’s announcement](https://t.me/s/h3hota?before=65) | The team describes both videos as adaptations of the Factory art talk. The listings credit Tarren and identify the presentation on 6 December 2025. I could verify the announcement and talk metadata. The section on buildings was unavailable for playback. |
| [Heroes Community](https://heroescommunity.com/viewthread.php3?TID=39830&pagenumber=535) and HeroesWorld | I checked the searchable thread excerpts and the HeroesWorld post by Docent Picolan. Direct access to the Heroes Community pages failed. The excerpts, available team posts and mirrors do not establish a discarded Factory 7B design. |

**Why the new dwelling is original.** The archive supplied useful architectural cues, with no verified drawing of a lost Factory Gantry. The new assembly bay shows the crew feeding finished lanterns into the workshop. The stepped carriers bring the light through a roofed intake, hand it off and send the next carrier up. The repeating bays sit overhead to keep the route legible. The upgrade gains a working flywheel, a pair of tall stacks, stronger supports and gilded trim. The layout and palette were fitted to the actual Factory neighbourhood. No archive picture was sampled into the roof, walls, mechanisms or any game frame.

## What is bundled

* The four standard Factory ability images come from [VCMI Extras 1.8](https://github.com/vcmi-mods/vcmi-extras/tree/1.8) in the Bonus Icons module, under `Content/data/zvs/Lib1.res`. They work with Extras disabled. The retained Glider resources are unchanged. The earlier pair of icons in Records/Original-0.16.2 belongs to the previous Devourer project. The mine shield and two Devour icons were designed for these machines.

| Installed image | Original filename | Upstream Git blob |
|---|---|---|
| Flying | e_fly.png | 0a0704073cb8f3af9310010e5bf42aac69c90fc9 |
| Mechanical | mechanical.png | 32d6ee10569da0db008b1de4c23e1b858075b860 |
| King1 | e_king1.png | 1be762496d634e69ab57a2a368b472fd34e38d95 |
| King3 | e_king3.png | 4269e1b06a47813c8f7295ba23782f4b99454d5c |

The gallery incorporates the owner's existing Glider card and title treatments, the project's two independent Cycles attacking poses, and a VCMI recruitment screenshot. The two looping animations use uncaptioned captures from the combined game. The Heroes III and Factory identifiers and artwork belong to their respective rightsholders.

* The five .blend files contain the editable meshes, packed textures where used, material networks, lighting and controls. The original production tools are in **Tools**. The texture fields in **Tools/textures** are generated from noise, relief, oxidation and wear functions. No stock model or photograph was traced into a texture.
* The finished sprites use isolated metallic colour ranges measured for private matching. These numerical swatches are separate from the creature geometry and shading. Only the source comparisons can establish an exact in-game palette match. Light reflected in a render remains continuous in colour.
* **Tools/sprites/foley.py** generates the creature sounds using oscillating metal modes, air pressure, impacts and viscous movement. **Tools/works/bells.py** makes the workshop soundtrack. The extra movie sounds remain outside the mod. No game audio, sample pack, archival recording or music track is bundled.
* The editable DEF exports, procedural Wasteland backdrop, compact plates, render measurements and frame records are from this production. The private gallery includes rendered campaign art and game-window screenshots. Retail archives, comparison-only reference images, maps, profiles and dependency files are excluded. Forced rolls exist only in the test harness.
* Use these materials for the owner's private project. Retain original notices. The GPL-2.0-or-later code in the Lua and native test sources is identified by SPDX headers. The GNU GPL v2 text accompanies the checker in **Tools/tests/native/COPYING**. No broader distribution permission is asserted for third-party material.

## Build references

The supported test point was [VCMI 4255aa318020bb0776a98705ab006f70588fd723](https://github.com/vcmi/vcmi/tree/4255aa318020bb0776a98705ab006f70588fd723). The private Linux build used the existing Heroes III Complete data and VCMI's separate HotA port 1.8.005, Factory 1.1.6. HotA assets are credited to HotA Crew. The port credits the VCMI Team, edeksumo, avatar, Loki Laufeyjarson, Ben and Karyoplasma, and the Factory module credits the port to Ben.

* [Lua UnitState](https://github.com/vcmi/vcmi/blob/4255aa3/docs/modders/Lua_Reference/UnitState.md) and [BattleServer](https://github.com/vcmi/vcmi/blob/4255aa3/docs/modders/Lua_Reference/BattleServer.md)
* [Original unit update and removal paths](https://github.com/vcmi/vcmi/blob/4255aa3/lib/battle/BattleInfo.cpp#L699-L801) and [target filtering](https://github.com/vcmi/vcmi/blob/4255aa3/lib/battle/CUnitState.cpp#L488-L505)
* [Melee command](https://github.com/vcmi/vcmi/blob/4255aa3/scripts/battleAction/meleeAttack.lua) and [surrender pricing](https://github.com/vcmi/vcmi/blob/4255aa3/lib/battle/CBattleInfoCallback.cpp#L2071)
* [VCMI animation format](https://vcmi.eu/modders/Animation_Format/) and [creature format](https://vcmi.eu/modders/Entities_Format/Creature_Format/)

The Lua overlay uses VCMI's extension mechanism. The private native checker links the existing build in a separate process. The mod contains no native executable and changes no engine source or bundled file.

### Factory puzzle

The owner supplied the complete 592 × 544 Factory puzzle illustration. Credit for the original scene belongs to its creators on the HotA project. The individual illustrator was not established. The private Factory 1.1.6 installation provided the piece registration, palette and shape checks. No complete original puzzle or working game data is distributed in the editing kit.

The new centre is based on frame 079 of the left-facing Copperjaw Blender turntable. OpenAI image generation assisted the ink drawing and the background restoration under the old figure. The work files retain the figure and a small street detail separately. The exporter fits the drawing behind the foreground people, adds ink edges and a contact shadow and computes the game masks. The owner's pink guide defines the curve from the lower crane truss to the hinge. The ink stays warm black. The paired background sections retain their original colours. This private adaptation carries no HotA endorsement or permission for public distribution.
