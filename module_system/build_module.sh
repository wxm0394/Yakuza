#!/usr/bin/env bash
set -euo pipefail
# Thin wrapper delegating to the unified root build.sh (single source of truth).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec "$SCRIPT_DIR/../build.sh" "$@"
