# Devourer and Copperjaw

RusMermaid · Lost Factory 1.1.2 · Factory tier VII, Gantry line

## Play

Import either the Play ZIP or the Creator ZIP in **VCMI Launcher → Game → Import files**. Enable **Horn of the Abyss → Factory** and **Lost Factory**, then press **Play**. The checked combination is VCMI 1.8 revision 4255aa3 with HotA 1.8.005 and Factory 1.1.6. Use one copy of Lost Factory. Turn off the separate Devourer and earlier standalone Glider installs before playing. All four creatures, the two original Glider hero specialties, the buildings, the tier VII town choice and the puzzle are part of the same mod. No submods or VCMI Extras install are required.

Start a new scenario for the changed roster. The normal Manufactory path recruits Glider and Sapper Glider. Each town can build either the Serpentarium or the Gantry line. The choice applies to the town that built it. Existing scripted structures, separate map dwellings and units already on the map can still coexist. A scenario authored with Factory's 7B IDs resolves to Devourer and Copperjaw. Ordinary saves from this build reload with its mod list. VCMI matches saved games to their original mod lists, so loading a stock save can restore stock creatures.

See the [local gallery instructions](../Launcher/README.md) for the optional Screenshots tab. The Creator edition adds the editable sources under `lostfactory-blender/`. Keep a separate working copy before updating the installed mod.

## Edit

Work in a copy of the creator archive with its top-level directories together. The production masters are packed Blender 4.3.2 scenes. Open **Masters/Devourer.blend** or **Masters/Copperjaw.blend** and select the **RIG** armature in Pose Mode. The crane, pendant, jaw pair, feet and chassis are separately keyed. The base carries a single gel reservoir. The upgrade has a dry steam mechanism and a recessed pilot flame. The other masters cover the two workshop stages and the badge work.

| Task | Source |
|---|---|
| Change the rig, artwork, palette, DEF groups or sound | [Workshop](Workshop.md) |
| Inspect the two attacking camera poses | [Camera instructions](Workshop.md#reveal-posters) and `Records/Studio` |
| Edit the town and adventure workshop | `Masters/Gantry.blend`, `Masters/Gantry-Up.blend` and `Tools/works` |
| Edit the black ink seam or puzzle layers | `Tools/puzzle` and [the puzzle instructions](Workshop.md#edit-the-factory-puzzle) |
| Change values, English or Russian | [Gameplay configuration](../../Content/config/devourer) and [Russian names](Russian.md) |
| Inspect Devour, handling of effects and provisional tuning | [Combat notes](Combat.md) and [Lua](../../Content/scripts/devourer) |
| Check what passed on the actual build | [Verification](Testing.md) and `Records/Combined` |
| Identify references, rights and earlier sources | [Sources](References.md) |
| View the title art, clean studio plates and VCMI recordings | [Shared gallery](../gallery) |

The [mod manifest](../../mod.json) and [Content](../../Content) are in the project root. Glider and Sapper Glider retain their original masters and rig data in the parent directory. `Records/Original-0.16.2`, `Records/Tests` and the standalone viewer scripts preserve earlier work. Their snapshots describe that edition. In this build **both machines can walk with a captive** and **any present one-hex enemy army creature** can be swallowed, including undead and elementals.

## Verify the kit

Run these from this directory using Python with assertions enabled. Use an unused output path for every rebuild. The [workshop](Workshop.md) lists dependencies and larger build steps.

```sh
python3 -B audit.py
python3 -B Tools/release/package.py verify ../..
python3 -B Tools/release/rebuild.py indexed /tmp/lostfactory-indexed --exact
python3 -B Tools/release/rebuild.py all /tmp/lostfactory-plates --exact
```

The first check covers this directory. The release checks cover the playable files at the project root. Exact mode compares the files inside the package. ZIP timestamps and compression choices can change the archive digest.
