# From the rigs to playable art

You can rebuild the entire installer in a copy of the extracted kit without a game installation. Recuts of the Factory puzzle use an existing Factory installation for the original puzzle masks. The launcher tests are separate and need a licensed game installation. See [Testing.md](Testing.md).

| Goal | Open first |
|---|---|
| Move a tooth, pose the forelegs or change the swing of the lantern | Masters/Devourer.blend or Masters/Copperjaw.blend |
| Change the canopy, the step path or the working magazine | Masters/Gantry.blend or Masters/Gantry-Up.blend |
| Edit the mine shield | Masters/Workshop-Badges.blend and Tools/sprites/enamel.py |
| Adjust a bite icon | Plates/Badges and Tools/sprites/enamel.py |
| Edit the two-way arrow | Tools/works/choice.py |
| Correct one native pixel in a turn or a bite | Indexed/devour or Indexed/copjaw |
| Adjust how a metal reads at 1× | Plates/Units, Tools/sprites/resolve.py and Tools/sprites/swatch.py |
| Change a stat or a tooltip | ../../lostfactory/Content/config/devourer |
| Retune a step, jaw or vent sound | Tools/sprites/foley.py |
| Inspect a delivered frame, its hash and the rig poses behind it | Records/Frames and the DEF's own index.json |

Work outside the extracted kit for outputs. Make a separate working copy of a scene before editing it. Preserve the basenames, armature and camera names used by the tools. The shipped .blend files are the editable masters. The workshop also includes earlier modelling and rig construction scripts to explain their construction. Some of those scripts depend on intermediate scenes from production. Use the masters for edits and the release scripts below for regeneration.

## Articulating the machines

Open a master in Blender 4.3.2. Layout gives a clean view. The Animation workspace shows the rig. Select **RIG** and switch to Pose Mode. The preview controls in the timeline let you loop just one section. F12 renders the transparent 2560-square Reveal camera. The studio backlight and subtle halo in the finished reveal card are separate passes. In Solid shading you may see boxes around the chimneys. They are containers for the animated steam volumes.

| Control in Pose Mode | Function |
|---|---|
| Ground, Hull, Neck | Stage, suspension height and forward bite. Raising Hull against planted feet loads the leg linkages. |
| Foot.F.L, Foot.F.R, Foot.B.L, Foot.B.R | Ground contacts for the four independent IK legs. The four Knee controls set the direction of the bends. |
| Maxilla, Mandible | Upper and lower jaw angles. Watch the opposing teeth at the last few degrees of closure. |
| Derrick | Truss inclination. Check the sweep above an open jaw from the front and side. |
| Pendulum | The local hang and swing of the cage. Scrub through the stop to see it settle after the legs. |

The cyan, green, amber and lilac handles correspond to those four systems. Ground, Hull and Neck share cyan. The upper and lower jaw controls are amber. Make changes on the animation curves or set new keys. For a change in walking speed, keep diagonal contacts, chassis motion and the moving ground in sync. The walk is posed in place and the game supplies travel. The four IK chains remain live.

Devourer has 74 bones and 859 mesh objects. Copperjaw has 80 bones and 1,028 mesh objects. Both use 20 individually placed teeth in the two ordinary rows. Check **Records/Rigs** for the packed image list, editable bevels, indexed pose checks, foot contacts, linkage distances and the upgrade's slider travel. Four Blender simple-expression drivers keep Copperjaw's two moving crank assemblies connected. No add-on or external script is required to open them.

### Materials and light

Open the Shader Editor for a selected shell, tooth or joint. The packed surface maps feed the metal shaders. The visible scratches, shallow pitting, seams and patina use different scales. The file under Tools/textures with the same name as a packed image is a separate editing copy. If you change it, replace and repack the corresponding image in your working master.

Devourer's copper and gold plates cross the top with steel seam joins and dark bearing faces. The gel reservoir is on a single flank. The inverse battle facing is a mirror of the sprite, as in Heroes III. Orbit the actual model to see the opposite side. Bulges in the charge and strands between the teeth are animated independently. Copperjaw's upgrade replaces the charge with a working steam plant. The dark lip, joints, chamber and two ranks of gold teeth frame the banked coals deep in its mouth. Its materials and motions have no gel.

The lantern includes an animated point light named **Working lantern • local light**. The battle reduction uses the projected positions of the two eye assemblies and the actual light to retain a warm pinprick in a small frame. F12 at frames 25–45 with the Relief camera shows the full vent pulse. The battle plates use a separate pressure pass there.

