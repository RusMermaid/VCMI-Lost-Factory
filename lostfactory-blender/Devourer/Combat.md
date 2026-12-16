# Devour and the two machines

On an ordinary primary melee command, a successful bite takes the **entire eligible stack** off the field. It deals zero damage. A miss resolves as an ordinary melee attack, including normal retaliation where applicable. A successful bite uses that attack, including its follow-up strikes. There is no separate player ability to click.

## Playing the ability

1. Choose an enemy stack occupying **one** hex. The attack preview shows the relevant chance and, where appropriate, the ordinary damage estimate on failure. The machines themselves stand on two hexes.
2. Devourer uses **20%**. Copperjaw uses **30%**. VCMI rolls once after legal movement for the primary defender. A counterattack, splash, a ranged order or a repeat strike cannot initiate another capture. A holder can carry one captive.
3. While inside, the defender occupies no hex and has no selectable sprite or queue entry. It cannot move, act, retaliate, receive a targeted spell or take battlefield damage, including global damage. Its old cell is free. Ordinary timed bonuses keep expiring on the battle clock. Capture does not refresh Bless.
4. Both machines can walk at their normal speed while carrying a stack. They can defend, wait, make ordinary attacks, retaliate, take damage and receive mechanical repair. A carrier cannot capture again. Teleport stays blocked until release.
5. The first normal activation after capture leaves the captive inside. The second normal activation begins with release. Waiting does not count twice. Extra strikes and morale orders do not advance the clock. A skipped normal activation can extend captivity. Counting two changes of round would give a different result.
6. The machine releases the original defender at its original offset. The offset is a vector between hexes, so a walk across rows preserves the relationship even when the row parity changes. If the machine stayed in place, the old cell is preferred. If blocked, the server finds the nearest legal free cell and chooses randomly among exact ties using the battle RNG. It makes no placement draw for a sole choice. If none is free it reports the obstruction, keeps the captive and retries on the next activation. It never writes over a living occupant.
7. The death of the holder releases the captive immediately, including the normal stat penalty. The captive can next act when the normal turn queue permits.

There is no count or hit point cap. A one-hex army stack is eligible regardless of type, including Zombies, Fire Elementals and Iron Golems. It must be a present, valid enemy target. Wide stacks, friendlies, turrets, invulnerable targets, clones, temporary stacks and additions created in battle are excluded. An original with an active Clone is eligible. Losing the copy during the hold clears the link normally. A clone of the attacker or a forced nearest-creature attack cannot begin a capture.

Both machines are grounded melee units with the Mechanical property. Mechanics and Engineers can repair them. Ordinary Resurrection cannot revive them. The stock Sacrifice spell also rejects either machine as its victim, including while holding an enemy. They use the engine's mechanical morale and immunity rules. Neither has Heat Stroke, a voluntary cast, a lock ability, fire breath, a three-direction attack or a death explosion. The throat glow is a furnace detail. Mine immunity covers Land Mine and the Tower minefield trigger. It does not grant general hazard immunity or disarm a mine for the next unit.

## What changes on return

The penalty applies to the **creature's original Attack and Defense**, once it returns. The first release retains 50%, the second retains 25%, and later releases stay at 25%. There is no multiplication of hero contributions. The positive retained creature points round up. For instance a base Defense of 15 retains 8, then 4.

| Test case | Creature A / D | Hero A / D | Displayed A / D |
|---|---|---|---|
| Before capture | 20 / 15 | +20 / +17 | 40 / 32 |
| First return | 10 / 8 | +20 / +17 | 30 / 25 |
| Second return | 5 / 4 | +20 / +17 | 25 / 21 |
| Third and later returns | 5 / 4 | +20 / +17 | 25 / 21 |

The reductions are battle-only modifiers. Dispel does not remove them. They end with the battle. The native army slot and owner, original ID, count, wounded front creature HP and spent resources are preserved. Swallowing creates no casualty, corpse, repair material or Automaton. The example used the private Monk fixture with controlled primary skills. It does not alter Monks in the installed mod.

**Safe return and hazards.** A Force Field blocks placement. A passable hazard can remain under a returned stack. Devour itself leaves the stack unharmed. An ordinary action such as Defend can then trigger a mine or Fire Wall underfoot. A captive does not gain its holder's immunity.

**Effects during capture.** Ordinary spell durations count down. A five-round Stone Skin on Monks still had three rounds left when they returned. It kept all three of its Defense points. Poison did not worsen until the released stack next acted. When Age wore off inside, the health ceiling of every healthy Monk returned to 30 from 15. The wounded Monk still had 11 HP. This is why a stack’s displayed total HP can change when a health modifier expires even though Devour deals no damage or healing.

## Balance sheet

The numerical experiments below were recorded for standalone 0.16.2. In 1.1.0 the one-hex rule includes nonliving stacks. Use the current test report for the combined build.

