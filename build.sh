#!/usr/bin/env bash
set -euo pipefail

# Unified single build & verification entry point for Yakuza (Python 3):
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

SNAP_FILE=""
HAS_SNAP=0
cleanup() {
  if [ -n "$SNAP_FILE" ]; then
    rm -f "$SNAP_FILE"
  fi
}
trap cleanup EXIT

if [ -f "$MOD_DIR/tools/verify_qstr_refs.py" ] && [ -f "$MOD_DIR/quick_strings.txt" ]; then
  SNAP_FILE="$(mktemp /tmp/yakuza_qstr_snap.XXXXXX.json)"
  if python3 "$MOD_DIR/tools/verify_qstr_refs.py" --snapshot "$SNAP_FILE" >/dev/null; then
    HAS_SNAP=1
  fi
fi

echo "=== [1/3] Compiling Yakuza Module System & Running 5-Layer Validation (Python 3) ==="
(
  cd "$MS_DIR"
  python3 -B process_all.py
  find "$MS_DIR" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
)

echo "=== [2/3] Running Strict Quick-String Reference & Drift Audit ==="
if [ "$HAS_SNAP" = "1" ] && [ -f "$SNAP_FILE" ]; then
  python3 "$MOD_DIR/tools/verify_qstr_refs.py" --compare "$SNAP_FILE" --strict
else
  python3 "$MOD_DIR/tools/verify_qstr_refs.py" --strict
fi

echo "=== [3/3] Running Pytest Regression Suite ==="
if command -v pytest >/dev/null 2>&1; then
  pytest -q "$MOD_DIR/tests"
else
  python3 -m pytest -q "$MOD_DIR/tests"
fi

echo "=== Yakuza Build, 5-Layer Validation, Drift Gate & Test Suite Complete (0 errors) ==="
