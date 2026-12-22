#!/usr/bin/env bash
set -euo pipefail

# Supports explicit build modes:
#   ./build.sh                  (auto-detects full-build if Resource/ & SceneObj/ exist, else source-only)
#   ./build.sh --mode=source-only
#   ./build.sh --mode=full-build
for arg in "$@"; do
  case "$arg" in
    --mode=source-only|--source-only)
      export YAKUZA_BUILD_MODE="source-only"
      ;;
    --mode=full-build|--full-build)
      export YAKUZA_BUILD_MODE="full-build"
      ;;
  esac
done

MOD_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MS_DIR="$MOD_DIR/module_system"

echo "=== [1/3] Compiling Yakuza Module System & Running 5-Layer Validation (Python 3) ==="
(
  cd "$MS_DIR"
  python3 -B process_all.py
  find "$MS_DIR" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
)

echo "=== [2/3] Running Strict Quick-String Reference Audit ==="
python3 "$MOD_DIR/tools/verify_qstr_refs.py" --strict

echo "=== [3/3] Running Pytest Regression Suite ==="
if command -v pytest >/dev/null 2>&1; then
  pytest -q "$MOD_DIR/tests"
else
  python3 -m pytest -q "$MOD_DIR/tests"
fi

echo "=== Yakuza Build, 5-Layer Validation & Test Suite Complete (0 errors) ==="
