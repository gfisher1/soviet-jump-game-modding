# Notice and licensing

This repository contains **two kinds of material** with **different licences**.
Please read this before redistributing anything here.

## 1. Code and documentation — MIT

Everything *we* wrote is MIT-licensed (see [`LICENSE`](LICENSE)):

- the documentation (`docs/`, this file's code samples, the `README`)
- the tools (`tools/`, `references/tools/`)
- the example mod source (`references/menu-button/src/`, `build.sh`)

You may use, modify and redistribute these freely under the terms of the MIT
licence.

## 2. Game assets — NOT MIT, all rights reserved

The following directories contain art taken from **Soviet Jump Game** itself:

```
references/assets/game/              the game's own extracted character sheets and biome tilesets
docs/images/                         upscaled previews of the above (derived from the game's art)
references/menu-button/screenshot.png
                                     a screenshot of the running game
```

These files are **the property of the game's developer/publisher**. They are
**not** covered by the MIT licence and are **not** free to reuse, redistribute or
ship in your own project.

They are included here **for documentation and interoperability only** — so the
guide can show you what a real sheet or tileset looks like and how to swap it. All
rights remain with the game's rights holders. If you are a rights holder and want
something removed, open an issue and it will be taken down.

**Do not ship these files inside a mod.** A Thunderstore package must contain only
your own art.

## 3. Kenney assets — CC0

`references/assets/kenney/` is Kenney's *Platformer Characters* pack, released under
**CC0** (public domain). See
[`references/assets/kenney/LICENSE-kenney.txt`](references/assets/kenney/LICENSE-kenney.txt).
These are free to use and ship.

## 4. How this project was made

Reverse-engineered for **interoperability and preservation**, using a legally
purchased copy of the game. Mods interact with the shipped binaries; no game
assets are distributed for gameplay use, only shown in the documentation as
reference.
