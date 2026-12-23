# Walkthrough: from zero to a mod

A complete, hands-on guide. By the end you will have installed the mod stack, built
your own mod, and added a button to the game's main menu. Later sections build a
character, a map and an ability on the same foundation.

Each part ends with a **checkpoint** you can verify before moving on.

---

## Part 0 — Get the game running

**You need:** a legally purchased copy of *Soviet Jump Game* (Steam AppID
`1072710`), and a C# compiler (Mono `mcs`, or `dotnet`).

### 0.1 Install BepInEx 5

1. Download **BepInEx 5.4.x (x64)** for Windows.
2. Extract it into the game folder (next to `SovietJumpGame.exe`), so you have
   `BepInEx/`, `winhttp.dll`, `doorstop_config.ini`.
3. Run the game once. BepInEx creates `BepInEx/core/` and `BepInEx/LogOutput.log`.
4. Close the game.

### 0.2 Install the revival mods

The official servers are dead, so the unmodded game hangs on the login screen. Drop
the revival mods into `BepInEx/plugins/`:

```
BepInEx/plugins/SJG_API/SjgApi.dll
BepInEx/plugins/SJG_AuthBypass/SjgAuth.dll
BepInEx/plugins/SJG_ServerConnect/SjgServerConnect.dll   (optional, for online)
```

Get them from the releases of `soviet-jump-game-api`, `soviet-jump-game-auth` and
`soviet-jump-game-server-connect`.

### 0.3 Verify

Launch the game. It should skip the login and reach the **main menu**. Open
`BepInEx/LogOutput.log` and look for:

```
Soviet Jump Game API 1.1.0 (api v1) loaded.
Soviet Jump Game - Auth Bypass 2.0.0 loaded.
```

> **Checkpoint 0:** the game reaches the main menu, and the API line is in the log.

---

## Part 1 — Build your first mod

### 1.1 Make a project folder

```
my-mod/
  src/MyMod.cs
  build.sh
```

### 1.2 Write the plugin

`src/MyMod.cs`:

```csharp
using BepInEx;
using Sjg.Api;

[BepInPlugin("you.example.mymod", "My Mod", "1.0.0")]
[BepInDependency(SjgApi.PluginGuid)]
public class MyMod : SjgMod
{
    protected override void OnApiReady()
    {
        SjgApi.Info($"My Mod ready: {SjgApi.Game.MapNames.Count} maps, "
                  + $"{SjgApi.Game.AllSkins.Count} characters.");
    }
}
```

`SjgMod` is the API's base class. It gives you `OnLoad`, `OnApiReady`,
`OnLocalPlayerSpawned`, `OnRoundStart`, `OnRoundEnd` and `OnWallSpawn`.

### 1.3 Write `build.sh`

Same shape as the official mods — reference BepInEx, Harmony, the API and the
game's `Scripts.dll`:

```sh
#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
game="${1:-/path/to/Soviet Jump Game}"
managed="$game/SovietJumpGame_Data/Managed"
bepinex="$game/BepInEx/core"
out="$here/dist"; mkdir -p "$out"

mcs -target:library -optimize+ -out:"$out/MyMod.dll" \
  -r:"$bepinex/BepInEx.dll" -r:"$bepinex/0Harmony.dll" \
  -r:"$managed/UnityEngine.dll" -r:"$managed/UnityEngine.CoreModule.dll" \
  -r:"$managed/Scripts.dll" -r:"$managed/bolt.dll" \
  -r:"$managed/netstandard.dll" \
  -r:"$game/BepInEx/plugins/SJG_API/SjgApi.dll" \
  "$here/src/"*.cs
echo "built $out/MyMod.dll"
```

### 1.4 Build and install

```sh
chmod +x build.sh
./build.sh "/path/to/Soviet Jump Game"
mkdir -p "/path/to/Soviet Jump Game/BepInEx/plugins/MyMod"
cp dist/MyMod.dll "/path/to/Soviet Jump Game/BepInEx/plugins/MyMod/"
```

Launch the game and check the log:

```
My Mod ready: 4 maps, 57 characters.
```

> **Checkpoint 1:** your mod's line is in `LogOutput.log`.

---

## Part 2 — Walkthrough 1: add a button to the main menu

