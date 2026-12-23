# Thunderstore packaging

Thunderstore packages are **zip files**. For r2modmanPlus / Gale / Thunderstore Mod
Manager to install them, the layout and manifest must be exact.

## Required files (at the root of the zip)

| File | Notes |
| --- | --- |
| `manifest.json` | metadata (see below) |
| `icon.png` | **256×256** PNG |
| `README.md` | rendered on the package page |
| `CHANGELOG.md` | optional |

## `manifest.json`

```json
{
  "name": "SJG_MyMod",
  "version_number": "1.0.0",
  "website_url": "https://github.com/gfisher1/soviet-jump-game-mymod",
  "description": "One line, max 250 chars.",
  "dependencies": [
    "BepInEx-BepInExPack-5.4.2100",
    "gfisher-SJG_API-1.0.0"
  ]
}
```

- `name` — no spaces; `a-z A-Z 0-9 _` only. Becomes part of the package id and
  **cannot change** without a new package.
- `version_number` — semver `Major.Minor.Patch`.
- `dependencies` — `Namespace-PackageName-Version`. Every BepInEx mod must depend on
  the BepInEx pack; SJG mods also depend on `gfisher-SJG_API`.

## Where files go (BepInEx games)

Thunderstore's mod manager routes files by their folder inside the zip. Put your DLL
under **`BepInEx/plugins/`** (the `BepInEx/` prefix may be omitted):

```
manifest.json
icon.png
README.md
CHANGELOG.md
BepInEx/plugins/
  MyMod/
    MyMod.dll
```

## Build a package

```sh
mkdir -p pkg/BepInEx/plugins/MyMod
cp thunderstore/manifest.json thunderstore/icon.png thunderstore/README.md \
   thunderstore/CHANGELOG.md pkg/
cp dist/MyMod.dll pkg/BepInEx/plugins/MyMod/
cd pkg && zip -r ../MyMod-1.0.0.zip . && cd ..
# -> MyMod-1.0.0.zip  (upload this)
```

## Publishing

Soviet Jump Game has **no public Thunderstore community** yet, so the mods are
packaged in this format and can be:

1. **Self-hosted** — served from a Thunderstore-compatible index you control
   (the official backend is `thunderstore-io/Thunderstore`; a static index also
   works). `tcli` accepts a custom repository.
2. **Requested** — post in Thunderstore's Discord `#game-requests` to have a
   community created; once it exists, upload via
   [thunderstore.io/package/create](https://thunderstore.io/package/create/) or
   `tcli publish`.

### tcli

```sh
export TCLI_AUTH_TOKEN="<service-account-token>"
tcli build --config-path thunderstore.toml
tcli publish --config-path thunderstore.toml
```

See the Thunderstore wiki: *Creating a package*, *Packaging your mods*, *Adding a
new game*.
