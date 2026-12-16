# Verification and limits

**Private Linux test record** · VCMI 1.8.0, revision [4255aa3](https://github.com/vcmi/vcmi/tree/4255aa3) · HotA port 1.8.005 · Factory 1.1.6

## What to trust

Version **0.16.2** uses 200 and 275 HP and speeds 7 and 8. The English and Russian creatures use the same gameplay records. The older battles in the test viewer used previous stats or visuals. Their command logs document specific mechanics. Use [Combat.md](Combat.md) for the current balance comparisons.

| Source | What was exercised |
|---|---|
| The ordinary launcher and game client | Import, menu choices, building and recruitment windows, the 800 × 600 battle screen, real inputs, both sides, sounds and the turn log. Selected screen captures are in the owner's separate test viewer. |
| A standalone checker linked against the same VCMI build | Legal player commands, the server spell and battle processors, the effect of the Lua patch on real stack objects, runtime content registration and the native client decoder. These tests can inspect an ID or a spent cast that a game window cannot show. |
| The editable Blender scenes and studio films | Rig clearance, moving mechanisms, lights, sound design and artwork. A studio clip cannot establish which frames a client plays. |

The test profiles share the owner's verified five-file Heroes III Complete fixture read-only. Paths retain their case under Data. HotA and Factory are separate. A fresh profile kept its own saves, maps, settings, imports and logs. The retail fixture, maps and all captured client media are excluded from both archives. No VCMI source or installed script was changed.

The installable package always uses **20%** for Devourer and **30%** for Copperjaw. Tests marked **100%** or **0%** used independent diagnostic copies. In the native suite only the two percentage values change for those cases. Some Hotseat tests also logged state from an observer. A separate Monk example used custom stats to check the hero contribution. None of those overrides, maps or logging scripts are part of the installed mod.

## Final check on 0.16.2

The Linux launcher imported the 87-file package into a clean profile. The SHA-256 of the installer is **2b3cf25a8b7668f41412eee96def68f1359b2df8376da5c42e176a47fc232de0**. All paths and bytes matched the installed tree. The source plates, sound tools and art compiler then produced the same ZIP and the same Devourer-Start viewer. Reassembling the indexed cels also matched every installed file. A separate export reproduced the six puzzle PNGs, full picture, OpenRaster archive and interactive board byte for byte. Splitting and repacking Devourer-Studio with its receipt reproduced the original HTML byte for byte.

The two Gantries and the Couatl line were inspected in the town and recruitment screens. In a fresh Hotseat Battle Mode game, a wounded, blessed stack of four Monks had spent one shot. The Copperjaw's normal 30% roll succeeded twice in succession. The Monks disappeared from the battle and the queue each time. The last enemy was still alive. The machine could wait and defend. The client showed Speed 8 (0) while holding. On each return the front Monk had 27 HP, giving 117 HP overall. The stack still had 11 shots. Bless had two turns left at the outset and expired in captivity. With a +1 Attack hero, the displayed 13/8 became 7/4 and then 4/2. The later ordinary attacks concluded the battle.

**Records/Tests/Copperjaw-Hotseat.txt** preserves actual commands, server messages observed by the client and the console text. The shipping client does not display the stack ID. Identity was tested separately with the server checker. The owner's **Hotseat-0.16.2.zip** holds the complete sequence of 50 stills and the same log. **Hotseat-0.16.2.png** shows three unit cards, the waiting turn and both debuffs. All 1,403,610 game pixels in that comparison match their native sources.

**Records/Tests/Native-results.json** covers 125 groups in 15 runs against the new installation, including stock controls and independent forced-roll copies. The two normal rates produced 144 captures in 750 Devourer attacks and 237 in 750 Copperjaw attacks. Each result agreed with the VCMI randomizer on its own seed. The same run covered traits, dwelling registration, the client art decoder, same-ID releases, concurrent holders, duration changes, mass effects and the last enemy. **Calibration.json** is the wider 292-group development sweep, including formation tests. These overlap, so avoid adding the counts. The longer balance trials, earlier diagnostics and two-client sessions below were separate runs. Their screenshots can predate the newest art.

**Records/Tests/Evidence-QA.json** covers the offline test viewer in English and Russian. **Puzzle-Viewer.json** covers the 50 individual selections and all 49 states including the covered picture. **Studio-QA.json** covers the 606-image studio preview. The smaller preview samples the rotation and the pump, and includes the full sequences of poses for walking, biting and operating the town escalators.

## The two tier-seven choices

In Hotseat, Mount Copper built the Gantry and Arcadia built the Serpentarium on day one. The arrows were tested in each town at x 574, 594 and 613 on the 800 × 600 hall screen. The gap did not open a purchase window. Each neighbouring card still did. On day two the unused line was blocked despite sufficient resources and an unused building action. Each chosen line upgraded. The recruit windows offered both the basic and upgraded forms of the chosen line. Day three still blocked the opposite building in both towns.

The native checker asked the same construction predicate 188 times in the original setup and 188 times with the overlay. It checked all sixteen combinations of the two base and upgrade slots for two owners. It also checked a change of owner, a missing prerequisite, a prebuilt upgrade with its base absent and two towns of the same player choosing opposite branches. A prebuilt pair stays in place. The per-town rule has no effect on field dwellings.

The Skeleton Transformer test used five accepted conversions in Necropolis with the same starting slots in both runs. In the stock port the first four became Bone Dragons. With Devourer, Couatl and Crimson Couatl became Skeletons while Red Dragons and Hydras still became Bone Dragons. Pikemen became Skeletons in both. The last two army slots were untouched. These changes remove exactly the two Couatl conversion exceptions.

A seven-stack garrison checked the ability icons. The only installed user mods were HotA and Devourer. A pixel comparison of the unobscured image area found all ten expected placements. Flying appeared on the two Couatls. Mechanical appeared on both Automatons and the new machines. The two bite icons and the shared mine protection icon appeared on their intended cards. The Mechanic control had none of those icons. The existing King and Expert King entries are text-only without their additional art. No VCMI Extras package is bundled or required.

## Launcher, maps and towns

The stock comparison disables the overlay and uses the same Factory locations. The enabled path uses **Game → Import files → Devourer.zip**, then **Mods → Devourer** and the normal **Play** button. Battle controls use **New Game → Multiplayer → Hotseat → Battle Mode**. Scenarios needing an adventure map, including surrender and retreat, use a separate Hotseat map. Battle Mode itself can forbid escape.

| Item | Result checked |
|---|---|
| Creature identity | Stock Dreadnought and Juggernaut references resolve to the new pair when enabled. The eight Factory roster rows remain in order. Couatl and Crimson Couatl retain their original slots and recruit windows. |
| Gantry | Original base anchor (427, 181) and layer 2. Original 10,000 gold, 20 ore and 20 crystal. The direct prerequisite is the Watchtower. It requires the Manufactory, whose prerequisites include the Blacksmith. |
| Upgraded Gantry | Original upgrade anchor (427, 162) and layer 2. Original 15,000 gold, 10 ore and 20 crystal. Original Gantry and Marketplace linkage. |
| Adventure object | In this build the object registers as type 17, subtype 89 under **hota.factory:factoryLevel7-2**. It retains one default template, priority 0, entry offset (0, 0, 0), twelve terrain entries and the stock mask **VVV / VVV / VBA**. The catalog icon keeps the original flag slot. |
| Other tier seven | The Serpentarium object remains **hota.factory:factoryLevel7**, type 17, subtype 88 on this installation. New maps should keep the symbolic identifiers. |

**New scenarios and saved games behave differently.** Starting a new game with the mod enabled uses Devourer and Copperjaw even on a map authored with the original Factory identifiers. An existing Hotseat save carries its original mod list. In the test, a stock game was saved after upgrading the Gantry on day three. Opening that save with Devourer enabled brought up the mod-matching dialog. Accepting it restored the stock Dreadnought dwelling, its Red flag, and the Juggernaut garrison. Loading the separately saved Devourer game then restored the upgraded workshop, the Copperjaw garrison and the Red-owned Devourer dwelling. Both save checksums and the enabled launcher preset were unchanged after exit. Start a new game to use the replacements on an older map. Keep the same mod set and versions for a game in progress.

A Hill Fort also upgraded a hero’s second slot of eight Devourers for 11,200 gold and eight crystals. The stack of 24 Copperjaws beside it kept its own count and slot. In the same test, Red hired one Devourer at the guarded outpost. Blue took that dwelling on day three without receiving another recruit. On the first day of the second week Red had one new Copperjaw and Blue had two. Blue could buy those two in town and the one new Devourer at the outpost. These numbers are from this town setup with growth 1 and the extra dwelling bonus.

On a separate Hotseat map, one hero visited both neutral dwellings, defeated their separate guards and hired one Couatl and one Devourer. Each building then showed the Red flag and an empty recruitment pool. A Copperjaw against a Couatl guard kept the normal damage preview even in the 100% test. The two-hex defender was ineligible.

The stock-only control and the enabled launch both logged an unavailable animation frame 0:2 on the load list. The five-file fixture also lacks some menu, turn and battle music. Neither issue blocked this check. Creature sound effects were measured separately.

The numeric indices are observations of this mod set. The overlay patches existing symbolic keys and resources. It does not register a second object. Unchanged registration and eligibility were checked in the engine. The matching standalone map editor opened the same stock-linked map in isolated profiles. We inspected both Gantries, the object type and subtype, masks, palette previews and the adjacent Serpentarium. The map was closed without saving. A separate test used a private two-zone Factory random-map template. The sixteen paired seeds 41–56 matched on 87 Gantries and 105 Serpentariums. The [map comparison](Records/Tests/mapPairs.json) records each seed and the object, terrain and header checks. No other random-map template or campaign migration was tested.

## The Factory puzzle

The board uses the 48 original positions and reveal indices. The picture has 50 pieces, including three separate parts of Copperjaw. Two nearby background pairs each share one game step. The [1.8 schema](https://github.com/vcmi/vcmi/blob/4255aa3/config/schemas/faction.json#L311-L325) fixes the minimum and maximum at 48. The [loader](https://github.com/vcmi/vcmi/blob/4255aa3/lib/entities/faction/CTownHandler.cpp#L728-L752) asserts that count. The [puzzle window](https://github.com/vcmi/vcmi/blob/4255aa3/client/windows/CPuzzleWindow.cpp#L55-L70) scales the visit fraction by 48. A mod using steps 49 and 50 would risk permanent cover over the Grail. The two-obelisk map shows the complete painting on P, 160,190 painted pixels after one visit, and the same monochrome map and Grail marker after two.

On a separate map three heroes visited 16 real obelisks each. For each of the 48 visits, the checker compared every pixel still covered with the original screen for that installation and every revealed pixel with the terrain from its final visit. It also checked for unexpected changes outside the piece removed at that step. All 48 states passed on both installations. The comparison in **Devourer-Tests.html** stores the paintings, the underlying screen and the cut positions. The RGB fingerprints come from the actual client panels. In the editable archive, **Records/Tests/Obelisks-Stock.json** and **Obelisks-Shipping.json** give the count of remaining painted pixels, three error counts and the SHA-256 of the 592 × 544 RGB panel after each visit. Read each row from left to right, starting at the top. The last two fingerprints agree.

The picture is 592 × 544, or 322,048 pixels. Compared to the original game screen, exactly 10,753 positions differ. The jaw owns 2,680, the crane and lantern 3,527 and the rear machine 4,546. The street follows the back of the machine. The marked hinge adjustment changed 218 picture pixels in a 34 × 20 region and reassigned 56 pixels to their neighbours. The three parts stay connected and appear at different game steps. After 47 visits only the chassis remains. After 48, both screens have the same terrain. No obelisk rules or faction metadata have changed.

A stock client with Devourer entirely absent stopped responding on the 29th visit in an earlier attempt. Its last log entry was a button sound. The cause is unknown. The 48-visit checks above used fresh games and a frame check that waits until the fade reaches grey. Capture speed varies with system load.

## Following a lantern in the game

The installed building animations were filmed through the Linux launcher at 800 × 600, using the two towns and the original Gantry object on a private Hotseat map. The checker first verified the lossless capture against its frame hashes. It then compared the changing, opaque parts of the workshop with each installed DEF pose, allowing for foreground buildings and the map flag.

| Location | Frames captured at 25 fps | Distinct game poses | Two complete cycles in the film |
|---|---:|---:|---:|
| Adventure map | 500 | 25 of 25 | 9.16 s |
| Gantry | 500 | 30 of 30 | 9.08 s |
| Upgraded Gantry | 501 | 30 of 30 | 9.20 s |

All poses appeared in order across the two cycles selected for each view. The longer base recording had two skipped samples outside the selected segment. The elapsed times reflect client playback and recording load. The studio film has its own timing.

The owner’s **Gantry-in-VCMI.mp4** pairs the original full window and a 4× nearest-neighbour crop of the same frame. Each of the 686 frames was decoded and checked against the capture, with mean brightness error below one level out of 255 in both panels. **Records/Tests/Gantry-in-VCMI.json** gives the original frame ranges, placement, timing and measurements. The film is silent.

## Actual battle behaviour

* **A wounded shooter.** In a forced Devourer run, 17 Monks had 490 HP, 10 left on the first creature, 11 shots and two rounds of Bless. They left the field and returned on hex 100 with the original ID and unchanged health and ammunition. Bless expired during the interval. A failed roll resolved ordinary melee damage.
* **The empty hex.** A captured stack vanished from the battlefield and turn queue. There was no valid attack or spell target on the vacated hex. A different stack could move into it. Both attacker and defender had access to the restored stack again. The native area and global damage tests separately verified Fireball and Armageddon.
* **Two independent views.** In the two-client Linux loopback test one side captured 30 wounded Monks from slot 0. Both clients lost the sprite and its queue entry. Harpies moved to hex 49. The original Monk stack, ID 2, returned on 32 with 880 HP and 11 shots. Bless went from three rounds to one. The returned stack dealt 112 damage and took 75 in retaliation.
* **Timing.** Waiting did not consume a second turn. A prior capture against the last 45 Monks left no other enemy on the field. The active side's AI waited and defended. At the second normal activation the same 45 Monks, ID 1, returned with 1,350 HP and 11 shots. The AI could then cast Slow on them. Subsequent ordinary fighting ended that battle normally.
* **Survival.** A lethal shot at the machine immediately freed nine Monks with 250 HP, 10 front HP and 11 shots. Melee death, spell death and death on a saturated field were also tested through the native processor. A full board during a scheduled release retains the captive and reports the obstruction. Opening a cell let the next activation complete the release.
* **Mechanical.** In the client a Mechanic stack repaired 30 damage to Devourers. Engineers repaired 110 damage to Copperjaws, bringing the front machine back to 260 HP. The native suite checked repairs with casualties, while holding and while empty. Normal Resurrection failed. The standard Sacrifice spell also rejected the machines as victims.
* **Creature skills.** The controlled 20/15 Monk example with +20/+17 from its hero showed 40/32 before capture, then 30/25, 25/21 and 25/21. The second loss replaces the first. Recovery preserves hero bonuses. A fresh battle restores the original skills.
* **Ending a battle while loaded.** When the captor's hero fled, the opponent retained all 39 Monks. In another battle a surrendering hero brought back all 38 captive Monks and 22 Centaurs after rehire. The quote was only 770 gold. See the pricing limitation below.

These observations include development runs of the battle scripts. An early screen test used diagnostic artwork. The private verification viewer labels the source and settings for its captures. The independent checker runs from the final installed mod. Its test summary and input fingerprint are in **Records/Tests/Native-results.json**.

## Which sounds reached the client

Two private English Hotseat fights in a diagnostic 100% build provided a stereo 44.1 kHz output recording from the Linux SDL mixer. The first featured Copperjaw, the second Devourer. Each fight included travel, capture, return, a defensive reaction, ordinary attacks and death. **All 18 distinct game files** matched their waveforms in that recording.

| Recorded interval | Matches in the mix | Distinct sounds | Other form's sounds |
|---|---:|---:|---:|
| Control, 1–41 seconds | 0 | 0 | 0 |
| Copperjaw, 45–164 seconds | 18 | 10 | 0 |
| Devourer, 216–336 seconds | 23 | 10 | 0 |

The two units share the latch and release cues. Each has a different set of eight other effects. The checker searched all 18 files in every interval. It compares full samples, using the first 329 milliseconds for a movement loop that can be cut short. It accepts a normalized waveform correlation of at least 0.425 and estimated gain of at least 0.075. The lowest correlation observed was 0.5497. The measured delays from the start of a creature cast to its latch or release cue ranged from 720 to 836 milliseconds.

**Records/Tests/audio01.json** holds the source digests, sample positions, correlations and gains. **Tools/tests/soundcheck.py** accepts a private recording and three time intervals. Neither ZIP contains a recording of the game. The separate listening reel uses the project's synthesized sounds. A waveform match tests playback and says nothing about the player's listening level or speaker hardware.

## Earlier 20% through the launcher

A fresh Linux profile imported the complete ZIP through **Game → Import files**. The game language was Russian. The launcher showed the Russian mod description, both town cards displayed Cyrillic abilities, and the map used the original Стапель. The English retail data and this build's Qt buttons leave some text in English. This historical 0.14.0 run predates the Russian names added in 0.16.2. The stock Battle Mode lineup specified a Dreadnought, which appeared as one Devourer against ten Monks on Wasteland. The two towns also showed the 7A recruit cards.

This run used ordinary 20% rolls, no observer and no custom skills. Magic Arrow dealt 45. The Monks received Bless, spent one shot and hit the Devourer for 89. The machine's first two melee attacks dealt 62 and 54. Its third and fifth attacks succeeded at Devour.

| Moment | Monks | HP | Front HP | Shots | Bless | Effective Attack / Defense |
|---|---:|---:|---:|---:|---:|---:|
| Before first capture | 5 | 139 | 19 | 11 | 1 | 13 / 8 |
| After first return | 5 | 139 | 19 | 11 | 0 | 7 / 4 |
| Before second capture | 3 | 73 | 13 | 11 | 0 | 7 / 5 |
| After second return | 3 | 73 | 13 | 11 | 0 | 4 / 3 |
| After another normal bite | 1 | 11 | 11 | 11 | 0 | 4 / 2 |

The Monks used Defend before each capture. The normal defensive bonus accounts for the extra point in both pre-capture readings and at the second release. Both captures replaced attacks and removed the last enemy from the screen and queue. Wait followed by Defend was legal for the Devourer, which showed zero movement. The Monks returned to hex 100 on each second normal activation. BattleResult first appeared after ordinary damage removed the final 11 HP. The number of creatures, front health and shots matched pixel for pixel across both releases.

**Tools/tests/basearena.py** checks 21 orders against the game log and reads 17 queue strips and 64 number fields on 19 screenshots using SDL2_ttf and VCMI's local Noto fonts. The readings and hashes are in **Records/Tests/baseArena.json**. The game window demonstrates what was visible. Same-ID assertions come from the native and observer tests.

## Two earlier English Battle Mode games

Two more Linux profiles imported the **0.14.0** ZIP from the normal launcher. Both passed a 79-file byte comparison. The stored Battle Mode opponents were specified by their original Factory creature IDs. The following runs used unmodified chances, the complete sprites and the ordinary client without the observer. **Hotseat.mp4** shows selected commands from these two battles. All motions come from real-time game recordings. The zoom shows a 4× nearest-neighbour crop of the same 800 × 600 frame. Each marked freeze holds a unit card for reading.

| What happened | Devourer | Copperjaw |
|---|---|---|
| First move | Hex 58, then 64 | Hex 60 |
| After Magic Arrow, Bless and one shot | 9 Monks, 255 HP and 11 shots | 9 Monks, 255 HP and 11 shots |
| Damage for each of six deliberate bites | 52, 60, 55, **0**, 69, 19 | 77, 70, **0**, **0**, 86, 22 |
| Monks in the mouth | 3 at 88 HP, 28 on the front creature | 4 at 108 HP, 18 on the front creature, twice in succession |
| Front HP and shots after each return | 28 and 11 | 18 and 11 both times |
| Monks' Attack and Defense after release | 7 / 4 | 7 / 4 then 4 / 2 |
| Last hit before victory | 19 | 22 |

Each zero represents a capture. The stack left the battle window and all ten queue positions. The machine defended on its first normal turn. The stack returned at the next normal activation. The shooter had **12 + 1 Attack** and **7 Defense**. Defending gave it one extra point of Defense before the first captures. That temporary point was gone by the first return. The hero's Attack contribution remained. Bless had two rounds left before Copperjaw's first capture and expired during the hold.

**Tools/tests/launchbites.py** checks all 32 orders, selected packet and console lines, 24 turn queues and 13 numeric panels. **Records/Tests/launchBites.json** stores the readings and hashes. These recordings establish the visible outcome. The separate diagnostic runs inspect the internal ID. Sample counts from two games do not measure balance.

**Records/Tests/Hotseat-checked.json** links the six clips to their captured sequences by SHA-256. The proof film runs for 88.17 seconds at 30 frames per second. The check decoded both panels on all 2,645 frames and compared them with the corresponding recorded pixels. The largest mean luminance difference for a panel in a frame was under 1.2 levels out of 255. Each of the three paused stat crops was also compared with its separate in-game screenshot. The source recordings used variable frame timing. The cut selects the latest available frame at each 30 Hz tick, so brief animations can lose intermediate poses.

Only the project's own sounds play. The soundtrack uses 26 measured effect starts from the two live games. It rebuilds each effect from the corresponding package WAV and the measured gain, then normalizes the entire reel. It omits retail sounds and music. The delivered AAC track correlated with the reconstructed sound master at 0.99998.

## Earlier 30% Hotseat fight

A saved Battle Mode lineup on Wasteland specified one Juggernaut for Ciele and ten Monks for Adela. Opening it through **New Game → Multiplayer → Hotseat → Battle Mode** displayed Copperjaw. The game used development artwork, the standard 30% chance and no observer. The following sequence happened in this single fight. New games roll independently.

| Event | Monks | Combined HP | Front HP | Shots | Bless | Attack / Defense |
|---|---:|---:|---:|---:|---:|---:|
| Magic Arrow, then Bless and a shot | 9 | 255 | 15 | 11 | 4 | 13 / 7 |
| First release, after Wait and Defend | 9 | 255 | 15 | 11 | 2 | 7 / 4 |
| Ordinary bite for 71 | 7 | 184 | 4 | 11 | 2 | 7 / 4 |
| Second release, with Defend active | 7 | 184 | 4 | 11 | 0 | 4 / 3 |
| Ordinary bite for 84, next Monk turn | 4 | 100 | 10 | 11 | 0 | 4 / 2 |
| Ordinary bite for 77 | 1 | 23 | 23 | 11 | 0 | 4 / 2 |

The Monks returned to hex 100 both times. While they were absent all ten queue portraits belonged to Copperjaw. Each capture replaced the usual attack. The client received the result only after another normal bite dealt the last 23 damage. Defend supplied the temporary extra Defense point at the second return. Adela's +1 Attack remained.

**Tools/tests/arena.py** checks the 16 player orders and the ordering of the relevant packets in that recording. It matches the queue portraits and counts in twelve screenshots. The six stat panels above were read with the original bitmap fonts. The private captions point to the observed steps. The hashes and readings are in **Records/Tests/arena01.json**. This recording shows the visible outcome. The native and separate observer tests check identity.

## The two citadels

In two private Hotseat sieges the same hero led 33 of each machine and 33 Behemoths against a Tower and a Factory. These measurements come from the game window and its turn log. The first run used development artwork with the normal 20% and 30% combat settings.

| Stack | Destination | Tower mine damage | Factory barbs damage | Factory Defense on entry |
|---|---|---:|---:|---|
| Copperjaw | 61 | 0 | 70 | 24 → 21 |
| Devourer | 77 | 0 | 70 | 21 → 18 |
| Behemoth | 146 | 150 | 70 | 18 → 15 |

Both machines stepped off the Tower minefield. The Behemoths then walked onto 77 and 61. Each tile still dealt 150 damage. This matters if ordinary troops follow the machines. Shots from the Arrow Tower were separate events. Each comparison used the health immediately before and after the move and accounted for any change in count. The Wasteland cards showed the normal terrain bonus, with speeds of 6 and 8 there. The same stacks showed 5 and 7 on snow.

**Tools/tests/readout.py** uses the owner's original bitmap fonts in memory to read English 800 × 600 unit panels. Every foreground pixel of the selected number has to match. **sieges.py** compares changes in stack HP with the damage messages. **skillcards.py** checks both player views and the 20/15 example above. The reports **siege01.json** and **skills01.json** in Records/Tests keep numerical readings and source checksums for 32 panels. The images and fonts remain outside the kit. The skill pairs in these reports give the creature's printed value first and the displayed total second.

## A second loopback battle

Two independent launcher installs on the same Linux host joined over a private loopback interface. Each player issued commands through their own client. This diagnostic run used the combat scripts at 100% with an observer and earlier artwork. The four captures followed **the same stack** of Blue Monks, ID 2 in slot 0.

| Checkpoint | What the clients and host recorded |
|---|---|
| Before | Red's Magic Arrow killed one of 39 Monks. Valeska cast Bless. The 38 survivors fired once and had 1,120 HP, 10 front HP, 11 shots and three turns of Bless. |
| First capture | Copperjaw took the Monks on 49. Harpies moved there. Armageddon hit all three exposed stacks. The captor waited and then defended. |
| Obstruction | The closest legal exits were 32 and 66. The seeded draw chose 66. Both clients showed all 38 with 10 front HP, 11 shots and one turn of Bless. Their displayed Attack and Defense had fallen from 13/8 to 7/5. |
| Second capture | The Monks hit for 108. The 75 damage from retaliation killed three. Copperjaw then held 35 with 1,045 HP, 25 front HP and 11 shots. A second Armageddon killed the holder and the Harpies together. The original 35 returned immediately on 66 with 4/3. The fight continued. |
| Third capture | Blue teleported the Monks beside the Devourer and defended. The last enemy disappeared. They returned on 139 with 4/4, including one point of temporary Defense. Their next ordinary turn restored 4/3. The penalty stopped at 75%. |
| Fourth capture | Red retreated while holding the only surviving Blue stack. Both clients recorded the same four Monk losses. On the map Valeska still had all 35 survivors in the first slot at 13/8. |

The host processed 30 orders. Both clients recorded the same 57 console messages and the same sequence of 241 selected packet types. This compares message text and packet names only. **Records/Tests/circuit01.json** has the counts, hashes and state samples. **Tools/tests/paired.py** repeats the comparison with two fresh English logs. Using its **--rookery** flag also checks the specific diagnostic sequence above.

Selecting targets for some hero spells logged a missing **describeTargetStep** function in VCMI's core spell scripts. This also occurred in the stock comparison. The damage, Bless and Teleport orders above still resolved.

## Optional turn replay

The normal Hotseat game and the optional **Ctrl+R → Replay Turn** command have different outcomes to report. In two diagnostic games, six Copperjaws held the last enemy Monk and released it with the same ID, 30 HP and 11 shots. The hero then killed the Monk with a separate Magic Arrow. Both live games returned to the map.

In the first game, a replay showed both the capture and release, then the client crashed while returning to the adventure map. The last recorded message was “Starting fade out animation” after BattleResultsApplied. A fresh profile with identical mod and map files completed two replays, returned to the map and let us inspect the six Copperjaws. The log recorded only one roll, in the live battle. With Devourer absent, the same map completed five replays across two stock fights of different lengths. The original crash remains unexplained. Save before replaying a turn on this build.

## Additional native coverage

* Each form attacked from both sides against the 185 standard recruits in the active registry. Each of the four passes accepted 90 living one-hex targets and rejected 69 double-wide and 26 other nonliving single-hex targets. There were 740 such orders. Tests used a wound, a spent shot or a spent cast where possible. A separate test put 6,001 wounded Monks inside one machine.
* The full command suite covers both body hexes, movement into contact, failed attempts, ordinary retaliation, extra attacks, two machines with a shared target, independent clocks, waiting and an injected morale activation. Mechanical units normally ignore morale. Movement and Teleport were blocked while carrying a stack. In-place melee and retaliation remained possible.
* The checker bound each machine with a Dendroid before a successful bite, once from each side. When the Dendroid left during captivity, movement returned on release. When the tree stayed, its independent Bind persisted. A separate set of captures targeted an original Monk stack with a live Clone. The copy survived, was shot or expired during the hold. All three cases returned the original 37 Monks with 1,103 HP and 11 shots and the correct link status.
* Fifteen timed effects were applied to wounded Monks in 120 battles, varying duration, side and machine. The tests cover Fire Shield, Anti-Magic, Bloodlust, Weakness, Stone Skin, Prayer, Haste, Slow, Counterstrike, Blind, Stone Gaze, Poison, Disease, Paralyze and Age. A one-round effect expired. A five-round effect had three rounds left. All 37 Monks returned on their original slot and hex with 11 front HP and 11 shots. A live Fire Shield caused no reflected damage. Spell contributions to Attack and Defense were preserved for their remaining duration.
* Poison kept its original 10% loss while the Monks were inside. It progressed to 20% on their next activation after release. On the pinned revision the reported maximum remained 27 at activation and changed to 24 after the Monks defended. All four control runs without Devourer installed and four more without a bite showed the same delay. Expiry of Age restored the regular maximum from 15 to 30 while the wounded Monk kept its 11 HP.
* When a legal return position was tied, replaying the same seed reproduced the same cell. The runs reached all five possible nearest cells around the obstruction. A forced holder displacement across staggered rows checked relative placement separately.
* The **continuity** group used 24 scenarios, split evenly across the two machines and two sides. A single holder took either one Monk or a million Monks with 1 HP on the front creature. The same ID, count, slot, HP and 11 remaining shots returned. A separate Lich or Magog shot struck an exposed target and an exposed neighbour of that target. The captured neighbour stayed at 1,103 HP. In another case, Magic Arrow killed the released Monks and ordinary Resurrection restored six of them at 180 HP. They still had 11 shots and either 6/4 or 3/2 Attack and Defense, depending on whether they had been captured once or twice. This was a normal living victim. The machines themselves remain ineligible for Resurrection.
* The **landing** group checked 56 releases with both machines facing either direction. A Force Field on the vacated cell diverted the original stack to an open neighbour. A fallen stack could share the return hex without being replaced. An active Fire Wall, a hidden Land Mine and Quicksand all permitted an unharmed return on the original or nearest passable cell. The checker isolated a single game-created patch for each scattered hazard and used inert blockers to force a particular detour. There were also immediate returns after lethal damage. All 56 releases retained 37 Monks with 1,103 combined HP and 11 shots. In 24 further Defend orders the normal hazard rules resumed. Fire Wall took 25 HP, a Land Mine took 35 and disappeared, and Quicksand was revealed without damage. These damage amounts belong to the controlled spell power in the test.
* Direct targeting, global damage, regeneration, magic resistance, spell reflection, existing Enchanter cooldowns, Cape of Silence and magic suppression were exercised separately. Dispel can remove an ordinary buff without undoing Devour.
* Thirteen expert mass spells were checked both with an exposed target and during capture, on both sides with both machines. Shield, Air Shield, Protection from Air, Stone Skin, Bloodlust, Prayer, Haste, Cure, Dispel, Weakness, Slow, Curse and Misfortune each affected a visible Pikeman control. The absent Monks kept 37 creatures, 11 front HP and 11 shots. Their existing Bless ticked from five rounds to three. A second Dispel after return removed Bless and left the Devour penalty intact. The 104 comparisons used the native spell processor with an ability caster.
* Land Mine and the Tower minefield failed to damage both machines. Tested front and rear contacts in both orientations. The next susceptible stack still triggered a land mine. Barbs, Fireball and Quicksand remained effective.
* Seeded rates, splitting, engagement positions and their limits are detailed in [Combat.md](Combat.md). Trial outcomes are confined to those deployments and orders. Human competitive balance and AI valuation remain open.

The balance tests in **Combat.md** include 6,000 close-range attack sequences, 3,200 approaches to shooters, 1,600 focused counterfire trials and 3,200 four-round comparisons. In the last set, ordinary player commands exercise six stock tier sevens and both new creatures against Zealots and Champions. The results viewer exports 32 formation totals and 16 matchup totals as separate TSV tables. These controlled comparisons do not establish human or AI win rates.

## Limits that affect play

1. **Surrender can be too cheap.** The pinned engine sums the cost of units from [battleAliveUnits](https://github.com/vcmi/vcmi/blob/4255aa3/lib/battle/CBattleInfoCallback.cpp#L2071). The hidden stack is excluded. The native surrender action also uses that amount for payment. The original survivors were present after rehire. This Lua build leaves that price calculation alone.
2. **Client presentation.** The capture and release use automatic creature casts. VCMI can print “The Copperjaws casts Devour” or “Release valve” and display spent charges with zero left. In the 20% test the first hold showed 1 (0) and the second showed 3 (0). The engine charges one for each active cast and automatic release. Removing the matching bonus after the cast would make the available count negative. Neither offers a player cast or a second ability to operate. Straight-ahead capture and release share the front group. The latter adds a vent cue. The sustained loaded pose is available in the model and film only. During play the missing target, restricted movement, queue and battle log show the state.
3. **Third-party changes.** Standard lethal damage releases immediately. VCMI 1.8 has no equivalent guaranteed pre-removal callback for an unrelated mod forcibly deleting a live holder. Such deletion and other mods that replace the same melee dispatcher, creature records or Gantry assets remain unsupported. Clones themselves, units added in battle and temporary units are deliberately ineligible.
4. **AI and networks.** The AI was able to finish a last-enemy hold. It has no custom planner for the tactical value of Devour. The two-client check used the same computer's loopback interface. No Internet lobby, remote host, reconnect, cross-platform match, Windows or macOS run was tested.
5. **Browsers.** The standalone pages were checked in Chromium with networking disabled, using their in-memory contents. Direct file navigation was blocked by the cloud browser policy. Local file permissions and playback in Safari and other browsers remain unverified.

## Repeating the engine checks

An existing Linux build of the matching VCMI revision with the Lua runtime, launcher and SDL2 client is required. The native helper reuses compiler and linker flags from the Ninja build. It produces a separate executable in a new work directory. Use extracted, licensed data and the matching HotA mod, with paths of your choice. The example assumes the working directory is this kit's root.

```sh
mkdir -p ../private-check
python3 -B Tools/tests/native/compile.py "$VCMI_BUILD" ../private-check/checker
python3 -B Tools/tests/native/suite.py "$VCMI_BUILD/bin" ../private-check/checker \
  "$HEROES_DATA" "$HOTA_DIRECTORY" Mod/devourer ../private-check/results \
  --manifests Records/Frames
```

The suite uses fresh temporary XDG directories and refuses to overwrite a previous report. The **art** group compares the client decoder's pixel data with an independent decoder. The **registry** group compares the stock and enabled town/object registrations. Run an individual group with `--groups art` or `--groups registry`. Use a different output directory each time.

For a lossless unscaled capture, `Tools/tests/unitframe.py` locates the battle sprite from its actual palette, then compares all available opaque pixels. A single pose shared by multiple groups is listed under every possible group. `Tools/tests/worksframe.py` tests the moving opaque parts of a building. `Tools/tests/pcm_match.py` compares captured SDL audio with the original cues. These optional checks require separate private captures. The project includes the tools and measurement results, without the recorded game data.