The references here are runtime readings from the tested Factory build and VCMI core. Numbers for the new pair live in **../../lostfactory/Content/config/devourer/creatures.json**. The latest speed targets are one point above the original machines, 7 and 8. Growth, Devour chances and prices are explicit settings. AI and fight values are working estimates.

| Creature | Attack | Defense | HP | Damage | Speed | Recruit cost | AI | Fight |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| Bone Dragon | 17 | 15 | 150 | 25–50 | 9 | 1,800 gold | 3,388 | 2,420 |
| Ghost Dragon | 19 | 17 | 200 | 25–50 | 14 | 3,000 gold + 1 mercury | 4,919 | 3,346 |
| Couatl | 17 | 17 | 160 | 25–45 | 11 | 2,000 gold | 3,574 | 2,521 |
| Crimson Couatl | 21 | 21 | 200 | 25–45 | 15 | 3,500 gold + 1 crystal | 5,341 | 3,815 |
| Dreadnought | 18 | 20 | 200 | 40–50 | 6 | 2,200 gold + 1 crystal | 3,879 | 3,879 |
| Juggernaut | 23 | 23 | 300 | 40–50 | 7 | 3,500 gold + 2 crystals | 6,433 | 5,361 |
| **Devourer** | **18** | **19** | **200** | **30–40** | **7** | **2,100 gold + 1 crystal** | **3,810** | **2,900** |
| **Copperjaw** | **21** | **22** | **275** | **35–45** | **8** | **3,500 gold + 2 crystals** | **6,320** | **3,950** |

Both machines have growth 1, a two-hex footprint and zero shots. Devourer matches Dreadnought’s HP and Attack, with one fewer point of Defense and one extra point of speed. Copperjaw adds one point of speed to Juggernaut’s baseline at the same price, with 25 fewer HP, two fewer Attack and one fewer Defense. The two AI values sit about 1.8% below the original Factory machines. The lower fight estimates reflect their reduced ordinary damage. Engine estimates cannot reliably price temporarily denying a large stack a turn. Both give up ordinary damage for control. The AI and fight values are provisional estimates above the corresponding dragons. Field results depend strongly on map, target type, initiative and whether the opponent can kill the restrained holder. No win-rate ranking has been established.

### Width of the bite

The delivered bite has one primary target. A separate test enabled the engine's three-headed attack in an isolated copy. With capture forced off, the arc hit the three hostile stacks and spared a friendly stack on a wing. With capture forced on, the primary enemy vanished intact and neither side target took damage. Both forms passed in both orientations. Granting ordinary area damage on top of Devour would increase the value of positioning next to multiple enemies, and a successful capture would sometimes forfeit two useful hits. The optional arc was left out of the main build.

### Why stack splitting matters

A single machine can remove a far more valuable stack. Splitting the holder into small groups can create more chances, but each group needs an available army slot, legal movement, a valid target and a surviving machine. A captured stack cannot be taken a second time while absent.

The stock 1.8 randomizer keeps a per-army combat ability stream with bias. It increases the chance after a miss and decreases it after a hit. At the tested setting of 25, a 20% opening miss leads to 25% on the very next identical roll in isolation. A 20% opening success leaves the next identical chance at zero. Other ability rolls can intervene. The opening rates remain 20% and 30%.

| Consecutive eligible rolls | Devourer, at least one | Copperjaw, at least one |
|---:|---:|---:|
| 1 | 4,083 / 20,000 (20.42%) | 6,032 / 20,000 (30.16%) |
| 3 | 11,631 / 20,000 (58.16%) | 15,155 / 20,000 (75.78%) |
| 7 | 19,089 / 20,000 (95.45%) | 19,920 / 20,000 (99.60%) |

These are measurements of consecutive engine rolls on 20,000 fresh seeds. They exclude movement, intervention, casualties and target selection. In a separate command test, 750 seeded attacks for each form matched all expected outcomes, with 144 base captures and 237 upgraded captures. The clearest balance risk is a small split unit surviving long enough to capture a large stack. The permanent loss of creature stats increases that risk. The release keeps the requested chance, whole-stack rule and penalty cap. No hidden size gate or bonus attack arc has been added.

### Six machines against ten Titans

A second experiment used 6,000 short battles through the native action processor. Ten Titans defended in the middle. Six machines started in contact, either together or divided into groups of equal size. Each group received one opening attack until the first success. Both sides had 375 seeds per setup. On success, the remaining machines defended until the same Titan ID returned. Every capture preserved the exact HP left after earlier ordinary hits. No hero or other targets were present.

