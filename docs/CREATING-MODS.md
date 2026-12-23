# Creating mods for Soviet Jump Game

A complete, start-to-finish breakdown.

## 0. What you need

- Your own legally purchased copy of **Soviet Jump Game** (Steam AppID `1072710`).
- **BepInEx 5 (x64)** installed into the game folder.
- A C# compiler — **Mono** (`mcs`) is what the official mods use; `dotnet`/Roslyn
  works too.
- The game's managed DLLs, which you reference when compiling:
  `SovietJumpGame_Data/Managed/` (notably `Scripts.dll`) and
  `BepInEx/core/` (`BepInEx.dll`, `0Harmony.dll`).

## 1. How mods load

BepInEx scans `BepInEx/plugins/*.dll` and instantiates every `BaseUnityPlugin`.
Harmony then applies your `[HarmonyPatch]`es. The game is **Unity 2019.4 Mono**, so
your plugin is ordinary managed .NET.

## 2. The layers

| Layer | What it is | You touch it? |
| --- | --- | --- |
| Game | `Scripts.dll` | read-only |
| **SJG_API** | shared API; owns the core patches | depend on it |
| Auth / ServerConnect | the revival mods | optional |
| **Your mod** | gameplay/content/UI | yes |

**Rule:** don't patch the game's core methods directly if the API already does.
Patch *your* logic and read state through `SjgApi.Game` / subscribe to `SjgApi.Events`.

## 3. Your first mod

```csharp
using BepInEx;
using Sjg.Api;

[BepInPlugin("you.example.hello", "Hello SJG", "1.0.0")]
public class HelloMod : SjgMod
{
    protected override void OnApiReady()
    {
        SjgApi.Info($"Hello! {SjgApi.Game.MapNames.Count} maps, "
                  + $"{SjgApi.Game.AllSkins.Count} characters.");
    }

    protected override void OnWallSpawn()
        => SjgApi.Info($"Wall spawned; grown={SjgApi.Game.WallUnitsGrown}.");
}
```

`SjgMod` gives you lifecycle hooks: `OnApiReady`, `OnLocalPlayerSpawned`,
`OnRoundStart`, `OnRoundEnd`, `OnWallSpawn`, plus `OnLoad` for setup.

## 4. Reading the game

`SjgApi.Game` (see [`API.md`](API.md)) exposes:

- **Round:** `InGym`, `InHub`, `RoundInProgress`, `ActivePlayers`, `TimeSinceRoundStart`
- **Wall:** `WallSpawned`, `WallUnitsGrown`, `WallUnitsGrownOffset`, `IsInsideWall(pos)`
- **Players:** `LocalPlayer`, `AllMachines`, `Humans`, `Bots`, `HumanCount`, `BotCount`
- **Characters:** `AllSkins`, `PublicSkins`, `EquippedSkinId`
- **Maps:** `MapNames`, `ActiveScene`
- **Menu:** `MenuActive`
- **Network:** `IsServer`, `IsClient`, `ConnectionCount`

## 5. Reacting to the game

```csharp
SjgApi.Events.Subscribe<RoundStartEvent>(_ => SjgApi.Info("round started"));
SjgApi.Events.Subscribe<WallSpawnEvent>(e => SjgApi.Info("wall: " + e.Wall));
```

The API raises `ApiReadyEvent`, `LocalPlayerSpawnedEvent`, `RoundStartEvent`,
`RoundEndEvent`, `WallSpawnEvent`, `MenuLoadedEvent`. You can publish your own event
types to talk to other mods.

## 6. Registering content

The API has registries for the things mods add:

```csharp
SjgApi.Content.RegisterCharacter(new CharacterDef { Id = "my_guy", DisplayName = "My Guy" });
SjgApi.Content.RegisterMap(new MapDef { Id = "my_map", SceneName = "My Scene" });
SjgApi.Content.RegisterAbility(new AbilityDef { Id = "dash", OnActivate = m => { /* ... */ } });
SjgApi.Content.RegisterGameMode(new GameModeDef { Id = "jump_only", OnStart = () => { /* ... */ } });
```

## 7. Patching the game yourself

When you must patch something the API doesn't cover, use Harmony — but keep it in
your own namespace and prefer prefixes that call the API:

```csharp
[HarmonyPatch(typeof(RoundManager), "GetTargetBotPlayerCount")]
static class BotPatch
{
    [HarmonyPostfix]
    static void Postfix(ref int __result) => __result = 7;
}
```

Decompile the exact method first (see the `REDACTED` repo) so you patch
the right signature.

## 8. Building

```sh
# build the API first (your mod references it)
cd soviet-jump-game-api && ./build.sh "/path/to/Soviet Jump Game"
cd ../your-mod && ./build.sh "/path/to/Soviet Jump Game"
# -> dist/YourMod.dll
```

The build script references `BepInEx.dll`, `0Harmony.dll`, `SjgApi.dll`, and the
game's `Scripts.dll` + friends. Copy the output into `BepInEx/plugins/`.

## 9. Packaging

See [`THUNDERSTORE.md`](THUNDERSTORE.md). In short: a zip with `manifest.json`,
`icon.png` (256×256), `README.md`, and your DLL under `BepInEx/plugins/`.

## 10. Testing

- Watch `BepInEx/LogOutput.log`.
- The dev console (unlocked by the auth mod) has commands like `sjg-servers`.
- Use **UnityExplorer** (BepInEx 5 Mono) to inspect live objects.

## 11. Ideas that map to the API

| Mod idea | Where to look |
| --- | --- |
| Split screen (local, up to 4) | `PlayerObjectRegistry`, `CameraMachine`, `Rewired` input |
| New abilities / character transforms | `PlayerMachine` (state machine), `PlayerSkinAsset`, `ContentRegistry.RegisterAbility` |
| "Jump game" mode (max height) | `RoundManager`, `PlayerMachine` movement, `ContentRegistry.RegisterGameMode` |
| New maps | `MatchScaleController`, `BiomeManager`, `TitleData.MapNames`, `ContentRegistry.RegisterMap` |
| Menu redesign | `OptionsMenu`, `TitleMenu`, `OptionsButton` (uGUI) |
| Steam multiplayer / rooms | `LobbyManager`, `EPB.Networking.Backend.SovietAPI` private-match endpoints |

## 12. Ground rules

- Reverse-engineer for interoperability only, with a legally purchased copy.
- Don't ship game assets.
- Prefer the API over patching the core; it keeps the ecosystem from breaking.
