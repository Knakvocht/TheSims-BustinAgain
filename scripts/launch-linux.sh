#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
expected_sha1='fb5662172fadebf4577f6f6f163741fc041c11e6'
toolchain="$project_root/toolchain"
build_options=()
if [[ -d "$toolchain" ]]; then
    export PATH="$toolchain/usr/bin:$PATH"
    export LD_LIBRARY_PATH="$toolchain/runtime${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export PYTHONHOME="$toolchain/usr"
    # Search the packaged development headers and libraries exclusively.
    build_options=(
        "-DCMAKE_SYSROOT=$toolchain"
        "-DCMAKE_FIND_ROOT_PATH_MODE_LIBRARY=ONLY"
        "-DCMAKE_FIND_ROOT_PATH_MODE_INCLUDE=ONLY"
        "-DCMAKE_FIND_ROOT_PATH_MODE_PACKAGE=ONLY"
        "-DCMAKE_C_COMPILER=$toolchain/usr/bin/gcc"
        "-DCMAKE_CXX_COMPILER=$toolchain/usr/bin/g++"
        "-DCMAKE_MAKE_PROGRAM=$toolchain/usr/bin/ninja"
        "-DPython3_EXECUTABLE=$toolchain/usr/bin/python3"
        "-DCMAKE_DISABLE_FIND_PACKAGE_PkgConfig=ON"
        "-DCMAKE_DISABLE_FIND_PACKAGE_Freetype=ON"
        "-DGBARECOMP_COMPILER_CACHE=OFF"
        # CMake cannot detect this itself when the folder name contains a space.
        "-DCMAKE_LIBRARY_ARCHITECTURE=x86_64-linux-gnu"
        # The sysroot search rules above hide this copy; without it CMake wants Git.
        "-DGBARECOMP_TOMLPP_INCLUDE_DIR=$project_root/external/gbarecomp/third_party/tomlpp"
        "-DCMAKE_C_FLAGS=\"-B$toolchain/usr/bin/\""
        "-DCMAKE_CXX_FLAGS=\"-B$toolchain/usr/bin/\""
    )
fi
if [[ "${1:-}" != --build-only ]]; then
    if [[ -x "$project_root/TheSimsBustinAgainLauncher" ]]; then
        exec "$project_root/TheSimsBustinAgainLauncher" "$@"
    fi
    exec "$project_root/build-bootstrap-linux/TheSimsBustinAgainLauncher" "$@"
fi
rom_path="${2:?Select a ROM in the launcher or pass its path after --build-only}"
rom_path="$(realpath -- "$rom_path")"
if [[ "$(sha1sum -- "$rom_path" | cut -d' ' -f1)" != "$expected_sha1" ]]; then
    echo 'Unsupported ROM. Select the multilingual USA/Europe rev0 ROM.' >&2
    exit 2
fi

prebuilt="$project_root/engine/build.json"
tools=(g++ python3)
[[ -f "$prebuilt" ]] || tools+=(cmake ninja)
for tool in "${tools[@]}"; do
    command -v "$tool" >/dev/null || { echo "Missing build tool: $tool" >&2; exit 2; }
done
recompiler="$project_root/external/gbarecomp/build-linux/gba_recompile"
[[ -x "$recompiler" ]] || { echo 'Build the host recompiler first. See docs/LINUX_SETUP.md.' >&2; exit 2; }
[[ -f "$project_root/out/symbols/sims_rev0_symbols.tsv" ]] || { echo 'Missing imported symbol map.' >&2; exit 2; }

rom_key="$(sha256sum -- "$rom_path" | cut -c1-16)"
data_dir="${SIMS_LAUNCHER_DATA:-$project_root/userdata}"
if [[ -n "${SIMS_LAUNCHER_DATA:-}" ]]; then
    build_dir="$data_dir/cache/linux-build-$rom_key"
else
    build_dir="$data_dir/linux-build-$rom_key"
