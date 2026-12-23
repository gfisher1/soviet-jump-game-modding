# The SJG mod API

Reference for `SjgApi.dll` (GUID `games.gfi.sjg.api`). Your mod declares:

```csharp
[BepInDependency(SjgApi.PluginGuid)]
```

and derives from `SjgMod`.

## `SjgMod`

```csharp
protected virtual void OnLoad() { }              // one-time setup (config, etc.)
protected virtual void OnApiReady() { }          // API loaded, game at the menu
protected virtual void OnLocalPlayerSpawned() { }
protected virtual void OnRoundStart() { }
protected virtual void OnRoundEnd() { }
protected virtual void OnWallSpawn() { }
```

## `SjgApi`

| Member | Type | Notes |
| --- | --- | --- |
| `SjgApi.Plugin` | `SjgApiPlugin` | the BepInEx plugin (coroutines, config) |
| `SjgApi.Log` | `ManualLogSource` | shared log |
| `SjgApi.Game` | `GameApi` | live game accessors |
| `SjgApi.Events` | `EventBus` | subscribe / publish |
| `SjgApi.Content` | `ContentRegistry` | register content |
| `SjgApi.Ready` | `bool` | API finished loading |
| `SjgApi.Info/Warn/Error` | | log helpers |

## `GameApi` (`SjgApi.Game`)

**Round** `Round`, `InGym`, `InHub`, `RoundInProgress`, `ActivePlayers`,
`TimeSinceRoundStart`, `MaximumMatchLength`

**Wall** `Wall`, `WallSpawned`, `WallUnitsGrown`, `WallUnitsGrownOffset` (get/set),
`IsInsideWall(Vector3)`

**Players** `LocalPlayer`, `AllMachines`, `Humans`, `Bots`, `HumanCount`, `BotCount`

**Characters** `AllSkins`, `PublicSkins`, `EquippedSkinId` (get/set)

**Maps** `MapNames`, `ActiveScene`

**Menu** `MenuActive` (get/set)

**Network** `IsServer`, `IsClient`, `IsRunning`, `ConnectionCount`

## `EventBus` (`SjgApi.Events`)

```csharp
SjgApi.Events.Subscribe<RoundStartEvent>(_ => { ... });
SjgApi.Events.Publish(new MyEvent());
```

Built-in events: `ApiReadyEvent`, `LocalPlayerSpawnedEvent`, `RoundStartEvent`,
`RoundEndEvent`, `WallSpawnEvent`, `MenuLoadedEvent`. Define your own by deriving
from `SjgEvent`.

## `ContentRegistry` (`SjgApi.Content`)

```csharp
SjgApi.Content.RegisterCharacter(CharacterDef);
SjgApi.Content.RegisterMap(MapDef);
SjgApi.Content.RegisterAbility(AbilityDef);
SjgApi.Content.RegisterGameMode(GameModeDef);
```

Registries are `Dictionary<string, …>` keyed by `Id`. Registration is idempotent.

## `ReflectionHelper` (`Sjg.Api.ReflectionHelper`)

`Field`, `Property`, `Method`, `GetFieldValue`, `SetFieldValue`, `FindType` — for the
game's private members (e.g. `PlayFabEconomy._items`, `SovietAPI.BASE_API_URL`).

## Versioning

`SjgApi.ApiVersion` is the API contract version. Require a minimum in your mod:

```csharp
if (SjgApi.ApiVersion < 1) { SjgApi.Error("API too old"); return; }
```