### Refinish a plate without reposing the rig

Each packed texture is a 2048 × 2048 RGB PNG. Keep the colour space set to **Non-Color**. These channels drive different parts of the material. The orange copper and yellow gold are controlled in the shaders and in the sprite palette.

| File in Tools/textures | Red | Green | Blue | Generator in Tools/blender |
|---|---|---|---|---|
| Raised-sheet.png | Rolled relief | Settled oxide | Bare scratches | surface_stock.py |
| Sand-casting.png | Cast relief | Settled oxide | Bare scratches | surface_stock.py |
| Planished-metal.png | Fine grain | Oil under the oxide | Abraded grooves | patina.py |
| Copper-patina.png | Copper bloom | Rubbed edges | Hard scale | oxide.py |
| Pressed-seams.png | Scale | Polished rims | Lost depth | stamp.py |

Four stamped plates have their own regions in Pressed-seams. Keep the quadrants in their original order. The other four maps wrap at the edges.

For a small change, put a copy of just the map you want to paint in a new folder named **../Tiles**. Alternatively regenerate the five original maps with the following commands from the root of the extracted kit. Each generator writes its named files into that folder.

```sh
python3 -B Tools/blender/surface_stock.py ../Tiles
python3 -B Tools/blender/patina.py ../Tiles
python3 -B Tools/blender/oxide.py ../Tiles
python3 -B Tools/blender/stamp.py ../Tiles
```

After editing, run either of the following lines with Blender 4.3.2 and Pillow available to Blender's Python. Each writes a new master to **../Working** and refuses to overwrite an existing output.

```sh
blender -b --factory-startup --disable-autoexec -t 1 Masters/Devourer.blend --python-exit-code 1 -P Tools/blender/refinish.py -- ../Tiles ../Working
blender -b --factory-startup --disable-autoexec -t 1 Masters/Copperjaw.blend --python-exit-code 1 -P Tools/blender/refinish.py -- ../Tiles ../Working
```

The tool repacks only the supplied maps. It reopens the result, verifies all five packed files, checks the mesh coordinates and UVs, bone hierarchy, animation keys and image node bindings, and writes a texture receipt beside the new master. Keep the same camera, exposure and frame when comparing a change. Frame 1 shows the broad colour break across the shell. A closed bite is useful for checking the lips and tooth tips. Re-render affected plates before rebuilding the sprites.

## Timing

The unit masters run at 15 frames per second. Set the preview range to the first two columns as needed. The group number refers to the engine's creature DEF. All 20 groups in each file have their own frame index. A pose can appear in more than one group.

| Blender poses | Action | Engine group and cel count |
|---|---|---|
| 1–24 | Idle | 2 × 24 |
| 25–45 | Look around and vent | 1 × 21 |
| 46–54 | Rise onto the legs | 20 × 9 |
| 55–74 | Full walking cycle | 0 × 10, alternating poses |
| 75–84 | Brake and resettle | 21 × 10 |
| 85–91, 92–98 | Two sides of the turn | 7 and 8 × 7 each |
| 99–113, 114–128, 129–143 | Bite high, level, low | 11, 12 and 13 × 15 each |
| 144–153, 154–164 | Hit and guard | 3 × 10, 4 × 11 |
| 165–184 | Swallow level | 18 × 20, also the source of the first part of 31 |
| 185–200 | Working under load | Independent film and rig loop |
| 201–217 | Open, spit and vent | Selected poses end the three directional ability groups |
| 218–240 | Fall and wreck | 5 × 23, also 22 × 1 at rest and 24 × 17 for restart |
| 241–260, 261–280 | Swallow high and low | Source of the first part of 30 and 32 |
| 1 | Motionless | 25 × 1 |

**Groups 30, 31 and 32 each contain 24 cels.** A successful attack uses the engine's directed cast animation. Release is an automatic front cast with an additional vent effect. Both use the same front animation when facing straight ahead. The engine provides no independent held-state loop on this path. The action films demonstrate the complete three-part motion. Do not interpret the film's duration as the in-game clock. The engine chooses its own timing.

Each creature's adventure-map DEF contains 37 frames in group 0. The two separate transparent encounter poses face left and right. The map cels, two portrait sizes, 51-square emblems, pressure effect and sounds are delivered at their game resolutions.

### Original-size sheets

**Sheets/Group-index.csv** describes the 20 battle rows of both machines. Each row begins at the left. Use its **Cels** field to skip transparent padding at the right. The **Top in sheet** column counts pixels from the top of the sheet. **Left in DEF** and **Top in DEF** restore each crop to the original 450 × 400 game canvas. The long steam jet in the second row needs a taller crop.