fi
if [[ -d "$toolchain" ]]; then
    # Like the Windows cache: another release or location gets its own build.
    # Ninja only compares file times, which an unpacked update may not advance.
    build_dir+="-$({ printf '%s\n' "$project_root"; cat -- "$project_root/bundle-id"; } | sha256sum | cut -c1-16)"
fi
mkdir -p "$data_dir/saves"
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
    if [[ -f "$prebuilt" ]]; then
        cp "$project_root/engine/encode-title" "$work/encoder"
        chmod +x "$work/encoder"
    else
        compiler_options=()
        if [[ -d "$toolchain" ]]; then
            compiler_options=("--sysroot=$toolchain" "-B$toolchain/usr/bin/")
        fi
        g++ "${compiler_options[@]}" -std=c++20 -O2 -I"$project_root/external/recomp-ui/src/third_party" "$project_root/scripts/encode-title-resources.cpp" -o "$work/encoder"
    fi
    (cd "$work" && ./encoder)
    mv "$work/"*.resource "$title_dir/"
    printf '%s' "$signature" > "$title_dir/inputs"
fi
if [[ -f "$prebuilt" ]]; then
    # The build folder name already identifies this release, location and ROM.
    if [[ ! -s "$build_dir/player-ready" || ! -x "$build_dir/TheSimsBustinAgain" ]]; then
        rm -f -- "$build_dir/player-ready"
        job_options=()
        [[ -z "${SIMS_BUILD_JOBS:-}" ]] || job_options=(--jobs "$SIMS_BUILD_JOBS")
        python3 "$project_root/scripts/build_player.py" --project "$project_root" --rom "$rom_path" --build "$build_dir" "${job_options[@]}"
        echo ok > "$build_dir/player-ready"
    fi
else
if ! grep -Fxq -- "GBARECOMP_ROM:FILEPATH=$rom_path" "$build_dir/CMakeCache.txt" 2>/dev/null; then
cmake -S "$project_root" -B "$build_dir" -G Ninja \
  "${build_options[@]}" \
  -DCMAKE_BUILD_TYPE=Release \
  -DGBARECOMP_ROM="$rom_path" \
  -DGBARECOMP_RECOMPILER="$recompiler" \
  -DGBARECOMP_EXECUTION_PROFILE=qa-stop \
  -DSIMS_BIOS_FREE=ON \
  -DSIMS_RECOMP_CONFIG="$project_root/config/sims_rev0_decoders_experimental.toml" \
  -DSIMS_RECOMP_OVERLAYS='config/sims_rev0_audio_experimental.toml;config/sims_rev0_collision_experimental.toml' \
  -DGBARECOMP_BUILD_PROFILE=release
fi
jobs="${SIMS_BUILD_JOBS:-$(PYTHONPATH="$project_root/scripts" python3 -c 'import os, build_player as b; print(b.build_jobs(os.cpu_count(), b.available_memory()))')}"
cmake --build "$build_dir" --target TheSimsBustinAgain --parallel "$jobs"
fi
python3 - "$build_dir" "$rom_path" "$data_dir" <<'PY'
import json
from pathlib import Path
import sys

build, rom, data = map(Path, sys.argv[1:])
quote = lambda path: json.dumps(str(path), ensure_ascii=False)
(build / 'game.toml').write_text(
    '[game]\nname = "The Sims Bustin\' Again"\nshort_name = "sims_bustin_out"\n'
    f'[rom]\npath = {quote(rom)}\nsha1 = "fb5662172fadebf4577f6f6f163741fc041c11e6"\n'
    f'[save]\npath = {quote(data / "saves/game.sav")}\n'
    '[runtime]\nwindow_title = "The Sims Bustin\' Again"\n'
    '[video]\nscreen = "raw"\n[audio]\nshadow = false\n', encoding='utf-8')
PY
printf 'ready\t%s\n' "$build_dir/TheSimsBustinAgain"
