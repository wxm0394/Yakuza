#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MOD_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$SCRIPT_DIR"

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

echo "Using Python 3 interpreter: $(python3 --version 2>&1)"
python3 -B "$SCRIPT_DIR/process_all.py"
find "$SCRIPT_DIR" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true

if [ -f "$MOD_DIR/tools/verify_qstr_refs.py" ]; then
    if [ "$HAS_SNAP" = "1" ] && [ -f "$SNAP_FILE" ]; then
        if [ "${STRICT_QSTR:-0}" = "1" ]; then
            python3 "$MOD_DIR/tools/verify_qstr_refs.py" --compare "$SNAP_FILE" --strict
        else
            python3 "$MOD_DIR/tools/verify_qstr_refs.py" --compare "$SNAP_FILE"
        fi
    else
        python3 "$MOD_DIR/tools/verify_qstr_refs.py" --strict
    fi
fi

echo
echo "______________________________"
echo "Module compilation & 5-layer validation finished."
