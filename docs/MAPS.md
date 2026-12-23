# Maps & biomes

How a match's map is built in *Soviet Jump Game*, using the game's **own extracted
biome art** as the reference, then how to swap in your own.

> **Asset notice:** the game art shown below is the property of the game's rights
> holders, included **for documentation only** and **not** under this repo's MIT
> licence. Don't ship it in a mod. See [`../NOTICE.md`](../NOTICE.md).

The extracted biome tilesets are in
[`references/assets/game/biomes/`](../references/assets/game/biomes/):

```
bunker_spritesheet.png    256x128
streets_spritesheet.png   128x128
```

![bunker_spritesheet — 256×128, upscaled 3x](images/bunker_spritesheet.png)

![streets_spritesheet — 128×128, upscaled 3x](images/streets_spritesheet.png)

## 1. A "map" is assembled from biomes

There is no single fixed map scene. At match start,
`MatchScaleController.SetScale(playerCount)` picks a **scale** (1 / 2 / 4 / 6 / 8
biomes) from `PlayFabManager.TitleData.MatchSizes`, then activates the matching
**biomes** and wires them together with **`BiomeSplitter`s** (each has West/East
splitters and North/South pipes whose `Exit`s are linked so the map is traversable).

`BiomeManager` holds the biome graph (`AdjacentBiomeEast/West`, vertically adjacent
biomes) and `WorldBoundsLeft/Right`, `WorldWidth()`.

The biomes in the game are:

```
Streets, Sewers, Mountains, Bunker, Chernobyl, Ocean, Castle, Crypts,
MoonCity, MoonBoxingRing, MoonStation, MoonSurface, MoonWilderness,
BoxingRing, Hub, GymA..GymE, Undefined
```

Each biome is drawn from a **tileset** — that is what the extracted files above are.
`bunker_spritesheet.png` (256×128) and `streets_spritesheet.png` (128×128) are the
tile atlases the game slices into platforms, backgrounds and hazards for those
biomes.

## 2. How the tileset is used

A biome tileset is a grid of tiles. The game's `Tilemap` / `TilemapRenderer`
components (there are ~1093 tilemaps in the build) reference the sliced sprites,
and `BiomeAsset` / `BiomeData` describe the biome's layout, palette and adjacency.

```
bunker_spritesheet.png   (256 x 128)
+----+----+----+----+----+----+----+----+
|    |    |    |    |    |    |    |    |   tiles (e.g. 32x32) laid out in a grid,
+----+----+----+----+----+----+----+----+   sliced by the Unity Tilemap
|    |    |    |    |    |    |    |    |
+----+----+----+----+----+----+----+----+
```

The biome also has a **palette** (`BiomePaletteShiftManager`, `bg palette map a`
textures) so the same tileset can render in different colour schemes per map.

## 3. Loading a map

- **Local / practice:** `BoltLauncher.StartServer(endpoint, mapName)` then
  `BoltNetwork.LoadScene(mapName)`.
- **Headless server:** `Bolt.Samples.HeadlessServer.HeadlessServerManager` loads
  `TitleData.MapNames[MapIndex]` and calls `BoltMatchmaking.CreateSession`.
- `TitleData.MapNames` (revival default):
  `["Soviet Jump Game Map A", "Soviet Jump Game Map B", "Soviet Jump Game Map Moon", "Soviet Jump Game Tutorial"]`.

## 4. Swapping a biome: replace `Bunker`

Say you want your own art for the Bunker biome. The game references the tileset by
asset, so the swap is: **re-slice the same atlas with your own tiles**, then rebuild
the biome's AssetBundle.

> **Verified in-game:** repainting a biome tileset changes the map. Recolouring the
> biome spritesheets changes the platforms in the running game — see the before/after
> in [`WALKTHROUGH.md`](WALKTHROUGH.md#part-4--walkthrough-3-add-a-map).

### Step 1 — copy the game's tileset as a template

```sh
cp references/assets/game/biomes/bunker_spritesheet.png mybunker.png
```

Keep the **256×128** size and the same tile grid so the existing `Tilemap` slices
still line up.

### Step 2 — edit the tiles

Repaint the tiles in place. If you change the tile size you must also update the
slice settings and the `Tilemap` cell size.

### Step 3 — build and register

In Unity 2019.4.10f1: import `mybunker.png` (**Sprite Mode = Multiple**, slice to
match), rebuild the biome's `Tilemap`/prefab, and build an AssetBundle. Then:

```csharp
protected override void OnLoad()
{
    SjgApi.Content.RegisterMap(new MapDef {
        Id = "mybunker", DisplayName = "My Bunker", SceneName = "My Bunker Scene"
    });
}
```

### A whole new map

A full new map is a **new scene** (plus its biomes/splitters/pipes prefabs), added
to `TitleData.MapNames` (reflection on `PlayFabManager.TitleData`) and loaded with
`BoltNetwork.LoadScene`. Because maps are assembled from biomes, the simpler route
is usually a new **biome set / layout** rather than a whole scene.

## 5. Checklist

- [ ] Tileset keeps the original dimensions and tile grid (e.g. 256×128 for Bunker).
- [ ] Slice settings match the original.
- [ ] Biome palette updated if you changed colours.
- [ ] AssetBundle built for Unity 2019.4.10f1.
- [ ] Map registered (`ContentRegistry.RegisterMap`) or added to `TitleData.MapNames`.

## 6. Notes

- The extracted files in `references/assets/game/` are the game's own art, included
  **for documentation only** — don't ship them inside a mod.
- `MatchScaleController` is the piece that decides which biomes are active; a custom
  map mod will likely hook it.
