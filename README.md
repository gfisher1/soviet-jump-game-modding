# Soviet Jump Game — Modding

How to create mods for **Soviet Jump Game** (Steam AppID `1072710`). This repo is
the user-facing companion to the companion project: it explains the mod
stack, shows how to build and package a mod, and ships **agent skills** that walk a
coding agent through the whole workflow.

## The mod stack

```
BepInEx 5 (x64) + HarmonyX          the loader
   └─ SJG_API (SjgApi.dll)          the shared mod API — patches the game core
        ├─ SJG_AuthBypass            revives the game (auth bypass, offline play)
        │    └─ SJG_ServerConnect    connects to a self-hosted server
        └─ (your mod)                depends on SJG_API
```

Every mod depends on **SJG_API** and talks to the game through it, instead of
patching the game itself. That keeps mods from colliding.

## Quick start

1. **Install BepInEx 5** into the game folder.
2. **Drop the mods** into `BepInEx/plugins/` (`SjgApi.dll`, `SjgAuth.dll`,
   `SjgServerConnect.dll`, and yours).
3. **Write your mod** — see [`docs/CREATING-MODS.md`](docs/CREATING-MODS.md).
4. **Build** with `mcs` against the game's DLLs.
5. **Package** for Thunderstore — see [`docs/THUNDERSTORE.md`](docs/THUNDERSTORE.md).

## Docs

- [`docs/CREATING-MODS.md`](docs/CREATING-MODS.md) — the full breakdown
- [`docs/API.md`](docs/API.md) — using the SJG mod API
- [`docs/THUNDERSTORE.md`](docs/THUNDERSTORE.md) — packaging & publishing
- [`docs/EXAMPLES.md`](docs/EXAMPLES.md) — worked examples (menu, map, character, game mode)

## Skills

- `skills/sjg-modding` — the end-to-end "make a mod" workflow
- `skills/bepinex-harmony` — BepInEx 5 + HarmonyX basics
- `skills/thunderstore-packaging` — Thunderstore package format

## Related repos

- [`soviet-jump-game-api`](https://github.com/gfisher1/soviet-jump-game-api)
- [`soviet-jump-game-auth`](https://github.com/gfisher1/soviet-jump-game-auth)
- [`soviet-jump-game-server-connect`](https://github.com/gfisher1/soviet-jump-game-server-connect)
- [`REDACTED`](https://REDACTED/gfisher/REDACTED) (Gitea, private)

## License

MIT. Reverse-engineered for interoperability and preservation, using a legally purchased copy. No game assets included.