| Form | Stacks × size | Captures out of 750 | At least one capture | Mean Titan HP lost | Mean machines lost |
|---|---:|---:|---:|---:|---:|
| Devourer | 1 × 6 | 144 | 19.20% | 127.6 | 2.31 |
|  | 2 × 3 | 291 | 38.80% | 111.6 | 2.30 |
|  | 3 × 2 | 446 | 59.47% | 96.0 | 1.62 |
|  | 6 × 1 | 682 | 90.93% | 61.6 | 0.81 |
| Copperjaw | 1 × 6 | 237 | 31.60% | 135.7 | 1.02 |
|  | 2 × 3 | 403 | 53.73% | 113.5 | 1.01 |
|  | 3 × 2 | 560 | 74.67% | 92.4 | 1.01 |
|  | 6 × 1 | 736 | 98.13% | 52.5 | 0.68 |

Losses are averages across the whole opening series, including failures. All damage came from ordinary strikes or retaliation. In the six-way Copperjaw test the Titans still held an average of 2,950.2 out of 3,000 HP at capture. The first return showed 12 Attack and 14 Defense. Defend lasted until the Titans' own activation, when their Defense became 12. Timed spells and this turn-based stance use different clocks.

A complete surround spends six army slots and requires clear approaches for twelve occupied hexes. The figures describe that favourable opening only. They expose how repeated chances, weak retaliation against one machine at a time and the lasting penalty can reward splitting. The rules continue to allow different holders to try for the same defender in successive attacks, so long as the target remains on the field.

### Crossing the field under fire

We repeated the comparison from the back ranks. Six machines advanced towards ten Titans for up to three rounds. The Titans acted first and shot the nearest machine, switching to melee if engaged. The machines took legal moves to close the distance and attacked the Titans when in reach. A Dwarf in the rear kept the scenario running even if the last machine died. It only defended and was never targeted.

Each column contains 200 trials per formation, alternating the attacking side. The clear and screened deployments used the same seeds. In the screened formation two groups of 12 Centaurs defended the two forward flanks of the Titans. The counts record battles with at least one melee attempt and battles with a successful Devour. We stopped attacking at the first success and verified the same Titan ID, position and HP on release.

| Form | Stacks × size | Reached Titans, clear | Captures, clear | Reached Titans, screened | Captures, screened |
|---|---:|---:|---:|---:|---:|
| Devourer | 1 × 6 | 200 | 43 | 200 | 43 |
| Devourer | 2 × 3 | 200 | 43 | 200 | 43 |
| Devourer | 3 × 2 | 200 | 86 | 200 | 86 |
| Devourer | 6 × 1 | 200 | 173 | 200 | 147 |
| Copperjaw | 1 × 6 | 200 | 63 | 200 | 63 |
| Copperjaw | 2 × 3 | 200 | 113 | 200 | 92 |
| Copperjaw | 3 × 2 | 200 | 147 | 200 | 129 |
| Copperjaw | 6 × 1 | 200 | 198 | 200 | 170 |

With a six-way split, Devourer captured on round two in 118 clear trials and 86 screened trials. For Copperjaw, the corresponding counts were 174 and 114. Spreading the machines limits how many a single volley can kill. The tradeoff is that each surviving stack has fewer HP to absorb attacks. No heroes or obstacles affected this deployment.

### Can the captor hold on?

In 1,600 more trials we put 14 Zealots in each rear corner of the Titans' side. They defended until a machine caught the Titans. They then used every legal shot on the holder. The machines defended after a capture. We used the same 200 seeds per row as on the clear field. These are separate battles with two additional units in the turn queue.

| Form | Stacks × size | Captures | Died before first holder turn | Died after one holder turn | Held to scheduled release |
|---|---:|---:|---:|---:|---:|
| Devourer | 1 × 6 | 43 | 43 | 0 | 0 |
| Devourer | 2 × 3 | 43 | 0 | 41 | 2 |
| Devourer | 3 × 2 | 86 | 0 | 86 | 0 |
| Devourer | 6 × 1 | 173 | 173 | 0 | 0 |
| Copperjaw | 1 × 6 | 63 | 0 | 0 | 63 |
| Copperjaw | 2 × 3 | 113 | 30 | 20 | 63 |
| Copperjaw | 3 × 2 | 147 | 33 | 0 | 114 |
| Copperjaw | 6 × 1 | 198 | 0 | 198 | 0 |

Every holder death caused immediate release. All returned Titan stacks kept their ID and HP and had a native Attack of 12. The six separate Devourers held to the scheduled release in 0 of 200 battles and the six separate Copperjaws in 0. Keeping the machines together gave 0 and 63 full holds respectively. A lone machine still imposes the lasting penalty even if it is destroyed immediately. The test stopped on release, before any longer-term effects could decide the fight.

For initial human games, keep the configured 20% and 30% and record the number of turns denied and the effect of the second penalty. If sacrificing single machines consistently decides games, the first balance question is how much an early death should reward the attacker. The build applies the owner's same penalty on every release and retains the 75% cap.

