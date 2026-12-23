# Soviet Jump Game — Modding

How to create mods for **Soviet Jump Game** (Steam AppID `1072710`). This repo is
the user-facing companion to the companion project: it explains the mod
stack, shows how to build and package a mod, and ships **agent skills** that walk a
coding agent through the whole workflow.

> **Licensing:** our code and docs are **MIT**; the game's own assets shown in the
> documentation (`examples/assets/game/`, `docs/images/`) are **not** — they are the
> game's property, included for documentation only. See [`NOTICE.md`](NOTICE.md).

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
3. **Follow the walkthrough** — [`docs/WALKTHROUGH.md`](docs/WALKTHROUGH.md) takes
   you from zero to a working mod, starting with a button in the main menu.
4. **Package** for Thunderstore — see [`docs/THUNDERSTORE.md`](docs/THUNDERSTORE.md).

## What it looks like

The walkthrough's first mod adds a **MY MOD** button to the main menu (verified
in-game):

![The MY MOD button added to the main menu](examples/menu-button/screenshot.png)

The docs use the game's own extracted art. A character is a set of 32-px-tall
horizontal sheets (shown upscaled):

![skinny_idle_small — the default character's idle](docs/images/skinny_idle_small.png)

![gopnik_idle_small — a second character](docs/images/gopnik_idle_small.png)

And a map is a biome tileset:

![streets_spritesheet — a biome tileset](docs/images/streets_spritesheet.png)

Both can be swapped out — confirmed in-game (before / after):

![character replacement](docs/images/character_swap.png)

![map replacement](docs/images/map_swap.png)

## Docs

- [`docs/WALKTHROUGH.md`](docs/WALKTHROUGH.md) — **start here**: step-by-step, zero to a mod
- [`docs/CREATING-MODS.md`](docs/CREATING-MODS.md) — the reference breakdown
- [`docs/API.md`](docs/API.md) — using the SJG mod API
- [`docs/MENU.md`](docs/MENU.md) — adding to the main menu
- [`docs/ASSETS.md`](docs/ASSETS.md) — the game's assets, and how to swap them
- [`docs/CHARACTERS.md`](docs/CHARACTERS.md) — characters & skins (sprite format)
- [`docs/MAPS.md`](docs/MAPS.md) — maps & biomes (tilesets)
- [`docs/ABILITIES.md`](docs/ABILITIES.md) — abilities & powerups
- [`docs/THUNDERSTORE.md`](docs/THUNDERSTORE.md) — packaging & publishing
- [`docs/EXAMPLES.md`](docs/EXAMPLES.md) — worked examples (menu, map, character, game mode)

## Example assets

- [`examples/assets/game/`](examples/assets/game/) — the game's own extracted
  sprites/tilesets, used **for documentation only**
  - `skinny/`, `gopnik/`, `matryoshka/` — character sheets
  - `biomes/` — biome tilesets
  - `abilities/` — powerup pickups, projectiles and charge art
- [`examples/assets/kenney/`](examples/assets/kenney/) — Kenney's CC0 Platformer
  Characters, as source art to build your own
- [`examples/tools/make_character_sheet.py`](examples/tools/make_character_sheet.py)
  — converts individual poses into the game's 32×32 sprite sheets
- [`examples/menu-button/`](examples/menu-button/) — a complete, **verified** mod
  that adds a "MY MOD" button to the main menu (with a screenshot)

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

The **code and documentation** in this repo are **MIT** (see [`LICENSE`](LICENSE)).

The **game's own assets** shown in the docs (`examples/assets/game/`,
`docs/images/`, the screenshot) are **not** MIT — they belong to the game's rights
holders and are included **for documentation only**. See [`NOTICE.md`](NOTICE.md).
The Kenney art under `examples/assets/kenney/` is **CC0**.

Reverse-engineered for interoperability and preservation, using a legally purchased copy. **Do not ship game assets inside a
mod.**
