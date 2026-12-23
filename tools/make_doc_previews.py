"""Generate upscaled previews of the game's sprite sheets for the docs.

The real sheets are 32 px tall (e.g. skinny_idle_small.png is 192x32), which is
unreadable at 1:1 in a markdown viewer. This makes nearest-neighbour upscales in
docs/images/ so the documentation can show the art clearly.

Run:  uv run --with Pillow python3 tools/make_doc_previews.py
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "references", "assets", "game")
KENNEY = os.path.join(ROOT, "references", "assets", "kenney")
OUT = os.path.join(ROOT, "docs", "images")

# (source path, output name, integer scale)
JOBS = [
    (f"{GAME}/skinny/skinny_idle_small.png",     "skinny_idle_small.png",     4),
    (f"{GAME}/skinny/skinny_run_small.png",      "skinny_run_small.png",      4),
    (f"{GAME}/skinny/skinny_jump_small.png",     "skinny_jump_small.png",     4),
    (f"{GAME}/skinny/skinny_palette.png",        "skinny_palette.png",        8),
    (f"{GAME}/gopnik/gopnik_idle_small.png",     "gopnik_idle_small.png",     4),
    (f"{GAME}/matryoshka/matryoshka_idle_medium.png", "matryoshka_idle_medium.png", 4),
    (f"{GAME}/biomes/bunker_spritesheet.png",    "bunker_spritesheet.png",    3),
    (f"{GAME}/biomes/streets_spritesheet.png",   "streets_spritesheet.png",   3),
    (f"{KENNEY}/Player/Poses/player_idle.png",   "kenney_player_idle.png",    1),
    (f"{KENNEY}/Player/Poses/player_walk1.png",  "kenney_player_walk1.png",   1),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for src, name, scale in JOBS:
        if not os.path.exists(src):
            print(f"  ! missing {src}")
            continue
        img = Image.open(src).convert("RGBA")
        big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        dst = os.path.join(OUT, name)
        big.save(dst)
        print(f"  + {name}  {img.width}x{img.height} -> {big.width}x{big.height}")


if __name__ == "__main__":
    main()