This is the worked example for the whole guide. The menu internals are explained
in [`MENU.md`](MENU.md); here we just build it.

### 2.1 What we are doing

The main menu entries are the `TitleMain` enum (`Matchmaking`, `Customize`, `Shop`,
`Options`, `Exit`, …). We will add a **15th** entry, "MY MOD", by:

1. telling the menu its category is one longer,
2. configuring the extra entry, and
3. cloning an existing button so it is visible.

### 2.2 Add the patches

Create `src/MenuPatches.cs`:

```csharp
using System.Linq;
using HarmonyLib;
using Sjg.Api;
using UnityEngine;

namespace MyMod
{
    internal static class MenuPatches
    {
        // 1. TitleMain is one entry longer now.
        [HarmonyPatch(typeof(OptionsMenu), "GetCategoryCountByCategory")]
        [HarmonyPostfix]
        static void Count_Postfix(OptionsMenu.Categories category, ref int __result)
        {
            if (category == OptionsMenu.Categories.TitleMain)
                __result += 1;
        }

        // 2. Configure the new entry and clone a button to show it.
        [HarmonyPatch(typeof(OptionsMenu), "PopulateMenuItems")]
        [HarmonyPostfix]
        static void Populate_Postfix(OptionsMenu __instance)
        {
            var list = OptionsMenu.MenuItems[OptionsMenu.Categories.TitleMain];
            var item = list[list.Count - 1];              // the new slot
            item.Style = OptionsMenu.MenuItem.ItemStyle.Button;
            item.TitleString = "MY MOD";
            item.CurrentButtonAction = () => SjgApi.Info("My Mod button pressed!");

            var template = __instance.TitleMainUI
                .GetComponentsInChildren<OptionsButton>(true)
                .FirstOrDefault(b => b.Category == OptionsMenu.Categories.TitleMain);
            if (template == null) return;

            var go  = Object.Instantiate(template.gameObject, template.transform.parent);
            go.name = "MyModButton";
            var btn = go.GetComponent<OptionsButton>();
            btn.Category       = OptionsMenu.Categories.TitleMain;
            btn.TitleMainIndex = (OptionsMenu.TitleMain)item.Index;

            var rt  = (RectTransform)btn.transform;
            var trt = (RectTransform)template.transform;
            rt.anchoredPosition = trt.anchoredPosition - new Vector2(0f, trt.sizeDelta.y);
        }
    }
}
```

### 2.3 Wire it up

Update `src/MyMod.cs` to patch on load:

```csharp
using BepInEx;
using HarmonyLib;
using Sjg.Api;

[BepInPlugin("you.example.mymod", "My Mod", "1.0.0")]
[BepInDependency(SjgApi.PluginGuid)]
public class MyMod : SjgMod
{
    protected override void OnLoad()
    {
        new Harmony("you.example.mymod").PatchAll(typeof(MyMod.MenuPatches));
    }
}
```

### 2.4 Build, install, test

```sh
./build.sh "/path/to/Soviet Jump Game"
cp dist/MyMod.dll "/path/to/Soviet Jump Game/BepInEx/plugins/MyMod/"
```

Launch the game. On the main menu you should see a **MY MOD** button. Select it and
check the log for `My Mod button pressed!`.

> **Checkpoint 2:** a new button appears and logs when pressed.

### 2.5 Make it open a panel

Replace the action with something real. To reuse an existing screen:

```csharp
item.CurrentButtonAction = () =>
{
    OptionsMenu.CurrentCategory = OptionsMenu.Categories.TitleCredits;
    OptionsMenu.CurrentMenuIndex = 0;
};
```

Or build your own uGUI panel and toggle it. `SjgApi.Events.Subscribe<MenuLoadedEvent>`
tells you the menu is up.

### 2.6 Tune the layout

Button positions are authored per resolution. If the clone overlaps, adjust
`rt.anchoredPosition` (e.g. offset by the template's height, or place it at the end
of the column). Test at 16:9 and 4:3.

---

## Part 3 — Walkthrough 2: add a character

The full art pipeline is in [`CHARACTERS.md`](CHARACTERS.md). The short version:

1. **Start from the game's own sheets.** Copy
   `examples/assets/game/skinny/` and rename `skinny_*` → `myguy_*`. Keep the
   sizes (32 px tall, width a multiple of 32).