### Four rounds against shooters and cavalry

Four creatures of one type started twelve hexes from either 22 Zealots or eight Champions. The Zealots fired whenever possible. All other orders closed distance and attacked. There were 200 runs per pairing, 3,200 in all, alternating sides with the same seeds. Stock creatures used the original Factory setup. Both new units used their shipping rates. No hero, obstacles, repair or manually activated abilities were involved. One rear Dwarf on each side defended to keep the battle open for inspection.

Each group of three columns gives the mean HP remaining on each side and the mean number of attacks ordered by the opponent. Ordinary retaliation affects HP but does not count as an order. A captive's HP still counts. The test stops on the fourth round or the loss of a main stack. Pending captures were then released under defend orders to check the original identity and health.

| Four creatures | Own HP | Zealot HP | Zealot orders | Own HP | Champion HP | Champion orders |
|---|---:|---:|---:|---:|---:|---:|
| Bone Dragon | 2 | 389 | 2.06 | 0 | 448 | 2.08 |
| Couatl | 149 | 55 | 2.56 | 0 | 359 | 3.00 |
| Dreadnought | 60 | 95 | 4.00 | 326 | 0 | 2.88 |
| **Devourer** | **140** | **338** | **3.22** | **141** | **179** | **3.00** |
| Ghost Dragon | 465 | 0 | 1.54 | 291 | 6 | 2.59 |
| Crimson Couatl | 467 | 0 | 2.00 | 251 | 3 | 3.69 |
| Juggernaut | 782 | 0 | 2.50 | 941 | 0 | 2.00 |
| **Copperjaw** | **702** | **130** | **2.37** | **756** | **0** | **2.02** |

Both machines reached the Zealots in the second round in every run. Devourer caught them in 108 battles out of 200. Of the 200 Devourer stacks, 76 were wiped out. Copperjaw caught the Zealots in 121 battles and made 127 captures in total. When the test stopped, 23 Devourers and 6 Copperjaws were still holding a stack. The starting chances remained 20% and 30%.

Neither machine could swallow a Champion. Both kept more HP against cavalry than the corresponding dragons, but less than the original Factory machines. The Ghost Dragons reached the shooters faster, while Juggernaut kept the most health in both fights. These trials measure one deployment and one set of orders. Splitting the machines to catch a large single-hex stack is a separate balance question.

## Implementation and editing

All paths below start under ../../lostfactory/Content. Edit a fresh copy. Use a new test profile for changes to identifiers, script dispatch or saved combat state.

| File | Purpose |
|---|---|
| config/devourer/creatures.json | Both stat blocks, AI values, sounds, graphics, mine immunity and the two numerical chance values in abilities.devouring.val |
| config/devourer/factory.json | Flying and Mechanical icon references on 7A and the Automatons. Removes the two Bone Dragon transformation overrides. |
| config/devourer/works.json | Gantry artwork, Hall background and per-town exclusion for the two tier-seven lines. |
| config/devourer/scripts.json | Registered action patch, typed battle event and spell effects, including the chance-dependent tooltip |
| config/devourer/valve.json | Internal animation and effect dispatch, on-cast sound references |
| config/devourer/english.json and russian.json | Action previews, log lines, ability text and display names |
| scripts/devourer/strike.lua | Preview and once-only primary attack substitution after movement |
| scripts/devourer/pressure.lua | Seeded event roll, round bookkeeping and the immediate death path |
| scripts/devourer/bite.lua and return.lua | Consume the selected defender and dispatch the release |
| scripts/devourer/hold.lua | Clock, carrier movement, per-battle state, relative placement, original ID and penalty |

The clock constant is **releaseOnNormalTurn** in hold.lua. Two is the tested setting. The activation latch is consumed by the engine when the stack gets its turn. Round-start bookkeeping arms the next eligible activation. The release is automatic. The hold and position use named, one-battle `NONE` markers on the original holder. These permit walking. No persistent global Lua table is used.

The defender's copied state receives the invalid back-hex of the validated single-hex target and the ghost flag. The server applies that state to the original ID with changeUnit, then refreshes the clients. A ghost still on a valid hex could satisfy a targeting predicate. Release restores a copy of the current state of that same ID. On a changed destination the server first moves the still-hidden ID. It plays the release mist before clearing ghost status so the client can reposition the cached sprite. No remove-and-add sequence is used.

The two primary-skill modifiers use PERCENT_TO_TARGET_TYPE with creatureAbility as the target source. A second capture replaces both modifiers. The battle clock, stats and preview strings are separate concerns. If you deliberately alter a rule, update the accompanying English and Russian text, launcher description and test expectations alongside the executable values. The Russian singular names are Удильщик-пожиратель and Удильщик-медночелюст.

See **Testing.md** for the presentation, surrender and compatibility limits of the unmodified engine.