The two adventure sheets are ten columns wide, reading from left to right and then down. Each cell measures 96 × 64. Cells 1–37 are group 0. Cell 38 is a blank spacer, followed by the separate left and right encounter PNGs in 39 and 40. For a pixel edit use the indexed PNGs and their original palettes. The sheets are RGBA reference copies.

To regenerate the original sheets with the recorded offsets, run this from the creator kit. The command checks the original DEF digests against the frame records.

```sh
python3 -B Tools/sprites/contact.py --sprites ../../lostfactory/Content/Sprites/devourer \
  --guide Records/Frames --out ../OriginalSheets
```

### Follow the legs and hinges

In **Devourer-Studio.html**, select **Motion** and open **Inspect the gait and jaw motion**. Choose a column to visit a Blender pose in frames 55–74. Use the left and right arrows on that chart to cycle through the walk. The cut repeats this walk three times. The first step begins after a 9-pose lift. **Settle** goes to the deceleration and suspension drop.

Each gold bar represents a boot with a sole within 0.005 Blender units of the floor. A positive height means the Hull pivot is higher than it was in frame 1. Jaw opening is the sum of both hinge angles. Lantern tilt follows the light relative to the pendulum pivot, projected into the fore-and-aft plane. These measurements describe the rigs. VCMI moves a reduced set of cels across the battlefield.

The following check reads the meshes after bevels. It compares 94 pairs of assemblies at integer and half frames from 1 to 280. The JSON files in **Records/Rigs** list the specific pairings and mesh totals. The test checks surface intersections. It excludes intentional pivots, flexible links and deforming gel. It cannot prove continuous clearance between samples. Use **--sample** in place of **--strict** to check 25 poses while editing.

```sh
blender -b --factory-startup --disable-autoexec -t 1 Masters/Devourer.blend --python-exit-code 1 -P Tools/blender/meshcheck.py -- ../Fit --strict
blender -b --factory-startup --disable-autoexec -t 1 Masters/Copperjaw.blend --python-exit-code 1 -P Tools/blender/meshcheck.py -- ../Fit --strict
```

## Editing the works

Open **Gantry.blend** or **Gantry-Up.blend**. Switch to Animation. The cargo lantern starts selected. The first 30 frames show a 4.5-second study of the load cycle. Follow the lantern on a level step, through the comb near frame 24, then into the storage shutter. The next load starts at the foot. The eighteen independently levelled steps return below the deck. Three magazine bays index behind the shutter.

The gold cages move the lanterns, lilac rectangles guide the shutters, coral arrows drive the rams and gates, and cyan rings turn the pinions, winders and magazine. Enable **Escalator • level platforms** or **Two continuous pin chains** in Armature Data → Bone Collections to work on the individual treads and pins. Keep the whole chain in phase if changing the cycle speed. The short note inside each file describes the inspection cameras and local lights.

| Asset | Canvas | Frames | Registration |
|---|---:|---:|---|
| Town Gantry | 153 × 150 | 30 | x 427, y 181, layer 2 |
| Town Upgraded Gantry | 182 × 169 | 30 | x 427, y 162, layer 2 |
| Adventure Gantry | 96 × 96 | 25 | Original object template and visit tile |
| Ownership overview | 50 × 50 | 1 | Existing flag resource |

The adventure image is a dedicated view of the base master. The overlays reuse the existing site and object keys. Check the native registration and the 7B highlight at both levels after a silhouette change. The mask, building order and surrounding roofs matter even when the studio render looks clean. Keep the 7A structures intact. See Records/Rigs for both masters' registration, movement and clearance measurements.

If you move brackets, flues or braces, the following quick check looks for disconnected pieces on the Hull at frame 1. The measured masters had 1,850 static mesh shells on Gantry and 1,949 on Gantry-Up. All reached the bottom assembly through overlapping bounds with 12 mm allowance. Check the joins visually as well. The check uses bounding boxes and excludes moving parts.

```sh
blender -b --factory-startup --disable-autoexec -t 1 Masters/Gantry.blend --python-exit-code 1 -P Tools/works/ground.py -- ../Mounts
blender -b --factory-startup --disable-autoexec -t 1 Masters/Gantry-Up.blend --python-exit-code 1 -P Tools/works/ground.py -- ../Mounts
```

### The two tier-seven paths