2. **Repaint** the 32×32 cells, or convert free art (Kenney, CC0) with:
   ```sh
   python3 examples/tools/make_character_sheet.py \
       --name myguy --poses examples/assets/kenney/Player/Poses --out out/
   ```
3. **Build the skin** in Unity 2019.4.10f1: slice at 32×32, make the
   `AnimationClip`s, an `AnimatorOverrideController` per form, and a
   `PlayerSkinAsset` with a 32×32 palette. Pack an AssetBundle.
4. **Register it** at runtime:
   ```csharp
   protected override void OnLoad()
   {
       var bundle = SjgApi.Assets.Load("myguy.bundle");
       var skin   = bundle.LoadAsset<PlayerSkinAsset>("myguy");
       SjgApi.Content.RegisterCharacter(new CharacterDef {
           Id = "myguy", DisplayName = "My Guy", Skin = skin });
   }
   ```

> **Checkpoint 3:** your character appears in the customize screen.

---

## Part 4 — Walkthrough 3: add a map

See [`MAPS.md`](MAPS.md). A map is assembled from **biomes**:

1. Copy a biome tileset (`examples/assets/game/biomes/bunker_spritesheet.png`,
   256×128) and repaint the tiles, keeping the grid.
2. Rebuild the biome's `Tilemap`/prefab in Unity 2019.4.10f1 and pack an
   AssetBundle.
3. Register it:
   ```csharp
   SjgApi.Content.RegisterMap(new MapDef {
       Id = "mybunker", DisplayName = "My Bunker", SceneName = "My Bunker Scene" });
   ```
   For a whole new map, add the scene name to `TitleData.MapNames` (reflection) and
   load it with `BoltNetwork.LoadScene`.

> **Checkpoint 4:** your map loads in a practice match.

---

## Part 5 — Walkthrough 4: add an ability

See [`ABILITIES.md`](ABILITIES.md). Abilities are the game's powerups:

```csharp
protected override void OnApiReady()
{
    SjgApi.Content.RegisterAbility(new AbilityDef {
        Id = "speedboost", DisplayName = "Speed Boost",
        OnActivate   = m => { /* transform the PlayerMachine */ },
        OnDeactivate = m => { /* restore it */ },
    });
}
```

For a new *look*, reuse an existing `PlayerPowerup` and supply your own art/palette
(that is a character task). For new *behaviour*, hook `PlayerMachine` with Harmony
and keep it server-authoritative.

> **Checkpoint 5:** your ability activates in a round.

---

## Part 6 — Package & publish

See [`THUNDERSTORE.md`](THUNDERSTORE.md). A Thunderstore package is a zip with:

```
manifest.json      name, version, description, dependencies
icon.png           256x256
README.md
CHANGELOG.md
BepInEx/plugins/MyMod/MyMod.dll
```

`manifest.json` must list `BepInEx-BepInExPack-5.4.2100` and `SJG_API` (once the
index is live). Then upload to your index / r2modman.

> **Checkpoint 6:** the zip installs cleanly through r2modman.

---

## Troubleshooting

| Symptom | Likely cause |
| --- | --- |
| Mod not in `LogOutput.log` | DLL not under `BepInEx/plugins/`, or wrong target framework |
| `TypeLoadException` / missing `SjgApi` | the API isn't installed, or you didn't reference `SjgApi.dll` |
| Menu button missing | patch applied after `OptionsMenu.Awake`, or `TitleMainUI` null |
| Button overlaps another | `anchoredPosition` not adjusted for the resolution |
| Character invisible | sheet not 32 px tall / not a multiple of 32 wide |
| Bundle fails to load | built with the wrong Unity version (needs 2019.4.10f1) |

## Where to go next

- [`CREATING-MODS.md`](CREATING-MODS.md) — the reference breakdown
- [`API.md`](API.md) — the full API
- [`MENU.md`](MENU.md) — menu internals
- [`CHARACTERS.md`](CHARACTERS.md) / [`MAPS.md`](MAPS.md) / [`ABILITIES.md`](ABILITIES.md)
  / [`ASSETS.md`](ASSETS.md) — content
- The `REDACTED` repo — decompiled source and extracted assets
