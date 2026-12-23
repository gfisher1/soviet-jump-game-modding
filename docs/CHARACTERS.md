# Characters & skins

This walks through how a character works in *Soviet Jump Game*, using the game's
**own extracted sprites** as the reference, then shows how to swap one out for your
own art.

The extracted game assets live in
[`examples/assets/game/`](../examples/assets/game/):

```
examples/assets/game/
  skinny/      <- the default character (35 sheets)
  gopnik/      <- a second character
  matryoshka/  <- a third
  biomes/      <- map tilesets (bunker, streets)
```

## 1. What a character is

A character is a **`PlayerSkinAsset`** (a Unity `ScriptableObject`):

| Field | What it is |
| --- | --- |
| `PlayfabItemId` | the id the game/economy uses to identify the skin |
| `SmallController` | `AnimatorOverrideController` — the **small** form animations |
| `SuperController` | `AnimatorOverrideController` — the **super** (powered-up) form |
| `SkinPalette` | a **32×32 palette texture** used to recolour the sprites |
| `DefaultPalette` | which palette row/index is the default |
| `HoldingArmsSprite`, `BattingArmsOverride`, `ThrowingArmsOverride` | arm art |
| `TankHat`, `IdleOverride`, `SmallIdleOverride` | extra art |
| `SkinSounds` | optional sound pack |

The game swaps `PlayerAnimator.runtimeAnimatorController` to the skin's controller
(`PlayerMachine.OnSkinIDValueChanged`) and recolours via
`CurrentPalette.paletteTexture = CurrentSkin.SkinPalette.texture`.

## 2. The sprite format (from the game's own files)

Open [`skinny_idle_small.png`](../examples/assets/game/skinny/skinny_idle_small.png)
— it is **192×32 pixels**, i.e. **6 frames of 32×32 laid out horizontally**:

<img src="../examples/assets/game/skinny/skinny_idle_small.png" alt="skinny_idle_small — 6 frames of 32×32" width="576">

```
skinny_idle_small.png   (192 x 32)
+----+----+----+----+----+----+
| 0  | 1  | 2  | 3  | 4  | 5  |     each cell = 32x32
+----+----+----+----+----+----+
```

Every character follows the same rule: **32 px tall, width a multiple of 32**, one
sheet per animation, per form. Real sizes from the game:

| Sheet | Size | Frames |
| --- | --- | --- |
| `skinny_idle_small.png` | 192×32 | 6 |
| `skinny_run_small.png` | 192×32 | 6 |
| `skinny_sprint_small.png` | 192×32 | 6 |
| `skinny_jump_small.png` | 64×32 | 2 |
| `skinny_duck_big.png` | 192×32 | 6 |
| `skinny_swim_small.png` | 96×32 | 3 |
| `skinny_turnrun_small.png` | 32×32 | 1 |
| `skinny_stunned_small.png` | 32×32 | 1 |
| `skinny_palette.png` | 32×32 | (palette) |

The naming convention is:

```
<character>_<animation>_<form>[_hold].png
   character : skinny, gopnik, matryoshka, ...
   animation : idle, run, sprint, jump, duck, swim, turnrun, stunned, ...
   form      : small | big          (the two power states)
   _hold     : optional variant used while carrying an item
```

So `gopnik_idle_small.png` is Gopnik's small-form idle, and
`skinny_run_big_hold.png` is Skinny's super-form run while holding something.

### The game's own sheets

Skinny's jump is just two frames; the palette is a single 32×32 cell:

<img src="../examples/assets/game/skinny/skinny_jump_small.png" alt="skinny_jump_small — 2 frames" width="256">

<img src="../examples/assets/game/skinny/skinny_palette.png" alt="skinny_palette — 32×32" width="128">

Other characters follow the exact same rule. Gopnik's idle and Matryoshka's idle:

<img src="../examples/assets/game/gopnik/gopnik_idle_small.png" alt="gopnik_idle_small — 6 frames" width="576">