**Tools/works/game.py** writes only the Gantry structure entries, the construction conditions for the two base buildings and the Factory hall background. The two Hall icon frames are 150 and 151. The Serpentarium keeps its artwork, original price, dwelling prerequisites and upgrade parent. The Gantry keeps its own equivalents. A new `noneOf` checks for the opposing line in each town. The second check for the opposite upgrade protects against a scenario containing the upgraded building without its base. The first encounter expands the upgrade's prerequisites in this revision of VCMI. A second encounter checks whether the building is present.

The client draws its own live buttons on one 800 × 600 background. **Tools/works/choice.py** builds an original indexed backing with the arrow in the gap from x 574 to 613. Player colours occupy palette slots 224–255. The arrow has no action. Test Red and Blue after changing it and check that each card still responds on its own side. **AssemblyHall.png** serves the construction dialogue only. The town panorama is a separate image.

**Content/config/devourer/factory.json** gives the existing Couatls and Automata the usual ability images and removes the Couatls’ special Bone Dragon conversion. **Content/config/devourer/creatures.json** supplies Mechanical and the Expert King icon to the two new machines. The package check verifies the four standard image hashes listed in the release tools. **Masters/Workshop-Badges.blend** includes early studies.

### Language and number

Both singular and plural are editable in **Content/config/devourer/russian.json**. The supplied forms are **Удильщик-пожиратель** and **Удильщик-медночелюст**. The chosen plurals are **Удильщики-пожиратели** and **Удильщики-медночелюсты**. If you rename them, check a single creature, a garrison stack and the larger recruitment title. The engine mixes these strings with some messages from the base installation. The package keeps the original Factory identifiers in both languages.

## Rebuilding

The reference environment was Linux, Python 3.12.14, Blender 4.3.2. Open a terminal in the extracted `lostfactory-blender/Devourer` directory. Use ordinary Python with assertions enabled and the pinned packages in requirements.txt. These commands keep their outputs beside the kit. Use fresh names for repeat runs.

```sh
python3 -B audit.py
python3 -m venv ../Devourer-env
. ../Devourer-env/bin/activate
python3 -m pip install -r requirements.txt
python3 -B Tools/release/rebuild.py indexed ../IndexedCopy --exact
python3 -B Tools/release/rebuild.py all ../PlateCopy --exact
```

**indexed** rebuilds the eight Gantry-line DEFs from 736 indexed PNGs and their palettes. **all** rebuilds from the plates, cutouts and sound synthesis, writes the offline viewer, and packages the installable mod. They are independent editing routes. The exact check stops on changed mod bytes. It is meant for an unchanged reference run. Omit it for artistic edits. **Changes.json** lists the differences from ../../lostfactory. Platform differences in compression libraries and numerical routines can affect file hashes.

| rebuild.py action | What is regenerated |
|---|---|
| indexed | All eight DEFs from the indexed folders |
| creatures | Unit and adventure DEFs plus the two encounter poses per unit |
| works | The two town DEFs, adventure dwelling, flag image, masks, hall and campaign art |
| details | Native portraits, emblems, valve and Purge sprites |
| audio | The 18 mono 22,050 Hz, 16-bit PCM game sounds and separate screen material |
| viewer | A standalone HTML player with an original terrain backdrop |
| package | The ZIP from the files in ../../lostfactory, including hand-edited configuration |
| all | The complete plate route followed by the viewer and ZIP |

### Inspecting a colour in the game file

Open **Devourer-Start.html**, choose Battle or Adventure, then open **Metal colours**. Opening the panel freezes the current pose. Pick the machine and click a pixel. The panel reads the original DEF index and canvas position, RGB values and number of pixels with that index. The arrow keys move a selected point one pixel at a time. Step to the next frame to track the same position. The source always faces its authored direction, even when the main stage is mirrored.

Select a swatch to show only that shade in colour. A dot means the shade occurs in the selected frame. **Gold** isolates the 32 indices matched to Juggernaut. **Copper** isolates the 27 from Dreadnought and Automaton. The percentages count visible palette indices after quantisation, excluding shadow and transparency. Material coverage in Blender differs because very dark recesses, reflections and blended edges may map to other colours. **All colours** restores the frame.

### A one-pixel correction

Duplicate the kit. In the duplicate, open the desired Indexed folder. Each contains a 768-byte **palette.act**, **index.json**, numbered group directories and zero-based PNG filenames. Work in indexed mode. Preserve the complete 256-entry palette, palette order, file dimensions, transparent margin and filenames. Positions 0–7 are engine control colours. Positions 224–255 are also reserved on type 67 adventure assets. Disable any export optimisation that remaps palette entries.

