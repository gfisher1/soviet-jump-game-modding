# Worked examples

Sketches for the mods on the roadmap. These show which systems each one touches.

## Menu redesign

The menu is uGUI (`OptionsMenu`, `TitleMenu`, `OptionsButton`). To restyle:

```csharp
protected override void OnApiReady()
{
    SjgApi.Events.Subscribe<MenuLoadedEvent>(_ => Restyle());
}

private void Restyle()
{
    // find the title menu buttons and swap sprites/fonts/colors
    foreach (var b in UnityEngine.Object.FindObjectsOfType<OptionsButton>())
    {
        // b.GetComponent<Image>().sprite = ...;
    }
}
```

Design the look first with the OpenDesign design skills, then apply it to the uGUI
prefabs.

## New map

Maps are assembled from biomes by `MatchScaleController.SetScale`. A simple "new map"
is a new biome layout; a full one is a new scene.

```csharp
protected override void OnLoad()
{
    SjgApi.Content.RegisterMap(new MapDef { Id = "my_map", DisplayName = "My Map", SceneName = "My Map Scene" });
}
```

To make it loadable you also need the scene reachable — add it to
`TitleData.MapNames` (reflection on `PlayFabManager.TitleData`) and load it with
`BoltNetwork.LoadScene`.

## New character

A character is a `PlayerSkinAsset` (animator overrides + palette sprite) plus an
economy `Skin`/`Palette` entry so the UI lists it.

```csharp
protected override void OnApiReady()
{
    SjgApi.Content.RegisterCharacter(new CharacterDef { Id = "my_guy", DisplayName = "My Guy" });
    // then add a Skin + Palette to PlayFabEconomy._items (see the auth mod's CharacterUnlock)
}
```

Extracting/authoring the `PlayerSkinAsset` is the hard part — see the RE repo's
`docs/CHARACTERS.md` and the AssetRipper workflow.

## New ability / transform

Abilities hook the player state machine (`PlayerMachine`).

```csharp
protected override void OnLoad()
{
    SjgApi.Content.RegisterAbility(new AbilityDef
    {
        Id = "dash",
        DisplayName = "Dash",
        OnActivate = m => { /* m.transform.position += ...; */ }
    });
}
```

## "Jump game" mode (max height)

```csharp
protected override void OnLoad()
{
    SjgApi.Content.RegisterGameMode(new GameModeDef
    {
        Id = "jump_only",
        DisplayName = "Jump Game",
        OnStart = () => SjgApi.Info("jump-only mode started")
    });
}

protected override void OnRoundStart()
{
    // track each player's max height; end the round when everyone has landed
}
```

## Split screen (local, up to 4)

Split screen needs multiple local players and cameras. Look at
`PlayerObjectRegistry`, `CameraMachine`, and the Rewired input (`GameInputManager`)
to spawn up to 4 local players and split the viewport.

## Steam multiplayer / rooms

Restore the room flow by making `LobbyManager` run and pointing its private-match
calls at the self-hosted backend (`/server/private/create`,
`/server/private/connect/{code}`). See the RE repo's `docs/STEAM.md`.