<img src="../examples/assets/game/matryoshka/matryoshka_idle_medium.png" alt="matryoshka_idle_medium — 6 frames" width="576">

> Naming is not perfectly uniform. Skinny and Gopnik use
> `<char>_<anim>_<form>.png`; Matryoshka uses `<char>_<anim>_<form>.png` for its
> `medium`/`big` forms but `<char>_small_<anim>.png` for its small form, and has
> extra sheets (`_powerup`, `_spawn`, `_cap_particle`). Always check the character's
> own sheet list before assuming a name.

## 3. The palette

[`skinny_palette.png`](../examples/assets/game/skinny/skinny_palette.png) is a
**32×32 texture**. The character sprites are drawn in flat tones and the shader
recolours them from this palette (`CurrentPalette.paletteIndex` selects the row).
That is why the same sprite sheet can appear in many colours.

## 4. Swapping a character: replace `skinny`

Say you want your own character in place of Skinny. The game looks up the skin by
`PlayfabItemId`, so the cleanest swap is to **register a new `PlayerSkinAsset`**
built from your own sheets, using the game's files as the template.

### Step 1 — copy the game's sheets as a template

```sh
cp -r examples/assets/game/skinny mycharacter
cd mycharacter
for f in skinny_*; do mv "$f" "mycharacter_${f#skinny_}"; done
```

You now have `mycharacter_idle_small.png`, `mycharacter_run_small.png`, … — the
exact set the game expects.

### Step 2 — edit the pixels

Open each 192×32 sheet and repaint the 32×32 cells. Keep the sheet size and the
32×32 grid; only the pixels change. Do the same for the `_big` (super) sheets and
the `_palette.png`.

You can start from free art instead of repainting — see
[`examples/assets/kenney/`](../examples/assets/kenney/) (Kenney's CC0 Platformer
Characters) and the converter in
[`examples/tools/make_character_sheet.py`](../examples/tools/make_character_sheet.py).

### Step 3 — build the skin

In **Unity 2019.4.10f1** (the game's version):

1. Import the sheets; **Sprite Mode = Multiple**, slice at **32×32**.
2. Create an `AnimationClip` per animation from the sliced sprites.
3. Create an `AnimatorOverrideController` off the game's base player controller and
   override each clip with yours — one for Small, one for Super.
4. Create a `PlayerSkinAsset` referencing those controllers + your 32×32 palette.
5. Build an **AssetBundle**.

### Step 4 — register it at runtime

```csharp
protected override void OnLoad()
{
    var bundle = SjgApi.Assets.Load("mycharacter.bundle");
    var skin = bundle.LoadAsset<PlayerSkinAsset>("mycharacter");
    SjgApi.Content.RegisterCharacter(new CharacterDef {
        Id = "mycharacter", DisplayName = "My Character", Skin = skin
    });
}
```

The API adds it to the skin pool and the economy so the character shows up in the
selector.

## 5. Quick recolor (no new sprites)

If you only want a different colour, you don't need new sheets — replace the
32×32 `_palette.png` and register a `Palette` entry. See the auth mod's
`CharacterUnlock` for the runtime path.

## 6. Checklist

- [ ] Sheets are horizontal, **32 px tall**, width a multiple of 32.
- [ ] Both `_small` and `_big` forms present.
- [ ] A 32×32 `_palette.png`.
- [ ] `PlayerSkinAsset.PlayfabItemId` set and unique.
- [ ] Economy `Skin` + `Palette` registered so the UI lists it.
- [ ] AssetBundle built for Unity 2019.4.10f1.

## 7. Notes

- The extracted files in `examples/assets/game/` are the game's own art, included
  **for documentation only** — don't ship them inside a mod.
- `PlayerMachine` is ~400 KB of state machine; skin application is around
  `OnSkinIDValueChanged` / `SetPaletteBasedOnPowerup`.