```sh
python3 -B Tools/release/rebuild.py indexed ../PixelEdit
python3 -B Tools/release/package.py make ../PixelEdit/lostfactory ../PixelEdit/LostFactory.zip
python3 -B Tools/release/package.py check ../PixelEdit/LostFactory.zip ../PixelEdit/lostfactory
```

The indexed pass leaves the non-DEF art, sound and settings from the working mod in place. Rebuilding from the untouched plates later would regenerate the original cels. Carry a correction into the plate or grading code as well if you need to repeat it after a model revision.

### Regrading

The kit retains the actual pre-indexed layers needed by the pixel compiler. In Plates/Units the Colour layer is the working RGBA reduction. Detail and Metal retain finer geometry and material separations. Map and Battle have independent reductions. Each shadow and optical position follows its own frame. These layers are compact sources for the native output. The full-resolution source for a new angle or crop is the Blender master.

The dwelling layers in Plates/Works originate from eight-times native Cycles renders. The map has a separate ground shadow. Two extra exposures in **Plates/Works/hall** show the carrier at Blender frame 18. The Town Hall uses them for its 150 × 70 tiles. **Tools/works/hall.py** paints the sandstone ridges and sets the camera crop. The campaign icons show the full structure at frame 1. To choose a different carrier position, change the zero-based HALL_POSE in that file, then render the dwelling set again. **Plates/Recruits** and **Plates/Separation** retain two dedicated exposures of each face. The current build selects A for Devourer and B for Copperjaw. **Plates/Badges** includes the face studies for both bites and the four scene-based emblems. Rerun **details** after a paint edit.

### Rendering new poses

Copy the .blend files you want to edit into a sibling directory named Working. These examples assume Blender is on PATH. Pass `--blender /path/to/blender` to select an installation explicitly.

```sh
python3 -B Tools/release/render.py both ../Poses --proof --samples 3 --threads 2
python3 -B Tools/release/render.py Devourer ../Bite --masters ../Working --frames 114-128
python3 -B Tools/release/rebuild.py creatures ../NewBite --retake ../Bite
python3 -B Tools/release/package.py make ../NewBite/lostfactory ../NewBite/LostFactory.zip
```

The proof uses poses 1 and 25, including the lamps, map shadows and a relief exposure. The selected-pose route starts with the supplied plates and replaces only the requested poses. It checks the new compact reduction against the full renders. The JSON beside the output records which master produced each retake. Omitting the frame list renders all 280 poses for the chosen unit. Use **both** for both forms. A changed walk will also need a fresh native-size foot and bounds check. A redesigned face may need new recruit studies.

```sh
python3 -B Tools/release/render.py works ../ShedProof --proof --samples 2
python3 -B Tools/release/render.py works ../Shed --masters ../Working
python3 -B Tools/release/rebuild.py works ../NewShed --retake ../Shed
python3 -B Tools/release/package.py make ../NewShed/lostfactory ../NewShed/LostFactory.zip
```

The short dwelling proof renders one frame in each of the three views. A complete retake uses all 85 exposures. Use `--resume` with the same arguments to continue an interrupted render of unchanged sources. Use a fresh output after changing a master. A full rerender benefits from ample disk space and can take hours on CPU.

### Sound and film

The game mix uses eight cues per form and two shared valve sounds. The pitched metal, piston pulses, ground contact and vapour are synthesized from the source in **Tools/sprites/foley.py**. The holder's voice and the latch or release cue can play together. **Records/Sound** holds the timing notes. The longer stereo tracks in Film-sound accompany the presentation studies. The game overlay does not replace town music or add an ambient loop to another structure.

The studio film tools under Tools/art, Tools/works and Tools/blender are separate from the mod build. Some require FFmpeg and Open Image Denoise. The offline viewer and native DEFs can be rebuilt from the kit without those programs. Browser inspection uses a separate installation of Playwright with Chromium.

### Check the boarding and stowage

The DEFs and saved Blender projections are enough for the sequence sheet. The left column keeps the full game frame at 1×. Fixed crops track the lantern through the working shutters. Red represents a player flag. In Escalator-sequence.json, the **ride** follows the incoming lamp. The **rack** follows the previous load moving into the magazine. Frame indices in that file start at zero.

```sh
python3 -B Tools/art/landings.py ../../lostfactory/Content Records/Rigs ../Landings
python3 -B Tools/art/gameworks.py ../../lostfactory/Content ../Loops
```

