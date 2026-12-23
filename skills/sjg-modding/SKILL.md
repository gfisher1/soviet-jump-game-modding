---
name: sjg-modding
description: Create a mod for Soviet Jump Game — set up a BepInEx 5 plugin against the SJG mod API, build it with mcs against the game's DLLs, and package it for Thunderstore. Use when writing or building any SJG mod.
---

# Making a Soviet Jump Game mod

## Prerequisites

- A legally purchased copy of the game + **BepInEx 5 (x64)** installed.
- The game's managed DLLs at `<game>/SovietJumpGame_Data/Managed/` and BepInEx at
  `<game>/BepInEx/core/`.
- `mcs` (Mono) — available in the `sjg-re` toolbox.
- The **SJG API** built (`soviet-jump-game-api/dist/SjgApi.dll`).

## 1. Scaffold

```
my-mod/
  src/MyMod.cs
  thunderstore/{manifest.json,icon.png,README.md,CHANGELOG.md}
  build.sh
  README.md
  LICENSE
```

`build.sh` references: `BepInEx.dll`, `0Harmony.dll`, `SjgApi.dll`, and the game's
`Scripts.dll`, `bolt.dll`, `bolt.user.dll`, `udpkit.common.dll`, `PlayFab.dll`,
`UnityEngine*.dll`, `netstandard.dll`, `Newtonsoft.Json.dll`, `Sirenix.*.dll`,
`UniRx.Async.dll`.

## 2. Write the plugin

```csharp
using BepInEx;
using Sjg.Api;

[BepInPlugin("you.example.mymod", "My Mod", "1.0.0")]
[BepInDependency(SjgApi.PluginGuid)]
public class MyMod : SjgMod
{
    protected override void OnApiReady() => SjgApi.Info("ready");
}
```

Use `SjgApi.Game`, `SjgApi.Events`, `SjgApi.Content`. Only patch the game directly
when the API doesn't cover it — and decompile the exact method first.

## 3. Build

```sh
./build.sh "/path/to/Soviet Jump Game"   # -> dist/MyMod.dll
cp dist/MyMod.dll "<game>/BepInEx/plugins/"
```

## 4. Test

Run the game, watch `BepInEx/LogOutput.log`. Use the dev console and UnityExplorer.

## 5. Package

See the `thunderstore-packaging` skill. Zip with `manifest.json`, `icon.png`
(256×256), `README.md`, and the DLL under `BepInEx/plugins/`.

## Adding to the menu

The main menu is the `menu` scene, driven by `TitleMenu` + `OptionsMenu`. Entries
are `MenuItem`s in `OptionsMenu.MenuItems`, one per `TitleMain` enum value, shown by
scene-placed `OptionsButton`s. To add one: postfix `GetCategoryCountByCategory`
(+1 for `TitleMain`), postfix `PopulateMenuItems` to configure the new item, and
clone an existing `OptionsButton` with `TitleMainIndex = <new index>`. Full code in
`docs/MENU.md`.

## Conventions

- Depend on `SjgApi` (and the auth mod if you need the game to run at all).
- One DLL per mod, one `[BepInPlugin]` GUID.
- Keep reflection targets named in one place.
- Don't ship game assets.
