#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
expected_sha1='fb5662172fadebf4577f6f6f163741fc041c11e6'
if [[ "${1:-}" != --build-only ]]; then
    exec "$project_root/build-bootstrap-linux/TheSimsBustinAgainLauncher" "$@"
fi
rom_path="${2:?Select a ROM in the launcher or pass its path after --build-only}"
rom_path="$(realpath -- "$rom_path")"
if [[ "$(sha1sum -- "$rom_path" | cut -d' ' -f1)" != "$expected_sha1" ]]; then
    echo 'Unsupported ROM. Select the multilingual USA/Europe rev0 ROM.' >&2
    exit 2
fi

for tool in cmake ninja g++ python3; do
    command -v "$tool" >/dev/null || { echo "Missing build tool: $tool" >&2; exit 2; }
done
recompiler="$project_root/external/gbarecomp/build-linux/gba_recompile"
[[ -x "$recompiler" ]] || { echo 'Build the host recompiler first. See docs/LINUX_SETUP.md.' >&2; exit 2; }
[[ -f "$project_root/out/symbols/sims_rev0_symbols.tsv" ]] || { echo 'Missing imported symbol map.' >&2; exit 2; }

rom_key="$(sha256sum -- "$rom_path" | cut -c1-16)"
build_dir="$project_root/userdata/linux-build-$rom_key"
mkdir -p "$project_root/userdata"
mkdir -p "$build_dir/title-resources"
exec 9>"$build_dir/preparation.lock"
flock -n 9 || { echo "Preparation already running" >&2; exit 1; }
title_dir="$build_dir/title-resources"
art="$project_root/assets/branding"
signature=$(sha256sum "$art/title-wordmark.png" "$art/title-clean-background.png" "$project_root/scripts/encode-title-resources.cpp" "$project_root/scripts/extract-title-inputs.py")
if [[ ! -s "$title_dir/title-splash.resource" || ! -s "$title_dir/title-menu.resource" || "$signature" != "$(cat "$title_dir/inputs" 2>/dev/null || true)" ]]; then
    work=$(mktemp -d "$build_dir/title-work.XXXXXX")
    trap 'rm -rf -- "$work"' EXIT
    python3 "$project_root/scripts/extract-title-inputs.py" "$rom_path" "$work"
    cp "$art/title-wordmark.png" "$work/wordmark.png"
    cp "$art/title-clean-background.png" "$work/clean-background.png"
    g++ -std=c++20 -O2 -I"$project_root/external/recomp-ui/src/third_party" "$project_root/scripts/encode-title-resources.cpp" -o "$work/encoder"
    (cd "$work" && ./encoder)
    mv "$work/"*.resource "$title_dir/"
    printf '%s' "$signature" > "$title_dir/inputs"
fi
if ! grep -Fxq -- "GBARECOMP_ROM:FILEPATH=$rom_path" "$build_dir/CMakeCache.txt" 2>/dev/null; then
cmake -S "$project_root" -B "$build_dir" -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DGBARECOMP_ROM="$rom_path" \
  -DGBARECOMP_RECOMPILER="$recompiler" \
  -DGBARECOMP_EXECUTION_PROFILE=qa-stop \
  -DSIMS_BIOS_FREE=ON \
  -DSIMS_RECOMP_CONFIG="$project_root/config/sims_rev0_decoders_experimental.toml" \
  -DSIMS_RECOMP_OVERLAYS='config/sims_rev0_audio_experimental.toml;config/sims_rev0_collision_experimental.toml' \
  -DGBARECOMP_BUILD_PROFILE=release
fi
jobs="${SIMS_BUILD_JOBS:-4}"
cmake --build "$build_dir" --target TheSimsBustinAgain --parallel "$jobs"
printf 'ready\t%s\n' "$build_dir/TheSimsBustinAgain"
