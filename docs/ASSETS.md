# Assets

How *Soviet Jump Game* stores its art, how to look at the game's own assets, and
how to swap in your own.

> **Asset notice:** the game art shown below is the property of the game's rights
> holders, included **for documentation only** and **not** under this repo's MIT
> licence. Don't ship it in a mod. See [`../NOTICE.md`](../NOTICE.md).

## 1. Where the art lives

The game is a Unity 2019.4.10f1 build. All art is packed into the Unity asset
files under `SovietJumpGame_Data/`:

```
SovietJumpGame_Data/
  resources.assets
  sharedassets*.assets
  *.assets
```

Textures, sprites, animation clips and prefabs are Unity objects inside those
files. There is no loose `.png` art in the shipped build.

## 2. Reading the game's own assets

The extracted copies used throughout these docs live in
[`references/assets/game/`](../references/assets/game/):

```
references/assets/game/
  skinny/      35 sheets  - the default character
  gopnik/      35 sheets  - a second character
  matryoshka/  21 sheets  - a third
  biomes/      bunker_spritesheet.png (256x128), streets_spritesheet.png (128x128)
```

A `Texture2D` is the raw image; a `Sprite` is a rect slice of it. Here is one
character sheet and one biome tileset as they are stored in the build:

![skinny_run_small — a Texture2D, 192×32, upscaled 4x](images/skinny_run_small.png)

![bunker_spritesheet — a biome tileset, 256×128, upscaled 3x](images/bunker_spritesheet.png)

### Gallery

A few of the extracted assets, upscaled so they are readable. Each character is a
set of 32-px-tall horizontal sheets; each biome is a tileset; each powerup has a
pickup icon and (some) a player form.

| Asset | What it is |
| --- | --- |
| ![skinny_idle_small](images/skinny_idle_small.png) | `skinny_idle_small` — the default character's idle (6 frames) |
| ![gopnik_idle_small](images/gopnik_idle_small.png) | `gopnik_idle_small` — a second character |
| ![matryoshka_idle_medium](images/matryoshka_idle_medium.png) | `matryoshka_idle_medium` — a third, with a `medium` form |
| ![skinny_palette](images/skinny_palette.png) | `skinny_palette` — the 32×32 recolour palette |
| ![streets_spritesheet](images/streets_spritesheet.png) | `streets_spritesheet` — a biome tileset (128×128) |
| ![bunker_spritesheet](images/bunker_spritesheet.png) | `bunker_spritesheet` — a biome tileset (256×128) |
| ![tank_powerup](images/tank_powerup.png) | `tank_powerup` — the Tank powerup pickup icon |
| ![tank_idle](images/tank_idle.png) | `tank_idle` — the Tank powerup **form** (a 64-px-tall sheet) |
| ![bee_idle_small](images/bee_idle_small.png) | `bee_idle_small` — the Beehive powerup form |

Full sets live under [`references/assets/game/`](../references/assets/game/):
`skinny/`, `gopnik/`, `matryoshka/` (characters), `biomes/` (tilesets) and
`abilities/` (powerups, projectiles, forms).

They were pulled out with **UnityPy** (a pure-Python Unity asset reader). The
exporter works like this:

```python
import UnityPy
env = UnityPy.load("SovietJumpGame_Data")          # the whole data folder
for obj in env.objects:
    if obj.type.name == "Texture2D":
        d = obj.read()
        if d.m_Name.startswith("skinny"):          # filter by name
            d.image.save(f"out/{d.m_Name}.png")    # decode to PNG
```

Run it with:

```sh
uv run --with UnityPy python3 export_textures.py out/ skinny
```

`UnityPy` can also read `Sprite` rects, `AnimationClip`s and `MonoBehaviour`
fields, which is how the sheet sizes and the `PlayerSkinAsset` layout in
[`CHARACTERS.md`](CHARACTERS.md) were measured.

## 3. The asset types you will touch

| Unity type | What it is | Example in the game |
| --- | --- | --- |
| `Texture2D` | the raw image | `skinny_idle_small` (192×32) |
| `Sprite` | a rect slice of a texture | `skinny_idle_small_0` (32×32) |
| `AnimationClip` | a keyframed sprite sequence | `SkinnyIdle` |
| `AnimatorOverrideController` | swaps clips on a base controller | a skin's Small/Super controller |
| `ScriptableObject` | data asset | `PlayerSkinAsset`, `BiomeAsset` |
| `Prefab` / `GameObject` | scene objects | biome prefabs, player prefab |
| `Tilemap` | grid of tile sprites | biome platforms |

## 4. Swapping an asset

Every swap follows the same shape:

1. **Copy the game asset** as a template (keep its size and layout).
2. **Edit it** — repaint pixels, keep the grid/slice settings.
3. **Rebuild** it in Unity 2019.4.10f1 and pack it into an **AssetBundle**.
4. **Register** it at runtime through the API.

### Characters

See [`CHARACTERS.md`](CHARACTERS.md) — 32×32 horizontal sheets, one per animation
per form. The game's `skinny` sheets are the template.

### Maps / biomes

See [`MAPS.md`](MAPS.md) — biome tilesets (e.g. Bunker 256×128), sliced by the
`Tilemap`.

### Palettes

Characters and biomes are recoloured by a **32×32 palette texture** rather than by
separate art. To recolour without new sprites, replace the palette only.

## 5. Loading a bundle at runtime

```csharp
protected override void OnLoad()
{
    var bundle = SjgApi.Assets.Load("myassets.bundle");
    var skin   = bundle.LoadAsset<PlayerSkinAsset>("mycharacter");
    var tiles  = bundle.LoadAsset<Texture2D>("mybunker");
    SjgApi.Content.RegisterCharacter(new CharacterDef { Id = "mycharacter", Skin = skin });
}
```

`SjgApi.Assets.Load` wraps `AssetBundle.LoadFromFile` and keeps a handle so the
bundle is not unloaded while in use. Bundles must be built for **Unity
2019.4.10f1** — a bundle from another Unity version will not load.

## 6. Rules of thumb

- **Match the original dimensions and slice grid.** The game slices sprites by
  fixed rects; a different size breaks the animation.
- **Keep art palette-friendly.** Sprites are recoloured from a palette texture, so
  flat, readable tones work best.
- **One bundle per feature.** Ship your character/map as its own bundle so it can
  be loaded and unloaded independently.
- **Don't ship the game's own art.** The files in `references/assets/game/` are the
  game's property, included here **for documentation only**.
- **Credit CC0 sources** (like Kenney's pack in `references/assets/kenney/`) — it is
  not required, but it is polite.
