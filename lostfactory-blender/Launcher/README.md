# Local VCMI screenshot gallery

**Lost Factory** installs from one ZIP. The 16 promotional and battle PNGs are inside its `screenshots` directory, outside `Content`. The playable mod does not need a separate repository.

In VCMI 1.8 revision [4255aa3](https://github.com/vcmi/vcmi/blob/4255aa3/launcher/modManager/modstate.cpp#L88), the launcher reads the screenshot list from repository metadata. A direct ZIP import can therefore leave the **Screenshots** tab disabled. To enable it on a private installation, keep `gallery.json` in a fixed location. The separately provided `Lost-Factory-Gallery.json` is the same file.

1. Import the mod ZIP with **Game → Import files** and enable **Lost Factory**.
2. In **Settings**, enable the extra repository and enter the full local file URI. For example, a file in a Linux Downloads folder could be `file:///home/player/Downloads/Lost-Factory-Gallery.json`. Use your actual absolute path. Preserve any earlier extra repository setting if you will want to restore it.
3. In **Mods**, choose **Reload repositories**, then **Lost Factory → Screenshots**. Select an image to open the full preview. The arrows cycle through the list.

This local index describes the installed version. It has no package download URL and installs no additional mod. The cloud test used only this index. Extra repository slots can differ by launcher build. The [gallery folder](../gallery) also opens directly.

| Slots | Images |
|---|---|
| 1–2 | Glider and Sapper Glider without lettering |
| 3–7 | Glider and Sapper Glider in English and Russian, followed by the mine scene |
| 8–9 | Titled Devourer and Copperjaw reveals |
| 10–11 | The same camera poses without lettering |
| 12–16 | Devourer and Copperjaw in English and Russian, followed by all four in battle |

When changing versions, update the `availableMods.lostfactory` object from the [root manifest](../../mod.json). The file paths are relative to the mod root. Leave gallery-only movies, GIFs, comparisons and creator files in `lostfactory-blender/`, outside `Content/`.
