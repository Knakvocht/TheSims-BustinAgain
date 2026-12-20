#!/usr/bin/env bash
set -euo pipefail

bundle="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export LD_LIBRARY_PATH="$bundle/toolchain/runtime${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
if [[ "${1:-}" == --prepare=* || "${1:-}" == --play ]]; then
    export PYTHONHOME="$bundle/toolchain/usr"
    exec "$bundle/toolchain/usr/bin/python3" "$bundle/scripts/recompl-linux.py" "$@"
fi
exec "$bundle/TheSimsBustinAgainLauncher.bin" "$@"
