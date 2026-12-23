---
name: thunderstore-packaging
description: Package a mod for Thunderstore (r2modmanPlus / Gale / Thunderstore Mod Manager) — manifest.json, 256x256 icon, README, and the BepInEx folder layout. Use when preparing a mod zip or publishing.
---

# Thunderstore packaging

## The zip

At the **root** of the zip:

```
manifest.json
icon.png          # exactly 256x256
README.md
CHANGELOG.md      # optional
BepInEx/plugins/<ModName>/<Mod>.dll
```

The mod manager routes files by their folder; `BepInEx/plugins/` is where plugin
DLLs go. (The `BepInEx/` prefix may be omitted.)

## manifest.json

```json
{
  "name": "SJG_MyMod",
  "version_number": "1.0.0",
  "website_url": "https://github.com/gfisher1/soviet-jump-game-mymod",
  "description": "One line, <= 250 chars.",
  "dependencies": [
    "BepInEx-BepInExPack-5.4.2100",
    "gfisher-SJG_API-1.0.0"
  ]
}
```

- `name`: `a-z A-Z 0-9 _` only, no spaces. Part of the package id — **immutable**.
- `version_number`: semver.
- `dependencies`: `Namespace-PackageName-Version`.

## Build the zip

```sh
mkdir -p pkg/BepInEx/plugins/MyMod
cp thunderstore/manifest.json thunderstore/icon.png thunderstore/README.md thunderstore/CHANGELOG.md pkg/
cp dist/MyMod.dll pkg/BepInEx/plugins/MyMod/
( cd pkg && zip -r ../MyMod-1.0.0.zip . )
```

## Icon

Must be a **256×256 PNG**. Generate one if you don't have art.

## Publishing

- **No SJG community on Thunderstore yet.** Either self-host a
  Thunderstore-compatible index, or request a community in Thunderstore's Discord
  `#game-requests`.
- With a community: upload at thunderstore.io/package/create, or use `tcli`:

```sh
export TCLI_AUTH_TOKEN="<service-account-token>"
tcli build --config-path thunderstore.toml
tcli publish --config-path thunderstore.toml
```

## Checklist

- [ ] `manifest.json` valid JSON, name has no spaces, version is semver
- [ ] `icon.png` is exactly 256×256
- [ ] `README.md` present
- [ ] DLL under `BepInEx/plugins/`
- [ ] `dependencies` includes the BepInEx pack and `gfisher-SJG_API`
