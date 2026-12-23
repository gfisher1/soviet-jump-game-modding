#!/usr/bin/env python3
"""Convert individual character poses into Soviet Jump Game sprite sheets.

The game expects, per character, a set of **horizontal sprite sheets** that are
32 px tall and a multiple of 32 px wide (one 32x32 cell per frame), named:

    <name>_<anim>_<form>[_hold].png

This script turns a folder of individual pose PNGs (e.g. Kenney's CC0
"Platformer Characters" pack, which ships one file per pose) into those sheets.

Example
-------
    python3 references/tools/make_character_sheet.py \
        --name myguy \
        --poses references/assets/kenney/Player/Poses \
        --out out/

    # -> out/myguy_idle_small.png, out/myguy_run_small.png, ...

Requires Pillow:  uv run --with Pillow python3 make_character_sheet.py ...

Pose files are matched by their basename without extension.  Any pose that is
missing is skipped; if an animation ends up with no frames it is not written.
"""

import argparse
import os
import sys

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("Pillow is required:  uv run --with Pillow python3 make_character_sheet.py ...")

# 32x32 px per frame, as measured from the retail game (see docs/CHARACTERS.md).
FRAME = 32

# animation -> (kenney pose basenames, target frame count)
# Poses are cycled to reach the target count, so 2 walk poses still give a
# 6-frame run sheet like the game's own skinny_run_small.png.
ANIMATIONS = {
    "idle":    (["idle", "stand"], 6),
    "run":     (["walk1", "walk2"], 6),
    "sprint":  (["walk1", "walk2"], 6),
    "jump":    (["jump", "fall"], 2),
    "duck":    (["duck", "slide"], 6),
    "swim":    (["swim1", "swim2"], 3),
    "turnrun": (["skid"], 1),
    "stunned": (["hurt"], 1),
    "hold":    (["hold1", "hold2"], 6),
}


def detect_prefix(poses_dir):
    """Guess the shared filename prefix, e.g. ``player`` for player_idle.png."""
    from collections import Counter
    c = Counter()
    for fn in os.listdir(poses_dir):
        if fn.lower().endswith(".png") and "_" in fn:
            c[fn.split("_", 1)[0]] += 1
    return c.most_common(1)[0][0] if c else None


def load_poses(poses_dir, prefix):
    """Return {basename: PIL.Image} for every PNG in poses_dir.

    Kenney files are named like ``player_idle.png``; the leading ``<prefix>_``
    is stripped so poses can be looked up as ``idle``.
    """
    poses = {}
    for fn in sorted(os.listdir(poses_dir)):
        if not fn.lower().endswith(".png"):
            continue
        base = os.path.splitext(fn)[0]
        if prefix and base.startswith(prefix + "_"):
            base = base[len(prefix) + 1:]
        try:
            poses[base] = Image.open(os.path.join(poses_dir, fn)).convert("RGBA")
        except Exception as e:  # noqa: BLE001
            print(f"  ! could not read {fn}: {e}", file=sys.stderr)
    return poses


def fit_cell(img, size=FRAME):
    """Scale img to fit a size x size cell (aspect preserved), centred."""
    w, h = img.size
    scale = min(size / w, size / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    img = img.resize((nw, nh), Image.LANCZOS)
    cell = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    cell.paste(img, ((size - nw) // 2, (size - nh) // 2), img)
    return cell


def build_sheet(poses, names, count, size=FRAME):
    """Build a horizontal sheet of `count` cells from the named poses."""
    available = [poses[n] for n in names if n in poses]
    if not available:
        return None
    sheet = Image.new("RGBA", (size * count, size), (0, 0, 0, 0))
    for i in range(count):
        cell = fit_cell(available[i % len(available)], size)
        sheet.paste(cell, (i * size, 0), cell)
    return sheet


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", required=True, help="character name (sheet prefix)")
    ap.add_argument("--poses", required=True, help="folder of individual pose PNGs")
    ap.add_argument("--out", default="out", help="output folder (default: out)")
    ap.add_argument("--prefix", default=None,
                    help="strip this prefix from pose filenames (default: auto-detect)")
    ap.add_argument("--form", default="small", choices=["small", "big"],
                    help="form to write (default: small)")
    ap.add_argument("--frame", type=int, default=FRAME,
                    help=f"frame size in px (default: {FRAME})")
    args = ap.parse_args()

    prefix = args.prefix if args.prefix is not None else detect_prefix(args.poses)
    poses = load_poses(args.poses, prefix)
    if not poses:
        sys.exit(f"no PNG poses found in {args.poses}")
    print(f"prefix: {prefix!r}")
    print(f"{len(poses)} poses: {', '.join(sorted(poses))}")

    os.makedirs(args.out, exist_ok=True)
    written = 0
    for anim, (names, count) in ANIMATIONS.items():
        sheet = build_sheet(poses, names, count, args.frame)
        if sheet is None:
            print(f"  - {anim}: no matching poses, skipped")
            continue
        out = os.path.join(args.out, f"{args.name}_{anim}_{args.form}.png")
        sheet.save(out)
        print(f"  + {os.path.basename(out)}  {sheet.width}x{sheet.height}")
        written += 1

    print(f"wrote {written} sheets to {args.out}")
    print("remember: also provide a 32x32 <name>_palette.png and the _big form.")


if __name__ == "__main__":
    main()