The three inspection loops use all 30 base, 30 upgrade and 25 map frames decoded directly from those DEFs. Every frame is checked after the GIF is saved. Their 4.5-second cycle is a study speed. VCMI controls playback in the game. A neutral background shows the cutout and a red player flag marks the map version.

After structural edits, regenerate the two projection files first. **sight.py** checks the model against the mathematical path of the mechanism. Update the path in **Tools/works/elevator.py** too if you change the step travel.

```sh
blender -b ../Working/Gantry.blend --disable-autoexec --python-exit-code 1 -P Tools/works/sight.py -- ../Rays
blender -b ../Working/Gantry-Up.blend --disable-autoexec --python-exit-code 1 -P Tools/works/sight.py -- ../Rays
python3 -B Tools/art/landings.py ../NewShed/lostfactory/Content ../Rays ../NewLandings
```

### Earlier private studio reel

The instructions below document the 0.16.2 presentation files. The original HTML viewer, turntable media and standalone kit remain separate in the private Library. You need those files only to rebuild the earlier presentation. The unified showcase uses the camera plates and capture files described under [Reveal posters](#reveal-posters).

**Devourer-Start.html** is built from the installed sprites and sounds. **Devourer-Studio.html** is an offline viewer with 606 WebP images. The preview contains 97 paired turntable positions, 131 paired action poses played over 235 frames, 11 paired studio angles, 33 paired views of the pressure mechanisms, 30 paired frames of the escalator loop and one paired view of the buildings. You can also compare the two loading lines. Motion and Drive each let you hear either unit alone or the pair in stereo. The Gantry has its own stereo track. Use the Blender scenes or full-sized PNGs as the visual sources for new photos. The following example assumes that you put the separately downloaded studio HTML one directory above the extracted kit.

```sh
python3 -B Tools/studio/reframe.py split ../Devourer-Studio.html ../Photos --receipt Records/Tests/Studio.json
python3 -B Tools/studio/reframe.py pack ../Photos ../Copy.html --exact
```

For a retake, place an opaque square PNG next to a WebP using the same basename and dimensions, then run **pack** without **--exact** to a new output name. Each PNG replaces its counterpart. All unedited WebPs keep their compressed bytes. **Turntable** has 120 numbered angles per machine. **Motion** has 131 images per machine, named by Blender scene frame. The 235-frame cut reuses whole idle, walk and hold cycles. The player reports both the position in that cut and the scene frame. A retake of a repeated pose updates every occurrence. It leaves the timing unchanged. **Drives** holds 96 close-ups per unit. **Escalator** has every third frame of the 90-frame loading loop for each building. **Studio** and **Works** contain the inspection views. The replacement Gantry soundtrack must be nine seconds of 16-bit stereo PCM at 48 kHz. **Pressure-and-Steam.wav** takes 307,200 sample frames of 16-bit stereo PCM at 48 kHz. The player derives the two solo tracks from its left and right channels. The three Motion tracks take 345,450 sample frames of 16-bit PCM at 22.05 kHz. Use mono for each creature alone and stereo for the pair. These edits only change the Studio file.

If you change the movement itself, run both full clearance checks on the edited masters, replace the affected photographs and add **--fit ../Fit --masters ../Working** to the pack command. This refreshes the display using those Blender files' measured motion. A simple picture replacement keeps the previous motion readings.

```sh
python3 -B Tools/studio/reframe.py pack ../Photos ../Retake.html
python3 -B Tools/tests/gallery.py ../Retake.html ../Retake.json ../StudioCheck --chromium /path/to/chromium
```

### Follow the side mechanisms

In the Studio viewer, open **Drive** and choose **Inspect the drive cycle**. Drag either curve to move both cameras. The underlying measurements are sampled at half frames over two 24-frame idle cycles. Every 48 samples the crank completes one revolution. The offline preview uses 33 paired photographs from the 96-sample sequence. It retains both camera passes and the individual measurements for each displayed photograph.

The base curve shows the average local Z coordinate of eleven animated bubbles. The upgrade curve measures the displacement of **Slide.L** from **Gauge.L**, projected onto the slider axis. These are rig measurements in Blender units. Each graph uses its own scale. Neither height is a fluid pressure reading. The crank angle is in degrees. Both the near and far slides are recorded in **Records/Pressure**.

When reposing the pump, use **pressure_camera.py** to check the linkage and export its 97 samples, including the return to the first position. Keep the stereo waveform and the matching camera poses in sync when making a new cut. The **--chambers** option updates the curves from these measurements.

```sh
blender -b Masters/Devourer.blend --disable-autoexec --python-exit-code 1 -P Tools/blender/pressure_camera.py -- ../Drive --audit
blender -b Masters/Copperjaw.blend --disable-autoexec --python-exit-code 1 -P Tools/blender/pressure_camera.py -- ../Drive --audit
python3 -B Tools/studio/reframe.py pack ../Photos ../NewDrive.html --chambers ../Drive
```

### Print matching comparisons

With the individual Studio PNGs available in a sibling directory, these commands regenerate the paired sheets and the 30-second listening reel. Each comparison checks that the RGB pixels in both halves are identical to their source stills. The listening reel pairs the actual WAV cues with the decoded creature cels on a studio clock. For the client clock use the separate Hotseat proof.

```sh
python3 -B Tools/art/spreads.py ../Studio ../Prints Factory-Gold-Plan Factory-Gold-Reveal Two-Flanks
python3 -B Tools/art/soundstage.py ../../lostfactory/Content ../Studio ../Listening --film
```

To replace a motion track, edit **Motion-Devourer.wav**, **Motion-Copperjaw.wav** or **Motion-Pair.wav**. Preserve 345,450 frames at 22,050 Hz as signed 16-bit PCM, mono for the two solos and stereo for the pair. The pair uses separate signals for left and right, with a little crossfeed. The file **Steam-Works.wav** is a separate nine-second stereo loop at 48,000 Hz. Keep the filenames and sample counts intact. The game continues to use the individual cues from Content/Sounds.

Testing the rebuilt Studio HTML with gallery.py is optional. It uses Playwright and a Chromium executable to exercise the controls in an isolated offline page. The large studio reel and the separate owner-only game captures are outside both ZIPs.

### Edit the Factory puzzle

The complete picture is 592 × 544. Three independent pieces cover the 10,753 central pixels. The source uses zero-based indices. The jaw is PUZFAC42, the crane with the lantern PUZFAC44 and the rear chassis PUZFAC47. The street next to the chassis is PUZFAC40. The red shirt and raised hand in PUZFAC45 stay visible in front. The other two replacement files pair adjacent sections of architecture in PUZFAC32 and PUZFAC41. Their direct colour PNGs preserve all original swatches. The VCMI faction definition is unchanged.

**Tools/puzzle/art/Ink.png** is the large transparent drawing. **Street.png** holds just the background needed behind the machine. Edit these layers separately. Keep their canvas sizes and transparency. For a new illustration, the numerical arguments to `cut` set the left and top positions, fitted width and height, edge width, saturation and brightness. The cutter expects a single connected shape on each piece.

For a pixel rebuild, set `FACTORY` to your Factory 1.1.6 folder containing **content.zip**. The commands below extract just the local reference pieces into a new, private work directory. For an unpacked Factory installation, skip the extraction and point `stock` at the folder containing the 48 **PUZFAC** PNGs. These commands use C++17, SDL2, SDL2_image and zlib.

```sh
p=Tools/puzzle
d=../Puzzle-check
mkdir "$d"
unzip -q "$FACTORY/content.zip" 'Data/hota/factory/puzzle-map/PUZFAC*.png' -d "$d"
stock="$d/Data/hota/factory/puzzle-map"
g++ -std=c++17 -O2 "$p/room.cpp" -o "$d/room" -lSDL2_image -lSDL2
g++ -std=c++17 -O2 "$p/cut.cpp" -o "$d/cut" -lSDL2_image -lSDL2 -lz
"$d/room" "$stock" "$d/Baseline" < "$p/layout.txt"
"$d/cut" "$p/art/Ink.png" "$p/art/Street.png" "$d/Baseline.idx" "$d/Plate" 285 219 99 143 1.32 .975 1.085 "$stock/" < "$p/layout.txt"
"$d/room" "$stock" "$d/Plate" 0 "$d/Plate" < "$p/layout.txt"
g++ -std=c++17 -O2 "$p/segments.cpp" -o "$d/segments" -lSDL2_image -lSDL2 -lz
"$d/segments" "$d/Plate" "$d/Overlay" < "$p/layout.txt"
"$d/room" "$stock" "$d/Full" 0 "$d/Overlay" 3 < "$p/layout.txt"
"$d/room" "$stock" "$d/Last" 47 "$d/Overlay" 3 < "$p/layout.txt"
cmp "$d/Overlay/game.ids" "$d/Full.idx"
g++ -std=c++17 -O2 "$p/layers.cpp" -o "$d/layers" -lSDL2_image -lSDL2 -lz
"$d/layers" "$d/Full.png" "$d/Overlay/art.ids" "$d/Layers"
for file in "$d/Overlay"/PUZFAC*.png; do
    cmp "$file" "../../lostfactory/Content/Data/hota/factory/puzzle-map/${file##*/}"
done
```

The full check should show 322,048 covered pixels and zero overlaps. The layer export checks that all 50 shapes are connected. The owner's separate Copperjaw-Puzzle-Layers.zip includes these pieces in OpenRaster format for editing in Krita or GIMP. The last check shows the isolated final piece. Each optional enlargement is a nearest-neighbour inspection image. Keep the baseline and test outputs outside the mod. Only the six PNGs from **Overlay** belong in the package. The two ID maps are uncompressed 592 × 544, one unsigned byte per pixel in row order. **art.ids** labels the 50 illustrated shapes. **game.ids** assigns each pixel to one of 48 engine steps. In **segments.cpp**, change the deck and pivot curves to adjust the seam. The first pass locks the palette. The second pass moves the cut without recolouring the rest of the artwork.

For an exact reproduction of the separate private art files, continue in the same clean work directory. Put the downloaded board beside the extracted kit. The second command packages the layers. The last command reads the uncovered terrain from the board as data, without executing the HTML. It insists on an exact copy so an edited picture cannot inherit the test record. For new artwork, repeat the visit checks before publishing a new test record.

```sh
cp "$d/Full.png" "$d/Copperjaw-Puzzle.png"
python3 -B "$p/layerpack.py" "$d" Records/Tests/Obelisks-Shipping.json
python3 -B "$p/board.py" "$d" Records/Tests/Obelisks-Shipping.json ../Copperjaw-Puzzle.html
```

### Release checks

The package builder verifies the intended 152 paths and the fixed gameplay contract, including the 20% and 30% chances. It refuses test configurations and unexpected files. Edit provisional attack, defense, health, damage and AI scores directly in the working creatures.json. For a local probability experiment use the separate native test runner described in Testing.md. Keep a test copy out of the release folder. The mod ZIP has one top-level directory named lostfactory.


### Reveal posters

The paired artwork in [the gallery](../gallery) uses the packed production masters. The original rig actions are intact. Each new poster uses a pose based on frame 173 with independent changes to the hull, feet, crane, pendant and both jaws. Camera azimuth is 31° for the lunging Devourer and 67° for the open Copperjaw. The studio coordinates, lens, lamp projection, sample count and SHA-256 values are in `Records/Studio/*-chomp.json` and `*-predator.json`. The raw PNGs and the processed `*-Strike.png` files have transparent backgrounds.

Run the following in this directory. Zero samples performs the clearance check and skips the render. The optional flag writes a separate editable pose, leaving the master and its battle animation unchanged.

```sh
blender -b --factory-startup --disable-autoexec -t 2 Masters/Devourer.blend --python-exit-code 1 -P Tools/studio/poster.py -- ../Poses 0 2560 chomp --save-copy
blender -b --factory-startup --disable-autoexec -t 2 Masters/Copperjaw.blend --python-exit-code 1 -P Tools/studio/poster.py -- ../Poses 0 2560 predator --save-copy
```

Use 100 in place of 0 for a production render and omit `--save-copy` if the pose scene already exists. The camera pass uses Cycles with a fixed seed, adaptive sampling and a transparent film. ImageMagick 7 and Intel Open Image Denoise 2.5.1 can process each plate with the following commands. Set `OIDN` to the path of `oidnDenoise` if necessary.

```sh
bash Tools/studio/finish ../Poses/Devourer-chomp.png ../Poses/Devourer-Strike.png
bash Tools/studio/finish ../Poses/Copperjaw-predator.png ../Poses/Copperjaw-Strike.png
```

To assemble the posters in a working copy, put the matching camera JSON, raw PNGs and finished plates in `Records/Studio`. Run `python3 -B Tools/studio/show.py` with Python Playwright, Chromium at `/usr/bin/chromium` and Liberation fonts installed. The compositor runs offline. It reads the approved Glider typography, the two new camera plates and a small sample of exhaust from the older RGBA plates. It projects a soft bloom at the physical lamp and lays the exhaust behind the subject. The same run builds the text-free studio views and the comparison using the recruit window and live creature records. Replace the corresponding PNGs in `../../lostfactory/screenshots` when intentionally updating the gallery.
