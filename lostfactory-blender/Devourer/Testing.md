# Lost Factory 1.1.0 verification

Linux · VCMI 1.8 developer revision [4255aa3](https://github.com/vcmi/vcmi/tree/4255aa3) · HotA 1.8.005 · Factory 1.1.6

[Build record](Records/Combined/Build.json) · [File hashes](Records/Combined/Playable.sha256) · [Native results](Records/Combined/Native-results.json) · [Paired clients](Records/Combined/Two-clients.txt)

## What was installed

The launcher imported one ZIP with one `lostfactory/mod.json`. Its 152 installed files matched the archive. A fresh, isolated profile had the owner's checksummed five-file Heroes III Complete data with its original case, HotA, Factory and the unified mod. The independent VCMI Extras package was absent. The optional Factory bonus icons were off. All test maps, forced rolls, saves and game data stayed in private profiles outside this repository. No VCMI source or installed engine script was changed.

The checks below distinguish direct interaction, native inspection and historical material. `Records/Combined/Build.json` lists what was compared with the final files. Hero and simultaneous-capture battles used the final reimport. The paired clients, action recordings and surrender trials used identical playable content before the last poster replacement. Town, hire, map and puzzle checks used earlier combined installs. Their relevant resources and sections of the town patch were checked against the shipped version. The final native registry run also loaded the shipped files.

## Launcher and game

* **Gallery.** With the [local repository index](../Launcher/README.md), all 16 images opened normally. Each displayed image was matched to its expected source by sampled RGB. The title posters precede the clean tier VII renders. The ordinary direct import loads the mod even if the launcher has no screenshot index.
* **Town.** The Manufactory and upgrade recruited Gliders and Sapper Gliders. The Gantry and its upgrade recruited Devourers and Copperjaws. Opposing Hotseat towns chose opposite tier VII lines and the other base was blocked in each town. The arrow is explanatory. The construction cards are the click targets. A pre-existing external 7B object could be visited, cleared, flagged and recruited from. F8/F9 saves reloaded. The ordinary save used for the final retreat test also reloaded with the current gameplay.
* **Puzzle.** The private map had 48 real obelisks. [All 48 panel digests](Records/Combined/Obelisks.json) matched the 592 × 544 reference masks, with no changed pixels outside the revealed area and zero cover at the end. The 50 connected art regions share 48 engine reveal IDs. Six Factory images are overlaid at IDs 32, 40, 41, 42, 44 and 47. The remaining Factory puzzle data stays in Factory. The editable art and generator are in `Tools/puzzle`.
* **Heroes and mine.** In [the final Frederick versus Todd battle](Records/Combined/Frederick-Todd.txt), Todd's Glider and Sapper Glider showed their bonuses. Frederick's four Sapper Gliders landed at cell 28 and drilled. The enemy Gliders landed at 29. The delayed Land Mine dealt 100 damage and killed all four. The same fight also used Copperjaw and Devourer. After Copperjaw fell in ordinary melee, Devourer swallowed 30 surviving Monks. Their front creature showed 24 HP before and after. This was a normal chance roll.
* **Two different captives.** In [another final Hotseat battle](Records/Combined/Simultaneous.txt) an ordinary 20% roll swallowed 33 Fire Elementals. A 30% roll swallowed six Zombies before the Fire Elementals returned. The two-hex Centaurs had an ordinary damage preview. A Glider entered the vacated cell 83. The Elementals returned on a neighboring cell with 29 front HP. Copperjaw walked from cell 14 to 9 carrying the Zombies. They returned at cell 10 with the same 7 front HP. The figures are the remaining stacks after previous failed attacks, which dealt ordinary damage.
* **Two clients.** Two independently launched Linux clients used separate displays, profiles and a loopback-only network. [Both logs](Records/Combined/Two-clients.json) agreed on 100 console messages and the order of 375 selected packet names for 72 server commands. This comparison concerns packet types. The two clients were also checked visually. Fire Elementals disappeared on both screens and returned next to Copperjaw after it moved five hexes, 42 remaining with 5 front HP. After further ordinary attacks Devourer swallowed the same stack and walked four rows. Both clients showed 33 remaining with 23 front HP before and after that second hold. The second reduction was visible on the panel. The first release had 6/6 effective Attack/Defense and the second had 4/3. Neither original cell retained a duplicate.
* **Wounds and timing.** A separate combined launcher probe used nine wounded Monks with 15/30 HP, 11/12 shots and Bless. The native checks below inspect the underlying ID, side and resources. The English and Russian ability panels were opened inside VCMI. Both use the title with the actual percentage followed by the name and the two-turn description. The penalty is left for players to discover on the returned stack.
* **Battle end.** A captive stack of 37 surviving Monks and 22 free Centaurs returned with Valeska on rehire after surrender. Reloading the quicksave and having the other hero flee instead also left those 37 Monks and 22 Centaurs intact. Two Monks had been killed by an earlier ordinary attack. The surrender quote was 770 gold. See the pricing issue below.

## Animation and art

The final [turn transcript](Records/Combined/Action-GIFs.txt) and [playback report](Records/Combined/Playback.txt) cover both native 800 × 600 GIFs. Devourer defends in place and the two “Next round begins” cues remain readable for 1.69 and 1.75 seconds. Copperjaw moves with the captive, pauses and releases it on the next normal activation. Both machines are allowed to walk. The clips use the in-game command area and no caption overlays. The paired palette was checked against both source recordings, including the orange and red Fire Elemental pixels. GIF quantization still limits the number of colors. Total duration is 11.41 and 22.48 seconds respectively.

The title images use two dedicated Cycles shots at 2560 × 2560 and 100 maximum samples. Reopening the separate pose copies in Blender verified frame 173, the Reveal camera, packed textures and render settings. Both camera checks reported zero flagged contacts and four feet on the ground. [Media checks](Records/Combined/Gallery.txt) include the original master and raw camera hash comparison. The studio images show the models. Only the game captures and native checks document gameplay.

Both the indexed rebuild and the independent source-plate, sound and building rebuild reproduced every file of the install. [The client decoder](Records/Combined/Decode.txt) matched all 736 tier VII DEF frames and 17 PNGs in the art test. The original Glider assets and README section were compared byte for byte with the parent tree. GitHub's GFM renderer accepted the two expandable sections, 18 linked assets and eight 49% pairs. Both GIFs decoded completely with looping and positive frame durations.

## Native checks on the final installation

The [28 runs](Records/Combined/Runs.txt) passed 321 assertion groups. The separate test executable uses the pinned VCMI libraries and real Lua battle processors. These checks do not require a modified client.

* The effective Factory record retained both Glider hires, the Gantry IDs, costs, prerequisites, mask references, anchors and layer priorities. The construction test examined 188 combinations, including orphan upgrades. VCMI expands a building's requirements on first encounter. The repeat of the opposing upgrade in `noneOf` makes the next encounter check presence, including that editor edge case.
* The roster sweep covered 185 creature types per machine per side. Each run captured 116 one-hex types, including 26 nonliving types, and rejected 69 wide types. Temporary, clone, summoned, protected and other non-army cases have separate controls. There is no living-only condition.
* The 36 walking checks cover both machines, both sides, Monks, Zombies and Fire Elementals, with normal return, blocked return and holder death. Other cases cover the last enemy, a full field and retry, alternative cells, two simultaneous holders, waiting, morale or repeated strikes, global and splash effects, resurrection, repair, immunity to Land Mine, Fireball and Quicksand controls, spent shots and casts, timed bonuses, the two-stage base-stat penalty and hero bonuses. These inspect the original ID, side, slot, wounds, ghost state, queue and targeting checks directly. Ordinary durations advance while inside.
* The checker forces 0% and 100% in throwaway copies only. Normal runs matched the combat RNG on all 750 seeds per machine, with 144 and 237 successful bites. Those are reproducibility checks. The four-round comparisons in [Combat.md](Combat.md) are earlier studies. The final balance has no claim of competitive playtesting.

## Limits

* [VCMI surrender pricing](https://github.com/vcmi/vcmi/blob/4255aa3/lib/battle/CBattleInfoCallback.cpp#L2071) omits the hidden stack, even though the creatures survive. A player can surrender too cheaply. This remains an engine-level limitation.
* VCMI can print “The Devourers casts Devour” or “Release valve” and can display spent charges for the automatic animations. There is no separate player cast. Head-on capture and release can use the same directed cast group.
* Normal death frees the captive. Another mod deleting a live holder without a death event has no guaranteed Lua callback. Mid-combat reconnect, manual deletion by an unrelated script and migration of saves made with other mod lists are unverified. An externally authored town can already contain both tier VII lines. The lock governs normal construction.
* Testing was on Linux. The network test was local to the cloud host. No Internet lobby, macOS or Windows client, hardware speaker output or public mod repository was tested. The five-file retail fixture lacks some music and videos. The stock control logged the same missing resources.
* The old private 0.16.2 material under `Records/Original-0.16.2` and `Records/Tests` documents earlier behavior. It is kept for provenance.

## Repeat the native run

Use a matching Ninja-built Linux engine with its original scripts and an isolated profile. Supply a new output directory. The helper reuses the compiler and linker flags from the existing build. Run these commands from `lostfactory-blender/Devourer` with `BUILD`, `DATA` and `HOTA` set to the Ninja build, case-preserved Data directory and HotA mod directory respectively.

```sh
python3 -B Tools/tests/native/compile.py "$BUILD" /tmp/lf-check
python3 -B Tools/tests/native/suite.py "$BUILD/bin" /tmp/lf-check "$DATA" "$HOTA" ../../lostfactory /tmp/lf-run --groups carry forced concurrent roster continuity durations mass landing traits registry art normal venom
python3 -B Tools/tests/pixels.py ../../lostfactory/Content/Sprites/devourer /tmp/lf-run/Decoded
```
