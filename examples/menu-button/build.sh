#!/usr/bin/env bash
# Builds the example menu-button mod with Mono's C# compiler (mcs).
#
# Usage: ./build.sh [/path/to/game] [output-dir]
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
game_dir="${1:-${SJG_GAME_DIR:-/project/Soviet Jump Game}}"
out_dir="${2:-$here/dist}"

managed="$game_dir/SovietJumpGame_Data/Managed"
bepinex="$game_dir/BepInEx/core"
api="$game_dir/BepInEx/plugins/SJG_API/SjgApi.dll"

[[ -d "$managed" ]] || { echo "error: no '$managed' (pass the game dir)" >&2; exit 1; }
[[ -f "$bepinex/BepInEx.dll" ]] || { echo "error: BepInEx not installed in '$game_dir'" >&2; exit 1; }
[[ -f "$api" ]] || { echo "error: SjgApi.dll not found at '$api'" >&2; exit 1; }

mkdir -p "$out_dir"
refs=(
  "$bepinex/BepInEx.dll" "$bepinex/0Harmony.dll"
  "$managed/UnityEngine.dll" "$managed/UnityEngine.CoreModule.dll"
  "$managed/Scripts.dll" "$managed/bolt.dll" "$managed/netstandard.dll"
  "$api"
)
ref_args=(); for r in "${refs[@]}"; do ref_args+=("-r:$r"); done

echo "Compiling MenuButtonDemo -> $out_dir/MenuButtonDemo.dll"
mcs -target:library -optimize+ -out:"$out_dir/MenuButtonDemo.dll" "${ref_args[@]}" "$here/src/"*.cs
echo "Done."
